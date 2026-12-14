//! Portable midpoint interpolation for dense NV12 and BGRA. Search from
//! each output tile into both inputs, so neighboring vectors never leave
//! holes or overwrite one another. Keep the newer image at uncertain edges.

use crate::capture::{Frame, FrameBuffers, PixelFormat};
use std::time::Duration;

// 24 divides both dimensions at 1080p. Short strips let the compiler vectorize
// the sum of absolute differences without architecture-specific code.
const TILE: usize = 24;
// Keep some of the 60 Hz slot free for upload and present.
const BUDGET: Duration = Duration::from_millis(13);

#[inline(never)]
fn sad(a: &[u8], b: &[u8], pos: usize, delta: isize) -> u32 {
    let i = pos.wrapping_add_signed(-delta);
    let j = pos.wrapping_add_signed(delta);
    let a = &a[i..i + 16];
    let b = &b[j..j + 16];
    (0..16).map(|k| u32::from(a[k].abs_diff(b[k]))).sum()
}

pub(super) fn interpolate(
    prev: &Frame,
    current: &Frame,
    buffers: &mut FrameBuffers,
) -> Option<Frame> {
    if current.ready_at.elapsed() >= BUDGET {
        return None;
    }
    let mut matched = false;
    let data = buffers.fill(|dst| {
        dst.extend_from_slice(&current.data);
        matched = match current.format {
            PixelFormat::Nv12 => warp::<1>(&prev.data, current, dst),
            PixelFormat::Bgra8 => warp::<4>(&prev.data, current, dst),
        };
    });
    matched.then(|| Frame {
        data,
        ..current.clone()
    })
}

// Sharing this loop keeps the compiler from unrolling 24-byte NV12 lines
// into scalar instructions while still vectorizing the wider BGRA case.
#[inline(never)]
fn blend_line(left: &[u8], right: &[u8], dst: &mut [u8]) {
    for ((&a, &b), out) in left.iter().zip(right).zip(dst) {
        *out = ((u16::from(a) + u16::from(b) + 1) >> 1) as u8;
    }
}

fn warp<const BPP: usize>(prev: &[u8], current: &Frame, dst: &mut [u8]) -> bool {
    let (w, h) = (current.width as usize, current.height as usize);
    let stride = w * BPP;
    let next = current.data.as_slice();
    let mut matched = false;
    let mut last = (0isize, 0isize);
    let samples = if BPP == 4 { 96 } else { 64 };
    for y in (0..h / TILE * TILE).step_by(TILE) {
        // Abandon an expensive scene before it backs up the viewer. Never
        // display a partially warped frame.
        if current.ready_at.elapsed() >= BUDGET {
            return false;
        }
        for x in (0..w / TILE * TILE).step_by(TILE) {
            let start = y * stride + x * BPP;
            let limit_x = x.min(w - x - TILE);
            let limit_y = y.min(h - y - TILE);
            // Signed half-motion. The search bounds keep both whole source
            // rectangles within the image, including for negative vectors.
            let offset = |dx: isize, dy: isize| dy * stride as isize + dx * BPP as isize;
            let score = |dx, dy| {
                let delta = offset(dx, dy);
                // In BGRA a strip covers only four pixels. Stagger six
                // strips to catch narrow moving edges in every column.
                if BPP == 4 {
                    return sad(prev, next, start + 2 * stride, delta)
                        + sad(prev, next, start + 6 * stride + 48, delta)
                        + sad(prev, next, start + 10 * stride + 16, delta)
                        + sad(prev, next, start + 14 * stride + 64, delta)
                        + sad(prev, next, start + 18 * stride + 32, delta)
                        + sad(prev, next, start + 22 * stride + 80, delta);
                }
                let gap = (TILE * BPP - 16) / 3;
                sad(prev, next, start + 3 * stride, delta)
                    + sad(prev, next, start + 9 * stride + gap * 2, delta)
                    + sad(prev, next, start + 15 * stride + gap, delta)
                    + sad(prev, next, start + 21 * stride + TILE * BPP - 16, delta)
            };
            let stationary = score(0, 0);
            if stationary <= 3 * samples {
                continue;
            }
            let mut best = (stationary, 0isize, 0isize);
            // Camera pans often share a displacement across multiple rows.
            if last != (0, 0)
                && last.0.unsigned_abs() <= limit_x
                && last.1.unsigned_abs() <= limit_y
            {
                let cost = score(last.0, last.1);
                if cost < 2 * samples {
                    best = (cost, last.0, last.1);
                }
            }
            // Search a disk of radius 8 at two-pixel intervals and refine
            // the winner locally. A coarser grid misses diagonal pans.
            for step in [2, 1] {
                if best.0 < 2 * samples {
                    break;
                }
                let (_, cx, cy) = best;
                let radius = if step == 2 { 4 } else { 1 };
                for j in -radius..=radius {
                    for i in -radius..=radius {
                        let (dx, dy) = (cx + i * step, cy + j * step);
                        if (i == 0 && j == 0)
                            || (step == 2 && i * i + j * j > 16)
                            || dx.unsigned_abs() > limit_x
                            || dy.unsigned_abs() > limit_y
                        {
                            continue;
                        }
                        let cost = score(dx, dy);
                        if cost < best.0
                            || (cost == best.0 && dx.abs() + dy.abs() < best.1.abs() + best.2.abs())
                        {
                            best = (cost, dx, dy);
                        }
                    }
                }
            }
            // Disocclusions and noise have no reliable correspondence.
            let (error, dx, dy) = best;
            if error > 16 * samples || 4 * error > 3 * stationary {
                continue;
            }
            matched = true;
            if error < 2 * samples {
                last = (dx, dy);
            }
            let mut blend = |base: usize, delta: isize, rows: usize| {
                for row in 0..rows {
                    let at = base + row * stride;
                    let a = at.wrapping_add_signed(-delta);
                    let b = at.wrapping_add_signed(delta);
                    let len = TILE * BPP;
                    let left = &prev[a..a + len];
                    let right = &next[b..b + len];
                    blend_line(left, right, &mut dst[at..at + len]);
                }
            };
            blend(start, offset(dx, dy), TILE);
            if BPP == 1 {
                // NV12 subsamples 2×2. Move CbCr in whole two-byte pairs.
                blend(w * h + y / 2 * w + x, offset(dx / 2 * 2, dy / 2), TILE / 2);
            }
        }
    }
    matched
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::capture::ColorSpace;
    use std::time::Instant;

    fn frame(format: PixelFormat, width: u32, height: u32, data: Vec<u8>) -> Frame {
        Frame {
            sequence: 1,
            frame_rate: crate::capture::FrameRate::new(30, 1).unwrap(),
            width,
            height,
            format,
            color: ColorSpace::BT709_LIMITED,
            data: data.into(),
            ready_at: Instant::now() + Duration::from_secs(1),
        }
    }

    #[test]
    fn translated_nv12_keeps_luma_and_chroma_aligned() {
        let picture = |shift: usize| {
            let mut data = vec![0; 96 * 72 * 3 / 2];
            for y in 0..72 {
                for x in shift..96 {
                    data[y * 96 + x] = ((x - shift) * 31 + y * 13) as u8;
                }
            }
            for uv in data[96 * 72..].chunks_mut(96) {
                for x in (shift..96).step_by(2) {
                    uv[x] = (x - shift) as u8;
                    uv[x + 1] = 255 - uv[x];
                }
            }
            frame(PixelFormat::Nv12, 96, 72, data)
        };
        let (a, b) = (picture(0), picture(16));
        let mid = interpolate(&a, &b, &mut FrameBuffers::default()).unwrap();
        let expected = picture(8);
        for y in 24..48 {
            let p = y * 96 + 24;
            assert_eq!(mid.data[p..p + 24], expected.data[p..p + 24]);
        }
        let p = 96 * 72 + 12 * 96 + 24;
        assert_eq!(mid.data[p..p + 24], expected.data[p..p + 24]);
        assert_eq!(mid.ready_at, b.ready_at);
    }

    #[test]
    fn moving_bgra_bar_has_a_single_sharp_midpoint() {
        let bar = |x: usize| {
            let mut data = vec![0; 96 * 24 * 4];
            for row in data.chunks_mut(96 * 4) {
                row[x * 4..(x + 24) * 4].fill(255);
            }
            frame(PixelFormat::Bgra8, 96, 24, data)
        };
        for (x, shift) in [(32, 16), (40, 6)] {
            let mid = interpolate(&bar(x), &bar(x + shift), &mut FrameBuffers::default()).unwrap();
            assert_eq!(mid.data, bar(x + shift / 2).data);
        }
    }

    #[test]
    fn diagonal_pan_tracks_interior_and_leaves_exposed_edges_alone() {
        let picture = |dx: usize, dy: usize| {
            let mut data = vec![128; 96 * 96 * 3 / 2];
            for y in dy..96 {
                for x in dx..96 {
                    let (u, v) = (x - dx, y - dy);
                    data[y * 96 + x] = ((u * 13 + v * 31 + u * v) % 97 + 50) as u8;
                }
            }
            frame(PixelFormat::Nv12, 96, 96, data)
        };
        let (a, mut b) = (picture(0, 0), picture(8, 12));
        let expected = picture(4, 6);
        let mut buffers = FrameBuffers::default();
        let mid = interpolate(&a, &b, &mut buffers).unwrap();
        for y in 24..72 {
            let p = y * 96 + 24;
            assert_eq!(mid.data[p..p + 48], expected.data[p..p + 48]);
        }
        assert_eq!(mid.data[..24], b.data[..24]);
        b.ready_at = Instant::now() - BUDGET;
        assert!(interpolate(&a, &b, &mut buffers).is_none());
    }

    #[test]
    fn unsupported_motion_and_partial_tiles_skip_interpolation() {
        let mut buffers = FrameBuffers::default();
        for (format, w, h) in [
            (PixelFormat::Bgra8, 1, 1),
            (PixelFormat::Nv12, 2, 2),
            (PixelFormat::Bgra8, 83, 87),
            (PixelFormat::Nv12, 86, 82),
        ] {
            let len = format.frame_len(w, h).unwrap();
            let a = frame(format, w, h, vec![0; len]);
            let b = frame(format, w, h, vec![255; len]);
            assert!(interpolate(&a, &b, &mut buffers).is_none());
            assert!(interpolate(&b, &b, &mut buffers).is_none());
        }
    }
}

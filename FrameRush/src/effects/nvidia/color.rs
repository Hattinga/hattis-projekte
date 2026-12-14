//! Convert a packed capture frame into the adapter's reusable BGRA8 input.

use crate::capture::{Frame, PixelFormat};
use crate::render::yuv_params;

pub(super) fn to_bgra(frame: &Frame, dst: &mut [u8]) {
    if frame.format == PixelFormat::Bgra8 {
        dst.copy_from_slice(&frame.data);
        return;
    }

    let w = frame.width as usize;
    let pixels = w * frame.height as usize;
    assert_eq!(dst.len(), pixels * 4);
    let (luma, chroma) = frame.data.split_at(pixels);

    // Three 256-entry tables replace per-pixel multiplies. Six fractional
    // bits keep even limited-range Cb -> blue inside i16. Round the sum
    // when shifting back to bytes by including half a unit in the luma.
    const SHIFT: u32 = 6;
    let fixed = |v: f32| (v * (1 << SHIFT) as f32).round() as i16;
    let [offset, scale, c, _, cr_r, cb_g, cr_g, cb_b] = yuv_params(frame.color);
    let ys: [i16; 256] = std::array::from_fn(|i| fixed((i as f32 - offset * 255.0) * scale + 0.5));
    let cb_table: [(i16, i16); 256] = std::array::from_fn(|i| {
        let cb = (i as f32 - 128.0) * c;
        (fixed(cb * cb_b), fixed(cb * cb_g))
    });
    let cr_table: [(i16, i16); 256] = std::array::from_fn(|i| {
        let cr = (i as f32 - 128.0) * c;
        (fixed(cr * cr_r), fixed(cr * cr_g))
    });

    // One interleaved CbCr pair serves four adjacent luma samples.
    for ((y, uv), out) in luma
        .chunks_exact(w * 2)
        .zip(chroma.chunks_exact(w))
        .zip(dst.chunks_exact_mut(w * 8))
    {
        let (top, bottom) = y.split_at(w);
        let (first, second) = out.split_at_mut(w * 4);
        let pairs = top.as_chunks::<2>().0.iter().zip(bottom.as_chunks::<2>().0);
        let rows = first
            .as_chunks_mut::<8>()
            .0
            .iter_mut()
            .zip(second.as_chunks_mut::<8>().0);
        for ((&[cb, cr], (top, bottom)), (first, second)) in
            uv.as_chunks::<2>().0.iter().zip(pairs).zip(rows)
        {
            let (blue, green_cb) = cb_table[cb as usize];
            let (red, green_cr) = cr_table[cr as usize];
            let green = green_cb + green_cr;
            let pixel = |y: u8| {
                let y = ys[y as usize];
                // Only values beyond the display range can saturate.
                let channel = |v: i16| (y.saturating_add(v) >> SHIFT).clamp(0, 255) as u8;
                [channel(blue), channel(green), channel(red), 255]
            };
            first[..4].copy_from_slice(&pixel(top[0]));
            first[4..].copy_from_slice(&pixel(top[1]));
            second[..4].copy_from_slice(&pixel(bottom[0]));
            second[4..].copy_from_slice(&pixel(bottom[1]));
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::capture::{ColorSpace, YuvMatrix, YuvRange};
    use std::{sync::Arc, time::Instant};

    fn nv12(width: u32, height: u32, color: ColorSpace, data: &[u8]) -> Frame {
        Frame {
            sequence: 0,
            frame_rate: crate::capture::FrameRate::new(60, 1).unwrap(),
            width,
            height,
            color,
            data: Arc::new(data.to_vec()),
            format: PixelFormat::Nv12,
            ready_at: Instant::now(),
        }
    }

    #[test]
    fn bgra_passthrough_preserves_every_byte() {
        let mut frame = nv12(1, 1, ColorSpace::BT709_LIMITED, &[7, 9, 3, 5]);
        frame.format = PixelFormat::Bgra8;
        let mut out = [0; 4];
        to_bgra(&frame, &mut out);
        assert_eq!(out, [7, 9, 3, 5]);
    }

    #[test]
    fn black_white_and_out_of_range_luma() {
        for matrix in [YuvMatrix::Bt601, YuvMatrix::Bt709] {
            for (range, black, white) in [(YuvRange::Full, 0, 255), (YuvRange::Limited, 16, 235)] {
                let frame = nv12(
                    2,
                    2,
                    ColorSpace { matrix, range },
                    &[black, white, 255, 0, 128, 128],
                );
                let mut out = [0; 16];
                to_bgra(&frame, &mut out);
                assert_eq!(
                    out,
                    [
                        0, 0, 0, 255, 255, 255, 255, 255, 255, 255, 255, 255, 0, 0, 0, 255
                    ]
                );
            }
        }
    }

    #[test]
    fn fixed_point_stays_within_one_code_of_shader_matrix() {
        // Include chroma extremes and overshoot, where a plain i16 sum
        // would wrap to the opposite end of the range.
        let mut data = vec![0_u8; 64 * 64 * 3 / 2];
        for (i, sample) in data.iter_mut().enumerate() {
            *sample = (i * 13 + i / 7) as u8;
        }
        data[0..2].fill(255);
        data[64 * 64..64 * 64 + 2].fill(255);
        for matrix in [YuvMatrix::Bt601, YuvMatrix::Bt709] {
            for range in [YuvRange::Full, YuvRange::Limited] {
                let color = ColorSpace { matrix, range };
                let frame = nv12(64, 64, color, &data);
                let mut out = vec![0; 64 * 64 * 4];
                to_bgra(&frame, &mut out);
                let [offset, scale, c, _, cr_r, cb_g, cr_g, cb_b] = yuv_params(color);
                for (i, pixel) in out.as_chunks::<4>().0.iter().enumerate() {
                    let uv = 64 * 64 + (i / 128) * 64 + (i % 64) / 2 * 2;
                    let y = (f32::from(data[i]) - offset * 255.0) * scale;
                    let cb = (f32::from(data[uv]) - 128.0) * c;
                    let cr = (f32::from(data[uv + 1]) - 128.0) * c;
                    let expected = [y + cb_b * cb, y + cb_g * cb + cr_g * cr, y + cr_r * cr];
                    for (&got, want) in pixel.iter().zip(expected) {
                        assert!(got.abs_diff(want.round() as u8) <= 1, "{color} pixel {i}");
                    }
                }
            }
        }
    }

    #[test]
    fn primary_colours_and_chroma_positions() {
        // Red and green above blue and grey. Each block is 2x2.
        use YuvMatrix::{Bt601, Bt709};
        use YuvRange::{Full, Limited};
        for (matrix, range, [r, g, b], uv) in [
            (Bt601, Full, [76, 150, 29], [85, 255, 44, 21, 255, 107]),
            (Bt601, Limited, [81, 145, 41], [90, 240, 54, 34, 240, 110]),
            (Bt709, Full, [54, 182, 18], [99, 255, 30, 12, 255, 116]),
            (Bt709, Limited, [63, 173, 32], [102, 240, 42, 26, 240, 118]),
        ] {
            let mut data = vec![r, r, g, g, r, r, g, g, b, b, 128, 128, b, b, 128, 128];
            data.extend(uv);
            data.extend([128, 128]);
            let frame = nv12(4, 4, ColorSpace { matrix, range }, &data);
            let mut out = [0; 64];
            to_bgra(&frame, &mut out);
            for (i, pixel) in out.as_chunks::<4>().0.iter().enumerate() {
                let expected = match (i / 8, i % 4 / 2) {
                    (0, 0) => [0, 0, 255],
                    (0, 1) => [0, 255, 0],
                    (1, 0) => [255, 0, 0],
                    _ => [if range == Full { 128 } else { 130 }; 3],
                };
                assert_eq!(pixel[3], 255);
                for (got, want) in pixel.iter().zip(expected) {
                    assert!(
                        got.abs_diff(want) <= 2,
                        "{} pixel {i}: {pixel:?}",
                        frame.color
                    );
                }
            }
        }
    }
}

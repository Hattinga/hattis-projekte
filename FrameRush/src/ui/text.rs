//! Single-line labels. All coordinates and em sizes are in physical pixels.
use std::borrow::Cow;
use std::path::PathBuf;

use ab_glyph::{Font, FontArc, Glyph, PxScaleFont, ScaleFont, point};
use tiny_skia::Pixmap;

use crate::font;

pub(super) struct Fonts {
    regular: Option<FontArc>,
    semibold: Option<FontArc>,
}

type Face<'a> = PxScaleFont<&'a FontArc>;

impl Fonts {
    pub fn new() -> Self {
        let dir = PathBuf::from(std::env::var_os("WINDIR").unwrap_or_else(|| r"C:\Windows".into()))
            .join("Fonts");
        let load = |names: &[&str]| {
            names
                .iter()
                .find_map(|name| FontArc::try_from_vec(std::fs::read(dir.join(name)).ok()?).ok())
        };
        Self {
            regular: load(&["segoeui.ttf", "arial.ttf"]),
            semibold: load(&["seguisb.ttf", "segoeuib.ttf", "arialbd.ttf"]),
        }
    }

    fn face(&self, size: f32, bold: bool) -> Option<Face<'_>> {
        let regular = self.regular.as_ref();
        let strong = self.semibold.as_ref();
        let f = if bold {
            strong.or(regular)
        } else {
            regular.or(strong)
        }?;
        // ab_glyph measures from ascender to descender, whereas our sizes
        // refer to the font's em (the same convention as CSS px).
        Some(f.as_scaled(size * f.height_unscaled() / f.units_per_em()?))
    }

    pub fn width(&self, text: &str, size: f32, bold: bool) -> f32 {
        match self.face(size, bold) {
            Some(face) => layout(face, text).last().map_or(0.0, |(_, end)| end),
            None => font::text_width(text) as f32 * cell(size) as f32,
        }
    }

    #[allow(clippy::too_many_arguments)]
    pub fn draw(
        &self,
        pix: &mut Pixmap,
        text: &str,
        x: f32,
        cy: f32,
        size: f32,
        bold: bool,
        rgb: u32,
        max_width: f32,
    ) {
        let (w, h) = (pix.width() as i32, pix.height() as i32);
        let left = (x.floor() as i32).max(0);
        let right = ((x + max_width).ceil() as i32).min(w);
        if right <= left || max_width <= 0.0 || size <= 0.0 || text.is_empty() {
            return;
        }
        let [_, r, g, b] = rgb.to_be_bytes();
        let pixels = pix.data_mut();
        let mut plot = |px: i32, py: i32, coverage: f32| {
            if !(left..right).contains(&px) || !(0..h).contains(&py) {
                return;
            }
            let i = (py as usize * w as usize + px as usize) * 4;
            let a = (coverage * 255.0).round() as u8 as u16;
            // Source-over, with an opaque ink colour and premultiplied RGBA destination.
            for (dst, src) in pixels[i..i + 4].iter_mut().zip([r, g, b, 255]) {
                *dst = ((u16::from(src) * a + u16::from(*dst) * (255 - a) + 127) / 255) as u8;
            }
        };
        if let Some(face) = self.face(size, bold) {
            let baseline = (cy + (face.ascent() + face.descent()) * 0.5).round();
            let text = fit(
                text,
                layout(face, text).map(|(_, end)| end),
                max_width,
                "…",
                face.h_advance(face.glyph_id('…')),
            );
            for (mut glyph, _) in layout(face, &text) {
                glyph.position.x += x;
                glyph.position.y = baseline;
                if let Some(outline) = face.outline_glyph(glyph) {
                    let origin = outline.px_bounds().min;
                    outline.draw(|u, v, a| {
                        plot(origin.x as i32 + u as i32, origin.y as i32 + v as i32, a)
                    });
                }
            }
        } else {
            let c = cell(size);
            let top = (cy - (font::GLYPH_HEIGHT as i32 * c) as f32 * 0.5).round() as i32;
            let ends = (1..).map(|n| (n * font::ADVANCE - 1) as f32 * c as f32);
            let text = fit(
                text,
                ends,
                max_width,
                "...",
                (3 * font::ADVANCE) as f32 * c as f32,
            );
            font::rasterize(&text, |u, v| {
                for dy in 0..c {
                    for dx in 0..c {
                        plot(
                            x.round() as i32 + u as i32 * c + dx,
                            top + v as i32 * c + dy,
                            1.0,
                        );
                    }
                }
            });
        }
    }
}

fn cell(size: f32) -> i32 {
    (size / 10.0).round().max(1.0) as i32
}

/// Keep measurement, clipping and rasterization on the same kerned advances.
fn layout<'a>(face: Face<'a>, text: &'a str) -> impl Iterator<Item = (Glyph, f32)> + 'a {
    let mut previous = None;
    let mut pen = 0.0;
    text.chars().map(move |ch| {
        let id = face.glyph_id(ch);
        if let Some(last) = previous {
            pen += face.kern(last, id);
        }
        previous = Some(id);
        let glyph = id.with_scale_and_position(face.scale(), point(pen, 0.0));
        pen += face.h_advance(id);
        (glyph, pen)
    })
}

/// Borrow short labels unchanged. Truncate only at UTF-8 character boundaries.
fn fit<'a>(
    text: &'a str,
    ends: impl Iterator<Item = f32>,
    limit: f32,
    suffix: &str,
    suffix_width: f32,
) -> Cow<'a, str> {
    let mut cut = 0;
    for ((start, ch), end) in text.char_indices().zip(ends) {
        if end > limit {
            if suffix_width > limit {
                return Cow::Borrowed("");
            }
            return Cow::Owned(format!("{}{suffix}", text[..cut].trim_end()));
        }
        if end + suffix_width <= limit {
            cut = start + ch.len_utf8();
        }
    }
    Cow::Borrowed(text)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn long_device_names_keep_complete_characters() {
        let ends = [10., 20., 30., 40.].into_iter();
        assert_eq!(fit("ÄÖÜ!", ends.clone(), 30.0, "…", 10.0), "ÄÖ…");
        assert_eq!(fit("ÄÖÜ!", ends.clone(), 40.0, "…", 10.0), "ÄÖÜ!");
        assert_eq!(fit("ÄÖÜ!", ends, 9.0, "…", 10.0), "");
    }

    #[test]
    fn labels_clip_to_their_box_and_keep_premultiplied_alpha() {
        for fonts in [
            Fonts::new(),
            Fonts {
                regular: None,
                semibold: None,
            },
        ] {
            assert_eq!(fonts.width("", 16., true), 0.);
            assert!(fonts.width("123", 16., false) > fonts.width("12", 16., false));
            let mut pix = Pixmap::new(72, 24).unwrap();
            fonts.draw(&mut pix, "Übertragung", 4., 12., 16., true, 0xffb016, 50.);
            assert!(pix.pixels().iter().any(|p| p.alpha() > 0));
            for (i, p) in pix.pixels().iter().enumerate() {
                assert!(p.red() <= p.alpha() && p.green() <= p.alpha() && p.blue() <= p.alpha());
                if !(4..54).contains(&(i % 72)) {
                    assert_eq!(p.alpha(), 0);
                }
            }
            fonts.draw(&mut pix, "Edge", -10., 0., 14., false, 0xffffff, 72.);
        }
    }
}

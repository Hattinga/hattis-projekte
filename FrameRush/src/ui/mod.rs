//! Native controls rendered only when state, DPI or hover changes. The
//! renderer composites small layers over the unmodified capture texture.
mod icons;
mod panels;
mod stats;
#[cfg(test)]
mod tests;
mod text;

use crate::capture::SourceInfo;
use crate::effects::{Effects, Generation};
use crate::metrics::Snapshot;
use crate::render::RendererInfo;
use crate::settings::Settings;
use icons::Icon;
use text::Fonts;
use tiny_skia::{FillRule, Paint, PathBuilder, Pixmap, Transform};

const INK: u32 = 0xf8f8f8;
const MUTED: u32 = 0xb6b8bf;
const DIM: u32 = 0xa0a2ab;
const SURFACE: u32 = 0x191a1e;
const RAISED: u32 = 0x292a30;
const HOVER: u32 = 0x35373e;
const LIME: u32 = 0xc6f24e;
const DARK: u32 = 0x10120e;

pub struct Layer {
    pub x: u32,
    pub y: u32,
    pub pixels: Pixmap,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Action {
    Picker,
    Select(usize),
    Test,
    Dismiss,
    Refresh,
    Retry,
    PrevPage,
    NextPage,
    Volume(u8),
    Mute,
    Motion,
    Stats,
    HideStats,
    Help,
    Fullscreen,
}

pub struct View<'a> {
    pub picker: Option<&'a [String]>,
    pub can_close: bool,
    pub help: bool,
    pub controls: bool,
    pub source: Option<&'a SourceInfo>,
    pub snapshot: Option<&'a Snapshot>,
    pub renderer: &'a RendererInfo,
    pub settings: &'a Settings,
    pub status: &'a [String],
    pub toast: &'a [String],
    pub audio: &'a [String],
    pub effects: &'a Effects,
}

#[derive(Clone, Copy)]
struct Hit {
    action: Action,
    bounds: [f32; 4],
}

impl Hit {
    fn at(&self, x: f32, y: f32) -> Option<Action> {
        let [l, t, w, h] = self.bounds;
        if x < l || y < t || x >= l + w || y >= t + h {
            return None;
        }
        Some(match self.action {
            Action::Volume(_) => Action::Volume(((x - l) / w * 100.).round() as u8),
            other => other,
        })
    }
}

pub struct Ui {
    fonts: Fonts,
    logos: Vec<Pixmap>,
    hits: Vec<Hit>,
    pointer: Option<(f32, f32)>,
    pub page: usize,
    per_page: usize,
}

impl Ui {
    pub fn new() -> Self {
        // Halve in stages. A single filtered sample from the full-size
        // icon loses coverage at the diagonal edges of a 24 px mark.
        let mut logos = vec![
            Pixmap::decode_png(include_bytes!("../../assets/framerush.png"))
                .expect("embedded FrameRush icon"),
        ];
        for size in [128, 64, 32, 16] {
            let mut scaled = Pixmap::new(size, size).unwrap();
            scaled.draw_pixmap(
                0,
                0,
                logos.last().unwrap().as_ref(),
                &tiny_skia::PixmapPaint {
                    quality: tiny_skia::FilterQuality::Bilinear,
                    ..Default::default()
                },
                Transform::from_scale(0.5, 0.5),
                None,
            );
            logos.push(scaled);
        }
        Self {
            fonts: Fonts::new(),
            logos,
            hits: Vec::new(),
            pointer: None,
            page: 0,
            per_page: 9,
        }
    }

    pub fn focus(&self) -> Option<Action> {
        let (x, y) = self.pointer?;
        self.hits.iter().rev().find_map(|h| h.at(x, y))
    }

    pub fn move_pointer(&mut self, pos: Option<(f32, f32)>) -> bool {
        let old = self.focus();
        self.pointer = pos;
        match (old, self.focus()) {
            (Some(Action::Volume(_)), Some(Action::Volume(_))) => false,
            (a, b) => a != b,
        }
    }

    pub fn number(&self, n: usize) -> Option<usize> {
        (n > 0 && n <= self.per_page).then(|| self.page * self.per_page + n - 1)
    }

    pub fn render(&mut self, width: u32, height: u32, dpi: f32, v: View<'_>) -> Vec<Layer> {
        let hover = self.focus();
        self.hits.clear();
        if width == 0 || height == 0 {
            return vec![];
        }
        // Preserve the physical video viewport. Shrink the UI only in a
        // small window, where clipping a command would make it unreachable.
        let s = dpi
            .clamp(1., 4.)
            .min(width as f32 / 344.)
            .min(height as f32 / 260.);
        let w = width as f32 / s;
        let h = height as f32 / s;
        let mut scene = Scene {
            w,
            h,
            s,
            hover,
            hits: &mut self.hits,
            fonts: &self.fonts,
            logo: self
                .logos
                .iter()
                .rev()
                .find(|p| p.width() as f32 >= 32. * s)
                .unwrap_or(&self.logos[0]),
            layers: Vec::new(),
        };
        if v.help {
            scene.help();
        } else if let Some(names) = v.picker {
            self.per_page = (((h - 202.) / 54.).floor() as usize).clamp(1, 9);
            self.page = self.page.min(names.len().saturating_sub(1) / self.per_page);
            scene.picker(&v, names, self.page, self.per_page);
        } else if !v.status.is_empty() {
            scene.connection(&v);
        } else {
            if v.settings.overlay {
                scene.stats(&v);
            }
            if v.controls {
                scene.controls(&v);
            }
            if !v.toast.is_empty() {
                scene.toast(&v);
            }
        }
        scene.layers
    }
}

struct Scene<'a> {
    w: f32,
    h: f32,
    s: f32,
    hover: Option<Action>,
    hits: &'a mut Vec<Hit>,
    fonts: &'a Fonts,
    logo: &'a Pixmap,
    layers: Vec<Layer>,
}

impl Scene<'_> {
    fn panel(
        &mut self,
        [x, y, w, h]: [f32; 4],
        radius: f32,
        alpha: u8,
        draw: impl FnOnce(&mut Panel<'_>),
    ) {
        let s = self.s;
        let (x, y) = (
            (x * s).round().max(0.) as u32,
            (y * s).round().max(0.) as u32,
        );
        let Some(pixels) = Pixmap::new(
            ((w * s).round() as u32).max(1),
            ((h * s).round() as u32).max(1),
        ) else {
            return;
        };
        let mut p = Panel {
            layer: Layer { x, y, pixels },
            fonts: self.fonts,
            logo: self.logo,
            hits: self.hits,
            hover: self.hover,
            s,
        };
        p.block([0., 0., w, h], radius, SURFACE, alpha);
        draw(&mut p);
        self.layers.push(p.layer);
    }
}

struct Panel<'a> {
    layer: Layer,
    fonts: &'a Fonts,
    logo: &'a Pixmap,
    hits: &'a mut Vec<Hit>,
    hover: Option<Action>,
    s: f32,
}

impl Panel<'_> {
    fn block(&mut self, rect: [f32; 4], radius: f32, rgb: u32, alpha: u8) {
        let s = self.s;
        let [x, y, w, h] = rect.map(|f| f * s);
        if w <= 0. || h <= 0. {
            return;
        }
        let r = (radius * s).min(w / 2.).min(h / 2.);
        let (b, t) = (y + h, x + w);
        let mut path = PathBuilder::new();
        let k = r * 0.5522848;
        path.move_to(x + r, y);
        path.line_to(t - r, y);
        path.cubic_to(t - r + k, y, t, y + r - k, t, y + r);
        path.line_to(t, b - r);
        path.cubic_to(t, b - r + k, t - r + k, b, t - r, b);
        path.line_to(x + r, b);
        path.cubic_to(x + r - k, b, x, b - r + k, x, b - r);
        path.line_to(x, y + r);
        path.cubic_to(x, y + r - k, x + r - k, y, x + r, y);
        path.close();
        let [_, red, green, blue] = rgb.to_be_bytes();
        let mut paint = Paint::default();
        paint.set_color_rgba8(red, green, blue, alpha);
        if let Some(path) = path.finish() {
            self.layer.pixels.fill_path(
                &path,
                &paint,
                FillRule::Winding,
                Transform::identity(),
                None,
            );
        }
    }

    fn fill(&mut self, rect: [f32; 4], radius: f32, color: u32) {
        self.block(rect, radius, color, 255);
    }
    fn text(&mut self, text: &str, at: [f32; 2], width: f32, size: f32, bold: bool, rgb: u32) {
        let s = self.s;
        self.fonts.draw(
            &mut self.layer.pixels,
            text,
            at[0] * s,
            at[1] * s,
            size * s,
            bold,
            rgb,
            width * s,
        );
    }
    fn measure(&self, text: &str, size: f32, bold: bool) -> f32 {
        self.fonts.width(text, size * self.s, bold) / self.s
    }
    fn right(&mut self, text: &str, at: [f32; 2], width: f32, size: f32, rgb: u32) {
        let used = (self.measure(text, size, true) + 1.).min(width);
        self.text(text, [at[0] - used, at[1]], used, size, true, rgb);
    }
    fn icon(&mut self, icon: Icon, cx: f32, cy: f32, size: f32, rgb: u32) {
        icons::draw(
            &mut self.layer.pixels,
            icon,
            (cx - size / 2.) * self.s,
            (cy - size / 2.) * self.s,
            size * self.s,
            rgb,
        );
    }
    fn brand(&mut self, x: f32, cy: f32, size: f32) {
        let s = self.s;
        let r = size * s / self.logo.width() as f32;
        let paint = tiny_skia::PixmapPaint {
            quality: tiny_skia::FilterQuality::Bicubic,
            ..Default::default()
        };
        self.layer.pixels.draw_pixmap(
            0,
            0,
            self.logo.as_ref(),
            &paint,
            Transform::from_row(r, 0., 0., r, x * s, (cy - size / 2.) * s),
            None,
        );
    }
    fn hit(&mut self, action: Action, rect: [f32; 4]) -> bool {
        let [x, y, w, h] = rect.map(|n| n * self.s);
        self.hits.push(Hit {
            action,
            bounds: [x + self.layer.x as f32, y + self.layer.y as f32, w, h],
        });
        self.hover == Some(action)
    }
    fn button(&mut self, action: Action, icon: Icon, cx: f32, cy: f32, on: bool) {
        let rect = [cx - 18., cy - 18., 36., 36.];
        let hot = self.hit(action, rect);
        if hot || on {
            self.fill(rect, 18., if hot { HOVER } else { RAISED });
        }
        self.icon(
            icon,
            cx,
            cy,
            20.,
            if on {
                LIME
            } else if hot {
                INK
            } else {
                0xdadce1
            },
        );
    }
    fn key(&mut self, label: &str, right: f32, cy: f32) {
        let w = (self.measure(label, 12., true) + 16.).max(25.);
        self.fill([right - w, cy - 12., w, 24.], 6., 0x383940);
        self.text(
            label,
            [right - w / 2. - self.measure(label, 12., true) / 2., cy],
            w,
            12.,
            true,
            INK,
        );
    }
}

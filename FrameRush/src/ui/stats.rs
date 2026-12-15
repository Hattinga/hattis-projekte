//! A single compact overlay with live rates, input cadence and software timings.
use super::*;
use std::time::Duration;

const WIDTH: f32 = 320.;
const PAD: f32 = 16.;
const RIGHT: f32 = WIDTH - PAD;
const INNER: f32 = RIGHT - PAD;

impl Scene<'_> {
    pub(super) fn stats(&mut self, v: &View<'_>) {
        let mut available = self.h - 24.;
        if v.controls {
            available -= 90.;
        }
        if self.w < 820. && !v.toast.is_empty() {
            available -= 74.;
        }
        let rtx = v.effects.rtx_status();
        let compact = available < 146.;
        // Fit whole sections. Preserve the two rates and close action even
        // when a toast and the controls share the smallest supported window.
        let mut height = if compact { 68. } else { 146. };
        let mut reserve = |amount: f32| {
            if height + amount > available {
                return None;
            }
            let top = height;
            height += amount;
            Some(top)
        };
        let generation = reserve(if rtx.is_some() { 48. } else { 26. });
        let timing = reserve(110.);
        let drops = reserve(66.);
        let devices = reserve(56. + 20. * v.audio.len() as f32);
        let shortcuts = (!compact && !v.controls).then(|| reserve(36.)).flatten();

        self.panel([12., 12., WIDTH, height], 14., 247, |p| {
            let snap = v.snapshot;
            p.button(
                Action::HideStats,
                Icon::Close,
                WIDTH - 25.,
                if compact { 34. } else { 28. },
                false,
            );
            if !compact {
                let name = v.source.map_or("No source", |source| source.name.as_str());
                p.text(name, [PAD, 22.], 252., 15., true, INK);
                if let Some(source) = v.source {
                    let m = source.mode;
                    let mode = format!(
                        "{} × {}   ·   {}   ·   {} fps",
                        m.width,
                        m.height,
                        m.format.name(),
                        m.frame_rate
                    );
                    p.text(&mode, [PAD, 42.], 252., 12., false, MUTED);
                }
                p.divider(60.);
                p.cadence(v, 130.);
            }

            let top = if compact { 18. } else { 77. };
            for (x, label, rate) in [
                (PAD, "Input fps", snap.map(|s| s.input_fps)),
                (116., "Shown fps", snap.map(|s| s.shown_fps)),
            ] {
                let value = rate.map_or_else(|| "—".into(), |fps| format!("{fps:.1}"));
                p.text(label, [x, top], 94., 12., false, MUTED);
                p.text(&value, [x, top + 23.], 94., 22., true, INK);
            }
            if !compact {
                let count = v.effects.generated.to_string();
                let size = if count.len() > 6 { 16. } else { 22. };
                p.text("Generated", [216., top], 88., 12., false, MUTED);
                p.text(&count, [216., top + 23.], 88., size, true, INK);
            }
            if let Some(y) = generation {
                let mode = match v.effects.generation() {
                    Generation::Off => "Off",
                    Generation::Motion => "Motion",
                    Generation::Nvidia => "NVIDIA",
                };
                p.text("Frame generation", [PAD, y + 7.], 174., 13., false, MUTED);
                p.right(mode, [RIGHT, y + 7.], 110., 13., INK);
                if let Some(status) = rtx {
                    p.text(&status, [PAD, y + 29.], INNER, 12., false, INK);
                }
            }
            if let Some(y) = timing {
                p.divider(y);
                p.text("Software timing only", [PAD, y + 19.], 210., 13., true, INK);
                p.right("ms", [RIGHT, y + 19.], 60., 12., DIM);
                let (take, present, interval) = snap
                    .map(|s| (s.ready_to_take, s.ready_to_present, s.present_interval))
                    .unwrap_or_default();
                for (offset, name, kind, value, max) in [
                    (43., "Ready → take", "Avg", take.mean(), take.max()),
                    (65., "Ready → present", "Avg", present.mean(), present.max()),
                    (
                        87.,
                        "Present interval",
                        "Min",
                        interval.min(),
                        interval.max(),
                    ),
                ] {
                    let time = |key: &str, value: Option<Duration>| match value {
                        Some(d) => format!("{key} {:.1}", d.as_secs_f64() * 1000.),
                        None => "—".into(),
                    };
                    p.text(name, [PAD, y + offset], 128., 13., false, MUTED);
                    p.right(&time(kind, value), [222., y + offset], 76., 12., INK);
                    p.right(&time("Max", max), [RIGHT, y + offset], 78., 12., INK);
                }
            }
            if let Some(y) = drops {
                p.divider(y);
                for (x, label, count) in [
                    (PAD, "Mailbox drops", snap.map(|s| s.dropped_mailbox)),
                    (116., "Source drops", snap.map(|s| s.dropped_source)),
                    (216., "Not shown", snap.map(|s| s.not_shown)),
                ] {
                    let value = count.map_or_else(|| "—".into(), |n| n.to_string());
                    p.text(label, [x, y + 18.], 88., 12., false, MUTED);
                    p.text(&value, [x, y + 41.], 88., 16., true, INK);
                }
            }
            if let Some(y) = devices {
                p.divider(y);
                let r = v.renderer;
                let config = format!(
                    "{}   ·   {:?}   ·   Latency {}   ·   {:?}",
                    r.backend, r.present_mode, r.frame_latency, r.surface_format
                );
                let mut cy = y + 18.;
                for line in v.audio.iter().chain([&r.adapter, &config]) {
                    p.text(line, [PAD, cy], INNER, 12., false, MUTED);
                    cy += 20.;
                }
            }
            if let Some(y) = shortcuts {
                p.divider(y);
                p.text(
                    "F1 Keys    F11 Fullscreen    M Mute    ± Vol    O Stats",
                    [PAD, y + 17.],
                    INNER,
                    12.,
                    false,
                    DIM,
                );
            }
        });
    }
}

impl Panel<'_> {
    fn divider(&mut self, y: f32) {
        self.fill([PAD, y, INNER, 1.], 0., HOVER);
    }

    fn cadence(&mut self, v: &View<'_>, y: f32) {
        let Some(bits) = v.effects.repeats() else {
            let status = match v.source {
                Some(s) if (58.0..=61.0).contains(&s.mode.frame_rate.as_f64()) => "Measuring…",
                Some(s) if (29.0..=30.5).contains(&s.mode.frame_rate.as_f64()) => "Native 30 fps",
                _ => "—",
            };
            self.text("Input cadence", [PAD, y], 150., 13., false, MUTED);
            self.right(status, [RIGHT, y], 128., 13., INK);
            return;
        };
        let label = match bits {
            0xaaaa | 0x5555 => "Likely 30 in 60",
            0 => "Likely 60 in 60",
            _ => "Cadence unclear",
        };
        for i in 0..16 {
            let (height, color) = if bits & (1 << (15 - i)) == 0 {
                (13., LIME)
            } else {
                (5., DIM)
            };
            self.fill(
                [PAD + i as f32 * 10., y - height / 2., 7., height],
                1.5,
                color,
            );
        }
        self.right(label, [RIGHT, y], 124., 13., INK);
    }
}

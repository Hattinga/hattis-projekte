//! Opt-in video effects for a 60 Hz display. No engine buffers arrive over HDMI.
//! Keep one input for interpolation, never feed generated frames back in.
mod motion;
mod nvidia;

use std::str::FromStr;
use std::time::{Duration, Instant};

use crate::capture::{Frame, FrameBuffers, FrameRate, PixelFormat};

#[derive(Debug, Default, PartialEq, Eq, Clone, Copy)]
pub enum Generation {
    #[default]
    Off,
    Motion,
    Nvidia,
}

impl FromStr for Generation {
    type Err = String;

    fn from_str(s: &str) -> Result<Self, String> {
        match s.to_ascii_lowercase().as_str() {
            "off" => Ok(Self::Off),
            "motion" => Ok(Self::Motion),
            "nvidia" => Ok(Self::Nvidia),
            _ => Err(format!(
                "invalid --frame-gen {s:?}, expected off, motion or nvidia"
            )),
        }
    }
}

#[derive(Debug, Default, PartialEq, Eq, Clone, Copy)]
pub struct Options {
    pub generation: Generation,
    pub deblur: bool,
}

#[derive(Default)]
struct Cadence {
    previous: Option<Frame>,
    last_was_repeat: bool,
    pairs: u8,
    // Bits for the most recent 16 comparisons on a ~60 Hz input.
    repeats: u16,
    samples: u8,
}

#[derive(Debug, PartialEq, Eq)]
enum Action {
    Original,
    // At 30 Hz a timer must show the real frame. At 60 Hz its HDMI repeat
    // will arrive in the next slot so no extra present is scheduled.
    Midpoint(Option<Duration>),
}

impl Cadence {
    fn estimate(&self) -> &'static str {
        if self.samples < 16 {
            return "";
        }
        match self.repeats {
            0xaaaa | 0x5555 => "  LIKELY 30 IN 60",
            0 => "  LIKELY 60 IN 60",
            _ => "  CADENCE UNCLEAR",
        }
    }

    fn observe(&mut self, frame: &Frame, rate: FrameRate) -> (Action, Option<Frame>) {
        let old = self.previous.replace(frame.clone());
        let Some(prev) = old.as_ref() else {
            return (Action::Original, None);
        };
        let fps = rate.as_f64();
        let native = (29.0..=30.5).contains(&fps);
        let dt = frame.ready_at.saturating_duration_since(prev.ready_at);
        if frame.sequence != prev.sequence.wrapping_add(1)
            || (prev.width, prev.height, prev.format, prev.color)
                != (frame.width, frame.height, frame.format, frame.color)
            || !(native || (58.0..=61.0).contains(&fps))
            || dt > rate.time_of_frame(1) * 2
            || (native && dt < rate.time_of_frame(1) / 2)
        {
            self.last_was_repeat = false;
            self.pairs = 0;
            self.samples = 0;
            return (Action::Original, None);
        }
        let (repeat, cut) = compare(prev, frame);
        if !native {
            self.repeats = (self.repeats << 1) | u16::from(repeat);
            self.samples = self.samples.saturating_add(1);
        } else {
            self.samples = 0;
        }
        let paired = !repeat && self.last_was_repeat;
        if cut || repeat == self.last_was_repeat {
            self.pairs = 0;
        } else if paired {
            self.pairs = self.pairs.saturating_add(1);
        }
        self.last_was_repeat = repeat;
        if !repeat && !cut && (native || self.pairs >= 2) {
            (
                Action::Midpoint(native.then(|| rate.time_of_frame(1) / 2)),
                old,
            )
        } else {
            (Action::Original, None)
        }
    }
}

// Sparse, staggered samples tolerate small capture/compression differences.
// Conservative thresholds: prefer a real frame on a cut or ambiguous motion.
fn compare(a: &Frame, b: &Frame) -> (bool, bool) {
    let n = a.width as usize * a.height as usize;
    let stride = if a.format == PixelFormat::Nv12 { 1 } else { 4 };
    let mut changed = 0;
    let mut large = 0;
    let mut count = 0;
    for i in (0..n).step_by(127) {
        let p = i * stride;
        let delta = if stride == 1 {
            a.data[p].abs_diff(b.data[p])
        } else {
            (0..3)
                .map(|c| a.data[p + c].abs_diff(b.data[p + c]))
                .max()
                .unwrap()
        };
        changed += usize::from(delta > 8);
        large += usize::from(delta > 45);
        count += 1;
    }
    (changed * 200 < count, large * 2 > count)
}

pub struct Effects {
    options: Options,
    enabled: bool,
    cadence: Cadence,
    buffers: FrameBuffers,
    nvidia: nvidia::Backend,
    pending: Option<(Instant, Frame)>,
    pub generated: u64,
    pub enhanced: u64,
}

impl Effects {
    pub fn new(options: Options) -> Self {
        Self {
            options,
            enabled: options.generation != Generation::Off,
            cadence: Cadence::default(),
            buffers: FrameBuffers::default(),
            nvidia: nvidia::Backend::default(),
            pending: None,
            generated: 0,
            enhanced: 0,
        }
    }

    pub fn reset(&mut self) {
        self.cadence = Cadence::default();
        self.pending = None;
    }

    pub fn toggle(&mut self) -> String {
        self.reset();
        self.enabled = !self.enabled;
        if self.options.generation == Generation::Off {
            self.options.generation = Generation::Motion;
        }
        self.status()
    }

    pub fn status(&self) -> String {
        let name = match (self.enabled, self.options.generation) {
            (true, Generation::Motion) => "MOTION",
            (true, Generation::Nvidia) => "NVIDIA",
            _ => "OFF",
        };
        let mut line = format!("FG {name}  GENERATED {}", self.generated);
        line.push_str(self.cadence.estimate());
        if self.options.deblur {
            line.push_str(&format!("  DEBLUR {}", self.enhanced));
        }
        if self.options.deblur || (self.enabled && self.options.generation == Generation::Nvidia) {
            line.push_str(self.nvidia.status());
            line.push_str(&format!("  LATE {}", self.nvidia.late));
        }
        line
    }

    pub fn take_error(&mut self) -> Option<String> {
        self.nvidia.error.take()
    }

    pub fn deadline(&self) -> Option<Instant> {
        self.pending.as_ref().map(|(at, _)| *at)
    }

    pub fn take_due(&mut self, now: Instant) -> Option<(Instant, Frame)> {
        if self.deadline().is_some_and(|at| at <= now) {
            self.pending.take()
        } else {
            None
        }
    }

    // A real 30 Hz source has a second slot. Apply the same optional
    // sharpening as on the midpoint, with the budget for this slot.
    pub fn finish_original(&mut self, at: Instant, frame: Frame) -> Frame {
        if self.options.deblur
            && let Some(image) = self.nvidia.run(
                &frame,
                None,
                self.options.generation == Generation::Nvidia,
                true,
                at,
            )
        {
            self.enhanced += 1;
            return image;
        }
        frame
    }

    pub fn process(&mut self, frame: Frame, rate: FrameRate, overlay: bool) -> Frame {
        // Never drain an obsolete original after another capture has arrived.
        self.pending = None;
        let (action, previous) = if self.enabled || overlay {
            self.cadence.observe(&frame, rate)
        } else {
            if self.cadence.previous.is_some() {
                self.cadence = Cadence::default();
            }
            (Action::Original, None)
        };
        let use_vfg = self.enabled && self.options.generation == Generation::Nvidia;
        let mut output = None;
        let mut enhanced = false;
        let mut generated = false;
        if self.enabled
            && self.options.generation == Generation::Motion
            && let Some(prev) = &previous
        {
            output = motion::interpolate(prev, &frame, &mut self.buffers);
            generated = output.is_some();
        }
        if use_vfg || self.options.deblur {
            let pair = if use_vfg { previous.as_ref() } else { None };
            if let Some(result) = self.nvidia.run(
                output.as_ref().unwrap_or(&frame),
                pair,
                use_vfg,
                self.options.deblur,
                frame.ready_at,
            ) {
                enhanced = self.options.deblur;
                generated |= pair.is_some();
                output = Some(result);
            }
        }
        let Some(image) = output else { return frame };
        if generated {
            let slot = if let Action::Midpoint(Some(half)) = action {
                half
            } else {
                rate.time_of_frame(1)
            };
            let at = frame.ready_at + slot;
            if Instant::now() >= at {
                return frame;
            }
            if matches!(action, Action::Midpoint(Some(_))) {
                self.pending = Some((at, frame));
            }
            self.generated += 1;
        }
        if enhanced {
            self.enhanced += 1;
        }
        image
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::capture::ColorSpace;

    fn rate(fps: u32) -> FrameRate {
        FrameRate::new(fps, 1).unwrap()
    }

    fn sample(seq: u64, value: u8) -> Frame {
        Frame {
            sequence: seq,
            width: 96,
            height: 72,
            format: PixelFormat::Nv12,
            data: vec![value; 96 * 72 * 3 / 2].into(),
            color: ColorSpace::BT709_LIMITED,
            ready_at: Instant::now(),
        }
    }

    fn bar(seq: u64, x: usize, at: Instant) -> Frame {
        let mut frame = sample(seq, 16);
        for row in std::sync::Arc::make_mut(&mut frame.data)[..96 * 72]
            .as_chunks_mut::<96>()
            .0
        {
            row[x..x + 24].fill(235);
        }
        frame.ready_at = at;
        frame
    }

    #[test]
    fn overlay_distinguishes_pairs_without_enabling_interpolation() {
        for (pairs, expected) in [(true, "30 IN 60"), (false, "60 IN 60")] {
            let mut effects = Effects::new(Options::default());
            let r = FrameRate::new(60_000, 1001).unwrap();
            let start = Instant::now();
            for i in 0..24 {
                let image = if pairs { i / 2 } else { i };
                let f = bar(i, 24 + 8 * (image % 3) as usize, start + r.time_of_frame(i));
                let expected = f.data.clone();
                let result = effects.process(f, r, true);
                assert!(std::sync::Arc::ptr_eq(&result.data, &expected));
            }
            assert!(effects.status().contains(expected));
            assert_eq!(effects.generated, 0);
            assert!(effects.deadline().is_none());
            effects.process(sample(99, 16), r, false);
            assert!(effects.cadence.previous.is_none());
        }
    }

    #[test]
    fn paired_hdmi_schedules_midpoints_in_place_only() {
        let mut effects = Effects::new(Options {
            generation: Generation::Motion,
            deblur: false,
        });
        let r = rate(60);
        let start = Instant::now() + Duration::from_secs(2);
        for i in 0..8 {
            let x = 16 + 8 * (i as usize / 2);
            let f = bar(i, x, start + r.time_of_frame(i));
            let pixels = f.data.clone();
            let image = effects.process(f, r, false);
            if [4, 6].contains(&i) {
                assert_ne!(image.data, pixels);
            } else {
                assert_eq!(image.data, pixels);
            }
            assert!(effects.deadline().is_none());
        }
        assert_eq!(effects.generated, 2);
    }

    #[test]
    fn hdmi_requires_two_pairs_and_never_queues_a_second_present() {
        let mut cadence = Cadence::default();
        let values = [20, 21, 40, 41, 60, 60, 80, 80, 100, 120, 140, 160];
        for (i, v) in values.into_iter().enumerate() {
            let (action, prev) = cadence.observe(&sample(i as u64, v), rate(60));
            if [4, 6, 8].contains(&i) {
                assert_eq!(action, Action::Midpoint(None));
                assert_eq!(prev.unwrap().sequence, i as u64 - 1);
            } else {
                assert_eq!(action, Action::Original);
            }
        }
    }

    #[test]
    fn continuous_60_and_unrelated_rates_pass_through() {
        for fps in [24, 50, 60, 120] {
            let mut cadence = Cadence::default();
            for i in 0..20 {
                assert_eq!(
                    cadence.observe(&sample(i, i as u8 * 10), rate(fps)).0,
                    Action::Original
                );
            }
        }
    }

    #[test]
    fn skip_cuts_stills_gaps_and_format_changes() {
        let mut c = Cadence::default();
        let r = rate(30);
        for f in [sample(0, 20), sample(1, 20), sample(2, 200), sample(4, 180)] {
            assert_eq!(c.observe(&f, r).0, Action::Original);
        }
        let mut changed = sample(5, 160);
        changed.width = 72;
        changed.height = 96;
        assert_eq!(c.observe(&changed, r).0, Action::Original);
        let mut late = changed;
        late.sequence += 1;
        late.ready_at += Duration::from_secs(2);
        assert_eq!(c.observe(&late, r).0, Action::Original);
    }

    #[test]
    fn native_30_releases_original_once_and_cancels_on_reset() {
        let mut effects = Effects::new(Options::default());
        let rate = FrameRate::new(30_000, 1001).unwrap();
        effects.process(sample(0, 10), rate, false);
        assert!(effects.deadline().is_none());
        effects.toggle();
        let start = Instant::now() + Duration::from_secs(1);
        let a = bar(1, 24, start);
        let b = bar(2, 32, start + rate.time_of_frame(1));
        effects.process(a, rate, false);
        effects.process(b.clone(), rate, false);
        let at = b.ready_at + rate.time_of_frame(1) / 2;
        assert_eq!(effects.deadline(), Some(at));
        assert!(effects.take_due(at - Duration::from_millis(1)).is_none());
        assert_eq!(effects.take_due(at).unwrap().1.data, b.data);
        assert!(effects.take_due(at).is_none());
        assert_eq!(effects.generated, 1);
        let next = bar(3, 40, b.ready_at + rate.time_of_frame(1));
        effects.process(next, rate, false);
        assert!(effects.deadline().is_some());
        effects.reset();
        assert!(effects.deadline().is_none());
    }
}

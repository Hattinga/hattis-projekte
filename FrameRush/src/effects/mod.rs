//! Opt-in video effects for a 60 Hz display. No engine buffers arrive over HDMI.
//! Keep one input for interpolation, never feed generated frames back in.
mod motion;
mod nvidia;

use std::str::FromStr;
use std::time::{Duration, Instant};

use crate::capture::{Frame, FrameBuffers, PixelFormat};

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

    fn observe(&mut self, frame: &Frame) -> (Action, Option<Frame>) {
        let rate = frame.frame_rate;
        let old = self.previous.replace(frame.clone());
        let Some(prev) = old.as_ref() else {
            return (Action::Original, None);
        };
        let fps = rate.as_f64();
        let native = (29.0..=30.5).contains(&fps);
        let dt = frame.ready_at.saturating_duration_since(prev.ready_at);
        if frame.sequence != prev.sequence.wrapping_add(1)
            || prev.frame_rate != rate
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
    /// G picked NVIDIA on its own; switch to Motion if NVIDIA fails.
    auto: bool,
    fell_back: bool,
    cadence: Cadence,
    buffers: FrameBuffers,
    nvidia: nvidia::Backend,
    pending: Option<(Instant, Frame)>,
    pub generated: u64,
}

pub struct Output {
    pub frame: Frame,
    generated: bool,
}

impl Output {
    pub fn original(frame: Frame) -> Self {
        Self {
            frame,
            generated: false,
        }
    }
}

impl Effects {
    pub fn new(options: Options) -> Self {
        Self {
            options,
            enabled: options.generation != Generation::Off,
            auto: false,
            fell_back: false,
            cadence: Cadence::default(),
            buffers: FrameBuffers::default(),
            nvidia: nvidia::Backend::default(),
            pending: None,
            generated: 0,
        }
    }

    pub fn reset(&mut self) {
        self.cadence = Cadence::default();
        self.pending = None;
    }

    /// Do useful processing before the potentially blocking FIFO acquire
    /// only when an effect can apply. Otherwise retain latest-frame delivery.
    pub fn prepare_early(&self) -> bool {
        self.enabled
            && (self.cadence.pairs > 0
                || self
                    .cadence
                    .previous
                    .as_ref()
                    .is_some_and(|f| (29.0..=30.5).contains(&f.frame_rate.as_f64())))
    }

    pub fn record_present(&mut self, output: &Output) {
        self.generated += u64::from(output.generated);
    }

    pub fn toggle(&mut self) {
        self.toggle_with(nvidia::installed())
    }

    /// Without `--frame-gen`, the first G picks NVIDIA if its adapter is
    /// installed next to the EXE, otherwise Motion.
    fn toggle_with(&mut self, nvidia_installed: bool) {
        self.reset();
        self.enabled = !self.enabled;
        if self.options.generation == Generation::Off {
            self.auto = nvidia_installed;
            self.options.generation = if nvidia_installed {
                Generation::Nvidia
            } else {
                Generation::Motion
            };
        }
    }

    pub fn status(&self) -> String {
        let name = match self.generation() {
            Generation::Motion => "MOTION",
            Generation::Nvidia => "NVIDIA",
            Generation::Off => "OFF",
        };
        let mut line = format!("FG {name}  GENERATED {}", self.generated);
        line.push_str(self.cadence.estimate());
        if self.enabled && self.options.generation == Generation::Nvidia {
            line.push_str(self.nvidia.status());
            line.push_str(&format!(
                "  LATE {}  FALLBACK {}",
                self.nvidia.late, self.nvidia.fallback
            ));
        }
        line
    }

    pub fn generation(&self) -> Generation {
        if self.enabled {
            self.options.generation
        } else {
            Generation::Off
        }
    }

    /// Oldest comparison in the high bit, 1 means a repeated image.
    pub fn repeats(&self) -> Option<u16> {
        (self.cadence.samples >= 16).then_some(self.cadence.repeats)
    }

    pub fn rtx_status(&self) -> Option<String> {
        if self.generation() != Generation::Nvidia {
            return None;
        }
        Some(format!(
            "{}  ·  Late {}  ·  Fallback {}",
            self.nvidia.status().trim(),
            self.nvidia.late,
            self.nvidia.fallback
        ))
    }

    pub fn take_error(&mut self) -> Option<String> {
        let err = self.nvidia.error.take()?;
        Some(if self.fell_back {
            format!("{err}. G uses Motion instead.")
        } else {
            err
        })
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

    /// Only present speculative work if it still belongs to the newest
    /// capture. Never spend a second processing budget in the same slot.
    pub fn resolve(&mut self, preview: Option<Output>, newest: Frame, overlay: bool) -> Output {
        match preview {
            None => self.process(newest, overlay),
            Some(p)
                if p.frame.sequence == newest.sequence && p.frame.ready_at == newest.ready_at =>
            {
                p
            }
            Some(_) => {
                self.reset();
                Output::original(newest)
            }
        }
    }

    pub fn process(&mut self, frame: Frame, overlay: bool) -> Output {
        let rate = frame.frame_rate;
        // Never drain an obsolete original after another capture has arrived.
        self.pending = None;
        let (action, previous) = if self.enabled || overlay {
            self.cadence.observe(&frame)
        } else {
            if self.cadence.previous.is_some() {
                self.cadence = Cadence::default();
            }
            (Action::Original, None)
        };
        let output = match (self.enabled, self.options.generation) {
            (true, Generation::Motion) => previous
                .as_ref()
                .and_then(|prev| motion::interpolate(prev, &frame, &mut self.buffers)),
            // Called for every frame so the runtime starts before the first pair.
            (true, Generation::Nvidia) => {
                let image = self.nvidia.run(&frame, previous.as_ref(), frame.ready_at);
                if self.auto && self.nvidia.failed() {
                    // Chosen automatically: keep smoothing with Motion.
                    self.auto = false;
                    self.fell_back = true;
                    self.options.generation = Generation::Motion;
                }
                image
            }
            _ => None,
        };
        let Some(image) = output else {
            return Output::original(frame);
        };
        let slot = if let Action::Midpoint(Some(half)) = action {
            half
        } else {
            rate.time_of_frame(1)
        };
        let at = frame.ready_at + slot;
        if Instant::now() >= at {
            return Output::original(frame);
        }
        if matches!(action, Action::Midpoint(Some(_))) {
            self.pending = Some((at, frame));
        }
        Output {
            frame: image,
            generated: true,
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::capture::{ColorSpace, FrameRate};

    #[test]
    fn rtx_overlay_tracks_fruc_counters_only_while_enabled() {
        let mut effects = Effects::new(Options {
            generation: Generation::Nvidia,
        });
        effects.nvidia.late = 3;
        effects.nvidia.fallback = 7;
        assert_eq!(
            effects.rtx_status().as_deref(),
            Some("RTX WAITING  ·  Late 3  ·  Fallback 7")
        );
        effects.toggle();
        assert_eq!(effects.rtx_status(), None);
        effects.toggle();
        assert!(effects.rtx_status().is_some());
        assert_eq!(Effects::new(Options::default()).rtx_status(), None);
    }

    fn rate(fps: u32) -> FrameRate {
        FrameRate::new(fps, 1).unwrap()
    }

    fn sample(seq: u64, value: u8) -> Frame {
        Frame {
            sequence: seq,
            frame_rate: rate(60),
            width: 96,
            height: 72,
            format: PixelFormat::Nv12,
            data: vec![value; 96 * 72 * 3 / 2].into(),
            color: ColorSpace::BT709_LIMITED,
            ready_at: Instant::now(),
        }
    }

    fn bar(seq: u64, x: usize, at: Instant, rate: FrameRate) -> Frame {
        let mut frame = sample(seq, 16);
        frame.frame_rate = rate;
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
                let f = bar(
                    i,
                    24 + 8 * (image % 3) as usize,
                    start + r.time_of_frame(i),
                    r,
                );
                let expected = f.data.clone();
                let result = effects.process(f, true);
                effects.record_present(&result);
                assert!(std::sync::Arc::ptr_eq(&result.frame.data, &expected));
            }
            assert!(effects.status().contains(expected));
            assert_eq!(effects.generated, 0);
            assert!(effects.deadline().is_none());
            effects.process(sample(99, 16), false);
            assert!(effects.cadence.previous.is_none());
        }
    }

    #[test]
    fn paired_hdmi_schedules_midpoints_in_place_only() {
        let mut effects = Effects::new(Options {
            generation: Generation::Motion,
        });
        let r = rate(60);
        let start = Instant::now() + Duration::from_secs(2);
        for i in 0..8 {
            let x = 16 + 8 * (i as usize / 2);
            let f = bar(i, x, start + r.time_of_frame(i), r);
            let pixels = f.data.clone();
            let result = effects.process(f, false);
            effects.record_present(&result);
            let image = result.frame;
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
            let (action, prev) = cadence.observe(&sample(i as u64, v));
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
                    cadence
                        .observe(&Frame {
                            frame_rate: rate(fps),
                            ..sample(i, i as u8 * 10)
                        })
                        .0,
                    Action::Original
                );
            }
        }
    }

    #[test]
    fn skip_cuts_stills_gaps_and_format_changes() {
        let mut c = Cadence::default();
        let r = rate(30);
        let start = Instant::now();
        let make = |seq, v| Frame {
            frame_rate: r,
            ready_at: start + r.time_of_frame(seq),
            ..sample(seq, v)
        };
        for f in [make(0, 20), make(1, 20), make(2, 200), make(4, 180)] {
            assert_eq!(c.observe(&f).0, Action::Original);
        }
        let mut changed = make(5, 160);
        changed.width = 72;
        changed.height = 96;
        assert_eq!(c.observe(&changed).0, Action::Original);
        let mut late = changed;
        late.sequence += 1;
        late.ready_at += Duration::from_secs(2);
        assert_eq!(c.observe(&late).0, Action::Original);
        c.observe(&sample(9, 20));
        let switched = Frame {
            ready_at: Instant::now() + r.time_of_frame(1),
            ..make(10, 40)
        };
        assert_eq!(c.observe(&switched).0, Action::Original);
    }

    #[test]
    fn replacement_discards_prepared_midpoint_and_its_timer() {
        let mut effects = Effects::new(Options {
            generation: Generation::Motion,
        });
        let r = rate(30);
        let start = Instant::now() + Duration::from_secs(2);
        effects.process(bar(0, 24, start, r), false);
        assert!(effects.prepare_early());
        let preview = effects.process(bar(1, 32, start + r.time_of_frame(1), r), false);
        assert!(preview.generated && effects.deadline().is_some());
        let current = bar(2, 40, start + r.time_of_frame(2), r);
        let shown = effects.resolve(Some(preview), current.clone(), false);
        effects.record_present(&shown);
        assert_eq!(shown.frame.data, current.data);
        assert_eq!(effects.generated, 0);
        assert!(effects.deadline().is_none());
    }

    /// Feeds frames until `done` holds. NVIDIA fails on first use in tests
    /// because no FrameRushFruc.dll sits next to the test binary.
    fn run_until(effects: &mut Effects, done: impl Fn(&Effects) -> bool) {
        for seq in 0..400 {
            if done(effects) {
                return;
            }
            effects.process(sample(seq, 16), false);
            std::thread::sleep(Duration::from_millis(5));
        }
        panic!("condition not reached: {}", effects.status());
    }

    #[test]
    fn g_prefers_installed_nvidia_and_falls_back_to_motion() {
        let mut effects = Effects::new(Options::default());
        effects.toggle_with(false);
        assert!(effects.generation() == Generation::Motion);
        let mut effects = Effects::new(Options::default());
        effects.toggle_with(true);
        assert!(effects.generation() == Generation::Nvidia);
        run_until(&mut effects, |e| e.status().starts_with("FG MOTION"));
        assert!(
            effects
                .take_error()
                .unwrap()
                .ends_with("G uses Motion instead.")
        );
        // Off and on again stays with Motion.
        effects.toggle_with(true);
        effects.toggle_with(true);
        assert!(effects.generation() == Generation::Motion);
    }

    #[test]
    fn explicit_nvidia_reports_failure_without_switching() {
        let mut effects = Effects::new(Options {
            generation: Generation::Nvidia,
        });
        run_until(&mut effects, |e| e.status().contains("RTX UNAVAILABLE"));
        assert!(effects.status().starts_with("FG NVIDIA"));
        assert!(!effects.take_error().unwrap().contains("Motion"));
    }

    #[test]
    fn native_30_releases_original_once_and_cancels_on_reset() {
        let mut effects = Effects::new(Options::default());
        let rate = FrameRate::new(30_000, 1001).unwrap();
        effects.process(sample(0, 10), false);
        assert!(effects.deadline().is_none());
        effects.toggle_with(false);
        let start = Instant::now() + Duration::from_secs(1);
        let a = bar(1, 24, start, rate);
        let b = bar(2, 32, start + rate.time_of_frame(1), rate);
        effects.process(a, false);
        let midpoint = effects.process(b.clone(), false);
        effects.record_present(&midpoint);
        let at = b.ready_at + rate.time_of_frame(1) / 2;
        assert_eq!(effects.deadline(), Some(at));
        assert!(effects.take_due(at - Duration::from_millis(1)).is_none());
        assert_eq!(effects.take_due(at).unwrap().1.data, b.data);
        assert!(effects.take_due(at).is_none());
        assert_eq!(effects.generated, 1);
        let next = bar(3, 40, b.ready_at + rate.time_of_frame(1), rate);
        effects.process(next, false);
        assert!(effects.deadline().is_some());
        effects.reset();
        assert!(effects.deadline().is_none());
    }
}

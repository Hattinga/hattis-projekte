//! Window, input and the glue between capture, mailbox, renderer and audio.
//!
//! Threads:
//! * **main / event loop** (this file): window events, GPU upload and
//!   present, connection state. Woken by the capture thread through winit's
//!   event-loop proxy.
//! * **capture**: runs the [`VideoSource`] and publishes into the mailbox.
//!   It never waits for the renderer. A new one is started for every
//!   (re)connect; each carries a generation number so events of an old one
//!   cannot disturb the current connection.
//! * **audio**: see [`crate::audio`].

use std::sync::Arc;
use std::time::{Duration, Instant};

use winit::application::ApplicationHandler;
use winit::dpi::{LogicalSize, PhysicalPosition, PhysicalSize};
use winit::event::{ElementState, MouseButton, WindowEvent};
use winit::event_loop::{ActiveEventLoop, ControlFlow, EventLoop, EventLoopProxy};
use winit::keyboard::{Key, NamedKey};
use winit::monitor::MonitorHandle;
use winit::window::CursorIcon;
use winit::window::{Fullscreen, Window, WindowId};

use crate::audio::{AudioHandle, AudioOptions, AudioState, AudioStatus};
use crate::capture::synthetic::SyntheticSource;
use crate::capture::{
    CaptureEvent, CaptureHandle, DeviceSelector, Frame, Mailbox, ModeSelector, SourceError,
    SourceFactory, SourceInfo, VideoMode, VideoSource, spawn_capture,
};
use crate::cli::{SourceChoice, ViewerConfig};
use crate::effects::{Effects, Output};
use crate::error::AppError;
use crate::metrics::{Snapshot, ViewerMetrics};
use crate::platform;
use crate::render::{Renderer, RendererOptions};
use crate::settings::{Settings, WindowGeometry};
use crate::ui::{Action, Ui, View};

/// Statistics window and overlay refresh interval.
const STATS_INTERVAL: Duration = Duration::from_secs(1);
/// Every n-th statistics window is also written to the log at info level.
const LOG_EVERY: u32 = 5;
/// Re-present for overlay updates only if no frame was shown for this long,
/// so overlay refreshes never compete with live frames for a vsync slot.
const IDLE_REDRAW_AFTER: Duration = Duration::from_millis(250);
/// The overlay warns when an opened source delivered nothing for this long.
const NO_FRAMES_WARNING_AFTER: Duration = Duration::from_secs(2);
/// How long a toast (mute, volume, ...) stays visible.
const TOAST_DURATION: Duration = Duration::from_millis(2500);
/// Fullscreen hides the mouse pointer after it rested this long.
const CURSOR_HIDE_AFTER: Duration = Duration::from_secs(2);
/// Retry cadence while the device is not plugged in (cheap: opens nothing).
const NOT_FOUND_RETRY: Duration = Duration::from_secs(2);
/// "Busy" failures in a row after which retrying stops until R is pressed.
/// Each attempt on a blocked device can leave a stuck thread behind.
const MAX_BUSY_FAILURES: u32 = 3;
/// A connection that delivered frames this long resets the retry backoff.
const STABLE_AFTER: Duration = Duration::from_secs(10);
const VOLUME_STEP: u8 = 10;

pub fn run(config: ViewerConfig) -> Result<(), AppError> {
    let mut settings = Settings::load();
    if let Some(overlay) = config.overlay {
        settings.overlay = overlay;
    }
    if let Some(fullscreen) = config.fullscreen {
        settings.fullscreen = fullscreen;
    }
    if let Some(audio) = config.audio {
        settings.audio = audio;
    }
    if let Some(output) = &config.audio_output {
        settings.audio_output.clone_from(output);
    }
    let event_loop = EventLoop::<AppEvent>::with_user_event().build()?;
    let mut app = App::new(config, settings, event_loop.create_proxy());
    event_loop.run_app(&mut app)?;
    match app.fatal.take() {
        Some(err) => Err(err),
        None => Ok(()),
    }
}

/// A capture event tagged with the capture thread that sent it.
#[derive(Debug)]
pub struct AppEvent {
    generation: u64,
    event: CaptureEvent,
}

/// What the viewer tries to show.
#[derive(Debug, Clone)]
enum Target {
    Synthetic {
        mode: VideoMode,
        pairs: bool,
    },
    Device {
        selector: DeviceSelector,
        mode: ModeSelector,
    },
}

/// Connection state of the current target.
#[derive(Debug)]
enum Link {
    /// Nothing to show (device chooser open, nothing selected).
    Idle,
    /// Capture thread started, device not open yet.
    Connecting,
    /// Device open; `since` = when it opened.
    Live { since: Instant },
    /// Waiting to reconnect.
    Retrying {
        at: Instant,
        error: SourceErrorKind,
        message: String,
    },
    /// Gave up after repeated failures; R tries again.
    Stuck { message: String },
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum SourceErrorKind {
    NotFound,
    Busy,
    Other,
}

struct App {
    config: ViewerConfig,
    settings: Settings,
    proxy: EventLoopProxy<AppEvent>,
    mailbox: Arc<Mailbox<Frame>>,
    window: Option<Arc<Window>>,
    renderer: Option<Renderer>,

    target: Option<Target>,
    capture: Option<CaptureHandle>,
    /// Stopped capture threads still closing their device.
    retiring: Vec<CaptureHandle>,
    generation: u64,
    link: Link,
    attempts: u32,
    busy_failures: u32,
    source: Option<SourceInfo>,
    last_frame_at: Option<Instant>,

    audio: Option<AudioHandle>,
    /// Video device name the running audio belongs to.
    audio_for: Option<String>,
    last_audio_state: Option<AudioState>,

    /// Device names while the chooser is open.
    chooser: Option<Vec<String>>,
    ui: Ui,
    help: bool,
    pressed: Option<Action>,
    controls: bool,
    toast: Option<(Vec<String>, Instant)>,
    /// Last position and size outside fullscreen, for the settings.
    windowed: Option<WindowGeometry>,
    cursor_hidden: bool,
    last_mouse_move: Instant,
    alt_down: bool,

    metrics: ViewerMetrics,
    effects: Effects,
    last_snapshot: Option<Snapshot>,
    stats_windows: u32,
    started: Instant,
    next_tick: Instant,
    last_present: Option<Instant>,
    fatal: Option<AppError>,
}

impl App {
    fn new(config: ViewerConfig, settings: Settings, proxy: EventLoopProxy<AppEvent>) -> Self {
        let now = Instant::now();
        Self {
            effects: Effects::new(config.effects),
            config,
            windowed: settings.window,
            settings,
            proxy,
            mailbox: Arc::new(Mailbox::new()),
            window: None,
            renderer: None,
            target: None,
            capture: None,
            retiring: Vec::new(),
            generation: 0,
            link: Link::Idle,
            attempts: 0,
            busy_failures: 0,
            source: None,
            last_frame_at: None,
            audio: None,
            audio_for: None,
            last_audio_state: None,
            chooser: None,
            ui: Ui::new(),
            help: false,
            pressed: None,
            controls: true,
            toast: None,
            cursor_hidden: false,
            last_mouse_move: now,
            alt_down: false,
            metrics: ViewerMetrics::new(now),
            last_snapshot: None,
            stats_windows: 0,
            started: now,
            next_tick: now + STATS_INTERVAL,
            last_present: None,
            fatal: None,
        }
    }

    fn start(&mut self, event_loop: &ActiveEventLoop) -> Result<(), AppError> {
        let mut attributes = Window::default_attributes()
            .with_title("FrameRush")
            .with_theme(Some(winit::window::Theme::Dark))
            .with_inner_size(LogicalSize::new(1280.0, 720.0))
            .with_min_inner_size(LogicalSize::new(320.0, 180.0));
        // Restore the last window position only if it is still on a monitor
        // (monitors may have been rearranged or unplugged).
        let saved_monitor = self
            .settings
            .window
            .and_then(|g| monitor_at(event_loop, g.x, g.y).map(|m| (g, m)));
        if let Some((g, _)) = &saved_monitor {
            attributes = attributes
                .with_position(PhysicalPosition::new(g.x, g.y))
                .with_inner_size(PhysicalSize::new(g.width, g.height));
        }
        attributes = attributes.with_maximized(self.settings.maximized);
        if self.settings.fullscreen {
            let monitor = saved_monitor.map(|(_, m)| m);
            attributes = attributes.with_fullscreen(Some(Fullscreen::Borderless(monitor)));
        }
        let window = Arc::new(event_loop.create_window(attributes)?);
        platform::set_window_icon(&window);
        let renderer = Renderer::new(
            Arc::clone(&window),
            &RendererOptions {
                present_mode: self.config.present_mode,
                frame_latency: self.config.frame_latency,
            },
        )?;
        self.cursor_hidden = window.fullscreen().is_some();
        window.set_cursor_visible(!self.cursor_hidden);
        self.window = Some(window);
        self.renderer = Some(renderer);
        platform::keep_display_awake(true);

        self.target = match &self.config.source {
            SourceChoice::Synthetic { pairs } => Some(Target::Synthetic {
                mode: self.config.mode,
                pairs: *pairs,
            }),
            SourceChoice::Device { device, mode } => Some(Target::Device {
                selector: device.clone(),
                mode: mode.clone(),
            }),
            SourceChoice::Auto { mode } => {
                self.settings.device.clone().map(|name| Target::Device {
                    selector: DeviceSelector::Name(name),
                    mode: mode.clone(),
                })
            }
        };
        if self.target.is_some() {
            self.connect();
        } else {
            self.open_chooser();
        }
        self.started = Instant::now();
        self.metrics = ViewerMetrics::new(self.started);
        self.next_tick = self.started + STATS_INTERVAL;
        Ok(())
    }

    /// Starts a capture thread for the current target (replacing any).
    fn connect(&mut self) {
        let Some(target) = self.target.clone() else {
            return;
        };
        self.retire_capture();
        self.generation += 1;
        let generation = self.generation;
        let proxy = self.proxy.clone();
        let notify = move |event| proxy.send_event(AppEvent { generation, event }).is_ok();
        match spawn_capture(source_factory(&target), Arc::clone(&self.mailbox), notify) {
            Ok(handle) => {
                self.capture = Some(handle);
                self.link = Link::Connecting;
            }
            Err(err) => {
                tracing::error!(%err, "cannot start the capture thread");
                self.schedule_retry(
                    SourceErrorKind::Other,
                    format!("cannot start capture: {err}"),
                );
            }
        }
        self.source = None;
        self.last_frame_at = None;
        if let Some(window) = &self.window {
            window.set_title(&format!("FrameRush - {}", target_label(&target)));
        }
        self.overlay_changed();
    }

    fn retire_capture(&mut self) {
        self.effects.reset();
        if let Some(handle) = self.capture.take() {
            handle.request_stop();
            self.retiring.push(handle);
        }
    }

    fn schedule_retry(&mut self, kind: SourceErrorKind, message: String) {
        let delay = match kind {
            SourceErrorKind::NotFound => NOT_FOUND_RETRY,
            SourceErrorKind::Busy | SourceErrorKind::Other => {
                self.attempts += 1;
                // 2, 4, 8, 10, 10, ... seconds
                Duration::from_secs((2u64 << self.attempts.min(3).saturating_sub(1)).min(10))
            }
        };
        self.link = Link::Retrying {
            at: Instant::now() + delay,
            error: kind,
            message,
        };
    }

    fn on_source_failed(&mut self, err: SourceError) {
        tracing::error!(%err, "video source failed");
        self.retire_capture();
        self.source = None;
        let message = short(&err.to_string(), 110);
        match err {
            SourceError::NotFound(_) => {
                self.busy_failures = 0;
                self.schedule_retry(SourceErrorKind::NotFound, message);
            }
            SourceError::Busy(_) => {
                self.busy_failures += 1;
                if self.busy_failures >= MAX_BUSY_FAILURES {
                    self.link = Link::Stuck { message };
                } else {
                    self.schedule_retry(SourceErrorKind::Busy, message);
                }
            }
            // Retrying cannot fix a mode the device does not offer.
            SourceError::UnsupportedMode(_) => self.link = Link::Stuck { message },
            SourceError::Device(_) => self.schedule_retry(SourceErrorKind::Other, message),
        }
        self.overlay_changed();
    }

    fn on_source_opened(&mut self, info: SourceInfo) {
        self.effects.reset();
        tracing::info!(name = %info.name, mode = %info.mode, "source opened");
        self.link = Link::Live {
            since: Instant::now(),
        };
        self.busy_failures = 0;
        if matches!(self.target, Some(Target::Device { .. })) {
            if self.settings.device.as_deref() != Some(info.name.as_str()) {
                self.settings.device = Some(info.name.clone());
                self.settings.save();
            }
            self.ensure_audio(&info.name);
            if let Some(window) = &self.window {
                window.set_title(&format!("FrameRush - {}", info.name));
            }
        }
        self.controls = true;
        self.last_mouse_move = Instant::now();
        let title = info.name.clone();
        let mode = info.mode.to_string();
        self.source = Some(info);
        self.show_toast(vec![title, mode]);
    }

    /// (Re)starts audio monitoring for `device` if enabled and not running.
    fn ensure_audio(&mut self, device: &str) {
        if !self.settings.audio || self.audio_for.as_deref() == Some(device) {
            return;
        }
        self.stop_audio();
        match AudioHandle::start(AudioOptions {
            video_device: device.to_string(),
            output: self.settings.audio_output.clone(),
            volume: self.settings.volume,
            muted: self.settings.muted,
        }) {
            Ok(handle) => {
                self.audio = Some(handle);
                self.audio_for = Some(device.to_string());
            }
            Err(err) => tracing::error!(%err, "cannot start the audio thread"),
        }
    }

    fn stop_audio(&mut self) {
        // Dropping asks the thread to stop without blocking the window.
        self.audio = None;
        self.audio_for = None;
        self.last_audio_state = None;
    }

    /// Always acquire before take. A cheap Arc preview lets effects run
    /// before the FIFO wait while the mailbox still coalesces new arrivals.
    fn on_frame_ready(&mut self) {
        // Per the mailbox contract every wake-up takes exactly once, also on
        // paths that cannot present, so the next frame triggers a new wake.
        let Some(renderer) = self.renderer.as_mut() else {
            drop(self.mailbox.take());
            return;
        };
        let preview = if renderer.configured() && self.effects.prepare_early() {
            self.mailbox
                .peek()
                .map(|f| self.effects.process(f, self.settings.overlay))
        } else {
            None
        };
        let target = renderer.acquire();
        let taken_at = Instant::now();
        let Some(frame) = self.mailbox.take() else {
            tracing::warn!("wake-up without a frame (mailbox contract violated)");
            // Present the current image: see `show_original` on dropped images.
            if let Some(target) = target {
                renderer.draw_and_present(target, true);
            }
            return;
        };
        self.last_frame_at = Some(taken_at);
        let Some(target) = target else {
            self.effects.reset();
            self.metrics.record_not_shown(frame.sequence);
            return;
        };
        // Media Foundation can renegotiate the format without reconnecting.
        if let Some(info) = &mut self.source {
            info.mode = VideoMode {
                width: frame.width,
                height: frame.height,
                frame_rate: frame.frame_rate,
                format: frame.format,
            };
        }
        let output = self.effects.resolve(preview, frame, self.settings.overlay);
        self.effects.record_present(&output);
        let frame = output.frame;
        renderer.upload_frame(&frame);
        // wgpu has staged its own copy. Let capture reuse these bytes
        // even if presentation blocks on the display.
        drop(frame.data);
        renderer.draw_and_present(target, true);
        let presented_at = Instant::now();
        self.metrics
            .record_shown(frame.sequence, frame.ready_at, taken_at, presented_at);
        self.last_present = Some(presented_at);
    }

    /// Only native 30 fps needs a second presentation. Never consume a
    /// mailbox wake here, and prefer new capture over a late timer.
    ///
    /// That preference ends at `acquire`: every acquired image is presented.
    /// On DX12 a dropped image leaves the frame-latency waitable unsignalled,
    /// so the next acquire blocks for wgpu's one-second timeout.
    fn show_original(&mut self, frame: Frame) {
        if self.mailbox.stats().pending {
            return;
        }
        let Some(renderer) = self.renderer.as_mut() else {
            return;
        };
        let Some(target) = renderer.acquire() else {
            self.effects.reset();
            return;
        };
        let output = Output::original(frame);
        renderer.upload_frame(&output.frame);
        renderer.draw_and_present(target, true);
        let presented = Instant::now();
        self.effects.record_present(&output);
        self.metrics
            .record_present(output.frame.ready_at, presented);
        self.last_present = Some(presented);
    }

    /// Re-presents the current texture (resize, expose, overlay change).
    /// Does not touch the mailbox.
    fn redraw(&mut self) {
        if let Some(renderer) = self.renderer.as_mut()
            && let Some(target) = renderer.acquire()
        {
            renderer.draw_and_present(target, true);
            self.last_present = Some(Instant::now());
        }
    }

    /// Rebuilds the overlay; presents it at once unless live frames will.
    fn overlay_changed(&mut self) {
        self.refresh_overlay();
        let idle = self
            .last_present
            .is_none_or(|t| t.elapsed() > IDLE_REDRAW_AFTER);
        if idle {
            self.redraw();
        }
    }

    fn tick(&mut self, now: Instant) {
        let snapshot = self.metrics.snapshot(now, self.mailbox.stats());
        self.stats_windows += 1;
        let line = log_line(&snapshot);
        if self.stats_windows.is_multiple_of(LOG_EVERY) {
            tracing::info!("{line}");
        } else {
            tracing::debug!("{line}");
        }
        self.last_snapshot = Some(snapshot);

        self.retiring.retain_mut(|handle| !handle.try_join());
        if let Link::Live { since } = self.link
            && since.elapsed() >= STABLE_AFTER
            && self
                .last_frame_at
                .is_some_and(|t| t.elapsed() < STABLE_AFTER)
        {
            self.attempts = 0;
        }
        if self.toast.as_ref().is_some_and(|(_, until)| now >= *until) {
            self.toast = None;
        }
        self.watch_audio();
        if let Some(err) = self.effects.take_error() {
            self.show_toast(vec!["NVIDIA effects unavailable".into(), err]);
        }
        self.controls = self.controls_visible(now);
        self.overlay_changed();
    }

    /// Toasts audio problems once, when the state changes.
    fn watch_audio(&mut self) {
        let Some(status) = self.audio.as_ref().map(AudioHandle::status) else {
            return;
        };
        if self.last_audio_state.as_ref() == Some(&status.state) {
            return;
        }
        match &status.state {
            AudioState::NoInput { wanted } => self.show_toast(vec![
                "Video only".into(),
                format!("No matching audio input for {wanted}"),
            ]),
            AudioState::Playing { output, .. } => {
                self.show_toast(vec!["Audio connected".into(), output.clone()])
            }
            AudioState::Retrying(_) | AudioState::Starting => {}
        }
        self.last_audio_state = Some(status.state);
    }

    fn controls_visible(&self, now: Instant) -> bool {
        now.saturating_duration_since(self.last_mouse_move) < CURSOR_HIDE_AFTER
            || self.pressed.is_some()
    }

    fn refresh_overlay(&mut self) {
        let status = self.status_lines();
        let (Some(renderer), Some(window)) = (&mut self.renderer, &self.window) else {
            return;
        };
        let size = window.inner_size();
        let audio = if self.settings.overlay {
            audio_lines(
                self.audio.as_ref().map(AudioHandle::status).as_ref(),
                &self.settings,
                matches!(self.target, Some(Target::Device { .. })),
            )
        } else {
            Vec::new()
        };
        let layers = self.ui.render(
            size.width,
            size.height,
            window.scale_factor() as f32,
            View {
                source: self.source.as_ref(),
                snapshot: self.last_snapshot.as_ref(),
                settings: &self.settings,
                renderer: renderer.info(),
                effects: &self.effects,
                picker: self.chooser.as_deref(),
                can_close: self.target.is_some(),
                help: self.help,
                controls: self.controls,
                status: &status,
                toast: self
                    .toast
                    .as_ref()
                    .map_or(&[], |(lines, _)| lines.as_slice()),
                audio: &audio,
            },
        );
        renderer.set_overlays(layers);
        window.set_cursor(if self.ui.focus().is_some() {
            CursorIcon::Pointer
        } else {
            CursorIcon::Default
        });
        let hide = window.fullscreen().is_some()
            && self.chooser.is_none()
            && !self.help
            && status.is_empty()
            && !self.controls;
        if self.cursor_hidden != hide {
            self.cursor_hidden = hide;
            window.set_cursor_visible(!hide);
        }
    }

    fn status_lines(&self) -> Vec<String> {
        let name = self.target.as_ref().map_or_else(String::new, target_label);
        match &self.link {
            Link::Idle => Vec::new(),
            Link::Connecting => vec!["Connecting…".into(), name],
            Link::Retrying {
                error: SourceErrorKind::NotFound,
                ..
            } => vec![
                "Waiting for a capture device".into(),
                name,
                "Reconnect the USB card or choose another source.".into(),
            ],
            Link::Retrying { at, message, .. } => vec![
                format!(
                    "Reconnecting in {} s",
                    at.saturating_duration_since(Instant::now()).as_secs() + 1
                ),
                message.clone(),
            ],
            Link::Stuck { message } => vec![
                "Camera unavailable".into(),
                message.clone(),
                "Close other camera apps or reconnect the card.".into(),
            ],
            Link::Live { since } => {
                let silent = self.last_frame_at.unwrap_or(*since).elapsed();
                if silent >= NO_FRAMES_WARNING_AFTER {
                    vec![
                        format!("No picture for {} s", silent.as_secs()),
                        name,
                        "Check camera access and other apps using the card.".into(),
                    ]
                } else {
                    Vec::new()
                }
            }
        }
    }

    fn show_toast(&mut self, lines: Vec<String>) {
        self.toast = Some((lines, Instant::now() + TOAST_DURATION));
        self.overlay_changed();
    }

    fn open_chooser(&mut self) {
        #[cfg(windows)]
        let names = crate::capture::media_foundation::list_device_names().unwrap_or_else(|err| {
            tracing::error!(%err, "cannot list capture devices");
            Vec::new()
        });
        #[cfg(not(windows))]
        let names = Vec::new();
        self.ui.page = 0;
        self.help = false;
        self.toast = None;
        self.chooser = Some(names);
        self.overlay_changed();
    }

    fn choose(&mut self, index: usize) {
        let Some(name) = self
            .chooser
            .as_ref()
            .and_then(|names| names.get(index).cloned())
        else {
            return;
        };
        self.chooser = None;
        let mode = match &self.config.source {
            SourceChoice::Auto { mode } | SourceChoice::Device { mode, .. } => mode.clone(),
            SourceChoice::Synthetic { .. } => ModeSelector::Best,
        };
        self.target = Some(Target::Device {
            selector: DeviceSelector::Name(name.clone()),
            mode,
        });
        if self.audio_for.as_deref() != Some(name.as_str()) {
            self.stop_audio();
        }
        self.attempts = 0;
        self.busy_failures = 0;
        self.connect();
    }

    fn toggle_fullscreen(&mut self) {
        let Some(window) = &self.window else {
            return;
        };
        let next = match window.fullscreen() {
            Some(_) => None,
            None => Some(Fullscreen::Borderless(None)),
        };
        tracing::info!(fullscreen = next.is_some(), "toggle fullscreen");
        self.settings.fullscreen = next.is_some();
        window.set_fullscreen(next);
        self.overlay_changed();
    }

    fn set_volume(&mut self, volume: u8) {
        self.settings.volume = volume.min(100);
        self.settings.muted = false;
        if let Some(audio) = &self.audio {
            audio.set_muted(false);
            audio.set_volume(self.settings.volume);
        }
        self.show_toast(vec![format!("Volume  {}%", self.settings.volume)]);
    }

    fn toggle_mute(&mut self) {
        if self.settings.volume == 0 {
            self.set_volume(VOLUME_STEP);
            return;
        }
        self.settings.muted = !self.settings.muted;
        if let Some(audio) = &self.audio {
            audio.set_muted(self.settings.muted);
        }
        let text = if self.settings.muted {
            "Audio muted".to_string()
        } else {
            format!("Audio on  ·  {}%", self.settings.volume)
        };
        self.show_toast(vec![text]);
    }

    fn activate(&mut self, action: Action) {
        match action {
            Action::Picker | Action::Refresh => self.open_chooser(),
            Action::Select(index) => self.choose(index),
            Action::Test => {
                self.chooser = None;
                self.stop_audio();
                self.target = Some(Target::Synthetic {
                    mode: ViewerConfig::default().mode,
                    pairs: true,
                });
                self.busy_failures = 0;
                self.attempts = 0;
                self.connect();
            }
            Action::Dismiss => {
                if self.help {
                    self.help = false;
                } else if self.target.is_some() {
                    self.chooser = None;
                }
                self.overlay_changed();
            }
            Action::Retry => {
                self.busy_failures = 0;
                self.connect();
            }
            Action::PrevPage | Action::NextPage => {
                if action == Action::NextPage {
                    self.ui.page += 1;
                } else {
                    self.ui.page = self.ui.page.saturating_sub(1);
                }
                self.overlay_changed();
            }
            Action::Volume(volume) => self.set_volume(volume),
            Action::Mute => self.toggle_mute(),
            Action::Motion => {
                self.effects.toggle();
                let mode = match self.effects.generation() {
                    crate::effects::Generation::Off => "Frame generation off",
                    crate::effects::Generation::Nvidia => "Frame generation  ·  NVIDIA",
                    crate::effects::Generation::Motion => "Frame generation  ·  Motion",
                };
                self.show_toast(vec![mode.into()]);
            }
            Action::Stats | Action::HideStats => {
                self.settings.overlay = action == Action::Stats && !self.settings.overlay;
                self.overlay_changed();
            }
            Action::Help => {
                self.help = !self.help;
                self.overlay_changed();
            }
            Action::Fullscreen => self.toggle_fullscreen(),
        }
    }

    fn on_key(&mut self, key: &Key, repeat: bool) {
        if self.help {
            if !repeat && matches!(key, Key::Named(NamedKey::F1 | NamedKey::Escape)) {
                self.activate(Action::Dismiss);
            }
            return;
        }
        if self.chooser.is_some()
            && matches!(key, Key::Named(NamedKey::PageUp | NamedKey::PageDown))
        {
            self.activate(if matches!(key, Key::Named(NamedKey::PageUp)) {
                Action::PrevPage
            } else {
                Action::NextPage
            });
            return;
        }
        let digit = match key {
            Key::Character(c) => c.chars().next().and_then(|c| c.to_digit(10)),
            _ => None,
        };
        if let (Some(d), true) = (digit, self.chooser.is_some())
            && d >= 1
            && !repeat
        {
            if let Some(index) = self.ui.number(d as usize) {
                self.choose(index);
            }
            return;
        }
        let character = |s: &str| matches!(key, Key::Character(c) if c.eq_ignore_ascii_case(s));
        match key {
            Key::Named(NamedKey::ArrowUp) => {
                self.set_volume(self.settings.volume.saturating_add(VOLUME_STEP));
            }
            Key::Named(NamedKey::ArrowDown) => {
                self.set_volume(self.settings.volume.saturating_sub(VOLUME_STEP));
            }
            _ if character("+") || character("=") => {
                self.set_volume(self.settings.volume.saturating_add(VOLUME_STEP));
            }
            _ if character("-") => {
                self.set_volume(self.settings.volume.saturating_sub(VOLUME_STEP));
            }
            _ if repeat => {}
            Key::Named(NamedKey::F11) => self.toggle_fullscreen(),
            Key::Named(NamedKey::Enter) if self.alt_down => self.toggle_fullscreen(),
            Key::Named(NamedKey::Escape) => {
                if self.chooser.is_some() && self.target.is_some() {
                    self.chooser = None;
                    self.overlay_changed();
                } else if self
                    .window
                    .as_ref()
                    .is_some_and(|w| w.fullscreen().is_some())
                {
                    self.toggle_fullscreen();
                }
            }
            Key::Named(NamedKey::F1) => self.activate(Action::Help),
            _ if character("m") => self.activate(Action::Mute),
            _ if character("g") => self.activate(Action::Motion),
            _ if character("o") => self.activate(Action::Stats),
            _ if character("d") => self.activate(Action::Picker),
            _ if character("t") && self.chooser.is_some() => self.activate(Action::Test),
            _ if character("r") => {
                if matches!(self.link, Link::Retrying { .. } | Link::Stuck { .. }) {
                    self.busy_failures = 0;
                    self.connect();
                }
            }
            _ => {}
        }
    }

    fn shutdown(&mut self) {
        if let Some(window) = &self.window
            && window.fullscreen().is_none()
        {
            // Maximized: keep the normal geometry for un-maximizing later.
            self.settings.maximized = window.is_maximized();
            if !self.settings.maximized
                && let (Ok(pos), size) = (window.outer_position(), window.inner_size())
            {
                self.windowed = Some(WindowGeometry {
                    x: pos.x,
                    y: pos.y,
                    width: size.width,
                    height: size.height,
                });
            }
        }
        self.settings.window = self.windowed;
        self.settings.save();

        if let Some(mut audio) = self.audio.take() {
            audio.stop();
        }
        if let Some(mut capture) = self.capture.take() {
            capture.stop();
        }
        for handle in &self.retiring {
            handle.request_stop();
        }
        platform::keep_display_awake(false);
        let s = self.metrics.snapshot(Instant::now(), self.mailbox.stats());
        tracing::info!(
            runtime_s = format!("{:.1}", self.started.elapsed().as_secs_f64()),
            published = s.total_published,
            shown = s.total_shown,
            dropped_mailbox = s.dropped_mailbox,
            dropped_source = s.dropped_source,
            not_shown = s.not_shown,
            generated = self.effects.generated,
            effects = %self.effects.status(),
            "final statistics"
        );
    }

    /// When the event loop must wake up next.
    fn next_wake(&self) -> Instant {
        let mut wake = self.next_tick;
        if self.controls && self.pressed.is_none() {
            wake = wake.min(self.last_mouse_move + CURSOR_HIDE_AFTER);
        }
        if let Some(at) = self.effects.deadline() {
            wake = wake.min(at);
        }
        if let Link::Retrying { at, .. } = self.link {
            wake = wake.min(at);
        }
        if let Some((_, until)) = &self.toast {
            wake = wake.min(*until);
        }
        wake
    }
}

impl ApplicationHandler<AppEvent> for App {
    fn resumed(&mut self, event_loop: &ActiveEventLoop) {
        if self.window.is_some() {
            return;
        }
        if let Err(err) = self.start(event_loop) {
            self.fatal = Some(err);
            event_loop.exit();
        }
    }

    fn user_event(&mut self, _event_loop: &ActiveEventLoop, event: AppEvent) {
        let current = event.generation == self.generation;
        match event.event {
            // Always take: the mailbox contract needs one take per wake, even
            // if an old capture thread sent it.
            CaptureEvent::FrameReady => self.on_frame_ready(),
            CaptureEvent::Opened(info) if current => self.on_source_opened(info),
            CaptureEvent::Failed(err) if current => self.on_source_failed(err),
            CaptureEvent::Opened(_) | CaptureEvent::Failed(_) => {
                tracing::debug!("event from a replaced capture thread ignored");
            }
        }
    }

    fn window_event(&mut self, event_loop: &ActiveEventLoop, _id: WindowId, event: WindowEvent) {
        match event {
            WindowEvent::CloseRequested => event_loop.exit(),
            WindowEvent::Resized(size) => {
                if let Some(renderer) = self.renderer.as_mut() {
                    renderer.resize(size);
                }
                if let Some(window) = &self.window
                    && window.fullscreen().is_none()
                    && !window.is_maximized()
                    && size.width > 0
                    && size.height > 0
                    && let Some(g) = &mut self.windowed
                {
                    g.width = size.width;
                    g.height = size.height;
                }
                self.refresh_overlay();
                self.redraw();
            }
            WindowEvent::ScaleFactorChanged { .. } => self.overlay_changed(),
            WindowEvent::Moved(pos) => {
                if let Some(window) = &self.window
                    && window.fullscreen().is_none()
                    && !window.is_maximized()
                {
                    let size = window.inner_size();
                    self.windowed = Some(WindowGeometry {
                        x: pos.x,
                        y: pos.y,
                        width: size.width,
                        height: size.height,
                    });
                }
            }
            WindowEvent::CursorMoved { position, .. } => {
                self.last_mouse_move = Instant::now();
                let changed = self
                    .ui
                    .move_pointer(Some((position.x as f32, position.y as f32)));
                let refresh = changed || !self.controls;
                self.controls = true;
                if let (Some(Action::Volume(_)), Some(Action::Volume(value))) =
                    (self.pressed, self.ui.focus())
                    && self.settings.volume != value
                {
                    self.set_volume(value);
                } else if refresh {
                    self.overlay_changed();
                }
            }
            WindowEvent::CursorLeft { .. } | WindowEvent::Focused(false) => {
                self.pressed = None;
                if self.ui.move_pointer(None) {
                    self.overlay_changed();
                }
            }
            WindowEvent::MouseInput {
                button: MouseButton::Left,
                state,
                ..
            } => {
                let hit = self.ui.focus();
                if state.is_pressed() {
                    self.pressed = hit;
                    if let Some(Action::Volume(volume)) = hit {
                        self.set_volume(volume);
                    }
                } else if let Some(action) = self.pressed.take()
                    && Some(action) == hit
                    && !matches!(action, Action::Volume(_))
                {
                    self.activate(action);
                }
            }
            WindowEvent::RedrawRequested => self.redraw(),
            WindowEvent::ModifiersChanged(modifiers) => self.alt_down = modifiers.state().alt_key(),
            WindowEvent::KeyboardInput { event, .. } if event.state == ElementState::Pressed => {
                self.on_key(&event.logical_key, event.repeat);
            }
            _ => {}
        }
    }

    fn about_to_wait(&mut self, event_loop: &ActiveEventLoop) {
        if event_loop.exiting() {
            return;
        }
        let now = Instant::now();
        let deadline = self.config.exit_after.map(|limit| self.started + limit);
        if deadline.is_some_and(|d| now >= d) {
            tracing::info!("--exit-after reached");
            event_loop.exit();
            return;
        }
        if let Link::Retrying { at, .. } = self.link
            && now >= at
        {
            self.connect();
        }
        if let Some((_, frame)) = self.effects.take_due(now) {
            self.show_original(frame);
        }
        if now >= self.next_tick {
            self.tick(now);
            self.next_tick = now + STATS_INTERVAL;
        } else {
            let visible = self.controls_visible(now);
            let expired = self.toast.as_ref().is_some_and(|(_, until)| now >= *until);
            if expired {
                self.toast = None;
            }
            if expired || visible != self.controls {
                self.controls = visible;
                self.overlay_changed();
            }
        }
        let wake = deadline.map_or(self.next_wake(), |d| d.min(self.next_wake()));
        event_loop.set_control_flow(ControlFlow::WaitUntil(wake));
    }

    fn exiting(&mut self, _event_loop: &ActiveEventLoop) {
        self.shutdown();
    }
}

/// Creates the target's source on the capture thread.
fn source_factory(target: &Target) -> SourceFactory {
    match target {
        Target::Synthetic { mode, pairs } => {
            let (mode, pairs) = (*mode, *pairs);
            Box::new(move || {
                Ok(Box::new(SyntheticSource::new(mode)?.with_pairs(pairs)) as Box<dyn VideoSource>)
            })
        }
        #[cfg(windows)]
        Target::Device { selector, mode } => {
            let (selector, mode) = (selector.clone(), mode.clone());
            Box::new(move || {
                use crate::capture::media_foundation::{MediaFoundationSource, ReaderOptions};
                let source =
                    MediaFoundationSource::open(&selector, &mode, ReaderOptions::from_env())?;
                Ok(Box::new(source) as Box<dyn VideoSource>)
            })
        }
        #[cfg(not(windows))]
        Target::Device { .. } => Box::new(|| {
            Err(SourceError::Device(
                "capture devices need Media Foundation (Windows)".into(),
            ))
        }),
    }
}

fn target_label(target: &Target) -> String {
    match target {
        Target::Synthetic { .. } => "TEST PATTERN".into(),
        Target::Device {
            selector: DeviceSelector::Name(name),
            ..
        } => name.clone(),
        Target::Device {
            selector: DeviceSelector::Index(i),
            ..
        } => format!("DEVICE #{i}"),
    }
}

/// The monitor that contains the point, if any.
fn monitor_at(event_loop: &ActiveEventLoop, x: i32, y: i32) -> Option<MonitorHandle> {
    // Test a point a little inside the window's top-left corner.
    let (px, py) = (i64::from(x) + 50, i64::from(y) + 20);
    event_loop.available_monitors().find(|m| {
        let pos = m.position();
        let size = m.size();
        let (mx, my) = (i64::from(pos.x), i64::from(pos.y));
        px >= mx && py >= my && px < mx + i64::from(size.width) && py < my + i64::from(size.height)
    })
}

/// Cuts `text` to at most `max` characters, marking the cut.
fn short(text: &str, max: usize) -> String {
    if text.chars().count() <= max {
        text.to_string()
    } else {
        let mut cut: String = text.chars().take(max.saturating_sub(3)).collect();
        cut.push_str("...");
        cut
    }
}

fn ms(d: Option<Duration>) -> String {
    d.map_or_else(
        || "-".into(),
        |d| format!("{:.1}", d.as_secs_f64() * 1000.0),
    )
}

fn log_line(s: &Snapshot) -> String {
    format!(
        "in {:.1} fps, shown {:.1} fps | drops: mailbox {} source {} not-shown {} | ready->present avg {} max {} ms | present interval min {} max {} ms",
        s.input_fps,
        s.shown_fps,
        s.dropped_mailbox,
        s.dropped_source,
        s.not_shown,
        ms(s.ready_to_present.mean()),
        ms(s.ready_to_present.max()),
        ms(s.present_interval.min()),
        ms(s.present_interval.max()),
    )
}

fn audio_lines(audio: Option<&AudioStatus>, settings: &Settings, device: bool) -> Vec<String> {
    if !device {
        return vec!["Test pattern  ·  No audio".into()];
    }
    let Some(status) = audio else {
        return vec![
            if settings.audio {
                "Waiting for audio"
            } else {
                "Audio off  ·  Use --audio to enable"
            }
            .into(),
        ];
    };
    let volume = if settings.muted {
        "Muted".into()
    } else {
        format!("{}%", settings.volume)
    };
    match &status.state {
        AudioState::Starting => vec!["Starting audio…".into()],
        AudioState::NoInput { wanted } => vec![format!("No audio input for {wanted}")],
        AudioState::Retrying(err) => vec![format!("Retrying audio  ·  {err}")],
        AudioState::Playing {
            output,
            sample_rate,
            ..
        } => {
            let stats = status.stats;
            vec![
                format!("{volume}  ·  {} Hz  ·  {output}", sample_rate),
                format!(
                    "{:.0} ms buffer  ·  {} underruns  ·  Drift −{} / +{}",
                    status.buffer_ms, stats.underruns, stats.dropped, stats.inserted
                ),
            ]
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn long_texts_are_cut() {
        assert_eq!(short("abc", 5), "abc");
        assert_eq!(short("abcdefgh", 6), "abc...");
    }
}

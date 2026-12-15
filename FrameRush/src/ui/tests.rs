use super::*;
use crate::capture::{
    ColorSpace, Frame, FrameRate, PixelFormat, VideoMode, synthetic::SyntheticSource,
};
use crate::effects::Options;
use std::time::Instant;

struct Fixture {
    source: SourceInfo,
    renderer: RendererInfo,
    settings: Settings,
    effects: Effects,
    audio: Vec<String>,
}

impl Fixture {
    fn new() -> Self {
        Self {
            source: SourceInfo {
                name: "Synthetic test pattern".into(),
                mode: VideoMode {
                    width: 1920,
                    height: 1080,
                    frame_rate: FrameRate::new(60, 1).unwrap(),
                    format: PixelFormat::Nv12,
                },
            },
            renderer: RendererInfo {
                adapter: "AMD Radeon Graphics".into(),
                backend: "DX12".into(),
                present_mode: wgpu::PresentMode::Fifo,
                frame_latency: 1,
                surface_format: wgpu::TextureFormat::Bgra8Unorm,
            },
            settings: Settings {
                overlay: true,
                volume: 70,
                ..Settings::default()
            },
            effects: Effects::new(Options::default()),
            audio: vec!["Test pattern  ·  No audio".into()],
        }
    }

    fn view(&self) -> View<'_> {
        View {
            renderer: &self.renderer,
            settings: &self.settings,
            effects: &self.effects,
            source: Some(&self.source),
            snapshot: None,
            audio: &self.audio,
            toast: &[],
            status: &[],
            picker: None,
            can_close: true,
            help: false,
            controls: true,
        }
    }
}

fn inside(layers: &[Layer], w: u32, h: u32) {
    for layer in layers {
        assert!(layer.x + layer.pixels.width() <= w);
        assert!(layer.y + layer.pixels.height() <= h);
    }
}

#[test]
fn picker_supports_paging_shortcuts_and_pointer_at_multiple_scales() {
    let mut ui = Ui::new();
    let data = Fixture::new();
    let names: Vec<_> = (0..12).map(|i| format!("HDMI {i}")).collect();
    for (w, h, dpi) in [
        (320, 180, 1.),
        (390, 360, 1.),
        (768, 500, 1.25),
        (1440, 900, 1.),
        (2560, 1440, 2.),
    ] {
        let picker = || View {
            picker: Some(&names),
            ..data.view()
        };
        ui.page = 0;
        inside(&ui.render(w, h, dpi, picker()), w, h);
        let count = ui.per_page;
        let hit = ui
            .hits
            .iter()
            .find(|r| r.action == Action::Select(0))
            .unwrap();
        let [x, y, a, b] = hit.bounds;
        ui.move_pointer(Some((x + a / 2., y + b / 2.)));
        assert_eq!(ui.focus(), Some(Action::Select(0)));
        assert!(ui.hits.iter().any(|r| r.action == Action::NextPage));
        assert_eq!(ui.number(count + 1), None);
        ui.page = 1;
        inside(&ui.render(w, h, dpi, picker()), w, h);
        assert_eq!(ui.number(1), Some(count));
        assert!(ui.hits.iter().any(|r| r.action == Action::Select(count)));
        assert!(ui.hits.iter().any(|r| r.action == Action::PrevPage));
        inside(
            &ui.render(
                w,
                h,
                dpi,
                View {
                    help: true,
                    ..data.view()
                },
            ),
            w,
            h,
        );
        assert_eq!(ui.hits.len(), 1);
        assert_eq!(ui.hits[0].action, Action::Dismiss);
        let toast = vec!["Updated".to_string(), "A long message ".repeat(15)];
        inside(
            &ui.render(
                w,
                h,
                dpi,
                View {
                    toast: &toast,
                    ..data.view()
                },
            ),
            w,
            h,
        );
    }
}

#[test]
fn controls_are_clickable_and_leave_no_hidden_hit_boxes() {
    let mut ui = Ui::new();
    let mut data = Fixture::new();
    ui.render(1280, 720, 1., data.view());
    for action in [
        Action::Picker,
        Action::Mute,
        Action::Motion,
        Action::Stats,
        Action::Help,
        Action::Fullscreen,
        Action::Volume(0),
    ] {
        let [x, y, w, h] = ui.hits.iter().find(|r| r.action == action).unwrap().bounds;
        ui.move_pointer(Some((x + w / 2., y + h / 2.)));
        assert_eq!(
            ui.focus(),
            Some(if action == Action::Volume(0) {
                Action::Volume(50)
            } else {
                action
            })
        );
    }
    data.settings.overlay = false;
    assert!(
        ui.render(
            1280,
            720,
            1.,
            View {
                controls: false,
                ..data.view()
            }
        )
        .is_empty()
    );
    assert!(ui.focus().is_none());
    ui.render(
        1280,
        720,
        1.,
        View {
            picker: Some(&[]),
            can_close: false,
            ..data.view()
        },
    );
    assert!(ui.hits.iter().any(|r| r.action == Action::Refresh));
    assert!(ui.hits.iter().any(|r| r.action == Action::Test));
    assert!(!ui.hits.iter().any(|r| r.action == Action::Dismiss));
}

/// Deterministic layout review without launching a capture device. Uses
/// actual overlay layers and synthetic sample data, no desktop screenshots.
#[test]
#[ignore = "write visual fixtures in target/ui-preview"]
fn render_ui_previews() {
    use crate::capture::mailbox::MailboxStats;
    use crate::metrics::ViewerMetrics;
    let mut ui = Ui::new();
    let mut f = Fixture::new();
    let names = vec!["UGREEN 25854".to_string(), "Integrated Camera".to_string()];
    let rate = f.source.mode.frame_rate;
    let mut src = SyntheticSource::new(f.source.mode)
        .unwrap()
        .with_pairs(true);
    let at = Instant::now() + std::time::Duration::from_secs(30);
    let mut metrics = ViewerMetrics::new(at);
    f.effects.toggle();
    for i in 0..60 {
        let time = at + rate.time_of_frame(i);
        let o = f.effects.process(
            Frame {
                sequence: i,
                frame_rate: rate,
                width: 1920,
                height: 1080,
                format: PixelFormat::Nv12,
                data: src.render(i),
                color: ColorSpace::BT709_LIMITED,
                ready_at: time,
            },
            true,
        );
        f.effects.record_present(&o);
        metrics.record_shown(i, time, time, time);
    }
    let stats = metrics.snapshot(
        at + std::time::Duration::from_secs(1),
        MailboxStats {
            published: 60,
            taken: 60,
            ..Default::default()
        },
    );
    std::fs::create_dir_all("target/ui-preview").unwrap();
    let toast = vec!["Frame generation  ·  Motion".into()];
    for (screen, w, h, dpi) in [
        ("picker", 1440, 900, 1.25),
        ("empty", 768, 480, 1.),
        ("help", 768, 480, 1.),
        ("viewer", 1280, 720, 1.),
        ("narrow", 390, 375, 1.),
        ("small", 320, 180, 1.),
        ("compact", 768, 520, 1.25),
        ("retry", 550, 340, 1.),
    ] {
        let mut v = f.view();
        let mut image = Pixmap::new(w, h).unwrap();
        image.fill(tiny_skia::Color::from_rgba8(12, 13, 15, 255));
        let status = vec![
            "Waiting for a capture device".into(),
            "UGREEN 25854".into(),
            "Reconnect the USB card or choose another source.".into(),
        ];
        match screen {
            "picker" | "small" => {
                v.picker = Some(&names);
                v.can_close = false;
            }
            "empty" => {
                v.picker = Some(&[]);
                v.can_close = false;
            }
            "help" => v.help = true,
            "retry" => v.status = &status,
            _ => {
                v.snapshot = Some(&stats);
                if screen == "narrow" {
                    v.toast = &toast;
                }
                let mode = VideoMode {
                    width: w,
                    height: h,
                    format: PixelFormat::Bgra8,
                    ..f.source.mode
                };
                let pattern = SyntheticSource::new(mode).unwrap().render(33);
                image.data_mut().copy_from_slice(&pattern);
                for pixel in image.data_mut().as_chunks_mut::<4>().0 {
                    pixel.swap(0, 2);
                }
            }
        }
        let layers = ui.render(w, h, dpi, v);
        inside(&layers, w, h);
        for layer in layers {
            image.draw_pixmap(
                layer.x as i32,
                layer.y as i32,
                layer.pixels.as_ref(),
                &Default::default(),
                Transform::identity(),
                None,
            );
        }
        image
            .save_png(format!("target/ui-preview/{screen}.png"))
            .unwrap();
    }
}

//! Viewer controls share a 24-unit drawing grid. Each icon is one stroke.
use tiny_skia::{LineCap, LineJoin, Paint, PathBuilder, Pixmap, Stroke, Transform};

#[derive(Clone, Copy)]
pub(super) enum Icon {
    Device,
    Refresh,
    Close,
    Fullscreen,
    Restore,
    Volume,
    Muted,
    Stats,
    Motion,
    Keys,
    Next,
    Back,
    Test,
    Down,
    Check,
}

fn line(p: &mut PathBuilder, points: &[(u8, u8)]) {
    p.move_to(points[0].0.into(), points[0].1.into());
    for &(x, y) in &points[1..] {
        p.line_to(x.into(), y.into());
    }
}

fn frame(p: &mut PathBuilder, l: f32, t: f32, r: f32, b: f32) {
    p.move_to(l + 2., t);
    p.line_to(r - 2., t);
    p.quad_to(r, t, r, t + 2.);
    p.line_to(r, b - 2.);
    p.quad_to(r, b, r - 2., b);
    p.line_to(l + 2., b);
    p.quad_to(l, b, l, b - 2.);
    p.line_to(l, t + 2.);
    p.quad_to(l, t, l + 2., t);
    p.close();
}

/// Draw into a square at the given physical pixel coordinates.
pub(super) fn draw(pix: &mut Pixmap, icon: Icon, x: f32, y: f32, size: f32, rgb: u32) {
    let mut p = PathBuilder::new();
    match icon {
        Icon::Device => {
            frame(&mut p, 2., 4., 22., 17.);
            line(&mut p, &[(12, 17), (12, 21)]);
            line(&mut p, &[(8, 21), (16, 21)]);
        }
        Icon::Refresh => {
            p.move_to(20., 9.);
            p.cubic_to(16., 0., 4., 3., 4., 12.);
            p.cubic_to(4., 22., 18., 23., 20., 15.);
            line(&mut p, &[(15, 9), (20, 9), (20, 4)]);
        }
        Icon::Close => {
            line(&mut p, &[(6, 6), (18, 18)]);
            line(&mut p, &[(18, 6), (6, 18)]);
        }
        Icon::Fullscreen | Icon::Restore => {
            let (a, b) = if matches!(icon, Icon::Fullscreen) {
                (4, 9)
            } else {
                (9, 4)
            };
            for (x, dx) in [(a, b), (24 - a, 24 - b)] {
                for (y, dy) in [(a, b), (24 - a, 24 - b)] {
                    line(&mut p, &[(x, dy), (x, y), (dx, y)]);
                }
            }
        }
        Icon::Volume | Icon::Muted => {
            line(
                &mut p,
                &[(3, 9), (7, 9), (12, 5), (12, 19), (7, 15), (3, 15)],
            );
            p.close();
            if matches!(icon, Icon::Muted) {
                line(&mut p, &[(16, 10), (21, 15)]);
                line(&mut p, &[(21, 10), (16, 15)]);
            } else {
                p.move_to(16., 9.);
                p.quad_to(19., 12., 16., 15.);
                p.move_to(19., 6.);
                p.quad_to(24., 12., 19., 18.);
            }
        }
        Icon::Stats => line(
            &mut p,
            &[(2, 12), (7, 12), (10, 4), (14, 20), (17, 12), (22, 12)],
        ),
        Icon::Motion => {
            frame(&mut p, 9., 8., 22., 19.);
            line(&mut p, &[(5, 8), (5, 5), (18, 5)]);
            line(&mut p, &[(2, 12), (5, 12)]);
            line(&mut p, &[(4, 16), (5, 16)]);
        }
        Icon::Keys => {
            frame(&mut p, 2., 5., 22., 19.);
            for y in [9., 12.] {
                for x in [6., 10., 14., 18.] {
                    p.move_to(x - 0.25, y);
                    p.line_to(x + 0.25, y);
                }
            }
            line(&mut p, &[(8, 15), (16, 15)]);
        }
        Icon::Next => line(&mut p, &[(9, 6), (15, 12), (9, 18)]),
        Icon::Back => line(&mut p, &[(15, 6), (9, 12), (15, 18)]),
        Icon::Test => {
            frame(&mut p, 2., 4., 22., 20.);
            line(&mut p, &[(10, 9), (15, 12), (10, 15)]);
            p.close();
        }
        Icon::Down => line(&mut p, &[(6, 9), (12, 15), (18, 9)]),
        Icon::Check => line(&mut p, &[(4, 12), (10, 18), (20, 6)]),
    }
    let mut paint = Paint::default();
    let [_, r, g, b] = rgb.to_be_bytes();
    paint.set_color_rgba8(r, g, b, 255);
    let stroke = Stroke {
        width: 1.9,
        line_cap: LineCap::Round,
        line_join: LineJoin::Round,
        ..Default::default()
    };
    let scale = size / 24.;
    let transform = Transform::from_row(scale, 0., 0., scale, x, y);
    pix.stroke_path(
        &p.finish().expect("nonempty icon"),
        &paint,
        &stroke,
        transform,
        None,
    );
}

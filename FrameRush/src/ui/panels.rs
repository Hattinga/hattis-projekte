use super::*;

impl Scene<'_> {
    pub(super) fn picker(&mut self, v: &View<'_>, names: &[String], page: usize, count: usize) {
        let first = page * count;
        let page_names = &names[first..(first + count).min(names.len())];
        let w = (self.w - 24.).min(518.);
        let h = 184. + 54. * page_names.len().max(1) as f32;
        self.panel(
            [(self.w - w) / 2., (self.h - h) / 2., w, h],
            20.,
            255,
            |p| {
                p.brand(21., 34., 32.);
                p.text("FrameRush", [63., 33.], 150., 19., true, INK);
                if v.can_close {
                    p.button(Action::Dismiss, Icon::Close, w - 32., 34., false);
                }
                p.button(
                    Action::Help,
                    Icon::Keys,
                    w - if v.can_close { 74. } else { 34. },
                    34.,
                    false,
                );
                p.text(
                    "Choose a source",
                    [22., 84.],
                    w - 142.,
                    if w < 380. { 20. } else { 24. },
                    true,
                    INK,
                );
                let refresh = [w - 117., 67., 96., 34.];
                let hot = p.hit(Action::Refresh, refresh);
                p.fill(refresh, 17., if hot { 0xe0e0e0 } else { INK });
                p.icon(Icon::Refresh, w - 96., 84., 15., DARK);
                p.text("Refresh", [w - 82., 83.], 59., 13., true, DARK);

                if names.is_empty() {
                    p.icon(Icon::Device, 35., 139., 22., MUTED);
                    p.text(
                        "No capture device found",
                        [58., 129.],
                        w - 80.,
                        15.,
                        true,
                        INK,
                    );
                    p.text(
                        "Connect a USB card, then refresh.",
                        [58., 149.],
                        w - 73.,
                        13.,
                        false,
                        MUTED,
                    );
                }
                for (i, name) in page_names.iter().enumerate() {
                    let y = 138. + i as f32 * 54.;
                    let rect = [14., y - 24., w - 28., 48.];
                    let active = v.source.is_some_and(|s| &s.name == name);
                    let hot = p.hit(Action::Select(i + first), rect);
                    p.fill(rect, 10., if hot { HOVER } else { RAISED });
                    p.icon(
                        if active { Icon::Check } else { Icon::Device },
                        38.,
                        y,
                        20.,
                        if active { LIME } else { MUTED },
                    );
                    p.text(name, [60., y - 1.], w - 145., 15., true, INK);
                    p.key(&(i + 1).to_string(), w - 53., y);
                    p.icon(Icon::Next, w - 33., y, 16., if hot { INK } else { MUTED });
                }
                let y = h - 35.;
                let paged = names.len() > count;
                let rect = [14., y - 20., if paged { w - 158. } else { w - 28. }, 40.];
                if p.hit(Action::Test, rect) {
                    p.fill(rect, 10., RAISED);
                }
                p.icon(Icon::Test, 38., y, 21., INK);
                p.text("Test pattern", [60., y - 1.], rect[2] - 49., 14., true, INK);
                if paged {
                    if page > 0 {
                        p.button(Action::PrevPage, Icon::Back, w - 125., y, false);
                    }
                    let pages = names.len().div_ceil(count);
                    p.right(
                        &format!("{} / {pages}", page + 1),
                        [w - 60., y - 1.],
                        49.,
                        13.,
                        MUTED,
                    );
                    if page + 1 < pages {
                        p.button(Action::NextPage, Icon::Next, w - 33., y, false);
                    }
                } else {
                    p.right(
                        if w >= 400. {
                            "30 in 60 fps"
                        } else {
                            "30 in 60"
                        },
                        [w - 48., y - 1.],
                        100.,
                        13.,
                        MUTED,
                    );
                    p.icon(Icon::Next, w - 33., y, 16., MUTED);
                }
            },
        );
    }

    pub(super) fn connection(&mut self, v: &View<'_>) {
        let w = (self.w - 24.).min(546.);
        let h = 166. + 24. * v.status.len() as f32;
        self.panel(
            [(self.w - w) / 2., (self.h - h) / 2., w, h],
            20.,
            255,
            |p| {
                p.brand(21., 34., 31.);
                p.text("FrameRush", [62., 33.], 180., 18., true, INK);
                p.button(Action::Help, Icon::Keys, w - 35., 34., false);
                for (i, line) in v.status.iter().enumerate() {
                    p.text(
                        line,
                        [22., 83. + i as f32 * 25.],
                        w - 44.,
                        if i == 0 { 19. } else { 14. },
                        i == 0,
                        if i == 0 { INK } else { MUTED },
                    );
                }
                let y = h - 40.;
                let select = [22., y - 18., 154., 36.];
                let hot = p.hit(Action::Picker, select);
                p.fill(select, 18., if hot { 0xd5d5d5 } else { INK });
                p.icon(Icon::Device, 44., y, 17., DARK);
                p.text("Choose source", [61., y - 1.], 112., 14., true, DARK);
                let retry = [187., y - 18., 110., 36.];
                if p.hit(Action::Retry, retry) {
                    p.fill(retry, 18., HOVER);
                }
                p.icon(Icon::Refresh, 207., y, 16., INK);
                p.text("Retry", [225., y - 1.], 70., 14., true, INK);
            },
        );
    }

    pub(super) fn help(&mut self) {
        let rows = [
            ("Choose source", "D"),
            ("Test pattern in picker", "T"),
            ("Frame generation", "G"),
            ("Stream stats", "O"),
            ("Mute audio", "M"),
            ("Volume", "− / +  or  ↑ / ↓"),
            ("Fullscreen", "F11  /  Alt + Enter"),
            ("Retry connection", "R"),
            ("Shortcuts", "F1"),
            ("Close or exit fullscreen", "Esc"),
        ];
        let w = (self.w - 24.).min(422.);
        let step = ((self.h - 85.) / rows.len() as f32).min(39.);
        let h = step * rows.len() as f32 + 68.;
        self.panel(
            [(self.w - w) / 2., (self.h - h) / 2., w, h],
            18.,
            255,
            |p| {
                p.icon(Icon::Keys, 32., 30., 22., MUTED);
                p.text("Keyboard shortcuts", [55., 29.], w - 115., 18., true, INK);
                p.button(Action::Dismiss, Icon::Close, w - 30., 30., false);
                for (i, (name, key)) in rows.into_iter().enumerate() {
                    let y = 54. + (i as f32 + 0.5) * step;
                    p.text(name, [22., y - 1.], w - 144., 14., false, INK);
                    if step >= 28. {
                        p.key(key, w - 22., y);
                    } else {
                        p.right(key, [w - 22., y - 1.], 115., 12., MUTED);
                    }
                }
            },
        );
    }

    pub(super) fn controls(&mut self, v: &View<'_>) {
        let w = (self.w - 24.).min(660.);
        let h = 58.;
        let y = self.h - h - 16.;
        let left = (self.w - w) / 2.;
        let wide = w >= 510.;
        let on = v.effects.generation() != Generation::Off;
        let mut hint = None;
        self.panel([left, y, w, h], 18., 248, |p| {
            let cy = 29.;
            // Anchor the four right-hand commands and give remaining space to the source.
            let mut action = |a, icon, x, active, label| {
                p.button(a, icon, x, cy, active);
                if p.hover == Some(a) {
                    hint = Some((x, label));
                }
            };
            action(
                Action::Fullscreen,
                if v.settings.fullscreen {
                    Icon::Restore
                } else {
                    Icon::Fullscreen
                },
                w - 30.,
                false,
                "Fullscreen  ·  F11",
            );
            action(Action::Help, Icon::Keys, w - 73., false, "Shortcuts  ·  F1");
            action(
                Action::Stats,
                Icon::Stats,
                w - 116.,
                v.settings.overlay,
                "Stream stats  ·  O",
            );
            action(
                Action::Motion,
                Icon::Motion,
                w - 159.,
                on,
                if on {
                    "Turn off frame generation  ·  G"
                } else {
                    "Frame generation  ·  G"
                },
            );
            let muted = v.settings.muted || v.settings.volume == 0;
            let mute_x = if wide { w - 312. } else { w - 209. };
            action(
                Action::Mute,
                if muted { Icon::Muted } else { Icon::Volume },
                mute_x,
                false,
                if muted {
                    "Sound on  ·  M"
                } else {
                    "Mute  ·  M"
                },
            );
            if wide {
                let x = mute_x + 27.;
                let volume = if v.settings.muted {
                    0.
                } else {
                    f32::from(v.settings.volume)
                };
                let length = 81.;
                let amount = length * volume / 100.;
                p.fill([x, cy - 2., length, 4.], 2., 0x54555b);
                p.fill([x, cy - 2., amount, 4.], 2., INK);
                p.fill([x + amount - 5., cy - 5., 10., 10.], 5., INK);
                p.hit(Action::Volume(0), [x - 1., cy - 17., length + 2., 34.]);
            }
            p.fill([w - 188., 17., 1., 24.], 0., 0x414247);
            let pick = [9., 8., mute_x - 36., 42.];
            if p.hit(Action::Picker, pick) {
                p.fill(pick, 12., HOVER);
            }
            p.brand(17., cy, 30.);
            if pick[2] > 125. {
                let name = v.source.map_or("Choose source", |s| s.name.as_str());
                p.text(name, [57., cy - 1.], pick[2] - 78., 14., true, INK);
            }
            p.icon(Icon::Down, pick[2] - 9., cy, 16., MUTED);
        });
        if let Some((x, label)) = hint
            && v.toast.is_empty()
        {
            let tw = (self.fonts.width(label, 13. * self.s, true) / self.s + 25.).min(self.w - 12.);
            self.panel(
                [
                    (left + x - tw / 2.).clamp(6., self.w - tw - 6.),
                    y - 41.,
                    tw,
                    32.,
                ],
                9.,
                255,
                |p| p.text(label, [12., 15.], tw - 19., 13., true, INK),
            );
        }
    }

    pub(super) fn toast(&mut self, v: &View<'_>) {
        let tw = v
            .toast
            .iter()
            .enumerate()
            .map(|(i, t)| {
                self.fonts
                    .width(t, (if i == 0 { 14. } else { 13. }) * self.s, i == 0)
                    / self.s
            })
            .fold(0., f32::max);
        let bound = if v.settings.overlay && self.w >= 820. {
            self.w - 360.
        } else {
            self.w - 24.
        };
        let w = (tw + 60.).min(bound).min(550.);
        let h = if v.toast.len() > 1 { 64. } else { 44. };
        let narrow = v.settings.overlay && self.w < 820.;
        let (x, y) = if narrow {
            (
                (self.w - w) / 2.,
                self.h - h - if v.controls { 84. } else { 14. },
            )
        } else {
            (
                if v.settings.overlay {
                    self.w - w - 16.
                } else {
                    (self.w - w) / 2.
                },
                16.,
            )
        };
        self.panel([x, y, w, h], 14., 249, |p| {
            p.brand(12., h / 2., 23.);
            for (i, line) in v.toast.iter().take(2).enumerate() {
                p.text(
                    line,
                    [44., if h < 50. { 21. } else { 20. + i as f32 * 21. }],
                    w - 54.,
                    if i == 0 { 14. } else { 13. },
                    i == 0,
                    if i == 0 { INK } else { MUTED },
                );
            }
        });
    }
}

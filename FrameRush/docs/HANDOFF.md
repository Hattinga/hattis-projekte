# FrameRush handoff for Opus · 2026-12-14

Work in `FrameRush/` on `codex/framerush-performance` in the Hattinga/hattis-projekte monorepo. The viewer already exists. The early MVP milestones in CLAUDE.md are historical. Run `git status -sb`, `git log -8 --oneline -- .` and inspect uncommitted changes first. Keep other projects and the parent .codex directory out of commits. Jonas wants verified checkpoints committed and pushed regularly on the work branch. No merge or release requested.

## Goal and scope

- PS5 via UGREEN 25854, Windows x64, target RTX 5060 Ti desktop at 1920×1080 60 Hz. The development laptop has AMD graphics. No tests with real PS5, UGREEN or NVIDIA hardware for this change.
- Performance work already pushed in `092f17e`, `d0ad69b`, `e9223aa`. README records the synthetic baseline, methodology and limitations. Preserve the existing low-latency path by default.
- A 30 fps game can send A A B B C C over HDMI at 60 Hz. Show a cadence estimate on O. G enables interpolation. Do not equate capture or presentation rate with engine frames or input responsiveness.
- HDMI carries the final image. The [Streamline guide](https://github.com/NVIDIA-RTX/Streamline/blob/main/docs/ProgrammingGuideDLSS_G.md) requires game buffers such as depth and motion vectors for DLSS Frame Generation. [NVIDIA's DLSS 5 SDK access update](https://forums.developer.nvidia.com/t/official-dlss-5-neural-rendering-plugin-access-for-unreal-engine-5-8-2/382731) describes partner-only availability. Revisit only if there is an official API supporting video-only input. Never label this implementation DLSS.

## Resume here

The portable preview is implemented. Commits `28bda9c`, `9223162` and `c18a991` cover the adapter, viewer integration and timing fix respectively. The next meaningful validation requires the RTX desktop. Do not copy the development mock to that machine. The checks without the SDK are done on the desktop, see "RTX desktop, no SDK" at the end. Steps 1–5 below remain.

1. Rebuild on the desktop with `cargo build --release --locked` or extract the preview ZIP. No Rust toolchain is needed for the latter. Follow [VIDEO_EFFECTS.md](VIDEO_EFFECTS.md) for VS, NVIDIA VFX SDK 1.3.x and the two feature packages.
2. Run `.\scripts\build-vfx.ps1 -SdkRoot C:\VFXSDK -Check` with the actual SDK path. Keep the screen awake and record GPU, driver, SDK version, ZIP or Git revision and logs. A missing header, import library, proxy or model is a setup issue to diagnose before benchmarking. No vendor files are in the ZIP.
3. Check all six rows. Inspect `GENERATED`, `DEBLUR`, `LATE`, mailbox drops and the steady-state interval in each log. A pass only checks the presence or absence of outputs. Compare ten seconds of continuous camera movement on the same display with effects off, Motion, NVIDIA VFG and deblur separately. Only combine the latter two if both work. Investigate conversion / host transfers and the capture-to-acquire phase if results often miss 14 ms. Avoid increasing the buffer depth to hide misses.
4. With PS5 and UGREEN, compare a known 30 fps game mode and a 60 fps mode at 1080p60. Check `O` and `G`, HUD artifacts, sharp edges, hard cuts, audio sync, full screen, minimize, disconnect/reconnect, mode switches and Discord window share. Keep opt-in defaults. A high-speed camera or equivalent is needed for actual HDMI-to-display latency.
5. Append real results and open defects here. Commit and push verified work on this branch. Leave unrelated monorepo files untouched.

## Checkpoints

1. Optional bridge in `native/vfx/adapter.cpp` and `scripts/build-vfx.ps1`. The bridge exports versioned C functions for create/run/destroy. Inputs and output are tightly packed BGRA8. Bit 0 selects 2× Video Frame Generation and bit 1 selects Video Super Resolution Deblur Medium at 1:1. One session on one thread. All calls are synchronous inside the worker. Compare against [NVIDIA VFX samples](https://github.com/NVIDIA-Maxine/VFX-SDK-Samples/tree/52011f8) if SDK headers change.
2. Viewer integration in `src/effects`, `src/app.rs`, `src/cli.rs`, `src/capture` and `src/render`. Debug tests passed (86, 3 ignored), Clippy clean. Early DX12 synthetic tests showed 30 fps input with 60 presents/s after warm-up, detected paired input and zero interpolation on live-rate synthetic 60. The CPU mock with both effects produced 141 midpoints at 640×360 in 5 s. One 1080p mock run missed every deadline with 15.9 ms ready-to-present even on passthrough. Investigate waiting on FIFO before starting effects.
3. Resolved that timing issue. Taking before FIFO acquire let the event queue continuously refill in a stress run, starving the exit timer. Keep the final design in [ARCHITECTURE.md](ARCHITECTURE.md). Preview an Arc with `peek`, process it while the slot is occupied, acquire, then take exactly once. Discard an obsolete preview and its timer. Frame rate travels with each frame through media type changes. Timed originals count as presents only. Rustfmt, Clippy with warnings denied, debug and release tests passed (89 each, 3 ignored). See [VIDEO_EFFECTS.md](VIDEO_EFFECTS.md) for user setup.

## Synthetic checks after the timing fix

Windows x64, Ryzen 7 7730U with AMD Radeon, release EXE, DX12 FIFO, NV12, overlay enabled, audio disabled. Each row is a single 5 s run including startup. Shown counts include repeats and midpoints. The current laptop logs are under ignored `target/perf/peek_*/FrameRush/framerush.log`. They may disappear on a clean checkout.

| Input and effect at 1080p unless noted | Published | Shown | Generated | Deblurred | Late NVIDIA requests |
|---|---:|---:|---:|---:|---:|
| Paired 60, effects off | 302 | 296 | 0 | 0 | — |
| Paired 60, Motion | 302 | 296 | 146 | 0 | — |
| Distinct 60, Motion | 302 | 295 | 0 | 0 | — |
| Native 30, Motion | 152 | 235 | 117 | 0 | — |
| Paired 60, NVIDIA requested without DLL | 303 | 297 | 0 | 0 | 0 |
| Paired 60, CPU mock VFG | 303 | 295 | 142 | 0 | 2 |
| Paired 60, CPU mock VFG and deblur | 303 | 289 | 127 | 279 | 3 |
| Native 30, CPU mock both, 640×360 | 152 | 291 | 144 | 289 | 0 |

The native 30 Motion run lost 31 frames in a first-second startup stall and then showed 59–60 fps in the following complete windows. The paired test showed `LIKELY 30 IN 60` even with effects off, distinct 60 showed `LIKELY 60 IN 60` and the missing DLL showed `RTX UNAVAILABLE`. All eight runs exited normally. Counts from the CPU mock say nothing about RTX speed or quality. No PS5 footage or hardware latency measurements are implied.

## Safety and verification

```powershell
cargo fmt --check
cargo clippy --locked --all-targets -- -D warnings
cargo test --locked
cargo test --release --locked
cargo build --release --locked
.\scripts\check-effects.ps1
.\scripts\package.ps1 -Preview
```

Avoid blanket `--ignored` runs because some tests open attached devices. Logs are at `%LOCALAPPDATA%\FrameRush\framerush.log`. Use isolated APPDATA and LOCALAPPDATA in the test shell to preserve preferences. Never publish SDK files, NGC credentials, build output or mock DLLs. A temporary mock in ignored `target/vfx-mock` performs a CPU average and identity deblur. MSVC compilation against that mock and direct ABI tests for all three flag combinations, padded rows and invalid arguments passed. This checks integration only. Actual NVIDIA headers, loading the models, output quality, latency and GPU performance remain unverified.

`check-effects.ps1` uses private per-run folders under `%TEMP%\FrameRush-check-*` and restores the caller's environment. The six-case check via `build-vfx.ps1 -Check` passed against the **CPU mock**. Paired 1080p counts varied strongly (44 generated in one 6 s mock run versus 142 in the 5 s run above). The test verifies basic operation. It does not guarantee frame rates. The packaging script recreates the selected dist folder. Keep the original ZIP by passing `-Preview`. Output is ignored by Git and can be rebuilt with the commands above.

## Extracted preview verification

`dist/FrameRush-1.0.0-effects-preview-windows-x64.zip` built in release mode with the Windows icon. SHA-256 for the local archive was `DCE84AB544187FB13042D348664CD93B8190B9D709D1F4AF700C73E68F728B44`. The archive contains the viewer, README, license, installer, video effects guide, two PowerShell scripts and C++ source. No DLLs. A fresh extraction passed all four portable cases under Windows PowerShell, each 6 seconds at 1080p. Paired-off generated 0, paired-on 171, distinct 60 generated 0 and native 30 generated 176 with 352 presentations. These totals include startup.

## RTX desktop, no SDK (2026-12-14)

No NVIDIA SDK, no live capture and no PS5 footage. All numbers are software timestamps from synthetic sources.

**Environment.** Windows 11 Pro 26H2 (build 26300), Intel Core i7-14700K, 32 GB RAM, NVIDIA GeForce RTX 5060 Ti 16 GB (Blackwell, compute capability 12.0), driver 621.40, Rust 1.100.0 (MSVC). Base revision `d64b007` plus the fix below. Two 1920×1080 monitors at 60 Hz, both on the RTX: ASUS VG248 over HDMI and HP 24x over DisplayPort. The Intel UHD 770 drives no display. wgpu chose the RTX with DX12, `Bgra8Unorm`, FIFO and frame latency 1 and reported Mailbox, Fifo and Immediate. Runs started like `check-effects.ps1` with `Start-Process -WindowStyle Hidden` at a 1280×720 client size. The desktop was in use at the same time.

**Verification after the fix.** `cargo fmt --check`, Clippy with warnings denied, debug and release tests (89 passed, 3 ignored each), the release build, `check-effects.ps1` (4/4) and `package.ps1 -Preview` passed. A fresh extraction of the new preview ZIP passed all four portable cases. Paired-on generated 169 and native 30 generated 175 with 352 presentations. The archive has no DLLs. Its SHA-256 was `8EE42AEF5269A9EB6813118DB5E6CAFA74692D7931D675AFE5A49F77073A24F1`.

**Defect fixed: one-second stalls at native 30 with Motion.** `show_original` acquired a swapchain image and returned without presenting it when a capture arrived during the wait. On DX12 wgpu waits for the DXGI frame-latency waitable in `acquire` and does not release it on discard. The next acquire then blocked for wgpu's 1000 ms timeout, and about 30 frames were dropped. The timed original is now always presented once acquired. It skips the optional deblur if a capture is pending. The mailbox contract violation path in `on_frame_ready` presents the current image for the same reason. Evidence: in 22 instrumented runs, dropped acquires and stall windows matched one to one. In 20 interleaved A/B runs per build (5 s, 1080p, native 30, Motion), the old build stalled in 8 runs with gaps of 1045–1062 ms. Shown ranged from 165 to 294 (median 292). The fixed build had no gap above 115 ms and showed 285–294 (median 292). The laptop row "Native 30, Motion" above lost 31 frames in a first-second stall with the same signature. That is likely the same cause, not re-verified on AMD. `check-effects.ps1` passed with the bug present. It now fails a case if any present interval exceeds 250 ms and lists `MaxGapMs`. Against the old EXE it caught the stall in one of two suite runs. The limit also applies to `build-vfx.ps1 -Check`. It assumes that the adapter DLL, the NVIDIA runtime and the models keep loading in the `video-effects` worker, as `native::Session::new` does now.

| Input and effect at 1080p, 5 runs of 5 s | Published | Shown | Generated | Deblurred | Late | Mailbox drops | Steady interval ms | Steady misses | Ready→present avg ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Paired 60, effects off | 302 | 292–294 | 0 | 0 | — | 7–9 | 15.9–17.4 | 0 | 0.9–1.1 |
| Paired 60, Motion | 302 | 291–294 | 142–144 | 0 | — | 7–10 | 15.0–17.8 | 0 | 1.1–1.3 |
| Distinct 60, Motion | 302 | 292–294 | 0 | 0 | — | 7–9 | 15.9–17.4 | 0 | 0.9–1.0 |
| Native 30, Motion | 152 | 291–294 | 144–146 | 0 | — | 2–3 | 15.0–18.3, one run 2.8–38.8 | 0 | 9.3–10.2 |
| Paired 60, NVIDIA requested without DLL | 302 | 292–294 | 0 | 0 | 0 | 7–9 | 15.7–17.2, one run 6.7–30.9 | 0 | 0.9–1.2 |

Mailbox drops all happened in the first second, plus one at shutdown in one run. "Steady" covers the three complete one-second windows after the first. "Steady misses" sums 60 minus shown fps over those windows, so it has one-second resolution. Paired runs showed `LIKELY 30 IN 60` and distinct runs `LIKELY 60 IN 60`. One run without the DLL ended without an estimate. The missing DLL showed `RTX UNAVAILABLE` while the video continued. Paired 60 with effects off met every refresh in the steady windows, with no interval above 17.4 ms. Ready→present depends on the phase between the synthetic clock and VBlank. One paired-off `check-effects` run averaged 6.0 ms.

**SDK prerequisites.** Present: Visual Studio Build Tools 2022 17.14 with MSVC 14.44 x64 (found by `vswhere` with `VC.Tools.x86.x64`), `Launch-VsDevShell.ps1`, Windows SDK 10.0.26100 with `rc.exe`, Windows PowerShell 5.1. Missing: the VFX SDK core 1.3.x (no `C:\VFXSDK`), the features `nvVFXVideoFrameGeneration` and `nvVFXVideoSuperRes`, and the NGC CLI and API key. Whether `install_feature.ps1` needs the CLI is unverified, so follow NVIDIA's guide. `build-vfx.ps1` calls `cl.exe` directly and needs no CMake.

**Devices.** `--list-devices` with isolated settings lists `[1] UGREEN 25854` with 139 modes, mode `#0` NV12 1920×1080 at 60 fps. The audio input is "Digitale Audioschnittstelle (UGREEN 25854)". Also connected: "UGREEN Camera 4K" `[0]` and "C505 HD Webcam" `[2]`. Select the card with `--device 25854`, not "UGREEN". The audio search uses the full name of the opened device and so finds the card's input, not "Mikrofon (UGREEN Camera Audio)". No live capture ran.

**Open.**

- Before the fix, three consecutive runs within 17 s presented nothing. Every capture was counted as not shown while the event loop kept ticking. On DX12 this points to an unconfigured surface after a zero-size resize, so probably a window minimized by desktop activity. It did not recur in more than 60 later runs. If it does, log the sizes in `Renderer::resize`.
- Follow-up idea: when a capture arrives while the 30 Hz timer holds an acquired image, the capture now waits one refresh. Handing that image to the capture would save the refresh. wgpu panics on `configure` while a `SurfaceTexture` is alive, which such a change must respect.
- Steps 1–5 above remain: NVIDIA rows, PS5 and UGREEN live tests, and HDMI-to-display latency.

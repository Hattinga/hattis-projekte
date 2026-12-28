# FrameRush handoff · 2026-12-15

## FrameRush 1.1.0 · 2026-12-15

Release tag [framerush-v1.1.0](https://github.com/Hattinga/hattis-projekte/releases/tag/framerush-v1.1.0) on main supersedes the preview below. Start follow-up work from current main. Reserve GitHub Latest for omnidl. Build with `.\scripts\package.ps1` without the preview flag.

Windows x64 ZIP SHA-256 `6CAECAE680C1B014A6721BE9F8F26F7C139E5F206ADA064E637A6E4DCFB7DD91`. The extracted package passed all four `.\scripts\check-effects.ps1 -Seconds 5` cases on AMD. Generated counts were 0 paired off, 141 paired on, 0 distinct and 143 native. Desktop FRUC and PS5 checks remain under “Resume here”.

## UI checkpoint · 2026-12-15

The active UI work continues on `codex/framerush-performance`. The previous performance work and split-F icon (`d64b007`) reached main. The new viewer UI (`ffcaf65`) now includes main through `9243441` via merge `2be6e9a`. Continue on the UI branch until integrated. The NVIDIA backend is Optical Flow FRUC. Its status row shows Late and Fallback. Keep the desktop test instructions under “Resume here”.

- Move the mouse for the controls. Try dragging volume, F1 for persistent help, D for the paged picker, T in the picker for paired synthetic input, O for the 16-comparison cadence strip and G for interpolation. G uses Motion unless started with `--frame-gen nvidia`.
- `src/ui/` paints cached RGBA layers with system Segoe UI or the built-in bitmap fallback. Verify layouts with `cargo test --quiet --locked --release ui::tests::render_ui_previews -- --ignored --exact` and inspect `target/ui-preview/`. These images use fixtures. Avoid running unrelated ignored hardware tests by accident.
- AMD laptop checks passed with `cargo fmt --check`, `cargo clippy --locked --all-targets -- -D warnings`, `cargo test --locked` and `cargo test --release --locked` (93 passed, 4 ignored per profile). The targeted preview test also passed. The FRUC counter unit test uses in-memory values without loading NVIDIA libraries.
- Rebuild with `.\scripts\package.ps1 -Preview`. Local `dist/FrameRush-1.0.0-effects-preview-windows-x64.zip` SHA-256 `671DDF4DD556202D30CBE6E589E2CB8B51AC52E3B949C53EAD7E7663E03FEF5D` contains the FRUC source and scripts, no DLLs. Earlier ZIP hashes below refer to earlier builds.
- Unpacked viewer, synthetic pairs, 1280×720. The first fixed-delay click check timed out during a slow start (14.7 seconds to renderer ready). Waiting for the source to open before clicking help, close, stats, generation and volume passed. The viewer exited cleanly with volume 49, overlay on and 159 Motion frames generated over the run. Real PS5 input and FRUC with this UI still need checking on the desktop.
- From the unpacked ZIP, `.\scripts\check-effects.ps1 -Seconds 4` passed 4/4 on AMD. Paired off generated 0, paired on 112, distinct 60 generated 0 and native 30 generated 111. Largest logged presentation gap was 80.1 ms including startup.

## Repository context · 2026-12-14

Work in `FrameRush/` in the Hattinga/hattis-projekte monorepo. `codex/framerush-performance` and `feat/framerush-fruc` were merged into `main` on 2026-12-14. The viewer already exists. The early MVP milestones in CLAUDE.md are historical. Run `git status -sb`, `git log -8 --oneline -- .` and inspect uncommitted changes first. Keep other projects and the parent .codex directory out of commits. Jonas wants verified checkpoints committed and pushed regularly on the work branch. Ask before the first push of a session. No merge or release requested.

## Goal and scope

- PS5 via UGREEN 25854, Windows x64, target RTX 5060 Ti desktop at 1920×1080 60 Hz. The NVIDIA path has been tested on that desktop with synthetic sources only. No PS5 footage yet.
- Performance work already pushed in `092f17e`, `d0ad69b`, `e9223aa`. README records the synthetic baseline, methodology and limitations. Preserve the existing low-latency path by default.
- A 30 fps game can send A A B B C C over HDMI at 60 Hz. Show a cadence estimate on O. G enables interpolation. Do not equate capture or presentation rate with engine frames or input responsiveness.
- HDMI carries the final image. The [Streamline guide](https://github.com/NVIDIA-RTX/Streamline/blob/main/docs/ProgrammingGuideDLSS_G.md) requires game buffers such as depth and motion vectors for DLSS Frame Generation. [NVIDIA's DLSS 5 SDK access update](https://forums.developer.nvidia.com/t/official-dlss-5-neural-rendering-plugin-access-for-unreal-engine-5-8-2/382731) describes partner-only availability. Revisit only if there is an official API supporting video-only input. Never label this implementation DLSS.

## Resume here

`--frame-gen nvidia` now uses NVIDIA Optical Flow FRUC (`71343ac`). The NVIDIA VFX SDK path was dropped because NGC offered it only with an NVIDIA AI Enterprise subscription when tried on 2026-12-14 (other NGC listings mention the Developer Program, so this may change). Its adapter remains in history (`28bda9c`) in case NVIDIA opens access. Deblur went with it. Results so far are in "NVIDIA Optical Flow FRUC on the RTX desktop" at the end.

1. On the desktop the Optical Flow SDK 5.0.7 is extracted at `C:\OpticalFlowSDK` (outside the repo). Run `cargo build --release --locked`, then `.\scripts\build-fruc.ps1 -SdkRoot C:\OpticalFlowSDK -Check`. Add `-Installed` for the Start-menu copy after `install.ps1`.
2. With PS5 and UGREEN (`--device 25854`), compare a known 30 fps game mode and a 60 fps mode at 1080p60 with effects off, Motion and NVIDIA. Watch `GENERATED`, `LATE`, `FALLBACK`, mailbox drops, the `FRUC jobs` debug line (average and maximum call time and primes per 60 jobs with `RUST_LOG=warn,framerush=debug`) and the present intervals. Judge smoothness by eye: on synthetic input the CPU-side present intervals with FRUC alternate between about 3 and 30 ms, and whether the display repeats frames is unknown.
3. Check `O` and `G`, HUD artifacts, sharp edges, hard cuts, audio sync, full screen, minimize, disconnect/reconnect, mode switches and Discord window share. Keep opt-in defaults. A high-speed camera or equivalent is needed for actual HDMI-to-display latency.
4. If FRUC often misses 14 ms on real footage, options are running it one slot ahead (more latency) or limiting it to native 30 fps input. Avoid increasing the buffer depth to hide misses.
5. Append real results and open defects here. Commit and push verified work on this branch. Leave unrelated monorepo files untouched.

## Checkpoints

1. Historical: an optional bridge to the NVIDIA Video Effects SDK in `native/vfx/adapter.cpp` and `scripts/build-vfx.ps1`, tested only against a CPU mock. Removed in `71343ac`.
2. Viewer integration in `src/effects`, `src/app.rs`, `src/cli.rs`, `src/capture` and `src/render`. Debug tests passed (86, 3 ignored), Clippy clean. Early DX12 synthetic tests showed 30 fps input with 60 presents/s after warm-up, detected paired input and zero interpolation on live-rate synthetic 60. The CPU mock with both effects produced 141 midpoints at 640×360 in 5 s. One 1080p mock run missed every deadline with 15.9 ms ready-to-present even on passthrough. Investigate waiting on FIFO before starting effects.
3. Resolved that timing issue. Taking before FIFO acquire let the event queue continuously refill in a stress run, starving the exit timer. Keep the final design in [ARCHITECTURE.md](ARCHITECTURE.md). Preview an Arc with `peek`, process it while the slot is occupied, acquire, then take exactly once. Discard an obsolete preview and its timer. Frame rate travels with each frame through media type changes. Timed originals count as presents only. Rustfmt, Clippy with warnings denied, debug and release tests passed (89 each, 3 ignored). See [VIDEO_EFFECTS.md](VIDEO_EFFECTS.md) for user setup.
4. `d073bf5` fixed one-second stalls at native 30 with Motion (see "RTX desktop, no SDK").
5. `71343ac` switched NVIDIA to Optical Flow FRUC: `native/fruc/adapter.cpp`, `scripts/build-fruc.ps1`, `src/effects/nvidia*`. 88 tests pass in debug and release (3 ignored), Clippy clean, `check-effects.ps1` 4/4 with Motion and with NVIDIA.
## Synthetic checks after the timing fix (historical, laptop and VFX mock)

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
.\scripts\build-fruc.ps1 -SdkRoot C:\OpticalFlowSDK -Check
.\scripts\package.ps1 -Preview
```

Avoid blanket `--ignored` runs because some tests open attached devices. Logs are at `%LOCALAPPDATA%\FrameRush\framerush.log`. Use isolated APPDATA and LOCALAPPDATA in the test shell to preserve preferences. Never commit or publish SDK files, `NvOFFRUC.dll`, `cudart64_110.dll`, build output or mock DLLs. `build-fruc.ps1` copies the two NVIDIA files next to the chosen EXE only, `package.ps1` never includes them, and `install.ps1 -Uninstall` removes them with the install folder. Run `package.ps1` without redirecting its stderr: under `$ErrorActionPreference = 'Stop'` PowerShell 5.1 turns cargo's progress output into a terminating error when `2>&1` is used.

`check-effects.ps1` uses private per-run folders under `%TEMP%\FrameRush-check-*` and restores the caller's environment. The test verifies basic operation. It does not guarantee frame rates. The packaging script recreates the selected dist folder. Keep the original ZIP by passing `-Preview`. Output is ignored by Git and can be rebuilt with the commands above. The earlier VFX mock checks are described in the historical laptop section.
## Extracted preview verification (historical, laptop build)

`dist/FrameRush-1.0.0-effects-preview-windows-x64.zip` built in release mode with the Windows icon. SHA-256 for the local archive was `DCE84AB544187FB13042D348664CD93B8190B9D709D1F4AF700C73E68F728B44`. The archive contains the viewer, README, license, installer, video effects guide, two PowerShell scripts and C++ source. No DLLs. A fresh extraction passed all four portable cases under Windows PowerShell, each 6 seconds at 1080p. Paired-off generated 0, paired-on 171, distinct 60 generated 0 and native 30 generated 176 with 352 presentations. These totals include startup.

## RTX desktop, no SDK (2026-12-14, before the FRUC switch)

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
- Superseded by the FRUC section below. PS5 and UGREEN live tests and HDMI-to-display latency remain.

## NVIDIA Optical Flow FRUC on the RTX desktop (2026-12-14)

Same desktop as above: RTX 5060 Ti (compute 12.0), driver 621.40, i7-14700K, Windows 11 build 26300. Optical Flow SDK 5.0.7, downloaded with a free NVIDIA Developer Program account. `NvOFFRUC.dll` and `cudart64_110.dll` from `NvOFFRUC\NvOFFRUCSample\bin\win64` carry valid NVIDIA Authenticode signatures. No CUDA toolkit is needed: the adapter loads `nvcuda.dll` and requests the CUDA 11.2 driver ABI through `cuGetProcAddress`, like NVIDIA's sample, and compiles against the `cuda.h` shipped in the SDK sample. `Launch-VsDevShell.ps1` calls `vswhere.exe` by name, so `build-fruc.ps1` puts the Visual Studio Installer folder on `PATH` inside its build job. The old `build-vfx.ps1` did not and would probably have failed here.

**Standalone probes.** A throwaway C++ program (not in the repo) drove `NvOFFRUC.dll` with CUDA device pointers, a textured square moving over static noise and one fresh process per row unless noted. "Exact" means the luma centroid within 2–3 px of the true midpoint. Times include upload and readback.

| Case | Result | Time per frame |
|---|---|---|
| 1080p BGRA, continuous | 59/59 exact, channel order kept (ARGB surface = BGRA bytes) | 5.2 ms call + 0.5 ms upload |
| 1080p NV12, continuous | 59/59 exact | 4.7 ms + 0.2 ms |
| 1080p NV12, prime with `bSkipWarp` then process, 40 unrelated pairs | 40/40 exact, chroma moves with luma | 5.0 + 4.6 ms, worst pair 10.7 ms |
| 1080p BGRA, same | 40/40 | 5.5 + 5.5 ms, worst 13.3 ms |
| 1280×720 NV12 / BGRA, same | 20/20 each | about 2.8 + 2.5 ms |
| 640×360 NV12 / BGRA, same | 20/20 each | about 1.3 + 1.3 ms |
| A, B, C, then prime E, process F | exact mid(E, F), no ghost of C | — |
| Moving square, then an unrelated noise frame | repetition flag set, output byte-identical to the previous input (NV12 and BGRA) | — |
| 1080p NV12, one frame every 0 / 16 / 33 ms | all exact | 4.9 / 5.2 / 5.6 ms, one 17 ms outlier at 33 ms |
| Same, viewer rendering 60 fps in another process | — | 5.0 / 5.2 ms at 0 / 33 ms pacing |
| 900 px wide block of new noise every frame, 0 / 100 / 300 rows | all exact | 5.1 / 5.4 / 6.9 ms |

The first call of a session returns the input itself. Priming costs about as much as processing, so the worker primes only when a pair does not continue from the last frame fed.

**Defect in NvOFFRUC 5.0.7: format switch.** Within one process, sessions with the same format and different sizes work (1080p, then 720p, then 1080p NV12 all exact). After a session with the other surface format, every later session returns the current input instead of a midpoint, quickly (0.3–1.4 ms) and with the repetition flag clear, even after switching back. A new CUDA context before the next session avoids it, as does unloading and reloading `NvOFFRUC.dll` (both unmapped `NvOFFRUC.dll` and `cudart64_110.dll`). The adapter therefore creates a context and loads the DLL per session. A format change without either reset broke FRUC again.

**In the viewer.** `check-effects.ps1` (6 s per case, 1080p NV12, hidden window) on the final build:

| Case | Motion: shown / generated | FRUC: shown / generated | FRUC status |
|---|---|---|---|
| Paired 60, off | 354 / 0 | 354 / 0 | — |
| Paired 60, on | 354 / 174 | 354 / 134 | `LATE 0  FALLBACK 32` |
| Distinct 60 | 353 / 0 | 354 / 0 | `LATE 0  FALLBACK 0` |
| Native 30 | 352 / 175 | 332 / 154 | `LATE 0  FALLBACK 13` |

Earlier runs of the same build showed `LATE 1` and, in 8 s visible-window runs, `LATE 8–9` with `FALLBACK 34`. The adapter call itself averages 9.3 ms in the viewer (155 calls): about 4.5 ms for rejected midpoints (no readback, FRUC skips most of its pipeline) and 8–13 ms for real ones. The `FRUC jobs` debug line reported 8.9–10.8 ms average, 13–16 ms maximum (one batch 31 ms) and 0–2 primes per 60 jobs, so byte-identical synthetic repeats continue as intended. Buffer handling around the call adds about 0.15 ms. Window visibility made no difference. The synthetic pattern (colour bars, a moving bar, a large changing frame counter) costs FRUC about twice the standalone square. Real game footage with motion across the whole frame may cost more.

Present timing differs from Motion. Steady one-second windows with FRUC showed present intervals of about 1–5 ms minimum and 28–37 ms maximum, while Motion and effects off stayed between 14 and 19 ms. Ready→present averaged 5.3–6.1 ms (paired) and 13.8–14.0 ms (native 30) with FRUC, compared with 1.8–2.0 and 10.3–10.6 ms with Motion. The main thread blocks on the FRUC worker for up to 14 ms, which shifts midpoint presents late within their slot. Whether the display then repeats a frame is not observable with the current metrics. DXGI frame statistics or a camera would tell.

**Extracted preview.** `dist/FrameRush-1.0.0-effects-preview-windows-x64.zip` (SHA-256 `D6DBB052E69C107A76991E2C8A1A916F3F5768967519B82F9F008C213F93E3B5`) contains the viewer, README, license, installer, the video effects guide, `build-fruc.ps1`, `check-effects.ps1` and the adapter source, no DLLs. Following VIDEO_EFFECTS.md from a fresh extraction, `build-fruc.ps1 -SdkRoot C:\OpticalFlowSDK -Check` built the adapter, copied the two NVIDIA files next to the extracted EXE and passed 4/4: paired-on 133 generated, `LATE 0  FALLBACK 32`, native 30 154 generated, `LATE 0  FALLBACK 11`.

**Open.**

- Judge FRUC smoothness on the PS5 against Motion and effects off. If the late presents cause visible judder, compute midpoints one slot ahead or present them on a timer, as native 30 does for originals.
- Measure FRUC cost and the `FALLBACK` rate on real footage. About 20% of synthetic pairs fell back, possibly because of the changing counter.
- Check the `primes` count on real paired input. The worker continues across a byte-identical repeat or one within the cadence tolerance (`compare`) with the next sequence number. If the card's repeats differ more, every paired job primes and costs about twice as much.
- Resolved after the merge: without `--frame-gen`, the first `G` picks NVIDIA when `FrameRushFruc.dll` sits next to the EXE, otherwise Motion. If NVIDIA then fails, that automatic choice switches to Motion and the toast says so. An explicit `--frame-gen nvidia` keeps showing the original on failure.
- Transfers use pageable memory. Upload and readback took 0.2–0.5 ms per 1080p frame in the probes, so pinned buffers are not a priority.

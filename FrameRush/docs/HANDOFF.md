# FrameRush handoff for Opus · 2026-12-14

Work in `FrameRush/` on `codex/framerush-performance` in the Hattinga/hattis-projekte monorepo. The viewer already exists. The early MVP milestones in CLAUDE.md are historical. Run `git status -sb`, `git log -8 --oneline -- .` and inspect uncommitted changes first. Keep other projects and the parent .codex directory out of commits. Jonas wants verified checkpoints committed and pushed regularly on the work branch. No merge or release requested.

## Goal and scope

- PS5 via UGREEN 25854, Windows x64, target RTX 5060 Ti desktop at 1920×1080 60 Hz. The development laptop has AMD graphics. No tests with real PS5, UGREEN or NVIDIA hardware for this change.
- Performance work already pushed in `092f17e`, `d0ad69b`, `e9223aa`. README records the synthetic baseline, methodology and limitations. Preserve the existing low-latency path by default.
- A 30 fps game can send A A B B C C over HDMI at 60 Hz. Show a cadence estimate on O. G enables interpolation. Do not equate capture or presentation rate with engine frames or input responsiveness.
- HDMI carries the final image. The [Streamline guide](https://github.com/NVIDIA-RTX/Streamline/blob/main/docs/ProgrammingGuideDLSS_G.md) requires game buffers such as depth and motion vectors for DLSS Frame Generation. [NVIDIA's DLSS 5 SDK access update](https://forums.developer.nvidia.com/t/official-dlss-5-neural-rendering-plugin-access-for-unreal-engine-5-8-2/382731) describes partner-only availability. Revisit only if there is an official API supporting video-only input. Never label this implementation DLSS.

## Checkpoints

1. Optional bridge in `native/vfx/adapter.cpp` and `scripts/build-vfx.ps1`. The bridge exports versioned C functions for create/run/destroy. Inputs and output are tightly packed BGRA8. Bit 0 selects 2× Video Frame Generation and bit 1 selects Video Super Resolution Deblur Medium at 1:1. One session on one thread. All calls are synchronous inside the worker. Compare against [NVIDIA VFX samples](https://github.com/NVIDIA-Maxine/VFX-SDK-Samples/tree/52011f8) if SDK headers change.
2. Viewer integration in `src/effects`, `src/app.rs`, `src/cli.rs`, `src/capture` and `src/render`. Debug tests passed (86, 3 ignored), Clippy clean. Early DX12 synthetic tests showed 30 fps input with 60 presents/s after warm-up, detected paired input and zero interpolation on live-rate synthetic 60. The CPU mock with both effects produced 141 midpoints at 640×360 in 5 s. One 1080p mock run missed every deadline with 15.9 ms ready-to-present even on passthrough. Investigate waiting on FIFO before starting effects.
3. Before packaging, check mid-stream format changes, late timers, metrics, fmt, Clippy, debug/release tests and synthetic smoke runs. Write end-user setup in `docs/VIDEO_EFFECTS.md` and package via `./scripts/package.ps1 -Preview`.

## Safety and verification

```powershell
cargo fmt --check
cargo clippy --locked --all-targets -- -D warnings
cargo test --locked
cargo test --release --locked
cargo build --release --locked
.\target\release\framerush.exe --synthetic-pairs --frame-gen motion --no-audio --overlay --exit-after 10
```

Avoid blanket `--ignored` runs because some tests open attached devices. Logs are at `%LOCALAPPDATA%\FrameRush\framerush.log`. Use isolated APPDATA and LOCALAPPDATA in the test shell to preserve preferences. Never publish SDK files, NGC credentials, build output or mock DLLs. A temporary mock in ignored `target/vfx-mock` performs a CPU average and identity deblur. MSVC compilation against that mock and direct ABI tests for all three flag combinations, padded rows and invalid arguments passed. This checks integration only. Actual NVIDIA headers, loading the models, output quality, latency and GPU performance remain unverified.

//! Optional FrameRushFruc.dll: NVIDIA Optical Flow FRUC. The CUDA context
//! lives on one worker. Never queue another frame while it is still busy.
#[cfg(windows)]
mod native;

use std::sync::Arc;
use std::sync::mpsc::{self, Receiver, SyncSender, TryRecvError};
use std::time::{Duration, Instant};

use crate::capture::{Frame, PixelFormat};

/// The optional adapter sits next to the EXE (see scripts/build-fruc.ps1).
fn adapter_path() -> Option<std::path::PathBuf> {
    std::env::current_exe()
        .ok()
        .map(|exe| exe.with_file_name("FrameRushFruc.dll"))
}

/// Whether the NVIDIA adapter is installed. Says nothing about the driver,
/// the NVIDIA runtime files or the GPU, which load on first use.
pub(super) fn installed() -> bool {
    cfg!(windows) && adapter_path().is_some_and(|p| p.is_file())
}

#[derive(Clone, Copy, PartialEq, Eq)]
struct Config {
    width: u32,
    height: u32,
    format: PixelFormat,
}

impl Config {
    fn of(frame: &Frame) -> Self {
        Self {
            width: frame.width,
            height: frame.height,
            format: frame.format,
        }
    }
}

struct Job {
    prev: Frame,
    current: Frame,
}

/// Every job gets exactly one reply after the initial `Ready`.
enum Reply {
    Ready,
    Midpoint(Frame),
    /// FRUC judged the midpoint unreliable (cut, occlusion): show the original.
    Fallback,
    Failed(String),
}

struct Worker {
    config: Config,
    jobs: SyncSender<Job>,
    results: Receiver<Reply>,
    busy: bool,
}

#[derive(Default)]
pub(super) struct Backend {
    worker: Option<Worker>,
    failed: bool,
    pub(super) late: u64,
    pub(super) fallback: u64,
    pub(super) error: Option<String>,
}

impl Backend {
    pub(super) fn status(&self) -> &'static str {
        match &self.worker {
            _ if self.failed => "  RTX UNAVAILABLE",
            Some(w) if !w.busy => "  RTX READY",
            _ => "  RTX WAITING",
        }
    }

    pub(super) fn failed(&self) -> bool {
        self.failed
    }

    fn fail(&mut self, err: String) {
        tracing::warn!(%err, "NVIDIA frame generation disabled, continuing with original video");
        self.worker = None;
        self.failed = true;
        self.error = Some(err);
    }

    /// Starts the worker for `current`'s format on first use, so that the
    /// runtime is ready by the first pair. With a pair, returns its midpoint
    /// if it is ready within the 60 Hz slot that began at `slot`.
    pub(super) fn run(
        &mut self,
        current: &Frame,
        prev: Option<&Frame>,
        slot: Instant,
    ) -> Option<Frame> {
        if self.failed {
            return None;
        }
        let config = Config::of(current);
        if self.worker.as_ref().is_none_or(|w| w.config != config) {
            match Worker::start(config) {
                Ok(worker) => self.worker = Some(worker),
                Err(err) => {
                    self.fail(err);
                    return None;
                }
            }
        }
        let worker = self.worker.as_mut()?;
        // A result from a timed-out request can never replace a newer image.
        if worker.busy {
            match worker.results.try_recv() {
                Ok(Reply::Failed(err)) => {
                    self.fail(err);
                    return None;
                }
                Ok(_) => worker.busy = false,
                Err(TryRecvError::Empty) => return None,
                Err(TryRecvError::Disconnected) => {
                    self.fail("RTX worker stopped".into());
                    return None;
                }
            }
        }
        let prev = prev.filter(|p| Config::of(p) == config)?;
        let budget = Duration::from_millis(14).saturating_sub(slot.elapsed());
        if budget.is_zero() {
            self.late += 1;
            return None;
        }
        if worker
            .jobs
            .try_send(Job {
                prev: prev.clone(),
                current: current.clone(),
            })
            .is_err()
        {
            self.fail("RTX worker stopped".into());
            return None;
        }
        // Keep enough of a 60 Hz slot for upload and present. Timed-out
        // jobs are still owned by the worker until FRUC returns.
        match worker.results.recv_timeout(budget) {
            Ok(Reply::Midpoint(image)) => Some(image),
            Ok(Reply::Fallback) => {
                self.fallback += 1;
                None
            }
            Ok(Reply::Ready) => None,
            Ok(Reply::Failed(err)) => {
                self.fail(err);
                None
            }
            Err(_) => {
                worker.busy = true;
                self.late += 1;
                None
            }
        }
    }
}

impl Worker {
    fn start(config: Config) -> Result<Self, String> {
        let (jobs, requests) = mpsc::sync_channel(1);
        let (tx, results) = mpsc::sync_channel(1);
        std::thread::Builder::new()
            .name("video-effects".into())
            .spawn(move || {
                if let Err(e) = process(config, requests, &tx) {
                    let _ = tx.send(Reply::Failed(e));
                }
            })
            .map_err(|e| e.to_string())?;
        // Wait for the worker's ready signal before submitting any work.
        Ok(Self {
            config,
            jobs,
            results,
            busy: true,
        })
    }
}

/// FRUC keeps the last frame it was fed and must see each image only once.
/// A pair continues from it when its left frame is that same image: the
/// previous right frame at native 30 fps, or the HDMI repeat that followed
/// it, byte-identical or within the cadence check's tolerance for capture
/// noise. Anything else (a gap, a timeout, a changed image) restarts from
/// `prev`, which costs a second FRUC call.
fn continues(fed: Option<&Frame>, prev: &Frame) -> bool {
    fed.is_some_and(|last| {
        Config::of(last) == Config::of(prev)
            && last.color == prev.color
            && (Arc::ptr_eq(&last.data, &prev.data)
                || last.data == prev.data
                || (prev.sequence == last.sequence.wrapping_add(1) && super::compare(last, prev).0))
    })
}

#[cfg(windows)]
fn process(config: Config, requests: Receiver<Job>, tx: &SyncSender<Reply>) -> Result<(), String> {
    use crate::capture::FrameBuffers;

    let len = config
        .format
        .frame_len(config.width, config.height)
        .ok_or("invalid size")?;
    let mut session = native::Session::new(config, len)?;
    let mut fed: Option<Frame> = None;
    let mut outputs = FrameBuffers::default();
    // Signal that the runtime is ready without allocating a video frame.
    if tx.send(Reply::Ready).is_err() {
        return Ok(());
    }
    // Per-batch timing of the synchronous FRUC call, for the debug log.
    let (mut jobs, mut primes, mut total, mut worst) = (0u32, 0u32, Duration::ZERO, Duration::ZERO);
    for job in requests {
        let prime = (!continues(fed.as_ref(), &job.prev)).then_some(job.prev.data.as_slice());
        let started = Instant::now();
        let mut status = Ok(false);
        let data = outputs.fill(|dst| {
            dst.resize(len, 0);
            status = session.run(prime, &job.current.data, dst);
        });
        let midpoint = status?;
        let took = started.elapsed();
        jobs += 1;
        primes += u32::from(prime.is_some());
        total += took;
        worst = worst.max(took);
        if jobs == 60 {
            tracing::debug!(
                avg_ms = format!("{:.2}", total.as_secs_f64() * 1000.0 / 60.0),
                max_ms = format!("{:.2}", worst.as_secs_f64() * 1000.0),
                primes,
                "FRUC jobs"
            );
            (jobs, primes, total, worst) = (0, 0, Duration::ZERO, Duration::ZERO);
        }
        let reply = if midpoint {
            Reply::Midpoint(Frame {
                data,
                ..job.current.clone()
            })
        } else {
            Reply::Fallback
        };
        fed = Some(job.current);
        if tx.send(reply).is_err() {
            break;
        }
    }
    Ok(())
}

#[cfg(not(windows))]
fn process(_: Config, _: Receiver<Job>, _: &SyncSender<Reply>) -> Result<(), String> {
    Err("NVIDIA effects require Windows".into())
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::capture::ColorSpace;

    fn image(sequence: u64, value: u8) -> Frame {
        Frame {
            sequence,
            frame_rate: crate::capture::FrameRate::new(60, 1).unwrap(),
            width: 2,
            height: 2,
            format: PixelFormat::Nv12,
            color: ColorSpace::BT709_LIMITED,
            ready_at: Instant::now(),
            data: vec![value; 6].into(),
        }
    }

    #[test]
    fn busy_worker_discards_stale_results_and_never_queues_a_second_job() {
        let (jobs, requests) = mpsc::sync_channel(1);
        let (tx, results) = mpsc::sync_channel(1);
        let mut backend = Backend {
            worker: Some(Worker {
                config: Config::of(&image(0, 0)),
                jobs,
                results,
                busy: true,
            }),
            ..Backend::default()
        };
        let prev = image(1, 10);
        let current = image(2, 20);
        let run = |b: &mut Backend, at| b.run(&current, Some(&prev), at);
        assert!(run(&mut backend, current.ready_at).is_none());
        assert!(requests.try_recv().is_err());
        tx.send(Reply::Ready).unwrap();
        let expired = current.ready_at - Duration::from_secs(1);
        assert!(run(&mut backend, expired).is_none());
        assert_eq!(backend.late, 1);
        assert!(requests.try_recv().is_err());
        // A ready worker may now answer a fresh request.
        tx.send(Reply::Midpoint(current.clone())).unwrap();
        let result = run(&mut backend, Instant::now()).unwrap();
        assert_eq!(requests.try_recv().unwrap().current.sequence, 2);
        assert_eq!(result.sequence, 2);
        // A rejected midpoint shows the original without disabling FRUC.
        tx.send(Reply::Fallback).unwrap();
        assert!(run(&mut backend, Instant::now()).is_none());
        assert_eq!(backend.fallback, 1);
        assert!(!backend.failed);
        requests.try_recv().unwrap();
        tx.send(Reply::Failed("adapter failed".into())).unwrap();
        assert!(run(&mut backend, Instant::now()).is_none());
        assert!(backend.failed);
        assert_eq!(backend.error.as_deref(), Some("adapter failed"));
        assert!(backend.worker.is_none());
    }

    #[test]
    fn pairs_without_a_left_frame_or_with_another_size_send_no_job() {
        let (jobs, requests) = mpsc::sync_channel(1);
        let (_tx, results) = mpsc::sync_channel(1);
        let current = image(2, 20);
        let mut backend = Backend {
            worker: Some(Worker {
                config: Config::of(&current),
                jobs,
                results,
                busy: false,
            }),
            ..Backend::default()
        };
        assert!(backend.run(&current, None, Instant::now()).is_none());
        let mut other = image(1, 10);
        other.width = 4;
        assert!(
            backend
                .run(&current, Some(&other), Instant::now())
                .is_none()
        );
        assert!(requests.try_recv().is_err());
        assert!(!backend.failed);
    }

    #[test]
    fn fruc_continues_only_from_the_same_image() {
        let a = image(1, 10);
        assert!(!continues(None, &a));
        assert!(continues(Some(&a), &a));
        // A separately captured, byte-identical HDMI repeat continues.
        assert!(continues(Some(&a), &image(2, 10)));
        assert!(!continues(Some(&a), &image(2, 30)));
        let mut full = image(2, 10);
        full.color.range = crate::capture::YuvRange::Full;
        assert!(!continues(Some(&a), &full));
    }

    #[test]
    fn fruc_continues_across_a_noisy_hdmi_repeat_only_in_sequence() {
        let frame = |sequence, noise: u8| {
            let mut f = image(sequence, 0);
            // Large enough for the sparse comparison to tolerate one sample.
            f.width = 640;
            f.height = 360;
            let mut data: Vec<u8> = (0..640 * 360 * 3 / 2).map(|i| (i % 200) as u8).collect();
            // Capture noise: one luma value off by more than the threshold.
            data[0] = data[0].wrapping_add(noise);
            f.data = data.into();
            f
        };
        let b = frame(10, 0);
        let repeat = frame(11, 20);
        assert_ne!(b.data, repeat.data);
        assert!(continues(Some(&b), &repeat));
        // The same near-twin after a gap, or a genuinely new image, restarts.
        assert!(!continues(Some(&b), &frame(12, 20)));
        let mut changed = frame(11, 0);
        std::sync::Arc::make_mut(&mut changed.data)[..640 * 360].fill(255);
        assert!(!continues(Some(&b), &changed));
    }
}

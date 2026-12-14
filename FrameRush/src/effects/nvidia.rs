//! Optional FrameRushVfx.dll. The SDK and its CUDA context live on one
//! worker. Never queue another frame while a model is loading or still busy.
mod color;
#[cfg(windows)]
mod native;

use std::sync::mpsc::{self, Receiver, SyncSender, TryRecvError};
use std::time::{Duration, Instant};

use crate::capture::{Frame, FrameBuffers, PixelFormat};

#[derive(Clone, Copy, PartialEq, Eq)]
struct Config {
    width: u32,
    height: u32,
    generate: bool,
    deblur: bool,
}

struct Job {
    prev: Option<Frame>,
    current: Frame,
}

struct Worker {
    config: Config,
    jobs: SyncSender<Job>,
    results: Receiver<Reply>,
    busy: bool,
}

// None acknowledges model initialization. Every job then has one reply.
type Reply = Result<Option<Frame>, String>;

#[derive(Default)]
pub(super) struct Backend {
    worker: Option<Worker>,
    failed: bool,
    pub(super) late: u64,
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

    fn fail(&mut self, err: String) {
        tracing::warn!(%err, "NVIDIA video effects disabled, continuing with original video");
        self.worker = None;
        self.failed = true;
        self.error = Some(err);
    }

    pub(super) fn run(
        &mut self,
        current: &Frame,
        prev: Option<&Frame>,
        generate: bool,
        deblur: bool,
        slot: Instant,
    ) -> Option<Frame> {
        if self.failed {
            return None;
        }
        let config = Config {
            width: current.width,
            height: current.height,
            generate,
            deblur,
        };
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
                Ok(Ok(_)) => worker.busy = false,
                Ok(Err(err)) => {
                    self.fail(err);
                    return None;
                }
                Err(TryRecvError::Empty) => return None,
                Err(TryRecvError::Disconnected) => {
                    self.fail("RTX worker stopped".into());
                    return None;
                }
            }
        }
        if prev.is_none() && !deblur {
            return None;
        }
        let budget = Duration::from_millis(14).saturating_sub(slot.elapsed());
        if budget.is_zero() {
            self.late += 1;
            return None;
        }
        if worker
            .jobs
            .try_send(Job {
                prev: prev.cloned(),
                current: current.clone(),
            })
            .is_err()
        {
            self.fail("RTX worker stopped".into());
            return None;
        }
        // Keep enough of a 60 Hz slot for upload and present. Timed-out
        // jobs are still owned by the worker until the SDK returns.
        match worker.results.recv_timeout(budget) {
            Ok(Ok(image)) => image,
            Ok(Err(err)) => {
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
                    let _ = tx.send(Err(e));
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

#[cfg(windows)]
fn process(config: Config, requests: Receiver<Job>, tx: &SyncSender<Reply>) -> Result<(), String> {
    let len = PixelFormat::Bgra8
        .frame_len(config.width, config.height)
        .ok_or("invalid size")?;
    let mut session = native::Session::new(config, len)?;
    let mut current = vec![0; len];
    let mut prev = vec![0; len];
    let mut cached: Option<Frame> = None;
    let mut outputs = FrameBuffers::default();
    // Signal that model loading has finished without allocating a video frame.
    if tx.send(Ok(None)).is_err() {
        return Ok(());
    }
    for job in requests {
        // The last input is often the next pair's left endpoint, or an
        // original now due for deblur. Reuse its BGRA conversion only on
        // exact matches, including separately captured HDMI duplicates.
        let matches_cache = |frame: &Frame| {
            cached.as_ref().is_some_and(|last| {
                last.format == frame.format
                    && last.color == frame.color
                    && (std::sync::Arc::ptr_eq(&last.data, &frame.data) || last.data == frame.data)
            })
        };
        if let Some(frame) = &job.prev {
            if matches_cache(frame) {
                std::mem::swap(&mut prev, &mut current);
            } else {
                color::to_bgra(frame, &mut prev);
            }
        }
        if job.prev.is_some() || !matches_cache(&job.current) {
            color::to_bgra(&job.current, &mut current);
        }
        cached = config.generate.then(|| job.current.clone());
        let previous = job.prev.as_ref().map(|_| prev.as_slice());
        let mut status = Ok(());
        let data = outputs.fill(|dst| {
            dst.resize(len, 0);
            status = session.run(previous, &current, dst);
        });
        status?;
        let image = Frame {
            data,
            format: PixelFormat::Bgra8,
            ..job.current
        };
        if tx.send(Ok(Some(image))).is_err() {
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

    fn image(sequence: u64) -> Frame {
        Frame {
            sequence,
            frame_rate: crate::capture::FrameRate::new(60, 1).unwrap(),
            width: 2,
            height: 2,
            format: PixelFormat::Bgra8,
            color: ColorSpace::BT709_LIMITED,
            ready_at: Instant::now(),
            data: vec![0; 16].into(),
        }
    }

    #[test]
    fn busy_worker_discards_stale_results_and_never_queues_a_second_job() {
        let (jobs, requests) = mpsc::sync_channel(1);
        let (tx, results) = mpsc::sync_channel(1);
        let mut backend = Backend {
            worker: Some(Worker {
                config: Config {
                    width: 2,
                    height: 2,
                    generate: true,
                    deblur: false,
                },
                jobs,
                results,
                busy: true,
            }),
            ..Backend::default()
        };
        let prev = image(1);
        let current = image(2);
        assert!(
            backend
                .run(&current, Some(&prev), true, false, current.ready_at)
                .is_none()
        );
        assert!(requests.try_recv().is_err());
        tx.send(Ok(Some(prev.clone()))).unwrap();
        let expired = current.ready_at - Duration::from_secs(1);
        assert!(
            backend
                .run(&current, Some(&prev), true, false, expired)
                .is_none()
        );
        assert_eq!(backend.late, 1);
        assert!(requests.try_recv().is_err());
        // A ready worker may now answer a fresh request.
        tx.send(Ok(Some(current.clone()))).unwrap();
        let result = backend
            .run(&current, Some(&prev), true, false, Instant::now())
            .unwrap();
        assert_eq!(requests.try_recv().unwrap().current.sequence, 2);
        assert_eq!(result.sequence, 2);
        tx.send(Err("adapter failed".into())).unwrap();
        assert!(
            backend
                .run(&current, Some(&prev), true, false, Instant::now())
                .is_none()
        );
        assert!(backend.failed);
        assert_eq!(backend.error.as_deref(), Some("adapter failed"));
        assert!(backend.worker.is_none());
    }
}

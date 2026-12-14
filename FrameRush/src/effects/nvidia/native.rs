//! C ABI shared with native/fruc. Never load a plugin by bare name or from
//! the working directory. Only an explicit NVIDIA option enters this module.
use std::ffi::c_void;
use std::ptr::{self, NonNull};

use libloading::os::windows::{LOAD_WITH_ALTERED_SEARCH_PATH, Library};

use super::Config;
use crate::capture::PixelFormat;

type Create = unsafe extern "C" fn(u32, u32, u32, *mut *mut c_void) -> i32;
type Run = unsafe extern "C" fn(*mut c_void, *const u8, *const u8, *mut u8, *mut u32) -> i32;
type Destroy = unsafe extern "C" fn(*mut c_void);

const MIDPOINT: u32 = 1;

pub(super) struct Session {
    _library: Library,
    handle: NonNull<c_void>,
    bytes: usize,
    run: Run,
    destroy: Destroy,
}

/// Status codes documented in native/fruc/adapter.cpp.
fn describe(status: i32) -> String {
    match status {
        2 => "NVIDIA driver, NvOFFRUC.dll or cudart64_110.dll missing - see build-fruc.ps1".into(),
        3 => "NvOFFRUC.dll or cudart64_110.dll is not signed by NVIDIA".into(),
        2001 => "this GPU has no NVIDIA optical flow hardware (Turing or newer)".into(),
        s @ 1000..2000 => format!("CUDA error {}", s - 1000),
        s @ 2000.. => format!("NVIDIA FRUC error {}", s - 2000),
        s => format!("adapter error {s}"),
    }
}

impl Session {
    /// Must be created, used and dropped on one thread (the CUDA context
    /// belongs to the creating thread).
    pub(super) fn new(config: Config, bytes: usize) -> Result<Self, String> {
        let path = std::env::current_exe()
            .map_err(|e| e.to_string())?
            .with_file_name("FrameRushFruc.dll");
        if !path.is_file() {
            return Err("Missing FrameRushFruc.dll - see build-fruc.ps1".into());
        }
        let format = match config.format {
            PixelFormat::Nv12 => 0,
            PixelFormat::Bgra8 => 1,
        };
        let mut handle = ptr::null_mut();
        // SAFETY: the installed companion exports this versioned C ABI.
        // Resolve all symbols before creating a handle. Keep the module
        // loaded until after destroy, including on the worker shutdown path.
        unsafe {
            let library = Library::load_with_flags(&path, LOAD_WITH_ALTERED_SEARCH_PATH)
                .map_err(|e| format!("Cannot load {}: {e}", path.display()))?;
            let create = *library
                .get::<Create>(b"fr_fruc_create_v1\0")
                .map_err(|e| e.to_string())?;
            let run = *library
                .get::<Run>(b"fr_fruc_run_v1\0")
                .map_err(|e| e.to_string())?;
            let destroy = *library
                .get::<Destroy>(b"fr_fruc_destroy_v1\0")
                .map_err(|e| e.to_string())?;
            let status = create(config.width, config.height, format, &mut handle);
            if status != 0 {
                return Err(format!(
                    "NVIDIA frame generation unavailable: {}",
                    describe(status)
                ));
            }
            let handle = NonNull::new(handle).ok_or("Missing NVIDIA session")?;
            tracing::info!(
                width = config.width,
                height = config.height,
                format = config.format.name(),
                "NVIDIA optical flow frame generation ready"
            );
            Ok(Self {
                _library: library,
                handle,
                bytes,
                run,
                destroy,
            })
        }
    }

    /// Feeds `current`, after `prime` if FRUC must restart from another
    /// frame. Returns whether `output` now holds the midpoint between the
    /// two; `false` means FRUC preferred to repeat the earlier frame.
    pub(super) fn run(
        &mut self,
        prime: Option<&[u8]>,
        current: &[u8],
        output: &mut [u8],
    ) -> Result<bool, String> {
        if current.len() != self.bytes
            || output.len() != self.bytes
            || prime.is_some_and(|p| p.len() != self.bytes)
        {
            return Err("NVIDIA frame size mismatch".into());
        }
        let mut flags = 0;
        // SAFETY: live handle on its creating thread, frame-sized inputs and
        // an exclusive destination, all valid for this synchronous call.
        let status = unsafe {
            (self.run)(
                self.handle.as_ptr(),
                prime.map_or(ptr::null(), |p| p.as_ptr()),
                current.as_ptr(),
                output.as_mut_ptr(),
                &mut flags,
            )
        };
        if status != 0 {
            return Err(format!(
                "NVIDIA frame generation failed: {}",
                describe(status)
            ));
        }
        Ok(flags & MIDPOINT != 0)
    }
}

impl Drop for Session {
    fn drop(&mut self) {
        // SAFETY: sole owner, called on the creating thread before DLL unload.
        unsafe { (self.destroy)(self.handle.as_ptr()) };
    }
}

#[cfg(test)]
mod tests {
    use super::describe;

    #[test]
    fn adapter_statuses_are_readable() {
        assert!(describe(2).contains("NvOFFRUC.dll"));
        assert!(describe(3).contains("not signed"));
        assert!(describe(2001).contains("optical flow hardware"));
        assert_eq!(describe(1002), "CUDA error 2");
        assert_eq!(describe(2009), "NVIDIA FRUC error 9");
        assert_eq!(describe(4), "adapter error 4");
    }
}

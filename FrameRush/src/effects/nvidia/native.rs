//! C ABI shared with native/vfx. Never load a plugin by bare name or from
//! the working directory. Only an explicit NVIDIA option enters this module.
use std::ffi::c_void;
use std::ptr::{self, NonNull};

use libloading::os::windows::{LOAD_WITH_ALTERED_SEARCH_PATH, Library};

use super::Config;

type Create = unsafe extern "C" fn(u32, u32, u32, *mut *mut c_void) -> i32;
type Run = unsafe extern "C" fn(*mut c_void, *const u8, *const u8, *mut u8) -> i32;
type Destroy = unsafe extern "C" fn(*mut c_void);

pub(super) struct Session {
    _library: Library,
    handle: NonNull<c_void>,
    bytes: usize,
    run: Run,
    destroy: Destroy,
}

impl Session {
    pub(super) fn new(config: Config, bytes: usize) -> Result<Self, String> {
        let path = std::env::current_exe()
            .map_err(|e| e.to_string())?
            .with_file_name("FrameRushVfx.dll");
        if !path.is_file() {
            return Err("Missing FrameRushVfx.dll - see build-vfx.ps1".into());
        }
        let flags = u32::from(config.generate) | (u32::from(config.deblur) << 1);
        let mut handle = ptr::null_mut();
        // SAFETY: the installed companion exports this versioned C ABI.
        // Resolve all symbols before creating a handle. Keep the module
        // loaded until after destroy, including on the worker shutdown path.
        unsafe {
            let library = Library::load_with_flags(&path, LOAD_WITH_ALTERED_SEARCH_PATH)
                .map_err(|e| format!("Cannot load {} or NVIDIA runtime: {e}", path.display()))?;
            let create = *library
                .get::<Create>(b"fr_vfx_create_v1\0")
                .map_err(|e| e.to_string())?;
            let run = *library
                .get::<Run>(b"fr_vfx_run_v1\0")
                .map_err(|e| e.to_string())?;
            let destroy = *library
                .get::<Destroy>(b"fr_vfx_destroy_v1\0")
                .map_err(|e| e.to_string())?;
            let status = create(config.width, config.height, flags, &mut handle);
            if status != 0 {
                return Err(format!("NVIDIA effects initialization failed ({status})"));
            }
            let handle = NonNull::new(handle).ok_or("Missing NVIDIA session")?;
            tracing::info!(
                width = config.width,
                height = config.height,
                flags,
                "NVIDIA video effects ready"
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

    pub(super) fn run(
        &mut self,
        prev: Option<&[u8]>,
        current: &[u8],
        output: &mut [u8],
    ) -> Result<(), String> {
        if current.len() != self.bytes
            || output.len() != self.bytes
            || prev.is_some_and(|p| p.len() != self.bytes)
        {
            return Err("NVIDIA frame size mismatch".into());
        }
        // SAFETY: live thread-local handle, tightly packed BGRA, optional
        // previous input and exclusive destination valid for this sync call.
        let status = unsafe {
            (self.run)(
                self.handle.as_ptr(),
                prev.map_or(ptr::null(), |p| p.as_ptr()),
                current.as_ptr(),
                output.as_mut_ptr(),
            )
        };
        if status != 0 {
            return Err(format!("NVIDIA effects failed ({status})"));
        }
        Ok(())
    }
}

impl Drop for Session {
    fn drop(&mut self) {
        // SAFETY: sole owner, called on the creating thread before DLL unload.
        unsafe { (self.destroy)(self.handle.as_ptr()) };
    }
}

// Optional Windows x64 bridge to NVIDIA Optical Flow FRUC (Optical Flow SDK
// 5.x, NvOFFRUC.dll). One synchronous session per worker thread; every call of
// a session must come from the thread that created it. No SDK types or
// borrowed images cross the ABI.
//
// Inputs and the output are tightly packed NV12 or BGRA8 frames, as FrameRush
// publishes them. FRUC keeps the last frame it was given: a call either
// continues from the previous call's `current`, or passes `prime` to restart
// from another frame (fed with bSkipWarp, which updates the state only).
//
// Measured on an RTX 5060 Ti with SDK 5.0.7 (see docs/HANDOFF.md):
// - Changing the surface format (NV12 <-> ARGB) inside one CUDA context makes
//   later sessions silently return the input instead of a midpoint, even
//   after switching back. A fresh context per session avoids it, so each
//   session owns its context and its own load of the FRUC DLL.
// - FRUC identifies a resource by the address of its CUdeviceptr variable.
//   The session therefore lives on the heap and never moves.
//
// Status codes: 0 success; 1 bad argument; 2 missing runtime (driver,
// NvOFFRUC.dll or cudart64_110.dll); 3 runtime not signed by NVIDIA;
// 4 native exception; 1000 + CUresult; 2000 + NvOFFRUC_STATUS.
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <softpub.h>
#include <wintrust.h>

#include <cstdint>
#include <memory>
#include <string>

#include "cuda.h"
#include "NvOFFRUC.h"

#pragma comment(lib, "wintrust.lib")
#pragma comment(lib, "crypt32.lib")

namespace {
constexpr uint32_t nv12 = 0, bgra8 = 1;
constexpr uint32_t flag_midpoint = 1;
constexpr int32_t bad_argument = 1, missing_runtime = 2, untrusted_runtime = 3,
                  native_exception = 4, cuda_error = 1000, fruc_error = 2000;
// Driver ABI requested through cuGetProcAddress, as in NVIDIA's FRUC sample.
constexpr int cuda_abi = 11020;

#define CHECK(call)                                  \
    do {                                             \
        const int32_t status_ = (call);              \
        if (status_ != 0) return status_;            \
    } while (false)
#define CHECK_CU(call)                                         \
    do {                                                       \
        const CUresult status_ = (call);                       \
        if (status_ != CUDA_SUCCESS) return cuda_error + int32_t(status_); \
    } while (false)
#define CHECK_FRUC(call)                                       \
    do {                                                       \
        const NvOFFRUC_STATUS status_ = (call);                \
        if (status_ != NvOFFRUC_SUCCESS) return fruc_error + int32_t(status_); \
    } while (false)

typedef CUresult(CUDAAPI *GetProc)(const char *, void **, int, cuuint64_t);
typedef CUresult(CUDAAPI *Init)(unsigned int);
typedef CUresult(CUDAAPI *DeviceGet)(CUdevice *, int);
typedef CUresult(CUDAAPI *CtxCreate)(CUcontext *, unsigned int, CUdevice);
typedef CUresult(CUDAAPI *CtxDestroy)(CUcontext);
typedef CUresult(CUDAAPI *CtxSetCurrent)(CUcontext);
typedef CUresult(CUDAAPI *MemAlloc)(CUdeviceptr *, size_t);
typedef CUresult(CUDAAPI *MemFree)(CUdeviceptr);
typedef CUresult(CUDAAPI *MemcpyHtoD)(CUdeviceptr, const void *, size_t);
typedef CUresult(CUDAAPI *MemcpyDtoH)(void *, CUdeviceptr, size_t);

// True only for a valid Authenticode signature whose signer is NVIDIA.
// Revocation is not checked so that starting the viewer never goes online.
bool signed_by_nvidia(const std::wstring &path) {
    WINTRUST_FILE_INFO file = {};
    file.cbStruct = sizeof(file);
    file.pcwszFilePath = path.c_str();
    WINTRUST_DATA data = {};
    data.cbStruct = sizeof(data);
    data.dwUIChoice = WTD_UI_NONE;
    data.fdwRevocationChecks = WTD_REVOKE_NONE;
    data.dwUnionChoice = WTD_CHOICE_FILE;
    data.pFile = &file;
    data.dwStateAction = WTD_STATEACTION_VERIFY;
    data.dwProvFlags = WTD_CACHE_ONLY_URL_RETRIEVAL;
    GUID action = WINTRUST_ACTION_GENERIC_VERIFY_V2;
    bool trusted = WinVerifyTrust(nullptr, &action, &data) == ERROR_SUCCESS;
    if (trusted) {
        trusted = false;
        const auto *provider = WTHelperProvDataFromStateData(data.hWVTStateData);
        const auto *signer = provider ? WTHelperGetProvSignerFromChain(
                                            const_cast<CRYPT_PROVIDER_DATA *>(provider), 0, FALSE, 0)
                                      : nullptr;
        if (signer && signer->csCertChain > 0 && signer->pasCertChain[0].pCert) {
            wchar_t name[128] = {};
            CertGetNameStringW(signer->pasCertChain[0].pCert, CERT_NAME_SIMPLE_DISPLAY_TYPE, 0,
                               nullptr, name, 128);
            trusted = std::wstring(name) == L"NVIDIA Corporation";
        }
    }
    data.dwStateAction = WTD_STATEACTION_CLOSE;
    WinVerifyTrust(nullptr, &action, &data);
    return trusted;
}

// Directory of this adapter DLL, with a trailing backslash.
std::wstring adapter_dir() {
    HMODULE self = nullptr;
    if (!GetModuleHandleExW(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS |
                                GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT,
                            reinterpret_cast<LPCWSTR>(&adapter_dir), &self))
        return {};
    std::wstring path(MAX_PATH, L'\0');
    for (;;) {
        const DWORD n = GetModuleFileNameW(self, path.data(), DWORD(path.size()));
        if (n == 0) return {};
        if (n < path.size()) {
            path.resize(n);
            break;
        }
        path.resize(path.size() * 2);
    }
    return path.substr(0, path.find_last_of(L'\\') + 1);
}

struct Session {
    HMODULE driver = nullptr, runtime = nullptr;
    CtxDestroy ctx_destroy = nullptr;
    CtxSetCurrent ctx_set_current = nullptr;
    MemAlloc mem_alloc = nullptr;
    MemFree mem_free = nullptr;
    MemcpyHtoD htod = nullptr;
    MemcpyDtoH dtoh = nullptr;
    PtrToFuncNvOFFRUCRegisterResource fruc_register = nullptr;
    PtrToFuncNvOFFRUCUnregisterResource fruc_unregister = nullptr;
    PtrToFuncNvOFFRUCProcess fruc_process = nullptr;
    PtrToFuncNvOFFRUCDestroy fruc_destroy = nullptr;

    CUcontext ctx = nullptr;
    NvOFFRUCHandle fruc = nullptr;
    // Two inputs alternate so FRUC's previous frame stays intact while the
    // next one uploads. Registered by address: never copy or move these.
    CUdeviceptr render[2] = {}, interp = 0;
    bool registered = false, primed = false;
    int next = 0;
    double time = 0;
    size_t bytes = 0;

    Session() = default;
    Session(const Session &) = delete;
    Session &operator=(const Session &) = delete;

    // Strict reverse order of init, all on the creating thread.
    ~Session() {
        if (ctx && ctx_set_current) ctx_set_current(ctx);
        if (registered) {
            NvOFFRUC_UNREGISTER_RESOURCE_PARAM param = {};
            param.pArrResource[0] = &interp;
            param.pArrResource[1] = &render[0];
            param.pArrResource[2] = &render[1];
            param.uiCount = 3;
            fruc_unregister(fruc, &param);
        }
        if (fruc) fruc_destroy(fruc);
        for (CUdeviceptr p : {render[0], render[1], interp})
            if (p) mem_free(p);
        if (ctx) ctx_destroy(ctx);
        if (runtime) FreeLibrary(runtime);
        if (driver) FreeLibrary(driver);
    }

    int32_t init(uint32_t width, uint32_t height, uint32_t format) {
        bytes = format == nv12 ? size_t(width) * height * 3 / 2 : size_t(width) * height * 4;

        driver = LoadLibraryExW(L"nvcuda.dll", nullptr, LOAD_LIBRARY_SEARCH_SYSTEM32);
        if (!driver) return missing_runtime;
        const auto get_proc = reinterpret_cast<GetProc>(GetProcAddress(driver, "cuGetProcAddress"));
        if (!get_proc) return missing_runtime;
        Init cu_init = nullptr;
        DeviceGet device_get = nullptr;
        CtxCreate ctx_create = nullptr;
        const struct {
            const char *name;
            void **fn;
        } symbols[] = {
            {"cuInit", reinterpret_cast<void **>(&cu_init)},
            {"cuDeviceGet", reinterpret_cast<void **>(&device_get)},
            {"cuCtxCreate", reinterpret_cast<void **>(&ctx_create)},
            {"cuCtxDestroy", reinterpret_cast<void **>(&ctx_destroy)},
            {"cuCtxSetCurrent", reinterpret_cast<void **>(&ctx_set_current)},
            {"cuMemAlloc", reinterpret_cast<void **>(&mem_alloc)},
            {"cuMemFree", reinterpret_cast<void **>(&mem_free)},
            {"cuMemcpyHtoD", reinterpret_cast<void **>(&htod)},
            {"cuMemcpyDtoH", reinterpret_cast<void **>(&dtoh)},
        };
        for (const auto &s : symbols) {
            CHECK_CU(get_proc(s.name, s.fn, cuda_abi, CU_GET_PROC_ADDRESS_DEFAULT));
            if (!*s.fn) return missing_runtime;
        }
        CHECK_CU(cu_init(0));
        CUdevice device = 0;
        CHECK_CU(device_get(&device, 0));
        CHECK_CU(ctx_create(&ctx, 0, device));

        // NVIDIA's runtime is installed next to this adapter. Verify both
        // files before loading; cudart then resolves from the same folder.
        const std::wstring dir = adapter_dir();
        if (dir.empty()) return missing_runtime;
        for (const wchar_t *name : {L"cudart64_110.dll", L"NvOFFRUC.dll"}) {
            const std::wstring path = dir + name;
            if (GetFileAttributesW(path.c_str()) == INVALID_FILE_ATTRIBUTES) return missing_runtime;
            if (!signed_by_nvidia(path)) return untrusted_runtime;
        }
        runtime = LoadLibraryExW((dir + L"NvOFFRUC.dll").c_str(), nullptr,
                                 LOAD_WITH_ALTERED_SEARCH_PATH);
        if (!runtime) return missing_runtime;
        const auto fruc_create = reinterpret_cast<PtrToFuncNvOFFRUCCreate>(
            GetProcAddress(runtime, CreateProcName));
        fruc_register = reinterpret_cast<PtrToFuncNvOFFRUCRegisterResource>(
            GetProcAddress(runtime, RegisterResourceProcName));
        fruc_unregister = reinterpret_cast<PtrToFuncNvOFFRUCUnregisterResource>(
            GetProcAddress(runtime, UnregisterResourceProcName));
        fruc_process = reinterpret_cast<PtrToFuncNvOFFRUCProcess>(
            GetProcAddress(runtime, ProcessProcName));
        fruc_destroy = reinterpret_cast<PtrToFuncNvOFFRUCDestroy>(
            GetProcAddress(runtime, DestroyProcName));
        if (!fruc_create || !fruc_register || !fruc_unregister || !fruc_process || !fruc_destroy)
            return missing_runtime;

        NvOFFRUC_CREATE_PARAM create = {};
        create.uiWidth = width;
        create.uiHeight = height;
        create.pDevice = nullptr; // CUDA resources use the current context
        create.eResourceType = CudaResource;
        create.eSurfaceFormat = format == nv12 ? NV12Surface : ARGBSurface;
        create.eCUDAResourceType = CudaResourceCuDevicePtr;
        CHECK_FRUC(fruc_create(&create, &fruc));

        CHECK_CU(mem_alloc(&render[0], bytes));
        CHECK_CU(mem_alloc(&render[1], bytes));
        CHECK_CU(mem_alloc(&interp, bytes));
        NvOFFRUC_REGISTER_RESOURCE_PARAM resources = {};
        resources.pArrResource[0] = &interp;
        resources.pArrResource[1] = &render[0];
        resources.pArrResource[2] = &render[1];
        resources.uiCount = 3;
        CHECK_FRUC(fruc_register(fruc, &resources));
        registered = true;
        return 0;
    }

    // Upload one input and advance FRUC by one time step. The output, when
    // requested, is the midpoint between the previous input and this one.
    int32_t feed(const uint8_t *frame, bool skip_warp, bool *repeated) {
        const int slot = next;
        next ^= 1;
        CHECK_CU(htod(render[slot], frame, bytes));
        time += 1.0;
        NvOFFRUC_PROCESS_IN_PARAMS in = {};
        in.stFrameDataInput.pFrame = &render[slot];
        in.stFrameDataInput.nTimeStamp = time;
        in.bSkipWarp = skip_warp ? 1u : 0u;
        bool repetition = false;
        NvOFFRUC_PROCESS_OUT_PARAMS out = {};
        out.stFrameDataOutput.pFrame = &interp;
        out.stFrameDataOutput.nTimeStamp = time - 0.5;
        out.stFrameDataOutput.bHasFrameRepetitionOccurred = &repetition;
        CHECK_FRUC(fruc_process(fruc, &in, &out));
        primed = true;
        if (repeated) *repeated = repetition;
        return 0;
    }

    int32_t run(const uint8_t *prime, const uint8_t *current, uint8_t *output, uint32_t *flags) {
        CHECK_CU(ctx_set_current(ctx));
        if (prime) {
            CHECK(feed(prime, true, nullptr));
        } else if (!primed) {
            // Nothing to interpolate from yet: remember this frame only.
            return feed(current, true, nullptr);
        }
        bool repeated = false;
        CHECK(feed(current, false, &repeated));
        // On low confidence FRUC returns the previous input instead. The
        // caller then shows the original frame, so skip the readback.
        if (repeated) return 0;
        CHECK_CU(dtoh(output, interp, bytes));
        *flags |= flag_midpoint;
        return 0;
    }
};
} // namespace

// format: 0 NV12 (even width and height), 1 BGRA8.
extern "C" __declspec(dllexport) int32_t __cdecl fr_fruc_create_v1(
    uint32_t width, uint32_t height, uint32_t format, void **out) noexcept {
    if (!out) return bad_argument;
    *out = nullptr;
    if (!width || !height || width > 16384 || height > 16384 || format > bgra8 ||
        (format == nv12 && (width % 2 || height % 2)))
        return bad_argument;
    try {
        auto session = std::make_unique<Session>();
        CHECK(session->init(width, height, format));
        *out = session.release();
        return 0;
    } catch (...) {
        return native_exception;
    }
}

// `current` and `output` are frame-sized and disjoint; `prime` is null or
// frame-sized. Bit 0 of `*flags` is set when `output` holds a new midpoint
// between the previous input (or `prime`) and `current`. Otherwise `output`
// is unchanged and the caller should show its original frame.
extern "C" __declspec(dllexport) int32_t __cdecl fr_fruc_run_v1(
    void *handle, const uint8_t *prime, const uint8_t *current, uint8_t *output,
    uint32_t *flags) noexcept {
    if (!handle || !current || !output || !flags) return bad_argument;
    *flags = 0;
    try {
        return static_cast<Session *>(handle)->run(prime, current, output, flags);
    } catch (...) {
        return native_exception;
    }
}

extern "C" __declspec(dllexport) void __cdecl fr_fruc_destroy_v1(void *handle) noexcept {
    delete static_cast<Session *>(handle);
}

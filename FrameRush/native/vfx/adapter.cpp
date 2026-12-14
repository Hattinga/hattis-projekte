// Optional Windows x64 bridge for the NVIDIA Video Effects SDK 1.3.
// One synchronous session per worker. No SDK types or borrowed images cross
// the ABI. Negative statuses come from NvCV, positive ones from this adapter.
#include <cstdint>
#include <cstring>
#include <memory>

#include "nvCVImage.h"
#include "nvVideoEffects.h"
#include "nvVFXVideoFrameGeneration.h"
#include "nvVFXVideoSuperRes.h"

namespace {
constexpr uint32_t generation = 1, deblur = 2;
constexpr int32_t bad_argument = 1, bad_buffer = 2, native_exception = 3;

#define CHECK_NV(call)                                              \
    do {                                                            \
        const auto status = (call);                                 \
        if (status != NVCV_SUCCESS) return int32_t(status);          \
    } while (false)

// NvCVImage owns its allocation in C++. The session has a stable address so
// descriptors stay valid from SetImage through DestroyEffect, including on
// partial initialization failures.
struct Session {
    NvCVImage previous{}, current{}, middle{}, filtered{};
    NvVFX_Handle fg = nullptr, vsr = nullptr;

    ~Session() {
        if (vsr) NvVFX_DestroyEffect(vsr);
        if (fg) NvVFX_DestroyEffect(fg);
    }

    int32_t init(uint32_t w, uint32_t h, uint32_t flags) {
        auto allocate = [=](NvCVImage &image) -> int32_t {
            CHECK_NV(NvCVImage_Alloc(&image, w, h, NVCV_BGRA, NVCV_U8,
                                     NVCV_INTERLEAVED, NVCV_CPU_PINNED, 32));
            if (!image.pixels || image.pitch < int32_t(w * 4)) return bad_buffer;
            return 0;
        };
        CHECK_NV(allocate(middle));
        if (flags & generation) {
            CHECK_NV(allocate(previous));
            CHECK_NV(allocate(current));
            CHECK_NV(NvVFX_CreateEffect(NVVFX_FX_VIDEO_FRAME_GENERATION, &fg));
            CHECK_NV(NvVFX_SetCudaStream(fg, NVVFX_CUDA_STREAM, nullptr));
            CHECK_NV(NvVFX_SetU32(fg, NVVFX_INPUT_WIDTH, w));
            CHECK_NV(NvVFX_SetU32(fg, NVVFX_INPUT_HEIGHT, h));
            CHECK_NV(NvVFX_SetU32(fg, NVVFXVIDEOFRAMEGENERATION_MODE,
                                  NVVFXVIDEOFRAMEGENERATION_MODE_MEDIUM));
            CHECK_NV(NvVFX_SetU32(fg, NVVFXVIDEOFRAMEGENERATION_AUTOMATIC_SHOT_CHANGE_DETECTION_ENABLED, 1));
            CHECK_NV(NvVFX_Load(fg));
            CHECK_NV(NvVFX_SetImage(fg, NVVFX_OUTPUT_IMAGE, &middle));
            CHECK_NV(NvVFX_SetU32(fg, NVVFXVIDEOFRAMEGENERATION_FRAME_MULTIPLIER, 2));
            CHECK_NV(NvVFX_SetImage(fg, NVVFX_INPUT_IMAGE_0, &previous));
            CHECK_NV(NvVFX_SetImage(fg, NVVFX_INPUT_IMAGE_1, &current));
        }
        if (flags & deblur) {
            CHECK_NV(allocate(filtered));
            CHECK_NV(NvVFX_CreateEffect(NVVFX_FX_VIDEO_SUPER_RES, &vsr));
            CHECK_NV(NvVFX_SetImage(vsr, NVVFX_INPUT_IMAGE, &middle));
            CHECK_NV(NvVFX_SetImage(vsr, NVVFX_OUTPUT_IMAGE, &filtered));
            CHECK_NV(NvVFX_SetCudaStream(vsr, NVVFX_CUDA_STREAM, nullptr));
            // Deblur Medium processes at the original resolution.
            CHECK_NV(NvVFX_SetU32(vsr, NVVFX_QUALITY_LEVEL, 13));
            const auto strength = NvVFX_SetF32(vsr, NVVFX_STRENGTH, 1.0f);
            if (strength != NVCV_ERR_SELECTOR) CHECK_NV(strength);
            CHECK_NV(NvVFX_Load(vsr));
        }
        return 0;
    }

    int32_t run(const uint8_t *prev, const uint8_t *src, uint8_t *dst) {
        const size_t row = size_t(middle.width) * 4;
        auto upload = [row](NvCVImage &image, const uint8_t *data) {
            auto *pixels = static_cast<uint8_t *>(image.pixels);
            for (size_t y = 0; y < image.height; ++y)
                std::memcpy(pixels + y * image.pitch, data + y * row, row);
        };
        if (prev) {
            if (!fg) return bad_argument;
            upload(previous, prev);
            upload(current, src);
            CHECK_NV(NvVFX_SetU32(fg, NVVFXVIDEOFRAMEGENERATION_FRAME_INDEX, 1));
            CHECK_NV(NvVFX_Run(fg, 0));
        } else if (vsr) {
            // Real frames and generated frames use the same deblur input.
            upload(middle, src);
        } else {
            std::memcpy(dst, src, row * middle.height);
            return 0;
        }
        if (vsr) CHECK_NV(NvVFX_Run(vsr, 0));
        const auto &image = vsr ? filtered : middle;
        const auto *pixels = static_cast<const uint8_t *>(image.pixels);
        for (size_t y = 0; y < image.height; ++y)
            std::memcpy(dst + y * row, pixels + y * image.pitch, row);
        return 0;
    }
};
} // namespace

extern "C" __declspec(dllexport) int32_t __cdecl fr_vfx_create_v1(
    uint32_t width, uint32_t height, uint32_t flags, void **out) noexcept {
    if (!out) return bad_argument;
    *out = nullptr;
    if (!width || !height || width > 16384 || height > 16384 ||
        !flags || (flags & ~(generation | deblur))) return bad_argument;
    try {
        auto session = std::make_unique<Session>();
        CHECK_NV(session->init(width, height, flags));
        *out = session.release();
        return 0;
    } catch (...) {
        return native_exception;
    }
}

// Each non-null buffer is tightly packed BGRA8, width * height * 4 bytes.
// The caller owns all buffers and provides a disjoint writable destination.
extern "C" __declspec(dllexport) int32_t __cdecl fr_vfx_run_v1(
    void *handle, const uint8_t *prev, const uint8_t *current, uint8_t *output) noexcept {
    if (!handle || !current || !output) return bad_argument;
    try {
        return static_cast<Session *>(handle)->run(prev, current, output);
    } catch (...) {
        return native_exception;
    }
}

extern "C" __declspec(dllexport) void __cdecl fr_vfx_destroy_v1(void *handle) noexcept {
    delete static_cast<Session *>(handle);
}

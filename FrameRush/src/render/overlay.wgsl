@group(0) @binding(0) var overlay_sampler: sampler;
@group(0) @binding(1) var overlay: texture_2d<f32>;

// tiny-skia stores premultiplied RGBA in the same gamma space as the video.
// An sRGB surface blends in linear space, so decode the straight color first.
@fragment
fn fs_overlay(in: VsOut) -> @location(0) vec4<f32> {
    let rgba = textureSample(overlay, overlay_sampler, in.uv);
    if SRGB_TARGET && rgba.a > 0.0 {
        let rgb = rgba.rgb / rgba.a;
        let low = rgb / 12.92;
        let high = pow((rgb + vec3<f32>(0.055)) / 1.055, vec3<f32>(2.4));
        let linear = select(high, low, rgb <= vec3<f32>(0.04045));
        return vec4<f32>(linear * rgba.a, rgba.a);
    }
    return rgba;
}

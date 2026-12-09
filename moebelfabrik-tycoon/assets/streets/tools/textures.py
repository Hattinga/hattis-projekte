"""MA-02b street textures: tileable PBR maps for asphalt, sidewalk paving and kerb stones.

Run with a normal Python 3 that has numpy + Pillow:
    python assets/streets/tools/textures.py

Same method as assets/hq/tools/textures.py: noise built in the frequency domain (periodic by construction),
fixed seeds, so a rebuild is byte-identical. Tile sizes match layout.py (ASPHALT_TILE, PAVING_TILE, KERB_TILE):
    Asphalt  1024 px per 4 m  (256 px/m), no direction
    Paving    512 px per 2 m  (256 px/m), 4 x 4 slabs of 0.5 m, u along the kerb, v away from it
    Kerb      512 px per 1 m  (512 px/m), one stone with its joint at u = 0, v across the profile
"""
from pathlib import Path
import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parents[1] / "textures"
OUT.mkdir(parents=True, exist_ok=True)


def srgb(hexcode):
    return np.array([int(hexcode[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def periodic_noise(n, seed, fu, fv, power=2.0):
    rng = np.random.default_rng(seed)
    white = rng.standard_normal((n, n))
    k = np.fft.fftfreq(n) * n
    KX, KY = np.meshgrid(k, k)
    r = np.sqrt((KX / fu) ** 2 + (KY / fv) ** 2)
    filt = 1.0 / (1.0 + r ** power)
    filt[0, 0] = 0
    out = np.real(np.fft.ifft2(np.fft.fft2(white) * filt))
    out -= out.mean()
    return out / (out.std() + 1e-9)


def normal_from_height(h, strength):
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * 0.5
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * 0.5
    nx, ny, nz = -dx * strength, dy * strength, np.ones_like(h)
    ln = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
    return np.stack([nx / ln, ny / ln, nz / ln], -1) * 0.5 + 0.5


def save_rgb(name, arr):
    Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB").save(OUT / f"{name}.png", optimize=True)


def save_gray(name, arr):
    Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8), "L").save(OUT / f"{name}.png", optimize=True)


def asphalt():
    n = 1024
    base = srgb("3F4143")
    mottle = periodic_noise(n, 11, 3, 3, 2.2)              # large, soft patches of wear
    grain = periodic_noise(n, 12, 220, 220, 4.0)           # aggregate, a few px
    grit = periodic_noise(n, 13, 420, 420, 6.0)
    stones = np.clip((grain - 1.2) * 1.4, 0, 1)            # light stones poking out of the binder
    pits = np.clip((-grit - 1.6) * 1.5, 0, 1)              # small dark voids
    shade = 1 + 0.045 * mottle + 0.035 * grit
    col = base[None, None, :] * shade[..., None]
    col = col + stones[..., None] * (srgb("8C8A86") - base)[None, None, :] * 0.55
    col = col * (1 - 0.35 * pits[..., None])
    height = 0.6 * stones - 0.8 * pits + 0.15 * grit
    save_rgb("Asphalt_Color", col)
    save_rgb("Asphalt_Normal", normal_from_height(height, 1.6))
    save_gray("Asphalt_Roughness", 0.9 - 0.08 * stones + 0.03 * mottle)


def paving():
    n = 512
    slabs = 4
    px = n // slabs
    base = srgb("B4AEA2")
    rng = np.random.default_rng(21)
    tint = rng.normal(0, 1, (slabs, slabs))
    yy, xx = np.mgrid[0:n, 0:n]
    sx, sy = xx // px, yy // px
    lx, ly = xx % px, yy % px
    slab_tint = tint[sy, sx]
    fine = periodic_noise(n, 22, 120, 120, 3.0)
    cloud = periodic_noise(n, 23, 6, 6, 2.0)
    joint_w = 2.0                                          # px, about 8 mm
    dist = np.minimum(np.minimum(lx, px - 1 - lx), np.minimum(ly, px - 1 - ly)).astype(float)
    joint = np.clip(1.0 - (dist - joint_w * 0.5) / 1.5, 0, 1)
    edge = np.clip(1.0 - dist / 5.0, 0, 1)                 # slightly worn, darker slab edges
    shade = 1 + 0.035 * slab_tint + 0.03 * fine + 0.03 * cloud - 0.05 * edge
    col = base[None, None, :] * shade[..., None]
    col = col * (1 - 0.45 * joint[..., None])
    height = -1.0 * joint + 0.08 * fine
    save_rgb("Paving_Color", col)
    save_rgb("Paving_Normal", normal_from_height(height, 2.5))
    save_gray("Paving_Roughness", 0.82 + 0.1 * joint + 0.03 * fine)


def kerb():
    n = 512
    base = srgb("A9A9A5")
    speck = periodic_noise(n, 31, 260, 260, 5.0)
    speck2 = periodic_noise(n, 32, 260, 260, 5.0)
    cloud = periodic_noise(n, 33, 4, 4, 2.0)
    dark = np.clip((speck - 1.3) * 2.0, 0, 1)
    light = np.clip((speck2 - 1.5) * 2.0, 0, 1)
    xx = np.arange(n)[None, :].repeat(n, 0)
    d = np.minimum(xx, n - 1 - xx).astype(float)
    joint = np.clip(1.0 - (d - 1.0) / 1.5, 0, 1)           # stone joint at u = 0 (about 3 mm)
    shade = 1 + 0.04 * cloud
    col = base[None, None, :] * shade[..., None]
    col = col * (1 - 0.45 * dark[..., None]) + light[..., None] * 0.12
    col = col * (1 - 0.5 * joint[..., None])
    height = 0.3 * (light - dark) - 1.0 * joint
    save_rgb("Kerb_Color", col)
    save_rgb("Kerb_Normal", normal_from_height(height, 1.5))
    save_gray("Kerb_Roughness", 0.72 + 0.08 * dark + 0.15 * joint)


if __name__ == "__main__":
    asphalt()
    paving()
    kerb()
    print("textures written to", OUT)

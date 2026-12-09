"""MA-03 architecture textures: tileable PBR maps (colour, normal, roughness) for roofs, brick, plinth, stone and socle.

Run with a normal Python 3 that has numpy + Pillow:
    python assets/architecture/tools/textures.py

Same method as assets/streets/tools/textures.py: noise built in the frequency domain (periodic by construction), fixed
seeds, so a rebuild is byte-identical. Every map is 512 px for a 1 m tile (512 px/m); the kit writes UVs in metres and
build_architecture.py divides them by TILE_M = 1.0.

Patterns are drawn in "v up" space (row 0 = v = 0 = eave or ground) and flipped on save, so the image matches Blender's
UV convention (v = 0 at the bottom of the image). Normal maps are OpenGL style (+Y up), like the street maps.

Sets (colour variants share one normal and one roughness map):
    RoofClay   Red, Dark, Brown, Orange   pantiles 0.25 m wide, courses of 0.25 m (4 x 4 per tile)
    RoofSlate  one colour                 shingles 0.25 m wide, courses of 0.20 m, half bond (5 courses per tile)
    RoofMetal  Grey, Red, Green           standing seam every 0.5 m along u (the ridge direction)
    Brick      one colour                 0.24 x 0.073 m bricks, 10 mm joints, 12 courses per metre
    Plinth     one colour                 ashlar blocks 0.5 x 0.25 m, half bond
    Stone      one colour                 fine sandstone without joints (sills, steps, caps)
    Socle      one colour                 rough render
"""
from pathlib import Path
import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parents[1] / "textures"
OUT.mkdir(parents=True, exist_ok=True)
N = 512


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


def write(name, col_vup, height_vup, strength, rough_vup):
    """Arrays given with row 0 = v = 0; flip to image rows (row 0 = top = v = 1)."""
    col = np.flipud(col_vup)
    h = np.flipud(height_vup)
    save_rgb(f"{name}_Color", col)
    save_rgb(f"{name}_Normal", normal_from_height(h, strength))
    save_gray(f"{name}_Roughness", np.flipud(rough_vup))


def write_colour(name, col_vup):
    save_rgb(f"{name}_Color", np.flipud(col_vup))


def grid():
    vv, uu = np.mgrid[0:N, 0:N]  # vv: row in v-up space, uu: column
    return uu.astype(float), vv.astype(float)


# --- roofs -----------------------------------------------------------------------------------------------------------
CLAY = {"Red": "A6563C", "Dark": "8C4634", "Brown": "7C5240", "Orange": "B0684A"}


def roof_clay():
    u, v = grid()
    per = N // 4                      # 128 px = 0.25 m per tile and per course
    lu = (u % per) / per              # 0..1 across a tile
    lv = (v % per) / per              # 0..1 up a course (0 = lower, exposed edge)
    col_i = (u // per).astype(int)
    row_i = (v // per).astype(int)
    rng = np.random.default_rng(41)
    tint = rng.normal(0, 1, (4, 4))[row_i % 4, col_i % 4]
    fine = periodic_noise(N, 42, 140, 140, 3.0)
    cloud = periodic_noise(N, 43, 5, 5, 2.0)
    # pantile profile: a round roll on one side, a flat pan on the other (S shape across the tile)
    roll = np.where(lu < 0.55, np.sin(np.pi * lu / 0.55) * 1.0, -0.25 * np.sin(np.pi * (lu - 0.55) / 0.45))
    # each course rises slightly towards its top, where the next course covers it, and drops at its lower edge
    lap = np.clip(lv / 0.08, 0, 1)                   # bevelled lower edge
    height = 0.55 * roll + 0.35 * lv + 0.6 * lap + 0.05 * fine
    shadow = 1.0 - 0.45 * np.clip(1 - lv / 0.06, 0, 1)  # under the lower edge of the course above: dark band
    light = 1 + 0.2 * roll - 0.08 * (1 - lap)
    shade = (1 + 0.05 * tint + 0.035 * fine + 0.04 * cloud) * light * shadow
    rough = 0.72 + 0.06 * fine - 0.05 * roll + 0.1 * (1 - shadow)
    for k, hx in CLAY.items():
        base = srgb(hx)
        write_colour(f"RoofClay{k}", base[None, None, :] * shade[..., None])
    save_rgb("RoofClay_Normal", normal_from_height(np.flipud(height), 9.0))
    save_gray("RoofClay_Roughness", np.flipud(rough))


def roof_slate():
    u, v = grid()
    ch = int(N * 0.2)                 # 0.20 m courses -> 102 px; 5 courses = 510 px, stretch to N
    course = np.floor(v / (N / 5)).astype(int)
    lv = (v % (N / 5)) / (N / 5)
    wide = N / 4                      # 0.25 m shingles
    shift = (course % 2) * wide / 2
    uu = (u + shift) % N
    lu = (uu % wide) / wide
    idx = (uu // wide).astype(int)
    rng = np.random.default_rng(51)
    tint = rng.normal(0, 1, (5, 4))[course % 5, idx % 4]
    fine = periodic_noise(N, 52, 160, 160, 3.0)
    streak = periodic_noise(N, 53, 6, 60, 2.0)
    joint = np.clip(1 - np.minimum(lu, 1 - lu) * wide / 2.0, 0, 1)        # 2 px vertical joint
    edge = np.clip(1 - lv * (N / 5) / 3.0, 0, 1)                           # lower edge line
    height = 0.6 * lv - 0.8 * joint - 0.5 * edge + 0.05 * fine
    base = srgb("4A4C50")
    shade = (1 + 0.06 * tint + 0.04 * fine + 0.03 * streak) * (1 - 0.35 * joint) * (1 - 0.4 * edge) * (0.94 + 0.08 * lv)
    write("RoofSlate", base[None, None, :] * shade[..., None], height, 3.5, 0.78 + 0.05 * fine + 0.1 * edge)


METAL = {"Grey": "4E5256", "Red": "60463C", "Green": "54625A"}


def roof_metal():
    u, v = grid()
    pitch = N / 2                     # seam every 0.5 m
    lu = (u % pitch) / pitch
    signed = np.where(lu < 0.5, lu, lu - 1) * pitch                          # px to the seam, signed
    d = np.abs(signed)
    seam = np.clip(1 - (d - 3) / 2.0, 0, 1)                                   # rib about 12 mm wide
    shadow = np.clip(1 - (signed - 4) / 6.0, 0, 1) * (signed > 3)            # soft shadow on one side of the rib
    fine = periodic_noise(N, 61, 200, 200, 3.0)
    streak = periodic_noise(N, 62, 40, 3, 2.0)                                # rain streaks down the slope (vary along u)
    height = 1.0 * seam + 0.02 * fine
    shade = (1 + 0.03 * streak + 0.015 * fine) * (1 + 0.35 * seam) * (1 - 0.25 * shadow)
    for k, hx in METAL.items():
        write_colour(f"RoofMetal{k}", srgb(hx)[None, None, :] * shade[..., None])
    save_rgb("RoofMetal_Normal", normal_from_height(np.flipud(height), 4.0))
    save_gray("RoofMetal_Roughness", np.flipud(0.45 + 0.08 * streak + 0.04 * fine))


# --- walls -----------------------------------------------------------------------------------------------------------
def brick():
    u, v = grid()
    rows = 12
    ch = N / rows                                  # 42.7 px per course (0.0833 m)
    course = np.floor(v / ch).astype(int)
    lv = (v % ch)
    bw = N / 4                                     # 0.25 m per brick incl. joint
    shift = (course % 2) * bw / 2
    uu = (u + shift) % N
    lu = uu % bw
    idx = (uu // bw).astype(int)
    jp = 0.010 * N                                 # 10 mm joint = 5 px
    dj = np.minimum(np.minimum(lu, bw - lu), np.minimum(lv, ch - lv))
    joint = np.clip(1 - (dj - jp / 2) / 1.5, 0, 1)
    rng = np.random.default_rng(71)
    tint = rng.normal(0, 1, (rows, 4))[course % rows, idx % 4]
    fine = periodic_noise(N, 72, 150, 150, 3.0)
    burn = np.clip(rng.normal(0, 1, (rows, 4))[course % rows, idx % 4] - 1.0, 0, 1)
    base = srgb("965642")
    mortar = srgb("B4ABA0")
    shade = 1 + 0.08 * tint + 0.05 * fine - 0.25 * burn
    col = base[None, None, :] * shade[..., None]
    col = col * (1 - joint[..., None]) + mortar[None, None, :] * (0.95 + 0.05 * fine[..., None]) * joint[..., None]
    height = -1.0 * joint + 0.08 * fine
    write("Brick", col, height, 3.0, 0.85 + 0.05 * joint + 0.03 * fine)


def plinth():
    u, v = grid()
    rows = 4
    ch = N / rows                                  # 0.25 m
    course = np.floor(v / ch).astype(int)
    lv = v % ch
    bw = N / 2                                     # 0.5 m blocks
    shift = (course % 2) * bw / 2
    uu = (u + shift) % N
    lu = uu % bw
    idx = (uu // bw).astype(int)
    dj = np.minimum(np.minimum(lu, bw - lu), np.minimum(lv, ch - lv))
    joint = np.clip(1 - (dj - 3) / 1.5, 0, 1)
    face = np.clip(dj / 10.0, 0, 1)                # slightly rounded block edges
    rng = np.random.default_rng(81)
    tint = rng.normal(0, 1, (rows, 2))[course % rows, idx % 2]
    fine = periodic_noise(N, 82, 120, 120, 3.0)
    pits = np.clip((-periodic_noise(N, 83, 300, 300, 6.0) - 1.6) * 1.5, 0, 1)
    base = srgb("787470")
    shade = (1 + 0.05 * tint + 0.05 * fine) * (1 - 0.35 * joint) * (0.94 + 0.06 * face) * (1 - 0.25 * pits)
    height = 0.6 * face - 1.0 * joint + 0.12 * fine - 0.3 * pits
    write("Plinth", base[None, None, :] * shade[..., None], height, 3.0, 0.86 + 0.06 * joint + 0.03 * fine)


def stone():
    fine = periodic_noise(N, 91, 180, 180, 3.5)
    cloud = periodic_noise(N, 92, 4, 4, 2.0)
    speck = np.clip((periodic_noise(N, 93, 320, 320, 6.0) - 1.4) * 2.0, 0, 1)
    base = srgb("C4BEB2")
    shade = (1 + 0.025 * fine + 0.012 * cloud) * (1 - 0.12 * speck)
    write("Stone", base[None, None, :] * shade[..., None], 0.2 * fine - 0.3 * speck, 1.2, 0.8 + 0.04 * fine)


def socle():
    fine = periodic_noise(N, 101, 220, 220, 4.0)
    mid = periodic_noise(N, 102, 40, 40, 3.0)
    cloud = periodic_noise(N, 103, 3, 3, 2.0)
    base = srgb("969086")
    shade = 1 + 0.03 * fine + 0.02 * mid + 0.012 * cloud
    write("Socle", base[None, None, :] * shade[..., None], 0.5 * fine + 0.3 * mid, 1.8, 0.9 + 0.03 * fine)


if __name__ == "__main__":
    roof_clay()
    roof_slate()
    roof_metal()
    brick()
    plinth()
    stone()
    socle()
    print("textures written to", OUT, sorted(p.name for p in OUT.glob("*.png")))

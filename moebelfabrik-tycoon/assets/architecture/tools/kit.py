"""MA-03: architecture kit for the town (pure Python, no Blender needed).

build(base) reads ../buildings-studio.json (exported from Studio: body frame, size, gable rise, plinth, ground in front of
the door) and returns faces per material in Blender coordinates: x = city x (east), y = -city z (north), z = height above
the CityGreybox origin, all in metres. UVs are in metres; build_architecture.py divides them by the texture tile size.

The kit follows the MA-01 rules so the town keeps its look (same seeds, window rows, doors, shop fronts, gates, roof
pitch, chimney places), but every detail is a real mesh with depth instead of a stack of parts:
- window: frame ring 8 cm wide and 6 cm deep, glass 1.2 cm in front of the wall, cross bar, stone sill, optional shutters
- door: frame ring, painted leaf with two raised panels, handle, small tiled canopy on steel brackets
- shop front, store front, sectional gate with panel joints and band, brick base band split around the openings
- roof: two slabs mitred at the ridge (tiles on top, boards below), fascia, verge ends, ridge cap, gutters, downpipes
- chimney (brick, stone cap), skylights on the workshop roofs
- plinth cladding (ashlar) on the MA-02 plinth parts and stairs from the door down to the ground where the slope needs them

The walls (greybox body and gable parts) stay Roblox parts with the MA-01 plaster colours; they are game geometry.
Tischlerei_West has no body (the enterable starter hall) and is left to MA-04.
"""
import json
import math
from pathlib import Path

# --- small vector helpers (tuples) -------------------------------------------------------------------------------
def vadd(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def vsub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def vmul(a, k): return (a[0] * k, a[1] * k, a[2] * k)
def vdot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def vcross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def vlen(a): return math.sqrt(vdot(a, a))
def vunit(a):
    l = vlen(a) or 1.0
    return (a[0] / l, a[1] / l, a[2] / l)


def newell(pts):
    n = [0.0, 0.0, 0.0]
    for i, p in enumerate(pts):
        q = pts[(i + 1) % len(pts)]
        n[0] += (p[1] - q[1]) * (p[2] + q[2])
        n[1] += (p[2] - q[2]) * (p[0] + q[0])
        n[2] += (p[0] - q[0]) * (p[1] + q[1])
    return tuple(n)


class Frame:
    """origin + x*ex + y*ey + z*ez, all in Blender metres."""

    def __init__(self, origin, ex, ey, ez):
        self.o, self.ex, self.ey, self.ez = origin, ex, ey, ez

    def p(self, x, y, z):
        return vadd(self.o, vadd(vmul(self.ex, x), vadd(vmul(self.ey, y), vmul(self.ez, z))))

    def d(self, x, y, z):
        return vadd(vmul(self.ex, x), vadd(vmul(self.ey, y), vmul(self.ez, z)))

    def child(self, x, y, z, ex=None, ey=None, ez=None):
        return Frame(self.p(x, y, z), ex or self.ex, ey or self.ey, ez or self.ez)


class Out:
    """Faces per material. A face is (points, uvs); its winding is fixed so the normal points along `outward`."""

    def __init__(self):
        self.faces = {}
        self.counts = {}
        self.building = None

    def face(self, mat, pts, uvs, outward):
        n = newell(pts)
        if vlen(n) < 1e-9:
            return
        if vdot(n, outward) < 0:
            pts = list(reversed(pts))
            uvs = list(reversed(uvs))
        self.faces.setdefault(mat, []).append((list(pts), list(uvs), self.building))

    def count(self, key, k=1):
        self.counts[key] = self.counts.get(key, 0) + k


def quad_local(out, F, mat, corners, normal_local, uv_axes=None):
    """corners: 4 local (x, y, z) points in F. UVs: planar in metres along uv_axes (two local axis indices)."""
    pts = [F.p(*c) for c in corners]
    if uv_axes is None:
        n = [abs(v) for v in normal_local]
        k = n.index(max(n))
        uv_axes = {0: (2, 1), 1: (0, 2), 2: (0, 1)}[k]
    uvs = [(c[uv_axes[0]], c[uv_axes[1]]) for c in corners]
    out.face(mat, pts, uvs, F.d(*normal_local))


def box(out, F, mat, x0, x1, y0, y1, z0, z1, skip=()):
    """Axis-aligned box in frame F. skip: face names to leave out ('+x', '-x', '+y', '-y', '+z', '-z')."""
    if "+z" not in skip:
        quad_local(out, F, mat, [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1), (0, 1))
    if "-z" not in skip:
        quad_local(out, F, mat, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], (0, 0, -1), (0, 1))
    if "+x" not in skip:
        quad_local(out, F, mat, [(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)], (1, 0, 0), (2, 1))
    if "-x" not in skip:
        quad_local(out, F, mat, [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], (-1, 0, 0), (2, 1))
    if "+y" not in skip:
        quad_local(out, F, mat, [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], (0, 1, 0), (0, 2))
    if "-y" not in skip:
        quad_local(out, F, mat, [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0, -1, 0), (0, 2))


def ring(out, F, mat, ox, oy, iw, ih, ow, oh, z0, z1, inner_to=None, bottom=True):
    """Rectangular frame ring centred at (ox, oy) in the facade plane: outer ow x oh, inner iw x ih, from z0 to z1.
    inner_to: depth the inner reveal goes back to (default z0). bottom=False leaves the lower bar out (door frames)."""
    ax0, ax1, ay0, ay1 = ox - ow / 2, ox + ow / 2, oy - oh / 2, oy + oh / 2
    bx0, bx1, by0, by1 = ox - iw / 2, ox + iw / 2, oy - ih / 2, oy + ih / 2
    if not bottom:
        by0 = ay0
    zr = z0 if inner_to is None else inner_to
    # front bands
    quad_local(out, F, mat, [(ax0, by1, z1), (ax1, by1, z1), (ax1, ay1, z1), (ax0, ay1, z1)], (0, 0, 1))
    if bottom:
        quad_local(out, F, mat, [(ax0, ay0, z1), (ax1, ay0, z1), (ax1, by0, z1), (ax0, by0, z1)], (0, 0, 1))
    quad_local(out, F, mat, [(ax0, by0, z1), (bx0, by0, z1), (bx0, by1, z1), (ax0, by1, z1)], (0, 0, 1))
    quad_local(out, F, mat, [(bx1, by0, z1), (ax1, by0, z1), (ax1, by1, z1), (bx1, by1, z1)], (0, 0, 1))
    # outer sides
    quad_local(out, F, mat, [(ax0, ay1, z0), (ax1, ay1, z0), (ax1, ay1, z1), (ax0, ay1, z1)], (0, 1, 0))
    if bottom:
        quad_local(out, F, mat, [(ax0, ay0, z0), (ax1, ay0, z0), (ax1, ay0, z1), (ax0, ay0, z1)], (0, -1, 0))
    else:
        for x0, x1 in ((ax0, bx0), (bx1, ax1)):
            quad_local(out, F, mat, [(x0, ay0, z0), (x1, ay0, z0), (x1, ay0, z1), (x0, ay0, z1)], (0, -1, 0))
    quad_local(out, F, mat, [(ax0, ay0, z0), (ax0, ay1, z0), (ax0, ay1, z1), (ax0, ay0, z1)], (-1, 0, 0))
    quad_local(out, F, mat, [(ax1, ay0, z0), (ax1, ay1, z0), (ax1, ay1, z1), (ax1, ay0, z1)], (1, 0, 0))
    # inner reveals (face into the opening)
    quad_local(out, F, mat, [(bx0, by1, zr), (bx1, by1, zr), (bx1, by1, z1), (bx0, by1, z1)], (0, -1, 0))
    if bottom:
        quad_local(out, F, mat, [(bx0, by0, zr), (bx1, by0, zr), (bx1, by0, z1), (bx0, by0, z1)], (0, 1, 0))
    quad_local(out, F, mat, [(bx0, by0, zr), (bx0, by1, zr), (bx0, by1, z1), (bx0, by0, z1)], (1, 0, 0))
    quad_local(out, F, mat, [(bx1, by0, zr), (bx1, by1, zr), (bx1, by1, z1), (bx1, by0, z1)], (-1, 0, 0))


def prism(out, F, mat, section, x0, x1, outward_hint):
    """Extrude a convex polygon given in the (y, z) plane of F along x from x0 to x1. Caps included.
    outward_hint(y, z) not needed for convex shapes: side normals point away from the section centroid."""
    cy = sum(p[0] for p in section) / len(section)
    cz = sum(p[1] for p in section) / len(section)
    n = len(section)
    for i in range(n):
        a, b = section[i], section[(i + 1) % n]
        my, mz = (a[0] + b[0]) / 2 - cy, (a[1] + b[1]) / 2 - cz
        ey, ez = b[0] - a[0], b[1] - a[1]
        ny, nz = ez, -ey
        if ny * my + nz * mz < 0:
            ny, nz = -ny, -nz
        seg = math.hypot(ey, ez)
        # u along x, v along the section outline (running length)
        quad_local(out, F, mat, [(x0, a[0], a[1]), (x1, a[0], a[1]), (x1, b[0], b[1]), (x0, b[0], b[1])], (0, ny, nz),
                   None)
    for x, sx in ((x0, -1), (x1, 1)):
        pts = [F.p(x, p[0], p[1]) for p in section]
        uvs = [(p[1], p[0]) for p in section]
        out.face(mat, pts, uvs, F.d(sx, 0, 0))


# --- MA-01 style rules -----------------------------------------------------------------------------------------------
def ma01_hash(text):
    h = 7
    for ch in text.encode("utf-8"):
        h = (h * 31 + ch) % 2147483647
    return h


def pick(lst, seed, salt):
    return lst[(seed // salt) % len(lst)]


# MA-01 palettes mapped onto the kit materials, same order as in build-ma-01-townscape.luau (colours in
# build_architecture.MATERIALS).
ROOFS = ["RoofRed", "RoofDark", "RoofSlate", "RoofBrown", "RoofOrange"]
HALL_ROOFS = ["RoofMetalGrey", "RoofMetalRed", "RoofMetalGreen"]
SHUTTERS = ["Shutter1", "Shutter2", "Shutter3", "Shutter4"]
DOORS = ["Door1", "Door2", "Door3", "Door4", "Door5"]
AWNINGS = ["AwningOrange", "AwningGreen", "AwningRed", "AwningBlue"]
SHOPS = {"Werkzeugladen", "Baeckerei", "Cafe", "Ladenhaus"}
SOCLE_H = 0.5      # rendered base band of the houses (MA-01 baseBand 0.5 m)
SOCLE_D = 0.02
BRICK_H = 1.0      # brick base of the halls
BRICK_D = 0.03

FRAME_W = 0.08     # window frame width
FRAME_D = 0.06     # frame depth in front of the wall
GLASS_Z = 0.012    # glass plane in front of the wall
EAVE = 0.45        # horizontal eave overhang beyond the wall
VERGE = 0.40       # gable overhang beyond the gable wall
ROOF_T = 0.20      # roof slab thickness (normal to the slope)
GABLE_PROUD = 0.06 # the greybox gable wedges stand 6 cm proud of the wall
RISER_MAX = 0.18
TREAD = 0.30
LANDING = 0.60


def windows_along(length, spacing, skip=None):
    count = max(1, math.floor((length - 0.8) / spacing))
    xs = []
    for i in range(1, count + 1):
        x = -length / 2 + (i - 0.5) * length / count
        if skip is None or abs(x) >= skip:
            xs.append(x)
    return xs


# --- kit pieces (facade frame: x along the wall, y up from the floor, z outward from the wall surface) ---------------
def window(out, F, x, y, w, h, frame_mat, mullions=True, shutters=None, sill=True, proud=0.0):
    z0 = proud
    ring(out, F, frame_mat, x, y, w, h, w + 2 * FRAME_W, h + 2 * FRAME_W, z0, z0 + FRAME_D, inner_to=z0 + GLASS_Z)
    quad_local(out, F, "Glass", [(x - w / 2, y - h / 2, z0 + GLASS_Z), (x + w / 2, y - h / 2, z0 + GLASS_Z),
                                 (x + w / 2, y + h / 2, z0 + GLASS_Z), (x - w / 2, y + h / 2, z0 + GLASS_Z)], (0, 0, 1))
    if mullions:
        box(out, F, frame_mat, x - 0.025, x + 0.025, y - h / 2, y + h / 2, z0 + GLASS_Z, z0 + 0.04, skip=("-z", "+y", "-y"))
        ty = y + h * 0.18
        box(out, F, frame_mat, x - w / 2, x - 0.025, ty - 0.025, ty + 0.025, z0 + GLASS_Z, z0 + 0.04, skip=("-z", "+x", "-x"))
        box(out, F, frame_mat, x + 0.025, x + w / 2, ty - 0.025, ty + 0.025, z0 + GLASS_Z, z0 + 0.04, skip=("-z", "+x", "-x"))
    if sill:
        top = y - h / 2 - FRAME_W
        box(out, F, "Stone", x - w / 2 - 0.13, x + w / 2 + 0.13, top - 0.05, top, z0, z0 + 0.14, skip=("-z",))
    if shutters:
        sw = w * 0.48
        for side in (-1, 1):
            cx = x + side * (w / 2 + FRAME_W + 0.03 + sw / 2)
            box(out, F, shutters, cx - sw / 2, cx + sw / 2, y - h / 2 - 0.03, y + h / 2 + 0.03, z0, z0 + 0.03, skip=("-z",))
            # two rails give the boards some relief
            for ry in (y - h * 0.3, y + h * 0.3):
                box(out, F, shutters, cx - sw / 2 + 0.03, cx + sw / 2 - 0.03, ry - 0.03, ry + 0.03, z0 + 0.03, z0 + 0.045,
                    skip=("-z",))
    out.count("windows")


def door(out, F, x, leaf_mat, canopy_mat=None, frame_mat="Trim"):
    w, h = 1.05, 2.12
    ring(out, F, frame_mat, x, h / 2 + 0.01, w, h, w + 0.24, h + 0.13, 0.0, 0.07, inner_to=0.02, bottom=False)
    quad_local(out, F, leaf_mat, [(x - w / 2, 0.0, 0.02), (x + w / 2, 0.0, 0.02), (x + w / 2, h, 0.02), (x - w / 2, h, 0.02)],
               (0, 0, 1))
    for py0, py1 in ((0.22, 0.95), (1.15, 1.92)):
        box(out, F, leaf_mat, x - 0.36, x + 0.36, py0, py1, 0.02, 0.035, skip=("-z",))
    box(out, F, "Steel", x + 0.34, x + 0.39, 0.98, 1.16, 0.02, 0.075, skip=("-z",))
    if canopy_mat:
        cw, cd, cy = 1.7, 0.8, h + 0.3
        # slab with a slight fall (5 cm over its depth): tiled top, trim underside and edges
        S = F.child(x, cy, 0)
        top0, top1 = 0.10, 0.05
        quad_local(out, S, canopy_mat, [(-cw / 2, top0, 0), (cw / 2, top0, 0), (cw / 2, top1, cd), (-cw / 2, top1, cd)],
                   (0, 1, 0.06), (0, 2))
        quad_local(out, S, "Trim", [(-cw / 2, 0, 0), (cw / 2, 0, 0), (cw / 2, 0, cd), (-cw / 2, 0, cd)], (0, -1, 0))
        quad_local(out, S, "Trim", [(-cw / 2, 0, cd), (cw / 2, 0, cd), (cw / 2, top1, cd), (-cw / 2, top1, cd)], (0, 0, 1))
        for sx in (-1, 1):
            pts = [S.p(sx * cw / 2, 0, 0), S.p(sx * cw / 2, top0, 0), S.p(sx * cw / 2, top1, cd), S.p(sx * cw / 2, 0, cd)]
            out.face("Trim", pts, [(0, 0), (0, top0), (cd, top1), (cd, 0)], S.d(sx, 0, 0))
            # steel bracket: a triangle plate from the wall to the canopy front
            bx = sx * (cw / 2 - 0.12)
            sec = [(0.0, 0.0), (-0.45, 0.0), (0.0, 0.55)]  # (y, z): along the wall down 0.45, out 0.55 under the slab
            prism(out, S, "Steel", sec, bx - 0.02, bx + 0.02, None)
    out.count("doors")


def stairs(out, F, x, ground, clear, report, name):
    """Landing and steps from the door (floor = 0) down to the ground in front. ground(d): height of the ground at
    distance d from the wall. clear: distance of the first hard surface (sidewalk, road, yard) or None."""
    top0 = 0.01  # just above the plinth ledge (plinth top + 4 mm), the door sill stands on it
    n = 0
    for _ in range(10):
        foot = LANDING + n * TREAD
        drop = -ground(foot)
        need = max(0, math.ceil((drop + top0) / RISER_MAX) - 1)
        if need <= n:  # monotone: the ground may rise away from the house, never step back
            break
        n = need
    if clear is not None:
        while n > 0 and LANDING + n * TREAD > clear - 0.1:
            n -= 1
    foot = LANDING + n * TREAD
    drop = max(-ground(foot), 0.0)
    rise = (drop + top0) / (n + 1)
    low = max(drop, -ground(LANDING), -ground(0.0))
    bottom = -low - 0.35
    w = 1.6 if n == 0 else 1.5
    box(out, F, "Stone", x - w / 2, x + w / 2, bottom, top0, 0.0, LANDING, skip=("-z", "-y"))
    for i in range(1, n + 1):
        top = top0 - i * rise
        box(out, F, "Stone", x - w / 2 + 0.05, x + w / 2 - 0.05, bottom, top, LANDING + (i - 1) * TREAD,
            LANDING + i * TREAD, skip=("-y", "-z"))
    report.setdefault("stairs", []).append([name, n, round(rise, 3), round(drop, 3), round(foot, 2)])
    if rise > RISER_MAX + 0.005:
        report.setdefault("steepStairs", []).append([name, n, round(rise, 3)])
    out.count("stairs")
    out.count("steps", n)


def band(out, F, mat, x0, x1, height, depth, gaps):
    """Base band from x0 to x1 (facade frame), split around the given (gx0, gx1) openings. The eaves facades pass
    x0/x1 = -/+(L/2 + depth) so they cover the corner; the gable facades stop at -/+L/2 and butt against them."""
    cuts = sorted(gaps)
    segs, cur = [], x0
    for g0, g1 in cuts:
        if g0 > cur:
            segs.append((cur, min(g0, x1)))
        cur = max(cur, g1)
    if cur < x1:
        segs.append((cur, x1))
    for a, b in segs:
        if b - a > 0.02:
            box(out, F, mat, a, b, 0.0, height, 0.0, depth, skip=("-z", "-y"))


def shopfront(out, F, length, seed, leaf):
    w = min(length * 0.56, 5.0)
    cx = -0.7
    ring(out, F, "Steel", cx, 1.35, w, 1.9, w + 0.2, 2.1, 0.0, 0.07, inner_to=GLASS_Z)
    quad_local(out, F, "Glass", [(cx - w / 2, 0.4, GLASS_Z), (cx + w / 2, 0.4, GLASS_Z), (cx + w / 2, 2.3, GLASS_Z),
                                 (cx - w / 2, 2.3, GLASS_Z)], (0, 0, 1))
    box(out, F, "Stone", cx - w / 2 - 0.1, cx + w / 2 + 0.1, 0.0, 0.3, 0.0, 0.1, skip=("-z", "-y"))  # stall riser
    door(out, F, length / 2 - 1.1, leaf, None)
    # awning: falls from 3.05 m at the wall to 2.55 m at 1.1 m out, with a 0.2 m valance
    aw = pick(AWNINGS, seed, 17)
    A = F.child(0, 0, 0)
    L = length * 0.9
    y0, y1, d, val = 3.05, 2.55, 1.1, 0.2
    quad_local(out, A, aw, [(-L / 2, y0, 0), (L / 2, y0, 0), (L / 2, y1, d), (-L / 2, y1, d)], (0, 1, 0.45), (0, 2))
    quad_local(out, A, aw, [(-L / 2, y0 - 0.04, 0), (L / 2, y0 - 0.04, 0), (L / 2, y1 - 0.04, d), (-L / 2, y1 - 0.04, d)],
               (0, -1, -0.45), (0, 2))
    quad_local(out, A, aw, [(-L / 2, y1 - val, d), (L / 2, y1 - val, d), (L / 2, y1, d), (-L / 2, y1, d)], (0, 0, 1))
    quad_local(out, A, aw, [(-L / 2, y1 - val, d - 0.02), (L / 2, y1 - val, d - 0.02), (L / 2, y1 - val, d),
                            (-L / 2, y1 - val, d)], (0, -1, 0))
    for sx in (-1, 1):
        pts = [A.p(sx * L / 2, y0 - 0.04, 0), A.p(sx * L / 2, y0, 0), A.p(sx * L / 2, y1, d), A.p(sx * L / 2, y1 - val, d),
               A.p(sx * L / 2, y1 - val, d - 0.02)]
        out.face(aw, pts, [(0, y0), (0, y0), (d, y1), (d, y1 - val), (d, y1 - val)], A.d(sx, 0, 0))
    out.count("shopFronts")


def gate(out, F, x, w=4.0, h=3.6):
    ring(out, F, "Steel", x, h / 2 + 0.1, w, h, w + 0.4, h + 0.3, 0.0, 0.08, inner_to=0.01, bottom=False)
    quad_local(out, F, "Steel", [(x - w / 2, 0, 0.01), (x + w / 2, 0, 0.01), (x + w / 2, h, 0.01), (x - w / 2, h, 0.01)],
               (0, 0, 1))
    panels = 6
    ph = h / panels
    for i in range(panels):
        y0, y1 = i * ph + 0.012, (i + 1) * ph - 0.012
        box(out, F, "Gate", x - w / 2, x + w / 2, y0, y1, 0.01, 0.05, skip=("-z", "-x", "+x"))
    box(out, F, "Orange", x - w / 2, x + w / 2, h - ph * 0.62, h - ph * 0.38, 0.05, 0.062, skip=("-z", "-x", "+x"))
    box(out, F, "Steel", x + w / 2 - 0.4, x + w / 2 - 0.2, 0.9, 0.98, 0.05, 0.09, skip=("-z",))  # handle
    out.count("gates")


def plinth_cladding(out, B, P, W, D):
    """Ashlar faces 5 mm outside the MA-02 plinth part, and the ledge between plinth edge and wall."""
    w, d, b, t = P["w"] / 2 + 0.005, P["d"] / 2 + 0.005, P["bottom"], P["top"]
    ox, oz = P.get("ox", 0.0), P.get("oz", 0.0)
    quad_local(out, B, "Plinth", [(ox - w, b, oz - d), (ox + w, b, oz - d), (ox + w, t, oz - d), (ox - w, t, oz - d)], (0, 0, -1), (0, 1))
    quad_local(out, B, "Plinth", [(ox - w, b, oz + d), (ox + w, b, oz + d), (ox + w, t, oz + d), (ox - w, t, oz + d)], (0, 0, 1), (0, 1))
    quad_local(out, B, "Plinth", [(ox - w, b, oz - d), (ox - w, b, oz + d), (ox - w, t, oz + d), (ox - w, t, oz - d)], (-1, 0, 0), (2, 1))
    quad_local(out, B, "Plinth", [(ox + w, b, oz - d), (ox + w, b, oz + d), (ox + w, t, oz + d), (ox + w, t, oz - d)], (1, 0, 0), (2, 1))
    y = t + 0.004
    iw, idp = W / 2, D / 2
    if w - iw > 0.01:
        for (x0, x1, z0, z1) in ((-w, w, -d, -idp), (-w, w, idp, d), (-w, -iw, -idp, idp), (iw, w, -idp, idp)):
            quad_local(out, B, "Plinth", [(ox + x0, y, oz + z0), (ox + x1, y, oz + z0), (ox + x1, y, oz + z1), (ox + x0, y, oz + z1)],
                       (0, 1, 0), (0, 2))


def roof(out, B, W, H, D, rise, tiles, edge_mat, skylights=False):
    """Two slabs mitred at the ridge; the ridge runs along the building x axis, the slopes fall to the front (-z) and
    back (+z). B: building frame (x along the front, y up, z to the back, origin at the bottom centre of the body)."""
    tan_a = rise / (D / 2)
    cos_a = 1 / math.sqrt(1 + tan_a * tan_a)
    tv = ROOF_T / cos_a
    xa, xb = -W / 2 - VERGE, W / 2 + VERGE
    slope_len = (D / 2 + EAVE) / cos_a
    top_eave = H - EAVE * tan_a
    for s in (-1, 1):
        U0, U1 = (H + rise, 0.0), (top_eave, s * (D / 2 + EAVE))      # (y, z)
        T0, T1 = (H + rise + tv, 0.0), (top_eave + tv, s * (D / 2 + EAVE))
        n_top = (0.0, 1.0, s * tan_a)
        # tiles: u along the ridge, v up the slope from the eave
        pts = [(xa, T1[0], T1[1]), (xb, T1[0], T1[1]), (xb, T0[0], T0[1]), (xa, T0[0], T0[1])]
        uvs = [(xa, 0.0), (xb, 0.0), (xb, slope_len), (xa, slope_len)]
        out.face(tiles, [B.p(*p) for p in pts], uvs, B.d(*n_top))
        # soffit boards
        pts = [(xa, U1[0], U1[1]), (xb, U1[0], U1[1]), (xb, U0[0], U0[1]), (xa, U0[0], U0[1])]
        out.face(edge_mat, [B.p(*p) for p in pts], [(p[0], p[2]) for p in pts], B.d(0, -1, -s * tan_a))
        # fascia at the eave
        pts = [(xa, U1[0], U1[1]), (xb, U1[0], U1[1]), (xb, T1[0], T1[1]), (xa, T1[0], T1[1])]
        out.face(edge_mat, [B.p(*p) for p in pts], [(p[0], p[1]) for p in pts], B.d(0, 0, s))
        # verge ends
        for x, sx in ((xa, -1), (xb, 1)):
            sec = [U0, U1, T1, T0]
            out.face(edge_mat, [B.p(x, p[0], p[1]) for p in sec], [(p[1], p[0]) for p in sec], B.d(sx, 0, 0))
        # gutter: a closed metal channel under the fascia, 14 x 12 cm
        gz0, gz1 = s * (D / 2 + EAVE), s * (D / 2 + EAVE + 0.14)
        gy1 = top_eave + 0.02
        gy0 = gy1 - 0.12
        zlo, zhi = min(gz0, gz1), max(gz0, gz1)
        box(out, B, "Metal", xa + 0.05, xb - 0.05, gy0, gy1, zlo, zhi, skip=("-z" if s > 0 else "+z",))
        # downpipes at both ends: elbow back to the wall, then down to the plinth
        for px in (-W / 2 + 0.25, W / 2 - 0.25):
            wz = s * (D / 2 + 0.09)
            z0, z1 = min(wz, gz0 + s * 0.07), max(wz, gz0 + s * 0.07)
            box(out, B, "Metal", px - 0.045, px + 0.045, gy0 - 0.12, gy0, z0 - 0.045, z1 + 0.045, skip=())
            box(out, B, "Metal", px - 0.045, px + 0.045, 0.05, gy0 - 0.12, wz - 0.045, wz + 0.045, skip=("+y",))
        if skylights:
            # two glazed strips per slope, raised 6 cm on steel frames
            nrm = vunit((0.0, 1.0, s * tan_a))
            down = vunit((0.0, -tan_a, s * 1.0))
            mid = (0.0, (T0[0] + T1[0]) / 2, (T0[1] + T1[1]) / 2)
            for fx in (-0.25, 0.25):
                o = B.p(fx * W, mid[1], mid[2])
                ey = B.d(*nrm)
                ez = B.d(*down)
                Fk = Frame(o, B.ex, ey, ez)
                hw, hl = W * 0.09, slope_len * 0.25
                box(out, Fk, "Steel", -hw, hw, 0.0, 0.06, -hl, hl, skip=("-y", "+y"))
                quad_local(out, Fk, "Skylight", [(-hw, 0.06, -hl), (hw, 0.06, -hl), (hw, 0.06, hl), (-hw, 0.06, hl)], (0, 1, 0))
                for bx in (-hw / 3, hw / 3):  # two glazing bars split the strip into three panes
                    box(out, Fk, "Steel", bx - 0.03, bx + 0.03, 0.06, 0.09, -hl, hl, skip=("-y",))
                out.count("skylights")
    # ridge cap
    yr = H + rise + tv
    prism(out, B, tiles, [(yr - 0.04, -0.17), (yr - 0.04, 0.17), (yr + 0.09, 0.0)], xa - 0.02, xb + 0.02, None)
    return tv


def chimney(out, B, W, H, D, rise, tv, seed):
    x = (0.28 if seed % 2 == 0 else -0.28) * W
    z = (0.12 if seed % 4 < 2 else -0.12) * D
    under = H + rise * (1 - abs(z) / (D / 2))
    top = H + rise + tv + 0.75
    box(out, B, "Brick", x - 0.275, x + 0.275, under - 0.1, top, z - 0.275, z + 0.275, skip=("-y",))
    box(out, B, "Stone", x - 0.36, x + 0.36, top, top + 0.08, z - 0.36, z + 0.36)
    box(out, B, "Steel", x - 0.12, x + 0.12, top + 0.08, top + 0.2, z - 0.12, z + 0.12, skip=("-y",))
    out.count("chimneys")


# --- buildings ---------------------------------------------------------------------------------------------------
def building_frame(b):
    o = (b["x"], -b["z"], b["h"])
    ex = (b["rx"], -b["rz"], 0.0)            # Roblox RightVector in Blender axes
    ez = (-b["lx"], b["lz"], 0.0)            # Roblox +Z (= -LookVector), the back of the building
    return Frame(o, ex, (0.0, 0.0, 1.0), ez)


def facades(B, W, D):
    """front, back, gable -x, gable +x; each with x along the wall, y up, z outward."""
    ex, ez = B.ex, B.ez
    neg = lambda v: vmul(v, -1)
    return [
        {"F": Frame(B.p(0, 0, -D / 2), ex, B.ey, neg(ez)), "length": W, "front": True, "gable": False},
        {"F": Frame(B.p(0, 0, D / 2), neg(ex), B.ey, ez), "length": W, "front": False, "gable": False},
        {"F": Frame(B.p(-W / 2, 0, 0), neg(ez), B.ey, neg(ex)), "length": D, "front": False, "gable": True},
        {"F": Frame(B.p(W / 2, 0, 0), ez, B.ey, ex), "length": D, "front": False, "gable": True},
    ]


def ground_fn(b):
    probes = [(0.0, b["front"][0][1] if b["front"][0][1] is not False else 0.0)]
    first_hard = None
    for d, h, kind in b["front"]:
        if h is False:
            continue
        probes.append((d, h))
        if kind != "t" and first_hard is None:
            first_hard = d
    probes.sort()

    def g(d):
        if d <= probes[0][0]:
            return probes[0][1]
        for (d0, h0), (d1, h1) in zip(probes, probes[1:]):
            if d <= d1:
                return h0 + (h1 - h0) * (d - d0) / (d1 - d0)
        return probes[-1][1]
    return g, first_hard


def residential(out, b, report):
    seed = ma01_hash(b["name"])
    shop = b["name"] in SHOPS
    W, H, D, rise = b["W"], b["H"], b["D"], b["rise"]
    B = building_frame(b)
    tiles = pick(ROOFS, seed, 7)
    shutters = pick(SHUTTERS, seed, 11) if seed % 3 == 0 else None
    leaf = pick(DOORS, seed, 13)
    rows = [(1.55, 1.3)]
    if H >= 7.8:
        rows += [(4.35, 1.3), (min(7.15, H - 0.95), 1.1)]
    elif H >= 6.0:
        rows.append((4.35, 1.3))
    elif H >= 4.0:
        rows.append((H - 0.85, 0.9))
    ground, clear = ground_fn(b)
    for f in facades(B, W, D):
        F, L = f["F"], f["length"]
        gaps = []
        for r, (y, h) in enumerate(rows):
            if shop and f["front"] and r == 0:
                shopfront(out, F, L, seed, leaf)
                w = min(L * 0.56, 5.0)
                gaps.append((-0.7 - w / 2 - 0.12, -0.7 + w / 2 + 0.12))
            else:
                skip = 1.1 if f["front"] and r == 0 else None
                for x in windows_along(L, 2.6 if f["gable"] else 2.3, skip):
                    window(out, F, x, y, 1.0, h, "Trim", True, shutters)
        if f["front"] and not shop:
            door(out, F, 0.0, leaf, tiles)
        if f["front"]:
            sx = (L / 2 - 1.1) if shop else 0.0
            stairs(out, F, sx, ground, clear, report, b["name"])
            gaps.append((sx - 0.82, sx + 0.82))
        ext = 0.0 if f["gable"] else SOCLE_D
        band(out, F, "Socle", -L / 2 - ext, L / 2 + ext, SOCLE_H, SOCLE_D, gaps)
        if f["gable"] and rise >= 1.0:
            h = min(0.8, rise * 0.5)
            window(out, F, 0.0, H + rise * 0.36, 0.6, h, "Trim", True, None, sill=False, proud=GABLE_PROUD)
    if b.get("plinth"):
        plinth_cladding(out, B, b["plinth"], W, D)
    tv = roof(out, B, W, H, D, rise, tiles, "Trim")
    if seed % 3 != 1:
        chimney(out, B, W, H, D, rise, tv, seed)
    out.count("buildings")


def hall(out, b, report):
    seed = ma01_hash(b["name"])
    kind = b["kind"]
    W, H, D, rise = b["W"], b["H"], b["D"], b["rise"]
    B = building_frame(b)
    ground, clear = ground_fn(b)
    for f in facades(B, W, D):
        F, L = f["F"], f["length"]
        gaps = []
        if f["front"] and kind == "store":
            for x in (-L * 0.3, L * 0.3):
                w = L * 0.32
                ring(out, F, "Steel", x, 1.55, w - 0.2, 2.3, w, 2.5, 0.0, 0.07, inner_to=GLASS_Z)
                quad_local(out, F, "Glass", [(x - w / 2 + 0.1, 0.4, GLASS_Z), (x + w / 2 - 0.1, 0.4, GLASS_Z),
                                             (x + w / 2 - 0.1, 2.7, GLASS_Z), (x - w / 2 + 0.1, 2.7, GLASS_Z)], (0, 0, 1))
                gaps.append((x - w / 2, x + w / 2))
            ring(out, F, "Steel", 0.0, 1.3, 2.2, 2.55, 2.4, 2.65, 0.0, 0.07, inner_to=GLASS_Z, bottom=False)
            quad_local(out, F, "Glass", [(-1.1, 0.0, GLASS_Z), (1.1, 0.0, GLASS_Z), (1.1, 2.55, GLASS_Z), (-1.1, 2.55, GLASS_Z)],
                       (0, 0, 1))
            box(out, F, "Steel", -0.03, 0.03, 0.0, 2.55, GLASS_Z, 0.05, skip=("-z", "+y", "-y"))
            gaps.append((-1.2, 1.2))
            box(out, F, "Orange", -L / 2 - 0.04, L / 2 + 0.04, 2.975, 3.425, 0.0, 0.06, skip=("-z",))
            if H > 6:
                for x in windows_along(L, 2.6):
                    window(out, F, x, 4.6, 1.4, 1.3, "Steel", False)
        elif f["front"]:
            gate(out, F, 0.0)
            gaps.append((-2.2, 2.2))
            dx = -L / 2 + 2.0 if L > 12 else 3.4
            door(out, F, dx, "Door2", None, frame_mat="Steel")  # MA-01: rgb(84, 104, 91)
            gaps.append((dx - 0.65, dx + 0.65))
            for x in windows_along(L, 3.2, 3.0):
                window(out, F, x, 3.3, 1.8, 1.0, "Steel", False)
        elif kind == "store":
            for x in windows_along(L, 3.2):
                window(out, F, x, 1.8, 1.8, 1.0, "Steel", False)
            if H > 6:
                for x in windows_along(L, 3.2):
                    window(out, F, x, 4.6, 1.4, 1.3, "Steel", False)
        else:
            for x in windows_along(L, 3.2):
                window(out, F, x, 3.3, 1.8, 1.0, "Steel", False)
        ext = 0.0 if f["gable"] else BRICK_D
        band(out, F, "Brick", -L / 2 - ext, L / 2 + ext, BRICK_H, BRICK_D, gaps)
    if b.get("plinth"):
        plinth_cladding(out, B, b["plinth"], W, D)
    tiles = "RoofSlate" if kind == "store" else pick(HALL_ROOFS, seed, 5)
    edge = "WoodDark" if kind == "timber" else "Steel"
    roof(out, B, W, H, D, rise, tiles, edge, skylights=kind != "store")
    out.count("buildings")


def build(base):
    base = Path(base)
    buildings = json.loads((base / "buildings-studio.json").read_text(encoding="utf-8"))
    out = Out()
    report = {"skipped": []}
    for b in buildings:
        out.building = b["name"]
        if b["kind"] in ("house", "shop"):
            residential(out, b, report)
        elif b["kind"] in ("workshop", "timber", "store"):
            hall(out, b, report)
        else:
            report["skipped"].append(b["name"])
    report["counts"] = dict(sorted(out.counts.items()))
    report["triangles"] = {m: sum(len(f[0]) - 2 for f in fs) for m, fs in sorted(out.faces.items())}
    per_building = {}
    for fs in out.faces.values():
        for pts, _, name in fs:
            per_building[name] = per_building.get(name, 0) + len(pts) - 2
    report["trianglesPerBuilding"] = dict(sorted(per_building.items()))
    centres = {b["name"]: (b["x"], -b["z"]) for b in buildings}  # Blender x, y
    return {"faces": out.faces, "report": report, "buildings": buildings, "centres": centres}


if __name__ == "__main__":
    res = build(Path(__file__).resolve().parents[1])
    rep = dict(res["report"])
    rep.pop("stairs")
    rep.pop("trianglesPerBuilding")
    print(json.dumps(rep, indent=1))
    print("total triangles", sum(res["report"]["triangles"].values()))
    tpb = res["report"]["trianglesPerBuilding"]
    print("per building min/max", min(tpb.values()), max(tpb.values()))

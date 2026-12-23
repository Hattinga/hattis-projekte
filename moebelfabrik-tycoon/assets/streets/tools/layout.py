"""MA-02b street layout: road surface, junctions with kerb radii, sidewalks, kerbs and markings.

Pure Python (no bpy). Input: ../pieces-studio.json (road pieces with top heights, read from Studio),
../network.json (street widths and sidewalks, from export_network.luau) and ../sites-studio.json (yards, lots,
square, buildings, walls). Output: build() returns meshes per material, the collision data for Studio and checks.

Local metres: x east, z south (CityGreybox.OriginStuds), h = height of the visible top.
The game geometry stays the MA-02 road pieces and junction discs; the visual surface follows their tops exactly.
"""
import json
import math
import re
from pathlib import Path

KERB = 0.12        # sidewalk top above the road edge
WALK = 1.5         # sidewalk width, kerb included
KERB_W = 0.16      # kerb stone top width
CHAMFER = 0.025    # kerb nose
KERB_DROP = 0.12   # kerb front face below the road surface
SKIRT = 0.45       # free edges reach this far down (the terrain sits under the surface)
FILLET = 5.0       # wanted kerb radius at junction corners
FILLET_MIN = 0.6
ARC_STEP = math.radians(7.5)
RING = 1.1         # radial step of the junction mesh
MARK = 0.006       # markings above the asphalt
DISC_GROW = 0.15   # dead-end discs reach this far past the road half width
ASPHALT_TILE = 4.0  # metres per texture tile
PAVING_TILE = 2.0   # 4 x 4 slabs of 0.5 m
KERB_TILE = 1.0     # one kerb stone


# --- small 2D helpers -------------------------------------------------------------------------------------------
def sub(a, b): return (a[0] - b[0], a[1] - b[1])
def add(a, b): return (a[0] + b[0], a[1] + b[1])
def mul(a, k): return (a[0] * k, a[1] * k)
def dot(a, b): return a[0] * b[0] + a[1] * b[1]
def cross(a, b): return a[0] * b[1] - a[1] * b[0]
def length(a): return math.hypot(a[0], a[1])
def unit(a):
    l = length(a)
    return (a[0] / l, a[1] / l)
def left(d): return (-d[1], d[0])  # +90 degrees in the atan2(z, x) sense
def ang(a): return math.atan2(a[1], a[0])
def lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def line_hit(p, d, q, e):
    """Intersection of p + s d and q + t e: returns (s, t) or None when parallel."""
    den = cross(d, e)
    if abs(den) < 1e-9:
        return None
    w = sub(q, p)
    return cross(w, e) / den, cross(w, d) / den


def seg_hit(a, b, c, d):
    """Proper intersection of segments ab and cd (endpoints excluded)."""
    r = line_hit(a, sub(b, a), c, sub(d, c))
    if not r:
        return False
    s, t = r
    return 1e-6 < s < 1 - 1e-6 and 1e-6 < t < 1 - 1e-6


def in_poly(p, poly):
    inside = False
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        if (a[1] > p[1]) != (b[1] > p[1]):
            x = a[0] + (p[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
            if x > p[0]:
                inside = not inside
    return inside


def rect_poly(x, z, w, d, yaw=0.0):
    # Roblox yaw (rotation about +Y) turns local +X towards -Z for positive angles.
    c, s = math.cos(yaw), math.sin(yaw)
    pts = []
    for lx, lz in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)):
        pts.append((x + lx * c + lz * s, z - lx * s + lz * c))
    return pts


def key(p): return "%.2f,%.2f" % (p[0], p[1])


STREET_ORDER = ["Hauptstrasse", "Nordstrasse", "Suedstrasse", "Marktgasse", "Kirchgasse", "Muehlgasse", "Gartenweg",
                "Bahnhofgasse", "Hintergasse", "Holzweg", "Werkstattgasse", "Buchenweg", "Lindenweg", "Zufahrt_West",
                "Zufahrt_Nord", "Zufahrt_Sued", "Zufahrt_Ost", "Zufahrt_Handel", "Zufahrt_Privat"]


def clip_segment_rect(a, b, x0, x1, z0, z1):
    """Liang-Barsky: parameter interval of segment ab inside the rectangle, or None."""
    t0, t1 = 0.0, 1.0
    dx, dz = b[0] - a[0], b[1] - a[1]
    for p, q in ((-dx, a[0] - x0), (dx, x1 - a[0]), (-dz, a[1] - z0), (dz, z1 - a[1])):
        if abs(p) < 1e-12:
            if q < 0:
                return None
            continue
        r = q / p
        if p < 0:
            t0 = max(t0, r)
        else:
            t1 = min(t1, r)
        if t0 > t1:
            return None
    return t0, t1


def subtract_rect(boundary, rect, height):
    """Boundary (point, h, kind of the edge to the next point) minus an axis-aligned rectangle (x0, x1, z0, z1).
    The cut follows the rectangle edges; those new edges get the kind 'plate'."""
    x0, x1, z0, z1 = rect
    poly = [b[0] for b in boundary]
    def inside(p): return x0 < p[0] < x1 and z0 < p[1] < z1
    n = len(boundary)
    out = []
    pending = None   # entry point waiting for its exit
    for i in range(n):
        p, hp, kind = boundary[i]
        q = boundary[(i + 1) % n][0]
        if not inside(p):
            out.append((p, hp, kind))
        hit = clip_segment_rect(p, q, x0, x1, z0, z1)
        if not hit or hit[1] - hit[0] < 1e-9:
            continue
        t0, t1 = hit
        if t0 > 1e-9:
            e = lerp(p, q, t0)
            out.append((e, height(e), "plate"))
            pending = len(out) - 1
        if t1 < 1 - 1e-9:
            x = lerp(p, q, t1)
            # rectangle corners between the entry and this exit (those inside the old polygon)
            corners = [c for c in ((x0, z0), (x1, z0), (x1, z1), (x0, z1)) if in_poly(c, poly)]
            if pending is not None and corners:
                e = out[pending][0]
                def per(c):
                    if abs(c[1] - z0) < 1e-9: return c[0] - x0
                    if abs(c[0] - x1) < 1e-9: return (x1 - x0) + c[1] - z0
                    if abs(c[1] - z1) < 1e-9: return (x1 - x0) + (z1 - z0) + x1 - c[0]
                    return 2 * (x1 - x0) + (z1 - z0) + z1 - c[1]
                P = 2 * ((x1 - x0) + (z1 - z0))
                pe, px = per(e), per(x)
                fwd = sorted(corners, key=lambda c: (per(c) - pe) % P)
                if all((per(c) - pe) % P < (px - pe) % P for c in corners):
                    seq = fwd
                else:
                    seq = sorted(corners, key=lambda c: (pe - per(c)) % P)
                for c in seq:
                    out.append((c, height(c), "plate"))
            out.append((x, height(x), kind))
            pending = None
    return out


# --- meshes ---------------------------------------------------------------------------------------------------
class Mesh:
    """Triangle mesh in local metres. Vertices are (x, z, h, u, v); u/v in texture tiles. Without explicit u/v a
    vertex gets a planar world mapping with `tile` metres per texture tile."""

    def __init__(self, tile=4.0):
        self.verts = []
        self.faces = []
        self.index = {}
        self.tile = tile

    def v(self, x, z, h, u=None, w=None):
        if u is None:
            u, w = x / self.tile, z / self.tile
        k = (round(x, 4), round(z, 4), round(h, 4), round(u, 4), round(w, 4))
        i = self.index.get(k)
        if i is None:
            i = len(self.verts)
            self.index[k] = i
            self.verts.append((x, z, h, u, w))
        return i

    def tri(self, a, b, c):
        if len({a, b, c}) < 3:
            return
        pa, pb, pc = self.verts[a], self.verts[b], self.verts[c]
        if pa[:3] == pb[:3] or pb[:3] == pc[:3] or pa[:3] == pc[:3]:
            return
        self.faces.append((a, b, c))

    def normal(self, a, b, c):
        """Face normal of a->b->c in (x, z, h) axes (right-handed in Blender's (x, -z, h))."""
        pa, pb, pc = self.verts[a], self.verts[b], self.verts[c]
        e1 = (pb[0] - pa[0], -(pb[1] - pa[1]), pb[2] - pa[2])
        e2 = (pc[0] - pa[0], -(pc[1] - pa[1]), pc[2] - pa[2])
        n = (e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0])
        return (n[0], -n[1], n[2])

    def up_tri(self, a, b, c):
        if self.normal(a, b, c)[2] < 0:
            self.tri(a, c, b)
        else:
            self.tri(a, b, c)

    def facing_quad(self, a, b, c, d, want):
        """Quad a-b-c-d (in order around it), wound so its normal points along want = (x, z, h)."""
        n = self.normal(a, b, c)
        if abs(n[0]) + abs(n[1]) + abs(n[2]) < 1e-12:
            n = self.normal(a, c, d)
        if n[0] * want[0] + n[1] * want[1] + n[2] * want[2] < 0:
            a, b, c, d = a, d, c, b
        self.tri(a, b, c)
        self.tri(a, c, d)

    def quad(self, a, b, c, d):
        self.tri(a, b, c)
        self.tri(a, c, d)

    def side_quad(self, p, q, top_p, top_q, bot_p, bot_q, outward):
        """Vertical quad along p->q from top to bottom heights, facing the 2D direction outward. The texture runs along
        the edge (u = position projected on the edge direction) and up (v = height)."""
        e = sub(q, p)
        le = length(e)
        if le < 1e-6:
            return
        eu = (e[0] / le, e[1] / le)
        up_, uq = dot(p, eu) / self.tile, dot(q, eu) / self.tile
        a = self.v(p[0], p[1], top_p, up_, top_p / self.tile)
        b = self.v(q[0], q[1], top_q, uq, top_q / self.tile)
        c = self.v(q[0], q[1], bot_q, uq, bot_q / self.tile)
        d = self.v(p[0], p[1], bot_p, up_, bot_p / self.tile)
        self.facing_quad(a, b, c, d, (outward[0], outward[1], 0.0))


def clip_poly_halfplane(poly, nx, nz, c):
    """Keep the part of poly (list of (x, z, h)) with nx*x + nz*z <= c."""
    out = []
    n = len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        dp, dq = nx * p[0] + nz * p[1] - c, nx * q[0] + nz * q[1] - c
        if dp <= 0:
            out.append(p)
        if (dp < 0 < dq) or (dq < 0 < dp):
            t = dp / (dp - dq)
            out.append(tuple(p[k] + (q[k] - p[k]) * t for k in range(len(p))))
    return out


def clip_mesh_by_rects(mesh, plates, tol):
    """Remove the parts of top faces that lie on a plate (yard, lot, square) of about the same height, and drop
    vertical faces whose edge lies inside such a plate. plates: [(x0, x1, z0, z1, top)]."""
    out = Mesh(mesh.tile)
    removed = 0
    for f in mesh.faces:
        tri = [mesh.verts[i] for i in f]
        a, b, c = tri
        area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        hmean = (a[2] + b[2] + c[2]) / 3
        hits = [p for p in plates if abs(p[4] - hmean) < tol and
                min(a[0], b[0], c[0]) < p[1] and max(a[0], b[0], c[0]) > p[0] and
                min(a[1], b[1], c[1]) < p[3] and max(a[1], b[1], c[1]) > p[2]]
        if not hits:
            out.tri(out.v(*a), out.v(*b), out.v(*c))
            continue
        if abs(area) < 1e-8:
            # vertical face: drop it when the middle of its footprint is inside a plate
            xs = sorted({(round(v[0], 4), round(v[1], 4)) for v in tri})
            mx = sum(v[0] for v in xs) / len(xs)
            mz = sum(v[1] for v in xs) / len(xs)
            if any(p[0] + 0.01 < mx < p[1] - 0.01 and p[2] + 0.01 < mz < p[3] - 0.01 for p in hits):
                removed += 1
                continue
            out.tri(out.v(*a), out.v(*b), out.v(*c))
            continue
        pieces = [tri]
        for x0, x1, z0, z1, top in hits:
            nxt = []
            for poly in pieces:
                # outside of the rectangle as four disjoint convex parts
                for parts in (((1, 0, x0),), ((-1, 0, -x1),), ((-1, 0, -x0), (1, 0, x1), (0, 1, z0)),
                              ((-1, 0, -x0), (1, 0, x1), (0, -1, -z1))):
                    q = poly
                    for nx, nz, cc in parts:
                        q = clip_poly_halfplane(q, nx, nz, cc)
                        if len(q) < 3:
                            break
                    if len(q) >= 3:
                        nxt.append(q)
            pieces = nxt
        for poly in pieces:
            ids = [out.v(*p) for p in poly]
            for j in range(1, len(ids) - 1):
                pa, pb, pc = poly[0], poly[j], poly[j + 1]
                ar = (pb[0] - pa[0]) * (pc[1] - pa[1]) - (pb[1] - pa[1]) * (pc[0] - pa[0])
                if abs(ar) < 1e-7:
                    continue
                # keep the winding of the source triangle
                if (ar > 0) == (area > 0):
                    out.tri(ids[0], ids[j], ids[j + 1])
                else:
                    out.tri(ids[0], ids[j + 1], ids[j])
        removed += 1
    return out, removed


try:
    from mathutils import Vector as _V
    from mathutils.geometry import delaunay_2d_cdt as _cdt
    CDT = True
except ImportError:      # plain Python (plots, reports): fan meshing
    CDT = False

GRID = 1.0     # Steiner point spacing inside junctions
EDGE = 1.0     # longest boundary edge before it is split


def mesh_junction_cdt(mesh, J, boundary):
    """Well-shaped triangles for a junction: boundary split to <= EDGE, interior grid points, constrained Delaunay."""
    pts, hs = [], []
    nb = len(boundary)
    for i in range(nb):
        p, hp, kind = boundary[i]
        q, hq, _ = boundary[(i + 1) % nb]
        n = max(1, int(math.ceil(length(sub(q, p)) / EDGE)))
        for j in range(n):
            t = j / n
            pts.append(lerp(p, q, t))
            hs.append(hp if j == 0 else J.height(lerp(p, q, t)))
    poly = list(pts)
    xs, zs = [p[0] for p in poly], [p[1] for p in poly]
    inner = []
    gx = math.floor(min(xs) / GRID) * GRID
    while gx <= max(xs):
        gz = math.floor(min(zs) / GRID) * GRID
        while gz <= max(zs):
            p = (gx + 0.5 * GRID * ((round(gz / GRID)) % 2), gz)
            if in_poly(p, poly):
                near = min(dist_seg(p, poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly)))
                if near > 0.45 * GRID:
                    inner.append(p)
            gz += GRID * 0.866
        gx += GRID
    allp = pts + inner
    vs = [_V((p[0], p[1])) for p in allp]
    out_v, out_e, out_f, orig_v, orig_e, orig_f = _cdt(vs, [], [list(range(len(pts)))], 1, 1e-6)
    ids = []
    for k, v in enumerate(out_v):
        src_i = orig_v[k][0] if orig_v[k] else None
        if src_i is not None and src_i < len(pts):
            h = hs[src_i]
        else:
            h = J.height((v.x, v.y))
        ids.append(mesh.v(v.x, v.y, h))
    for f in out_f:
        for j in range(1, len(f) - 1):
            mesh.up_tri(ids[f[0]], ids[f[j]], ids[f[j + 1]])


def dist_seg(p, a, b):
    ab = sub(b, a)
    l2 = dot(ab, ab)
    t = 0.0 if l2 < 1e-12 else max(0.0, min(1.0, dot(sub(p, a), ab) / l2))
    return length(sub(p, add(a, mul(ab, t))))


# --- network --------------------------------------------------------------------------------------------------
class Run:
    """A chain of road segments between nodes that are not plain bends (degree != 2)."""

    def __init__(self):
        self.pts = []     # [(x, z)]
        self.h = []       # heights at pts
        self.spans = []   # per span: dict(width, walks, street, segment)
        self.s = []
        self.start = None
        self.end = None

    def finish(self):
        self.s = [0.0]
        for i in range(1, len(self.pts)):
            self.s.append(self.s[-1] + length(sub(self.pts[i], self.pts[i - 1])))
        self.L = self.s[-1]

    def span_at(self, s):
        for i in range(len(self.spans)):
            if s <= self.s[i + 1] + 1e-9:
                return i
        return len(self.spans) - 1

    def at(self, s):
        i = self.span_at(s)
        a, b = self.pts[i], self.pts[i + 1]
        t = 0.0 if self.s[i + 1] - self.s[i] < 1e-9 else (s - self.s[i]) / (self.s[i + 1] - self.s[i])
        t = min(max(t, 0.0), 1.0)
        return lerp(a, b, t), self.h[i] + (self.h[i + 1] - self.h[i]) * t, unit(sub(b, a)), i

    def height(self, s):
        return self.at(min(max(s, 0.0), self.L))[1]

    def normal_at_vertex(self, i):
        """Mitred left normal at vertex i and its length factor."""
        if i == 0:
            d = unit(sub(self.pts[1], self.pts[0]))
            return left(d), 1.0
        if i == len(self.pts) - 1:
            d = unit(sub(self.pts[-1], self.pts[-2]))
            return left(d), 1.0
        d0 = unit(sub(self.pts[i], self.pts[i - 1]))
        d1 = unit(sub(self.pts[i + 1], self.pts[i]))
        n0, n1 = left(d0), left(d1)
        m = unit(add(n0, n1))
        return m, 1.0 / max(dot(m, n0), 0.2)

    def section(self, s):
        """Point, height, mitred left normal (with factor) and span index at s; mitred only exactly at a vertex."""
        for i, si in enumerate(self.s):
            if abs(si - s) < 1e-7:
                n, f = self.normal_at_vertex(i)
                j = min(i, len(self.spans) - 1)
                return self.pts[i], self.h[i], n, f, j
        p, h, d, i = self.at(s)
        return p, h, left(d), 1.0, i

    def half(self, s):
        """Half width at s: tapered over the span when the width changes at a bend."""
        i = self.span_at(s)
        return self.spans[i]["width"] / 2


def load(base):
    base = Path(base)
    rows = json.loads((base / "pieces-studio.json").read_text())
    net = json.loads((base / "network.json").read_text())
    sites = json.loads((base / "sites-studio.json").read_text())
    seginfo = {s["name"]: s for s in net["segments"]}
    segs = {}
    for name, index, ax, az, bx, bz, ta, tb in rows:
        m = re.match(r"^(.*_\d+)[a-z]?$", name)
        seg = m.group(1)
        segs.setdefault(seg, []).append((index, (ax, az), (bx, bz), ta, tb, name))
    for seg in segs:
        segs[seg].sort()
        assert seg in seginfo, seg
    return segs, seginfo, sites


def build_runs(segs, seginfo):
    nodes = {}
    for seg, pieces in segs.items():
        a, b = pieces[0][1], pieces[-1][2]
        for p, end in ((a, "a"), (b, "b")):
            nodes.setdefault(key(p), {"p": p, "ends": []})["ends"].append((seg, end))
    for n in nodes.values():
        n["deg"] = len(n["ends"])
    used = set()
    runs = []

    def seg_points(seg, forward):
        pieces = segs[seg]
        pts = [pieces[0][1]] + [p[2] for p in pieces]
        hs = [pieces[0][3]] + [p[4] for p in pieces]
        # continuity of the pieces inside a segment
        for i in range(len(pieces) - 1):
            assert length(sub(pieces[i][2], pieces[i + 1][1])) < 1e-3, seg
        if not forward:
            pts, hs = pts[::-1], hs[::-1]
        return pts, hs

    for k, n in nodes.items():
        if n["deg"] == 2:
            continue
        for seg, end in n["ends"]:
            if seg in used:
                continue
            run = Run()
            run.start = k
            cur_seg, cur_end = seg, end
            while True:
                used.add(cur_seg)
                forward = cur_end == "a"
                pts, hs = seg_points(cur_seg, forward)
                info = seginfo[cur_seg]
                if not run.pts:
                    run.pts, run.h = [pts[0]], [hs[0]]
                for i in range(1, len(pts)):
                    if length(sub(pts[i], run.pts[-1])) < 1e-4:
                        continue
                    run.pts.append(pts[i])
                    run.h.append(hs[i])
                    run.spans.append({"width": info["width"], "walks": info["walks"], "street": info["street"],
                                      "segment": cur_seg})
                far = key(pts[-1])
                nd = nodes[far]
                if nd["deg"] != 2:
                    run.end = far
                    break
                nxt = [e for e in nd["ends"] if e[0] != cur_seg]
                assert len(nxt) == 1
                cur_seg, cur_end = nxt[0]
                if cur_seg in used:
                    run.end = far
                    break
            run.finish()
            runs.append(run)
    assert len(used) == len(segs), "segments left over (closed loop of bends?)"
    return nodes, runs


# --- junction geometry ------------------------------------------------------------------------------------------
class Arm:
    def __init__(self, run, forward, node):
        self.run, self.forward, self.node = run, forward, node
        if forward:
            self.d = unit(sub(run.pts[1], run.pts[0]))
            span = run.spans[0]
        else:
            self.d = unit(sub(run.pts[-2], run.pts[-1]))
            span = run.spans[-1]
        self.l = left(self.d)
        self.hw = span["width"] / 2
        self.walks = span["walks"]
        self.street = span["street"]
        self.angle = ang(self.d)
        # straight length from the node
        pts = run.pts if forward else run.pts[::-1]
        straight = 0.0
        for i in range(1, len(pts)):
            e = unit(sub(pts[i], pts[i - 1]))
            if dot(e, self.d) < math.cos(math.radians(0.5)):
                break
            straight += length(sub(pts[i], pts[i - 1]))
        self.straight = straight
        self.D = 0.0
        # run side seen as arm CCW (+l) side
        self.ccw_side = "L" if forward else "R"
        self.cw_side = "R" if forward else "L"

    def h(self, s):
        s = min(max(s, 0.0), self.run.L)
        return self.run.height(s if self.forward else self.run.L - s)

    def run_s(self, s):
        return s if self.forward else self.run.L - s


class Corner:
    pass


def make_junction(node, arms, limits):
    """Corners between neighbouring arms (counter-clockwise) and the cut distance of every arm."""
    arms.sort(key=lambda a: a.angle)
    N = node
    n = len(arms)
    corners = []
    for k in range(n):
        A, B = arms[k], arms[(k + 1) % n]
        c = Corner()
        c.A, c.B = A, B
        g = (B.angle - A.angle) % (2 * math.pi)
        if g < 1e-6:
            g = 2 * math.pi
        c.gap = g
        c.walks = A.walks or B.walks
        pa = add(N, mul(A.l, A.hw))
        pb = add(N, mul(B.l, -B.hw))
        hit = line_hit(pa, A.d, pb, B.d)
        near = hit is not None and length(sub(add(pa, mul(A.d, hit[0])), N)) < 1.6 * max(A.hw, B.hw)
        if abs(g - math.pi) < math.radians(1.5) or hit is None or (g > math.pi and not near):
            c.kind = "straight"
            c.sA, c.sB = 0.3, 0.3
        elif g > math.pi:
            c.kind = "reflex"
            c.P = add(pa, mul(A.d, hit[0]))
            first = min(arms, key=lambda a: STREET_ORDER.index(a.street))
            Rd = first.hw + 0.6
            alpha = 2 * math.pi - g                 # road-side angle at P
            if c.walks:
                # convex kerb rounded with a tangent arc; radius of the narrower street (centre at the node for equal widths)
                r = min(A.hw, B.hw)
                t = r / math.tan(alpha / 2)
                bis = unit(add(A.d, B.d))
                Cc = add(c.P, mul(bis, r / math.sin(alpha / 2)))
                a0 = ang(A.l)
                m = max(2, int(math.ceil((g - math.pi) / ARC_STEP)))
                c.rarc = [add(Cc, (r * math.cos(a0 + (g - math.pi) * j / m), r * math.sin(a0 + (g - math.pi) * j / m)))
                          for j in range(m + 1)]
                c.rnorm = [unit(sub(p, Cc)) for p in c.rarc]
                c.sA, c.sB = max(hit[0] + t, 0.3), max(hit[1] + t, 0.3)
            elif length(sub(c.P, N)) < Rd and Rd > A.hw and Rd > B.hw:
                # no kerb: the edge follows the old junction disc so its collision stays under the asphalt
                sa_, sb_ = math.sqrt(Rd * Rd - A.hw * A.hw), math.sqrt(Rd * Rd - B.hw * B.hw)
                a0 = A.angle + math.atan2(A.hw, sa_)
                a1 = B.angle - math.atan2(B.hw, sb_)
                sweep = (a1 - a0) % (2 * math.pi)
                m = max(2, int(math.ceil(sweep / ARC_STEP)))
                c.rarc = [add(N, (Rd * math.cos(a0 + sweep * j / m), Rd * math.sin(a0 + sweep * j / m))) for j in range(m + 1)]
                c.rnorm = [unit(sub(p, N)) for p in c.rarc]
                c.sA, c.sB = max(sa_, 0.3), max(sb_, 0.3)
            else:
                c.rarc = [c.P]
                c.rnorm = [unit(add(A.l, mul(B.l, -1)))]
                c.sA, c.sB = max(hit[0], 0.3), max(hit[1], 0.3)
        else:
            c.kind = "fillet"
            c.P = add(pa, mul(A.d, hit[0]))
            c.sPA, c.sPB = hit[0], hit[1]
            c.theta = g
            c.R = FILLET
            c.maxA = min(A.straight - 0.3, limits.get(id(A), 1e9))
            c.maxB = min(B.straight - 0.3, limits.get(id(B), 1e9))
            fit_fillet(c, N)
        corners.append(c)
    for k in range(n):
        A = arms[k]
        before, after = corners[k - 1], corners[k]
        sb = before.sB if before.kind != "fillet" else before.sTB
        sa = after.sA if after.kind != "fillet" else after.sTA
        A.D = max(sb, sa, 0.3)
    return corners


def fit_fillet(c, N, R=None):
    A, B = c.A, c.B
    t = math.tan(c.theta / 2)
    if R is None:
        R = c.R
    # the tangent points must stay on the straight part of both arms
    R = min(R, (c.maxA - c.sPA) * t, (c.maxB - c.sPB) * t)
    R = max(R, FILLET_MIN)
    c.R = R
    tdist = R / t
    c.sTA, c.sTB = c.sPA + tdist, c.sPB + tdist
    c.TA = add(add(N, mul(A.d, c.sTA)), mul(A.l, A.hw))
    c.TB = add(add(N, mul(B.d, c.sTB)), mul(B.l, -B.hw))
    bis = unit(add(A.d, B.d))
    c.C = add(c.P, mul(bis, R / math.sin(c.theta / 2)))
    a0, a1 = ang(sub(c.TA, c.C)), ang(sub(c.TB, c.C))
    sweep = math.pi - c.theta
    # pick the direction that passes the old corner P
    mid_p = unit(sub(c.P, c.C))
    best = None
    for sgn in (1, -1):
        am = a0 + sgn * sweep / 2
        score = dot((math.cos(am), math.sin(am)), mid_p)
        if best is None or score > best[0]:
            best = (score, sgn)
    sgn = best[1]
    m = max(2, int(math.ceil(sweep / ARC_STEP)))
    c.arc = []
    for j in range(m + 1):
        a = a0 + sgn * sweep * j / m
        c.arc.append(add(c.C, (R * math.cos(a), R * math.sin(a))))
    c.arc[0], c.arc[-1] = c.TA, c.TB
    assert length(sub(c.arc[-1], add(c.C, (R * math.cos(a0 + sgn * sweep), R * math.sin(a0 + sgn * sweep))))) < 1e-3


class Junction:
    def __init__(self, k, node, arms):
        self.key, self.N, self.arms = k, node, arms
        self.corners = []

    def height(self, p, exact=None):
        """Surface height in the junction: a smooth blend of the arm profiles, weighted by the distance to each arm band
        (inside a band the weight is large, so the surface meets the arm profile at the cuts within millimetres)."""
        num = den = 0.0
        for A in self.arms:
            r = sub(p, self.N)
            s, lat = dot(r, A.d), dot(r, A.l)
            dist = max(abs(lat) - A.hw, 0.0) + max(-s, 0.0)
            w = 1.0 / (dist * dist + 0.09)
            num += w * A.h(max(s, 0.0))
            den += w
        return num / den


def build(base):
    segs, seginfo, sites = load(base)
    nodes, runs = build_runs(segs, seginfo)
    rects = [("yard",) + tuple(r) for r in sites["yards"]] + [("lot",) + tuple(r) for r in sites["lots"]] + \
            [("square",) + tuple(r) for r in sites["square"]]
    buildings = [rect_poly(b[1], b[2], b[4], b[5], b[6]) for b in sites["buildings"]]
    walls = [rect_poly(w[0], w[1], w[3], w[4], w[5]) for w in sites["walls"]]
    report = {"runs": len(runs), "nodes": len(nodes)}

    # arms per junction node
    arms_at = {}
    for r in runs:
        for k, fwd in ((r.start, True), (r.end, False)):
            if nodes[k]["deg"] >= 3:
                arms_at.setdefault(k, []).append(Arm(r, fwd, nodes[k]["p"]))
    # a run between two junctions shares its length
    limits = {}
    for k, arms in arms_at.items():
        for A in arms:
            other = A.run.end if A.forward else A.run.start
            both = nodes[other]["deg"] >= 3
            limits[id(A)] = A.run.L * (0.45 if both else 0.8)
    junctions = []
    for k, arms in arms_at.items():
        J = Junction(k, nodes[k]["p"], arms)
        J.corners = make_junction(J.N, arms, limits)
        junctions.append(J)
    jmap = {J.key: J for J in junctions}

    # Shrink kerb radii where the corner sidewalk would run into a building or a wall.
    def band_poly(c):
        if c.kind != "fillet":
            return None
        inner = band_back(c)
        return list(c.arc) + inner[::-1]

    def band_back(c):
        if c.R >= WALK + 0.5:
            return [add(c.C, mul(sub(p, c.C), (c.R - WALK) / c.R)) for p in c.arc]
        A, B = c.A, c.B
        qa = add(c.TA, mul(A.l, WALK))
        qb = add(c.TB, mul(B.l, -WALK))
        hit = line_hit(qa, A.d, qb, B.d)
        corner = add(qa, mul(A.d, hit[0])) if hit else lerp(qa, qb, 0.5)
        return [corner] * len(c.arc)

    def inset(poly, m):
        cx = sum(p[0] for p in poly) / len(poly)
        cz = sum(p[1] for p in poly) / len(poly)
        return [add((cx, cz), mul(sub(p, (cx, cz)), 1 - m / max(length(sub(p, (cx, cz))), 1e-6))) for p in poly]

    obstacles = [inset(o, 0.05) for o in buildings + walls]

    def corner_polys(c):
        polys = [[c.P] + list(c.arc)]
        if c.walks:
            polys.append(band_poly(c))
        return polys

    def corner_hits(c):
        return any(hits_obstacle(p) for p in corner_polys(c))

    def hits_obstacle(poly):
        for ob in obstacles:
            for p in ob:
                if in_poly(p, poly):
                    return True
            for p in poly:
                if in_poly(p, ob):
                    return True
            for i in range(len(poly)):
                for j in range(len(ob)):
                    if seg_hit(poly[i], poly[(i + 1) % len(poly)], ob[j], ob[(j + 1) % len(ob)]):
                        return True
        return False

    shrunk = []
    for J in junctions:
        for c in J.corners:
            if c.kind == "fillet":
                start = c.R
                while corner_hits(c) and c.R > FILLET_MIN + 1e-6:
                    fit_fillet(c, J.N, max(c.R - 0.5, FILLET_MIN))
                if corner_hits(c) and c.walks and not (c.A.walks and c.B.walks):
                    # the sidewalk cannot wrap this corner: end it at the tangent point, keep the asphalt radius
                    c.walks = False
                    fit_fillet(c, J.N, start)
                    while corner_hits(c) and c.R > FILLET_MIN + 1e-6:
                        fit_fillet(c, J.N, max(c.R - 0.5, FILLET_MIN))
                    shrunk.append("%s %s/%s no corner sidewalk" % (J.key, c.A.street, c.B.street))
                if c.R < start - 1e-6:
                    shrunk.append("%s %s/%s R %.1f->%.1f" % (J.key, c.A.street, c.B.street, start, c.R))
        for k, A in enumerate(J.arms):
            before, after = J.corners[k - 1], J.corners[k]
            sb = before.sB if before.kind != "fillet" else before.sTB
            sa = after.sA if after.kind != "fillet" else after.sTA
            A.D = max(sb, sa, 0.3)
    report["kerbRadiusShrunk"] = shrunk

    # How far each corner's sidewalk reaches along its two arms (eA, eB). Small radii (acute noses): the sidewalk
    # fills the nose up to where its two back edges meet. Reflex and straight corners end at the arm cut.
    for J in junctions:
        for c in J.corners:
            c.small = False
            if c.kind == "fillet":
                c.eA, c.eB = c.sTA, c.sTB
                if c.R < WALK + 0.5:
                    A, B = c.A, c.B
                    qa = add(c.TA, mul(A.l, WALK))
                    qb = add(c.TB, mul(B.l, -WALK))
                    hit = line_hit(qa, A.d, qb, B.d)
                    c.corner = add(qa, mul(A.d, hit[0])) if hit else lerp(qa, qb, 0.5)
                    c.small = True
                    c.eA = min(max(c.sTA, dot(sub(c.corner, J.N), A.d)), A.straight - 0.05)
                    c.eB = min(max(c.sTB, dot(sub(c.corner, J.N), B.d)), B.straight - 0.05)
            else:
                c.eA, c.eB = c.A.D, c.B.D

    def side_corner(J, run, at_start, side):
        """The corner of junction J that holds the sidewalk on this side of the run, and the run's role in it."""
        for k, A in enumerate(J.arms):
            if A.run is run and A.forward == at_start:
                if (side == "L") == (A.ccw_side == "L"):
                    return J.corners[k], "A"
                return J.corners[k - 1], "B"
        raise RuntimeError("arm not found")

    trims, overlaps = [], []
    for run in runs:
        J0, J1 = jmap.get(run.start), jmap.get(run.end)
        if not (J0 and J1) or run.start == run.end:
            continue
        for side in ("L", "R"):
            c0, r0 = side_corner(J0, run, True, side)
            c1, r1 = side_corner(J1, run, False, side)
            if not (c0.walks and c1.walks):
                continue
            e0, e1 = getattr(c0, "e" + r0), getattr(c1, "e" + r1)
            if e0 + e1 <= run.L - 0.02:
                continue
            for c, r, other in ((c0, r0, e1), (c1, r1, e0)):
                if c.kind != "fillet":
                    lo = getattr(c, "s" + r)
                    setattr(c, "e" + r, max(lo, run.L - other))
                    trims.append("%s %s side %s: %.2f" % (run.spans[0]["street"], side, r, getattr(c, "e" + r)))
                    break
            else:
                overlaps.append("%s %s side" % (run.spans[0]["street"], side))
    report["sidewalkTrims"] = trims
    report["sidewalkOverlaps"] = overlaps

    asphalt, paving, kerb, marking = Mesh(ASPHALT_TILE), Mesh(PAVING_TILE), Mesh(KERB_TILE), Mesh(4.0)
    meshes = {"Asphalt": asphalt, "Paving": paving, "Kerb": kerb, "Marking": marking}
    walk_cols = []    # collision: sidewalk cross-section strips [[kx,kz,bx,bz,top], ...]
    walk_fans = []    # collision: sidewalk triangles [[x,z,h] * 3]
    fill_tris = []    # collision: junction corner fill triangles

    # --- junction surfaces -------------------------------------------------------------------------------------
    star_fail = []
    for J in junctions:
        N = J.N
        h0 = J.height(N)
        boundary = []   # (point, height, edge kind to the next point: 'cut' | 'kerb' | 'free')
        for k, A in enumerate(J.arms):
            Qm = add(add(N, mul(A.d, A.D)), mul(A.l, -A.hw))
            Qp = add(add(N, mul(A.d, A.D)), mul(A.l, A.hw))
            hD = A.h(A.D)
            boundary.append((Qm, hD, "cut"))
            c = J.corners[k]
            B = c.B
            if c.kind == "fillet":
                kerbed = c.walks
                # along arm A's CCW edge from the cut back to the tangent point
                pts = [(Qp, hD, "kerb" if A.walks else "free")]
                if c.sTA < A.D - 1e-6:
                    pts.append((c.TA, A.h(c.sTA), "kerb" if kerbed else "free"))
                else:
                    pts[-1] = (Qp, hD, "kerb" if kerbed else "free")
                for p in c.arc[1:-1]:
                    pts.append((p, J.height(p), "kerb" if kerbed else "free"))
                if c.sTB < B.D - 1e-6:
                    pts.append((c.TB, B.h(c.sTB), "kerb" if B.walks else "free"))
                boundary.extend(pts)
            elif c.kind == "reflex":
                kind_r = "kerb" if c.walks else "free"
                if length(sub(Qp, c.rarc[0])) > 1e-3:
                    boundary.append((Qp, hD, kind_r))
                for p in c.rarc:
                    boundary.append((p, J.height(p), kind_r))
                if length(sub(c.rarc[-1], add(add(N, mul(B.d, B.D)), mul(B.l, -B.hw)))) < 1e-3:
                    boundary.pop()
            else:
                boundary.append((Qp, hD, "kerb" if c.walks else "free"))
        h0j = J.height(N)
        for r in rects:
            kind_, name_, x, z, top, w, d, yaw = r
            if abs(top - h0j) < 0.1:
                box = (x - w / 2, x + w / 2, z - d / 2, z + d / 2)
                poly = [b[0] for b in boundary]
                if any(box[0] < p[0] < box[1] and box[2] < p[1] < box[3] for p in poly) or                         any(in_poly(c, poly) for c in ((box[0], box[2]), (box[1], box[2]), (box[1], box[3]), (box[0], box[3]))):
                    boundary = subtract_rect(boundary, box, J.height)
                    J.plates = getattr(J, "plates", []) + [name_]
        # star check from the node
        ok = True
        nb = len(boundary)
        for i in range(nb):
            for j in range(nb):
                if j == i or (j + 1) % nb == i:
                    continue
                if seg_hit(N, boundary[i][0], boundary[j][0], boundary[(j + 1) % nb][0]):
                    ok = False
        if not ok:
            star_fail.append(J.key)
        J.boundary = boundary
        if CDT:
            mesh_junction_cdt(asphalt, J, boundary)
        else:
            rmax = max(length(sub(b[0], N)) for b in boundary)
            rings = max(1, int(math.ceil(rmax / RING)))
            center = asphalt.v(N[0], N[1], h0)
            ids = []
            for b in boundary:
                col = []
                for r in range(1, rings + 1):
                    f = r / rings
                    p = lerp(N, b[0], f)
                    hh = b[1] if r == rings else J.height(p)
                    col.append(asphalt.v(p[0], p[1], hh))
                ids.append(col)
            for i in range(nb):
                a, b = ids[i], ids[(i + 1) % nb]
                asphalt.up_tri(center, a[0], b[0])
                for r in range(rings - 1):
                    asphalt.up_tri(a[r], a[r + 1], b[r + 1])
                    asphalt.up_tri(a[r], b[r + 1], b[r])
        # free boundary edges get a skirt
        for i in range(nb):
            p, hp, kind = boundary[i]
            q, hq, _ = boundary[(i + 1) % nb]
            if kind == "free":
                out = unit(sub(lerp(p, q, 0.5), N))
                asphalt.side_quad(p, q, hp, hq, hp - SKIRT, hq - SKIRT, out)
        # corner fill collision: fan from the old corner over the arc, coarser than the visible arc (<= 22.5 degrees)
        for c in J.corners:
            if c.kind == "fillet":
                hP = J.height(c.P)
                step = max(1, int(round(math.radians(22.5) / ARC_STEP)))
                idx = list(range(0, len(c.arc), step))
                if idx[-1] != len(c.arc) - 1:
                    idx.append(len(c.arc) - 1)
                for j in range(len(idx) - 1):
                    p, q = c.arc[idx[j]], c.arc[idx[j + 1]]
                    fill_tris.append([[c.P[0], c.P[1], hP], [p[0], p[1], J.height(p)], [q[0], q[1], J.height(q)]])
    report["starFailures"] = star_fail

    # --- sidewalk strips, kerbs, bands -----------------------------------------------------------------------------
    def kerb_profile(points, normals, hroad, closed_start, closed_end, backs=None, name="", back_top=None):
        """Kerb stone and paving along a kerb line. points: kerb line; normals: vectors into the sidewalk (may carry a
        mitre factor); hroad: road heights at the kerb; backs: back edge points (default point + normal * WALK).
        Texture: u along the kerb line, v across (kerb: across its profile, paving: away from the kerb)."""
        n = len(points)
        if backs is None:
            backs = [add(points[i], mul(normals[i], WALK)) for i in range(n)]
        along = [0.0]
        for i in range(1, n):
            along.append(along[-1] + length(sub(points[i], points[i - 1])))
        kt, pt = kerb.tile, paving.tile
        v1 = KERB_DROP + KERB - CHAMFER
        v2 = v1 + CHAMFER * math.sqrt(2)
        v3 = v2 + KERB_W - CHAMFER
        rows = []
        for i in range(n):
            p, nn, h = points[i], normals[i], hroad[i]
            top = h + KERB
            u = along[i]
            k0 = kerb.v(p[0], p[1], h - KERB_DROP, u / kt, 0.0)
            k1 = kerb.v(p[0], p[1], top - CHAMFER, u / kt, v1 / kt)
            c2 = add(p, mul(nn, CHAMFER))
            k2 = kerb.v(c2[0], c2[1], top, u / kt, v2 / kt)
            c3 = add(p, mul(nn, KERB_W))
            k3 = kerb.v(c3[0], c3[1], top, u / kt, v3 / kt)
            bk = backs[i]
            p0 = paving.v(c3[0], c3[1], top, u / pt, 0.0)
            btop = top if back_top is None else (back_top[i] if isinstance(back_top, list) else back_top)
            p1 = paving.v(bk[0], bk[1], btop, u / pt, length(sub(bk, c3)) / pt)
            rows.append((k0, k1, k2, k3, p0, p1, p, c3, bk, top))
        UP = (0.0, 0.0, 1.0)
        for i in range(n - 1):
            a, b = rows[i], rows[i + 1]
            road = mul(unit(add(normals[i], normals[i + 1])) if length(add(normals[i], normals[i + 1])) > 1e-6 else normals[i], -1)
            kerb.facing_quad(a[0], b[0], b[1], a[1], (road[0], road[1], 0.0))
            kerb.facing_quad(a[1], b[1], b[2], a[2], (road[0], road[1], 1.0))
            kerb.facing_quad(a[2], b[2], b[3], a[3], UP)
            paving.facing_quad(a[4], b[4], b[5], a[5], UP)
            if length(sub(a[8], b[8])) > 1e-4:
                paving.side_quad(a[8], b[8], a[9], b[9], a[9] - SKIRT, b[9] - SKIRT, mul(road, -1))
        for i, closed in ((0, closed_start), (n - 1, closed_end)):
            if not closed:
                continue
            r = rows[i]
            j = 1 if i == 0 else n - 2
            out_dir = unit(sub(points[i], points[j]))
            kerb.side_quad(r[6], r[7], r[9], r[9], r[9] - KERB - KERB_DROP, r[9] - KERB - KERB_DROP, out_dir)
            paving.side_quad(r[7], r[8], r[9], r[9], r[9] - SKIRT, r[9] - SKIRT, out_dir)

    strips_done = 0
    # corner bands
    for J in junctions:
        for c in J.corners:
            if not c.walks:
                continue
            if c.kind == "fillet":
                A, B = c.A, c.B
                pts = list(c.arc)
                hs = [A.h(c.sTA)] + [J.height(p) for p in pts[1:-1]] + [B.h(c.sTB)]
                nrm = [unit(sub(c.C, p)) for p in pts]
                closed_a = not A.walks
                closed_b = not B.walks
                if c.small:
                    # nose: kerb continues straight along both arms to where the back edges meet, all paving fans
                    # to that point
                    if c.eA > c.sTA + 1e-3:
                        qa = add(add(J.N, mul(A.d, c.eA)), mul(A.l, A.hw))
                        pts.insert(0, qa); hs.insert(0, A.h(c.eA)); nrm.insert(0, A.l)
                    if c.eB > c.sTB + 1e-3:
                        qb = add(add(J.N, mul(B.d, c.eB)), mul(B.l, -B.hw))
                        pts.append(qb); hs.append(B.h(c.eB)); nrm.append(mul(B.l, -1))
                    backs = [c.corner] * len(pts)
                    ctop = (hs[0] + hs[-1]) / 2 + KERB
                    c.ctop = ctop
                    kerb_profile(pts, nrm, hs, closed_a, closed_b, backs, back_top=ctop)
                    for j in range(len(pts) - 1):
                        walk_fans.append([[pts[j][0], pts[j][1], hs[j] + KERB], [pts[j + 1][0], pts[j + 1][1], hs[j + 1] + KERB],
                                          [c.corner[0], c.corner[1], ctop]])
                else:
                    backs = band_back(c)
                    kerb_profile(pts, nrm, hs, closed_a, closed_b, backs)
                    walk_cols.append([[p[0], p[1], b[0], b[1], h + KERB] for p, b, h in zip(pts, backs, hs)])
            else:
                A, B = c.A, c.B
                Qp = add(add(J.N, mul(A.d, c.eA)), mul(A.l, A.hw))
                Qm = add(add(J.N, mul(B.d, c.eB)), mul(B.l, -B.hw))
                mid, midn = (c.rarc, c.rnorm) if c.kind == "reflex" else ([], [])
                pts, nrm = [Qp], [A.l]
                for p, nn in zip(mid, midn):
                    if length(sub(p, pts[-1])) > 1e-3:
                        pts.append(p); nrm.append(nn)
                if length(sub(Qm, pts[-1])) > 1e-3:
                    pts.append(Qm); nrm.append(mul(B.l, -1))
                else:
                    nrm[-1] = mul(B.l, -1)
                hs = [A.h(c.eA)] + [J.height(p) for p in pts[1:-1]] + [B.h(c.eB)]
                backs = []
                for i, (p, nn) in enumerate(zip(pts, nrm)):
                    # mitre at kinks: average with the neighbouring segment normals
                    f = 1.0
                    if 0 < i < len(pts) - 1 and len(mid) == 1:
                        f = 1.0 / max(dot(nn, A.l), 0.3)
                    backs.append(add(p, mul(nn, WALK * f)))
                kerb_profile(pts, nrm, hs, not A.walks, not B.walks, backs)
                walk_cols.append([[p[0], p[1], b[0], b[1], h + KERB] for p, b, h in zip(pts, backs, hs)])

    # --- road ribbons and side strips ----------------------------------------------------------------------------
    def corner_s(J, run, at_start, side):
        """Along-run distance where the sidewalk on this run side meets the junction corner."""
        for A in J.arms:
            if A.run is run and A.forward == at_start:
                k = J.arms.index(A)
                if (side == "L") == (A.ccw_side == "L"):
                    c = J.corners[k]          # CCW side: corner (k, k+1), this arm is c.A
                    s = c.eA
                else:
                    c = J.corners[k - 1]      # CW side: corner (k-1, k), this arm is c.B
                    s = c.eB
                return s, A.D, c
        raise RuntimeError("arm not found")

    def rect_at(p):
        for r in rects:
            kind, name, x, z, top, w, d, yaw = r
            if abs(p[0] - x) <= w / 2 + 0.01 and abs(p[1] - z) <= d / 2 + 0.01:
                return r
        return None

    def clip_to_rect(run, at_start, r):
        """Along distance where the centre line leaves every plate at road height (walking from the terminal),
        and the plate it leaves last."""
        steps = int(run.L / 0.02)
        last = r
        for i in range(steps + 1):
            s = i * 0.02 if at_start else run.L - i * 0.02
            p, h = run.at(s)[0], run.height(s)
            hit = None
            for q in rects:
                kind, name, x, z, top, w, d, yaw = q
                if abs(top - h) < 0.1 and abs(p[0] - x) <= w / 2 and abs(p[1] - z) <= d / 2:
                    hit = q
            if not hit:
                return s, last
            last = hit
        return None, r

    ribbon_count = 0
    bend_fills = [0]
    dead_ends = []
    clipped = []
    for run in runs:
        J0 = jmap.get(run.start)
        J1 = jmap.get(run.end)
        s0, s1 = 0.0, run.L
        end_kind = {"start": "plain", "end": "plain"}
        rect_cut = {}
        if J0:
            s0 = next(A.D for A in J0.arms if A.run is run and A.forward)
            end_kind["start"] = "junction"
        if J1:
            s1 = run.L - next(A.D for A in J1.arms if A.run is run and not A.forward)
            end_kind["end"] = "junction"
        for at_start, k in ((True, run.start), (False, run.end)):
            if nodes[k]["deg"] == 1:
                r = rect_at(nodes[k]["p"])
                if r:
                    s, r = clip_to_rect(run, at_start, r)
                    rect_cut["start" if at_start else "end"] = r
                    if at_start:
                        s0 = s
                    else:
                        s1 = s
                    end_kind["start" if at_start else "end"] = "rect"
                    clipped.append("%s %s at %.2f" % (run.spans[0]["street"], r[1], s))
                else:
                    end_kind["start" if at_start else "end"] = "dead"
                    dead_ends.append(k)
        has_ribbon = s1 - s0 >= 0.05
        if has_ribbon:
            ribbon_count += 1
            # sections
            ss = [s0] + [s for s in run.s if s0 + 1e-6 < s < s1 - 1e-6] + [s1]
            secs = []
            for s in ss:
                p, h, n, f, i = run.section(s)
                hw = run.spans[i]["width"] / 2
                secs.append((s, p, h, n, f, hw, i))
            L_ids, R_ids = [], []
            Lp, Rp = [], []
            for idx, (s, p, h, n, f, hw, i) in enumerate(secs):
                lp = add(p, mul(n, hw * f))
                rp = add(p, mul(n, -hw * f))
                if idx in (0, len(secs) - 1) and ("rect" in (end_kind["start"] if idx == 0 else end_kind["end"])):
                    r = rect_cut["start" if idx == 0 else "end"]
                    kind_, name_, x, z, top, w, d, yaw = r
                    # slide the edge points along the edges to the rectangle boundary
                    dd = run.at(s)[2]
                    for side_i, base in ((0, lp), (1, rp)):
                        best = None
                        for tt in [x - w / 2, x + w / 2]:
                            if abs(dd[0]) > 1e-6:
                                t = (tt - base[0]) / dd[0]
                                q = add(base, mul(dd, t))
                                if abs(q[1] - z) <= d / 2 + 1e-6 and (best is None or abs(t) < abs(best[0])):
                                    best = (t, q)
                        for tt in [z - d / 2, z + d / 2]:
                            if abs(dd[1]) > 1e-6:
                                t = (tt - base[1]) / dd[1]
                                q = add(base, mul(dd, t))
                                if abs(q[0] - x) <= w / 2 + 1e-6 and (best is None or abs(t) < abs(best[0])):
                                    best = (t, q)
                        if best and abs(best[0]) < 4:
                            if side_i == 0:
                                lp = best[1]
                            else:
                                rp = best[1]
                Lp.append((lp, h))
                Rp.append((rp, h))
                L_ids.append(asphalt.v(lp[0], lp[1], h))
                R_ids.append(asphalt.v(rp[0], rp[1], h))
            for j in range(len(secs) - 1):
                asphalt.up_tri(L_ids[j], R_ids[j], R_ids[j + 1])
                asphalt.up_tri(L_ids[j], R_ids[j + 1], L_ids[j + 1])
            # skirts on sides without sidewalk
            for j in range(len(secs) - 1):
                i = secs[j][6]
                if not run.spans[i]["walks"]:
                    n = secs[j][3]
                    asphalt.side_quad(Lp[j][0], Lp[j + 1][0], Lp[j][1], Lp[j + 1][1], Lp[j][1] - SKIRT, Lp[j + 1][1] - SKIRT, n)
                    asphalt.side_quad(Rp[j][0], Rp[j + 1][0], Rp[j][1], Rp[j + 1][1], Rp[j][1] - SKIRT, Rp[j + 1][1] - SKIRT, mul(n, -1))
            # dead ends: half disc matching the old end disc
            for at_start in (True, False):
                if end_kind["start" if at_start else "end"] != "dead":
                    continue
                idx = 0 if at_start else len(secs) - 1
                s, p, h, n, f, hw, i = secs[idx]
                d = run.at(s)[2]
                out = mul(d, -1) if at_start else d
                R = hw + DISC_GROW
                m = 16
                c_id = asphalt.v(p[0], p[1], h)
                prev = None
                rim = []
                for j in range(m + 1):
                    a = ang(n) - math.pi * j / m if not at_start else ang(n) + math.pi * j / m
                    q = add(p, (R * math.cos(a), R * math.sin(a)))
                    if dot(sub(q, p), out) < -1e-6:
                        a = ang(n) + math.pi * j / m if not at_start else ang(n) - math.pi * j / m
                        q = add(p, (R * math.cos(a), R * math.sin(a)))
                    rim.append(q)
                ids = [asphalt.v(q[0], q[1], h) for q in rim]
                # connect the road edges to the rim
                asphalt.up_tri(c_id, L_ids[idx], ids[0])
                asphalt.up_tri(c_id, ids[-1], R_ids[idx])
                for j in range(m):
                    asphalt.up_tri(c_id, ids[j], ids[j + 1])
                edge = [Lp[idx][0]] + rim + [Rp[idx][0]]
                for j in range(len(edge) - 1):
                    mid = lerp(edge[j], edge[j + 1], 0.5)
                    asphalt.side_quad(edge[j], edge[j + 1], h, h, h - SKIRT, h - SKIRT, unit(sub(mid, p)) if length(sub(mid, p)) > 1e-6 else out)
        # collision for the outer mitre of bends (the road slabs only overhang 0.1 m at their ends)
        for i in range(1, len(run.pts) - 1):
            if not (s0 + 1e-6 < run.s[i] < s1 - 1e-6):
                continue
            d0 = unit(sub(run.pts[i], run.pts[i - 1]))
            d1 = unit(sub(run.pts[i + 1], run.pts[i]))
            phi = math.acos(max(-1.0, min(1.0, dot(d0, d1))))
            hw = max(run.spans[i - 1]["width"], run.spans[i]["width"]) / 2
            if hw * math.tan(phi / 2) <= 0.08:
                continue
            sgn = -1 if cross(d0, d1) > 0 else 1
            p, h = run.pts[i], run.h[i]
            m, f = run.normal_at_vertex(i)
            a_ = add(p, mul(left(d0), sgn * hw))
            b_ = add(p, mul(left(d1), sgn * hw))
            mm = add(p, mul(m, sgn * hw * f))
            fill_tris.append([[p[0], p[1], h], [a_[0], a_[1], h], [mm[0], mm[1], h]])
            fill_tris.append([[p[0], p[1], h], [mm[0], mm[1], h], [b_[0], b_[1], h]])
            bend_fills[0] += 1
        # sidewalk strips per side
        for side in ("L", "R"):
            sign = 1 if side == "L" else -1
            # walk intervals along the run where spans have walks
            intervals = []
            cur = None
            for i, sp in enumerate(run.spans):
                if sp["walks"]:
                    a, b = run.s[i], run.s[i + 1]
                    if cur and abs(cur[1] - a) < 1e-6:
                        cur[1] = b
                    else:
                        cur = [a, b]
                        intervals.append(cur)
                else:
                    cur = None
            for a, b in intervals:
                closed_a, closed_b = True, True
                start_c = end_c = None
                if a < 1e-6 and J0:
                    a, _, start_c = corner_s(J0, run, True, side)
                    closed_a = False
                if b > run.L - 1e-6 and J1:
                    e1, _, end_c = corner_s(J1, run, False, side)
                    b = run.L - e1
                    closed_b = False
                if b - a < 0.05:
                    continue
                ss2 = [a] + [s for s in run.s if a + 1e-6 < s < b - 1e-6] + [b]
                pts, nrms, hs, backs = [], [], [], []
                for s in ss2:
                    p, h, n, f, i = run.section(s)
                    hw = run.spans[i]["width"] / 2
                    nn = mul(n, sign)
                    pts.append(add(p, mul(nn, hw * f)))
                    nrms.append(nn)
                    backs.append(add(p, mul(nn, (hw + WALK) * f)))
                    hs.append(h)
                # kerb nose / paving normals: use the plain (unmitred) normal scaled by the mitre for the offsets
                fixed = []
                for i, s in enumerate(ss2):
                    p, h, n, f, _ = run.section(s)
                    fixed.append(mul(n, sign * f))
                # next to a sidewalk nose the back edge starts at the nose height and ramps to the strip's own height
                btops = [h + KERB for h in hs]
                ramp_a = start_c is not None and start_c.small and hasattr(start_c, "ctop")
                ramp_b = end_c is not None and end_c.small and hasattr(end_c, "ctop")
                if ramp_a:
                    btops[0] = start_c.ctop
                if ramp_b:
                    btops[-1] = end_c.ctop
                kerb_profile(pts, fixed, hs, closed_a, closed_b, backs, back_top=btops)
                rows = [[p[0], p[1], bk[0], bk[1], h + KERB] for p, bk, h in zip(pts, backs, hs)]
                for ramp, i0, i1 in ((ramp_a, 0, 1), (ramp_b, len(pts) - 1, len(pts) - 2)):
                    if ramp and len(pts) >= 2:
                        p0, p1, b0, b1 = pts[i0], pts[i1], backs[i0], backs[i1]
                        walk_fans.append([[p0[0], p0[1], hs[i0] + KERB], [p1[0], p1[1], hs[i1] + KERB], [b1[0], b1[1], btops[i1]]])
                        walk_fans.append([[p0[0], p0[1], hs[i0] + KERB], [b1[0], b1[1], btops[i1]], [b0[0], b0[1], btops[i0]]])
                rows = rows[(1 if ramp_a else 0):(len(rows) - 1 if ramp_b else len(rows))]
                if len(rows) >= 2:
                    walk_cols.append(rows)
                strips_done += 1
    report["ribbons"] = ribbon_count
    report["bendFills"] = bend_fills[0]
    report["strips"] = strips_done
    report["deadEnds"] = dead_ends
    report["clipped"] = clipped

    # --- markings ---------------------------------------------------------------------------------------------------
    def mark_quad(run, sa, sb, offset, width):
        """A painted strip along the run between sa and sb, centred offset to the left, following the surface."""
        ss2 = [sa] + [s for s in run.s if sa + 1e-6 < s < sb - 1e-6] + [sb]
        prev = None
        for s in ss2:
            p, h, n, f, i = run.section(s)
            c = add(p, mul(n, offset * f))
            a_ = add(c, mul(n, width / 2 * f))
            b_ = add(c, mul(n, -width / 2 * f))
            ids = (marking.v(a_[0], a_[1], h + MARK), marking.v(b_[0], b_[1], h + MARK))
            if prev:
                marking.up_tri(prev[0], prev[1], ids[1])
                marking.up_tri(prev[0], ids[1], ids[0])
            prev = ids

    dashes = 0
    for run in runs:
        widths = [sp["width"] for sp in run.spans]
        if min(widths) < 6.5:
            continue
        J0, J1 = jmap.get(run.start), jmap.get(run.end)
        s0 = (next(A.D for A in J0.arms if A.run is run and A.forward) if J0 else 0.0) + 5.5
        s1 = run.L - (next(A.D for A in J1.arms if A.run is run and not A.forward) if J1 else 0.0) - 5.5
        s = s0
        while s + 3.0 <= s1:
            mark_quad(run, s, s + 3.0, 0.0, 0.12)
            dashes += 1
            s += 7.5
    zebras, waits = 0, 0
    for J in junctions:
        widest = max(A.hw for A in J.arms)
        mains = [A for A in J.arms if A.hw == widest]
        main_pair = None
        for i in range(len(mains)):
            for j in range(i + 1, len(mains)):
                if dot(mains[i].d, mains[j].d) < -0.6:
                    main_pair = (mains[i], mains[j])
        for k, A in enumerate(J.arms):
            if main_pair and A in main_pair:
                continue
            run = A.run
            # sidewalks on both corners -> zebra crossing, else a give-way line
            both = J.corners[k].walks and J.corners[k - 1].walks and A.walks
            sA = A.D + 0.6
            if both and A.run.L > A.D + 5:
                # stripes parallel to the road, 0.5 m wide with 0.5 m gaps, 3 m long
                n_st = int((2 * A.hw - 0.5) // 1.0)
                start = -(n_st - 1) * 1.0 / 2
                for i in range(n_st):
                    off = start + i * 1.0
                    a_, b_ = A.run_s(sA), A.run_s(sA + 3.0)
                    mark_quad(run, min(a_, b_), max(a_, b_), off, 0.5)
                zebras += 1
            elif A.run.L > A.D + 2:
                # give-way line on the incoming (right-hand) half: 0.5 m dashes, 0.25 m gaps, 0.3 m deep
                incoming = mul(A.d, -1)
                right = (incoming[1] * -1, incoming[0])  # right of the driving direction in x east / z south
                right = (-incoming[1], incoming[0])
                side = 1 if dot(right, A.l) > 0 else -1
                y = 0.15
                while y + 0.5 <= A.hw - 0.1:
                    off = side * (y + 0.25)
                    a_, b_ = A.run_s(sA), A.run_s(sA + 0.3)
                    # a dash is 0.5 wide across the road and 0.3 along it
                    mark_quad(run, min(a_, b_), max(a_, b_), off * (1 if A.forward else -1), 0.5)
                    y += 0.75
                waits += 1
    report["dashes"], report["zebras"], report["giveWay"] = dashes, zebras, waits

    # --- plates at road height win: no asphalt, kerb or paving on yards, lots and the square ---------------------------
    plates = []
    for r in rects:
        kind, name, x, z, top, w, d, yaw = r
        plates.append((x - w / 2, x + w / 2, z - d / 2, z + d / 2, top))
    clipped_faces = {}
    for mname, tol in (("Asphalt", 0.1), ("Marking", 0.1), ("Kerb", 0.3), ("Paving", 0.3)):
        meshes[mname], clipped_faces[mname] = clip_mesh_by_rects(meshes[mname], plates, tol)
    asphalt, paving, kerb, marking = meshes["Asphalt"], meshes["Paving"], meshes["Kerb"], meshes["Marking"]
    report["facesClippedByPlates"] = clipped_faces

    # --- checks -----------------------------------------------------------------------------------------------------
    # 1. old discs (radius = (width of the first street + 1.2) / 2) inside asphalt or sidewalk
    cover = {}
    CELL = 2.0
    for mname in ("Asphalt", "Paving", "Kerb"):
        m = meshes[mname]
        for f in m.faces:
            a, b, c = (m.verts[i] for i in f)
            ab, ac = (b[0] - a[0], b[1] - a[1]), (c[0] - a[0], c[1] - a[1])
            if abs(cross(ab, ac)) < 1e-6:
                continue
            tri = ((a[0], a[1]), (b[0], b[1]), (c[0], c[1]), max(a[2], b[2], c[2]), mname)
            for gx in range(int(math.floor(min(a[0], b[0], c[0]) / CELL)), int(math.floor(max(a[0], b[0], c[0]) / CELL)) + 1):
                for gz in range(int(math.floor(min(a[1], b[1], c[1]) / CELL)), int(math.floor(max(a[1], b[1], c[1]) / CELL)) + 1):
                    cover.setdefault((gx, gz), []).append(tri)

    def covered(p):
        for a, b, c, h, mname in cover.get((int(math.floor(p[0] / CELL)), int(math.floor(p[1] / CELL))), ()):
            d1, d2, d3 = cross(sub(b, a), sub(p, a)), cross(sub(c, b), sub(p, b)), cross(sub(a, c), sub(p, c))
            if (d1 >= -1e-9 and d2 >= -1e-9 and d3 >= -1e-9) or (d1 <= 1e-9 and d2 <= 1e-9 and d3 <= 1e-9):
                return mname
        return None

    def on_plate(p):
        for r in rects:
            kind, name, x, z, top, w, d, yaw = r
            if abs(p[0] - x) <= w / 2 and abs(p[1] - z) <= d / 2:
                return True
        return False
    res_cover = {"covered": covered}

    disc_out = []
    for J in junctions:
        poly = [b[0] for b in J.boundary]
        first = min(J.arms, key=lambda A: STREET_ORDER.index(A.street))
        R = first.hw + 0.6
        J.disc = R
        bad = []
        for i in range(144):
            a = 2 * math.pi * i / 144
            for rr in (R - 0.02, R * 0.7):
                p = add(J.N, (rr * math.cos(a), rr * math.sin(a)))
                if not covered(p) and not on_plate(p):
                    bad.append(round(math.degrees(a)))
        if bad:
            disc_out.append("%s %d/288 %s" % (J.key, len(bad), bad[:6]))
    report["discOutside"] = disc_out
    # 2. asphalt over a yard/lot/square at about the same height (z-fighting)
    zf = []
    for r in rects:
        kind, name, x, z, top, w, d, yaw = r
        cnt = 0
        for f in asphalt.faces:
            a, b, c = (asphalt.verts[i] for i in f)
            cx, cz, ch = (a[0] + b[0] + c[0]) / 3, (a[1] + b[1] + c[1]) / 3, (a[2] + b[2] + c[2]) / 3
            if abs(cx - x) < w / 2 - 0.05 and abs(cz - z) < d / 2 - 0.05 and abs(ch - top) < 0.04:
                cnt += 1
                where = (round(cx, 1), round(cz, 1), round(ch - top, 3))
        if cnt:
            zf.append("%s %d tris e.g. %s" % (name, cnt, where))
    report["asphaltOnPlates"] = zf
    # 3. sidewalk bands into buildings or walls (after shrinking)
    hits = []
    for J in junctions:
        for c in J.corners:
            if c.kind == "fillet" and corner_hits(c):
                hits.append("%s %s/%s R %.1f" % (J.key, c.A.street, c.B.street, c.R))
    report["bandObstacles"] = hits
    radii = [c.R for J in junctions for c in J.corners if c.kind == "fillet"]
    report["kerbRadius"] = [round(min(radii), 2), round(sum(radii) / len(radii), 2), round(max(radii), 2)] if radii else []
    report["corners"] = {k: sum(1 for J in junctions for c in J.corners if c.kind == k) for k in ("fillet", "straight", "reflex")}
    report["junctions"] = len(junctions)
    report["triangles"] = {k: len(m.faces) for k, m in meshes.items()}

    # 4. visible asphalt over game collision: old road pieces, junction discs and the new corner fill
    def in_tri(p, t):
        a, b, c = t
        d1, d2, d3 = cross(sub(b, a), sub(p, a)), cross(sub(c, b), sub(p, b)), cross(sub(a, c), sub(p, c))
        return (d1 >= -1e-9 and d2 >= -1e-9 and d3 >= -1e-9) or (d1 <= 1e-9 and d2 <= 1e-9 and d3 <= 1e-9)
    solid = []
    for seg, pieces in segs.items():
        w = seginfo[seg]["width"]
        for index, a, b, ta, tb, name in pieces:
            d = unit(sub(b, a)); l = left(d)
            solid.append(("box", a, b, d, l, w / 2, length(sub(b, a))))
    discs = []
    for k, n in nodes.items():
        if n["deg"] != 2:
            first = min((seginfo[s]["street"] for s, e in n["ends"]), key=STREET_ORDER.index)
            w = next(seginfo[s]["width"] for s, e in n["ends"] if seginfo[s]["street"] == first)
            discs.append((n["p"], (w + (1.2 if n["deg"] >= 3 else 0.3)) / 2))
    fills = [((t[0][0], t[0][1]), (t[1][0], t[1][1]), (t[2][0], t[2][1])) for t in fill_tris]

    def solid_at(p):
        for kind, a, b, d, l, hw, L in solid:
            r = sub(p, a)
            s, lat = dot(r, d), dot(r, l)
            if -0.11 <= s <= L + 0.11 and abs(lat) <= hw + 0.01:
                return True
        for c, r in discs:
            if length(sub(p, c)) <= r + 0.01:
                return True
        return any(in_tri(p, t) for t in fills)

    loose = []
    for f in asphalt.faces:
        a, b, c = (asphalt.verts[i] for i in f)
        n = asphalt.normal(*f)
        if n[2] <= 0.1 * (abs(n[0]) + abs(n[1]) + abs(n[2])):
            continue
        for p in ((a[0], a[1]), (b[0], b[1]), (c[0], c[1]), ((a[0] + b[0] + c[0]) / 3, (a[1] + b[1] + c[1]) / 3)):
            q = add(p, mul(sub(((a[0] + b[0] + c[0]) / 3, (a[1] + b[1] + c[1]) / 3), p), 0.02))
            if not solid_at(q) and not on_plate(q):
                loose.append((round(q[0], 1), round(q[1], 1)))
    loose = sorted(set(loose))
    clusters = []
    for p in loose:
        for cl in clusters:
            if length(sub(p, cl[0])) < 6:
                cl.append(p)
                break
        else:
            clusters.append([p])
    report["asphaltWithoutCollision"] = [len(loose)] + ["%s x%d" % (cl[0], len(cl)) for cl in clusters]

    collision = {"walkStrips": walk_cols, "walkTris": walk_fans, "fillTris": fill_tris, "kerb": KERB}
    return {"meshes": meshes, "collision": collision, "report": report, "junctions": junctions, "runs": runs}


if __name__ == "__main__":
    import sys
    res = build(Path(__file__).resolve().parent.parent)
    print(json.dumps(res["report"], indent=1))

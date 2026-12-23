"""Check the MA-04 export against the geometry measured in private place v144.

Run with Python, numpy and trimesh 4.12.2. Coordinates are GLB metres from
the floor's bottom centre, with +Z toward the yard. Touching is permitted.
"""
import json
from pathlib import Path

import numpy as np
import trimesh

ASSET = Path(__file__).resolve().parents[2] / "assets/workshop/ma04"
EPS = 0.0001


def intersects(poly, lo, hi):
    """Clip the triangle to the open interior of the test box."""
    for axis in range(3):
        for sign, bound in [(1, lo[axis]), (-1, hi[axis])]:
            clipped = []
            for a, b in zip(poly, poly[1:] + poly[:1]):
                u = sign * (a[axis] - bound) - EPS
                v = sign * (b[axis] - bound) - EPS
                if u >= 0:
                    clipped.append(a)
                if (u >= 0) != (v >= 0):
                    clipped.append(a + (b - a) * u / (u - v))
            poly = clipped
            if not poly:
                return False
    return True


def check_export(version):
    legacy = version == "West01"
    folder = ASSET if legacy else ASSET / "west02"
    scene = trimesh.load_scene(folder / "exports" / f"{version}.glb", process=False)
    manifest = json.loads((folder / "manifest.json").read_text())
    groups = {"Hall_Core", "Hall_Glass", "Roof_Shell"}
    groups |= {"Hall_Timber"} if legacy else {
        "Floor_Slab", "Frame_Portal", "Detail_Badge", "Detail_Fittings"
    }
    assert set(scene.geometry) == set(manifest) == groups
    for name, mesh in scene.geometry.items():
        spec = manifest[name]
        np.testing.assert_allclose(mesh.bounds, spec["bounds"], atol=0.001, rtol=0)
        assert len(mesh.faces) == spec["triangles"], name
        assert spec["error_m"] < 0.001, name

    triangles = scene.to_geometry().triangles
    print(len(triangles), "triangles")
    # Positive controls catch a missing wall or a reversed front/back axis.
    checks = [
        ("gate", [-2, .2, 3], [2, 4.2, 6], False),
        ("stations", [-2.6, .2, -2.1], [2.6, 1.7, 1.35], False),
        ("oversized gate", [-2.02, .2, 3], [2.02, 4.2, 6], True),
    ]
    checks += [
        ("original sign", [-4.619, 5.95, 5.31391], [5.381, 6.65, 5.35891], True),
        ("relocated sign", [-5, 5.60, 5.59], [5, 6.30, 5.635], False),
    ] if legacy else [
        ("badge lettering", [-1.33, 4.8, 6.0275], [2.79, 5.68, 6.0425], False),
        ("gate approach", [-2, .2, 6], [2, 4.2, 6.55], False),
    ]
    for name, lo, hi, expect_hit in checks:
        mask = (triangles.max(1) > np.array(lo) + EPS) & (triangles.min(1) < np.array(hi) - EPS)
        count = sum(intersects(list(t), lo, hi) for t in triangles[mask.all(1)])
        print(name, count)
        assert (count > 0) == expect_hit, name


if __name__ == "__main__":
    check_export("West01")
    check_export("West02")

"""MA-03: builds the architecture kit layer Architektur01 in Blender 5.1 and exports it.

Run inside Blender (MCP execute_blender_code or the text editor):
    p = r"<repo>/assets/architecture/tools/build_architecture.py"
    exec(compile(open(p, encoding="utf-8").read(), p, "exec"), {"__file__": p, "__name__": "__main__"})

Before: `python assets/architecture/tools/textures.py` (maps in ../textures). The geometry comes from kit.py (pure Python,
input ../buildings-studio.json).

Result:
- Collection `Architektur01`: one mesh per material and map cell, named `Architektur01__G<g><x><z>__<Material>`.
  Every building lies in exactly one cell (by its centre). The grid g is the smallest of 1..5 for which no mesh has more
  than MAX_TRIS triangles. Vertices in local city metres (Blender x = east, y = north = -z of the city, z = height),
  origin = CityGreybox origin.
- Collection `Architektur01_Preview` (not exported): walls, gables and plinths of the greybox for the renders.
- ../exports/Architektur01.glb (textures embedded), ../exports/manifest-architektur01.json.
"""
import bpy
import bmesh
import json
import math
import sys
import importlib
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
BASE = TOOLS.parent
EXPORTS = BASE / "exports"
TEX = BASE / "textures"
NAME = "Architektur01"
TILE_M = 1.0
MAX_TRIS = 12000
SHARP_DEG = 30.0

# name: (colour map, normal/roughness set, flat colour, roughness, metallic, Roblox mapping for the Studio builder)
MATERIALS = {
    # textured (SurfaceAppearance from the GLB)
    "RoofRed": ("RoofClayRed", "RoofClay", "A6563C", 0.75, 0.0, {"Textured": True, "Material": "ClayRoofTiles"}),
    "RoofDark": ("RoofClayDark", "RoofClay", "8C4634", 0.75, 0.0, {"Textured": True, "Material": "ClayRoofTiles"}),
    "RoofBrown": ("RoofClayBrown", "RoofClay", "7C5240", 0.75, 0.0, {"Textured": True, "Material": "ClayRoofTiles"}),
    "RoofOrange": ("RoofClayOrange", "RoofClay", "B0684A", 0.75, 0.0, {"Textured": True, "Material": "ClayRoofTiles"}),
    "RoofSlate": ("RoofSlate", "RoofSlate", "4A4C50", 0.8, 0.0, {"Textured": True, "Material": "Slate"}),
    "RoofMetalGrey": ("RoofMetalGrey", "RoofMetal", "4E5256", 0.5, 0.0, {"Textured": True, "Material": "Metal"}),
    "RoofMetalRed": ("RoofMetalRed", "RoofMetal", "60463C", 0.5, 0.0, {"Textured": True, "Material": "Metal"}),
    "RoofMetalGreen": ("RoofMetalGreen", "RoofMetal", "54625A", 0.5, 0.0, {"Textured": True, "Material": "Metal"}),
    "Brick": ("Brick", "Brick", "965642", 0.85, 0.0, {"Textured": True, "Material": "Brick"}),
    "Plinth": ("Plinth", "Plinth", "787470", 0.88, 0.0, {"Textured": True, "Material": "Cobblestone"}),
    "Stone": ("Stone", "Stone", "C4BEB2", 0.8, 0.0, {"Textured": True, "Material": "Limestone"}),
    "Socle": ("Socle", "Socle", "969086", 0.9, 0.0, {"Textured": True, "Material": "Concrete"}),
    # flat (MeshPart colour, no texture: painted, metallic, glass and fabric surfaces, ART contract)
    "Trim": (None, None, "F4F1EA", 0.6, 0.0, {"Color": "#F4F1EA", "Material": "SmoothPlastic"}),
    "Glass": (None, None, "3A4A58", 0.1, 0.0, {"Color": "#3A4A58", "Material": "SmoothPlastic", "Reflectance": 0.18}),
    "Skylight": (None, None, "6F8896", 0.1, 0.0, {"Color": "#6F8896", "Material": "SmoothPlastic", "Reflectance": 0.2}),
    "Steel": (None, None, "34383C", 0.45, 0.8, {"Color": "#34383C", "Material": "Metal"}),
    "Metal": (None, None, "6C7074", 0.45, 0.8, {"Color": "#6C7074", "Material": "Metal"}),
    "Gate": (None, None, "C4C6C4", 0.5, 0.6, {"Color": "#C4C6C4", "Material": "Metal"}),
    "Orange": (None, None, "D88B3D", 0.5, 0.0, {"Color": "#D88B3D", "Material": "SmoothPlastic"}),
    "WoodDark": (None, None, "78583C", 0.7, 0.0, {"Color": "#78583C", "Material": "SmoothPlastic"}),
    "Shutter1": (None, None, "788678", 0.6, 0.0, {"Color": "#788678", "Material": "SmoothPlastic"}),
    "Shutter2": (None, None, "8B6848", 0.6, 0.0, {"Color": "#8B6848", "Material": "SmoothPlastic"}),
    "Shutter3": (None, None, "5C6E80", 0.6, 0.0, {"Color": "#5C6E80", "Material": "SmoothPlastic"}),
    "Shutter4": (None, None, "92483C", 0.6, 0.0, {"Color": "#92483C", "Material": "SmoothPlastic"}),
    "Door1": (None, None, "6E4C32", 0.55, 0.0, {"Color": "#6E4C32", "Material": "SmoothPlastic"}),
    "Door2": (None, None, "54685B", 0.55, 0.0, {"Color": "#54685B", "Material": "SmoothPlastic"}),
    "Door3": (None, None, "80362E", 0.55, 0.0, {"Color": "#80362E", "Material": "SmoothPlastic"}),
    "Door4": (None, None, "3A4658", 0.55, 0.0, {"Color": "#3A4658", "Material": "SmoothPlastic"}),
    "Door5": (None, None, "96704A", 0.55, 0.0, {"Color": "#96704A", "Material": "SmoothPlastic"}),
    "AwningOrange": (None, None, "D88B3D", 0.9, 0.0, {"Color": "#D88B3D", "Material": "Fabric"}),
    "AwningGreen": (None, None, "788678", 0.9, 0.0, {"Color": "#788678", "Material": "Fabric"}),
    "AwningRed": (None, None, "963E3E", 0.9, 0.0, {"Color": "#963E3E", "Material": "Fabric"}),
    "AwningBlue": (None, None, "466078", 0.9, 0.0, {"Color": "#466078", "Material": "Fabric"}),
}


def lin(hexcode):
    c = [int(hexcode[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)


def image(path, colorspace):
    im = bpy.data.images.get(path.name)
    if im is None or Path(bpy.path.abspath(im.filepath)).resolve() != path.resolve():
        im = bpy.data.images.load(str(path), check_existing=True)
    im.reload()
    im.colorspace_settings.name = colorspace
    return im


def material(name):
    cmap, nset, hx, rough, metal, _ = MATERIALS[name]
    mname = "AR_" + name
    mat = bpy.data.materials.get(mname) or bpy.data.materials.new(mname)
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Base Color"].default_value = lin(hx)
    mat.diffuse_color = lin(hx)
    if cmap:
        def tex(fname, cs):
            node = nt.nodes.new("ShaderNodeTexImage")
            node.image = image(TEX / f"{fname}.png", cs)
            return node
        c = tex(f"{cmap}_Color", "sRGB")
        nt.links.new(c.outputs["Color"], bsdf.inputs["Base Color"])
        r = tex(f"{nset}_Roughness", "Non-Color")
        nt.links.new(r.outputs["Color"], bsdf.inputs["Roughness"])
        n = tex(f"{nset}_Normal", "Non-Color")
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(n.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def fresh_collection(name):
    col = bpy.data.collections.get(name)
    if col:
        for ob in list(col.objects):
            me = ob.data
            bpy.data.objects.remove(ob, do_unlink=True)
            if me and me.users == 0:
                bpy.data.meshes.remove(me)
    else:
        col = bpy.data.collections.new(name)
    if col.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(col)
    return col


def make_object(col, name, faces, mat, uv_scale):
    """faces: (points, uvs, building) in Blender metres. Positions are merged per mesh, UVs live per loop."""
    pos_index = {}
    verts, polys, uvs = [], [], []
    for pts, fuv, _ in faces:
        poly = []
        for p, uv in zip(pts, fuv):
            k = (round(p[0], 4), round(p[1], 4), round(p[2], 4))
            j = pos_index.get(k)
            if j is None:
                j = len(verts)
                pos_index[k] = j
                verts.append(k)
            poly.append(j)
            uvs.append((uv[0] / uv_scale, uv[1] / uv_scale))
        polys.append(poly)
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], polys)
    uv = me.uv_layers.new(name="UVMap")
    for li in range(len(me.loops)):
        uv.data[li].uv = uvs[li]
    me.validate(clean_customdata=False)
    me.materials.append(mat)
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(SHARP_DEG))
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    return ob


def tri_count(faces):
    return sum(len(f[0]) - 2 for f in faces)


def cells(faces, centres, bounds, g):
    x0, x1, y0, y1 = bounds
    out = {}
    for f in faces:
        cx, cy = centres[f[2]]
        tx = min(g - 1, int((cx - x0) / (x1 - x0) * g))
        ty = min(g - 1, int((cy - y0) / (y1 - y0) * g))
        out.setdefault((tx, ty), []).append(f)
    return out


def build():
    sys.path.insert(0, str(TOOLS))
    import kit
    importlib.reload(kit)
    res = kit.build(BASE)
    col = fresh_collection(NAME)
    mats = {k: material(k) for k in MATERIALS}
    missing = sorted(set(res["faces"]) - set(MATERIALS))
    assert not missing, f"kit uses materials without a definition: {missing}"
    cx = [c[0] for c in res["centres"].values()]
    cy = [c[1] for c in res["centres"].values()]
    bounds = (min(cx) - 0.01, max(cx) + 0.01, min(cy) - 0.01, max(cy) + 0.01)
    objects, grids = [], {}
    for mname, faces in sorted(res["faces"].items()):
        for g in (1, 2, 3, 4, 5):
            buckets = cells(faces, res["centres"], bounds, g)
            if max(tri_count(b) for b in buckets.values()) <= MAX_TRIS:
                break
        grids[mname] = g
        uv_scale = TILE_M if MATERIALS[mname][0] else 1.0
        for (tx, ty), fs in sorted(buckets.items()):
            objects.append(make_object(col, f"{NAME}__G{g}{tx}{ty}__{mname}", fs, mats[mname], uv_scale))
    return res, col, objects, bounds, grids


def check(objects):
    """Degenerate faces, duplicate faces (same vertex set) and loose vertices per object."""
    bad = {}
    for ob in objects:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        degenerate = sum(1 for f in bm.faces if f.calc_area() < 1e-7)
        seen, dup = set(), 0
        for f in bm.faces:
            key = tuple(sorted(v.index for v in f.verts))
            if key in seen:
                dup += 1
            seen.add(key)
        loose = sum(1 for v in bm.verts if not v.link_faces)
        bm.free()
        if degenerate or dup or loose:
            bad[ob.name] = {"degenerate": degenerate, "duplicate": dup, "loose": loose}
    return bad


def preview(res):
    """Greybox walls for the renders: body, gable triangles and plinth with the MA-01 wall colours."""
    import kit
    col = fresh_collection(NAME + "_Preview")
    walls = ["E8E0D1", "ECDDBE", "E2CBA0", "C6CFBC", "E4C4B2", "D0D5D6", "F0EADE", "DBD2BE"]
    wmats = {}
    for hx in walls + ["CEC8BA", "B0885E", "EEEAE2", "787470"]:
        m = bpy.data.materials.get("ARP_" + hx) or bpy.data.materials.new("ARP_" + hx)
        m.use_nodes = True
        next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = lin(hx)
        m.diffuse_color = lin(hx)
        wmats[hx] = m
    for b in res["buildings"]:
        seed = kit.ma01_hash(b["name"])
        hx = {"timber": "B0885E", "store": "EEEAE2", "workshop": "CEC8BA"}.get(b["kind"]) or kit.pick(walls, seed, 1)
        out = kit.Out()
        B = kit.building_frame(b)
        W, H, D, rise = b["W"], b["H"], b["D"], b["rise"]
        kit.box(out, B, "wall", -W / 2, W / 2, 0, H, -D / 2, D / 2)
        for sx in (-1, 1):
            x = sx * (W / 2 + kit.GABLE_PROUD)
            pts = [B.p(x, H, -D / 2), B.p(x, H, D / 2), B.p(x, H + rise, 0)]
            out.face("wall", pts, [(0, 0)] * 3, B.d(sx, 0, 0))
            for s in (-1, 1):
                q = [B.p(sx * W / 2, H, s * D / 2), B.p(x, H, s * D / 2), B.p(x, H + rise, 0), B.p(sx * W / 2, H + rise, 0)]
                out.face("wall", q, [(0, 0)] * 4, B.d(0, rise, s * D / 2))
        P = b.get("plinth")
        if P:
            kit.box(out, B, "plinth", -P["w"] / 2, P["w"] / 2, P["bottom"], P["top"], -P["d"] / 2, P["d"] / 2)
        for key, m in (("wall", wmats[hx]), ("plinth", wmats["787470"])):
            fs = out.faces.get(key, [])
            if fs:
                make_object(col, f"Preview_{b['name']}_{key}", fs, m, 1.0)
    me = bpy.data.meshes.new("Ground")
    me.from_pydata([(-200, -200, -8), (200, -200, -8), (200, 200, -8), (-200, 200, -8)], [], [(0, 1, 2, 3)])
    g = bpy.data.materials.get("ARP_Ground") or bpy.data.materials.new("ARP_Ground")
    g.use_nodes = True
    next(n for n in g.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = lin("5E7A45")
    me.materials.append(g)
    ob = bpy.data.objects.new("Ground", me)
    col.objects.link(ob)
    return col


def export(objects):
    EXPORTS.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    for ob in objects:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.export_scene.gltf(filepath=str(EXPORTS / f"{NAME}.glb"), export_format="GLB", use_selection=True,
                              use_active_scene=True, export_apply=True, export_yup=True, export_extras=False,
                              export_texcoords=True, export_normals=True, export_materials="EXPORT")
    for ob in objects:
        ob.select_set(False)


def r3(v):
    return round(v, 3)


def write_manifest(res, objects, bounds, grids, bad):
    data = {
        "generated_by": "assets/architecture/tools/build_architecture.py (kit.py)",
        "units": "metres; Blender x = city x (east), Blender y = -city z, Blender z = height above CityGreybox origin",
        "roblox_axes": "Blender (X,Y,Z) -> Roblox (X,Z,-Y) = city (x, h, z); 25/7 studs per metre applied once in Studio",
        "origin_studs": [430, 0, 450],
        "cellBounds": [r3(b) for b in bounds],
        "grids": grids,
        "materials": {k: v[5] for k, v in MATERIALS.items()},
        "textureTile_m": TILE_M,
        "meshCheck": bad,
        "objects": {},
        "report": {k: v for k, v in res["report"].items()},
    }
    total = 0
    for ob in objects:
        me = ob.data
        tris = sum(len(p.vertices) - 2 for p in me.polygons)
        total += tris
        xs = [v.co.x for v in me.vertices]
        ys = [v.co.y for v in me.vertices]
        zs = [v.co.z for v in me.vertices]
        data["objects"][ob.name] = {
            "material": ob.name.split("__")[-1], "triangles": tris, "vertices": len(me.vertices),
            "min": [r3(min(xs)), r3(min(ys)), r3(min(zs))], "max": [r3(max(xs)), r3(max(ys)), r3(max(zs))],
        }
    data["triangles"] = total
    data["meshParts"] = len(objects)
    (EXPORTS / f"manifest-{NAME.lower()}.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    return total


if __name__ == "__main__":
    res, col, objects, bounds, grids = build()
    bad = check(objects)
    preview(res)
    export(objects)
    total = write_manifest(res, objects, bounds, grids, bad)
    biggest = max(objects, key=lambda o: len(o.data.polygons))
    print(json.dumps({"objects": len(objects), "triangles": total, "grids": grids, "meshCheck": bad,
                      "glb_bytes": (EXPORTS / f"{NAME}.glb").stat().st_size,
                      "counts": res["report"]["counts"]}, indent=1))

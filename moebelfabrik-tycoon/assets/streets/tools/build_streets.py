"""MA-02b: builds the street space Strassenraum01 in Blender 5.1 and exports it.

Run inside Blender (MCP execute_blender_code or the text editor):
    p = r"<repo>/assets/streets/tools/build_streets.py"
    exec(compile(open(p, encoding="utf-8").read(), p, "exec"), {"__file__": p, "__name__": "__main__"})

Before: `python assets/streets/tools/textures.py` (maps in ../textures). The geometry comes from layout.py (pure Python,
inputs ../pieces-studio.json, ../network.json, ../sites-studio.json).

Result:
- Collection `Strassenraum01`: one mesh per 3 x 3 map tile and material, named `Strassenraum01__T<col><row>__<Material>`,
  vertices in local city metres (Blender x = east, y = north = -z of the city, z = height), origin = CityGreybox origin.
- Collection `Strassenraum01_Preview` (not exported): yards, lots, square and building blocks for the renders.
- ../exports/Strassenraum01.glb (textures embedded), ../exports/manifest-strassenraum01.json,
  ../exports/strassenraum01-collision.json (sidewalk strips and fill triangles for the Studio builder).
"""
import bpy
import json
import math
import sys
import importlib
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
BASE = TOOLS.parent
EXPORTS = BASE / "exports"
TEX = BASE / "textures"
NAME = "Strassenraum01"
TILES = 3
SHARP_DEG = 35.0

MATERIALS = {
    # name: (texture set or None, viewport/flat colour, roughness, Roblox mapping for the Studio builder)
    "Asphalt": ("Asphalt", "3F4143", 0.9, {"SurfaceAppearance": True, "Material": "Asphalt"}),
    "Paving": ("Paving", "B4AEA2", 0.85, {"SurfaceAppearance": True, "Material": "Pavement"}),
    "Kerb": ("Kerb", "A9A9A5", 0.75, {"SurfaceAppearance": True, "Material": "Concrete"}),
    "Marking": (None, "E6E6DE", 0.6, {"Color": "#E6E6DE", "Material": "SmoothPlastic"}),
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
    tset, hx, rough, _ = MATERIALS[name]
    mname = "SR_" + name
    mat = bpy.data.materials.get(mname) or bpy.data.materials.new(mname)
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Base Color"].default_value = lin(hx)
    mat.diffuse_color = lin(hx)
    if tset:
        def tex(kind, cs):
            node = nt.nodes.new("ShaderNodeTexImage")
            node.image = image(TEX / f"{tset}_{kind}.png", cs)
            return node
        c = tex("Color", "sRGB")
        nt.links.new(c.outputs["Color"], bsdf.inputs["Base Color"])
        r = tex("Roughness", "Non-Color")
        nt.links.new(r.outputs["Color"], bsdf.inputs["Roughness"])
        n = tex("Normal", "Non-Color")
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


def to_blender(x, z, h):
    return (x, -z, h)


def make_object(col, name, mesh, faces, mat):
    """faces: indices into mesh.verts (layout vertices (x, z, h, u, v)). Positions are shared, UVs live per loop."""
    pos_index = {}
    verts = []
    polys = []
    uvs = []
    for f in faces:
        poly = []
        for i in f:
            x, z, h, u, v = mesh.verts[i]
            k = (round(x, 4), round(z, 4), round(h, 4))
            j = pos_index.get(k)
            if j is None:
                j = len(verts)
                pos_index[k] = j
                verts.append(to_blender(x, z, h))
            poly.append(j)
            uvs.append((u, v))
        # layout winding is counter-clockwise in Blender's (x, -z, h) for upward faces: keep it
        polys.append(poly)
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], polys)
    uv = me.uv_layers.new(name="UVMap")
    for li, loop in enumerate(me.loops):
        uv.data[li].uv = uvs[li]
    me.validate(clean_customdata=False)
    me.materials.append(mat)
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(SHARP_DEG))
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    return ob


def build():
    sys.path.insert(0, str(TOOLS))
    import layout
    importlib.reload(layout)
    res = layout.build(BASE)
    meshes = res["meshes"]
    col = fresh_collection(NAME)
    mats = {k: material(k) for k in MATERIALS}

    # tile grid over all vertices
    xs = [v[0] for m in meshes.values() for v in m.verts]
    zs = [v[1] for m in meshes.values() for v in m.verts]
    x0, x1, z0, z1 = min(xs) - 0.01, max(xs) + 0.01, min(zs) - 0.01, max(zs) + 0.01
    objects = []
    for mname, mesh in meshes.items():
        buckets = {}
        for f in mesh.faces:
            cx = sum(mesh.verts[i][0] for i in f) / 3
            cz = sum(mesh.verts[i][1] for i in f) / 3
            tx = min(TILES - 1, int((cx - x0) / (x1 - x0) * TILES))
            tz = min(TILES - 1, int((cz - z0) / (z1 - z0) * TILES))
            buckets.setdefault((tx, tz), []).append(f)
        for (tx, tz), faces in sorted(buckets.items()):
            name = f"{NAME}__T{tx}{tz}__{mname}"
            objects.append(make_object(col, name, mesh, faces, mats[mname]))
    return res, col, objects, (x0, x1, z0, z1)


def preview(sites):
    col = fresh_collection(NAME + "_Preview")
    plate = bpy.data.materials.get("SR_PreviewPlate") or bpy.data.materials.new("SR_PreviewPlate")
    plate.diffuse_color = lin("9C968A")
    plate.use_nodes = True
    next(n for n in plate.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = lin("9C968A")
    house = bpy.data.materials.get("SR_PreviewHouse") or bpy.data.materials.new("SR_PreviewHouse")
    house.use_nodes = True
    next(n for n in house.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = lin("B9876A")

    def box(name, x, z, bottom, top, w, d, yaw, mat):
        me = bpy.data.meshes.new(name)
        hx, hz = w / 2, d / 2
        c, s = math.cos(yaw), math.sin(yaw)
        corners = []
        for lx, lz in ((-hx, -hz), (hx, -hz), (hx, hz), (-hx, hz)):
            corners.append((x + lx * c + lz * s, z - lx * s + lz * c))
        verts = [to_blender(px, pz, bottom) for px, pz in corners] + [to_blender(px, pz, top) for px, pz in corners]
        faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        me.from_pydata(verts, [], faces)
        me.materials.append(mat)
        ob = bpy.data.objects.new(name, me)
        col.objects.link(ob)
        return ob

    for kind in ("yards", "lots", "square"):
        for name, x, z, top, w, d, yaw in sites[kind]:
            box("Plate_" + name, x, z, top - 0.3, top, w, d, yaw, plate)
    for name, x, z, top, w, d, yaw in sites["buildings"]:
        box("House_" + name, x, z, top, top + 6.0, w, d, yaw, house)
    # ground far below for context
    me = bpy.data.meshes.new("Ground")
    me.from_pydata([(-200, -200, -6), (200, -200, -6), (200, 200, -6), (-200, 200, -6)], [], [(0, 1, 2, 3)])
    g = bpy.data.materials.get("SR_PreviewGround") or bpy.data.materials.new("SR_PreviewGround")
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


def write_manifest(res, objects, bounds):
    data = {
        "generated_by": "assets/streets/tools/build_streets.py (layout.py)",
        "units": "metres; Blender x = city x (east), Blender y = -city z, Blender z = height above CityGreybox origin",
        "roblox_axes": "Blender (X,Y,Z) -> Roblox (X,Z,-Y) = city (x, h, z); 25/7 studs per metre applied once in Studio",
        "origin_studs": [430, 0, 450],
        "tiles": TILES,
        "tileBounds": [r3(b) for b in bounds],
        "materials": {k: v[3] for k, v in MATERIALS.items()},
        "textureTiles_m": {"Asphalt": 4.0, "Paving": 2.0, "Kerb": 1.0},
        "objects": {},
        "report": res["report"],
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
    col = res["collision"]
    out = {
        "units": "city metres (x east, z south, h height of the top face)",
        "kerb": col["kerb"],
        "walkStrips": [[[r3(a) for a in row] for row in strip] for strip in col["walkStrips"]],
        "walkTris": [[[r3(a) for a in p] for p in t] for t in col["walkTris"]],
        "fillTris": [[[r3(a) for a in p] for p in t] for t in col["fillTris"]],
    }
    (EXPORTS / f"{NAME.lower()}-collision.json").write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    return total


if __name__ == "__main__":
    res, col, objects, bounds = build()
    sites = json.loads((BASE / "sites-studio.json").read_text())
    preview(sites)
    export(objects)
    total = write_manifest(res, objects, bounds)
    print(json.dumps({"objects": len(objects), "triangles": total, "report": {k: res["report"][k] for k in (
        "junctions", "corners", "kerbRadius", "discOutside", "asphaltOnPlates", "bandObstacles",
        "asphaltWithoutCollision", "starFailures", "facesClippedByPlates")}}, indent=1))

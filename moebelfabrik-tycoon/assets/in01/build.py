"""IN-01. Static Blender sample at frame 13, in metres."""
import bpy as b, json, struct, hashlib
from pathlib import Path
from mathutils import Vector
root=Path(__file__).parent
out=Path.home()/'RobloxUploads'/'WerkstueckIN01.glb'
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene
sc.unit_settings.system='METRIC'
sc.frame_set(13)
entries={}
def collect(src,groups):
    with b.data.libraries.load(str(root.parent/'art-study'/src),link=False) as (available,take):
        take.objects=[n for n in available.objects if any(n.startswith(prefix) for prefix,_ in groups)]
    for o in take.objects:
        if o.type!='MESH':continue
        sc.collection.objects.link(o)
    b.context.view_layer.update()
    dg=b.context.evaluated_depsgraph_get()
    for o in take.objects:
        if o.type!='MESH':continue
        prefix,offset=next((k,d) for k,d in groups if o.name.startswith(k))
        evaluated=o.evaluated_get(dg)
        verts=[evaluated.matrix_world@v.co+Vector(offset) for v in evaluated.data.vertices]
        mesh=b.data.meshes.new_from_object(evaluated,depsgraph=dg)
        name=o.name
        b.data.objects.remove(o,do_unlink=True)
        for v,p in zip(mesh.vertices,verts):v.co=p
        mesh.name=name
        obj=b.data.objects.new(name,mesh)
        sc.collection.objects.link(obj)
        record(obj,verts)
def record(o,verts):
    low=Vector(map(min,zip(*verts)))
    high=Vector(map(max,zip(*verts)))
    center=(low+high)*.5
    for v in o.data.vertices:v.co-=center
    o.location=center
    o.data.update()
    o.data.calc_loop_triangles()
    triangles=len(o.data.loop_triangles)
    assert 0<triangles<=20000,(o.name,triangles)
    mat=o.data.materials[0]
    p=mat.node_tree.nodes.get('Principled BSDF')
    images=[n.image for n in mat.node_tree.nodes if n.type=='TEX_IMAGE' and n.image]
    for img in images:assert img.packed_file and img.size[0]>0
    entries[o.name]=dict(center=list(center),size=list(high-low),triangles=triangles,
        color=list(p.inputs['Base Color'].default_value)[:3],alpha=p.inputs['Alpha'].default_value,
        textures=[i.name for i in images])
collect('05-fleet/ATV.blend',[('ATV',(-3,-.55,0))])
collect('04-stock/Stock.blend',[('Shelf0_',(-.9,0,0)),('Small_',(.37,2.67,.72)),('Large_',(-.21,2.67,1.25))])
collect('03-line/Line.blend',[('Cut0',(-.81,2,0)),('Join2',(-7.3,-4.95,0))])
# Shared ground for the isolated integration bay
b.ops.mesh.primitive_cube_add(size=1)
floor=b.context.object
floor.name=floor.data.name='Bay_Concrete'
mat=b.data.materials.new('BayConcrete')
mat.use_nodes=True
mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.38,.43,.48,1)
floor.data.materials.append(mat)
vs=[Vector((v.co.x*10,v.co.y*8,v.co.z*.2-.1)) for v in floor.data.vertices]
for v,p in zip(floor.data.vertices,vs):v.co=p
record(floor,vs)
b.context.view_layer.update()
assert len(entries)==len(sc.objects)
b.ops.export_scene.gltf(filepath=str(out),export_format='GLB',export_animations=False,export_cameras=False,export_lights=False)
data=out.read_bytes()
g=json.loads(data[20:20+struct.unpack_from('<I',data,12)[0]])
for node in g['nodes']:
    mesh=g['meshes'][node['mesh']]
    e=entries[node['name']]
    assert sum(g['accessors'][p['indices']]['count'] for p in mesh['primitives'])==3*e['triangles']
    e['mesh']=mesh['name']
assert len(g['nodes'])==len(entries)
report=dict(sha256=hashlib.sha256(data).hexdigest(),parts=entries)
(root/'manifest.json').write_text(json.dumps(report,indent=2))
print('IN01',len(entries),len(data),max(e['triangles'] for e in entries.values()),sum(e['triangles'] for e in entries.values()),report['sha256'])


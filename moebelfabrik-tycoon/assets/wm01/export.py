"""One GLB per site plus shared environment sectors. Pivots remain in world space."""
import bpy as b, json, hashlib, sys
from pathlib import Path
from collections import defaultdict
from mathutils import Vector
root=Path(__file__).parent
out=Path.home()/'RobloxUploads'
out.mkdir(exist_ok=True)
data=json.loads((root/'network.json').read_text())
packs=defaultdict(list)
sc=b.context.scene
b.context.view_layer.update()
def bounds(o):
    v=[o.matrix_world @ Vector(p) for p in o.bound_box]
    return [f(col) for f in (min,max) for col in zip(*v)]
def describe(o):
    o.data.calc_loop_triangles()
    return dict(bounds=bounds(o),triangles=len(o.data.loop_triangles),materials=[m.name for m in o.data.materials if m])
for o in sc.objects:
    if o.type!='MESH':continue
    group=o.users_collection[0].name.split('_')[0]
    if group not in data['sockets']:
        x,y=o.location.xy
        group=('N' if y>0 else 'S')+('W' if x<0 else 'E')
    packs[group].append(o)
audit={}
for name,objects in packs.items():
    b.ops.object.select_all(action='DESELECT')
    for o in objects:o.select_set(True)
    file=out/('WM01_'+name+'.glb')
    before={o.name:describe(o) for o in objects}
    b.ops.export_scene.gltf(filepath=str(file),use_selection=True,export_format='GLB',export_animations=False,export_cameras=False,export_lights=False)
    audit[name]=dict(file=file.name,sha256=hashlib.sha256(file.read_bytes()).hexdigest(),objects=before)
for name,record in audit.items():
    b.ops.wm.read_factory_settings(use_empty=True)
    b.ops.import_scene.gltf(filepath=str(out/record['file']))
    b.context.view_layer.update()
    tested={o.name:describe(o) for o in b.context.scene.objects if o.type=='MESH'}
    orig=record['objects']
    assert set(tested)==set(orig),(name,len(tested),len(orig),list(set(orig)-set(tested))[:4])
    worst=0
    for k,item in orig.items():
        dest=tested[k]
        assert item['triangles']==dest['triangles'],(k,item,dest)
        assert len(item['materials'])==len(dest['materials']),(k,item,dest)
        worst=max(worst,max(abs(a-c) for a,c in zip(item['bounds'],dest['bounds'])))
    assert worst<.001,(name,worst)
    record['maxBoundsErrorMm']=worst*1000
    print('PASS',name,len(tested),worst*1000,flush=True)
(root/'manifest.json').write_text(json.dumps(audit,indent=2))


from pathlib import Path
import bpy as b, json, struct, hashlib
from mathutils import Vector
from math import hypot
assert b.app.background
b.ops.wm.read_factory_settings(use_empty=True)
scene=b.context.scene
root=Path(__file__).parent
keys=['Bark_654E3D','Fir_284F46','Fir_366853','Fir_477E59']
x,y,z,h,_=json.loads((root.parents[1]/'wm01/network.json').read_text())['trees'][234]
assert abs(x-9.4025915824)+abs(y-363.6031591338)<.001
with b.data.libraries.load(str(root.parents[1]/'wm01/Werkstueck.blend')) as (src,dst):
    dst.objects=[n for n in src.objects if 'Flora_05_06' in n and any(n.endswith(k) for k in keys)]
    print('MATCH',dst.objects)
groups={}
for obj in dst.objects:
    scene.collection.objects.link(obj)
b.context.view_layer.update()
for obj in dst.objects:
    key=next(k for k in keys if obj.name.endswith(k))
    i=keys.index(key)
    radius=h*(.035 if not i else .247-.055*(i-1))
    v=[tuple(obj.matrix_world@a.co) for a in obj.data.vertices]
    faces=[tuple(f.vertices) for f in obj.data.polygons]
    chosen={j for j,(u,w,k) in enumerate(v) if hypot(x-u,y-w)<radius+.0001}
    print(key,len(v),len(chosen),v[0])
    assert len(chosen)==(14 if i else 12)
    assert all(not chosen.intersection(f) or chosen.issuperset(f) for f in faces)
    assert abs(sum(v[j][0] for j in chosen)/len(chosen)-x)<.0001
    assert abs(sum(v[j][1] for j in chosen)/len(chosen)-y)<.0001
    for j in chosen:
        u,w,k=v[j]
        v[j]=(u,w-1.5,k)
    groups[key]=(v,faces)
assert len(groups)==4
b.ops.wm.read_factory_settings(use_empty=True)
scene=b.context.scene
buttons=(root.parent/'buttons/build.py').read_text()
exec(buttons[buttons.index('def color('):buttons.index('assert set(')].replace('assert -50<=low[0]<high[0]<=50 and -45<=low[1]<high[1]<=45','assert low[1]>200'))
exec(buttons[buttons.index('assert len(report)<100'):buttons.index('camera=b.data')].replace('WM02_Buttons','WM02_Fir'))
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(root/'Fir.blend'))
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=str(path))
assert len(b.data.objects)==len(report)
for o in b.data.objects:
    r=report[o.name]
    assert (Vector(r['size'])-o.dimensions).length<.0001
    assert (Vector(r['center'])-o.location).length<.0001
print('VERIFIED',len(report))


"""F5: the street props without the 40 empty name plates. The new direction signs stand at the same posts.
blender -b --factory-startup -t 2 --python-exit-code 1 -P street.py    (after build.py)"""
import bpy,json,hashlib
from pathlib import Path
here=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(here.parent/'street/OP_Street.blend'))
# F1 has replaced some of these parts, its version counts.
with bpy.data.libraries.load(str(here.parent/'f1-fixes/F1_Fixes.blend')) as (a,b): b.objects=[n for n in a.objects if n.startswith('OPS_') and n.endswith(('_Set_2C6FB8','_Set_F5F1E6'))]; names=list(b.objects)
for n,o in zip(names,b.objects):
    bpy.data.objects[n].name=n+'_f0'; o.name=n; bpy.context.scene.collection.objects.link(o); print('F1',n)
bpy.context.view_layer.update()
posts=json.loads((here/'manifest.json').read_text())['posts']; info={}; keep=[]; gone=0
for o in list(bpy.data.objects):
    if o.type!='MESH' or not o.name.endswith(('_Set_2C6FB8','_Set_F5F1E6')): continue
    me=o.data; w=[o.matrix_world@v.co for v in me.vertices]; par=list(range(len(w)))
    def root(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    for p in me.polygons:
        for v in p.vertices[1:]: par[root(v)]=root(p.vertices[0])
    parts={}
    for i in range(len(w)): parts.setdefault(root(i),[]).append(i)
    drop=set()
    for ids in parts.values():
        lo,hi=min(w[i].z for i in ids),max(w[i].z for i in ids)
        for s in posts:
            if len(ids)==8 and 2.2<lo-s['z']<2.55 and .15<hi-lo<.3 and any(abs(w[i].x-s['p'][0])<.35 and abs(w[i].y-s['p'][1])<.35 for i in ids): drop|=set(ids); gone+=1; break
    if not drop: continue
    left=[i for i in range(len(w)) if i not in drop]; new={i:n for n,i in enumerate(left)}
    old=[[min(v[k] for v in w),max(v[k] for v in w)] for k in range(3)]; was=dict(center=[round((a+b)/2,5) for a,b in old],size=[round(b-a,5) for a,b in old])
    if not left: info[o.name]=dict(old=was); continue   # nothing but plates: the part goes
    now=[[min(w[i][k] for i in left),max(w[i][k] for i in left)] for k in range(3)]
    mid=[(a+b)/2 for a,b in now]
    m2=bpy.data.meshes.new(o.name+'x'); m2.from_pydata([[w[i][k]-mid[k] for k in range(3)] for i in left],[],[[new[v] for v in p.vertices] for p in me.polygons if p.vertices[0] in new])
    m2.materials.append(me.materials[0]); m2.validate(); m2.calc_loop_triangles()
    name=o.name; o.name=name+'_old'; q=bpy.data.objects.new(name,m2); q.location=mid; keep.append(q)
    info[name]=dict(old=was,center=[round(v,5) for v in mid],size=[round(b-a,5) for a,b in now],triangles=len(m2.loop_triangles))
assert gone==80,gone
for o in list(bpy.data.objects):
    if o not in keep: bpy.data.objects.remove(o)
for o in keep: bpy.context.scene.collection.objects.link(o)
f=Path.home()/'RobloxUploads/F5_Street.glb'; bpy.ops.export_scene.gltf(filepath=str(f),export_format='GLB',export_animations=False)
(here/'street.json').write_text(json.dumps(dict(asset='F5_Street',sha256=hashlib.sha256(f.read_bytes()).hexdigest(),objects=info),indent=1))
print('OK',len(info),gone)

"""Standalone vehicle file, no render ground."""
import bpy as b, json
from pathlib import Path
from mathutils.kdtree import KDTree
root=Path(__file__).parent
sc=b.context.scene
objects=set(sc.objects)
def vertices(o):return [o.matrix_world@v.co for v in o.data.vertices]
for o in objects:o.select_set(o.type=='MESH' and o.name.startswith('ATV'))
ref={o.name:vertices(o) for o in objects if o.select_get()}
assert len(ref)==34
path=str(root/'ATV.glb')
b.ops.export_scene.gltf(filepath=path,use_selection=True,export_format='GLB',export_animations=False)
b.ops.import_scene.gltf(filepath=path)
new=set(sc.objects)-objects
actual={o.name.removesuffix('.001'):vertices(o) for o in new}
assert ref.keys()==actual.keys()
def dist(a,c):
    tree=KDTree(len(a))
    for j,p in enumerate(a):tree.insert(p,j)
    tree.balance()
    return max(tree.find(v)[2] for v in c)
err=max(max(dist(v,actual[k]),dist(actual[k],v)) for k,v in ref.items())
assert err<.001
dims=[max(v[i] for vs in ref.values() for v in vs)-min(v[i] for vs in ref.values() for v in vs) for i in range(3)]
assert all(x<=limit+.001 for x,limit in zip(dims,[1.10,2,1.2]))
report=root/'ATV.json'
data=json.loads(report.read_text())
for key in ['sizes','origins']:data[key].pop('Ground',None)
data['stats']=dict(max_mm=err*1000,meshes=len(new),triangles=sum(len(o.data.polygons) for o in new))
data['vehicle_m']=dims
report.write_text(json.dumps(data,indent=2))
print(data['stats'],dims)


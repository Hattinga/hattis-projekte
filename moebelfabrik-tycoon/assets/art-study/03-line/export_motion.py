"""Export a single synchronized clip and compare the imported geometry at key poses."""
import bpy as b, json, struct, os
from pathlib import Path
from mathutils.kdtree import KDTree
root=Path(__file__).parent
sc=b.context.scene
names=('Cut2','Sand2','Join2','Coat2','Wrap2')
original=[o for o in sc.objects if o.type=='MESH' and o.name.startswith(names)]
for o in sc.objects:o.select_set(o in original)
# Unsigned morph weights keep the return stroke on importers that clamp to [0,1].
for ob in original:
    if 'Flex' not in ob.name:continue
    keys=ob.data.shape_keys
    travel=keys.key_blocks['Travel']
    samples=[]
    for f in range(1,50):
        sc.frame_set(f)
        samples.append(travel.value)
    keys.animation_data_clear()
    travel.slider_min=0
    reverse=ob.shape_key_add(name='Return',from_mix=False)
    for v,a,d in zip(reverse.data,keys.key_blocks[0].data,travel.data):
        v.co=2*a.co-d.co
    for f,val in enumerate(samples,1):
        for key,weight in [(travel,max(0,val)),(reverse,max(0,-val))]:
            key.value=weight
            key.keyframe_insert(data_path='value',frame=f)
sc.frame_end=49
sc.frame_set(13)
path=root/'Motion.glb'
b.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,
    export_animations=True,export_animation_mode='SCENE',export_frame_range=True,
    export_force_sampling=True,export_morph=True,export_current_frame=True)
data=path.read_bytes()
n=struct.unpack_from('<I',data,12)[0]
model=json.loads(data[20:20+n])
binary=bytearray(data[n+20:])
clip=dict(name='Production',channels=[],samplers=[])
seen=set()
timelines=set()
for action in model['animations']:
    offset=len(clip['samplers'])
    for channel in action['channels']:
        target=channel['target']
        key=(target['node'],target['path'])
        assert key not in seen
        seen.add(key)
        channel['sampler']+=offset
        clip['channels'].append(channel)
    for sampler in action['samplers']:
        clip['samplers'].append(sampler)
        timelines.add(sampler['input'])
for index in timelines:
    acc=model['accessors'][index]
    offset=8+model['bufferViews'][acc['bufferView']].get('byteOffset',0)+acc.get('byteOffset',0)
    assert acc['count']==49 and acc['componentType']==5126
    struct.pack_into('<49f',binary,offset,*[f/24 for f in range(49)])
    acc.update(min=[0],max=[2])
model['animations']=[clip]
payload=json.dumps(model,separators=(',',':')).encode()
payload+=b' '*(-len(payload)%4)
path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,20+len(payload)+len(binary),len(payload),b'JSON')+payload+binary)

def sample(objects):
    dg=b.context.evaluated_depsgraph_get()
    out={}
    for o in objects:
        obj=o.evaluated_get(dg)
        out[o.name]=[obj.matrix_world@v.co for v in obj.data.vertices]
    return out
def gap(a,c):
    tree=KDTree(len(a))
    for j,p in enumerate(a):tree.insert(p,j)
    tree.balance()
    return max(tree.find(v)[2] for v in c)
frames=[0,6,12,24,36,48]
source={}
for f in frames:
    sc.frame_set(f+1)
    source[f]=sample(original)
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene
sc.render.fps=24
b.ops.import_scene.gltf(filepath=str(path))
items=[o for o in sc.objects if o.type=='MESH']
worst=0
for f in frames:
    sc.frame_set(f)
    actual=sample(items)
    assert actual.keys()==source[f].keys()
    for key,v in actual.items():
        w=source[f][key]
        delta=max(gap(v,w),gap(w,v))
        if delta>.001:print('DIFF',f,key,delta)
        worst=max(worst,delta)
print('clip result',worst,flush=True)
assert worst<=.001
stats=dict(max_mm=worst*1000,meshes=len(items),triangles=sum(len(o.data.polygons) for o in items))
(root/'Motion.json').write_text(json.dumps(dict(stats=stats,frames=frames,channels=len(seen)),indent=2))


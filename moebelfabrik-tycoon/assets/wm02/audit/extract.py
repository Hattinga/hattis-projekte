"""Read-only background Blender audit of static world-space triangulation."""
import bpy as b, numpy as np, tempfile,sys
from pathlib import Path
assert b.app.background
assets=Path(__file__).resolve().parents[2]
tmp=Path(tempfile.gettempdir())/'WM02F'
tmp.mkdir(exist_ok=True)
def extract(p):
    rel=p.relative_to(assets).as_posix() if p.is_relative_to(assets) else 'RobloxUploads/'+p.name
    if p.suffix=='.blend':
        b.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
    else:
        b.ops.wm.read_factory_settings(use_empty=True)
        b.ops.import_scene.gltf(filepath=str(p))
    dg=b.context.evaluated_depsgraph_get()
    names=[];tri=[];owner=[]
    for src in b.context.scene.objects:
        if src.type!='MESH':continue
        obj=src.evaluated_get(dg)
        me=obj.data
        coords=np.empty(len(me.vertices)*3,np.float32)
        me.vertices.foreach_get('co',coords)
        coords=coords.reshape(-1,3)
        mat=np.asarray(obj.matrix_world)
        world=coords@mat[:3,:3].T+mat[:3,3]
        ix=np.empty(len(me.loop_triangles)*3,np.int32)
        me.loop_triangles.foreach_get('vertices',ix)
        ix=ix.reshape(-1,3)
        if not len(ix):continue
        tri.append(world[ix])
        owner.append(np.full(len(ix),len(names),np.int32))
        names.append(src.name)
    if not names:
        print('EMPTY',rel);return
    file=tmp/(rel.replace('/','--')+'.npz')
    np.savez(file,tri=np.concatenate(tri),owner=np.concatenate(owner),names=np.asarray(names),src=rel)
    print('EXTRACT',rel,len(names),flush=True)
files=sorted(assets.rglob('*.blend'),key=lambda p:(0 if 'wm02' in p.parts else 1 if 'wm01' in p.parts else 2,str(p)))
files.insert(3,Path.home()/'RobloxUploads/WerkstueckIN01.glb')
if '--' in sys.argv:files=[Path(arg) for arg in sys.argv[sys.argv.index('--')+1:]]
for f in files:
    try:extract(f)
    except Exception as e: print('ERROR',f,str(e),flush=True)


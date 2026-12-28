"""Shared by render.py and verify.py: loads Lift.glb, the old lift, pallet and goods (read only from the neighbours' .blend files)."""
import sys; sys.dont_write_bytecode=True
import bpy, json, math
from pathlib import Path
from mathutils import Vector as V, Matrix as M
ME=Path(__file__).resolve().parent; OP=ME.parent.parent; sys.path.append(str(OP/'vehicles'))
from scene import mat, boxes, COLS
import scene
rd=lambda p: json.loads(p.read_text(encoding='utf8')); MAN=rd(ME/'manifest.json'); OLD=rd(OP/'r2vehicles/manifest-lift.json')
G4=rd(OP/'truck/manifest-goods4.json'); G5=rd(OP/'r2vehicles/manifest-goods5.json')
def paint(o,e): o.data.materials.clear(); o.data.materials.append(mat('%02X%02X%02X'%tuple(e['color'])+e['material'],e['color'],e['transparency'],e['material']))
def load(man,path):
    if path.suffix=='.glb': before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(path)); r=[o for o in bpy.data.objects if o not in before and o.type=='MESH']
    else:
        with bpy.data.libraries.load(str(path)) as (a,b): b.objects=[n for n in a.objects if n in man['objects']]
        r=[o for o in b.objects if o]; [bpy.context.scene.collection.objects.link(o) for o in r]
    bpy.context.view_layer.update(); return r
def lift(X,h=0,old=False,inner=True):
    m=OLD if old else MAN; r=load(m,OP/'r2vehicles/Lift.blend' if old else ME/'Lift.glb')
    for o in r:
        n=o.name.split('.')[0]; dz=h if n.startswith('LiftFork_') else h/2 if n.startswith('LiftMast_') and inner else 0
        o.matrix_world=X@M.Translation((0,0,dz))@o.matrix_world; paint(o,m['objects'][n])
    return r
def cell(man,path,k,X):
    r=[]; org=V(man['cells'][k]['origin']); src={**man,'objects':{n:e for n,e in man['objects'].items() if n.rsplit('_',1)[0]==k}}
    for o in load(src,path): paint(o,src['objects'][o.name.split('.')[0]]); o.matrix_world=X@M.Translation(-org)@o.matrix_world; r.append(o)
    return r
def pallet(X): return cell(G4,OP/'truck/Goods4.blend','Pallet',X)
def loaded(X,h,full=True):
    "Pallet on the fork: it lies on it at lift + contact.long above its own floor"
    q=X@M.Translation((0,MAN['fork']['load'][1],h+MAN['fork']['top']-MAN['fork']['contact']['long']+.0005)); r=pallet(q)
    if full:
        for l in range(2):
            for sx in(-.3,.3):
                for sy in(-.2,.2): r+=cell(G5,OP/'r2vehicles/Goods5.blend','ClosetCarton',q@M.Translation((sx,sy,.148+l*.43))@M.Scale(.70,4))
    return r
def person(X,seat=None):
    for c,d,k in boxes(seat):
        bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.matrix_world=X@M.Translation(c)@M.Diagonal((*d,1)); o.data.materials.append(mat(k,COLS[k]))

"""Shared test content: figure, goods and imports. All pieces are placed from the manifests."""
import bpy, json, math
from pathlib import Path
from mathutils import Vector as V, Matrix as M
here=Path(__file__).resolve().parent; UP=Path.home()/'RobloxUploads'
man=lambda n: json.loads((here/f'manifest-{n.lower()}.json').read_text(encoding='utf8'))
GOODS=dict(Large=('OP_Goods',(-2.63,2,1.334-.084)),Small=('OP_Goods',(-2.63,2,.804-.084)),Stool=('OP_Goods',(-.35,2,0)),Carton=('OP_Goods',(1.25,2,0)),StoolPaint=('OP_Goods2',(-.9,2,0)))
def lin(c): return [x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in [q/255 for q in c]]
mats={}
def mat(n,c,t=0,kind='',r=.55):
    if n in mats: return mats[n]
    m=mats[n]=bpy.data.materials.new(n); m.use_nodes=True; p=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=(*lin(c),1); p.inputs['Roughness'].default_value=.1 if t else r; p.inputs['Alpha'].default_value=1-t; p.inputs['Metallic'].default_value=.5 if kind=='Metal' else 0
    if t:    # the game hides back faces, so a pane counts once
        g=m.node_tree.nodes.new('ShaderNodeNewGeometry'); q=m.node_tree.nodes.new('ShaderNodeMath'); q.operation='MULTIPLY_ADD'; q.inputs[1].default_value=t-1; q.inputs[2].default_value=1-t
        m.node_tree.links.new(g.outputs['Backfacing'],q.inputs[0]); m.node_tree.links.new(q.outputs[0],p.inputs['Alpha']); p.inputs['Specular IOR Level'].default_value=.2
    if kind=='Neon': p.inputs['Emission Color'].default_value=(*lin(c),1); p.inputs['Emission Strength'].default_value=.5
    return m
def glb(f,X=M.Identity(4),objs=None,keep=lambda n:True,off=V((0,0,0))):
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(UP/f'{f}.glb')); bpy.context.view_layer.update(); out=[]
    for o in set(bpy.data.objects)-before:
        if o.type!='MESH' or not keep(o.name): bpy.data.objects.remove(o); continue
        o.matrix_world=X@M.Translation(-off)@o.matrix_world; out.append(o)
        if objs: e=objs[o.name.split('.')[0]]; o.data.materials.clear(); o.data.materials.append(mat(o.name.split('.')[0].split('_')[-1]+('G' if e['transparency'] else ''),e['color'],e['transparency'],e['material']))
    return out
cache={}
def goods(kind,X):
    if kind not in cache:
        f,o=GOODS[kind]; cache[kind]=glb(f,keep=lambda n:n.split('.')[0].rsplit('_',1)[0]==kind,off=V(o))
        bpy.context.view_layer.update()
        for q in cache[kind]: q.data=q.data.copy(); q.data.transform(q.matrix_world); q.matrix_world=M.Identity(4); q.hide_render=True
    r=[]
    for q in cache[kind]: n=q.copy(); n.hide_render=False; bpy.context.scene.collection.objects.link(n); n.matrix_world=X; r.append(n)
    return r
def spot(e,X=M.Identity(4)): return X@M.Translation(e['point'])@M.Rotation(math.radians(e['yaw']),4,'Z')
def boxes(seat=None):
    "Block figure 1.5 m: list of (centre, size, colour key). Seated: seat point is the seat surface under the hip, facing -Y."
    if seat:
        x,y,z=seat; o=[((0,0,.33),(.56,.27,.56),'sh'),((0,0,.785),(.32,.32,.33),'sk')]
        for s in(-1,1): o+=[((s*.14,-.20,.085),(.26,.50,.17),'tr'),((s*.14,-.40,-.09),(.24,.17,.30),'tr'),((s*.42,-.12,.45),(.27,.30,.27),'sh'),((s*.36,-.34,.40),(.20,.30,.18),'sk')]
        return [(V(c)+V((x,y,z)),d,k) for c,d,k in o]
    o=[((0,0,.84),(.56,.28,.56),'sh'),((0,0,1.31),(.33,.33,.34),'sk')]
    for s in(-1,1): o+=[((s*.14,0,.28),(.27,.27,.56),'tr'),((s*.42,0,.84),(.27,.27,.56),'sk')]
    return [(V(c),d,k) for c,d,k in o]
COLS=dict(sk=(245,205,48),sh=(235,110,50),tr=(40,52,70))
def person(X,seat=None):
    for c,d,k in boxes(seat):
        bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.matrix_world=X@M.Translation(c)@M.Diagonal((*d,1)); o.data.materials.append(mat(k,COLS[k]))

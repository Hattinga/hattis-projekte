"""Shared by render.py and verify.py: import, game-like materials (back faces hidden), figure, cartons, doors."""
import sys; sys.dont_write_bytecode=True
import bpy, json, math
from pathlib import Path
from mathutils import Vector as V, Matrix as M
here=Path(__file__).resolve().parent; old=here.parents[1]/'vehicles'; stock=here.parents[1]/'stations/Goods.blend'
man=json.loads((here/'manifest.json').read_text(encoding='utf8')); mats={}
lin=lambda c:[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in(q/255 for q in c)]
def mat(c,t=0,kind='',r=.55):
    key=(tuple(c),t,kind)
    if key in mats: return mats[key]
    m=mats[key]=bpy.data.materials.new('m'); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links
    p=next(x for x in N if x.type=='BSDF_PRINCIPLED'); out=next(x for x in N if x.type=='OUTPUT_MATERIAL')
    p.inputs['Base Color'].default_value=(*lin(c),1); p.inputs['Roughness'].default_value=.12 if t else r; p.inputs['Metallic'].default_value=.4 if kind=='Metal' else 0; p.inputs['Alpha'].default_value=1-t
    if kind=='Neon': p.inputs['Emission Color'].default_value=(*lin(c),1); p.inputs['Emission Strength'].default_value=.5
    g=N.new('ShaderNodeNewGeometry'); x=N.new('ShaderNodeMixShader'); tr=N.new('ShaderNodeBsdfTransparent')   # Roblox hides back faces
    L.new(g.outputs['Backfacing'],x.inputs[0]); L.new(p.outputs[0],x.inputs[1]); L.new(tr.outputs[0],x.inputs[2]); L.new(x.outputs[0],out.inputs[0]); return m
def fresh(): bpy.ops.wm.read_factory_settings(use_empty=True); mats.clear(); return bpy.context.scene
def swing(side,deg):
    h=man['doors'][side]['hinge']; s=1 if man['doors'][side]['open']>0 else -1; p=V(h['point'])
    return M.Translation(p)@M.Rotation(math.radians(s*deg),4,V(h['axis']))@M.Translation(-p)
def van(X=M.Identity(4),opened=0,steer=0,paint=True):
    a=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(here/'Van.glb')); bpy.context.view_layer.update(); obs=[o for o in set(bpy.data.objects)-a if o.type=='MESH']
    for o in obs:
        n=o.name.split('.')[0]; e=man['objects'][n]; Y=o.matrix_world.copy()
        if n.startswith('VanDoor'): Y=swing(n[7],opened)@Y
        if steer and 'Front_' in n: Y=Y@M.Rotation(math.radians(steer),4,'Z')
        o.matrix_world=X@Y
        if paint: o.data.materials.clear(); o.data.materials.append(mat(e['color'],e['transparency'],e['material']))
    bpy.context.view_layer.update(); return obs
def carton(X=M.Identity(4)):
    with bpy.data.libraries.load(str(stock)) as(src,dst): dst.objects=[n for n in src.objects if n.startswith('Carton')]
    r=[]
    for o in dst.objects:
        bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); o.matrix_world=X@M.Translation((-1.25,-2,0))@o.matrix_world
        c=[int(o.name.split('.')[0].split('_')[-1][i:i+2],16) for i in(0,2,4)] if len(o.name.split('.')[0].split('_')[-1])==6 else (208,162,115)
        o.data.materials.clear(); o.data.materials.append(mat(c)); r.append(o)
    bpy.context.view_layer.update(); return r
def spot(e,X=M.Identity(4)): return X@M.Translation(e['point'])@M.Rotation(math.radians(e['yaw']),4,'Z')
def boxes(seat=None):
    "Block figure 1.5 m: (centre, size, colour key). Seated: the seat point is the seat surface under the hip, facing -Y."
    if seat:
        o=[((0,0,.33),(.56,.27,.56),'sh'),((0,0,.785),(.32,.32,.33),'sk')]
        for s in(-1,1): o+=[((s*.14,-.20,.085),(.26,.50,.17),'tr'),((s*.14,-.40,-.09),(.24,.17,.30),'tr'),((s*.42,-.12,.45),(.27,.30,.27),'sh'),((s*.36,-.34,.40),(.20,.30,.18),'sk')]
        return [(V(c)+V(seat),d,k) for c,d,k in o]
    o=[((0,0,.84),(.56,.28,.56),'sh'),((0,0,1.31),(.33,.33,.34),'sk')]
    for s in(-1,1): o+=[((s*.14,0,.28),(.27,.27,.56),'tr'),((s*.42,0,.84),(.27,.27,.56),'sk')]
    return [(V(c),d,k) for c,d,k in o]
def person(X=M.Identity(4),seat=None):
    for c,d,k in boxes(seat):
        bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.matrix_world=X@M.Translation(c)@M.Diagonal((*d,1)); o.data.materials.append(mat(dict(sk=(245,205,48),sh=(235,110,50),tr=(40,52,70))[k]))

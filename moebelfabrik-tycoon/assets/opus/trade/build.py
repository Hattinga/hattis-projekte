"""OP_Market / OP_Dealer. blender -b --factory-startup -t 2 --python-exit-code 1 -P build.py [-- check|views [names]]"""
import bpy, sys, json, hashlib
from pathlib import Path
from math import *
root=Path(__file__).parent; sys.path.insert(0,str(root)); sys.dont_write_bytecode=True
import mesh, site_plan as S
from mathutils import Vector as V
P=root.parents[1]; OUT=Path.home()/'RobloxUploads'
MAT={'Glass':'Glass'}; NEON='C1B89E'
def rgb(h): return [int(h[i:i+2],16) for i in(0,2,4)]
def material(h,glass):
    k=('Glass' if glass else '')+h; m=bpy.data.materials.get(k)
    if m: return m
    m=bpy.data.materials.new(k); m.use_nodes=True; p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    c=[((v/255+.055)/1.055)**2.4 if v>10 else v/255/12.92 for v in rgb(h)]+[1]; m.diffuse_color=c
    p.inputs['Base Color'].default_value=c; p.inputs['Roughness'].default_value=.08 if glass else .3 if h==S.WINDOW else .62
    if glass: p.inputs['Alpha'].default_value=.22; m.surface_render_method='BLENDED'
    if h==NEON: p.inputs['Emission Color'].default_value=c; p.inputs['Emission Strength'].default_value=3
    return m
def kind_of(name):
    g,c=name.split('_')
    if g.endswith('Glass'): return 'Glass'
    if c==NEON: return 'Neon'
    if g.endswith('Yard') and c in('ABAAA1','9B9D96','4C555D','565F66','636C72'): return 'Concrete'
    if c in(S.ZINC,) and not g.endswith('Yard'): return 'Metal'
    return 'SmoothPlastic'
def build(kind):
    S.site(kind); col=bpy.data.collections.new('OP_'+kind); bpy.context.scene.collection.children.link(col); info={}
    for key,(vs,fs) in sorted(mesh.batches.items()):
        name=kind+key; lo=V([min(v[i] for v in vs) for i in range(3)]); hi=V([max(v[i] for v in vs) for i in range(3)]); mid=(lo+hi)/2
        me=bpy.data.meshes.new(name); me.from_pydata([V(v)-mid for v in vs],[],fs); me.validate(); me.materials.append(material(key.split('_')[1],key.startswith('Glass'))); me.calc_loop_triangles()
        o=bpy.data.objects.new(name,me); o.location=mid; col.objects.link(o); m=kind_of(name)
        t=len(me.loop_triangles); assert 0<t<=10000,(name,t)
        info[name]=dict(center=[round(v,5) for v in mid],size=[round(v,5) for v in hi-lo],color=rgb(key.split('_')[1]),transparency=.75 if m=='Glass' else 0,material=m,triangles=t)
    n=sum(i['triangles'] for i in info.values()); print('BUILD',kind,'Meshes',len(info),'Dreiecke',n,'Quader',len(mesh.hulls))
    print(sorted(((i['triangles'],k) for k,i in info.items()),reverse=True)[:9]); assert len(info)<=70 and n<=45000
    return col,info,list(mesh.hulls),list(mesh.lamps)
def replaces(kind):
    a=json.loads((P/'wm01/manifest.json').read_text())[kind]['objects']; r=list(a)
    if kind=='Market':
        r+=list(json.loads((P/'wm02/shop/manifest.json').read_text())['objects']); r+=[k for k in json.loads((P/'wm02/finish/manifest.json').read_text())['objects'] if k.startswith('Shop')]
    return r
def export(kind,col,info,hulls,lamps):
    for o in bpy.data.objects: o.select_set(o.name in col.objects)
    path=OUT/f'OP_{kind}.glb'; bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,export_animations=False)
    json.dump(dict(asset='OP_'+kind,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),frame='plot',objects=info,collision=hulls,replaces=replaces(kind),lights=lamps),open(root/f'manifest-{kind}.json','w'),indent=1)
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.preferences.filepaths.save_version=0
    done={k:build(k) for k in('Market','Dealer')}
    for k,d in done.items(): export(k,*d)
    for k in done: # one library per site
        sc=bpy.data.scenes.new('OP_'+k); sc.collection.children.link(done[k][0]); bpy.data.libraries.write(str(root/f'OP_{k}.blend'),{sc},compress=True)

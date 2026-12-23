"""F1_Life (world) and F1_LifePlot (one yard, used six times).
blender -b --factory-startup -t 2 --python-exit-code 1 -P build.py"""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).parent))
import hashlib
from things import *
import yards,parks,plot
OUT=Path.home()/'RobloxUploads'; OUT.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.preferences.filepaths.save_version=0
rgb=lambda h:[int(h[i:i+2],16) for i in(0,2,4)]
def material(h):
    m=bpy.data.materials.get(h)
    if m: return m
    m=bpy.data.materials.new(h); m.use_nodes=True; m.use_backface_culling=True; p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    c=[((v/255+.055)/1.055)**2.4 if v>10 else v/255/12.92 for v in rgb(h)]+[1]; m.diffuse_color=c; p.inputs['Base Color'].default_value=c; p.inputs['Roughness'].default_value=.7; return m
def seen(vs,f,h):
    "Undersides close to the ground are never seen."
    q=[V(vs[i]) for i in f]; n=(q[1]-q[0]).cross(q[2]-q[0]); m=sum(q,V((0,0,0)))/len(q)
    return n.length<1e-9 or n.normalized().z>-.99 or m.z-h(m.x,m.y)>.95
def finish(asset,frame,extra):
    h=gz if frame=='world' else lambda x,y:0
    for vs,fs in mesh.batches.values(): fs[:]=[f for f in fs if seen(vs,f,h)]
    col=bpy.data.collections.new(asset); bpy.context.scene.collection.children.link(col); info={}
    for key,(vs,fs) in sorted(mesh.batches.items()):
        us=[vs[i] for f in fs for i in f]; lo=V([min(v[i] for v in us) for i in range(3)]); hi=V([max(v[i] for v in us) for i in range(3)]); mid=(lo+hi)/2; h=key.split('_')[-1]
        ids=sorted({i for f in fs for i in f}); k={i:j for j,i in enumerate(ids)}; me=bpy.data.meshes.new(key); me.from_pydata([V(vs[i])-mid for i in ids],[],[tuple(k[i] for i in f) for f in fs]); me.validate(); me.materials.append(material(h)); me.calc_loop_triangles()
        o=bpy.data.objects.new(key,me); o.location=mid; col.objects.link(o); n=len(me.loop_triangles); assert 0<n<=10000,(key,n)
        info[key]=dict(center=[round(v,5) for v in mid],size=[round(v,5) for v in hi-lo],color=rgb(h),transparency=0,material='SmoothPlastic',triangles=n)
    for o in bpy.data.objects: o.select_set(o.name in col.objects)
    p=OUT/f'{asset}.glb'; bpy.ops.export_scene.gltf(filepath=str(p),export_format='GLB',use_selection=True,export_animations=False)
    hs=[dict(h,center=[round(v,4) for v in h['center']],size=[round(v,4) for v in h['size']]) for h in mesh.hulls]
    m=dict(asset=asset,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),frame=frame,objects=info,collision=hs,**extra)
    (here/f'manifest-{asset}.json').write_text(json.dumps(m,indent=1)); bpy.data.libraries.write(str(here/f'{asset}.blend'),{col},compress=True)
    print(asset,'meshes',len(info),'triangles',sum(i['triangles'] for i in info.values()),'boxes',len(hs)); mesh.batches.clear(); mesh.hulls.clear()
cell=lambda x,y:f'Life_{floor(x/128)+5:02}_{floor(y/128)+4:02}'
tally={}; at_={}
def run(name,x,y,a,f):
    n=sum(len(q)-2 for v,s in mesh.batches.values() for q in s); h=len(mesh.hulls); cur['group']=cell(x,y)
    m=cur.setdefault('z',{}); z=gz(x,y) if not name.startswith('Factory') else None
    if z is None:
        c,s=cos(radians(a)),sin(radians(a)); z=gz(x-25*c+18*s,y-25*s-18*c)
    if name=='Tower': z=gz(x+7,y)
    with at(x,y,z,a): f()
    tally[name]=sum(len(q)-2 for v,s in mesh.batches.values() for q in s)-n; at_[name]=dict(center=[round(x,2),round(y,2),round(z,3)],yaw=round(a,2),triangles=tally[name],boxes=len(mesh.hulls)-h)
for p in list(yards.yards())+list(parks.places()): run(*p)
cur['group']=cell(-41,-1); parks.small(); cur['group']=cell(*net['sites'][3][1:3]); parks.roofchair()
print(tally); finish('F1_Life','world',dict(places=at_,eggs=parks.eggs,replaces=[],remove=[]))
plot.build(); finish('F1_LifePlot','plot',dict(replaces=['Ground_BBA887','Ground_CDBF9F','Ground_A58E6B','Grass_8BAC56'],remove=[f'Workspace.WerkstueckWM02.{p}.OPBase.{n}' for p in('West','Heide','Hang','Au','Muehle','Sued') for n in('Ground_BBA887','Ground_CDBF9F','Ground_A58E6B','Grass_8BAC56')]))

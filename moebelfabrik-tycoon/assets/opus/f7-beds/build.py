"""F7 beds: the yard beds of plot/build.py with a longer bay for the articulated truck (x 45.1, y 16.6 to 27.8, front north).
blender -b --factory-startup -t 4 --python-exit-code 1 -P build.py   Metres, plot frame. Builds old and new, checks, renders, writes GLB, manifest and the data in install.luau."""
import bpy,sys,json,random,hashlib
from pathlib import Path
from mathutils import Vector
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parent; plot=root.parent/'plot'; sys.path.insert(0,str(plot))
from lib import *
import lib
END=28.65                       # kerb of the northern bed, before 28.0. Free up to 28.5 with 15 cm to spare
FREE=(43.78,46.42,16.6,28.5)    # truck with mirrors, up to the wanted end
bpy.ops.wm.read_factory_settings(use_empty=True); CON='B4B8B2'
src=(plot/'build.py').read_text(encoding='utf8'); src=src[src.index('# ---------- Plants'):src.index('# ---------- Interior')]
new=src
for a,b in(("45.52,47,17.45,28,0,.024",f"45.52,47,17.45,{END},0,.024"),("lo=28; bed(47,y-8,lo)",f"lo={END}; bed(47,y-8,lo)")): assert new.count(a)==1; new=new.replace(a,b)
def make(code,tag):
    exec(code,globals()); out={}
    for k,(vs,fs) in sorted(lib.groups.items()):
        used=sorted({i for f in fs for i in f}); m={i:j for j,i in enumerate(used)}; vs=[vs[i] for i in used]; fs=[tuple(m[i] for i in f) for f in fs]
        lo=Vector([min(v[i] for v in vs) for i in range(3)]); hi=Vector([max(v[i] for v in vs) for i in range(3)]); mid=(lo+hi)/2
        me=bpy.data.meshes.new(k+tag); me.from_pydata([v-mid for v in vs],[],fs); assert not me.validate(),k
        me.materials.append(material(k[-6:])); o=bpy.data.objects.new(k+tag,me); o.location=mid; bpy.context.scene.collection.objects.link(o); me.calc_loop_triangles()
        out[k]=dict(center=[round(v,5) for v in mid],size=[round(v,5) for v in hi-lo],color=[round(v*255) for v in rgb(k[-6:])],material='SmoothPlastic',transparency=0,triangles=len(me.loop_triangles))
    lib.groups.clear(); lib.solidsof.clear(); lib.parts.clear(); return out
old=make(src,'.old'); info=make(new,'')
# The old state must be what is in the game: same bounds and triangles as the manifest of the installed asset.
was=json.loads((plot/'OP_Plants.manifest.json').read_text())['objects']; assert set(was)==set(old)==set(info)
for k in was:
    assert was[k]['triangles']==old[k]['triangles'] and all(abs(a-b)<2e-4 for q in('center','size') for a,b in zip(was[k][q],old[k][q])),k
O=bpy.data.objects
def solids(tag):
    for k in info:
        for p in O[k+tag].data.polygons: yield k,[O[k+tag].location+O[k+tag].data.vertices[i].co for i in p.vertices]
def blockers(tag):
    r=set()
    for k,q in solids(tag):
        if k.endswith('CBCCC5'): continue
        if min(v.x for v in q)<FREE[1] and max(v.x for v in q)>FREE[0] and min(v.y for v in q)<FREE[3] and max(v.y for v in q)>FREE[2]+.86: r.add(k) # the bed south of 17.45 stays
    return r
def faces(tag): return {(k,tuple(sorted(tuple(round(c,3) for c in v) for v in q))) for k,q in solids(tag)}
print('in the way before',blockers('.old'),'after',blockers('')); assert not blockers('')
for k,q in faces('.old')^faces(''): assert max(v[0] for v in q)>45 and min(v[1] for v in q)>17.4 and max(v[1] for v in q)<42.01,('changed elsewhere',k,q)
south={f for f in faces('.old') if max(v[1] for v in f[1])<=17.45}; assert south<=faces('')
# ---------- GLB and read back
out=root/'F7_Beds.glb'
for o in O: o.select_set('.old' not in o.name)
bpy.ops.export_scene.gltf(filepath=str(out),use_selection=True,export_format='GLB',export_animations=False)
for k in info: info[k]['changed']=was[k]['center']!=info[k]['center'] or was[k]['size']!=info[k]['size']
(root/'manifest.json').write_text(json.dumps(dict(asset='F7_Beds',sha256=hashlib.sha256(out.read_bytes()).hexdigest(),frame='plot',objects=info,before=was),indent=1))
have=set(O); bpy.ops.import_scene.gltf(filepath=str(out)); bpy.context.view_layer.update(); back=[o for o in O if o not in have and o.type=='MESH']; assert len(back)==6
for o in back:
    k=o.name.split('.')[0]; v=[o.matrix_world@q.co for q in o.data.vertices]; lo=[min(p[i] for p in v) for i in range(3)]; hi=[max(p[i] for p in v) for i in range(3)]; o.data.calc_loop_triangles()
    assert len(o.data.loop_triangles)==info[k]['triangles'] and all(abs((a+b)/2-c)<1e-3 and abs(b-a-s)<1e-3 for a,b,c,s in zip(lo,hi,info[k]['center'],info[k]['size'])),k
    for p in o.data.polygons: # flat shading like the old beds, hedge quads are slightly bent
        assert all(o.data.corner_normals[i].vector.dot(p.normal)>.98 for i in p.loop_indices),k
for o in back: O.remove(o)
ins=root/'install.luau'; txt=ins.read_text(encoding='utf8'); a=txt.index('local DATA=[==[')+15; z=txt.index(']==]',a)
ins.write_text(txt[:a]+json.dumps({k:i['center']+i['size']+was[k]['center']+was[k]['size'] for k,i in info.items()},separators=(',',':'))+txt[z:],encoding='utf8',newline='\n')
# ---------- Views, the truck as a flat red plate with its real outline
sc=bpy.context.scene
def box(n,x0,x1,y0,y1,z0,z1,h):
    me=bpy.data.meshes.new(n); me.from_pydata([(x,y,z) for z in(z0,z1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))],[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]); me.materials.append(material(h)); o=O.new(n,me); sc.collection.objects.link(o)
box('yard',30,55,5,45,-.3,0,'AD9A79'); box('truck',43.9,46.3,16.6,27.8,.5,.6,'D03A2E')
sc.world=bpy.data.worlds.new('W'); sc.world.use_nodes=True; sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.7,.8,1,1); sc.world.node_tree.nodes['Background'].inputs[1].default_value=.6
s=bpy.data.lights.new('S','SUN'); s.energy=3; o=O.new('S',s); o.rotation_euler=(.6,-.5,0); sc.collection.objects.link(o)
c=bpy.data.cameras.new('C'); cam=O.new('C',c); sc.collection.objects.link(cam); sc.camera=cam
sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'; sc.render.resolution_x,sc.render.resolution_y=960,600; sc.render.threads_mode='FIXED'; sc.render.threads=4
for name,p,t,wide in(('Oben',(46,24.5,60),(46,24.5001,0),26),('Schraeg',(38,33,7),(46.5,27.6,0),0)):
    cam.location=p; cam.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); c.type='ORTHO' if wide else 'PERSP'; c.ortho_scale=wide or 10
    for tag,w in(('.old','vorher'),('','nachher')):
        for k in info: O[k].hide_render=tag!=''; O[k+'.old'].hide_render=tag==''
        sc.render.filepath=str(root/f'views/{name}_{w}.png'); bpy.ops.render.render(write_still=True)
print('DONE triangles',sum(o['triangles'] for o in was.values()),'->',sum(o['triangles'] for o in info.values()),'changed bounds',[k for k in info if info[k]['changed']])

"""F5: direction signs, footpaths at the three turning circles, U-turn boards, dealer arrows.
blender -b --factory-startup -t 2 --python-exit-code 1 -P build.py    (needs posts.json from aim.mjs)
World metres like WM-01. The sign parts stand once, at the first post; install.luau clones them to all 20."""
import bpy,sys,json,hashlib
from pathlib import Path
from math import *
from collections import defaultdict
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent; OP=here.parent; UP=Path.home()/'RobloxUploads'
sys.path[:0]=[str(OP/'trade'),str(OP/'f1-horizon')]
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree
import mesh, parts as T
import land as L
bpy.ops.wm.open_mainfile(filepath=str(OP.parent/'wm01/Werkstueck.blend'))
gv,gf,lay=[],[],[]
for o in bpy.data.objects:
    k=o.name.split('_')
    if o.type!='MESH' or k[0]!='Ground': continue
    n=len(gv); gv+=[o.matrix_world@v.co for v in o.data.vertices]
    for p in o.data.polygons: gf.append(tuple(i+n for i in p.vertices)); lay.append(k[3])
print('LAYERS',sorted(set(lay)))
bvh=BVHTree.FromPolygons(gv,gf)
def z_at(x,y):
    for e in(0,.004,-.007):
        h=bvh.ray_cast(V((x+e,y+e*.7,500)),V((0,0,-1)))
        if h[0]: return h[0].z
    raise SystemExit(f'no ground {x} {y}')
mesh.reset(1); put,box,plate=mesh.put,mesh.box,mesh.plate
# ---- signs: arrow boards point to +x, readable from both sides
posts=json.loads((here/'posts.json').read_text())
for r in posts: r['z']=round(z_at(*r['p']),4)
CREAM,DARK=T.CREAM,'202D38'; ARROW=[(-1.08,-.29),(.7,-.29),(1.08,0),(.7,.29),(-1.08,.29)]
def grow(q,k): return [(-1.08+k,-.29+k),(.7-k*.4,-.29+k),(1.08-k*1.6,0),(.7-k*.4,.29-k),(-1.08+k,.29-k)]
x,y=posts[0]['p']; z=posts[0]['z']
with mesh.at(x,y,z):
    mesh.post('SignPole',DARK,0,0,-.2,4.18,.065,8)
    for g,c,i,h in(('SignMarket',T.ORANGE,'wood',3.12),('SignDealer',T.PETROL,'seat',3.8)):
        with mesh.at(0,0,h):
            plate(g,CREAM,ARROW,.05,.1,True)
            for a in(0,180):
                f=(lambda q:q) if a==0 else (lambda q:[(-u,v) for u,v in q][::-1]); e=1 if a==0 else -1
                with mesh.at(0,0,0,a):
                    plate(g,c,f(grow(ARROW,.045)),-.05,.02)
                    T.icon(g,i,-.52*e,-.07,0,.17,.03)
                    for s in(-1,1): plate(g,CREAM,f([(.3,s*.17),(.42,s*.17),(.66,0),(.54,0)][::s]),-.07,.015)
# ---- footpaths and kerbs, closed up to the turning circles
cell=defaultdict(list)
for n,f in enumerate(gf):
    q=[gv[i] for i in f]
    if min(hypot(p.x-L.ROADS[k][0][0],p.y-L.ROADS[k][0][1]) for p in q for k in 'ABC')>40: continue
    for i in range(floor(min(p.x for p in q)/8),floor(max(p.x for p in q)/8)+1):
        for j in range(floor(min(p.y for p in q)/8),floor(max(p.y for p in q)/8)+1): cell[i,j].append(n)
def clip(poly,a,b,c):
    out=[]
    for p,q in zip(poly,poly[1:]+poly[:1]):
        s,t=a*p.x+b*p.y-c,a*q.x+b*q.y-c
        if s<=0: out.append(p)
        if s*t<0: out.append(p.lerp(q,s/(s-t)))
    return out
def drape(g,c,line,t0,t1,s0,s1,rise,ok,step):
    n=max(1,round((s1-s0)/step)); fr=[L.along(line,s0+(s1-s0)*i/n) for i in range(n+1)]; done=0
    E=[[V((x+v*t,y-u*t)) for t in(t0,t1)] for x,y,u,v in fr]
    for (a,b),(d,c_) in zip(E,E[1:]):
        q=[a,b,c_,d]; ar=sum(p.x*r.y-r.x*p.y for p,r in zip(q,q[1:]+q[:1])); q=q if ar>0 else q[::-1]; seen=set()
        for i in range(floor(min(p.x for p in q)/8),floor(max(p.x for p in q)/8)+1):
            for j in range(floor(min(p.y for p in q)/8),floor(max(p.y for p in q)/8)+1):
                for f in cell[i,j]:
                    if f in seen or not ok(lay[f]): continue
                    seen.add(f); pl=[gv[k].copy() for k in gf[f]]
                    if (pl[1]-pl[0]).cross(pl[2]-pl[0]).z<1e-6: continue
                    for p,r in zip(q,q[1:]+q[:1]):
                        pl=clip(pl,r.y-p.y,-(r.x-p.x),(r.y-p.y)*p.x-(r.x-p.x)*p.y)
                        if len(pl)<3: break
                    if len(pl)<3 or abs(sum(p.x*r.y-r.x*p.y for p,r in zip(pl,pl[1:]+pl[:1])))<.004: continue
                    put(g,c,[(p.x,p.y,p.z+rise) for p in pl],[tuple(range(len(pl)))]); done+=1
    return done
green=lambda n:n not in('Asphalt','Curb','Kerb')
for k in 'ABC':
    l=L.ROADS[k]; g='Turn'+k
    r=[drape(g,'505961',l,-3.75,3.75,7.2,10.8,.05,lambda n:True,.4)]
    for q in(-1,1): r+=[drape(g,'E2DDC9',l,*sorted((q*3.7,q*3.98)),6,10.8,.06,green,.4),drape(g,'ADAFA9',l,*sorted((q*3.98,q*5.7)),5,10.8,.045,green,.4)]
    print('turn',k,r)
# ---- detour boards: U-turn instead of an arrow into the meadow
for k in 'ABC':
    a,b,u,v,_=L.SITES[k]; yaw=atan2(v,u)-pi/2; t,s=(6.3,-9) if k!='B' else (5.9,1.2)
    p=M.Translation((a,b,0))@M.Rotation(yaw,4,'Z')@V((t,s,0))
    with mesh.at(p.x,p.y,z_at(p.x,p.y)+1.45,degrees(yaw)):
        g='Detour'+k; F=lambda q:plate(g,DARK,q,-.045,.012); plate(g,'F2B632',[(-1.03,-.45),(1.03,-.45),(1.03,.45),(-1.03,.45)],-.02,.025)
        F([(.2,-.32),(.36,-.32),(.36,.08),(.2,.08)]); F([(-.36,-.1),(-.2,-.1),(-.2,.08),(-.36,.08)]); F([(-.52,-.08),(-.28,-.36),(-.04,-.08)])
        for i in range(6): e,f=pi*i/6,pi*(i+1)/6; F([(cos(e)*.2,.08+sin(e)*.2),(cos(e)*.36,.08+sin(e)*.28),(cos(f)*.36,.08+sin(f)*.28),(cos(f)*.2,.08+sin(f)*.2)])
made={k:(v[0],v[1]) for k,v in mesh.batches.items()}
# ---- dealer yard: turn both arrows, take the paint mesh as shipped by f1-fixes
with bpy.data.libraries.load(str(OP/'f1-fixes/F1_Fixes.blend')) as (a,b): b.objects=[n for n in a.objects if n.startswith('DealerYard_DAD6C8')]
src=b.objects[0]; vs=[src.location+v.co for v in src.data.vertices]; fs=[tuple(p.vertices) for p in src.data.polygons]
par=list(range(len(vs)))
def root(i):
    while par[i]!=i: i=par[i]
    return i
for f in fs:
    for i in f[1:]: par[root(i)]=root(f[0])
turned=0
for sx in(-3,3):
    ids=[i for i,v in enumerate(vs) if abs(v.x-sx)<.6 and -33<v.y<-29]; whole={i for i in range(len(vs)) if root(i) in {root(j) for j in ids}}
    assert len(ids)==7 and whole==set(ids),(sx,len(ids),len(whole))
    cy=(min(vs[i].y for i in ids)+max(vs[i].y for i in ids))/2
    for i in ids: vs[i]=V((2*sx-vs[i].x,2*cy-vs[i].y,vs[i].z)); turned+=1
made['DealerYard_DAD6C8']=([tuple(v) for v in vs],fs); print('turned',turned)
# ---- output
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.preferences.filepaths.save_version=0
mats={}; info={}
for name,(vs,fs) in sorted(made.items()):
    h=name.split('_')[1]; lo=V([min(v[i] for v in vs) for i in range(3)]); hi=V([max(v[i] for v in vs) for i in range(3)]); mid=(lo+hi)/2
    me=bpy.data.meshes.new(name); me.from_pydata([V(v)-mid for v in vs],[],fs); me.validate(); me.calc_loop_triangles()
    if h not in mats:
        m=mats[h]=bpy.data.materials.new(h); m.use_nodes=True; c=[((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in(0,2,4)]+[1]; m.diffuse_color=c
        next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=c
    me.materials.append(mats[h]); o=bpy.data.objects.new(name,me); o.location=mid; bpy.context.scene.collection.objects.link(o)
    info[name]=dict(center=[round(v,5) for v in mid],size=[round(v,5) for v in hi-lo],triangles=len(me.loop_triangles))
f=UP/'F5_Signs.glb'; bpy.ops.export_scene.gltf(filepath=str(f),export_format='GLB',export_animations=False)
(here/'manifest.json').write_text(json.dumps(dict(asset='F5_Signs',sha256=hashlib.sha256(f.read_bytes()).hexdigest(),objects=info,posts=posts),indent=1))
bpy.ops.wm.save_as_mainfile(filepath=str(here/'F5_Signs.blend'),compress=True)
print('OK',len(info),sum(i['triangles'] for i in info.values()),{k:v['triangles'] for k,v in info.items()})

"""bash run.sh objects.py, after ground.py. Plants, logs, houses, fence and wall around the six yards: what goes, what moves up or down with the ground.
Things are merged per map cell and colour, so the touched meshes are written again. Writes F8_Objects.glb, Objects.blend, objects.json."""
import sys,hashlib,pickle; from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from world import *
from math import atan2,ceil,pi,degrees
st=pickle.loads((root/'.state.pkl').read_bytes()); NEW,OLD=Surface(st['P']),Surface(st['P0']); O=assets/'opus'; J=lambda f: json.loads((O/f).read_text())
HF=J('f1-horizon/manifest.json'); FENCE=HF['fence']; k=FENCE.index([-6,270])
NEWFENCE=FENCE[:k]+[[-6,282],[-30,282],[-30,270]]+FENCE[k+1:]; BULGE=[(-6,282),(-30,282),(-30,270)]
TREE={'fir','pine','round','oval','crown','birch','cone'}; SMALL={'bloom','meadow'}
def why(p,kind):
    """Reason to go, or None."""
    p=np.asarray(p,float); m=3. if kind in TREE else .7 if kind in SMALL else .3 if kind=='prop' else 1.5
    for n,y in YARDS.items():
        o=float(y.outside(p))
        if o<m: return f'yard {n}'
        if o>60: continue
        for g in MOUTHS.get(n,[]):
            if isinstance(g,Gate) and kind!='mark' and g.box(p[None])[0] and g.drive(p[None])[0]<1.95+m*.6: return f'driveway {n}'
        q=y.local(p)
        if n in('West','Au'):
            a,b,_=VILLA[n]; e=1.5 if kind in TREE else .3
            if abs(q[0]-a)<14+e and -20-e<q[1]-b<14+e: return f'villa {n}'
    for a,b in zip(BULGE,BULGE[1:]):
        if segdist(p,a,b)<(2.3 if kind in TREE else 1.4): return 'fence Heide'
    return None
near=lambda p: any(y.outside(np.asarray(p,float))<62 for y in YARDS.values())
def lift(p):
    a,b=NEW.hit(*p),OLD.hit(*p); return 0. if a[0] is None or b[0] is None else a[0]-b[0]
# ---------- Every plant once
lay=J('nature/layout.json'); hz=J('f1-horizon/layout.json'); plants=[(x,y,k,'Nature') for x,y,k in lay['stands']]+[(x,y,k,'Nature') for k,x,y in lay['placed']]+[(s[0],s[1],s[3],'Wood') for s in hz['stands']]
fate={}
for i,(x,y,kind,src) in enumerate(plants):
    if not near((x,y)): continue
    w=why((x,y),kind); d=lift((x,y))
    if w or abs(d)>.004: fate[i]=(w,d)
from mathutils.kdtree import KDTree
kds={}
for src in('Nature','Wood'):
    l=[i for i,p in enumerate(plants) if p[3]==src]; kd=KDTree(len(l)); [kd.insert((plants[i][0],plants[i][1],0),i) for i in l]; kd.balance(); kds[src]=kd
# ---------- Read meshes, cut them into loose parts, decide per part
def parts(o):
    me=o.data; n=len(me.vertices); co=np.empty(n*3); me.vertices.foreach_get('co',co); m=np.array(o.matrix_world); co=co.reshape(-1,3)@m[:3,:3].T+m[:3,3]; par=list(range(n))
    def find(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    seen={}
    for i,c in enumerate(np.round(co,4)): c=tuple(c); par[find(i)]=find(seen.setdefault(c,i))
    for p in me.polygons:
        a=find(p.vertices[0])
        for i in p.vertices[1:]: par[find(i)]=find(a)
    return co,[find(i) for i in range(n)]
out={}; used=set(); houses={}
def take(o,decide):
    if not any(near(q) for q in np.array([(o.matrix_world@Vector(c))[:2] for c in o.bound_box])) and not any((np.array([(o.matrix_world@Vector(c))[:2] for c in o.bound_box]).min(0)<(y.ox,y.oy)).all() and (np.array([(o.matrix_world@Vector(c))[:2] for c in o.bound_box]).max(0)>(y.ox,y.oy)).all() for y in YARDS.values()): return
    co,r=parts(o); groups=defaultdict(list)
    for i,g in enumerate(r): groups[g].append(i)
    act={}
    for g,ix in groups.items():
        v=co[ix]; lo,hi=v.min(0),v.max(0); c=(lo+hi)/2
        if near(c[:2]): a=decide(c,lo,hi,v); act[g]=a if a else None
    if not any(act.values()): return
    me=o.data; vs,fs,ns,ix=[],[],[],{}
    for p in me.polygons:
        g=r[p.vertices[0]]; a=act.get(g)
        if a=='gone': continue
        q=[]
        for i in p.vertices:
            if i not in ix: ix[i]=len(vs); vs.append(co[i]+(0,0,a or 0))
            q.append(ix[i])
        fs.append(q); ns+=[tuple(me.corner_normals[l].vector) for l in p.loop_indices]
    old=dict(center=((co.min(0)+co.max(0))/2).round(5).tolist(),size=np.ptp(co,0).round(5).tolist()); me.calc_loop_triangles()
    out[o.name]=dict(vs=vs,fs=fs,ns=ns,old=old,before=len(me.loop_triangles),gone=sum(a=='gone' for a in act.values()),moved=sum(a not in(None,'gone') for a in act.values()))
def plant(src):
    def f(c,lo,hi,v):
        g=OLD.hit(c[0],c[1])[0]; l=kds[src].find_n((c[0],c[1],0),6); tall=g is None or lo[2]-g>1.; i=next((q[1] for q in l if plants[q[1]][2] in TREE),l[0][1]) if tall else l[0][1]
        if i not in fate: return None
        used.add(i); w,d=fate[i]; return 'gone' if w else float(d)
    return f
left=[]
def plain(c,lo,hi,v):
    """Street and other props: named one by one if something stands in the way."""
    w=why(c[:2],'mark' if hi[2]-lo[2]<.12 else 'prop') if OLD.hit(c[0],c[1])[0] is not None else None
    if w and lo[2]<(OLD.hit(c[0],c[1])[0] or 0)+4: left.append((w,c.round(1).tolist())); return None
    d=lift(c[:2]); return float(d) if abs(d)>.03 else None
gone=replaced(); F5={n for n in J('f5-signs/street.json')['objects']}; F1=set(J('f1-fixes/manifest.json')['objects'])
for o in opened(O/'nature/Nature.blend'):
    if o.name not in gone: take(o,plant('Nature'))
for o in opened(HORIZON):
    n=o.name
    if n.startswith('F1H_Nat'): take(o,plant('Nature'))
    elif n.startswith('F1H_Wood'): take(o,plant('Wood'))
    elif n.startswith('F1H_Fence_N'): 
        take(o,lambda c,lo,hi,v: 'gone' if (-30.4<c[0]<-5.5 and abs(c[1]-270)<.6) or (abs(c[0]+6)<.4 and 269<c[1]<282.5) else (d if abs(d:=lift(c[:2]))>.004 else None))
site=lambda c,i: rectdist(np.asarray(c[:2]),*net['sites'][i][1:],23.4,21.4)<=0
for o in opened(O/'houses/Houses.blend'): take(o,lambda c,lo,hi,v: 'gone' if any(site(c,i) for i in GONE) else None)
for f in('street/OP_Street.blend','f1-life/F1_Life.blend'):
    for o in opened(O/f):
        a=len(left); b=o.name in out; take(o,plain)
        if len(left)>a: print('IN THE WAY',o.name,left[a:])
        if o.name in out: assert o.name not in F5|F1,('newer version elsewhere',o.name)
for o in opened(WM01):
    if o.name.startswith('Street_') and 'Stripe' in o.name: take(o,plain)
# new fence at Heide, panels as in f1-horizon/build.py
def boxv(x,y,z,w,d,h,a):
    c,s=cos(a),sin(a); return [np.array((x+u*c-v*s,y+u*s+v*c,z+t)) for t in(0,h) for u,v in((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))]
WOOD='B98A5A'; q=out['F1H_Fence_NW_'+WOOD]; H=lambda x,y: NEW.hit(x,y)[0]; pts=[(-30,270.),(-30,282.),(-6,282.)]; hard=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def solid(v,fs):
    b=len(q['vs']); q['vs']+=v
    for f in fs: p=[v[i] for i in f]; n=np.cross(p[1]-p[0],p[2]-p[0]); n/=np.linalg.norm(n); q['fs'].append([b+i for i in f]); q['ns']+=[tuple(n)]*4
first=True
for a,b in zip(pts,pts[1:]):
    l=np.hypot(b[0]-a[0],b[1]-a[1]); m=round(l/5.5); ya=atan2(b[1]-a[1],b[0]-a[0]); s=[(a[0]+(b[0]-a[0])*i/m,a[1]+(b[1]-a[1])*i/m) for i in range(m+1)]
    for i,(x,y) in enumerate(s):
        if i or first: solid(boxv(x,y,H(x,y)-.2,.17,.17,1.32,ya),hard[1:])
        if i:
            for t in(.48,.92):
                e=[np.array((*s[i-1],H(*s[i-1])+t)),np.array((x,y,H(x,y)+t))]; n=np.array((-sin(ya),cos(ya),0))*.03; u=np.array((0,0,.075)); solid([e[0]-n-u,e[1]-n-u,e[1]+n-u,e[0]+n-u,e[0]-n+u,e[1]-n+u,e[1]+n+u,e[0]+n+u],[hard[0],hard[1],hard[2],hard[4]])
    first=False
def wall(a,b):
    l=np.hypot(b[0]-a[0],b[1]-a[1]); z=[H(a[0]+(b[0]-a[0])*t/8,a[1]+(b[1]-a[1])*t/8) for t in range(9)]; lo,hi=min(z)-3,max(z)+13.4; return ['Edge',round((a[0]+b[0])/2,3),round((a[1]+b[1])/2,3),round((lo+hi)/2,3),round(l+.6,3),.6,round(hi-lo,3),round(degrees(atan2(b[1]-a[1],b[0]-a[0])),2)]
walls=[wall(*w) for w in(((-70,270),(-30,270)),((-30,270),(-30,282)),((-30,282),(-6,282)),((-6,282),(-6,310)))]
# ---------- Hidden bodies
trunk=[]
for i,(w,d) in fate.items():
    x,y,kind,src=plants[i]
    if kind in TREE and src=='Nature' and not any((t[0]-x)**2+(t[1]-y)**2<.8 for t in HF['removedTrunks']): trunk.append([round(x,3),round(y,3),0 if w else 1,round(d,4)])
hull=[]
for f,parent in(('nature/manifest.json','OPNature'),('f1-life/manifest-F1_Life.json','F1Life'),('street/manifest.json','OPStreet'),('houses/manifest.json','OPTown'),('f1-horizon/manifest.json','F1Near')):
    for c in J(f)['collision']:
        x,y,z=c['center']
        if c['name']=='Edge' and((x,y) in((-38,270),(-6,290))): hull.append([parent,c['name'],x,y,z,0,0,'fence Heide']); continue
        if not near((x,y)): continue
        if c.get('site') in GONE: hull.append([parent,c['name'],x,y,z,0,0,'house']); continue
        if c['name']=='Edge' or parent=='OPTown': continue
        w=why((x,y),'stamm_liegend' if c['name']=='Log' else 'prop'); d=lift((x,y))
        if parent=='OPNature' and any((l[0]-x)**2+(l[1]-y)**2<.8 for l in HF['removedLogs']): continue
        if w or abs(d)>(.004 if c['name']=='Log' else .03): hull.append([parent,c['name'],x,y,z,0 if w else 1,round(d,4),w])
c=next(h for h in hull if h[1]=='House82_modern_1'); hull.append(['OPTown','FloorPlate',c[2],c[3],round(c[4]-3.3/2+.22+.08*.28,4),0,0,'house']) # f4-install
fate={i:v for i,v in fate.items() if i in used}
print('hulls',hull); print('unused',[(plants[i],fate[i]) for i in fate if i not in used][:20],len([i for i in fate if i not in used]),'of',len(fate))
count=defaultdict(int)
for i,(w,d) in fate.items(): count[(w or 'moved with the ground')+(' tree' if plants[i][2] in TREE else '')]+=1
# ---------- Write
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; mats={}; objs={}
def lin(h): return [((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in(0,2,4)]+[1]
for n,q in sorted(out.items()):
    e=dict(old=q['old'],trianglesBefore=q['before'],triangles=0,partsGone=q['gone'],partsMoved=q['moved']); objs[n]=e
    if not q['fs']: continue
    v=np.array(q['vs']); lo,hi=v.min(0),v.max(0); c=(lo+hi)/2; h=n[-6:]; me=bpy.data.meshes.new(n); me.from_pydata([tuple(p) for p in v-c],[],q['fs'])
    if h not in mats: m=mats[h]=bpy.data.materials.new(h); m.use_nodes=True; m.diffuse_color=lin(h); s=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); s.inputs['Base Color'].default_value=lin(h); s.inputs['Roughness'].default_value=.85; m.use_backface_culling=True
    me.materials.append(mats[h]); me.update(); assert not me.validate(verbose=True),n; me.shade_smooth(); me.normals_split_custom_set(q['ns']); me.calc_loop_triangles(); o=bpy.data.objects.new(n,me); o.location=c; sc.collection.objects.link(o); assert len(me.loop_triangles)<20000,n
    e|=dict(center=c.round(5).tolist(),size=(hi-lo).round(5).tolist(),triangles=len(me.loop_triangles))
bpy.context.view_layer.update(); g=root/'F8_Objects.glb'; bpy.ops.export_scene.gltf(filepath=str(g),export_format='GLB',export_animations=False,export_cameras=False,export_lights=False)
bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=str(root/'Objects.blend'),compress=True)
lst=[dict(kind=plants[i][2],at=[round(plants[i][0],2),round(plants[i][1],2)],action='remove' if w else 'move',reason=w,dz=round(float(d),3)) for i,(w,d) in fate.items()]
(root/'objects.json').write_text(json.dumps(dict(asset='F8_Objects',frame='world',sha256=hashlib.sha256(g.read_bytes()).hexdigest(),triangles=dict(before=sum(o['trianglesBefore'] for o in objs.values()),after=sum(o['triangles'] for o in objs.values())),count=count,houses=list(GONE),fence=NEWFENCE,walls=walls,trunks=trunk,hulls=hull,objects=objs,plants=lst),indent=1,default=float))
print('DONE',len(objs),dict(count),'trunks',len(trunk),sum(t[2]==0 for t in trunk),'tris',sum(o['trianglesBefore'] for o in objs.values()),sum(o['triangles'] for o in objs.values()),'left',left,'MB',round(g.stat().st_size/1e6,2)); print({n:(o['partsGone'],o['partsMoved'],o['trianglesBefore'],o['triangles']) for n,o in objs.items() if not n.startswith(('Nature','F1H_Nat'))})

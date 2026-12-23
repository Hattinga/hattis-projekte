"""OP-01 nature. Blender 5.1 im Hintergrund, deterministisch. Liest wm01, schreibt nur in diesen Ordner und nach ~/RobloxUploads."""
import bpy,json,sys,hashlib,time
from math import *
from random import Random
from pathlib import Path
from collections import defaultdict
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree
root=Path(__file__).parent; wm=root.parents[1]/'wm01'; sys.path.insert(0,str(root))
import flora
from flora import Plant,TREES
T0=time.time()
data=json.loads((wm/'network.json').read_text())
bpy.ops.wm.open_mainfile(filepath=str(wm/'Werkstueck.blend'))
# ---------- Umgebung einlesen
gv,gf,gm=[],[],[]; ov,of=[],[]; replaces=[]
for o in bpy.data.objects:
    if o.type!='MESH': continue
    k=o.name.split('_')[0]
    if k in('Flora','Understory'): replaces.append(o.name); continue
    if k.startswith('City'): continue
    vs,fs=(gv,gf) if k=='Ground' else (ov,of); n=len(vs); mw=o.matrix_world
    vs+=[mw@v.co for v in o.data.vertices]; new=[tuple(i+n for i in p.vertices) for p in o.data.polygons]; fs+=new
    if k=='Ground': gm+=[o.name.split('_')[3]]*len(new)
ground=BVHTree.FromPolygons(gv,gf); solid=BVHTree.FromPolygons(ov,of)
def flat(ts):
    return BVHTree.FromPolygons([V((v.x,v.y,0)) for v in gv],[f for f,m in zip(gf,gm) if m in ts])
hard=flat({'Asphalt','Curb','Walk','Yard','Paving'}); pads=flat({'Yard','Paving'}); water=flat({'Water'})
def dist(b,x,y): return b.find_nearest(V((x,y,0)))[3]
def hit(x,y):
    p,n,i,_=ground.ray_cast(V((x,y,400)),V((0,0,-1)))
    return (p.z,n,gm[i]) if p else (None,None,None)
# ---------- Sichtdreiecke an Einmündungen: 12 m zurück (ab Mittellinie), 40 m je Richtung
R=data['roads']; sight=[]
def foot(p,skip):
    best=None
    for i,r in enumerate(R):
        if i==skip: continue
        for a,b in zip(r,r[1:]):
            a,b=V(a),V(b); d=b-a; t=max(0,min(1,(p-a).dot(d)/d.length_squared)); q=a+d*t
            if best is None or (q-p).length<best[0]: best=((q-p).length,q,d.normalized())
    return best
def add_sight(p,back):
    d,q,t=foot(p,add_sight.skip); sight.append((p+back*12,p+t*40,p-t*40))
for i,r in enumerate(R):
    for p,l in((r[0],r),(r[-1],r[::-1])):
        p=V(p)
        if foot(p,i)[0]<1:
            q=next((V(c) for c in l if (V(c)-p).length>12),V(l[-1])); add_sight.skip=i; add_sight(p,(q-p).normalized())
for g,e in data['gates'].values(): add_sight.skip=-1; add_sight(V(e),(V(g)-V(e)).normalized())
def insight(x,y):
    p=V((x,y))
    for a,b,c in sight:
        s=[(v-u).x*(p-u).y-(v-u).y*(p-u).x for u,v in((a,b),(b,c),(c,a))]
        if min(s)>=0 or max(s)<=0: return True
    return False
# ---------- Zellen und Palette: je Zelle höchstens sechs Farben
PAL=dict(Bark='84664E',Fir='43805C',LeafD='629F4A',LeafL='93BC4C',Gold='E5982F',Violet='9270C8',White='ECE7DA',Stone='A5A49A',Plank='C4935A')
def cell(x,y): return floor(x/128)+5,floor(y/128)+4
rocky={cell(x,y) for x,y,z,s in data['rocks']}
JX=-160.; JETTY=cell(JX,-245)
def role(c,r):
    q=Random(c[0]*31+c[1]*977+5); acc='Violet' if q.random()<.36 else 'Gold'; pale='Stone' if c in rocky or q.random()<.34 else 'White'
    if c==JETTY: acc='Plank'
    return {'Accent':acc,'Pale':pale}.get(r,r)
cells=defaultdict(lambda:[[],[],[]]); census=defaultdict(int); tcount=defaultdict(int)
def commit(p,kind,c):
    for r,vs,fs,ns in p.parts:
        b=cells[c,role(c,r)]; k=len(b[0]); b[0].extend(vs); b[1].extend(tuple(i+k for i in f) for f in fs); b[2].extend(ns)
    census[kind]+=1; tcount[kind]+=p.tris()
# ---------- Bäume
CLEAR=dict(Asphalt=4.6,Curb=4.6,Walk=2.7,Yard=2.4,Paving=2.4)
def fits(p):
    for q in p.points():
        z,n,m=hit(q.x,q.y)
        if m in CLEAR and q.z-z<CLEAR[m] or q.z-z<2.6 and insight(q.x,q.y): return False
    vs=[];fs=[]
    for r,v,f,n in p.parts: k=len(vs); vs+=v; fs+=[tuple(i+k for i in t) for t in f]
    return not BVHTree.FromPolygons(vs,fs).overlap(solid)
trees=[tuple(t) for t in data['trees']]; x,y,z,s,k=trees[234]; trees[234]=(x,y-1.5,z,s,k)   # wm02/fir
removed=[];tight=[];stands=[]
for i,(x,y,_,S,con) in enumerate(trees):
    if insight(x,y): removed.append([i,round(x,3),round(y,3)]); continue
    r=Random(9001+i*7919); d=dist(hard,x,y); near=d<60; c=cell(x,y); white=role(c,'Pale')=='White'; gold=role(c,'Accent')=='Gold'
    if con and r.random()>(.24 if near else .16): kind='fir' if r.random()<(.76 if near else .86) else 'pine'
    else: kind=r.choice(['round','oval','crown','birch'] if white else ['round','oval','crown'])
    tone=r.choices(['mix','light','dark'],[.5,.22,.28])[0]
    if gold and kind in('round','oval','crown') and r.random()<(.17 if near else .08): tone=r.choice(['gold','gold','turn'])
    if kind=='fir': tone='bright' if r.random()<.35 else 'fir'
    grow=r.uniform(.96,1.1); ok=False
    low=hit(x,y)[0]
    lim=1.5 if kind in('fir','pine') else 3.5
    yaw=r.random()*tau; lean=radians(r.uniform(0,lim)); az=r.random()*tau; seed=r.randrange(1<<30)
    m=M.Translation((x,y,low))@M.Rotation(lean,4,V((cos(az),sin(az),0)))@M.Rotation(yaw,4,'Z')
    for step in range(9):
        p=Plant(seed); TREES[kind](p,S*grow,near if near or d<110 else None,.88**step,.02*step if kind!='fir' else .012*step,tone); p.xform(m)
        for v in p.parts[0][1][:5 if near else 3]: v.z=hit(v.x,v.y)[0]-.10   # Stammfuß folgt dem Hang, 10 cm im Boden
        if not near or fits(p): ok=True; break
    if step: tight.append((i,step,ok))
    if not ok: removed.append([i,round(x,3),round(y,3)]); continue
    assert p.tris()<=170 if near else p.tris()<=50,(kind,p.tris())
    commit(p,kind+('' if near else '_weit'),c); stands.append((x,y,kind))
print('Bäume',len(stands),'entfernt',removed,'angepasst',len(tight),round(time.time()-T0,1),flush=True)
grid=defaultdict(list)
for x,y,k in stands: grid[floor(x/8),floor(y/8)].append((x,y,k))
def tree_near(x,y): return min((hypot(x-u,y-v) for i in(-1,0,1) for j in(-1,0,1) for u,v,k in grid[floor(x/8)+i,floor(y/8)+j]),default=99)
# ---------- Unterwuchs
def free(x,y,rad,mats=('Meadow',),gap=.5,trunk=.9):
    if any(insight(x+a*(rad+.5),y+b*(rad+.5)) for a,b in((0,0),(1,0),(-1,0),(0,1),(0,-1),(.7,.7),(-.7,.7),(.7,-.7),(-.7,-.7))) or dist(hard,x,y)<rad+gap or tree_near(x,y)<rad*.6+trunk: return False
    if abs(x-JX)<3.2 and -256<y<-215: return False
    return all(hit(x+rad*cos(a),y+rad*sin(a))[2] in mats for a in(0,1.57,3.14,4.71))
placed=[]
def ground_plant(p,x,y,kind,yaw=None,pitch=None,zz=None):
    z,n,m=hit(x,y)
    if pitch is not None: p.shear(pitch,0); n=V((0,0,1)); z=zz
    p.xform(M.Rotation(p.r.random()*tau if yaw is None else yaw,4,'Z')); p.shear(-n.x/n.z,-n.y/n.z); p.xform(M.Translation((x,y,z)))
    if solid.find_nearest(V((x,y,z+.3)))[3]<.9: return False
    commit(p,kind,cell(x,y)); placed.append((kind,x,y)); return True
D=[(x,y) for x,y,z,k in data['details']]; rr=Random(77); order=list(range(len(D))); hd=[dist(hard,*q) for q in D]
order.sort(key=lambda i:hd[i]+rr.uniform(0,45)); centers=[]; near_c=defaultdict(list)
for i in order:
    x,y=D[i]; gap=9.5 if hd[i]<25 else 14 if hd[i]<60 else 19
    if not free(x,y,.6) or any(hypot(x-D[j][0],y-D[j][1])<gap for a in(-1,0,1) for b in(-1,0,1) for j in near_c[floor(x/20)+a,floor(y/20)+b]): continue
    centers.append(i); near_c[floor(x/20),floor(y/20)].append(i)
from mathutils.kdtree import KDTree
kd=KDTree(len(centers))
for k,i in enumerate(centers): kd.insert((*D[i],0),k)
kd.balance(); groups=defaultdict(list)
for i,(x,y) in enumerate(D):
    k=kd.find((x,y,0))[1]
    if i!=centers[k]: groups[k].append(i)
themes=defaultdict(int)
for k,i in enumerate(centers):
    x,y=D[i]; c=cell(x,y); r=Random(400+i); near=hd[i]<60; pale=role(c,'Pale'); acc=role(c,'Accent')
    shade=tree_near(x,y)<6
    th=r.choices(['bush','bloom','meadow','fern','rock'],[.30 if shade else .27,.06 if shade else .36,.10 if shade else .20,.38 if shade else .05,.16 if pale=='Stone' else 0])[0]
    if c==JETTY and th=='bloom': th='meadow'
    themes[th]+=1; n=min(len(groups[k])+3,7) if hd[i]<30 else min(len(groups[k])+2,6) if near else min(len(groups[k])+1,3 if hd[i]<110 else 2); spots=[]
    if th=='bloom': f=(acc,None) if pale=='Stone' else r.choice([('Accent','Pale'),('Pale','Accent'),('Pale',None),('Accent',None)]); f=('Accent',None) if pale=='Stone' else f
    for j in range(n):
        reach={'bush':1.75,'bloom':.95,'meadow':1.35,'fern':1.15,'rock':1.35}[th]
        for _ in range(6):
            a=r.random()*tau; q=0 if j==0 else reach*(.55+.55*sqrt(j))*r.uniform(.8,1.15); u,v=x+cos(a)*q,y+sin(a)*q
            size={'bush':.95,'rock':.8}.get(th,.6) if j<3 else .45
            if all(hypot(u-a_,v-b_)>(size+s_)*.62 for a_,b_,s_ in spots) and free(u,v,size): break
        else: continue
        p=Plant(i*31+j); spots.append((u,v,size)); kind=th
        if th=='bush':
            if j<3: flora.bush(p,near,(1.15,.85,.7)[j])
            elif r.random()<.5: flora.fern(p,near); kind='fern'
            else: flora.tuft(p,near); kind='meadow'
        elif th=='bloom': flora.flowers(p,near,*f)
        elif th=='meadow': flora.tuft(p,near,r.uniform(.85,1.35),'LeafL' if r.random()<.75 else 'LeafD')
        elif th=='fern':
            if j==2 and r.random()<.5: flora.bush(p,near,.7); kind='bush'
            else: flora.fern(p,near,r.uniform(.9,1.3))
        elif j<3: flora.boulder(p,near,(r.uniform(.6,.95),.42,.30)[j])
        else: flora.tuft(p,near,.9); kind='meadow'
        ground_plant(p,u,v,kind)
print('Gruppen',len(centers),dict(themes),round(time.time()-T0,1),flush=True)
# ---------- Fluss: Ufersteine, Schilf, Steg
river=lambda x:-251+9*sin(x/48)+4*cos(x/21)
for i,(x,y,z,s) in enumerate(data['rocks']):
    if abs(x-JX)<4.5 or tree_near(x,y)<s+1 or abs(x)>555 or max(z_:=[hit(min(559,max(-559,x+a)),y+b)[0] for a,b in((0,0),(1.6,0),(-1.6,0),(0,1.6),(0,-1.6))])-min(z_)>1.1: continue
    p=Plant(5000+i); near=abs(x)<400; flora.boulder(p,near,s*.95); z,n,m=hit(x,y)
    p.xform(M.Translation((x,y,z))@M.Rotation(p.r.random()*tau,4,'Z')); commit(p,'uferstein',cell(x,y)); placed.append(('uferstein',x,y))
r=Random(12); x=-425
while x<425:
    side=r.choice((-1,1)); n=r.randint(3,7)
    for j in range(n):
        u=x+j*.75+r.uniform(-.2,.2); sl=(river(u+1)-river(u-1))/2; v=river(u)+side*(r.uniform(5.35,6.5))*sqrt(1+sl*sl)
        if abs(u-JX)<4: continue
        if any(k=='schilf' and hypot(a-u,b-v)<.45 for k,a,b in placed): continue
        z,nn,m=hit(u,v)
        if m not in('Water','Shingle'): continue
        p=Plant(8000+int(u*100)); flora.reed(p,r.uniform(.8,1.12)); p.xform(M.Translation((u,v,z))); commit(p,'schilf',cell(u,v)); placed.append(('schilf',u,v))
    x+=r.uniform(7,24)
# Steg am Nordufer, 1,7 m breit. Plattform endet 4,6 m vor der Uferlinie im Wasser.
wl=next(river(JX)+q*.05 for q in range(60,200) if hit(JX,river(JX)+q*.05)[2]!='Water'); WZ=hit(JX,river(JX))[0]; deck=WZ+.62
land=next(wl+q*.05 for q in range(0,160) if hit(JX,wl+q*.05)[0]>=deck-.02); end=wl-4.4
p=Plant(3); box=flora.box; y=land+.35; i=0
while y-.30>end:
    dz=p.r.uniform(0,.012); box(p,'Accent',JX-.85+p.r.uniform(-.03,.03),JX+.85+p.r.uniform(-.03,.03),y-.29,y,deck-.07+dz,deck+dz); y-=.32
for sx in(-.62,.62): box(p,'Bark',JX+sx-.06,JX+sx+.06,end+.05,land+.2,deck-.215,deck-.075)
rows=[end+.35+q*(wl-.6-end)/2 for q in range(3)]
for q,yy in enumerate(rows):
    for sx in(-.95,.95):
        g=min(hit(JX+sx,yy)[0],WZ); p.limb('Bark',[((JX+sx,yy,g-.6),.105),((JX+sx,yy,deck+(.62 if q==0 else .16)),.095)],7,cap=True)
commit(p,'steg',JETTY); jetty=[(JX,(land+.35+end)/2,deck-.10),(1.8,land+.35-end,.20)]
collision=[dict(name='Steg',center=[round(v,3) for v in jetty[0]],size=[round(v,3) for v in jetty[1]],yaw=0)]
# ---------- Baumstümpfe und liegende Stämme am Waldrand
cand=[]
for i in order:
    x,y=D[i]; c=cell(x,y)
    if not 9<hd[i]<75 or not 2<tree_near(x,y)<6.5 or c==JETTY: continue
    f='Pale' if role(c,'Pale')=='White' else 'Accent' if role(c,'Accent')=='Gold' else None
    if f and any(k in('fir','pine') and hypot(x-u,y-v)<9 for a in(-1,0,1) for b in(-1,0,1) for u,v,k in grid[floor(x/8)+a,floor(y/8)+b]): cand.append((x,y,f))
used=[];nl=ns=0
for x,y,f in cand:
    if any(hypot(x-a,y-b)<30 for a,b in used) or any(hypot(x-a,y-b)<2.3 for _,a,b in placed): continue
    want='log' if nl<11 and nl*2<=ns else 'stump'
    if nl>=11 and ns>=20: break
    q=Random(int(x*100)); yaw=q.random()*tau; p=Plant(q.randrange(1<<30))
    if want=='log':
        L=q.uniform(2.6,4.2); ends=[(x+cos(yaw)*L*t,y+sin(yaw)*L*t) for t in(-.55,-.25,.25,.55)]
        zs=[hit(*e)[0] for e in ends]
        if hit(x,y)[1].z<.975 or not all(free(*e,.35,trunk=.7) for e in ends) or max(abs(hit(x,y)[0]+(zs[-1]-zs[0])*t/1.1-z) for t,z in zip((-.55,-.25,.25,.55),zs))>.05 or any(hypot(a-u,b-v)<1.4 for a,b in ends for _,u,v in placed): want='stump'
        else:
            flora.log(p,f,L)
            if ground_plant(p,x,y,'stamm_liegend',yaw,(zs[-1]-zs[0])/(1.1*L),(zs[1]+zs[2])/2): nl+=1; used.append((x,y)); collision.append(dict(name='Log',center=[round(x,3),round(y,3),round(hit(x,y)[0]+.24,3)],size=[round(L,2),.52,.48],yaw=round(degrees(yaw),1)))
            continue
    if want=='stump' and ns<20 and free(x,y,.5):
        flora.stump(p,f)
        if ground_plant(p,x,y,'stumpf'): ns+=1; used.append((x,y))
print('Stümpfe',ns,'Stämme',nl,'Steg',jetty,round(time.time()-T0,1),flush=True)
# ---------- Objekte schreiben
json.dump(dict(removed=removed,tight=tight,sight=[[list(q) for q in s] for s in sight],placed=placed,stands=stands),open(root/'layout.json','w'))
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; objs={}; mats={}
def lin(h): return [((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in(0,2,4)]+[1]
def mat(h):
    if h not in mats:
        m=mats[h]=bpy.data.materials.new(h); m.use_nodes=True; m.diffuse_color=lin(h); m.use_backface_culling=True
        b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=lin(h); b.inputs['Roughness'].default_value=.85
    return mats[h]
def make(name,h,vs,fs,ns):
    lo=V([min(v[i] for v in vs) for i in range(3)]); hi=V([max(v[i] for v in vs) for i in range(3)]); c=(lo+hi)/2
    me=bpy.data.meshes.new(name); me.from_pydata([v-c for v in vs],[],fs); me.materials.append(mat(h)); me.update()
    assert not me.validate(verbose=False),name
    me.normals_split_custom_set(ns); o=bpy.data.objects.new(name,me); o.location=c; sc.collection.objects.link(o)
    objs[name]=dict(center=[round(v,5) for v in c],size=[round(v,5) for v in hi-lo],color=[int(h[i:i+2],16) for i in(0,2,4)],transparency=0,material='SmoothPlastic',triangles=len(fs),file='OP_Nature'+('N' if c.y>0 else 'S')+('W' if c.x<0 else 'E')+'.glb')
for ((cx,cy),r),(vs,fs,ns) in sorted(cells.items()):
    h=PAL[r]; sec='OP_Nature'+('N' if cy>=4 else 'S')+('W' if cx<5 else 'E')+'.glb'; k=ceil(len(fs)/9500)
    for a in range(k):
        # Bei Überlänge in Streifen teilen, Pflanzenteile bleiben dabei ganz genug für nahtlose Flächen
        o=sorted(range(len(fs)),key=lambda i:vs[fs[i][0]].x) if k>1 else range(len(fs)); sel=list(o)[a*len(fs)//k:(a+1)*len(fs)//k]
        used={}; V2=[];F2=[];N2=[]
        for i in sel:
            f=[]
            for q in fs[i]:
                if q not in used: used[q]=len(V2); V2.append(vs[q])
                f.append(used[q])
            F2.append(tuple(f)); N2+=ns[i*3:i*3+3]
        name=f'Nature_{cx:02}_{cy:02}{"" if k==1 else "_"+"abcd"[a]}_{h}'; make(name,h,V2,F2,N2); objs[name]['file']=sec
bpy.context.view_layer.update(); up=Path.home()/'RobloxUploads'; sha={}
for sec in sorted({o['file'] for o in objs.values()}):
    for o in sc.objects: o.select_set(objs[o.name]['file']==sec)
    bpy.ops.export_scene.gltf(filepath=str(up/sec),use_selection=True,export_format='GLB',export_animations=False,export_cameras=False,export_lights=False)
    sha[sec]=hashlib.sha256((up/sec).read_bytes()).hexdigest()
tot=sum(o['triangles'] for o in objs.values())
(root/'manifest.json').write_text(json.dumps(dict(asset='OP_Nature',sha256=sha,frame='world',objects=objs,collision=collision,removedTrunks=[dict(index=i,x=x,y=y) for i,x,y in removed],replaces=sorted(replaces)),indent=1))
bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=str(root/'Nature.blend'),compress=True)
print({k:(v,round(tcount[k]/v)) for k,v in sorted(census.items())}); print('SUMME',len(objs),tot,'ersetzt',len(replaces),{s:sum(o['file']==s for o in objs.values()) for s in sha},round(time.time()-T0,1))

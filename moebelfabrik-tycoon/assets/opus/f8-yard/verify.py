"""Checks the exported files, not the build. bash run.sh verify.py"""
import sys,hashlib; from pathlib import Path
sys.dont_write_bytecode=True; sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy,numpy as np
from net import *
from math import radians
from collections import defaultdict
bpy.ops.wm.read_factory_settings(use_empty=True)
M=json.loads((here/'manifest.json').read_text()); bad=[]; out={}
def ck(name,ok,info=''):
    out[name]=dict(ok=bool(ok),info=str(info)); print('ok  ' if ok else 'BAD ',name,info)
    if not ok: bad.append(name)
def load(a):
    f=here/(a+'.glb'); before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(f)); bpy.context.view_layer.update(); r={}
    for o in set(bpy.data.objects)-before:
        me=o.data; me.calc_loop_triangles(); m=np.array(o.matrix_world); v=np.array([w.co for w in me.vertices])@m[:3,:3].T+m[:3,3]; r[o.name.split('.')[0]]=v[np.array([t.vertices for t in me.loop_triangles])]
    return r,hashlib.sha256(f.read_bytes()).hexdigest()
G,sha=load('F8_Yard'); obj={k:v for g in M['groups'].values() for k,v in g['objects'].items()}
ck('names and hash',set(G)==set(obj) and sha==M['sha256'],len(G))
ck('sizes',all(abs(G[k].reshape(-1,3).min(0)-(np.array(o['center'])-np.array(o['size'])/2)).max()<2e-4 and abs(G[k].reshape(-1,3).max(0)-(np.array(o['center'])+np.array(o['size'])/2)).max()<2e-4 and len(G[k])==o['triangles'] for k,o in obj.items()))
Pr,sp=load('F8_Props'); ck('props',set(Pr)==set(M['props']['objects']) and sp==M['props']['sha256'],len(Pr))
for n in sorted({k.split('_')[0] for k in Pr}):
    t=sum(len(v) for k,v in Pr.items() if k.startswith(n+'_')); c=sum(k.startswith(n+'_') for k in Pr)
    if n=='PropCar': ck('car',t<=320 and c<=4,(t,c))
grp=lambda k:next(g for g in M['groups'] if k.startswith(g+'_'))
fn=lambda T: np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
flatz=lambda T: (np.ptp(T[:,:,2],axis=1)<1e-4)&(np.abs(fn(T)[:,2])>1e-7)
# ---- plan: every place of a fine grid has the surface and the height the plan asks for
rng=np.random.default_rng(3); pts=np.c_[rng.uniform(-49.5,49.5,60000),rng.uniform(-54.9,56.9,60000)]
def cover(T,P):
    """count of upward triangles above each point"""
    n=np.zeros(len(P),int)
    for t in T:
        a,b,c=t[:,:2]; i=np.nonzero((P>=t[:,:2].min(0)).all(1)&(P<=t[:,:2].max(0)).all(1))[0]
        if len(i): q=P[i]; s=lambda u,v:(v[0]-u[0])*(q[:,1]-u[1])-(v[1]-u[1])*(q[:,0]-u[0]); n[i[(s(a,b)>=0)&(s(b,c)>=0)&(s(c,a)>=0)]]+=1
    return n
want={'asphalt':'505961','area':'5A636B','kerb':'E9E6DA','pave':'CBCCC5','hall':'CBCCC5','store':'CBCCC5'}; H={'asphalt':Z['asphalt'],'area':Z['asphalt'],'kerb':Z['kerb'],'pave':Z['pave'],'hall':Z['hall'],'store':Z['store']}
reg=np.array([region(*p) for p in pts]); wrong=0; tot=np.zeros(len(pts),int)
for (col,h) in {(want[r],H[r]) for r in want}:
    T=G['Yard_'+col]; T=T[flatz(T)&(np.abs(T[:,0,2]-h)<1e-4)]; c=cover(T,pts); tot+=c; w=np.isin(reg,[r for r in want if (want[r],H[r])==(col,h)]); edge=(c>0)!=w; wrong+=edge.sum()
ck('surface of the plan',wrong<=150,f'{wrong} of 60000 points differ (arcs are drawn with straight pieces)'); ck('one surface everywhere',(tot==1).mean()>.9995,(tot!=1).sum())
# ---- open edges and normals of the ground net: colours together must close, only the outer rim may be open
E=defaultdict(int)
for col in {want[r] for r in want}:
    for t in G['Yard_'+col]:
        q=[tuple(np.round(p,3)) for p in t]
        for i in range(3): E[q[i],q[(i+1)%3]]+=1
rim=[e for e in E if E.get((e[1],e[0]),0)==0]; inner=[e for e in rim if not all(p[2]<-.2 for p in e) and not all(abs(p[1]+55)<1e-3 for p in e)]
# walls run from the higher to the lower surface, so three faces never meet
ck('ground closed',not inner,(len(rim),inner[:3])); ck('ground edge used once',all(v==1 for v in E.values()),sum(v>1 for v in E.values()))
up=[k for k,T in G.items() if k.startswith(('Yard_','Lines_')) and (fn(T)[flatz(T)][:,2]<0).any()]; ck('flat faces look up',not up,up)
# ---- normals and closed bodies: every shell must hold a positive volume, open edges only where the ground or another body hides them
def shells(T):
    ix={}; F=[[ix.setdefault(tuple(np.round(p,4)),len(ix)) for p in t] for t in T]; par=list(range(len(ix)))
    def f(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    for a,b,c in F: par[f(a)]=f(b); par[f(b)]=f(c)
    s=defaultdict(list)
    for i,t in enumerate(F): s[f(t[0])].append(i)
    return F,s
from mathutils import Vector
from mathutils.bvhtree import BVHTree
neg=[];openbad=[]
def bvh(Ts): A=np.concatenate(Ts); return BVHTree.FromPolygons([Vector(p) for p in A.reshape(-1,3)],[(3*i,3*i+1,3*i+2) for i in range(len(A))]),A
seen=0
for g in M['groups']:
    ks=[k for k in G if grp(k)==g and not k.startswith(('Yard_','Lines_'))]
    if not ks: continue
    B,A=bvh([G[k] for k in ks]); 
    # rays from random places outside must meet the front of the first face
    lo,hi=A.reshape(-1,3).min(0),A.reshape(-1,3).max(0); nA=fn(A); ctr=A.mean(1); pick=rng.choice(len(A),min(len(A),1500),replace=False)
    for i in pick:
        for _ in range(4):
            d=rng.normal(size=3); d[2]=abs(d[2])*.6+.05; d/=np.linalg.norm(d); o=ctr[i]+d*130; h=B.ray_cast(Vector(o),Vector(-d))
            if h[0] is not None:
                seen+=1
                back=lambda h: h[0] is not None and nA[h[2]]@d<-.06*np.linalg.norm(nA[h[2]])
                # a ray may slip through exactly on an edge: a real hole also shows 2 mm beside it
                if back(h) and sum(back(B.ray_cast(Vector(o+rng.normal(size=3)*.002),Vector(-d))) for _ in range(8))>=2: openbad.append((g,tuple(np.round(ctr[h[2]],2))))
ck('no back sides in view',not openbad,(seen,'rays',len(openbad),openbad[:6]))
# ---- double faces: upward or same-facing planes closer than 6 mm that overlap, between all meshes and the ground of the game
def boxes(T): return T.min(1),T.max(1)
def samples(t): return [(t[0]*a+t[1]*b+t[2]*(1-a-b)) for a,b in((1/3,1/3),(.7,.15),(.15,.7),(.15,.15),(.45,.45),(.05,.48),(.48,.05))]
final=[k for k in G if not k.startswith('Site_')]
def doubles(keys):
    Ts=np.concatenate([G[k] for k in keys]); own=np.concatenate([np.full(len(G[k]),i) for i,k in enumerate(keys)]); n=fn(Ts); a=np.linalg.norm(n,axis=1); ok=a>2e-4; Ts,own,n=Ts[ok],own[ok],n[ok]/a[ok][:,None]; B=BVHTree.FromPolygons([Vector(p) for p in Ts.reshape(-1,3)],[(3*i,3*i+1,3*i+2) for i in range(len(Ts))]); r=[]
    for i,t in enumerate(Ts):
        for p in samples(t):
            o=p+n[i]*.0055; h=B.ray_cast(Vector(o),Vector(-n[i]),.0109); s=0
            while h[0] is not None and s<4:
                j=h[2]
                if j!=i and n[j]@n[i]>.99 and own[j]!=own[i]: r.append((keys[own[i]],keys[own[j]],tuple(np.round(p,3)))); break
                o=np.array(h[0])-n[i]*2e-5; rest=.0109-((p+n[i]*.0055-o)@n[i]); 
                if rest<=0: break
                h=B.ray_cast(Vector(o),Vector(-n[i]),rest); s+=1
    return r
d=doubles(list(G)); kinds=defaultdict(list)
for a,b,p in d: kinds[tuple(sorted((a,b)))].append(p)
ck('no double faces (6 mm)',not d,'; '.join(f'{a} {b} {len(v)} '+' '.join(str(c) for c in v[0]) for (a,b),v in kinds.items()))
# marks in the same colour and height must not overlap
T=np.concatenate([G[k] for k in G if k.startswith('Lines_')]); q=np.concatenate([T.mean(1)]+[T[:,i]*.8+T.mean(1)*.2 for i in range(3)])[:,:2]; ck('marks do not cross',(cover(T,q)==1).all(),q[cover(T,q)!=1][:4].round(2).tolist())
# game surfaces the yard must keep 6 mm away from: name, box, height
GAME=[('dirt',-49.9,49.9,-44.9,44.9,.010),('track',-12.5,24.1,-26.8,-12.2,.016)]+[('floor '+k,*PADS[k],.040 if k in'ZK' else .025) for k in PADS]
gb=[]
for k,T in G.items():
    if k.startswith(('Site_','Extras_')): continue
    T=T[flatz(T)]; c=T.mean(1)
    for n,a,b,cc,dd,h in GAME: m=(c[:,0]>a)&(c[:,0]<b)&(c[:,1]>cc)&(c[:,1]<dd)&(np.abs(c[:,2]-h)<.0059)&(fn(T)[:,2]>0); gb+= [(k,n)]*int(m.sum())
ck('away from the ground of the game',not gb,gb[:4])
# ---- nothing in the road
hit=[]
for k,T in G.items():
    if k.startswith(('Yard_','Lines_')): continue
    for t in T:
        if t[:,2].min()>4.5 or t[:,2].max()<.0: continue
        for p in samples(t)+list(t):
            if .06<p[2]<4.5 and road(p[0],p[1],0): hit.append((k,tuple(np.round(p,2)))); break
ck('nothing in the road (below 4.5 m)',not hit,(len(hit),hit[:5]))
S=[(g,*s) for g,v in M['groups'].items() for s in v['solids']]
def rectpts(x,y,w,d,yaw,n=9): c,s=cos(radians(yaw)),sin(radians(yaw)); return [(x+u*c-v*s,y+u*s+v*c) for i in range(n) for j in range(n) for u,v in[((i/(n-1)-.5)*w,(j/(n-1)-.5)*d)]]
sh=[s for s in S if any(road(*p,0) for p in rectpts(s[1],s[2],s[3],s[4],s[7],41 if max(s[3],s[4])>20 else 13))]; ck('no collision in the road',not sh,sh[:4]); ck('collisions',True,len(S))
butt=[(s[0],n) for s in S for n,(x,y) in BUTTONS.items() if not s[0].startswith('Site_') and any(abs(p[0]-x)<.83 and abs(p[1]-y)<.83 for p in rectpts(s[1],s[2],s[3],s[4],s[7],25))]; ck('buttons free',not butt,butt)
sb=[(s[0],n) for s in S for n,(x,y) in BUTTONS.items() if s[0].startswith('Site_') and n==s[0][5:]+'Base' and any(abs(p[0]-x)<1.6 and abs(p[1]-y)<1.6 for p in rectpts(s[1],s[2],s[3],s[4],s[7],25))]; ck('button of each building site free',not sb,sb)
ck('sign of the company free',not [k for k,T in G.items() if not k.startswith(('Yard_','Lines_')) for t in T if (t[:,0].max()>SIGN[0] and t[:,0].min()<SIGN[1] and t[:,1].max()>-54.3 and t[:,1].min()<SIGN[3])])
way=[(-7.2,-44.6),(-6.6,-42.6),(-6.6,-34.6),(-5.4,-34.6),(-5.4,-42.6),(-4.8,-44.6)]; wb=[]
for (a,b),(c,d_) in list(zip(way,way[1:])):
    for i in range(40):
        p=(a+(c-a)*i/39,b+(d_-b)*i/39)
        for s in S:
            if not s[0].startswith('Site_') and any(hypot(q[0]-p[0],q[1]-p[1])<.45 for q in rectpts(s[1],s[2],s[3],s[4],s[7],7)): wb.append(s)
ck('way of the customers free',not wb,wb[:3])
gate=[s for s in S if s[1]-s[3]/2<TOR['x1'] and s[1]+s[3]/2>TOR['x0'] and s[2]<-53]; ck('gate 8 m clear',not gate,gate)
for g in('Site_H2','Site_H3','Site_H4','Site_Z','Site_K'):
    a,b,c,d_=PADS[g[5:]]; v=np.concatenate([G[k] for k in G if grp(k)==g]).reshape(-1,3); ck(g+' inside its place',v[:,0].min()>=a and v[:,0].max()<=b and v[:,1].min()>=c and v[:,1].max()<=d_)
# the meshes are covered by their solids (what looks solid is solid)
roof=[]
for k,v in json.loads((P/'assets/opus/market4/manifest.json').read_text(encoding='utf8'))['objects'].items():
    if not k.startswith(('KRoof_','KWalls_','KBase_')): continue
    lo=np.array(v['center'])-np.array(v['size'])/2; hi=np.array(v['center'])+np.array(v['size'])/2
    for e,T in G.items():
        if e.startswith('Extras_'): m=(T.max(1)>lo).all(1)&(T.min(1)<hi).all(1); roof+=[(e,k)]*int(m.any())
ck('props clear of the real market',not roof,roof)
# ---- marks against the plan
W=G['Lines_F4F1E4']; ck('no yellow at the docks',not any(k.startswith('Lines_') and k!='Lines_F4F1E4' for k in G)); flat2=lambda p: cover(W,np.array([p]))[0]>0
miss=[('dash',m) for m in N['mittelstriche'] if not flat2((m[0]+.01,m[1]+.013))]+[('arrow',a) for a in N['pfeile'] if not flat2((a[0]+.01,a[1]+.013))]+[('stop',h) for h in N['haltelinien'] if not flat2((h['x']+.01,h['y']+.013))]
for z in N['zebra']:
    ys=np.linspace(z['y0']+.02,z['y1']-.02,400); c=cover(W,np.c_[np.full(400,z['x']+.03),ys])>0; share=c.mean(); 
    if not .42<share<.62: miss.append(('zebra',z,share))
ck('marks as in the plan',not miss,miss[:4])
# ---- budget: finished yard against today
old=json.loads((P/'assets/opus/plot/manifest.json').read_text())['objects']; o1=[v['triangles'] for k,v in old.items() if k.split('_')[0] in('Yard','Lines','Fence','Posts','Plants')]
kp=[v['triangles'] for k,v in json.loads((P/'assets/opus/market4/manifest.json').read_text(encoding='utf8'))['objects'].items() if k.startswith('KPath_')]
D=M.get('drives'); ck('drives there',D is not None and len(D['yards'])==6)
Dr,sd=load('F8_Drives'); want={k:o for y in D['yards'].values() for k,o in y['objects'].items()}; ck('drives names, hash, sizes',set(Dr)==set(want) and sd==D['sha256'] and all(len(Dr[k])==o['triangles'] and abs(np.ptp(Dr[k].reshape(-1,3),axis=0)-o['size']).max()<2e-4 for k,o in want.items()),len(Dr))
# the marks lie 12 mm above the exported ground, wherever they are
sys.path.insert(0,str(here.parent/'f8-ground')); from plan import YARDS
gf=here.parent/'f8-ground/F8_Ground.glb'; ck('made for this ground',D['ground']==hashlib.sha256(gf.read_bytes()).hexdigest())
before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(gf)); new=[o for o in set(bpy.data.objects)-before if o.type=='MESH']; have={o.name.split('.')[0] for o in new}
gone={r.split('.')[-1] for r in json.loads((P/'assets/opus/f1-horizon/manifest.json').read_text())['replaces']}
with bpy.data.libraries.load(str(P/'assets/wm01/Werkstueck.blend')) as (a,b): b.objects=[n for n in a.objects if n.startswith('Ground_') and n not in have and n not in gone]
for o in b.objects: bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update(); V3=[];TG=[]
for o in new+list(b.objects):
    if not o.name.startswith('Ground_'): continue
    me=o.data; me.calc_loop_triangles(); m=np.array(o.matrix_world); v=np.array([w.co for w in me.vertices])@m[:3,:3].T+m[:3,3]; t=v[np.array([t.vertices for t in me.loop_triangles])]; V3.append(t); TG+=[o.name.split('_')[3]]*len(t)
V3=np.concatenate(V3)
for n,y in D['yards'].items():
    Y=YARDS[n]; L=Dr[f'Drive{n}_F4F1E4']; near=np.linalg.norm(V3[:,:,:2].mean(1)-Y.world((24,-75)),axis=1)<90; Q=V3[near]; tg=np.array(TG)[near]; B=BVHTree.FromPolygons([Vector(p) for p in Q.reshape(-1,3)],[(3*i,3*i+1,3*i+2) for i in range(len(Q))]); d=[];off=0
    for t in L:
        for p in samples(t):
            h=B.ray_cast(Vector((*Y.world(p[:2]),50)),Vector((0,0,-1)))
            if h[0] is None or tg[h[2]]!='Asphalt': off+=1
            else: d.append(p[2]+Y.z-h[0].z)
    e=y['objects'][f'Drive{n}_F4F1E4']; ck('drive marks '+n,min(d)>.0105 and max(d)<.0135 and off==0 and L[:,:,1].max()<=-55 and (fn(L)[:,2]>0).all(),(len(L),'height mm',round(min(d)*1000,1),round(max(d)*1000,1),'not on asphalt',off))
dm=1; dt=max(len(v) for v in Dr.values())
nm=len(final)+dm; nt=sum(len(G[k]) for k in final)+dt; b0,b1=len(o1)+len(kp),sum(o1)+sum(kp)
ck('budget meshes',nm-b0<=25,(nm,'with one drive, today',b0,'more',nm-b0)); ck('budget triangles',nt-b1<=8000,(nt,'today',b1,'more',nt-b1))
sm=sum(k.startswith('Site_') for k in G); st=sum(len(G[k]) for k in G if k.startswith('Site_')); print('building sites together',sm,st)
(here/'check.json').write_text(json.dumps(dict(ok=not bad,checks=out),indent=1)); print('RESULT','OK' if not bad else bad); assert not bad

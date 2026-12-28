"""bash run.sh export.py, after ground.py. Changed meshes -> F8_Ground.glb, Ground.blend, ground.json. New drive surface -> collision.json."""
import sys,hashlib,pickle; from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from world import *
from mathutils.geometry import delaunay_2d_cdt
st=pickle.loads((root/'.state.pkl').read_bytes()); names,P,N,O,T,P0,O0,T0=[st[k] for k in('names','P','N','O','T','P0','O0','T0')]
NEW,OLD=Surface(P),Surface(P0)
# ---------- Collision. WMGround does not come from the visible triangles but from assets/wm02/ground.json, a coarser net of them.
J=np.array(json.loads((assets/'wm02/ground.json').read_text())).reshape(-1,3,3); JS=Surface(J)
def grid(y):
    """Places of a yard that change, 1 m grid, 2 m wider."""
    n=112; u=np.arange(-n,n+1); p=np.stack(np.meshgrid(u+round(y.ox),u+round(y.oy),indexing='ij'),-1).astype(float); w=weight(y,p); m=y.outside(p)<=4
    for i,j in np.argwhere(w>0): 
        a,b=NEW.hit(*p[i,j])[0],OLD.hit(*p[i,j])[0]
        if a is None or b is None or abs(a-b)>.002: m[i,j]=True
    for i in GONE:
        k,x,yy,a=net['sites'][i]
        if y.name=='Sued': m|=rectdist(p,x,yy,a,*size(k))<=.5
    k=m.copy()
    for a in range(-2,3):
        for b in range(-2,3): k|=np.roll(np.roll(m,a,0),b,1)
    return k,(round(y.ox)-n,round(y.oy)-n)
def lattice(k): return np.array([(i/k,j/k,1-i/k-j/k) for i in range(k+1) for j in range(k+1-i)])
take={}; group={n:n for n in YARDS} # yards whose triangles touch are filled together
for n,y in YARDS.items():
    m,(gx,gy)=grid(y)
    for i,t in enumerate(J):
        lo,hi=t[:,:2].min(0),t[:,:2].max(0)
        if hi[0]<gx or hi[1]<gy or lo[0]>gx+224 or lo[1]>gy+224: continue
        l=np.linalg.norm(t[:,:2]-np.roll(t[:,:2],1,0),axis=1).max(); q=lattice(max(1,int(np.ceil(l/1.2))))@t[:,:2]; a=np.round(q-(gx,gy)).astype(int); ok=((a>=0)&(a<225)).all(1); a=a[ok]
        if len(a) and m[a[:,0],a[:,1]].any(): 
            if i in take: a,b=group[take[i]],group[n]; group={k:a if v==b else v for k,v in group.items()}
            take[i]=n
k3=lambda p: (round(float(p[0]),4),round(float(p[1]),4))
def halves(t):
    """The wedges wm02-ground.luau makes of one triangle: place and number."""
    a,b,c=[np.array((p[0],p[2],-p[1]))/.28 for p in t]; l=lambda u,v: np.linalg.norm(u-v)
    if l(a,b)>l(b,c): a,c=c,a
    if l(a,c)>l(b,c): a,b=b,a
    d=(c-b)/l(c,b); h=b+d*((a-b)@d); return sum(l(a,h)>=.002 and l(q,h)>=.002 for q in(b,c))
TOL=dict(Asphalt=.01,Yard=.004,Curb=.015,Walk=.015,Paving=.03,Meadow=.05,Shingle=.06,Water=.25); col={}
allp=P.reshape(-1,3); allt=np.repeat(T,3)
nb=np.min([y.outside(P[:,:,:2].mean(1)) for y in YARDS.values()],0)<3 # close to a yard the middle of every edge counts too
allp=np.concatenate([allp,((P[nb]+np.roll(P[nb],-1,1))/2).reshape(-1,3),P[nb].mean(1)]); allt=np.concatenate([allt,np.repeat(T[nb],3),T[nb]])
# no notches, no holes of one triangle, no outline that touches itself
vert=defaultdict(set); side=defaultdict(set)
for i,t in enumerate(J):
    for k in range(3): vert[k3(t[k])].add(i); side[frozenset((k3(t[k]),k3(t[(k+1)%3])))].add(i)
while True:
    more={}
    for i,t in enumerate(J):
        if i not in take:
            b=[j for k in range(3) for j in side[frozenset((k3(t[k]),k3(t[(k+1)%3])))] if j in take]
            if len(b)>1: more[i]=take[b[0]]
    if not more:
        out_=defaultdict(int)
        for e,f in side.items():
            if sum(j in take for j in f)==1:
                for p in e: out_[p]+=1
        for p,k in out_.items():
            if k>2: w_=next(take[j] for j in vert[p] if j in take); more|={j:w_ for j in vert[p] if j not in take}
    if not more: break
    take|=more
for i in take:
    for f in [side[frozenset((k3(J[i,k]),k3(J[i,(k+1)%3])))] for k in range(3)]:
        for j in f:
            if j in take and group[take[i]]!=group[take[j]]: a,b=group[take[i]],group[take[j]]; group={k:a if v==b else v for k,v in group.items()}
for n in dict.fromkeys(group.values()):
    ys=[YARDS[k] for k,v in group.items() if v==n]
    I=[i for i,m in take.items() if group[m]==n]; E=defaultdict(list)
    for i in I:
        for k in range(3): a,b=k3(J[i,k]),k3(J[i,(k+1)%3]); E[min(a,b),max(a,b)].append((a,b))
    edge=[v[0] for v in E.values() if len(v)==1]; nxt=defaultdict(list)
    for a,b in edge: nxt[a].append(b)
    assert all(len(v)==1 for v in nxt.values()),(n,'outline touches itself'); loops=[]; left=set(nxt)
    while left:
        a=min(left); l=[a]; left.discard(a); b=nxt[a][0]
        while b!=a: l.append(b); left.discard(b); b=nxt[b][0]
        loops.append(l)
    hz={k3(p):float(p[2]) for i in I for p in J[i]}; area=area2(J[I]).sum(); Q=Surface(J[I])
    seg=np.array([(a,b) for a,b in edge]); c=np.mean([(y.ox,y.oy) for y in ys],0)
    def off(p): d=seg[:,1]-seg[:,0]; t=np.clip(((p-seg[:,0])*d).sum(1)/(d*d).sum(1),0,1); return np.linalg.norm(seg[:,0]+d*t[:,None]-p,axis=1).min()
    cand={}
    for p,t in zip(allp[np.linalg.norm(allp[:,:2]-c,axis=1)<330],allt[np.linalg.norm(allp[:,:2]-c,axis=1)<330]):
        q=k3(p)
        if Q.hit(*q)[0] is None or off(np.array(q))<1. or min(y.outside(np.array(q)) for y in ys)<.03: continue # the yard itself is flat and has its own corners
        if q not in cand or TOL[t]<cand[q][1]: cand[q]=(float(p[2]),TOL[t])
    cq=np.array(list(cand)); cz=np.array([v[0] for v in cand.values()]); ct=np.array([v[1] for v in cand.values()])
    ox=[(p,hz[p]) for l in loops for p in l]; at={p:i for i,(p,_) in enumerate(ox)}; con=[(at[a],at[b]) for a,b in edge]
    for y in ys:
        cor=y.world(np.array([(X0,Y0),(20,Y0),(28,Y0),(X1,Y0),(X1,Y1),(X0,Y1)])); base=len(ox); ox+=[(tuple(p),y.z) for p in cor]; con+=[(base+i,base+(i+1)%6) for i in range(6)]
    pick=set()
    for turn in range(80):
        L=ox+[(tuple(cq[i]),cz[i]) for i in sorted(pick)]
        vs,_,fs,ov,_,_=delaunay_2d_cdt([Vector((p[0]-c[0],p[1]-c[1])) for p,_ in L],con,[],0,2e-3)
        v3=[]
        for v,o in zip(vs,ov): i=min(o) if o else None; v3.append((*L[i][0],L[i][1]) if o else (v[0]+c[0],v[1]+c[1],NEW.hit(v[0]+c[0],v[1]+c[1])[0]))
        v3=np.array(v3); F=[]
        for f in fs:
            p=v3[list(f)]; m=p.mean(0)
            if Q.hit(m[0],m[1])[0] is None or area2(p[None])[0]<1e-5: continue
            rim=len(ox)-6*len(ys)
            if all(o and min(o)<rim for o in(ov[i] for i in f)) and abs(flat(p[None])[0,0,2])<.17: continue # a crack of the old net between three points of the outline
            F.append(p)
        F=np.array(F); U=Surface(F); z=[U.hit(*q) for q in cq]; e=np.array([abs(h[0]-w)/t if h[0] is not None else 0 for h,w,t in zip(z,cz,ct)]); bad={}
        for i in np.nonzero(e>1)[0]:
            j=z[i][1]
            if i not in pick and(j not in bad or e[i]>e[bad[j]]): bad[j]=i
        if not bad: break
        pick|=set(bad.values())
    sl=np.degrees(np.arccos(np.clip(np.abs(flat(F)[:,0,2]),-1,1))); alt=[2*area2(p[None])[0]/max(np.linalg.norm(p[:,:2]-np.roll(p[:,:2],1,0),axis=1)) for p in F]
    print([y.name for y in ys],'removed',len(I),'new',len(F),'turns',turn,'area',round(area,2),round(area2(F).sum(),2),'loops',[len(l) for l in loops],'steepest',round(sl.max(),1),'of',round(float(area2(F)[sl.argmax()]),2),'thinnest',round(min(alt),4),'left',round(float(e.max()),2),flush=True)
    for i in np.argsort(-sl)[:6]: print('   ',round(sl[i],1),[(y.name,y.local(F[i][:,:2].mean(0)).round(1).tolist()) for y in ys],F[i].round(2).tolist())
    assert abs(area-area2(F).sum())<.05
    col[n]=dict(yards=[y.name for y in ys],loops=[[list(p) for p in l] for l in loops],remove=int(sum(halves(J[i]) for i in I)),removeTriangles=len(I),add=int(sum(halves(p) for p in F)),triangles=[[round(float(v),4) for v in p.ravel()] for p in F],removed=I)
(root/'collision.json').write_text(json.dumps(col,separators=(',',':')))
# ---------- Meshes
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; mats={}
def lin(h): return [((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in(0,2,4)]+[1]
objs={}; gone=[]
for i,n in enumerate(names):
    a,b=P0[O0==i],P[O==i]
    if len(a)==len(b) and np.array_equal(a,b): continue
    old=dict(center=((a.reshape(-1,3).min(0)+a.reshape(-1,3).max(0))/2).round(5).tolist(),size=np.ptp(a.reshape(-1,3),0).round(5).tolist())
    if not len(b): gone.append(n); objs[n]=dict(old=old,triangles=0,trianglesBefore=len(a)); continue
    soft=tag(n)=='Meadow'; nn=N[O==i]; ix={}; vs=[]; fs=[]
    for t in b:
        q=[]
        for p in t:
            k=tuple(np.round(p,4))
            if k not in ix: ix[k]=len(vs); vs.append(p)
            q.append(ix[k])
        fs.append(q)
    good=[k for k,f in enumerate(fs) if len(set(f))==3]; fs=[fs[k] for k in good]; nn=nn[good]
    v=np.array(vs); lo,hi=v.min(0),v.max(0); c=(lo+hi)/2; h=n[-6:]; me=bpy.data.meshes.new(n); me.from_pydata([tuple(p) for p in v-c],[],fs)
    if h not in mats: m=mats[h]=bpy.data.materials.new(h); m.use_nodes=True; m.diffuse_color=lin(h); s=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); s.inputs['Base Color'].default_value=lin(h); s.inputs['Roughness'].default_value=.85; m.use_backface_culling=True
    me.materials.append(mats[h]); me.update(); before=len(me.polygons)
    if me.validate(): print('validate',n,before,len(me.polygons))
    if soft:
        assert before==len(me.polygons),n; me.shade_smooth(); me.normals_split_custom_set([tuple(q) for q in nn.reshape(-1,3)])
    o=bpy.data.objects.new(n,me); o.location=c; sc.collection.objects.link(o); assert len(me.polygons)<20000
    objs[n]=dict(center=c.round(5).tolist(),size=(hi-lo).round(5).tolist(),old=old,triangles=len(me.polygons),trianglesBefore=len(a))
bpy.context.view_layer.update(); out=root/'F8_Ground.glb'; bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',export_animations=False,export_cameras=False,export_lights=False)
bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=str(root/'Ground.blend'),compress=True)
(root/'ground.json').write_text(json.dumps(dict(asset='F8_Ground',frame='world',sha256=hashlib.sha256(out.read_bytes()).hexdigest(),triangles=dict(before=sum(o['trianglesBefore'] for o in objs.values()),after=sum(o['triangles'] for o in objs.values())),yards=st['report'],gone=gone,objects=objs),indent=1,default=str))
print('DONE',len(objs),'gone',gone,sum(o['trianglesBefore'] for o in objs.values()),sum(o['triangles'] for o in objs.values()),'MB',round(out.stat().st_size/1e6,2),'wedges',{n:(c['remove'],c['add']) for n,c in col.items()})

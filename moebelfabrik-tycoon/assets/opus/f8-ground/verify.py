"""bash run.sh verify.py : reads both GLBs back, puts them into the old world and checks the result. Writes check.json."""
import sys; from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from world import *
G,B,C=[json.loads((root/f).read_text()) for f in('ground.json','objects.json','collision.json')]; res={}; bad=[]
def need(ok,*a):
    if not ok: bad.append(a); print('BAD',*a)
old=ground(); ob={}
for path in(assets/'opus/nature/Nature.blend',HORIZON,assets/'opus/houses/Houses.blend',assets/'opus/street/OP_Street.blend',assets/'opus/f1-life/F1_Life.blend'):
    for o in opened(path):
        if path==HORIZON and not o.name.startswith(('F1H_Nat','F1H_Wood','F1H_Fence')): continue
        if o.name not in replaced(): v,t=arrays(o); ob[o.name]=v[t]
new={}; ob2=dict(ob)
for f,info,dst in(('F8_Ground.glb',G,new),('F8_Objects.glb',B,ob2)):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(root/f)); bpy.context.view_layer.update(); n=0; worst=0
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        i=info['objects'][o.name]; assert o.data.name==o.name; v,t=arrays(o); n+=1; worst=max(worst,np.abs((v.min(0)+v.max(0))/2-i['center']).max(),np.abs(np.ptp(v,0)-i['size']).max()); need(len(t)==i['triangles']<20000,'triangles',o.name,len(t)); dst[o.name]=(v[t],corners(o)) if dst is new else v[t]
    need(n==sum('center' in i for i in info['objects'].values()),'count',f); need(worst<.001,'bounds',f,worst); res[f]=dict(meshes=n,bounds_mm=round(worst*1000,3))
for n,i in B['objects'].items():
    if 'center' not in i: ob2.pop(n)
now={n:g for n,g in old.items() if n not in G['objects']}|new
cat_=lambda d: (np.concatenate([d[n][0] for n in d]),np.concatenate([[tag(n)]*len(d[n][0]) for n in d]))
P0,T0=cat_(old); P1,T1=cat_(now); A,Z=Surface(P0),Surface(P1)
res['triangles']=dict(groundBefore=len(P0),groundAfter=len(P1),objectsBefore=sum(map(len,ob.values())),objectsAfter=sum(map(len,ob2.values())))
# collision before and after
J=np.array(json.loads((assets/'wm02/ground.json').read_text())).reshape(-1,3,3); rem={i for c in C.values() for i in c['removed']}; add=np.array([t for c in C.values() for t in c['triangles']]).reshape(-1,3,3)
K0,K1=Surface(J),Surface(np.concatenate([J[[i for i in range(len(J)) if i not in rem]],add])); res['wedges']=dict(removed=sum(c['remove'] for c in C.values()),added=sum(c['add'] for c in C.values()))
# steps: along every edge that only one triangle has, the surface beside it must have the same height
def steps(P,T,y,r):
    m=(y.outside(P[:,:,:2].mean(1))<r)&(T!='Water'); use=defaultdict(int); ends={}
    kk=lambda p: tuple(np.round(p,3))
    for t in P[m]:
        for k in range(3): a,b=kk(t[k]),kk(t[(k+1)%3]); e=(min(a,b),max(a,b)); use[e]+=1
    S=Surface(P); top=0; at=None; hole=0
    for (a,b),n in use.items():
        if n>1: continue
        a,b=np.array(a),np.array(b); l=np.linalg.norm(b[:2]-a[:2])
        if l<.01 or y.outside(a[None,:2])[0]>r-3: continue
        nrm=np.array((-(b-a)[1],(b-a)[0]))/l
        for s in(.25,.5,.75):
            p=a+(b-a)*s; h=[]
            for e in(.004,-.004):
                q=S.b.ray_cast(Vector((*(p[:2]+nrm*e),200)),Vector((0,0,-1))); h.append(q[0].z if q[0] else None)
            if None in h: hole+=1; at_=p.round(2).tolist(); holes.append(at_)
            elif abs(h[0]-h[1])>top: top,at=abs(h[0]-h[1]),p.round(2).tolist()
    return round(top*1000,1),at,hole
def ragged(P,T,y):
    """Metres of edge where asphalt meets pavement or meadow without a kerb between."""
    m=(y.outside(P[:,:,:2].mean(1))<45)&np.isin(T,('Asphalt','Walk','Meadow')); use=defaultdict(set)
    for t,g in zip(P[m],T[m]):
        k=[tuple(np.round(p,2)) for p in t]
        for i in range(3): use[frozenset((k[i],k[(i+1)%3]))].add(g=='Asphalt')
    return round(sum(float(np.linalg.norm(np.subtract(*map(np.array,e)))) for e,g in use.items() if len(g)==2 and len(e)==2),1)
for n,y in YARDS.items():
    r={}; holes=[]; r['raggedKerb_m']=[ragged(P0,T0,y),ragged(P1,T1,y)]; need(r['raggedKerb_m'][1]<=r['raggedKerb_m'][0]+.5,n,'kerb',r['raggedKerb_m']); g=np.stack(np.meshgrid(np.arange(X0-26.,X1+26.1,1),np.arange(Y0-26.,Y1+26.1,1),indexing='ij'),-1); w=y.world(g)+(.0137,.0071); s=w.reshape(-1,2)
    z1,k1,z0,k0=[S.z(s).reshape(g.shape[:2]) for S in(Z,K1,A,K0)]; o=y.outside(w)
    r['holesVisible'],r['holesCollision']=int(np.isnan(z1).sum()),int(np.isnan(k1).sum()); need(not r['holesVisible'] and not r['holesCollision'],n,'hole')
    inn=o<=0; r['flat_mm']=[round(float(np.abs(q[inn]-y.z).max()*1000),2) for q in(z1,k1)]; need(max(r['flat_mm'])<5,n,'not flat',r['flat_mm'])
    changed=(np.abs(z1-z0)>.003)|inn; e=np.abs(z1-k1); r['collisionOff_mm']=dict(inChanged_p99=round(float(np.percentile(e[changed],99))*1000,1),inChanged_max=round(float(e[changed].max())*1000,1),around_max=round(float(np.nanmax(e[~changed]))*1000,1),before_max=round(float(np.nanmax(np.abs(z0-k0)))*1000,1))
    i=np.unravel_index(np.argmax(np.where(changed,e,0)),e.shape); r['collisionWorstAt']=g[i].round(1).tolist()
    # the way from the yard to the street, 8 m wide, every 25 cm: step between neighbours beyond the slope
    e_=Y0-float(y.local(net['gates'][n][1])[1]); v=np.arange(Y0+4,Y0-e_,-.25); u=np.arange(20.2,27.9,.4); q=y.world(np.stack(np.meshgrid(u,v,indexing='ij'),-1)); 
    for lab,S in(('visible',Z),('collision',K1)):
        h=S.z(q.reshape(-1,2)).reshape(q.shape[:2]); d=np.diff(h,axis=1); r['drive_'+lab]=dict(length=round(float(e_),1),steepestPercent=round(float(np.abs(d).max()/.25*100),1),jump_mm=round(float(np.abs(np.diff(d,axis=1)).max()*1000),1)); need(np.abs(np.diff(d,axis=1)).max()<.03 and np.abs(d).max()/.25<.18,n,lab,'drive',r['drive_'+lab])
    r['stepVisible_mm'],at,hv=steps(P1,T1,y,27); r['stepVisibleAt']=at; r0=steps(P0,T0,y,27); r['stepVisibleBefore_mm']=r0[0]; 
    r['stepCollision_mm'],at2,hc=steps(K1.P,np.full(len(K1.P),''),y,40); r['stepCollisionAt']=at2; r['edgesOpen']=[hv,hc]; need(r['stepVisible_mm']<=30 and r['stepCollision_mm']<=30,n,'step',r['stepVisible_mm'],at,r['stepCollision_mm'],at2)
    if hv or hc: print(n,'open',holes[:6])
    # nothing left on the yard or the driveway (loose triangles above the ground), nothing hanging
    left=defaultdict(int); m=[(MOUTHS.get(n) or [None])[0]]
    for k,t in ob2.items():
        c=t.mean(1); f=y.outside(c[:,:2])<=0
        if m[0]: f|=m[0].box(c[:,:2])&(m[0].drive(c[:,:2])<0)&(np.ptp(t[:,:,2],1)>.05)
        else: q=y.local(c[:,:2]); f|=(np.abs(q[:,0]-24)<4)&(q[:,1]<Y0)&(q[:,1]>Y0-e_+4)&(np.ptp(t[:,:,2],1)>.05)
        for c_ in c[f]:
            if c_[2]<y.z+6: left[k]+=1
    r['left']=dict(left); need(not left,n,'left',dict(left)); res[n]=r; print(n,json.dumps(r),flush=True)
    im=dict(zip(('z',),(z1,)))
# seams of shading: meadow corners at the same place point the same way
S_=defaultdict(list)
for n,(p,nn) in now.items():
    if tag(n)=='Meadow':
        for a,b in zip(p.reshape(-1,3),nn.reshape(-1,3)):
            if any(y.outside(a[None,:2])[0]<40 for y in YARDS.values()): S_[tuple(np.round(a,2))].append((b,n))
ang=[(max(np.degrees(np.arccos(np.clip(a[0]@b[0],-1,1))) for a in l for b in l),k) for k,l in S_.items() if len(l)>1]; q=np.array([a[0] for a in ang]); res['shadingSeam_deg']=dict(p99=round(float(np.percentile(q,99)),2),worst=round(float(q.max()),2),at=max(ang)[1],over2=int((q>2).sum()))
# plants: foot on the ground as before
res['bad']=[str(b) for b in bad]; (root/'check.json').write_text(json.dumps(res,indent=1,default=float)); print(json.dumps({k:v for k,v in res.items() if k not in YARDS},default=float)); print('PASS' if not bad else f'FAIL {len(bad)}')

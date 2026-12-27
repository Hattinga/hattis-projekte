"""F8 ground: bash run.sh ground.py. Cuts the surroundings of the six yards out of today's ground and fills them again:
flat yard, soft slope, driveway. Everything outside keeps its triangles and normals. Hands the result to export.py in .state.pkl."""
import sys,time,hashlib; from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from world import *
from mathutils.geometry import delaunay_2d_cdt
from mathutils.kdtree import KDTree
T0=time.time(); say=lambda *a: print(*a,round(time.time()-T0,1),flush=True)
G=ground(); names=sorted(G); say('meshes',len(names))
P=np.concatenate([G[n][0] for n in names]); N=np.concatenate([G[n][1] for n in names]); O=np.concatenate([np.full(len(G[n][0]),i) for i,n in enumerate(names)]); T=np.array([tag(n) for n in names])[O]
P0,N0,O0,T0_=P.copy(),N.copy(),O.copy(),T.copy(); OLD=Surface(P0)
key=lambda p: (round(float(p[0])*500),round(float(p[1])*500))
# ---------- One yard after the other
report={}
def gauss(P3,at):
    """Normal field of F7 near one yard: area weighted normals within a few metres."""
    lo=at.min(0)-45; hi=at.max(0)+45; nx,ny=(np.ceil(hi-lo)).astype(int); s=4.5
    q=P3[(P3[:,:,0].max(1)>lo[0])&(P3[:,:,0].min(1)<hi[0])&(P3[:,:,1].max(1)>lo[1])&(P3[:,:,1].min(1)<hi[1])]; fn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])/2; acc=np.zeros((3,nx*ny))
    for t,n in zip(q,fn):
        l=np.linalg.norm(t-np.roll(t,1,0),axis=1).max(); k=max(1,int(np.ceil(l/1.2))); w=np.array([((i+1/3)/k,(j+1/3)/k) for i in range(k) for j in range(k-i)]+[((i+2/3)/k,(j+2/3)/k) for i in range(k) for j in range(k-i-1)]); w=np.c_[w,1-w.sum(1)]
        c=np.floor((w@t)[:,:2]-lo).astype(int); ok=(c>=0).all(1)&(c[:,0]<nx)&(c[:,1]<ny); c=c[ok,0]*ny+c[ok,1]
        for d in range(3): acc[d]+=np.bincount(c,minlength=nx*ny)*n[d]/k/k
    fx,fy=np.meshgrid(np.fft.fftfreq(nx),np.fft.rfftfreq(ny),indexing='ij'); g=np.fft.irfft2(np.fft.rfft2(acc.reshape(3,nx,ny))*np.exp(-2*np.pi**2*s*s*(fx*fx+fy*fy)),s=(nx,ny))
    x,y=at[:,0]-lo[0]-.5,at[:,1]-lo[1]-.5; i,j=np.clip(np.floor(x).astype(int),0,nx-2),np.clip(np.floor(y).astype(int),0,ny-2); u,v=x-i,y-j
    r=sum(w*g[:,i+a,j+b] for a,b,w in((0,0,(1-u)*(1-v)),(1,0,u*(1-v)),(0,1,(1-u)*v),(1,1,u*v))); return (r/np.linalg.norm(r,axis=0)).T
def lattice(k): return np.array([(i/k,j/k,1-i/k-j/k) for i in range(k+1) for j in range(k+1-i)])
for yn,y in YARDS.items():
    now=Surface(P); mouths=MOUTHS.get(yn,[])
    c=np.array((y.ox,y.oy)); near=np.nonzero(np.linalg.norm(P[:,:,:2].mean(1)-c,axis=1)<150)[0]; near=near[T[near]!='Water']
    # triangles the change touches
    W=lattice(6); S=np.einsum('sk,tkd->tsd',W,P[near][:,:,:2]); o=y.outside(S); w=weight(y,S); nd=y.world(y.nearest(y.local(S)))
    flatq=nd.reshape(-1,2); uq,inv=np.unique(np.round(flatq,2),axis=0,return_inverse=True); D=(y.z-now.z(uq))[inv.ravel()].reshape(w.shape); assert not np.isnan(D).any()
    hit=((np.abs(w*D)>.0015)|(o<=.05)).any(1)
    inq=np.zeros(len(P),bool); away=np.zeros(len(P),bool); cen=P[:,:,:2].mean(1)
    for m in mouths:
        b=m.box(cen)&(T!='Paving')
        if isinstance(m,Gate): b[near]|=m.box(np.einsum('sk,tkd->tsd',lattice(12),P[near][:,:,:2])).any(1)&~np.isin(T[near],('Paving','Meadow')) # long triangles reach into the mouth
        m.inq=b; inq|=b; hit|=b[near]
        if isinstance(m,Closed): x_,y_,a_,w_,h_=m.site; a=(T=='Paving')&(rectdist(cen,x_,y_,a_,w_,h_)<=0); away|=a; hit|=a[near]
    V=near[hit]; inV=np.zeros(len(P),bool); inV[V]=True
    # exact border of the cut, and edges between different surfaces that stay
    pts=[]; ids={}; edges=set()
    def add(p,z=None):
        k=key(p)
        for dx in(-1,0,1):
            for dy in(-1,0,1):
                j=ids.get((k[0]+dx,k[1]+dy))
                if j is not None and np.hypot(pts[j][0]-p[0],pts[j][1]-p[1])<.0018: return j
        ids[k]=len(pts); pts.append((float(p[0]),float(p[1]),None if z is None else float(z))); return len(pts)-1
    use=defaultdict(list); tol=.02
    for f in V:
        for k in range(3):
            a,b=add(P[f,k],P[f,k,2]),add(P[f,(k+1)%3],P[f,(k+1)%3,2])
            if a!=b: use[min(a,b),max(a,b)].append(f)
    # corners exist once, even where the old mesh had them twice with a hair between: use pts
    border={e for e,f in use.items() if len(f)==1}; onb={i for e in border for i in e}
    inpad=lambda p: y.outside(np.asarray(p)[None,:2])[0]<1e-4
    keep=set()
    for e,f in use.items():
        if e in border: continue
        t={T[g] for g in f}
        if t=={'Meadow'}: continue
        if all(inq[g] for g in f) or (any(inq[g] for g in f) and t&{'Meadow'}) or any(away[g] for g in f): continue
        if inpad(pts[e[0]]) and inpad(pts[e[1]]): continue
        keep.add(e)
    fixedpts={i for e in border|keep for i in e}
    lines=[list(e) for e in border|keep]
    def poly(q,step=None):
        q=[np.asarray(a,float) for a in q]
        if step: q=[a+(b-a)*k/n for a,b in zip(q,q[1:]) for n in[max(1,int(round(np.linalg.norm(b-a)/step)))] for k in range(n)]+[q[-1]]
        i=[add(a) for a in q]; lines.extend([a,b] for a,b in zip(i,i[1:]) if a!=b); fixedpts.update(i)
    side=lambda a,b,s: [np.array(a)+(np.array(b)-np.array(a))*t for t in np.linspace(0,1,s+1)]
    ring=[]
    for a,b,s in(((X0,Y0),(20,Y0),14),((20,Y0),(28,Y0),2),((28,Y0),(X1,Y0),4),((X1,Y0),(X1,Y1),22),((X1,Y1),(X0,Y1),20),((X0,Y1),(X0,Y0),22)): ring+=side(a,b,s)[:-1]
    poly(y.world(np.array(ring+[ring[0]])))
    for m in mouths:
        m.ln=[]; bx=m.inq
        # where the old bands leave the box: corners shared by both surfaces on the edge between changed and unchanged
        for lo,(A,B) in((0,('Asphalt','Curb')),(.21,('Curb','Walk')),(1.95,('Walk','Meadow'))):
            by=defaultdict(set)
            sel=near[T[near]!='Yard']
            for f in sel:
                for k in range(3): by[key(P[f,k])].add((T[f],bool(bx[f]) and inq[f] and T[f]!='Meadow'))
            c_=[]
            for k,v in by.items():
                t={q[0] for q in v}
                if {A,B}<=t and (any(q[1] for q in v) and any(not q[1] and q[0]!='Meadow' for q in v)): c_.append(np.array(k)/500)
            c_=[p for p in c_ if abs(road(p[None])[0]-lo)<.05 and m.near(p[None])[0]]
            if isinstance(m,Gate):
                for l,sx in zip(m.lines(lo),(-1,1)):
                    e=[p for p in c_ if (y.local(p)[0]-24)*sx>0]; assert e,('no end',lo,sx); m.ln.append((lo,l,max(e,key=lambda p:abs(y.local(p)[0]-24))))
            else:
                u=(m.e-m.f)/np.linalg.norm(m.e-m.f); t=np.array((-u[1],u[0])); s_=[(p-m.f)@t for p in c_]; assert min(s_)<0<max(s_),(lo,s_); m.ln.append((lo,[c_[int(np.argmin(s_))]],c_[int(np.argmax(s_))]))
        def follow(a,b,d):
            n=max(1,int(round(np.linalg.norm(b-a)/1.2))); q=[]
            for k in range(1,n):
                p=a+(b-a)*k/n
                for _ in range(8): g=np.array([road((p+e)[None])[0]-road((p-e)[None])[0] for e in(np.array((.01,0)),np.array((0,.01)))])/.02; p=p-g*(road(p[None])[0]-d)
                q.append(p)
            return q
        for lo,l,far in m.ln: poly(list(l)+follow(np.asarray(l[-1]),np.asarray(far),lo)+[far])
    # points of the slope: rings around the yard, and the old corners where little changes
    fp=np.array([pts[i][:2] for i in fixedpts]); sg=np.array([[pts[a][:2],pts[b][:2]] for a,b in lines])
    def clear(p,r): d=sg[:,1]-sg[:,0]; t=np.clip(((p-sg[:,0])*d).sum(1)/np.maximum((d*d).sum(1),1e-12),0,1); return np.linalg.norm(sg[:,0]+d*t[:,None]-p,axis=1).min()>r
    free=[]; surf=Surface(P[V])
    def offer(p,r):
        if clear(p,r) and all(np.hypot(*(p-q))>r*1.6 for q in free) and surf.b.ray_cast(Vector((*p,200)),Vector((0,0,-1)))[0]: free.append(p)
    for off in(2.5,6,10.5,15.5,20.5):
        for a,b,nrm in(((X0,Y0),(X1,Y0),(0,-1)),((X1,Y0),(X1,Y1),(1,0)),((X1,Y1),(X0,Y1),(0,1)),((X0,Y1),(X0,Y0),(-1,0))):
            a,b,nrm=map(np.array,(a,b,nrm))
            for k in range(int(np.linalg.norm(b-a)//5)+1):
                q=a+(b-a)*(k+(.5 if off in(6,15.5) else 0))/(np.linalg.norm(b-a)//5)
                if (y.nearest(q)==q).all(): offer(y.world(q+nrm*off),1.3)
            for t in np.linspace(0,np.pi/2,max(2,int(off/3.2))+1)[1:-1]:
                e=nrm*np.cos(t)+np.array((-nrm[1],nrm[0]))*np.sin(t); offer(y.world(b+e*off),1.3)
    for i in {i for f in V if T[f]=='Meadow' for i in [ids.get(key(P[f,k])) for k in range(3)] if i is not None}:
        p=np.array(pts[i][:2])
        if i not in fixedpts and y.outside(p[None])[0]>.5: offer(p,1.2)
    for u in(-25,0,25):
        for v in(-27,1,29): free.append(y.world((u,v)))
    # triangulate
    used=sorted(fixedpts); at={i:k for k,i in enumerate(used)}; xy=[np.array(pts[i][:2]) for i in used]+free; zz=[pts[i][2] for i in used]+[None]*len(free)
    vs,es,fs,ov,_,_=delaunay_2d_cdt([Vector((q-c).tolist()) for q in xy],[(at[a],at[b]) for a,b in lines],[],0,1e-4)
    vx=np.array([xy[o_[0]] if o_ else np.array(v)+c for v,o_ in zip(vs,ov)]); fixedz=[next((zz[k] for k in o_ if zz[k] is not None and k<len(used)),None) if o_ else None for o_ in ov]
    bz={at[i] for i in onb}
    w=weight(y,vx); nd=y.world(y.nearest(y.local(vx))); D=y.z-now.z(nd); z=np.empty(len(vx))
    for i in range(len(vx)):
        o_=ov[i]
        if any(k in bz for k in o_): z[i]=next(zz[k] for k in o_ if k in bz); continue
        h=fixedz[i] if fixedz[i] is not None else now.hit(*vx[i])[0]; z[i]=y.z if w[i]>=1 else h+w[i]*D[i]
    nw=[]; nt=[]; no=[]; skipped=0
    vt=np.array([V[i] for i in range(len(V))]); q3=np.c_[vx,z]
    for f in fs:
        p=q3[list(f)]; ce=p.mean(0); d2=(p[1,0]-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(p[1,1]-p[0,1])
        h=surf.b.ray_cast(Vector((ce[0],ce[1],200)),Vector((0,0,-1)))
        if h[0] is None: continue
        if abs(d2)<2e-5: skipped+=1; continue
        if d2<0: p=p[::-1]
        g=vt[h[2]]; t=T[g]
        if y.outside(ce[None,:2])[0]<=0: t='Yard'
        else:
            if t=='Yard' or away[g]: t='Meadow'
            for m in mouths:
                i_=bool(m.box(ce[None,:2])[0])
                if isinstance(m,Gate) and m.inq[g] and T[g]!='Meadow' and m.near(ce[None,:2])[0] or i_ and(inq[g] or t=='Meadow'): d=float(m.drive(ce[None,:2])[0]); t='Asphalt' if d<0 else 'Curb' if d<.21 else 'Walk' if d<1.95 else 'Meadow'
        nw.append(p); nt.append(t); no.append(g)
    nw=np.array(nw); nt=np.array(nt); no=np.array(no)
    a0,a1=area2(P[V]).sum(),area2(nw).sum(); assert abs(a0-a1)<.05,(yn,a0,a1)
    # owner mesh: the old one, or the cell the triangle lies in, or the nearest with that surface
    owner=[]
    mid={i:G[n][0].reshape(-1,3).mean(0)[:2] for i,n in enumerate(names)}
    for p,t,g in zip(nw,nt,no):
        if T[g]==t: owner.append(O[g]); continue
        x_,y_=p[:,:2].mean(0); n=f'Ground_{int(np.floor(x_/128))+5:02}_{int(np.floor(y_/128))+4:02}_{t}_{HEX[t]}'
        owner.append(names.index(n) if n in G else min((i for i,k in enumerate(names) if tag(k)==t),key=lambda i:np.linalg.norm(mid[i]-(x_,y_))))
    owner=np.array(owner)
    # put together
    rest=~inV; P2=np.concatenate([P[rest],nw]); T2=np.concatenate([T[rest],nt]); O2=np.concatenate([O[rest],owner]); nn=flat(nw)
    ms=nt=='Meadow'; cp=nw[ms].reshape(-1,3); fn=gauss(P2[T2=='Meadow'],cp[:,:2])
    stored=defaultdict(list)
    for f in np.nonzero(rest&(T=='Meadow')&(np.linalg.norm(cen-c,axis=1)<200))[0]:
        for k in range(3): stored[key(P[f,k])].append(N[f,k])
    for i,p in enumerate(cp):
        s_=stored.get(key(p))
        if s_: q=np.sum(s_,0); fn[i]=q/np.linalg.norm(q)
    nn[ms]=fn.reshape(-1,3,3); N=np.concatenate([N[rest],nn]); P,T,O=P2,T2,O2
    f_=flat(nw)[:,0]; sl=np.degrees(np.arccos(np.clip(f_[:,2],-1,1))); o=y.outside(nw[:,:,:2].mean(1)); 
    report[yn]=dict(trianglesBefore=int(len(V)),trianglesAfter=int(len(nw)),slivers=skipped,steepest={t:round(float(sl[(nt==t)&(area2(nw)>.05)].max(initial=0)),1) for t in sorted(set(nt))},worstAt=[round(float(v),1) for v in y.local(nw[:,:,:2].mean(1)[np.argmax(np.where(area2(nw)>.05,sl,0))])])
    say(yn,report[yn])
import pickle
state=dict(names=names,P=P,N=N,O=O,T=T,P0=P0,O0=O0,T0=T0_,report=report); tmp=Path(sys.argv[-1]) if sys.argv[-1].endswith('.pkl') else root/'.state.pkl'; tmp.write_bytes(pickle.dumps(state)); say('state')

"""Independent clipping check for one vehicle folder. Reads only the GLB and the manifest, changes nothing.
blender -b --factory-startup -t 4 --python-exit-code 1 -P clip-check.py -- <folder> [--only=tractor] [--parts=cross,buried,flush,back,move] [--top=40] [--out=dir]
blender ... -P clip-check.py -- <folder> --views=views.json --out=dir     renders close-ups, back faces invisible as in Roblox
  views.json: [{"name":"a","eye":[x,y,z],"at":[x,y,z],"fov":30,"hide":["Van_83B4CB"],"pose":[["VanDoorL",[px,py,pz],[ax,ay,az],deg,[dx,dy,dz]]]}]
Lists: cross  = surfaces that pass through each other, by visible length. angle = between the planes (small = skimming), depth in mm
       buried = outer faces that are partly visible and partly sunk in another part
       flush  = same facing layers closer than 4 mm, other colour only (own colour cannot flicker visibly), by area
       back   = back faces that are the first thing a view ray hits: a hole in Roblox, by area
       move   = contacts that appear only while a wheel, door, mast or steering moves"""
import sys; sys.dont_write_bytecode=True
import bpy, json, math, time, warnings; warnings.simplefilter('ignore')
import numpy as np
from pathlib import Path
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree
T0=time.time(); av=sys.argv[sys.argv.index('--')+1:]; opt=dict(a[2:].split('=',1) for a in av if a.startswith('--') and '=' in a)
D=Path([a for a in av if not a.startswith('--')][0]).resolve(); HERE=Path(__file__).resolve().parent
if not D.exists(): D=HERE/D.name
PARTS=opt.get('parts','cross,buried,flush,back,move').split(','); TOP=int(opt.get('top',40)); OUT=Path(opt.get('out','.')).resolve()
GLASS='83B4CB'; rng=np.random.default_rng(1)
unit=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
DIRS=[V((math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e))) for e,n in((.06,16),(.30,16),(.65,12),(1.10,8)) for a in[2*math.pi*(i+.5*(n==12))/n for i in range(n)]]+[V((0,0,1))]

def load(glb):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(glb)); bpy.context.view_layer.update()
    return [o for o in bpy.data.objects if o.type=='MESH']

class Model:
    def __init__(s,obs):
        P=[];T=[];O=[];s.names=[o.name for o in obs]; n=0
        for k,o in enumerate(obs):
            me=o.data; me.calc_loop_triangles(); co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); X=np.array(o.matrix_world); co=co.reshape(-1,3)@X[:3,:3].T+X[:3,3]
            t=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',t); t=t.reshape(-1,3)
            if np.linalg.det(X[:3,:3])<0: t=t[:,::-1]
            _,first,inv=np.unique(np.round(co,5),axis=0,return_index=True,return_inverse=True); inv=inv.reshape(-1)     # glTF splits hard edges: weld again
            P.append(co[first]); T.append(inv[t]+n); O.append(np.full(len(t),k)); n+=len(first)
        s.P=np.concatenate(P); s.T=np.concatenate(T); s.O=np.concatenate(O)
        ok=(s.T[:,0]!=s.T[:,1])&(s.T[:,1]!=s.T[:,2])&(s.T[:,0]!=s.T[:,2]); s.T=s.T[ok]; s.O=s.O[ok]
        up=list(range(n))
        def f(a):
            while up[a]!=a: up[a]=up[up[a]]; a=up[a]
            return a
        for a,b,c in s.T.tolist(): up[f(a)]=f(b); up[f(b)]=f(c)
        r=np.array([f(a) for a in s.T[:,0].tolist()]); _,s.I=np.unique(r,return_inverse=True); s.I=s.I.reshape(-1); s.nI=s.I.max()+1
        s.setup()
        s.lab=[]
        for i in range(s.nI):
            q=s.P[s.T[s.I==i].ravel()]; lo,hi=q.min(0),q.max(0); s.lab.append((s.names[s.O[np.argmax(s.I==i)]],(lo+hi)/2,hi-lo))
        s.glass=np.array([GLASS in s.names[o] for o in s.O])
    def setup(s):
        s.A=s.P[s.T]; c=np.cross(s.A[:,1]-s.A[:,0],s.A[:,2]-s.A[:,0]); s.area=np.linalg.norm(c,axis=1)/2; s.N=unit(c); s.NV=[V(x) for x in s.N]
        s.bvh=BVHTree.FromPolygons([V(p) for p in s.P],s.T.tolist(),all_triangles=True)
    def name(s,i): n,c,d=s.lab[i]; return f'{n}#{i} @({c[0]:.2f},{c[1]:.2f},{c[2]:.2f}) [{d[0]*1e3:.0f}x{d[1]*1e3:.0f}x{d[2]*1e3:.0f}]'
    def sig(s,i): n,c,d=s.lab[i]; return (n.split('_')[-1],round(abs(c[0]),2),round(c[1],2),round(c[2],2))
    def clear(s,o,d,far=60):
        "free line of sight; glass and back faces do not block"
        o=o.copy(); left=far
        for _ in range(40):
            h,_,t,q=s.bvh.ray_cast(o,d,left)
            if t is None: return True
            if not s.glass[t] and s.NV[t].dot(d)<0: return False
            o=h+d*1e-5; left-=q+1e-5
            if left<=0: return True
        return True
    def seen(s,p,ns,eyes=()):
        "share of view directions from which point p, facing all of ns, is seen"
        k=c=0
        for d in DIRS:
            if all(n.dot(d)>.03 for n in ns): c+=s.clear(p,d)
        for e in eyes:
            d=e-p; l=d.length; d/=l
            if all(n.dot(d)>.03 for n in ns) and s.clear(p,d,l): k=1
        return c/len(DIRS),k

def cross(m,pairs,tol=3e-4):
    "real intersection segments of triangle pairs. Returns keep index, p, q"
    if not len(pairs): return np.zeros(0,int),np.zeros((0,3)),np.zeros((0,3)),np.zeros(0)
    a,b=m.A[pairs[:,0]],m.A[pairs[:,1]]; na,nb=m.N[pairs[:,0]],m.N[pairs[:,1]]
    da=np.einsum('ijk,ik->ij',a-b[:,:1],nb); db=np.einsum('ijk,ik->ij',b-a[:,:1],na)
    ok=(da.max(1)>tol)&(da.min(1)<-tol)&(db.max(1)>tol)&(db.min(1)<-tol); idx=np.nonzero(ok)[0]; a,b,na,nb,da,db=[x[ok] for x in(a,b,na,nb,da,db)]
    depth=np.minimum(np.minimum(-da.min(1),da.max(1)),np.minimum(-db.min(1),db.max(1)))
    ax=np.cross(na,nb); L=np.linalg.norm(ax,axis=1); ax=unit(ax)
    def span(t,d):
        lo=np.full(len(t),np.inf); hi=-lo; pl=np.zeros((len(t),3)); ph=pl.copy()
        for i,j in((0,1),(1,2),(2,0)):
            c=(d[:,i]*d[:,j]<=0)&(np.abs(d[:,i]-d[:,j])>1e-12); f=np.where(c,d[:,i]/np.where(c,d[:,i]-d[:,j],1),0)[:,None]; p=t[:,i]+(t[:,j]-t[:,i])*f; s=np.einsum('ij,ij->i',p,ax)
            u=c&(s<lo); lo[u]=s[u]; pl[u]=p[u]; u=c&(s>hi); hi[u]=s[u]; ph[u]=p[u]
        return lo,hi,pl,ph
    l0,h0,p0,q0=span(a,da); l1,h1,p1,q1=span(b,db); lo=np.maximum(l0,l1); hi=np.minimum(h0,h1); g=(hi-lo>1e-3)&(L>1e-3)&np.isfinite(lo)&np.isfinite(hi)
    p=np.where((l0>l1)[:,None],p0,p1); q=np.where((h0<h1)[:,None],q0,q1)
    return idx[g],p[g],q[g],depth[g]

def selfpairs(m):
    pr=np.array([(a,b) for a,b in m.bvh.overlap(m.bvh) if a<b]).reshape(-1,2)
    if not len(pr): return pr
    sh=(m.T[pr[:,0]][:,:,None]==m.T[pr[:,1]][:,None,:]).any((1,2)); return pr[~sh]

def group(rows,m,key='len'):
    "merge mirrored and repeated finds"
    G={}
    for r in rows: G.setdefault(tuple(sorted((m.sig(r['a']),m.sig(r['b'])))),[]).append(r)
    L=[]
    for g in G.values(): g.sort(key=lambda r:-r[key]); r=g[0]; r['n']=len(g); L.append(r)
    return sorted(L,key=lambda r:-r[key])

def do_cross(m,eyes):
    pr=selfpairs(m); idx,p,q,dp=cross(m,pr); acc={}
    for i,a,b,d in zip(idx,p,q,dp):
        t,u=pr[i]
        if m.glass[t] or m.glass[u]: continue
        L=np.linalg.norm(b-a); n=max(1,int(L/.03)); nt,nu=m.NV[t],m.NV[u]; bis=nt+nu
        if bis.length<.05: continue
        bis.normalize()
        for k in range(n):
            x=a+(b-a)*(k+.5)/n; s,e=m.seen(V(x)+bis*.002,(nt,nu),eyes)
            if s<.03 and not e: continue
            i0,i1=sorted((int(m.I[t]),int(m.I[u]))); r=acc.setdefault((i0,i1),dict(a=i0,b=i1,len=0,seen=0,ang=0,depth=0,pts=[],shallow=0)); l=L/n; g=math.degrees(math.acos(min(1,abs(nt.dot(nu)))))
            r['len']+=l; r['seen']+=s*l; r['ang']+=g*l; r['depth']=max(r['depth'],d); r['pts'].append(x); r['shallow']+=l*(g<25)
    R=group(list(acc.values()),m); print(f'\n== CROSS {len(R)} groups ({len(pr)} pairs)')
    def line(r): c=np.mean(r['pts'],0); lo,hi=np.min(r['pts'],0),np.max(r['pts'],0); return f"{r['len']*1e3:6.0f}mm x{r['n']} ang{r['ang']/r['len']:3.0f} shallow{r['shallow']*1e3:5.0f} dep{r['depth']*1e3:4.0f} see{r['seen']/r['len']:.2f} c({c[0]:.2f},{c[1]:.2f},{c[2]:.2f}) ext({(hi-lo)[0]:.2f},{(hi-lo)[1]:.2f},{(hi-lo)[2]:.2f}) | {m.name(r['a'])} | {m.name(r['b'])}"
    for r in R[:TOP]: print(line(r))
    S=sorted([r for r in R if r['shallow']>.015],key=lambda r:-r['shallow']); print(f'-- skimming under 25 degrees: {len(S)}')
    for r in S[:TOP]: print(line(r))

def samples(m,step):
    n=np.maximum(1,np.ceil(m.area/step**2)).astype(int); t=np.repeat(np.arange(len(m.T)),n); r=rng.random((len(t),2)); f=r.sum(1)>1; r[f]=1-r[f]
    A=m.A[t]; return t,A[:,0]+(A[:,1]-A[:,0])*r[:,:1]+(A[:,2]-A[:,0])*r[:,1:],(m.area/n)[t]

def do_surface(m,eyes):
    step=.012 if m.area.sum()<60 else .02
    t,p,w=samples(m,step); bur={}; fl={}; vis={}; SUB=DIRS[::3]
    for i,x,a in zip(t.tolist(),p,w):
        n=m.NV[i]; o=V(x); I=int(m.I[i])
        if m.glass[i]: continue
        h,_,j,d=m.bvh.ray_cast(o-n*3e-4,n,.0043); k=0
        while j is not None and k<8:           # layer right above, same facing
            if j!=i and m.O[j]!=m.O[i] and m.NV[j].dot(n)>.97 and not m.glass[j]:
                s,e=m.seen(h+n*1e-3,(n,),eyes)
                if s>.03 or e: r=fl.setdefault((I,int(m.I[j])),dict(a=I,b=int(m.I[j]),area=0,gap=[],pts=[])); r['area']+=a; r['gap'].append((h-o).dot(n)*1e3); r['pts'].append(x)
                break
            k+=1; o2=h+n*1e-5; h,_,j,d=m.bvh.ray_cast(o2,n,max(1e-6,.004-(o2-o).dot(n)))
        # sunk: the first surface of another part above is seen from behind
        o2=o+n*2e-4; h,_,j,d=m.bvh.ray_cast(o2,n,.5); k=0
        while j is not None and m.I[j]==I and k<4: k+=1; h,_,j,d=m.bvh.ray_cast(h+n*1e-5,n,.5)
        key=(I,tuple(np.round(m.N[i]*4).astype(int)))
        if j is not None and m.NV[j].dot(n)>.02 and not m.glass[j]: bur.setdefault(key,{}).setdefault(int(m.I[j]),[]).append((a,(h-o).length,x))
        elif any(n.dot(d)>.05 and m.clear(o2,d) for d in SUB): vis[key]=vis.get(key,0)+a
    R=group(list(fl.values()),m,'area'); print(f'\n== FLUSH {len(R)} groups, other colour, under 4 mm')
    for r in R[:TOP]: c=np.mean(r['pts'],0); print(f"{r['area']*1e4:7.1f}cm2 x{r['n']} gap {min(r['gap']):.1f}..{max(r['gap']):.1f} med {np.median(r['gap']):.1f}mm c({c[0]:.2f},{c[1]:.2f},{c[2]:.2f}) | under {m.name(r['a'])} | over {m.name(r['b'])}")
    L=[]
    for key,B in bur.items():
        v=vis.get(key,0)
        for j,q in B.items():
            a=sum(x[0] for x in q)
            if v>2e-4 and a>2e-4 and .04<a/(a+v)<.96: L.append(dict(a=key[0],b=j,score=min(a,v),bur=a,vis=v,dep=np.median([x[1] for x in q]),c=np.mean([x[2] for x in q],0),nrm=key[1]))
    R=group(L,m,'score'); R.sort(key=lambda r:-r['score']*(1 if r['dep']<.03 else .15)); print(f'\n== BURIED {len(R)} groups: face partly visible, partly inside another part')
    for r in R[:TOP]: print(f"vis {r['vis']*1e4:6.1f} sunk {r['bur']*1e4:6.1f}cm2 x{r['n']} depth {r['dep']*1e3:4.0f}mm n{tuple(int(x) for x in r['nrm'])} c({r['c'][0]:.2f},{r['c'][1]:.2f},{r['c'][2]:.2f}) | {m.name(r['a'])} | in {m.name(r['b'])}")

def do_back(m,eyes):
    "first hit is a back face"
    lo,hi=m.P.min(0),m.P.max(0); c=V((lo+hi)/2); R=float(np.linalg.norm(hi-lo))/2; step=.022 if R<2 else .035; acc={}
    def shot(o,d,w,src):
        o=o.copy()
        for _ in range(6):
            h,_,t,_=m.bvh.ray_cast(o,d)
            if t is None: return
            if m.glass[t]: o=h+d*1e-5; continue
            if m.NV[t].dot(d)<=.02: return
            h2=h; g=None
            for _ in range(20):
                q,_,u,_=m.bvh.ray_cast(h2+d*1e-5,d)
                if u is None: g=9; break
                if m.NV[u].dot(d)<0 and not m.glass[u]: g=(q-h).length; break
                h2=q
            r=acc.setdefault((int(m.I[t]),src),dict(a=int(m.I[t]),b=int(m.I[t]),src=src,area=0,pts=[],gap=[])); r['area']+=w; r['pts'].append(h); r['gap'].append(g if g else 0); return
    for e,n in((.05,8),(.35,8),(.80,8)):
        for i in range(n):
            a=2*math.pi*(i+.5)/n+.1; d=-V((math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e))); q=d.to_track_quat('-Z','Y').to_matrix(); u,v=q@V((1,0,0)),q@V((0,1,0)); K=np.array([[x.dot(u),x.dot(v)] for x in[V(z) for z in np.array(np.meshgrid(*zip(lo-np.array(c),hi-np.array(c)))).T.reshape(-1,3)]])
            for x in np.arange(K[:,0].min(),K[:,0].max(),step):
                for y in np.arange(K[:,1].min(),K[:,1].max(),step): shot(c+u*x+v*y-d*R*1.5,d,step*step/24,'out')
    for e in eyes:
        for i in range(12000): z=1-2*(i+.5)/12000; a=i*2.399963; r=math.sqrt(1-z*z); shot(e,V((r*math.cos(a),r*math.sin(a),z)),4*math.pi/12000/len(eyes),'seat')
    for src,txt in(('out','cm2 mean projected'),('seat','csr from the seat')):
        R_=group([r for r in acc.values() if r['src']==src],m,'area'); print(f'\n== BACK {src}: {len(R_)} groups, {txt}')
        for r in R_[:TOP//2]: c_=np.mean(r['pts'],0); a_,b_=np.min(r['pts'],0),np.max(r['pts'],0); print(f"{r['area']*(1e4 if src=='out' else 100):7.2f} x{r['n']} next front face {np.median(r['gap'])*1e3:5.0f}mm c({c_[0]:.2f},{c_[1]:.2f},{c_[2]:.2f}) ext({b_[0]-a_[0]:.2f},{b_[1]-a_[1]:.2f},{b_[2]-a_[2]:.2f}) | {m.name(r['a'])}")

def pose(m,sel,X):
    "moved copy: contacts of the selected triangles with everything else"
    used=np.unique(m.T[sel]); P=m.P.copy(); P[used]=P[used]@np.array(X)[:3,:3].T+np.array(X)[:3,3]; c=object.__new__(Model); c.__dict__.update(m.__dict__); c.P=P; c.A=P[c.T]; c.N=unit(np.cross(c.A[:,1]-c.A[:,0],c.A[:,2]-c.A[:,0])); return c
def contacts(m,sel,X):
    c=pose(m,sel,X); s=np.nonzero(sel)[0]; r=np.nonzero(~sel)[0]; A=BVHTree.FromPolygons([V(p) for p in c.P],c.T[s].tolist(),all_triangles=True); B=contacts.cache.get(id(sel)) or contacts.cache.setdefault(id(sel),BVHTree.FromPolygons([V(p) for p in m.P],m.T[r].tolist(),all_triangles=True))
    pr=np.array([(s[a],r[b]) for a,b in A.overlap(B)]).reshape(-1,2); idx,p,q,d=cross(c,pr); acc={}
    for i,a,b,e in zip(idx,p,q,d): k=(int(m.I[pr[i][0]]),int(m.I[pr[i][1]])); g=acc.setdefault(k,[0,[],0]); g[0]+=np.linalg.norm(b-a); g[1]+=[a,b]; g[2]=max(g[2],e)
    return acc
contacts.cache={}
def do_move(m,man,name):
    print('\n== MOVE contacts that do not exist at rest'); G=lambda pre:np.array([any(m.names[o].startswith(p) for p in pre) for o in m.O])
    def run(title,sel,poses):
        if not sel.any(): print('  no mesh for',title); return
        rest=contacts(m,sel,M()); best={}; first={}
        for lab,X in poses:
            for k,(l,pts,d) in contacts(m,sel,X).items():
                l0=rest.get(k,[0])[0]
                if l>l0*1.5+.01: first.setdefault(k,lab); best[k]=max(best.get(k,(0,)),(l,lab,pts,d),key=lambda t:t[0])
        print(f'- {title}: {len(best)} new contacts, {len(rest)} at rest')
        for k,(l,lab,pts,d) in sorted(best.items(),key=lambda t:-t[1][0])[:10]: a,b=np.min(pts,0),np.max(pts,0); print(f'   {l*1e3:5.0f}mm at {lab}, first at {first[k]} box({a[0]:.2f},{a[1]:.2f},{a[2]:.2f})..({b[0]:.2f},{b[1]:.2f},{b[2]:.2f}) | {m.name(k[0])} | {m.name(k[1])}')
    rot=lambda p,ax,deg:M.Translation(V(p))@M.Rotation(math.radians(deg),4,V(ax))@M.Translation(-V(p))
    lift='mast' in man; trailer='trailer' in name.lower()
    for w,e in man.get('wheels',{}).items():
        if not('L' in w and w.replace('Lift','').find('L')>=0): continue
        steer=(('Back' in w) if lift else ('Front' in w)) and not trailer; ups=(0,) if trailer else ((0,.05) if lift else (0,.05,.08,.11))
        run(w,G([w+'_']),[(f'{a}deg +{u*100:.0f}cm',M.Translation((0,0,u))@rot(e['center'],(0,0,1),a)) for u in ups for a in((-38,-25,-12,0,12,25,38) if steer else (0,)) if a or u])
    for k,h in(man.get('doors') or {}).items():
        if isinstance(h,dict) and 'hinge' in h: run('door '+k,G([p.rsplit('_',1)[0]+'_' for p in h['parts']]),[(f"{h['open']*i/11:.0f}deg",rot(h['hinge']['point'],h['hinge']['axis'],h['open']*i/11)) for i in range(1,12)])
    for h in man.get('moving') or ():
        if isinstance(h,dict) and 'Bar' not in h['mesh']: a0,a1=h['angle']; run(h['mesh'],G([h['mesh'].rsplit('_',1)[0]]),[(f'{a0+(a1-a0)*i/12:.0f}deg',rot(h['point'],h['axis'],a0+(a1-a0)*i/12)) for i in range(1,13)])
    st=man.get('steering')
    if st: rg=st.get('range',[-180,180]); bar=[n for n in m.names if 'Bar' in n]; run('steering',G(bar),[(f'{rg[0]+(rg[1]-rg[0])*i/10:.0f}deg',rot(st['pivot'],st['axis'],rg[0]+(rg[1]-rg[0])*i/10)) for i in range(11)])
    if lift:
        t=man['fork']['travel'][1]; print('  fork travel',man['fork']['travel'],'inner mast',man['innerMast']['travel'])
        run('fork alone vs body (mast follows half)',G(['LiftFork_']),[(f'+{t*i/12:.2f}m',M.Translation((0,0,t*i/12))) for i in range(1,13)])
        run('inner mast',G(['LiftMast_']),[(f'+{t/2*i/12:.2f}m',M.Translation((0,0,t/2*i/12))) for i in range(1,13)])

def eyes_of(man):
    E=[]
    for k in('seat','mate'):
        s=man.get(k) or (man.get('anchors') or {}).get(k)
        if isinstance(s,dict): s=s.get('point')
        if s and len(s)==3: E.append(V(s)+V((0,-.05,.85)))
    return E

def render(obs,views):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=int(opt.get('samples',12)); sc.cycles.use_denoising=True; sc.cycles.transparent_max_bounces=32; sc.cycles.max_bounces=3
    sc.render.resolution_x,sc.render.resolution_y=[int(x) for x in opt.get('res','480x360').split('x')]; sc.view_settings.view_transform='Standard'
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(1,.0,.55,1); bg.inputs[1].default_value=1       # magenta = nothing there
    lp=w.node_tree.nodes.new('ShaderNodeLightPath'); mx=w.node_tree.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; cs=[i for i in mx.inputs if i.type=='RGBA']; cs[0].default_value=(.75,.8,.9,1); cs[1].default_value=(1,0,.55,1); w.node_tree.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); w.node_tree.links.new(next(o for o in mx.outputs if o.type=='RGBA'),bg.inputs[0])
    sun=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); sun.data.energy=2.2; sun.data.angle=.1; sun.rotation_euler=(.7,.25,.6); sc.collection.objects.link(sun)
    lin=lambda c:c/12.92 if c<.04045 else ((c+.055)/1.055)**2.4
    for o in obs:
        h=o.name.split('_')[-1][:6]; rgb=[lin(int(h[i:i+2],16)/255) for i in(0,2,4)]; rgb=[max(c,.02) for c in rgb]; mt=bpy.data.materials.new(o.name); mt.use_nodes=True; nt=mt.node_tree; nt.nodes.clear(); a=nt.nodes.new
        d=a('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(*rgb,1); t=a('ShaderNodeBsdfTransparent'); g=a('ShaderNodeNewGeometry'); x=a('ShaderNodeMixShader'); out=a('ShaderNodeOutputMaterial'); L=nt.links.new
        if GLASS in o.name: x.inputs[0].default_value=.75; t.inputs[0].default_value=(.9,.95,1,1)
        else: L(g.outputs['Backfacing'],x.inputs[0])
        L(d.outputs[0],x.inputs[1]); L(t.outputs[0],x.inputs[2]); L(x.outputs[0],out.inputs[0]); o.data.materials.clear(); o.data.materials.append(mt)
    cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.clip_start=.005; OUT.mkdir(parents=True,exist_ok=True); home={o:o.matrix_world.copy() for o in obs}
    for v in views:
        for o in obs: o.matrix_world=home[o]; o.hide_render=any(o.name.startswith(h) for h in v.get('hide',()))
        for pre,p,ax,deg,mv in v.get('pose',()):
            X=M.Translation(V(mv))@M.Translation(V(p))@M.Rotation(math.radians(deg),4,V(ax))@M.Translation(-V(p))
            for o in obs:
                if o.name.startswith(pre): o.matrix_world=X@home[o]
        cam.location=V(v['eye']); cam.rotation_euler=(V(v['at'])-V(v['eye'])).to_track_quat('-Z','Y').to_euler(); cam.data.angle=math.radians(v.get('fov',35)); sc.render.filepath=str(OUT/(v['name']+'.png')); bpy.ops.render.render(write_still=True)
    n=len(views); W,H=sc.render.resolution_x,sc.render.resolution_y; c=min(4,n); r=math.ceil(n/c); S=np.zeros((r*H,c*W,4),np.float32); S[...,3]=1
    for i,v in enumerate(views):
        im=bpy.data.images.load(str(OUT/(v['name']+'.png'))); px=np.empty(W*H*4,np.float32); im.pixels.foreach_get(px); y=(r-1-i//c)*H; x=(i%c)*W; S[y:y+H,x:x+W]=px.reshape(H,W,4)
        S[y:y+H,x:x+2,:3]=1; S[y+H-2:y+H,x:x+W,:3]=1
    im=bpy.data.images.new('sheet',c*W,r*H); im.pixels.foreach_set(S.ravel()); im.filepath_raw=str(OUT/(opt.get('sheet','sheet')+'.png')); im.file_format='PNG'; im.save()

for glb in sorted(D.glob('*.glb')):
    if opt.get('only') and opt['only'].lower() not in glb.stem.lower(): continue
    obs=load(glb); mf=D/f'manifest-{glb.stem}.json'; mf=mf if mf.exists() else D/'manifest.json'; man=json.loads(mf.read_text(encoding='utf8'))
    if 'views' in opt: render(obs,json.loads(Path(opt['views']).read_text(encoding='utf8'))); continue
    m=Model(obs); eyes=eyes_of(man); print(f'\n######## {glb.name}: {len(m.T)} triangles, {m.nI} islands, {len(m.names)} meshes, eyes {[tuple(round(x,2) for x in e) for e in eyes]}')
    if 'cross' in PARTS: do_cross(m,eyes)
    if 'buried' in PARTS or 'flush' in PARTS: do_surface(m,eyes)
    if 'back' in PARTS: do_back(m,eyes)
    if 'move' in PARTS: do_move(m,man,glb.stem)
    print(f'time {time.time()-T0:.0f} s',flush=True)

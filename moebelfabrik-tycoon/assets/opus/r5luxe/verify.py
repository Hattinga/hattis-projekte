"""bash run.sh verify.py ware     re-import, sizes against the series, flicker, stacking
bash run.sh verify.py einbau   LuxModule and MaxBadge against OP_Auto, goods, halls.  The two may run side by side. Helpers from ../r4goods/verify.py"""
import sys; sys.dont_write_bytecode=True
import math
from pathlib import Path
ME=Path(__file__).resolve().parent; OP=ME.parent
s=(OP/'r4goods/verify.py').read_text(encoding='utf8'); a,b,c,d=[s.index(k) for k in('import bpy',"g=rd(ME/","def parts(tl)","for k in C:\n    P=")]; exec(s[a:b]+s[c:d])
ME=Path(__file__).resolve().parent; L8=rd(ME/'manifest-luxe8.json'); C=L8['cells']; N=('Table','Closet','Sofa','Vitrine','Bed','Dresser')
SER=dict(Table='truck/manifest-goods4.json',Closet='r2vehicles/manifest-goods5.json',Sofa='r3goods/manifest-goods6.json',Vitrine='r3goods/manifest-goods6.json',Bed='r4goods/manifest-goods7.json',Dresser='r4goods/manifest-goods7.json')
def load(f):
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(UP/f'{f}.glb')); bpy.context.view_layer.update()
    return {o.name.split('.')[0]:[[o.matrix_world@o.data.vertices[i].co for i in q] for p in o.data.polygons for q in((p.vertices[0],p.vertices[i],p.vertices[i+1]) for i in range(1,len(p.vertices)-1))] for o in set(bpy.data.objects)-before if o.type=='MESH'}
grp=lambda n: n.rsplit('_',1)[0]
def ext(tl): return [V([f(v[i] for t in tl for v in t) for i in range(3)]) for f in(min,max)]
def loc(T,k,org): return [[v-V(org) for v in t] for n in T if grp(n)==k for t in T[n]]
def brick(lo,hi): return BVHTree.FromPolygons([V((x,y,z)) for x in(lo[0],hi[0]) for y in(lo[1],hi[1]) for z in(lo[2],hi[2])],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
bpy.ops.wm.read_factory_settings(use_empty=True); T=load('OP_Luxe8'); mode=sys.argv[sys.argv.index('--')+1]
if mode=='ware':
    ok(hashlib.sha256((UP/'OP_Luxe8.glb').read_bytes()).hexdigest()==L8['sha256'],'sha256 of the GLB equals the manifest')
    ok(set(T)==set(L8['objects']) and all(re.fullmatch('[A-Za-z0-9]+_[0-9A-F]{6}',n) for n in T),'names',len(T)); ok(all(len(o.data.materials)==1 for o in bpy.data.objects) and not bpy.data.images,'one material per mesh, no textures')
    err=max(max(((lo+hi)/2-V(e['center'])).length,((hi-lo)-V(e['size'])).length) for n,e in L8['objects'].items() for lo,hi in[ext(T[n])]); ok(err<3e-4 and all(len(T[n])==e['triangles'] for n,e in L8['objects'].items()),'bounds error',round(err,6),'triangle counts')
    tot=sum(map(len,T.values())); ok(tot<=11000 and len(T)<=80,'budget',tot,'triangles',len(T),'meshes',len({n[-6:] for n in T}),'colours'); ok(set(C)=={grp(n) for n in T},'one cell per group',len(C))
    f={k:v for g in C for k,v in flicker({n:T[n] for n in T if grp(n)==g}).items()}; ok(not f,'coplanar faces',sum(f.values()),sorted({a[:2] for a in f}))
    files={p:rd(OP/p) for p in set(SER.values())}; S={p:load(m['asset']) for p,m in files.items()}
    for n in N:
        m=files[SER[n]]
        for lux,ser in((n+'Lux',n+'Paint'),(n+'LuxCarton',n+'Carton')):
            A,B=loc(T,lux,C[lux]['origin']),loc(S[SER[n]],ser,m['cells'][ser]['origin']); (l1,h1),(l2,h2)=ext(A),ext(B); d=max(abs(x) for x in(*(l1-l2),*(h1-h2)))
            ok(d<1e-3,lux,'same box as',ser,[round(x,4) for x in h1-l1],'largest edge difference in mm',round(d*1000,2))
        P=[q for x in T if grp(x)==n+'Lux' for q in parts([[v-V(C[n+'Lux']['origin']) for v in t] for t in T[x]])]; B=[bvh(q) for q in P]; on={i for i,q in enumerate(P) if min(v.z for t in q for v in t)<3e-4}; todo=list(on)
        while todo:
            i=todo.pop()
            for j in range(len(P)):
                if j not in on and touch(P[i],P[j],(B[i],B[j])): on.add(j); todo.append(j)
        ok(len(on)==len(P),n+'Lux','nothing floats',len(on),'of',len(P),[[round(x,3) for x in sum((v for t in P[i] for v in t),V())/(3*len(P[i]))] for i in range(len(P)) if i not in on])
    # mixed pallet as onPallet in wm02-quad.luau: 24 units, layers .41 apart
    Q={k:(loc(T,k,C[k]['origin']),.29/C[k]['size'][0]) for k in C if k.endswith('Carton')}|{n+'Carton':(loc(S[SER[n]],n+'Carton',files[SER[n]]['cells'][n+'Carton']['origin']),.29/files[SER[n]]['cells'][n+'Carton']['size'][0]) for n in N}
    for r in range(3):
        K=[N[(2*r+i)%6]+q for i,q in((0,'LuxCarton'),(1,'LuxCarton'),(1,'Carton'))]; B=[bvh(Q[k][0],M.Translation(((n%2-.5)*.61+d,(n//2%2-.5)*.4,.1457+n//4*.41))@M.Scale(Q[k][1]*.999,4)) for n in range(12) for d in(-.16,.16) for k in(K[(n+n//4)%3],)]
        ok(not any(B[i].overlap(B[j]) for i in range(24) for j in range(i)),'pallet with luxury and series cartons free',K)
else:
    AM=rd(OP/'auto/manifest.json'); A=load('OP_Auto'); G=defaultdict(list); [G[grp(n)].extend(t) for n,t in A.items()]; still=[n for n in G if n not in AM['spin']]
    def swept(g,near):     # moving parts in 12 positions
        e=AM['spin'].get(g); X=[M.Identity(4)] if not e else [M.Translation(e['center'])@M.Rotation(math.radians(30*i+7),4,e['axis'].upper())@M.Translation(-V(e['center'])) for i in range(12)]; return [bvh(G[g],x) for x in X]
    U=C['LuxModule']; mc=V(U['machineCenter']); mod=[[v+mc for v in t] for t in loc(T,'LuxModule',U['origin'])]; mb=bvh(mod); lo,hi=ext(mod)
    h=[g for g in G if any(mb.overlap(b) for b in swept(g,mod))]; ok(not h,'LuxModule free of all',len(G),'groups of OP_Auto, moving parts in 12 positions',h)
    ok(bvh(mod,M.Translation((.35,0,0))).overlap(swept('TPack1',mod)[0]) and mb.overlap(brick((-34.4,8.3,.905),(-29,9.4,1.505))),'control: a shifted module and too wide goods are found')
    ok(not mb.overlap(brick((-34.4,8.8-.30,.905),(-29,8.8+.30,1.505))),'goods path 0.60 m wide and 0.60 m high on the belt is free'); z=min(v.z for t in mod for v in t if abs(v.y-8.8)<.3 and v.z>1); ok(z>=1.6,'press above the belt, lowest point',round(z,3))
    ok(lo.y>=8.8-.985 and hi.y<=8.8+.97,'does not reach further into the walkway than the machine, y',round(lo.y-8.8,3),round(hi.y-8.8,3)); p=ext(G['TPack1']); ok(True,'gap to TPack1',round(p[0].x-hi.x,3),'gap to the belt corner',round(lo.x-(-34+.455),3))
    m0=C['MaxBadge']; bad0=loc(T,'MaxBadge',m0['origin']); l,hh=ext(bad0); ok(abs(hh.y)<1e-4 and l.y<0,'badge lies in front of its mounting face'); ok(set(m0['mounts'])=={'TSaw0','TSand0','TAsm0','TPaint0','TPack0'},'five mounts')
    for k,e in m0['mounts'].items():
        ok(all(abs(a+b-c)<1e-3 for a,b,c in zip(e['machineCenter'],e['local'],e['plot'])),k,'local and plot agree'); W=[[v+V(e['plot']) for v in t] for t in bad0]; w=bvh(W)
        h=[g for g in(*G,) if any(w.overlap(b) for b in swept(g,W))]; hit=[bvh(G[k]).ray_cast(V(e['plot'])+V((x,0,0)),V((0,1,0))) for x in(-.2,-.1,0,.1,.2)]; gap=[r[3] for r in hit]; ok(not h and all(q is not None and q<.004 for q in gap),k,'badge free, distance to the housing in mm',[None if q is None else round(q*1000,1) for q in gap],h); ok(not w.overlap(mb),k,'badge free of LuxModule')
        # visible from the walkway: nothing of the machines in front
        eye=V(e['plot'])+V((0,-4,-.5)); al=[bvh(G[g]) for g in G]; q=V(e['plot'])+V((0,-.06,0)); D=(q-eye); ok(not any(b.ray_cast(eye,D.normalized(),D.length)[0] for b in al),k,'badge in sight from 4 m')
    H={}
    for f in('OP_Plot','OP_Hall2','OP_Hall3','OP_Hall4','OP_Plants'):
        for n,t in load(f).items(): H[f+'/'+n]=bvh(t)
    up=[t for t in mod if min(v.z for v in t)>.03]
    for n,q in dict(Table=(0,0),Closet=(43,23.2),Sofa=(0,23.2),Vitrine=(0,14.4),Bed=(43,-3.8),Dresser=(43,-12.6)).items():
        X=M.Translation((*q,0)); w=bvh(up,X); h=[k for k,b in H.items() if w.overlap(b)]
        for e in m0['mounts'].values(): y=bvh(bad0,X@M.Translation(e['plot'])); h+=[k+' (badge)' for k,b in H.items() if y.overlap(b)]
        ok(not h,n,'line at',q,'module and badges free of halls and plot',h)
print('RESULT','ALL OK' if not bad else f'{len(bad)} BAD'); sys.exit(bool(bad))

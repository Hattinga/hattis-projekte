"""Clipping check: near-coplanar and shallow cuts that can be seen, back faces seen from outside, everything that moves, figures."""
import sys; sys.dont_write_bytecode=True
import bpy, json, math
from pathlib import Path
from collections import defaultdict, Counter
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree
here=Path(__file__).resolve().parent; m=json.loads((here/'manifest.json').read_text(encoding='utf8')); bad=0
def ok(c,*t):
    global bad; print('OK ' if c else 'BAD',*t); bad+=not c
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(here/'Pickup.glb')); bpy.context.view_layer.update()
T=[]                                    # (mesh, island, corners)
for o in bpy.data.objects:
    me=o.data; key={}; par=list(range(len(me.vertices)))
    def f(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    for v in me.vertices:               # glTF splits vertices at hard edges
        k=tuple(round(x,5) for x in v.co)
        if k in key: par[f(v.index)]=f(key[k])
        else: key[k]=v.index
    for p in me.polygons:
        a=p.vertices[:]; par[f(a[1])]=f(a[0]); par[f(a[2])]=f(a[0])
    for p in me.polygons:
        t=[o.matrix_world@me.vertices[i].co for i in p.vertices]; T.append((o.name,(o.name,f(p.vertices[0])),t))
def tree(L): return BVHTree.FromPolygons([v for t in L for v in t],[(3*i,3*i+1,3*i+2) for i in range(len(L))])
N=[]
for n,i,t in T: c=(t[1]-t[0]).cross(t[2]-t[0]); N.append((c.normalized(),c.length/2))
tr=[t for *_,t in T]; solid=[i for i,(n,*_) in enumerate(T) if '83B4CB' not in n]; ST=tree([tr[i] for i in solid])
dirs=[V((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e))) for e in(-.05,.2,.5,.9,1.4) for a in [k*math.pi/8 for k in range(16)]]
def seen(p,n):
    return sum(d.dot(n)>.1 and ST.ray_cast(p+n*.006,d)[0] is None for d in dirs)>=2
def clip2(a,b,k):
    "Overlap polygon of two triangles seen along k"
    x=k.orthogonal().normalized(); y=k.cross(x); A=[(p.dot(x),p.dot(y)) for p in a]; B=[(p.dot(x),p.dot(y)) for p in b]
    ar=lambda P:sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(P,P[1:]+P[:1]))/2
    if ar(B)<0: B=B[::-1]
    for p,q in zip(B,B[1:]+B[:1]):
        s=lambda c:(q[0]-p[0])*(c[1]-p[1])-(q[1]-p[1])*(c[0]-p[0]); o=[]
        for c,d in zip(A,A[1:]+A[:1]):
            u,w=s(c),s(d)
            if u>=0: o.append(c)
            if u*w<0: h=u/(u-w); o.append((c[0]+(d[0]-c[0])*h,c[1]+(d[1]-c[1])*h))
        A=o
        if len(A)<3: return 0,None
    a_=abs(ar(A)); c=[sum(p[i] for p in A)/len(A) for i in(0,1)]; return a_,(x,y,c)
# 1 near coplanar: same direction, gap below 4 mm, overlap above 1 cm2, visible, different colour or different part
cell=defaultdict(list); S=.12; near={}; cuts={}
for i,t in enumerate(tr):
    if N[i][1]<1e-6: continue
    lo=[int(math.floor((min(p[a] for p in t)-.004)/S)) for a in range(3)]; hi=[int(math.floor((max(p[a] for p in t)+.004)/S)) for a in range(3)]
    for x in range(lo[0],hi[0]+1):
        for y in range(lo[1],hi[1]+1):
            for z in range(lo[2],hi[2]+1): cell[x,y,z].append(i)
done=set()
for L in cell.values():
    for a,i in enumerate(L):
        for j in L[a+1:]:
            if T[i][1]==T[j][1] or (i,j) in done or T[i][0]==T[j][0]: continue
            c=N[i][0].dot(N[j][0])
            if c<.985: continue
            done.add((i,j)); k=N[i][0]; ar,q=clip2(tr[i],tr[j],k)
            if ar<1e-4: continue
            x,y,(u,w)=q; o=x*u+y*w; hi_=k.dot(tr[i][0]); n2=N[j][0]; hj=(n2.dot(tr[j][0])-n2.dot(o))/n2.dot(k)
            if abs(hi_-hj)<.004:
                p=o+k*max(hi_,hj)
                if seen(p,k): near[(T[i][0],T[j][0])+tuple(round(v,2) for v in p)]=(round(ar*1e4,1),round((hi_-hj)*1000,1))
ok(not near,'near coplanar',len(near)); [print('    ',k,'cm2, mm',v) for k,v in sorted(near.items(),key=lambda q:-q[1][0])[:25]]
# 2 shallow cuts between parts of different colour, visible
allT=tree(tr)
for i,j in allT.overlap(allT):
    if i<j and T[i][0]!=T[j][0] and min(N[i][1],N[j][1])>1e-6 and N[i][0].dot(N[j][0])>.90:
        k=N[i][0]; ar,q=clip2(tr[i],tr[j],k)
        if ar<4e-5: continue
        x,y,(u,w)=q; p=x*u+y*w+k*k.dot(tr[i][0])
        if seen(p,k): cuts[(T[i][0],T[j][0])+tuple(round(v,2) for v in p)]=round(ar*1e4,1)
ok(not cuts,'shallow visible cuts',len(cuts)); [print('    ',k,v) for k,v in sorted(cuts.items(),key=lambda q:-q[1])[:40]]
# 3 back faces first hit from outside, and through the panes
gv=m['moving']['PickupGate']; pv=V(gv['pivot'])
def pose(gate,steer):
    out=[]
    for n,_,t in T:
        if n.startswith('PickupGate') and gate: X=M.Translation(pv)@M.Rotation(math.radians(gate),4,V(gv['axis']))@M.Translation(-pv); t=[X@v for v in t]
        if 'Front_' in n and steer: c=V(m['wheels'][n.split('_')[0]]['center']); X=M.Translation(c)@M.Rotation(math.radians(steer),4,'Z')@M.Translation(-c); t=[X@v for v in t]
        out.append(t)
    return out
for gate,steer in((0,0),(90,30)):
    P=pose(gate,steer); Q=[P[i] for i in solid]; B=tree(Q); hits=Counter(); total=0; ex={}
    for az in range(0,360,15):
        for r,z in((4.5,.5),(4.5,1.5),(5,3.2),(7,6)):
            e=V((r*math.cos(math.radians(az)),r*1.25*math.sin(math.radians(az)),z)); f_=(V((0,0,1.0))-e).normalized(); x=f_.cross(V((0,0,1))).normalized(); y=x.cross(f_)
            for a in range(-60,61):
                for b in range(-34,35):
                    d=(f_+x*a*.0125+y*b*.0125).normalized(); h,n,i,_=B.ray_cast(e,d)
                    if h is None: continue
                    total+=1; t=Q[i]; g=(t[1]-t[0]).cross(t[2]-t[0])
                    if g.length>1e-7 and g.normalized().dot(d)>.02: k=(T[solid[i]][0],)+tuple(round(v*5)/5 for v in h); hits[k]+=1; ex[k]=(tuple(round(v,2) for v in e),tuple(round(v,3) for v in h))
    ok(sum(hits.values())<=total*2e-5,'back faces seen, gate',gate,'steer',steer,sum(hits.values()),'of',total); [print('    ',k,v,ex[k]) for k,v in hits.most_common(25)]
# 4 moving parts
part=lambda pre:[t for n,_,t in T if n.startswith(pre)]; body=[(n,t) for n,_,t in T if n.startswith('Pickup_')]; BB=tree([t for _,t in body])
def touch(L,X,D=None): r=(D or BB).overlap(tree([[X@v for v in t] for t in L])); return Counter(body[i][0] for i,_ in r) if D is None else len(r)
for w,e in m['wheels'].items():
    c=V(e['center']); L=part(w+'_'); h={}
    for a in(range(-38,39,2) if 'Front' in w else (0,)):
        for dz in(0,.03,.06,.09,.11):
            q=touch(L,M.Translation(c+V((0,0,dz)))@M.Rotation(math.radians(a),4,'Z')@M.Translation(-c))
            if q: h[a,dz]=dict(q)
    ok(not h,w,'free up to 38 deg and 11 cm',list(h.items())[:4])
GT=part('PickupGate'); h={a:q for a in range(2,91,2) if (q:=touch(GT,M.Translation(pv)@M.Rotation(math.radians(a),4,V(gv['axis']))@M.Translation(-pv)))}; ok(not h,'gate free 2..90 deg',h)
def cube(c,d):
    q=[V([c[i]+d[i]*s[i]/2 for i in range(3)]) for s in((x,y,z) for x in(-1,1) for y in(-1,1) for z in(-1,1))]
    return [[q[i] for i in f] for a in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)) for f in((a[0],a[1],a[2]),(a[0],a[2],a[3]))]
st=m['steering']; c=V(st['pivot']); ax=V(st['axis']); bar=part('PickupBar'); I=M.Identity(4)
turn=[M.Translation(c)@M.Rotation(math.radians(a),4,ax)@M.Translation(-c) for a in range(-104,105,8)]
col=[touch(bar,X) for X in turn]; far=[p for X in turn for i,j in BB.overlap(tree([[X@v for v in t] for t in bar])) if (p:=(sum(body[i][1],V())/3-c)).length>.0 and (sum([X@v for v in bar[j]],V())/3-c).length>.075]
ok(not far,'steering wheel +-104 deg touches only its column',sum(map(len,col)),len(far))
FIG=dict(torso=((0,0,.33),(.56,.27,.56)),head=((0,0,.785),(.32,.32,.33)))
for s,k in((-1,'R'),(1,'L')): FIG|={'thigh'+k:((s*.14,-.20,.085),(.26,.50,.17)),'shin'+k:((s*.14,-.40,-.09),(.24,.17,.30)),'arm'+k:((s*.42,-.12,.45),(.27,.30,.27)),'hand'+k:((s*.36,-.34,.40),(.20,.30,.18))}
fig={w:{k:cube(V(m[w]['point'])+V(c_)+V((0,0,.004)),d) for k,(c_,d) in FIG.items()} for w in('seat','mate')}
for w in fig:
    for k,L in fig[w].items():
        q=touch(L,I); 
        if q: print('    ',w,k,'meets',dict(q))
    ok(not any(touch(bar,X,tree(L)) for X in turn for L in fig[w].values()),w,'free of steering wheel')
bb=lambda k,w:(V(m[w]['point'])+V(FIG[k][0]),FIG[k][1])
over=[(a,b) for a in FIG for b in FIG if all(abs(bb(a,'seat')[0][i]-bb(b,'mate')[0][i])<(bb(a,'seat')[1][i]+bb(b,'mate')[1][i])/2-1e-6 for i in range(3))]; print('     driver meets mate:',over)
# figures: first thing hit from outside without a pane or panel in front, and arms that show beside the console through the panes
F=[(w+' '+k,t) for w in fig for k,L in fig[w].items() for t in L]; A=tree(tr+[t for _,t in F]); n0=len(tr); C=Counter()
for az in range(0,360,10):
    for z in(1.4,1.9,2.8):
        e=V((4.5*math.cos(math.radians(az)),5*math.sin(math.radians(az)),z))
        for a in range(-40,41):
            for b in range(-25,26):
                p=V((0,-.2,1.5))+V((-math.sin(math.radians(az)),math.cos(math.radians(az)),0))*a*.025+V((0,0,b*.025)); h=A.ray_cast(e,(p-e).normalized())
                if h[2] is not None and h[2]>=n0: C[F[h[2]-n0][0]+' '+str(tuple(round(v,3) for v in h[0]))+' from '+str(tuple(round(v,2) for v in e))]+=1
ok(not C,'figures stay inside',C.most_common(12))
print('RESULT','ALL OK' if not bad else f'{bad} BAD'); sys.exit(bool(bad))

"""Checks the exported GLBs against manifest, sources and rules. blender ... -P check.py -- <dir with orig.json>"""
import bpy,json,sys
from math import *
from pathlib import Path
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree
here=Path(__file__).resolve().parent; OP=here.parent; man=json.loads((here/'manifest.json').read_text()); orig=json.loads((Path(sys.argv[-1])/'orig.json').read_text()); bad=0
def ok(c,*t):
    global bad; bad+=not c; print('ok  ' if c else 'FAIL',*t)
got={}
for f in man['files']:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(Path.home()/'RobloxUploads'/f))
    for o in bpy.data.objects:
        if o.type=='MESH': o.data.calc_loop_triangles(); got[o.name]=(f,[tuple(o.matrix_world@v.co) for v in o.data.vertices],[tuple(t.vertices) for t in o.data.loop_triangles],len(o.data.materials))
ok(set(got)==set(man['objects']),'names',len(got))
e=0
for n,m in man['objects'].items():
    c=got[n][1]; lo,hi=[[f(p[i] for p in c) for i in range(3)] for f in(min,max)]
    e=max(e,*(abs((a+b)/2-q) for a,b,q in zip(lo,hi,m['center'])),*(abs(b-a-q) for a,b,q in zip(lo,hi,m['size']))); assert got[n][3]==1 and got[n][0]==m['file'] and len(got[n][2])==m['triangles'],n
ok(e<1e-3,'bounds, one material, triangles; max error m',round(e,6))
key=lambda p:tuple(round(x,2) for x in p); near=lambda p,s:any((round(p[0]+a,2),round(p[1]+b,2),round(p[2]+c,2)) in s for a in(-.01,0,.01) for b in(-.01,0,.01) for c in(-.01,0,.01))
lost={n:[p for p in orig[n] if not near(p,s)] for n in got if orig.get(n) for s in [{key(p) for p in got[n][1]}]}
def region(p,n):
    if n.startswith(('Dealer','Market')): u=abs(p[0]); return (14.2<u<18.2 and -18.7<p[1]<-15.3) or (23.2<u<26.9 and -34<p[1]<-27) or (30.8<u<33.1 and 5.4<p[1]<6.9)
    if n[:3]=='OPS': return any(hypot(p[0]-q['at'][0],p[1]-q['at'][1])<1.05 for q in man['planters']['removedPlanters'])
    if n[:3]=='Fac': return p[2]>-99
    return p[2]>.013
ok(all(region(p,n) for n,l in lost.items() for p in l),'only pieces in the fix areas are gone; vertices removed',sum(map(len,lost.values())),'in factories',sum(len(l) for n,l in lost.items() if n[:3]=='Fac'))
# full lots: replaced meshes plus untouched ones
def lib(f,want):
    with bpy.data.libraries.load(str(OP/f)) as (a,b): b.objects=[n for n in a.objects if want(n)]
    r={}
    for o in b.objects:
        if o.type=='MESH': o.data.calc_loop_triangles(); r[o.name]=([tuple(o.location+v.co) for v in o.data.vertices],[tuple(t.vertices) for t in o.data.loop_triangles])
    return r
def pieces(vs,fs):
    p=list(range(len(vs))); s={}
    def f(a):
        while p[a]!=a: p[a]=p[p[a]]; a=p[a]
        return a
    for i,v in enumerate(vs):
        k=tuple(round(x,4) for x in v); p[f(i)]=f(s.setdefault(k,i))
    for t in fs: p[f(t[0])]=f(t[1]); p[f(t[1])]=f(t[2])
    g={}
    for t in fs: g.setdefault(f(t[0]),[]).append(t)
    for ts in g.values():
        ix=sorted({i for t in ts for i in t}); m={i:k for k,i in enumerate(ix)}; c=[V(vs[i]) for i in ix]
        yield c,[tuple(m[i] for i in t) for t in ts]
def floating(d,x0,x1,y0,y1,floor):
    P=[]
    for n,(vs,fs) in d.items():
        for c,t in pieces(vs,fs):
            lo,hi=[V([f(p[i] for p in c) for i in range(3)]) for f in(min,max)]
            if hi.x>x0 and lo.x<x1 and hi.y>y0 and lo.y<y1: P.append((n,lo,hi,c,t))
    up=[i for i,p in enumerate(P) if p[1].z<=floor]; seen=set(up); T={}
    tree=lambda i:T.setdefault(i,BVHTree.FromPolygons([v for v in P[i][3]],P[i][4]))
    def touch(a,b):
        A,B=P[a],P[b]
        if not all(A[1][k]<=B[2][k]+.006 and A[2][k]>=B[1][k]-.006 for k in range(3)): return False
        if len(A[3])<25 and len(B[3])<25 and min(abs(A[1].z-B[2].z),abs(B[1].z-A[2].z))<.002: return True   # bar lying across a post
        for O,Q in((A,B),(B,A)):   # open undersides: a post ending inside the opening carries the piece
            E={}
            for t in O[4]:
                for k in range(3): e_=frozenset(tuple(round(x,4) for x in O[3][t[k-m]]) for m in(0,1)); E[e_]=E.get(e_,0)+1
            if 1 in E.values() and any(all(O[1][k]-.006<=v[k]<=O[2][k]+.006 for k in range(3)) for v in Q[3]): return True
        return bool(tree(a).overlap(tree(b))) or min(tree(b).find_nearest(v)[3] for v in A[3])<.006 or min(tree(a).find_nearest(v)[3] for v in B[3])<.006
    while up:
        a=up.pop()
        for b in range(len(P)):
            if b not in seen and touch(a,b): seen.add(b); up.append(b)
    return [(P[i][0],[round(x,2) for x in P[i][1]],[round(x,2) for x in P[i][2]]) for i in range(len(P)) if i not in seen],len(P)
for lot,s in(('Dealer',-1),('Market',1)):
    old=lib(f'trade/OP_{lot}.blend',lambda n:n.startswith(lot)); new={**old,**{n:got[n][1:3] for n in got if n.startswith(lot)}}
    yard=lambda d:{n:v for n,v in d.items() if 'Inside' not in n and 'House' not in n}
    box=sorted((12*s,34*s)); a,_=floating(yard(old),*box,-26,-6,.05); b,k=floating(yard(new),*box,-26,-6,.05); print(lot,'forecourt: floating pieces before',len(a),'after',len(b),'of',k); ok(not b,lot,'forecourt',b[:8])
    if lot=='Market': b,k=floating({n:v for n,v in new.items() if 'Inside' in n},30.8,33.1,5.4,6.9,.05); b=[q for q in b if q[1][2]<1.2]; ok(not b,'carts inside',b[:5])
    z=[c for c,t in pieces(*new[lot+'Yard_DAD6C8']) if all(23.2<abs(p.x)<26.9 and -34<p.y<-27.1 for p in c)]; d=[(round(max(p.x for p in c)-min(p.x for p in c),2),round(max(p.y for p in c)-min(p.y for p in c),2)) for c in z]; ok(len(d)==7 and all(x>4*y for x,y in d),lot,'stripes along traffic (x, y)',set(d),len(d))
# signs against everything else on the same factory
net=json.loads((OP.parent/'wm01/network.json').read_text()); old=lib('houses/Landmarks.blend',lambda n:n.startswith('Factory'))
for i,(k,x,y,a) in enumerate(net['sites']):
    if k!='factory': continue
    I=(M.Translation((x,y,y*.028))@M.Rotation(radians(a),4,'Z')).inverted(); r=[]
    for d in(old,{**old,**{n:v[1:3] for n,v in got.items() if n[:3]=='Fac'}}):
        S,R=[],[]
        for n,(vs,fs) in d.items():
            if n.startswith(f'Factory{i:02}_'):
                for c,t in pieces([tuple(I@V(p)) for p in vs],fs):
                    q=[f(p[j] for p in c) for f in(min,max) for j in range(3)]; (S if q[0]>17.7 and q[3]<20.3 and q[1]>-14.4 and q[4]<-13.88 and q[2]>4 and (q[3]-q[0]<2.6) and n[-6:] in('F7F1E3','3B6EA2','2F827B','B4503B','F0B23F') else R).append((n,c,t,q))
        tr=[BVHTree.FromPolygons(c,t) for _,c,t,_ in S]; hit={}
        for n,c,t,q in R:
            T_=BVHTree.FromPolygons(c,t)
            if any(T_.overlap(s_) for s_ in tr): hit[n[-6:]]=hit.get(n[-6:],0)+1
        low=min(q[2] for *_,q in S); high=max(q[5] for *_,q in S); r.append((len(S),round(low,2),round(high,2),hit))
    print(f'Factory{i:02} sign pieces, z range, touching colours: before',r[0],'after',r[1]); ok(set(r[1][3])<={['DDA486','EED9AE','A3C2D3','EBC981','DDA486'][[j for j,q in enumerate(net['sites']) if q[0]=='factory'].index(i)]} and r[1][2]<6.5,'sign only meets its own wall')
# tracks
vs,fs=got['Ground_A58E6B'][1:3]; T=[(c,t) for c,t in pieces(vs,fs) if c[0].z>.013]; ok(len(T)==2,'track cores',len(T))
print('track triangles',sum(len(t) for _,t in T),'x',[round(min(p.x for c,_ in T for p in c),2),round(max(p.x for c,_ in T for p in c),2)],'y',[round(min(p.y for c,_ in T for p in c),2),round(max(p.y for c,_ in T for p in c),2)])
up=min((V(vs[b])-V(vs[a])).cross(V(vs[c])-V(vs[a])).z for a,b,c in fs); ok(up>=-1e-9,'ground faces up'); vs2,fs2=got['Ground_BBA887'][1:3]; ok(min((V(vs2[b])-V(vs2[a])).cross(V(vs2[c])-V(vs2[a])).z for a,b,c in fs2)>=-1e-9,'shoulder faces up')
print('RESULT','FAILED' if bad else 'all passed',bad)

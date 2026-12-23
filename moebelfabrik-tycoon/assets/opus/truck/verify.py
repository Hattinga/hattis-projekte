"""Re-import OP_Truck and OP_Goods4 and check them against the manifests. Helpers as in ../vehicles/verify.py.  bash run.sh verify.py"""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
ME=Path(__file__).resolve().parent; sys.path[:0]=[str(ME.parent/'vehicles')]
from scene import *
import hashlib, re
from collections import defaultdict
from mathutils.bvhtree import BVHTree
rd=lambda p: json.loads(p.read_text(encoding='utf8'))
for f,p in(('OP_Goods3',ME.parent/'line-c/manifest-goods3.json'),('OP_Goods4',ME/'manifest-goods4.json')):
    for k,c in rd(p)['cells'].items(): GOODS.setdefault(k,(f,tuple(c['origin'])))
bad=[]
def ok(c,*t):
    print('OK ' if c else 'BAD',*t)
    if not c: bad.append(t)
def tris(o): return [[o.matrix_world@o.data.vertices[i].co for i in p.vertices] for p in o.data.polygons]
def bvh(tl,X=M.Identity(4)):
    vs=[X@v for t in tl for v in t]; return BVHTree.FromPolygons(vs,[(3*i,3*i+1,3*i+2) for i in range(len(tl))])
def cube(c,d,X=M.Identity(4)):
    q=[X@V([c[i]+d[i]*s[i]/2 for i in range(3)]) for s in((x,y,z) for x in(-1,1) for y in(-1,1) for z in(-1,1))]
    return [[q[i] for i in f] for a in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)) for f in((a[0],a[1],a[2]),(a[0],a[2],a[3]))]
def flicker(T):
    P=defaultdict(list); hits=defaultdict(int)
    for n,tl in T.items():
        for t in tl:
            c=(t[1]-t[0]).cross(t[2]-t[0])
            if c.length<2e-6: continue
            k=c.normalized(); P[tuple(round(x,2)+0. for x in k)].append((k,k.dot(t[0]),n,t))
    def sat(a,b,k):
        for t in(a,b):
            for i in range(3):
                ax=k.cross(t[(i+1)%3]-t[i]).normalized(); A=[ax.dot(p) for p in a]; B=[ax.dot(p) for p in b]
                if min(max(A),max(B))-max(min(A),min(B))<1.5e-3: return False
        return True
    for L in P.values():
        L.sort(key=lambda q:q[1])
        for i,(k,d,n,t) in enumerate(L):
            for k2,d2,n2,t2 in L[i+1:]:
                if d2-d>4e-3: break
                if n2!=n and k.dot(k2)>.9999 and max(abs(k.dot(p-t[0])) for p in t2)<8e-4 and sat(t,t2,k): hits[(n,n2)+tuple(round(x,2) for x in sum(t,V())/3)]+=1
    return dict(hits)
def load(asset,m,pat):
    bpy.ops.wm.read_factory_settings(use_empty=True); cache.clear(); mats.clear(); p=UP/f'{asset}.glb'; ok(hashlib.sha256(p.read_bytes()).hexdigest()==m['sha256'],asset,'sha256')
    bpy.ops.import_scene.gltf(filepath=str(p)); bpy.context.view_layer.update(); T={}; err=0; cnt=True
    for o in list(bpy.data.objects):
        assert o.type=='MESH' and len(o.data.materials)==1 and re.fullmatch(pat,o.name),o.name
        e=m['objects'][o.name]; T[o.name]=tris(o); vs=[o.matrix_world@v.co for v in o.data.vertices]; lo,hi=[V([f(v[i] for v in vs) for i in range(3)]) for f in(min,max)]
        err=max(err,((lo+hi)/2-V(e['center'])).length,((hi-lo)-V(e['size'])).length); cnt&=len(o.data.polygons)==e['triangles']
    ok(set(T)==set(m['objects']),'names',len(T)); ok(err<2e-4 and cnt,'bounds error',round(err,6)); ok(sum(map(len,T.values()))==m['triangles'],'triangles',m['triangles']); f=flicker(T); ok(not f,'coplanar',sum(f.values()),list(f.items())[:14]); return T
g=rd(ME/'manifest-goods4.json'); T=load('OP_Goods4',g,r'(TableKit|TableSanded|Table|TablePaint|TableCarton|Pallet)_[0-9A-F]{6}')
def cell(k): o=V(g['cells'][k]['origin']); return [v-o for n,t in T.items() if n.rsplit('_',1)[0]==k for q in t for v in q]
A,C=cell('Table'),cell('TableCarton'); ok(max(v.z for v in A)<max(v.z for v in C)-.01 and max(abs(v[i]) for v in A for i in(0,1))<max(abs(v.x) for v in C)-.002,'table fits into carton')
m=rd(ME/'manifest-truck.json'); T=load('OP_Truck',m,r'Truck(LFront|RFront|LBack|RBack|Bar|Pallet)?_[0-9A-F]{6}')
ok(m['triangles']<=11000 and m['bounds']['size'][0]<=2.2 and m['bounds']['size'][2]<=2.7,'limits',m['bounds']); ok(abs(m['bounds']['min'][2])<3e-3,'ground')
body={n:bvh(t) for n,t in T.items() if n.startswith('Truck_')}; pal={n:bvh(t) for n,t in T.items() if n.startswith('TruckPallet_')}
def hits(B,S=body):
    h={}
    for n,b in S.items():
        o=b.overlap(B)
        if o: c=sum((sum(T[n][i],V())/3 for i,_ in o),V())/len(o); h[n]=(len(o),*[round(x,2) for x in c])
    return h
for w,e in m['wheels'].items():
    c=V(e['center']); tl=[t for n in T if n.startswith(w+'_') for t in T[n]]
    ok(all((V(m['objects'][n]['center'])-c).length<2e-5 for n in T if n.startswith(w+'_')) and abs(c.z-e['radius'])<1e-6,w,'centred on hub'); h={}
    for a in(range(-32,33,8) if 'Front' in w else (0,)):
        for dz in(0,.015,.03): h.update(hits(bvh([[v+V((0,0,dz)) for v in t] for t in tl],M.Translation(c)@M.Rotation(math.radians(a),4,'Z')@M.Translation(-c))))
    ok(not h,w,'free, steer 32 deg, bump 3 cm',h)
bar=[t for n in T if n.startswith('TruckBar_') for t in T[n]]; st=m['steering']; c=V(st['pivot'])
print('   steering wheel touches (column expected)',{a:h for a in(-110,-55,0,55,110) if (h:=hits(bvh(bar,M.Translation(c)@M.Rotation(math.radians(a),4,V(st['axis']))@M.Translation(-c))))})
S=V(m['seat']['point']); torso=[t for q,d,_ in boxes(S)[:2] for t in cube(q,d)]; hh=hits(bvh(torso)); ok(not [1 for v in hh.values() if v[3]>S.z+.02],'torso and head free',hh)
print('   whole block figure touches',hits(bvh([t for q,d,_ in boxes(S) for t in cube(q,d)])))
up=min(b.ray_cast(S+V((0,0,.3)),V((0,0,1)))[3] or 9 for b in body.values())+.3; ok(up>=1.0,'headroom above seat',round(up,3))
ok(not hits(bvh([t for n in T if n.startswith('TruckPallet_') for t in T[n]])),'pallet free of bed',hits(bvh([t for n in T if n.startswith('TruckPallet_') for t in T[n]])))
sup=dict(body)|pal
for kind in('Small','Stool','Carton','Chair','ChairCarton','Table','TableCarton','Large','BigBox'):
    L=m['pairs'] if kind in('Large','BigBox') else m['slots']; G=[]; H={}; low=set()
    for i,e in enumerate(L):
        X=spot(e)
        if kind=='BigBox': tl=cube((0,0,.30),(.88,.60,.60),X)
        else:
            r=goods(kind,X); bpy.context.view_layer.update(); tl=[t for o in r for t in tris(o)]; [bpy.data.objects.remove(o) for o in r]
            if kind in('Small','Large'): pass
        G.append(bvh(tl)); H.update(hits(G[-1])); H.update(hits(G[-1],pal))
    n=sum(bool(G[i].overlap(G[j])) for i in range(len(G)) for j in range(i)); ok(not H and not n,kind,'x',len(L),'free of body, pallet and each other',H,n)
gap=defaultdict(int); q=m['slots'][:12]
for e in q:       # support under every lower slot: share of a .36 x .36 grid that finds a surface within 6 mm
    p=V(e['point']); k=[(dx,dy) for dx in(-.17,-.06,.06,.17) for dy in(-.17,-.06,.06,.17) if any((r:=b.ray_cast(p+V((dx,dy,.001)),V((0,0,-1)),.007))[0] is not None for b in sup.values())]
    ok({(x>0,y>0) for x,y in k}=={(a,b) for a in(True,False) for b in(True,False)},'slot',e['point'],'supported',len(k),'/16')
for i,e in enumerate(m['pairs']): a,b=[V(m['slots'][q-1]['point']) for q in e['slots']]; assert ((a+b)/2-V(e['point'])).length<1e-3 and abs((a-b).length-.44)<1e-6 and e['slots']==[2*i+1,2*i+2]
print('RESULT','ALL OK' if not bad else f'{len(bad)} BAD'); sys.exit(bool(bad))

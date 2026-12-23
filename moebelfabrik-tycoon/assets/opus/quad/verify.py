"""Re-import both GLBs into an empty scene and check them against the manifests."""
import bpy, json, math, re, sys, hashlib
from pathlib import Path
from collections import defaultdict
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree
here=Path(__file__).resolve().parent; bad=[]
def ok(c,*t):
    print('OK ' if c else 'BAD',*t)
    if not c: bad.append(t)
def tris(o): return [[o.matrix_world@o.data.vertices[i].co for i in p.vertices] for p in o.data.polygons]
def load(glb,man):
    bpy.ops.wm.read_factory_settings(use_empty=True); p=Path.home()/'RobloxUploads'/glb; m=json.loads((here/man).read_text())
    ok(hashlib.sha256(p.read_bytes()).hexdigest()==m['sha256'],glb,'sha256')
    bpy.ops.import_scene.gltf(filepath=str(p)); bpy.context.view_layer.update(); T={}; err=0
    for o in bpy.data.objects:
        assert o.type=='MESH',o.name
        T[o.name]=tris(o); vs=[o.matrix_world@v.co for v in o.data.vertices]
        lo,hi=[V([f(v[i] for v in vs) for i in range(3)]) for f in(min,max)]; e=m['objects'][o.name]
        err=max(err,((lo+hi)/2-V(e['center'])).length,((hi-lo)-V(e['size'])).length)
        assert len(o.data.materials)==1 and len(o.data.polygons)==e['triangles'] and re.fullmatch(r'\w+_[0-9A-F]{6}',o.name)
        assert all(abs(x)<1e-6 for x in o.matrix_world.to_euler()) and o.scale==V((1,1,1))
    ok(set(T)==set(m['objects']),glb,'names',len(T)); ok(err<1e-4,'bounds error',round(err,7))
    ok(sum(map(len,T.values()))==m['triangles'],'triangles',m['triangles'],'max',max(map(len,T.values()))); return m,T
def bvh(tl,X=M.Identity(4)):
    vs=[X@v for t in tl for v in t]; return BVHTree.FromPolygons(vs,[(3*i,3*i+1,3*i+2) for i in range(len(tl))])
def flicker(T):
    "Same-facing coplanar overlaps between different colours."
    P=defaultdict(list); C=next(iter(T.values()))[0][0]
    for n,tl in T.items():
        for t in tl:
            c=(t[1]-t[0]).cross(t[2]-t[0])
            if c.length<2e-6: continue
            k=c.normalized(); P[tuple(round(x,2) for x in k)].append((k,k.dot(t[0]-C),n,t))
    hits=defaultdict(int)
    def sat(a,b,k):
        for t in(a,b):
            for i in range(3):
                ax=k.cross(t[(i+1)%3]-t[i]).normalized(); A=[ax.dot(p) for p in a]; B=[ax.dot(p) for p in b]
                if min(max(A),max(B))-max(min(A),min(B))<1e-3: return False
        return True
    for L in P.values():
        L.sort(key=lambda q:q[1])
        for i,(k,d,n,t) in enumerate(L):
            for k2,d2,n2,t2 in L[i+1:]:
                if d2-d>8e-3: break
                if n2!=n and k.dot(k2)>.99999 and max(abs(k.dot(p-t[0])) for p in t2)<4e-4 and sat(t,t2,k): hits[tuple(sorted((n,n2)))+tuple(round(x,2) for x in t[0])]+=1
    return dict(hits)
def wheels(T,m):
    for w,e in m['wheels'].items():
        c=V(e['center']); ns=[n for n in T if n.startswith(w+'_')]
        ok(ns and all((V(m['objects'][n]['center'])-c).length<2e-5 for n in ns),w,'all',len(ns),'mesh centres on hub',e['center'])
        rub=[v for n in ns for t in T[n] for v in t]; r=[math.hypot(v.y-c.y,v.z-c.z) for v in rub]
        ok(max(r)<=e['tyreRadius']+.0015,'  radius',round(max(r),4),'width',round(max(v.x for v in rub)-min(v.x for v in rub),4))
        prof=defaultdict(float)     # radial envelope in 16 sectors must be identical
        for v in rub:
            a=math.degrees(math.atan2(v.y-c.y,v.z-c.z))%90; prof[int((math.degrees(math.atan2(v.y-c.y,v.z-c.z))%360)//90)]=max(prof[int((math.degrees(math.atan2(v.y-c.y,v.z-c.z))%360)//90)],math.hypot(v.y-c.y,v.z-c.z))
        ok(max(prof.values())-min(prof.values())<1e-4,'  runout',round(max(prof.values())-min(prof.values()),6))
m,T=load('OP_Quad.glb','manifest.json'); wheels(T,m); f=flicker(T); ok(not f,'coplanar',f)
ok(m['triangles']<=24000,'budget')
ch={n:bvh(t) for n,t in T.items() if n.startswith('ATV_')}
for w,e in m['wheels'].items():
    c=V(e['center']); tl=[t for n in T if n.startswith(w+'_') for t in T[n]]
    for a in((-32,-16,0,16,32) if 'Front' in w else (0,)):
        B=bvh(tl,M.Translation(c)@M.Rotation(math.radians(a),4,'Z')@M.Translation(-c)); h={}
        for n,b in ch.items():
            o=b.overlap(B)
            if o: h[n]=[len(o)]+[round(x,3) for x in sum((T[n][i][0] for i,_ in o),V())/len(o)-V((-19,-15,0))]
        ok(not h,w,'steer',a,'hits',h)
y={n:max(v.z for t in tl for v in t) for n,tl in T.items() if n.startswith('ATV_')}
r=[v.z for v in(v for t in T['ATV_1D2126'] for v in t) if abs(v.x+19)<.36 and v.y+15>.55]; ok(abs(max(r)-.836)<1e-3,'rack top',round(max(r),4))
if (Path.home()/'RobloxUploads/OP_Trailer.glb').exists():
    m2,T2=load('OP_Trailer.glb','manifest-trailer.json'); wheels(T2,m2); f=flicker(T2); ok(not f,'coplanar',f); ok(m2['triangles']<=7000,'budget')
    X=V(m['hitch']); O=V((X.x,X.y,0)); Q=bvh([t for tl in T.values() for t in tl if min(v.z for v in t)>-1]); TT=[t for tl in T2.values() for t in tl]
    far=[t for t in TT if max(v.y for v in t)>.12]     # coupler head encloses the ball on purpose
    lim=0
    for a in range(0,91,5):
        if any(Q.overlap(bvh(far,M.Translation(O)@M.Rotation(math.radians(s*a),4,'Z'))) for s in(-1,1)): break
        lim=a
    ok(lim>=45,'trailer yaw free up to',lim,'deg'); 
    body=bvh([t for n,tl in T2.items() if not n.startswith(('TrailerL','TrailerR')) for t in tl])
    for w in('TrailerL','TrailerR'):
        o=body.overlap(bvh([t for n,tl in T2.items() if n.startswith(w+'_') for t in tl])); ok(not o,w,'clear of body',len(o))
    g=m2['tailgate']; H=V(g['hinge']); gate=[t for n,tl in T2.items() if n.startswith('TrailerGate_') for t in tl]; rest=bvh([t for n,tl in T2.items() if not n.startswith('TrailerGate_') for t in tl])
    for a in(0,45,90,g['open']): o=rest.overlap(bvh(gate,M.Translation(H)@M.Rotation(math.radians(-a),4,'X')@M.Translation(-H))); ok(not o,'gate',a,len(o))
print('RESULT','ALL OK' if not bad else f'{len(bad)} BAD')
sys.exit(bool(bad))

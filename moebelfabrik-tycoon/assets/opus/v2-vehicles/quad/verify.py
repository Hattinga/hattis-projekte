"""Re-import Quad.glb and check it against manifest.json.  blender -b --factory-startup -t 4 --python-exit-code 1 -P verify.py"""
import bpy, json, math, re, sys, hashlib
from pathlib import Path
from collections import defaultdict
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree
here=Path(__file__).resolve().parent; bad=[]
def ok(c,*t):
    print('OK ' if c else 'BAD',*t)
    if not c: bad.append(t)
def bvh(tl,X=M.Identity(4)): return BVHTree.FromPolygons([X@v for t in tl for v in t],[(3*i,3*i+1,3*i+2) for i in range(len(tl))])
bpy.ops.wm.read_factory_settings(use_empty=True); p=here/'Quad.glb'; m=json.loads((here/'manifest.json').read_text(encoding='utf8')); O=m['objects']
ok(hashlib.sha256(p.read_bytes()).hexdigest()==m['sha256'],'sha256'); bpy.ops.import_scene.gltf(filepath=str(p)); bpy.context.view_layer.update(); T={}; err=0
for o in bpy.data.objects:
    assert o.type=='MESH' and len(o.data.materials)==1 and re.fullmatch(r'Quad(LFront|RFront|LBack|RBack|Bar)?_[0-9A-F]{6}',o.name),o.name
    e=O[o.name]; T[o.name]=[[o.matrix_world@o.data.vertices[i].co for i in f.vertices] for f in o.data.polygons]; vs=[v for t in T[o.name] for v in t]
    lo,hi=[V([f(v[i] for v in vs) for i in range(3)]) for f in(min,max)]; err=max(err,((lo+hi)/2-V(e['center'])).length,((hi-lo)-V(e['size'])).length); assert len(T[o.name])==e['triangles'] and o.scale==V((1,1,1))
ok(set(T)==set(O) and len(T)<30,'meshes',len(T)); ok(err<1e-4,'bounds error',round(err,6)); n=sum(map(len,T.values())); ok(n==m['triangles']<=14000 and max(map(len,T.values()))<10000,'triangles',n)
A=[v for k,tl in T.items() for t in tl for v in t]; B=[v for k,tl in T.items() if not k.startswith('QuadBar') for t in tl for v in t]; ext=lambda L,i:(round(min(v[i] for v in L),4),round(max(v[i] for v in L),4))
ok(ext(A,1)[1]-ext(A,1)[0]<=2.3,'length',ext(A,1)); ok(ext(B,0)[1]-ext(B,0)[0]<=1.25,'width without bar',ext(B,0),'with',ext(A,0)); ok(abs(ext(A,2)[0])<2e-3,'ground',ext(A,2))
ok('Quad_3855FA' in O and sum(k.endswith('3855FA') for k in O)==1 and 'Quad_CDB78E' in O,'paint')
# coplanar faces of different colours
P=defaultdict(list); hits=defaultdict(int)
for k,tl in T.items():
    for t in tl:
        c=(t[1]-t[0]).cross(t[2]-t[0])
        if c.length>2e-6: c.normalize(); P[tuple(round(x,2)+0. for x in c)].append((c.dot(t[0]),c,k,t))
def sat(a,b,k):
    for t in(a,b):
        for i in range(3):
            ax=k.cross(t[(i+1)%3]-t[i]).normalized(); a_=[ax.dot(q) for q in a]; b_=[ax.dot(q) for q in b]
            if min(max(a_),max(b_))-max(min(a_),min(b_))<1.5e-3: return False
    return True
for L in P.values():
    L.sort(key=lambda q:q[0])
    for i,(d,k,a,t) in enumerate(L):
        for d2,k2,b,t2 in L[i+1:]:
            if d2-d>4e-3: break
            if a!=b and k.dot(k2)>.9999 and max(abs(k.dot(q-t[0])) for q in t2)<8e-4 and sat(t,t2,k): hits[(a,b)+tuple(round(x,2) for x in sum(t,V())/3)]+=1
ok(not hits,'coplanar',dict(hits))
body={k:bvh(t) for k,t in T.items() if k.startswith('Quad_')}
def touch(Q):
    h={}
    for k,b in body.items():
        o=b.overlap(Q)
        if o: h[k]=(len(o),*[round(x,2) for x in sum((sum(T[k][i],V())/3 for i,_ in o),V())/len(o)])
    return h
for w,e in m['wheels'].items():
    c=V(e['center']); ns=[k for k in T if k.startswith(w+'_')]; tl=[t for k in ns for t in T[k]]; h={}
    ok(all((V(O[k]['center'])-c).length<2e-5 for k in ns) and max(math.hypot(v.y-c.y,v.z-c.z) for t in tl for v in t)<=.3005,w,len(ns),'meshes centred, hub',e['center'])
    piv=c-V((math.copysign(.05,c.x),0,0)); free={}       # the game turns the front wheel about an axis 5 cm inside of its middle
    for a in((0,-8,8,-17,17,-26,26,-32,32,-34,34) if 'Front' in w else (0,)):
        for r in range(0,30,5):      # rolling: the tread repeats every 30 degrees
            X=M.Translation(piv)@M.Rotation(math.radians(a),4,'Z')@M.Translation(c-piv)@M.Rotation(math.radians(r),4,'X')@M.Translation(-c)
            for i in range(0,27):
                q=touch(bvh(tl,M.Translation((0,0,i*.005))@X))
                if q: break
            else: i=27
            f=(i-1)/2
            if f<free.get(abs(a),99): free[abs(a)]=f; h[abs(a)]=(a,r,q)
    ok(free[0]>=12 and all(x>=11 for x in free.values()),w,'free travel in cm by steering angle',free,h)
bar=[t for k in T if k.startswith('QuadBar_') for t in T[k]]; s=m['steering']; c=V(s['pivot']); h={}
col=lambda t:all(((q:=v-V(s['pivot']))-V(s['axis'])*q.dot(V(s['axis']))).length<.03 for v in t); body0=body; body={k:bvh([t for t in T[k] if not col(t)]) for k in body}
for a in range(-46,47,4):
    for k,v in touch(bvh(bar,M.Translation(c)@M.Rotation(math.radians(a),4,V(s['axis']))@M.Translation(-c))).items(): h[a,k]=v
ok(not h,'bar turns 46 deg, free apart from the column',list(h.items())[:4]); body=body0
top=lambda x,y:max((b.ray_cast(V((x,y,1.6 if y>.0 else .94)),V((0,0,-1)))[0] or V()).z for b in body.values())
ok(abs(top(0,.25)-.77)<2e-3,'seat top',round(top(0,.25),4))
for cy in(-.705,.735):
    z=[top(x/100,cy+y/100) for x in range(-35,36,5) for y in range(-23,24,2)]; ok(abs(max(z)-.786)<1e-3 and sum(q>.784 for q in z)>.35*len(z),'rack',cy,'top',round(max(z),4),'support',round(sum(q>.784 for q in z)/len(z),2))
# painted wedges end in front of the flares and lie fully on top of the sheet
pad=[t for t in T['Quad_3855FA']]; ok(not bvh(pad).overlap(body['Quad_1D2126']),'wedges clear of the black parts')
up=[sum(t,V())/3 for t in pad if (t[1]-t[0]).cross(t[2]-t[0]).z>1.2e-3]; gap=[(body['Quad_CDB78E'].ray_cast(c+V((0,0,.05)),V((0,0,-1)))[3] or 0)-.05 for c in up]
ok(up and min(gap)>.004,'wedges above the sheet, mm',round(min(gap)*1e3,1),round(max(gap)*1e3,1))
# exhaust pot keeps 1 cm away from springs, rods, tyre lifted by 12 cm and everything else that is not its own pipe
def island(tl,p):
    "triangles joined by common corners with the one nearest to p"
    k=lambda v:tuple(round(x,4) for x in v); at_=defaultdict(list); [at_[k(v)].append(i) for i,t in enumerate(tl) for v in t]
    s=min(range(len(tl)),key=lambda i:(sum(tl[i],V())/3-V(p)).length); seen={s}; q=[s]
    while q:
        for v in tl[q.pop()]:
            for j in at_[k(v)]:
                if j not in seen: seen.add(j); q.append(j)
    return [tl[i] for i in seen]
def dist(A,B):
    g=[(t[0]*(n-i-j)+t[1]*i+t[2]*j)/n for n in(12,) for t in A for i in range(n+1) for j in range(n+1-i)]; b=bvh(B); return min(b.find_nearest(p)[3] for p in g)
pot=island(T['Quad_343A41'],(.241,.83,.46)); pipe=island(T['Quad_B1BFC5'],(.18,.63,.44)); ys=[v.y for t in pot for v in t]; wh=[[v+V((0,0,u)) for v in t] for u in(0,.06,.12) for k in T if k.startswith('QuadLBack_') for t in T[k]]
d={'spring':dist(pot,T['Quad_FF3738']),'black':dist(pot,T['Quad_1D2126']),'sheet':dist(pot,T['Quad_CDB78E']),'wheel':dist(pot,wh),'rods':dist(pot,[t for t in T['Quad_B1BFC5'] if t not in pipe])}
ok(max(ys)-min(ys)>.3 and min(d.values())>=.01 and not bvh(T['Quad_FF3738']).overlap(bvh(T['Quad_343A41']))==0,'exhaust pot free, cm',{k:round(x*100,1) for k,x in d.items()})
belly=min(v.z for k in body for t in T[k] for v in t); ok(belly>=.24,'ground clearance',round(belly,3))
ok(len(m['hulls'])<=7 and min(q[2]-q[5]/2 for q in m['hulls'])>=.25 and all(q[2]+q[5]/2<=.787 for q in m['hulls']),'hulls')
print('RESULT','ALL OK' if not bad else f'{len(bad)} BAD'); sys.exit(bool(bad))

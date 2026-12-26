"""Re-import Pickup.glb into an empty scene and check it against the manifest."""
import sys; sys.dont_write_bytecode=True
import bpy, json, math, hashlib, re
from pathlib import Path
from collections import defaultdict
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree
here=Path(__file__).resolve().parent; m=json.loads((here/'manifest.json').read_text(encoding='utf8')); bad=[]
def ok(c,*t):
    print('OK ' if c else 'BAD',*t)
    if not c: bad.append(t)
def bvh(tl,X=M.Identity(4)): return BVHTree.FromPolygons([X@v for t in tl for v in t],[(3*i,3*i+1,3*i+2) for i in range(len(tl))])
def cube(c,d):
    q=[V([c[i]+d[i]*s[i]/2 for i in range(3)]) for s in((x,y,z) for x in(-1,1) for y in(-1,1) for z in(-1,1))]
    return [[q[i] for i in f] for a in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)) for f in((a[0],a[1],a[2]),(a[0],a[2],a[3]))]
def flicker(T):
    P=defaultdict(list); hits=defaultdict(int)
    for n,tl in T.items():
        for t in tl:
            c=(t[1]-t[0]).cross(t[2]-t[0])
            if c.length>2e-6: k=c.normalized(); P[tuple(round(x,2)+0. for x in k)].append((k,k.dot(t[0]),n,t))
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
bpy.ops.wm.read_factory_settings(use_empty=True); p=here/'Pickup.glb'
ok(hashlib.sha256(p.read_bytes()).hexdigest()==m['sha256'],'sha256'); bpy.ops.import_scene.gltf(filepath=str(p)); bpy.context.view_layer.update(); T={}; err=0
for o in list(bpy.data.objects):
    ok(o.type=='MESH' and len(o.data.materials)==1 and bool(re.fullmatch(r'Pickup(LFront|RFront|LBack|RBack|Bar|Gate)?_[0-9A-F]{6}',o.name)),'name/material',o.name) if o.name not in m['objects'] else None
    e=m['objects'][o.name]; T[o.name]=[[o.matrix_world@o.data.vertices[i].co for i in f.vertices] for f in o.data.polygons]
    vs=[v for t in T[o.name] for v in t]; lo,hi=[V([f(v[i] for v in vs) for i in range(3)]) for f in(min,max)]
    err=max(err,((lo+hi)/2-V(e['center'])).length,((hi-lo)-V(e['size'])).length); assert len(T[o.name])==e['triangles']<=10000 and len(o.data.materials)==1
ok(set(T)==set(m['objects']) and len(T)<30,'names',len(T)); ok(err<1e-4,'bounds error',round(err,7)); ok(m['triangles']<=16300,'triangles',m['triangles'])
sx,sy,sz=m['bounds']['size']; ok(sx<=2.35 and 5.5<=sy<=5.7 and 2.2<=sz<=2.3,'size',sx,sy,sz); ok(abs(m['bounds']['min'][2])<3e-3,'ground')
f=flicker(T); ok(not f,'coplanar',sum(f.values()),list(f)[:12])
body={n:bvh(t) for n,t in T.items() if n.startswith('Pickup_')}; gate=[t for n in T if n.startswith('PickupGate') for t in T[n]]
def hits(B,D=body): return {n:len(b.overlap(B)) for n,b in D.items() if b.overlap(B)}
for w,e in m['wheels'].items():
    c=V(e['center']); L=[n for n in T if n.startswith(w+'_')]; tl=[t for n in L for t in T[n]]
    ok(all((V(m['objects'][n]['center'])-c).length<2e-5 for n in L),w,'centred on hub'); r=max(math.hypot(v.y-c.y,v.z-c.z) for t in tl for v in t); ok(abs(r-e['radius'])<6e-3,w,'radius',round(r,4))
    h={}
    for a in((-38,-19,0,19,38) if 'Front' in w else (0,)):
        for dz in(0,.055,.11):
            q=hits(bvh(tl,M.Translation(c+V((0,0,dz)))@M.Rotation(math.radians(a),4,'Z')@M.Translation(-c)))
            if q: h[(a,dz)]=q
    ok(not h,w,'free, steer 38 deg, bump 11 cm',h)
G=m['moving']['PickupGate']; pv=V(G['pivot']); ok(set(G['meshes'])=={n for n in T if n.startswith('PickupGate')},'gate meshes')
for a in(0,15,45,90):
    X=M.Translation(pv)@M.Rotation(math.radians(a),4,V(G['axis']))@M.Translation(-pv); h=hits(bvh(gate,X)); ys=[(X@v) for t in gate for v in t]; ok(not h or a==0,'gate',a,'deg free',h,'y max',round(max(v.y for v in ys),2),'z min',round(min(v.z for v in ys),2))
B=[bvh(cube((s['point'][0],s['point'][1],s['point'][2]+.227),(.42,.42,.45))) for s in m['slots']]; D={**body,'gate':bvh(gate)}
ok(len(B)==6 and not any(hits(b,D) for b in B),'6 goods 0.42 x 0.42 free',[hits(b,D) for b in B if hits(b,D)]); ok(not any(B[i].overlap(B[j]) for i in range(6) for j in range(i)),'goods free of each other')
def ray(o,d): return min([h[3] for b in D.values() if (h:=b.ray_cast(V(o),V(d)))[3] is not None] or [9])
floor=[round(1.4-ray((x,y,1.4),(0,0,-1)),3) for x in(-.4,-.23,0,.23,.4) for y in(1.2,1.79,2.4)]; print('   floor tops',sorted(set(floor))); ok(max(floor)<=m['slots'][0]['point'][2]+1e-3 and min(floor)>m['slots'][0]['point'][2]-.015,'floor at slot height')
wd=min(ray((0,y,z),(1,0,0))+ray((0,y,z),(-1,0,0)) for y in(1.1,1.8,2.45) for z in(1.27,1.4)); ln=min(ray((x,1.8,z),(0,1,0))+ray((x,1.8,z),(0,-1,0)) for x in(-.6,0,.6) for z in(1.27,1.4)); ok(wd>=1.15 and ln>=1.45,'bed inside width',round(wd,3),'length',round(ln,3))
for k in('seat','mate'):
    q=V(m[k]['point']); i=-math.copysign(1,q.x); L=[((-i*.02,0,.33),(.52,.27,.56)),   # the console may press 4 cm into the inner side of the torso
      ((0,0,.785),(.32,.32,.33))]; h={}
    for c,d in L:
        for n,v in hits(bvh(cube(q+V(c)+V((0,0,.02)),d))).items(): h[n]=v
    arm={}
    for s in(-1,1): arm.update(hits(bvh(cube(q+V((s*.42,-.12,.45)),(.27,.30,.27)))))
    ok(not set(h)-{'Pickup_CDB78E'},k,'torso and head free',h); print('   arms touch',arm,'headroom',round(ray(q+V((0,0,.3)),(0,0,1))+.3,3))
bar=[t for n in T if n.startswith('PickupBar') for t in T[n]]; st=m['steering']; c=V(st['pivot'])
print('   steering wheel touches (column expected)',{a:hits(bvh(bar,M.Translation(c)@M.Rotation(math.radians(a),4,V(st['axis']))@M.Translation(-c))) for a in(-110,0,110)})
ok(len(m['hulls'])<=7 and min(h[2]-h[5]/2 for h in m['hulls'])>=.25,'hulls',len(m['hulls']),'lowest',round(min(h[2]-h[5]/2 for h in m['hulls']),3))
clash=[(i,j) for i,h in enumerate(m['hulls']) for j,s in enumerate(m['slots']) if all(abs(h[a]-(s['point'][a]+(.225 if a==2 else 0)))<h[a+3]/2+(.21,.21,.225)[a]-1e-6 for a in range(3))]; ok(not clash,'hulls leave cargo free',clash)
# ---- gaps: the game does not draw back faces, so a ray only stops at faces that look at it
AT=[(n,t) for n,tl in T.items() for t in tl]; AB=bvh([t for _,t in AT]); AN=[(t[1]-t[0]).cross(t[2]-t[0]) for _,t in AT]
def seen(p,d,left=9.):
    "First face that is drawn: (mesh, point) or None"
    p=V(p); d=V(d).normalized()
    while left>0:
        h,_,i,r=AB.ray_cast(p,d,left)
        if h is None: return None
        if AN[i].dot(d)<0 or '83B4CB' in AT[i][0]: return AT[i][0],h
        p=h+d*1e-5; left-=r+1e-5
def leaks(eyes,targets):
    "Rays out of the cab that end outside of it"
    o=[]
    for e in eyes:
        for t in targets:
            q=seen(e,V(t)-V(e))
            if q is None or not('83B4CB' in q[0] or abs(q[1].x)<1.0 and -1.17<q[1].y<1.12 and q[1].z>.60): o.append(tuple(round(v,3) for v in t))
    return len(o),(min(o),max(o)) if o else ''
rg=lambda a,b,n:[a+(b-a)*i/n for i in range(n+1)]
eyes=[(s*x,y,z) for s in(-1,1) for x,y,z in((.405,-.1,1.73),(.405,-.25,1.6),(.1,-.3,1.8))]
b=[]
body_=body['Pickup_3855FA']
for s in(-1,1):
    for y in rg(-2.10,-1.345,60):
        z=body_.ray_cast(V((s*.345,y,1.9)),V((0,0,-1)))[0].z; h=body['Pickup_1D2126'].ray_cast(V((s*.60,y,z+.001)),V((-s,0,0)),.35)[0]
        if h is None: b.append((s,round(y,3)))
ok(not b,'gap 1 bonnet vent sits on the bonnet',len(b),b[:1],b[-1:])
for t,g in(('gap 2 B pillar closed',[(s*.93,y,z) for s in(-1,1) for y in rg(-.03,.10,65) for z in rg(.72,2.10,69)]),
           ('gap 3 footwell closed',[(s*x,y,.68) for s in(-1,1) for x in rg(0,.95,38) for y in rg(-1.03,-.90,26)]+[(s*x,-1.0,z) for s in(-1,1) for x in rg(.86,.96,10) for z in rg(.70,1.25,55)])):
    q=leaks(eyes,g); ok(not q[0],t,*q)
b=[]
for s in(-1,1):
    for z in rg(1.0,1.5,50):
        for x in rg(.92,1.02,200):
            p=V((s*x,2.592,z)); f=lambda d,l:AB.ray_cast(p,V(d),l)[0]
            if f((0,1,0),.5) is None and f((0,-1,0),.3) is None and f((-s,0,0),.1) and f((s,0,0),.1): b.append((round(s*x,4),round(z,2)))
ok(not b,'gap 4 tail corner closed',len(b),b[:1],b[-1:])
b={}
for k in('seat','mate'):
    q=V(m[k]['point']); i=-math.copysign(1,q.x)      # inner arm: nothing of it may show on the far side or on top of the console
    for y in rg(-.345,-.055,29):
        for z in rg(.32,.58,13):
            h=seen((q.x+i*.90,q.y-.12+(y+.20),q.z+z),(-i,0,0)); far=q.x+i*(.42+.135)
            if h is None or (h[1].x-far)*i<=0: b[k]=b.get(k,0)+1
ok(not b,'gap 5 inner arm covered by the console',b)
b=[]
for s in(-1,1):              # from outside through the panes at the foot of the far A pillar and the rest of the slits
    for e in((-2.6,-.9,2.0),(-2.4,-.5,2.0),(-2.6,-1.3,2.1),(-3,0,1.9),(-2.6,.6,2.0),(-2.6,1.0,2.1)):
        for y0,y1,z0,z1 in((-1.06,-.92,1.36,1.60),(-.02,.09,1.30,2.08),(.93,1.03,1.36,1.62)):
            for y in rg(y0,y1,70):
                for z in rg(z0,z1,40):
                    p=V((s*e[0],e[1],e[2])); d=(V((s*.95,y,z))-p).normalized(); q=seen(p,d)
                    if not q or '83B4CB' not in q[0]: continue
                    q=seen(q[1]+d*.03,d)
                    if q is None or not('83B4CB' in q[0] or abs(q[1].x)<1.0 and q[1].z>.60): b.append((s,)+tuple(round(v,3) for v in(y,z)))
ok(not b,'gap 6 pillars closed, seen through the panes',len(b),b[:1],b[-1:],b[len(b)//2:len(b)//2+1])
low=min(v.z for n in T if n.startswith('Pickup_') for t in T[n] for v in t); print('   ground clearance',round(low,3))
print('RESULT','ALL OK' if not bad else f'{len(bad)} BAD'); sys.exit(bool(bad))

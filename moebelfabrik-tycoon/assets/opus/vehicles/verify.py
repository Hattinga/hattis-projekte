"""Re-import both GLBs into an empty scene and check them against manifests, limits, loads, figure and steering."""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,__file__.replace('\\','/').rsplit('/',1)[0])
from scene import *
import hashlib, re
from collections import defaultdict
from mathutils.bvhtree import BVHTree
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
LIM=dict(Pickup=(1.75,4.3,9),Van=(1.8,4.6,2.2))
for name in('Pickup','Van'):
    m=man(name); bpy.ops.wm.read_factory_settings(use_empty=True); cache.clear(); mats.clear(); p=UP/f'OP_{name}.glb'
    ok(hashlib.sha256(p.read_bytes()).hexdigest()==m['sha256'],name,'sha256')
    bpy.ops.import_scene.gltf(filepath=str(p)); bpy.context.view_layer.update(); T={}; err=0
    for o in list(bpy.data.objects):
        assert o.type=='MESH' and len(o.data.materials)==1 and re.fullmatch(r'(Pickup|Van)(LFront|RFront|LBack|RBack|Bar)?_[0-9A-F]{6}',o.name),o.name
        e=m['objects'][o.name]; T[o.name]=tris(o); vs=[o.matrix_world@v.co for v in o.data.vertices]; lo,hi=[V([f(v[i] for v in vs) for i in range(3)]) for f in(min,max)]
        err=max(err,((lo+hi)/2-V(e['center'])).length,((hi-lo)-V(e['size'])).length); assert len(o.data.polygons)==e['triangles']
    ok(set(T)==set(m['objects']),'names',len(T)); ok(err<1e-4,'bounds error',round(err,7)); ok(sum(map(len,T.values()))==m['triangles']<=9000,'triangles',m['triangles'])
    ok(all(a<=b for a,b in zip(m['bounds']['size'],LIM[name])),'size',m['bounds']['size'],'limit',LIM[name][:2 if name=='Pickup' else 3]); ok(abs(m['bounds']['min'][2])<3e-3,'ground',m['bounds']['min'][2])
    f=flicker(T); ok(not f,'coplanar',sum(f.values()),list(f)[:12])
    body={n:bvh(t) for n,t in T.items() if n.startswith(name+'_')}
    def hits(B,skip=()): 
        h={}
        for n,b in body.items():
            if n in skip: continue
            o=b.overlap(B)
            if o: c=sum((sum(T[n][i],V())/3 for i,_ in o),V())/len(o); h[n]=(len(o),*[round(x,2) for x in c])
        return h
    for w,e in m['wheels'].items():
        c=V(e['center']); tl=[t for n in T if n.startswith(w+'_') for t in T[n]]
        ok(all((V(m['objects'][n]['center'])-c).length<2e-5 for n in T if n.startswith(w+'_')) and abs(c.z-e['radius'])<1e-6,w,'centred on hub')
        ok(max(math.hypot(v.y-c.y,v.z-c.z) for t in tl for v in t)<=e['radius']+1e-3,w,'radius'); h={}
        for a in((-32,-16,0,16,32) if 'Front' in w else (0,)):
            for dz in(0,.03): h.update(hits(bvh([[v+V((0,0,dz)) for v in t] for t in tl],M.Translation(c)@M.Rotation(math.radians(a),4,'Z')@M.Translation(-c)),))
        ok(not {k:v for k,v in h.items()},w,'free, steer 32 deg, bump 3 cm',h)
    bar=[t for n in T if n.startswith(name+'Bar_') for t in T[n]]; st=m['steering']; c=V(st['pivot']); fig=[t for q,d,_ in boxes(m['seat']['point']) for t in cube(q,d)]
    h={}; [h.update({a:hits(bvh(bar,M.Translation(c)@M.Rotation(math.radians(a),4,V(st['axis']))@M.Translation(-c)))}) for a in(-110,-55,0,55,110)]
    print('   steering wheel touches (column expected)',{a:v for a,v in h.items() if v})
    torso=[t for q,d,k in boxes(m['seat']['point'])[:2] for t in cube(q,d)]; hh=hits(bvh(torso)); ok(not [1 for v in hh.values() if v[3]>m['seat']['point'][2]+.02],'torso and head free',hh)
    print('   whole block figure touches',hits(bvh(fig)))
    roof=max(b.ray_cast(V(m['seat']['point'])+V((0,0,.3)),V((0,0,1)))[3] or 0 for n,b in body.items())+.3; ok(roof>=1.0,'headroom above seat',round(roof,3))
    floor=body[name+'_1D2126']
    for kind,L in(('Small',m['slots']),('Stool',m['slots']),('Carton',m['slots']),('Large',m['pairs']),('Chair',m['slots'])):
        G=[]; deep=0; H={}
        for e in L:
            X=spot(e)
            if kind=='Chair': tl=cube((0,0,.475),(.42,.42,.95),X)
            else:
                r=goods(kind,X); bpy.context.view_layer.update(); tl=[t for o in r for t in tris(o)]; [bpy.data.objects.remove(o) for o in r]
            tl=[[v+V((0,0,.002)) for v in t] for t in tl]; G.append(bvh(tl)); H.update(hits(G[-1]))
        n=sum(bool(G[i].overlap(G[j])) for i in range(len(G)) for j in range(i)); ok(not H and not n,kind,'x',len(L),'free of body and each other',H,n)
    for i,e in enumerate(m['pairs']): 
        a,b=[V(m['slots'][q-1]['point']) for q in e['slots']]; assert ((a+b)/2-V(e['point'])).length<1e-3
    tops={round((body[name+'_B1BFC5'].ray_cast(V(e['point'])+V((dx,0,.3)),V((0,0,-1)))[0] or V()).z,3) for e in m['slots'] for dx in(-.16,-.08,0,.08,.16)}
    print('   slot height',m['slots'][0]['point'][2],'slat tops hit',sorted(tops))
    for q in m['collision']: print('   collision',q['name'],q['center'],q['size'])
print('RESULT','ALL OK' if not bad else f'{len(bad)} BAD'); sys.exit(bool(bad))

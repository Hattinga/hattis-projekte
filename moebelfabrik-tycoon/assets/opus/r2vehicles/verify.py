"""Re-import OP_TruckBig, OP_Lift, OP_Goods5 and check them against the manifests. Helpers as in ../truck/verify.py.  bash run.sh verify.py"""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
ME=Path(__file__).resolve().parent; sys.path[:0]=[str(ME),str(ME.parent/'vehicles')]
from render import *            # goods table, width(), FIT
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
def load(asset,m,pat):
    bpy.ops.wm.read_factory_settings(use_empty=True); cache.clear(); mats.clear(); p=UP/f'{asset}.glb'; ok(hashlib.sha256(p.read_bytes()).hexdigest()==m['sha256'],asset,'sha256')
    bpy.ops.import_scene.gltf(filepath=str(p)); bpy.context.view_layer.update(); T={}; err=0; cnt=True
    for o in list(bpy.data.objects):
        assert o.type=='MESH' and len(o.data.materials)==1 and re.fullmatch(pat,o.name),o.name
        e=m['objects'][o.name]; T[o.name]=tris(o); vs=[o.matrix_world@v.co for v in o.data.vertices]; lo,hi=[V([f(v[i] for v in vs) for i in range(3)]) for f in(min,max)]
        err=max(err,((lo+hi)/2-V(e['center'])).length,((hi-lo)-V(e['size'])).length); cnt&=len(o.data.polygons)==e['triangles']
    ok(set(T)==set(m['objects']),'names',len(T)); ok(err<2e-4 and cnt,'bounds error',round(err,6)); ok(sum(map(len,T.values()))==m['triangles'],'triangles',m['triangles']); f=flicker(T); ok(not f,'coplanar',sum(f.values()),sorted({(a[0],a[1],a[4],a[3]) for a in f})); return T
def hits(B,S,T):
    h={}
    for n,b in S.items():
        o=b.overlap(B)
        if o: c=sum((sum(T[n][i],V())/3 for i,_ in o),V())/len(o); h[n]=(len(o),*[round(x,2) for x in c])
    return h
def tree(T,p): return {n:bvh(t) for n,t in T.items() if n.startswith(p)}
def wheels(m,T,body,front,steer):
    for w,e in m['wheels'].items():
        c=V(e['center']); tl=[t for n in T if n.startswith(w+'_') for t in T[n]]; ns=[n for n in T if n.startswith(w+'_')]; h={}
        ok(ns and all((V(m['objects'][n]['center'])-c).length<2e-5 for n in ns) and abs(c.z-e['radius'])<1e-6,w,'centred on hub')
        for a in(range(-steer,steer+1,steer//4) if front in w else (0,)):
            for dz in(0,.015,.03): h.update(hits(bvh([[v+V((0,0,dz)) for v in t] for t in tl],M.Translation(c)@M.Rotation(math.radians(a),4,'Z')@M.Translation(-c)),body,T))
        ok(not h,w,'free, steer',steer if front in w else 0,'deg, bump 3 cm',h)
def ware(k,X,s=1):
    r=goods(k,X@M.Scale(s,4)); bpy.context.view_layer.update(); tl=[t for o in r for t in tris(o)]; [bpy.data.objects.remove(o) for o in r]; return tl
# goods
g=rd(ME/'manifest-goods5.json'); T=load('OP_Goods5',g,r'(ClosetKit|ClosetSanded|Closet|ClosetPaint|ClosetCarton)_[0-9A-F]{6}')
def cell(k): o=V(g['cells'][k]['origin']); return [v-o for n,t in T.items() if n.rsplit('_',1)[0]==k for q in t for v in q]
A,C=cell('Closet'),cell('ClosetCarton'); ok(max(v.z for v in A)<=max(v.z for v in C)-.003 and max(abs(v[i]) for v in A for i in(0,1))<max(abs(v.x) for v in C)-.002,'wardrobe fits into carton')
ok(all(c['size'][0]<.8-.2 and c['size'][1]<.8-.2 and c['size'][2]<.7-.08 for c in g['cells'].values()),'goods tunnel 0.8 x 0.7',{k:c['size'] for k,c in g['cells'].items()})
ok(all(max(c['size'][:2])<=.4395 and c['size'][2]*FIT/max(c['size'][:2])<=.43 for k,c in g['cells'].items() if 'Kit' not in k and 'Sanded' not in k),'scaled height below layer .43',{k:round(c['size'][2]*FIT/max(c['size'][:2]),3) for k,c in g['cells'].items()})
# lift alone
lm=rd(ME/'manifest-lift.json'); L=load('OP_Lift',lm,r'Lift(Fork|WheelLFront|WheelRFront|WheelLBack|WheelRBack)?_[0-9A-F]{6}'); ok(lm['triangles']<=6000 and abs(lm['bounds']['min'][2])<3e-3,'limits',lm['bounds']['size'])
body=tree(L,'Lift_'); wheels(lm,L,body,'Back',28); fk=lm['fork']; fork=[t for n in L if n.startswith('LiftFork_') for t in L[n]]; LW=tree(L,'LiftWheel')
h={}
for i in range(43):
    B=bvh(fork,M.Translation((0,0,i*.05))); h.update(hits(B,body|LW,L))
ok(not h,'fork free of mast and wheels over 0..2.1 m',h)
SL=V(lm['anchors']['seat']['point']); hh=hits(bvh([t for q,d,_ in boxes(SL) for t in cube(q,d)]),body,L); print('   figure on lift touches (seat, wheel, floor expected)',hh)
up=min([b.ray_cast(SL+V((x,y,.3)),V((0,0,1)))[3] or 9 for b in body.values() for x in(-.1,0,.1) for y in(-.1,0,.1)])+.3; ok(up>=1.0,'headroom on lift',round(up,3))
LT=[t for n in L for t in L[n] if not n.startswith('LiftFork_')]
# truck
m=rd(ME/'manifest-truckbig.json'); T=load('OP_TruckBig',m,r'Truck(LFront|RFront|LBack|RBack|Bar|Pallet[123])?_[0-9A-F]{6}'); s=m['bounds']['size']
ok(m['triangles']<=14000 and s[1]<=9.6 and s[0]<=2.55 and s[2]<=3.2,'limits',s); ok(abs(m['bounds']['min'][2])<3e-3,'ground'); ok(max(o['triangles'] for o in m['objects'].values())<10000,'mesh size')
body=tree(T,'Truck_'); pal=tree(T,'TruckPallet'); wheels(m,T,body,'Front',32)
bar=[t for n in T if n.startswith('TruckBar_') for t in T[n]]; st=m['steering']; c=V(st['pivot'])
print('   steering wheel touches (column expected)',{a:h for a in(-110,-55,0,55,110) if (h:=hits(bvh(bar,M.Translation(c)@M.Rotation(math.radians(a),4,V(st['axis']))@M.Translation(-c)),body,T))})
S=V(m['seat']['point']); hh=hits(bvh([t for q,d,_ in boxes(S)[:2] for t in cube(q,d)]),body,T); ok(not [1 for v in hh.values() if v[3]>S.z+.02],'torso and head free',hh)
print('   whole block figure touches',hits(bvh([t for q,d,_ in boxes(S) for t in cube(q,d)]),body,T))
up=min(b.ray_cast(S+V((0,0,.3)),V((0,0,1)))[3] or 9 for b in body.values())+.3; ok(up>=1.0,'headroom above seat',round(up,3))
ok(not hits(bvh([t for n in pal for t in T[n]]),body,T),'pallets free of bed')
ok(len(m['slots'])==72 and len(m['pairs'])==36 and [p['pallet'] for p in m['pairs']]==[1]*12+[2]*12+[3]*12 and [p['center'][1] for p in m['pallets']]==sorted(p['center'][1] for p in m['pallets']),'72 slots, 36 pairs, pallet 1 in front')
for i,e in enumerate(m['pairs']): a,b=[V(m['slots'][q-1]['point']) for q in e['slots']]; assert ((a+b)/2-V(e['point'])).length<1e-3 and abs((a-b).length-.30)<1e-6 and e['slots']==[2*i+1,2*i+2]
sup=body|pal; blocks={}
for kind in('Stool','Carton','StoolPaint','Chair','ChairCarton','Table','TableCarton','Closet','ClosetPaint','ClosetCarton','Large','ChairKit','TableKit','TableSanded','ClosetKit','ClosetSanded'):
    fl=kind=='Large' or 'Kit' in kind or 'Sanded' in kind; Q=m['pairs'] if fl else m['slots']; G=[]; H={}; sc=1 if fl else min(1,FIT/width(kind)); tall=0
    for e in Q:
        tl=ware(kind,spot(e),sc); G.append(bvh(tl)); H.update(hits(G[-1],sup,T)); tall=max(tall,max(v.z for t in tl for v in t))
        if kind=='TableCarton': blocks.setdefault((m['slots'].index(e))//24,[]).extend(tl)
    n=0 if kind=='Chair' else sum(bool(G[i].overlap(G[j])) for i in range(len(G)) for j in range(i)); ok(not H and not n,kind,'x',len(Q),'scale',round(sc,3),'top',round(tall,3),'free of body, pallet and each other' if kind!='Chair' else 'free of body and pallet, layers see below',H,n)
tl=[bvh([[v+V((0,0,.045*l)) for v in t] for t in ware('Chair',spot(m['slots'][l*8]),FIT/width('Chair'))]) for l in(0,1,2)]; ok(not tl[0].overlap(tl[1]) and not tl[1].overlap(tl[2]),'raw chairs with layers of .475')
for e in m['slots'][:8]:
    p=V(e['point']); k=[(dx,dy) for dx in(-.13,-.045,.045,.13) for dy in(-.13,-.045,.045,.13) if any(b.ray_cast(p+V((dx,dy,.001)),V((0,0,-1)),.007)[0] is not None for b in sup.values())]
    ok({(x>0,y>0) for x,y in k}=={(a,b) for a in(True,False) for b in(True,False)},'slot',e['point'],'supported',len(k),'/16')
# lift drives up from either side, forks run into every pallet, then lift it out
LY=fk['load'][1]; ALL=body|tree(T,'TruckL')|tree(T,'TruckR')
for side in(1,-1):
    for p in m['pallets']:
        cy=p['center'][1]; base=p['center'][2]; R=lambda off:M.Translation((side*(-LY+off),cy,0))@M.Rotation(math.radians(-90*side),4,'Z'); H={}; other={n:b for n,b in pal.items()}
        for off in(1.5,1.2,.9,.6,.3,.1,0): H.update(hits(bvh(LT,R(off)),ALL|other,T)); H.update(hits(bvh(fork,R(off)@M.Translation((0,0,base))),ALL|other,T))
        ok(not H,'fork runs into',p['group'],'side',side,'gap to truck',round(-LY-.88-m['lift']['side'],3),H)
        i=int(p['group'][-1])-1; load_=[t for n in pal if n.startswith(p['group']) for t in T[n]]+blocks[i]; rest={n:b for n,b in pal.items() if not n.startswith(p['group'])}|{'load':bvh([t for j in blocks if j!=i for t in blocks[j]])}; TT=T|{'load':[t for j in blocks if j!=i for t in blocks[j]]}; H={}
        for off,dz in((0,.005),(0,.05),(0,.10),(.2,.10),(.4,.10),(.7,.10),(1.0,.10),(1.4,.10)): B=bvh(load_,M.Translation((side*off,0,dz))); H.update(hits(B,ALL|rest,TT)); H.update({'lift '+k:v for k,v in hits(B,{'x':bvh(LT+[[v+V((0,0,base+fk['contact']['long']-fk['top']+dz-.001)) for v in t] for t in fork],R(off))},{'x':LT+fork}).items()})
        ok(not H,'loaded',p['group'],'leaves at side',side,H)
# short side of the pallet, on the ground
g4=rd(ME.parent/'truck/manifest-goods4.json')
for yaw,need in((0,LY),(90,LY-.0)):
    X=M.Translation((0,LY,0))@M.Rotation(math.radians(yaw),4,'Z'); P=bvh(ware('Pallet',X)); n=[len(bvh(fork,M.Translation((0,-(-o),0))).overlap(P)) for o in(1.4,1.0,.6,.2,0)]; w=[len(P.overlap(bvh(LT)))]
    ok(not any(n),'pallet on the ground, yaw',yaw,'entered freely',n) 
print('RESULT','ALL OK' if not bad else f'{len(bad)} BAD'); sys.exit(bool(bad))

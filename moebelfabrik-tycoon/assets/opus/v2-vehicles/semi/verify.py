"""Re-imports both GLBs and checks them against the manifests: bounds, flicker, wheel travel, figures, load, lift, bend. bash run.sh verify.py"""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render import *
import hashlib, re
from collections import defaultdict
from mathutils.bvhtree import BVHTree
bad=[]
def ok(c,*t):
    print('OK ' if c else 'BAD',*t)
    if not c: bad.append(t)
def tris(o):
    o.data.calc_loop_triangles(); return [[o.matrix_world@o.data.vertices[i].co for i in p.vertices] for p in o.data.loop_triangles]
def bvh(tl,X=I): vs=[X@v for t in tl for v in t]; return BVHTree.FromPolygons(vs,[(3*i,3*i+1,3*i+2) for i in range(len(tl))])
def cube(c,d):
    q=[V([c[i]+d[i]*s[i]/2 for i in range(3)]) for s in((x,y,z) for x in(-1,1) for y in(-1,1) for z in(-1,1))]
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
def load(f,m,pat):
    ok(hashlib.sha256((ME/f'{f}.glb').read_bytes()).hexdigest()==m['sha256'],f,'sha256'); before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(ME/f'{f}.glb')); bpy.context.view_layer.update(); T={}; err=0; cnt=True
    for o in set(bpy.data.objects)-before:
        assert o.type=='MESH' and len(o.data.materials)==1 and re.fullmatch(pat,o.name),o.name
        e=m['objects'][o.name]; T[o.name]=tris(o); vs=[o.matrix_world@v.co for v in o.data.vertices]; lo,hi=[V([q(v[i] for v in vs) for i in range(3)]) for q in(min,max)]
        err=max(err,((lo+hi)/2-V(e['center'])).length,((hi-lo)-V(e['size'])).length); cnt&=len(T[o.name])==e['triangles']
    ok(set(T)==set(m['objects']),'names',len(T)); ok(err<2e-4 and cnt,'bounds error',round(err,6)); ok(sum(map(len,T.values()))==m['triangles'],'triangles',m['triangles']); ok(max(map(len,T.values()))<10000,'mesh size')
    h=flicker(T); ok(not h,'coplanar',sum(h.values()),sorted({(a[0],a[1],*a[2:]) for a in h})[:14]); ok(abs(m['bounds']['min'][2])<3e-3,'ground',m['bounds']); ok(len(m['hulls'])<=7 and min(h[2]-h[5]/2 for h in m['hulls'])>=.25,'hulls'); return T
def hits(B,S,T):
    h={}
    for n,b in S.items():
        o=b.overlap(B)
        if o: c=sum((sum(T[n][i],V())/3 for i,_ in o),V())/len(o); h[n]=(len(o),*[round(x,2) for x in c])
    return h
tree=lambda T,p:{n:bvh(t) for n,t in T.items() if n.startswith(p)}
LOCK,INSET,TRAVEL,REARUP,BEND,PITCH=37,.05,.09,.11,72,8       # degrees, metres, degrees: what has to stay free
def noaxle(m,T,p):
    "body without the axles, which end inside of the wheels"
    C=[V(e['center']) for e in m['wheels'].values()]; ax=lambda v: any(abs(v.x)<abs(c.x) and math.hypot(v.y-c.y,v.z-c.z)<.178 for c in C)
    return {n:[t for t in tl if not all(ax(v) for v in t)] for n,tl in T.items() if n.startswith(p)}
def turned(c,a,dz): p=c-V((math.copysign(INSET,c.x),0,0)); return M.Translation((0,0,dz))@M.Translation(p)@M.Rotation(math.radians(a),4,'Z')@M.Translation(-p)
def wheels(m,T,pre,tractor):
    N=noaxle(m,T,pre); body={n:bvh(t) for n,t in N.items() if t}; free={}
    for w,e in m['wheels'].items():
        c=V(e['center']); ns=[n for n in T if n.startswith(w+'_')]; tl=[t for n in ns for t in T[n]]; h={}
        ok(ns and all((V(m['objects'][n]['center'])-c).length<2e-5 for n in ns) and abs(c.z-e['radius'])<1e-6,w,'centred on hub')
        L=sorted({s*a for a in(0,6,12,18,24,30,34,LOCK) for s in(1,-1)}) if 'Front' in w else [0]
        up=TRAVEL if 'Front' in w else REARUP
        for a in L:
            for dz in((0,.03,.06,up) if tractor else (0,)): h.update({(k,a,dz):v for k,v in hits(bvh(tl,turned(c,a,dz)),body,N).items()})
        ok(not h,w,'free, steer',max(L),'bump cm',round(up*100) if tractor else 0,dict(list(h.items())[:6]))
        if tractor: free[w]=next((mm-2 for mm in range(0,152,2) if any(hits(bvh(tl,turned(c,a,mm/1000)),body,N) for a in L)),150)
    if tractor: print('   free travel in mm over the whole lock',free)
bpy.ops.wm.read_factory_settings(use_empty=True)
A=load('tractor',MT,r'Semi(LFront|RFront|LBack|RBack|Bar)?_[0-9A-F]{6}'); B=load('trailer',ML,r'Trailer((L|R)Back2?|SideL|SideR|Pallet[123])?_[0-9A-F]{6}')
ok(len(A)+len(B)<=45 and MT['triangles']+ML['triangles']<=24000,'together',len(A)+len(B),'meshes',MT['triangles']+ML['triangles'],'triangles')
s,q=MT['bounds']['size'],ML['bounds']['size']; ok(s[0]<=2.65 and s[1]<=4.92 and s[2]<=3.3 and q[0]<=2.401 and 7.8<=q[1]<=8.2 and q[2]<=3.3,'sizes',s,q)
ab,bb=tree(A,'Semi_'),tree(B,'Trailer_'); wheels(MT,A,'Semi_',True); wheels(ML,B,'Trailer_',False)
# looks: arches, steps, roof lamps, thin layers. first: mesh and direction of the first surface on a ray
def first(tr,o,d,far=9):
    b=None
    for n,t in tr.items():
        h=t.ray_cast(V(o),V(d),far)
        if h[0] is not None and (b is None or h[3]<b[2]): b=(n,h[1].dot(V(d)),h[3])
    return b
h=[]
for s in(-1,1):
    for x in(1.09,1.10,1.11,1.12,1.13,1.14):
        for q in range(8,173,2):
            f=first(ab,(s*x,-MT['axle'],.48),(0,math.cos(math.radians(q)),math.sin(math.radians(q))),.8)
            if f and '3855FA' in f[0]: h.append((s*x,q))
ok(not h,'no paint inside of the front arches',h[:6])
h=[]; n_=0                                                              # seen from the side and from behind no back face comes first
for s in(-1,1):
    for z in(.405,.417,.43,.665,.677,.69,.925,.937,.95):
        for o,d in[((s*1.4,-2.45+i*.004,z),(-s,0,0)) for i in range(67)]+[((s*(1.0+i*.004),-2.1,z),(0,-1,0)) for i in range(46)]:
            b=ab['Semi_B1BFC5'].ray_cast(V(o),V(d),.42)
            if b[0] is not None:
                n_+=1
                if b[1].dot(V(d))>=0: h.append(tuple(round(q,3) for q in b[0]))
ok(n_>1000 and not h,'steps closed, rays',n_,h[:4])
h=[(e.x,round(x,2)) for e in(V((.55,-1.66,2.45)),V((0,-1.9,2.6)),V((-.55,-1.66,2.45))) for i in range(-80,81,2) for x in[i/100] for z in(2.84,2.86,2.88,2.90) for f in[first(ab,e,(V((x,-2.45,z))-e).normalized())] if f and 'FCB739' in f[0]]
ok(not h,'roof lamps not visible inside',h[:6])
D=ML['pallets'][0]['center'][2]; m_=max(v.z for t in B['Trailer_FCB739'] for v in t if abs(v.x)<.5 and v.z<1.25); ok(D+.006<=m_<=D+.010,'pallet marks above the floor mm',round((m_-D)*1000,1))
def down(n,x,y): r=B_[n].ray_cast(V((x,y,.9)),V((0,0,1)),.4); return r[0].z if r[0] is not None else 9
B_={n:bvh(B[n]) for n in('Trailer_1D2126','Trailer_CDB78E')}; g_=min(down('Trailer_CDB78E',x,y)-down('Trailer_1D2126',x,y) for x in(-.9,-.6,.35,.9) for y in(-3.8,-3.4,-2.6,-1.7)); ok(g_>=.006,'planks above the floor sheet mm',round(g_*1000,1))
# figures and steering wheel
S,Q=[V(MT[k]['point']) for k in('seat','mate')]
for n,p in(('driver',S),('mate',Q)):
    hh=hits(bvh([t for c,d,_ in boxes(p)[:2] for t in cube(c,d)]),ab,A); ok(not [1 for v in hh.values() if v[3]>p.z+.02],n,'torso and head free',hh); hh=hits(bvh([t for c,d,_ in boxes(p) for t in cube(c,d)]),{k:b for k,b in ab.items() if '3855FA' in k or '83B4CB' in k},A); ok(not hh,n,'inside paint and glass',hh)
    up=min(b.ray_cast(p+V((0,0,.3)),V((0,0,1)))[3] or 9 for b in ab.values())+.3; ok(up>=1,'headroom',round(up,2))
st=MT['steering']; c=V(st['pivot']); bar=[t for n in A if n.startswith('SemiBar') for t in A[n]]; print('   wheel rim touches (column expected)',{a:h for a in(-110,-55,0,55,110) if (h:=hits(bvh(bar,M.Translation(c)@M.Rotation(math.radians(a),4,V(st['axis']))@M.Translation(-c)),ab,A))})
# bend, front wheels straight and turned, body roll-free
AB,BB=tree(A,'Semi'),tree(B,'Trailer'); h={}
for a in[x for x in range(-90,91,5)]:
    X=coupled(a)
    for n,t in B.items(): h.update({(n,k,a):v for k,v in hits(bvh(t,X),AB,A).items()})
ok(not h,'bend 0 to 90 degrees both ways, every 5 degrees',dict(list(h.items())[:6]))
# pitch of the coupling at every bend, both ways
def pitched(a,p): k=V(MT['kingpin']['point']); return M.Translation(k)@M.Rotation(math.radians(a),4,'Z')@M.Rotation(math.radians(p),4,'X')@M.Translation(-V(ML['kingpin']['point']))
rig_={n:t for n,t in B.items() if not n.startswith('TrailerPallet')}; TB=[t for tl in rig_.values() for t in tl]
def nod(p): return {(n,a):v for a in range(-BEND,BEND+1,5) for n,v in hits(bvh(TB,pitched(a,p)),AB,{**A}).items()} if p else {}
def nodfree(s): return next((p-1 for p in range(1,14) if nod(s*p)),13)
h={}
for p in(-PITCH,-5,-2,2,5,PITCH): h.update({(p,*k):v for k,v in nod(p).items()})
ok(not h,'pitch',PITCH,'both ways at every bend up to',BEND,dict(list(h.items())[:8])); print('   largest free pitch in whole degrees: nose down',nodfree(1),'nose up',nodfree(-1))
h={}
for w,e in MT['wheels'].items():
    if 'Back' in w:
        tl=[t for n in A if n.startswith(w+'_') for t in A[n]]
        for a in range(-BEND,BEND+1,3):
            X=coupled(a).inverted(); h.update({(w,a,n):v for dz in(.06,REARUP) for n,v in hits(bvh(tl,X@M.Translation((0,0,dz))),BB,B).items()})
ok(not h,'rear tyres free of the trailer at bump cm',round(REARUP*100),'and bend',BEND,dict(list(h.items())[:6]))
gap=lambda a:min(d for n,t in B.items() if n.startswith(('Trailer_3','TrailerSide')) for p in[coupled(a)@v for q in t for v in q] if p.z>1.2 for d in[AB['Semi_3855FA'].find_nearest(p)[3]])
print('   smallest gap cab to box',{a:round(gap(a),3) for a in(0,45,70)}); ok(V(MT['kingpin']['point']).z==V(ML['kingpin']['point']).z,'kingpins level')
# side walls
rest={n:b for n,b in BB.items() if not n.startswith('TrailerSide')}
for e in ML['moving']:
    ok(not (z:={d:h for d in(0,15,40,70,90,95) if (h:=hits(bvh(B[e['mesh']],wing(e,d*(1 if e['angle'][1]>0 else -1))),rest,B))}),e['mesh'],'closed and swinging up',z)
    z=min(v.z for t in B[e['mesh']] for v in[wing(e,e['angle'][1])@p for p in t]); ok(z>=2.8,'open wall above',round(z,3))
for e in ML['moving']:
    s=1 if e['angle'][1]>0 else -1; h={}
    for d in(0,2,5,*range(10,166,5)):
        X=wing(e,d*s); h.update({(d,k):v for k,v in hits(bvh(B[e['mesh']],X),rest,B).items()})
        if d%15==0:
            for a in range(-45,46,15): h.update({(d,a,k):v for k,v in hits(bvh(B[e['mesh']],coupled(a)@X),AB,A).items()})
    ok(not h,e['mesh'],'0 to 165 degrees, bend up to 45, against trailer and tractor',dict(list(h.items())[:6]))
fr={n:t for n,t in B.items() if not n.startswith(('TrailerSide','TrailerPallet'))}; y0,y1=ML['lift']['opening']
def cut(tl,test): return [v for t in tl for v in t if test(v)]
w=max(abs(v.x) for t in fr.values() for v in cut(t,lambda v:v.z<2.8 and y0+.06<v.y<y1-.06)); ok(w<=1.1505,'without walls nothing beyond x',round(w,4))
low=min(h[0].z for b in bb.values() for x in(1.12,1.17) for y in(-2.4,-1.2,0,1.2,2.4) if (h:=b.ray_cast(V((x,y,1.3)),V((0,0,1))))[0]); ok(low>=2.8,'roof edge at',round(low,3))
# goods
pal=tree(B,'TrailerPallet'); ok(not hits(bvh([t for n in pal for t in B[n]]),bb,B),'pallets free of floor'); body=bb|tree(B,'TrailerSide')
old=rd(OP/'r2vehicles/manifest-truckbig.json'); mv=lambda p:[round(p[0],4),round(p[1]-1.35,4),p[2]]
ok(len(ML['slots'])==72 and len(ML['pairs'])==36 and all((V(mv(a['point']))-V(b['point'])).length<1e-3 for k in('slots','pairs') for a,b in zip(old[k],ML[k])),'72 slots, 36 pairs as on TruckBig, 1.35 m forward')
ok(all((V(mv(old['objects'][n]['center']))-V(ML['objects'][n.replace('Truck','Trailer')]['center'])).length<1e-3 for n in old['objects'] if 'Pallet' in n),'pallet meshes at the old height',min(v.z for n in pal for t in B[n] for v in t))
def ware(k,X): r=goods(k,X); bpy.context.view_layer.update(); tl=[t for o in r for t in tris(o)]; [bpy.data.objects.remove(o) for o in r]; return tl
blocks={}
for k in('Carton','Chair','ChairCarton','Table','TableCarton','Closet','ClosetCarton'):
    try: next(1 for f,m in SRC if k in rd(m)['cells'])
    except StopIteration: continue
    H={}; top=0
    for i,e in enumerate(ML['slots']):
        tl=ware(k,spot(e)); H.update(hits(bvh(tl),body|pal,B)); top=max(top,max(v.z for t in tl for v in t))
        if k=='TableCarton': blocks.setdefault(i//24,[]).extend(tl)
    ok(not H,k,'x 72 free of body and pallets, top',round(top,3),H)
# lift at the coupled rig, from both sides, side wall gone or swung up
lm=rd(OP/'r2vehicles/manifest-lift.json'); L={}
for o in library(OP/'r2vehicles/Lift.blend',lambda n:n.startswith('Lift')): o.matrix_world=M.Translation(o.location); L[o.name.split('.')[0]]=tris(o)
fk=lm['fork']; LY=fk['load'][1]; fork=[t for n in L if n.startswith('LiftFork') for t in L[n]]; LT=[t for n in L if not n.startswith('LiftFork') for t in L[n]]
X0=coupled(0).inverted(); TR={n:[[X0@v for v in t] for t in tl] for n,tl in A.items()}; tb={n:bvh(t) for n,t in TR.items()}; TT=B|TR
for side in(1,-1):
    e=next(e for e in ML['moving'] if e['point'][0]*side>0); up_=[[wing(e,e['angle'][1])@v for v in t] for t in B[e['mesh']]]; al={n:b for n,b in BB.items() if n!=e['mesh'] and 'Pallet' not in n}|tb|{'open':bvh(up_)}; TT['open']=up_
    for i,p in enumerate(ML['pallets']):
        cy,base=p['center'][1],p['center'][2]; F=lambda off:M.Translation((side*(-LY+off),cy,0))@M.Rotation(math.radians(-90*side),4,'Z'); H={}
        for off in(1.5,1.2,.9,.6,.3,.1,0): H.update(hits(bvh(LT,F(off)),al|pal,TT)); H.update(hits(bvh(fork,F(off)@M.Translation((0,0,base))),al|pal,TT))
        ld=[t for n in pal if n.startswith(p['group']) for t in B[n]]+blocks[i]; others={n:b for n,b in pal.items() if not n.startswith(p['group'])}
        for off,dz in((0,.005),(0,.05),(0,.10),(.2,.10),(.4,.10),(.7,.10),(1.0,.10),(1.4,.10)): H.update({'load '+k:v for k,v in hits(bvh(ld,M.Translation((side*off,0,dz))),al|others,TT).items()})
        ok(not H,'lift takes',p['group'],'side',side,H)
print('RESULT','ALL OK' if not bad else f'{len(bad)} BAD'); sys.exit(bool(bad))

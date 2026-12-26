"""Re-import Lift.glb and check it against manifest.json and the old lift.  bash run.sh verify.py"""
from pathlib import Path
import sys; sys.path.insert(0,str(Path(__file__).resolve().parent))
from scene2 import *
import hashlib, re
bad=[]
from checks import *
def ok(c,*t):
    print('OK ' if c else 'BAD',*t)
    if not c: bad.append(t)
def hits(B,S,T):
    h={}
    for n,b in S.items():
        o=b.overlap(B)
        if o: c=sum((sum(T[n][i],V())/3 for i,_ in o),V())/len(o); h[n]=(len(o),*[round(x,3) for x in c])
    return h
bpy.ops.wm.read_factory_settings(use_empty=True); I=M.Identity(4)
m=MAN; O=load(m,ME/'Lift.glb'); T={o.name:tris(o) for o in O}; err=0
ok(hashlib.sha256((ME/'Lift.glb').read_bytes()).hexdigest()==m['sha256'],'sha256')
ok(set(T)==set(m['objects']) and all(re.fullmatch(r'Lift(Fork|Mast|Bar|Wheel[LR](Front|Back))?_[0-9A-F]{6}',n) for n in T),'names',len(T)); ok(all(len(o.data.materials)==1 for o in O),'one material each')
for n,t in T.items():
    e=m['objects'][n]; lo,hi=[V([f(v[i] for q in t for v in q) for i in range(3)]) for f in(min,max)]; err=max(err,((lo+hi)/2-V(e['center'])).length,((hi-lo)-V(e['size'])).length); assert len(t)==e['triangles']
ok(err<2e-4,'bounds error',round(err,6)); n=sum(map(len,T.values())); ok(n==m['triangles']<=11000 and len(T)<=28,'triangles',n,'meshes',len(T))
ok(all(abs(a-b)<1e-3 for k in('min','max') for a,b in zip(m['bounds'][k],OLD['bounds'][k])),'same outer size',m['bounds'])
ok(all(m[k]==OLD[k] for k in('wheels','anchors','mast','collision')) and m['fork']=={**OLD['fork'],'travel':[0,2.4]} and m['innerMast']['travel']==[0,1.2],'connection data equal to the old manifest, fork travel 2.4')
G=lambda p:[t for n in T if n.startswith(p) for t in T[n]]; tree=lambda p:{n:bvh(t) for n,t in T.items() if n.startswith(p)}
body,wh=tree('Lift_')|tree('LiftBar_'),tree('LiftWheel'); fork,inner=G('LiftFork_'),G('LiftMast_')
fb=[V([f(v[i] for t in T['LiftFork_263045'] for v in t) for i in range(3)]) for f in(min,max)]; fk=m['fork']
ok(abs(fb[0].y-fk['tip'])<1e-4 and abs(fb[0].z-fk['bottom'])<1e-4 and abs(fb[1].x-fk['x']-fk['width']/2)<1e-4 and abs(max(v.z for t in T['LiftFork_263045'] for v in t if v.y<fk['heel']-.1)-fk['top'])<1e-4 and min(v.y for n in T if n.startswith('LiftFork_') and '263045' not in n for t in T[n] for v in t)>fk['heel'],'fork blades exact, nothing else in front of the heel')
for w,e in m['wheels'].items():
    c=V(e['center']); ns=[n for n in T if n.startswith(w+'_')]; tl=[t for n in ns for t in T[n]]; h={}; s=35 if 'Back' in w else 0
    ok(all((V(m['objects'][n]['center'])-c).length<2e-5 for n in ns),w,'centred'); R=max(math.hypot(v.y-c.y,v.z-c.z) for t in tl for v in t); W=max(abs(v.x-c.x) for t in tl for v in t)*2; ok(abs(R-e['radius'])<2e-3 and abs(W-e['width'])<5e-3,'  radius',round(R,4),'width',round(W,4))
    for a in sorted({-s,-s//2,0,s//2,s}):
        for dz in(0,.025,.05): h.update(hits(bvh([[v+V((0,0,dz)) for v in t] for t in tl],M.Translation(c)@M.Rotation(math.radians(a),4,'Z')@M.Translation(-c)),{**body,**tree('LiftMast_')},T))
    ok(not h,'  free, steer',s,'bump 5 cm',h)
    if s:             # air between tyre and body, both ways, because a near miss has no overlap
        near=[]; X0=M.Translation(c); bt={**body}; bv=[v for n in bt for t in T[n] for v in t if (v-c).length<.45]+[t[0].lerp(t[1],i/6).lerp(t[2],j/6) for n in bt for t in T[n] if min((v-c).length for v in t)<.5 for i in range(7) for j in range(7)]
        for a in(-35,35):
            for dz in(0,.05):
                X=M.Translation((0,0,dz))@X0@M.Rotation(math.radians(a),4,'Z')@X0.inverted(); wb=bvh(tl,X)
                g=min([(b.find_nearest(X@v)[3],n,X@v) for n,b in bt.items() for t in tl for v in t]+[(wb.find_nearest(v)[3],'body',v) for v in bv],key=lambda q:q[0]); near.append((round(g[0]*1e3),a,dz,g[1],[round(x,3) for x in g[2]]))
        ok(min(near)[0]>=18,'  air in mm at 35 degrees',near)
for name,ratio in(('inner mast at half lift',.5),):
    h={}; g={}; still=[t for t in inner if not all(math.hypot(abs(v.x)-.215,v.y+.738)<.018 for v in t)]     # rods slide inside their barrels
    for i in range(49):
        z=i*.05; X=M.Translation((0,0,z*ratio)); F=bvh(fork,M.Translation((0,0,z))); N=bvh(inner,X); h.update(hits(F,body|wh,T)); g.update(hits(bvh(still,X),body|wh,T)); r=F.overlap(N)
        if r: h['fork/inner %.2f'%z]=(len(r),*[round(x,3) for x in sum((sum(fork[a],V())/3 for a,_ in r),V())/len(r)+V((0,0,z))])
    ok(not h,'fork free 0..2.4 m,',name,h); ok(not g,'  inner mast free of body',g)
rod=[v.z for t in T['LiftMast_B1BFC5'] for v in t if math.hypot(abs(v.x)-.215,v.y+.738)<.018]; ok(min(rod)+1.2<2.35,'rod still in its barrel at 2.4 m',round(min(rod)+1.2,3))
ch=[v for t in T['LiftMast_1D2126'] for v in t if abs(abs(v.x)-.136)<.016 and v.z<1]; G_=bvh(T['LiftMast_343A41']); lowest=[v for v in ch if v.z<min(q.z for q in ch)+1e-3]
ok(len(lowest)>=8 and all(any(G_.ray_cast(v,V(d))[0] and G_.ray_cast(v,V(d))[1].dot(V(d))>0 for d in((0,0,-1),(0,0,1))) for v in lowest),'chain ends inside their block, block and chain move together')
top=lambda q:max(v.z for t in q for v in t); ok(abs(top(inner)-2.62)<1e-4,'height at lift 0',round(top(inner),4),'at 2.4 m',round(top(inner)+1.2,3))
for z in(0,.12,.3,1.2,2.4):
    f=flicker({n:[[v+V((0,0,z if n.startswith('LiftFork_') else z/2 if n.startswith('LiftMast_') else 0)) for v in t] for t in q] for n,q in T.items()}); ok(not f,'coplanar at lift',z,sum(f.values()),sorted((k,c) for k,c in f.items())[:12])
S=V(m['anchors']['seat']['point']); B=boxes(S); hb=lambda q:hits(bvh([t for c,d,_ in q for t in cube(c,d)]),body,T)
print('   figure touches (seat, wheel, floor expected)',hb(B)); ok(not hb([B[1]]),'head free'); print('   arms',hb(B[4:6]+B[8:]),'torso',hb(B[:1]))
up=min([b.ray_cast(S+V((x,y,.3)),V((0,0,1)))[3] or 9 for b in body.values() for x in(-.1,0,.1) for y in(-.1,0,.1)])+.3; ok(up>=1.0,'headroom',round(up,3))
st=m['steering']; q=V(st['pivot']); bb=G('LiftBar_'); print('   steering wheel on column',{a:hits(bvh(bb,M.Translation(q)@M.Rotation(math.radians(a),4,V(st['axis']))@M.Translation(-q)),tree('Lift_'),T) for a in(0,60)})
for p in(m['anchors']['hands'][k] for k in 'LR'): ok(min(b.find_nearest(V(p))[3] for b in tree('LiftBar_').values())<.02,'hand on rim',p)
for p in m['anchors']['feet'].values(): ok(abs((min((b.ray_cast(V(p)+V((0,0,.1)),V((0,0,-1)))[3] or 9) for b in body.values())-.1))<.02,'foot on floor',p)
LY=fk['load'][1]; rest=bvh([t for n in T if not n.startswith('LiftFork_') for t in T[n]])
for yaw,c in((0,'long'),(90,'short')):
    P=[t for o in pallet(M.Translation((0,LY,0))@M.Rotation(math.radians(yaw),4,'Z')) for t in tris(o)]; [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if 'Pallet' in o.name]
    B=bvh(P); n=[len(bvh(fork,M.Translation((0,o,0))).overlap(B)) for o in(1.4,1,.6,.2,0)]; ok(not any(n),'pallet yaw',yaw,'entered freely',n)
    d=fk['contact'][c]-fk['top']; a,b=[len(bvh(fork,M.Translation((0,0,d+e))).overlap(B)) for e in(-.004,.004)]; ok(not a and b,'  touches at lift',round(d,3),a,b)
    for z in(.3,1.2,2.4):
        Q=bvh(P,M.Translation((0,0,z-d+.001))); r=[len(Q.overlap(bvh(fork,M.Translation((0,0,z))))),len(Q.overlap(bvh(inner,M.Translation((0,0,z/2))))),len(Q.overlap(bvh(G('Lift_'))))]; ok(not any(r),'  carried at',z,r)
print('RESULT','ALL OK' if not bad else f'{len(bad)} BAD'); sys.exit(bool(bad))

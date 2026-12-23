"""Automatic checks: GLB round trip, flicker, bounds, free driving area, 1.8 m walking routes."""
import bpy, json, hashlib, sys
from pathlib import Path
from math import *
from collections import defaultdict, deque
from mathutils import Vector as V, Matrix
root=Path(__file__).parent; sys.path.insert(0,str(root)); sys.dont_write_bytecode=True
from mesh import clip, area, ccw
bad=0
def ok(c,*t):
    global bad; bad+=not c; print('PASS' if c else 'FAIL',*t)
for kind in('Market','Dealer'):
    s=1 if kind=='Market' else -1; M=json.loads((root/f'manifest-{kind}.json').read_text()); path=Path.home()/f'RobloxUploads/OP_{kind}.glb'
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(path)); bpy.context.view_layer.update()
    ok(hashlib.sha256(path.read_bytes()).hexdigest()==M['sha256'],kind,'sha256'); obs={o.name:o for o in bpy.data.objects if o.type=='MESH'}; e=0
    ok(set(obs)==set(M['objects']) and len(bpy.data.objects)==len(obs),kind,len(obs),'Namen')
    planes=defaultdict(list); lo=[9e9]*3; hi=[-9e9]*3; tri=0
    for n,o in obs.items():
        r=M['objects'][n]; e=max(e,(o.location-V(r['center'])).length,(o.dimensions-V(r['size'])).length); o.data.calc_loop_triangles(); t=len(o.data.loop_triangles); tri+=t; ok(t==r['triangles'] and len(o.data.materials)==1,n,t) if t!=r['triangles'] or len(o.data.materials)!=1 else None
        ps=[o.location+v.co for v in o.data.vertices]
        for i in range(3): lo[i]=min(lo[i],min(p[i] for p in ps)); hi[i]=max(hi[i],max(p[i] for p in ps))
        for q in o.data.loop_triangles:
            a,b,c=(ps[i] for i in q.vertices); N=(b-a).cross(c-a)
            if N.length<2e-4: continue
            N.normalize(); d=N.dot(a); planes[tuple(round(v,2) for v in N)].append((d,(a,b,c),n))
    ok(e<.0005,kind,f'Abweichung {e*1000:.3f} mm, {tri} Dreiecke'); ok(abs(lo[0])<=50.05 and hi[0]<=50.05 and lo[1]>=-45.01 and hi[1]<=45.01 and lo[2]>-.002,kind,'Grenzen',[round(v,2) for v in lo+hi])
    hits=defaultdict(float)
    for N,L in planes.items():
        L.sort(key=lambda t:t[0]); n=V(N); u=n.orthogonal().normalized(); w=n.cross(u); P=[]
        for d,t,name in L: p=[(q.dot(u),q.dot(w)) for q in t]; P.append((d,p,name,min(a for a,b in p),max(a for a,b in p),min(b for a,b in p),max(b for a,b in p),t))
        for i,A in enumerate(P):
            for B in P[i+1:]:
                if B[0]-A[0]>.003: break
                if A[2]==B[2] or A[4]<=B[3] or B[4]<=A[3] or A[6]<=B[5] or B[6]<=A[5]: continue
                k=clip(ccw(A[1]),B[1])
                if k and area(k)>.002: c=sum(A[7],V())/3; hits[(A[2],B[2],N,round(A[0],2))]+=area(k)
    for h,a in sorted(hits.items(),key=lambda t:-t[1])[:25]: print('   flicker',h,round(a,3))
    ok(not hits,kind,'gleiche Ebene verschiedener Farben',len(hits))
    H=M['collision']
    def solid(x,y,r,hs):
        for h in hs:
            a=-radians(h['yaw']); dx,dy=x-h['center'][0],y-h['center'][1]; X=abs(cos(a)*dx-sin(a)*dy)-h['size'][0]/2; Y=abs(sin(a)*dx+cos(a)*dy)-h['size'][1]/2
            if hypot(max(X,0),max(Y,0))<r-1e-6: return h['name']
    # curbs and low plinths can be stepped on; everything overhead is ignored
    walk=[h for h in H if h['center'][2]-h['size'][2]/2<1.9 and h['center'][2]+h['size'][2]/2>.26]
    drive=[h for h in H if h['center'][2]-h['size'][2]/2<2.8]
    F=set()
    for (x0,x1,y0,y1) in((-6,6,-45,-22),(-33.5,10.4,-22,5.7)):
        y=y0
        while y<=y1:
            x=x0
            while x<=x1: f=solid(x*s,y,.05,drive); F.add(f) if f else None; x+=.25
            y+=.25
    ok(not F,kind,'Fahr- und Rangierflaeche frei, 16 m vor den Buchten',F)
    def flood(start,hs,r,box,st=.1):
        G=lambda p:(round(p[0]/st),round(p[1]/st)); seen={G(start)}; q=deque(seen)
        while q:
            a,b=q.popleft()
            for c in((a+1,b),(a-1,b),(a,b+1),(a,b-1)):
                if c in seen or not(box[0]<=c[0]*st*s<=box[1] and box[2]<=c[1]*st<=box[3]): continue
                if solid(c[0]*st,c[1]*st,r,hs): continue
                seen.add(c); q.append(c)
        return seen,G
    seen,G=flood((25*s,-3),walk,.9,(10.5,39.5,-6,36))
    T={'Market':dict(Kasse=(25,8.4),GangA=(17.2,23),GangB=(25,23),GangC=(32.7,23),WandL=(12.2,23),WandR=(37.9,23),Rueck=(25,33),Vorn=(31,8)),
       'Dealer':dict(Theke=(25,26.4),HinterTheke=(25,29.7),Sofa=(29,9.5),Tisch=(21,9.5),Bett=(29,17.5),Stuhl=(21,17.5),Schrank=(29,25.6),Regal=(21,25.6),Hocker=(33,31),Lampen=(15,31))}[kind]
    for n,(u,y) in T.items(): ok(G((u*s,y)) in seen,kind,'1,8 m Durchgang bis',n)
    seen,G=flood((0,-40),drive,1.5,(-34,11,-44,6),.2)
    for u in(-27,-17,-7,3): ok(G((u*s,0)) in seen,kind,'3 m breite Fahrt bis Bucht u',u)
    if kind=='Market': t=[h for h in H if h['name']=='Till'][0]; ok(t['center'][:2]==[25,10] and t['size']==[5,1.1,1.08],'Kasse an alter Stelle')
    print('  Quader',len(H))
print('ERGEBNIS','OK' if not bad else f'{bad} Fehler'); sys.exit(0)

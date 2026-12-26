"""Re-import Truck.glb into an empty scene and check it against manifest.json.  bash run.sh verify.py"""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
ME=Path(__file__).resolve().parent; sys.path.insert(0,str(ME))
from scene import *
import hashlib, random, re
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
m=json.loads((ME/'manifest.json').read_text(encoding='utf8')); old=json.loads((ME.parent.parent/'truck/manifest-truck.json').read_text(encoding='utf8'))
bpy.ops.wm.read_factory_settings(use_empty=True); p=ME/'Truck.glb'; ok(hashlib.sha256(p.read_bytes()).hexdigest()==m['sha256'],'sha256')
bpy.ops.import_scene.gltf(filepath=str(p)); bpy.context.view_layer.update(); T={}; err=0; cnt=True
for o in list(bpy.data.objects):
    assert o.type=='MESH' and len(o.data.materials)==1 and re.fullmatch(r'Truck(LFront|RFront|LBack2?|RBack2?|Bar|Pallet|Podium)?_[0-9A-F]{6}',o.name),o.name
    e=m['objects'][o.name]; T[o.name]=tris(o); vs=[o.matrix_world@v.co for v in o.data.vertices]; lo,hi=[V([f(v[i] for v in vs) for i in range(3)]) for f in(min,max)]
    err=max(err,((lo+hi)/2-V(e['center'])).length,((hi-lo)-V(e['size'])).length); cnt&=len(o.data.polygons)==e['triangles']
ok(set(T)==set(m['objects']) and len(T)<30,'names, meshes',len(T)); ok(err<2e-4 and cnt,'bounds error',round(err,6))
ok(sum(map(len,T.values()))==m['triangles']<=15500 and max(map(len,T.values()))<=10000,'triangles',m['triangles'],'largest',max(map(len,T.values())))
f=flicker(T); ok(not f,'coplanar',sum(f.values()),sorted({(a.split('_')[-1],b.split('_')[-1],abs(x),y,z) for a,b,x,y,z in f}))
b=m['bounds']; ok(7.4<=b['size'][1]<=7.6 and b['size'][0]<=2.60 and 2.8<=b['size'][2]<=3.0 and abs(b['min'][2])<3e-3,'size with mirrors',b['size'])
w_=max(abs(v.x) for n,tl in T.items() for t in tl for v in t if v.y>-.3)*2; ok(abs(w_-2.3)<.01,'bed width',round(w_,3))
body={n:bvh(t) for n,t in T.items() if n.startswith(('Truck_','TruckPodium_'))}; pal={n:bvh(t) for n,t in T.items() if n.startswith('TruckPallet_')}
PIV=.05         # the game steers about an upright axis 5 cm inside the wheel centre
def pose(c,a,dz,spin=0):
    q=c-V((math.copysign(PIV,c.x),0,0)); return M.Translation(q+V((0,0,dz)))@M.Rotation(math.radians(a),4,'Z')@M.Translation(c-q)@M.Rotation(math.radians(spin),4,'X')@M.Translation(-c)
def hits(B,S=body):
    h={}
    for n,b in S.items():
        o=b.overlap(B)
        if o: c=sum((sum(T[n][i],V())/3 for i,_ in o),V())/len(o); h[n]=(len(o),*[round(x,2) for x in c])
    return h
outer={n:bvh([t for t in T[n] if not all(abs(v.x)<.625 for v in t)]) for n in body if any(not all(abs(v.x)<.625 for v in t) for t in T[n])}
for w,e in m['wheels'].items():
    c=V(e['center']); tl=[t for n in T if n.startswith(w+'_') for t in T[n]]
    ok(all((V(m['objects'][n]['center'])-c).length<2e-5 for n in T if n.startswith(w+'_')) and abs(c.z-e['radius'])<1e-6,w,'centred on hub')
    # rear: axle stubs end inside the hub on purpose, so only the outer parts count. Front: everything except the axle itself
    tgt=outer if 'Front' not in w else {n:bvh([t for t in T[n] if not all(abs(v.x)<.57 and math.hypot(v.y-c.y,v.z-c.z)<.06 for v in t)]) for n in body}
    free=lambda a,dz: not any(1 for spin in(0,11.25,22.5) for n,b in tgt.items() if b.overlap(bvh(tl,pose(c,a,dz,spin))))
    if 'Front' in w:
        h=[(a,dz) for a in(0,8,16,24,30,35,37) for a in{a,-a} for dz in(-.05,0,.03,.06,.09) if not free(a,dz)]; ok(not h,w,'free, steer 37 deg about the game axis, travel 9 cm',h[:6])
    def travel(a): return next((k*.4 for k in range(40) if not free(a,(k+1)*.004)),16)
    t0=travel(0); ok(t0>=10,w,f'free travel {t0:.1f} cm straight, {min([t0]+[travel(a) for a in((37,-37) if "Front" in w else ())]):.1f} cm at worst')
wheelb={w:[t for n in T if n.startswith(w+'_') for t in T[n]] for w in m['wheels']}
ok(not bvh(wheelb['TruckLBack']).overlap(bvh(wheelb['TruckLBack2'])),'tandem wheels apart')
bar=[t for n in T if n.startswith('TruckBar_') for t in T[n]]; st=m['steering']; c=V(st['pivot'])
print('   steering wheel touches (column expected)',{a:h for a in(-110,-55,0,55,110) if (h:=hits(bvh(bar,M.Translation(c)@M.Rotation(math.radians(a),4,V(st['axis']))@M.Translation(-c))))})
for who in('seat','mate'):
    S=V(m[who]['point']); hh=hits(bvh([t for q,d,_ in boxes(S)[:2] for t in cube(q,d)])); ok(not [1 for v in hh.values() if v[3]>S.z+.02],who,'torso and head free',hh)
    print('   whole block figure touches',hits(bvh([t for q,d,_ in boxes(S) for t in cube(q,d)])))
    up=min(b.ray_cast(S+V((0,0,.3)),V((0,0,1)))[3] or 9 for b in body.values())+.3; ok(up>=.97,who,'headroom above seat',round(up,3))
    # does a sight line from outside through the side window reach the head without solid parts?
    q=S+V((0,0,.785)); s=1 if S.x>0 else -1; blk=[n for n,b in body.items() if '83B4CB' not in n and b.ray_cast(q,V((s,0,0)),3)[0] is not None]; ok(not blk,who,'head visible through side window',blk)
# arms: the block figure's outer arm stays at least 15 mm inside the outer glass face all along the window
for who in('seat','mate'):
    S=V(m[who]['point']); s=1 if S.x>0 else -1; g=[]
    for q,d,_ in boxes(S)[2:]:
        if (q.x-S.x)*s<.3: continue
        for i in range(9):
            for j in range(9):
                p=V((q.x+s*d[0]/2,q.y+d[1]*(i/8-.5),q.z+d[2]*(j/8-.5))); h=body['Truck_83B4CB'].ray_cast(V((s*2,p.y,p.z)),V((-s,0,0)),1.2)[0]
                if h is not None and abs(h.x)>1: g.append((h.x-p.x)*s)
    ok(g and min(g)>=.015,who,'arm inside side glass, clearance mm',round(min(g)*1000,1) if g else None)
# wheels: rays through the seam between tyre and rim must meet front faces only
for w,e in m['wheels'].items():
    c=V(e['center']); s=1 if c.x>0 else -1; tl=[t for n in T if n.startswith(w+'_') for t in T[n]]; b=bvh(tl); n_=0
    for f in(1,-1):               # outer and inner side
        for i in range(40):
            t=2*math.pi*i/40+.01; u=V((0,math.sin(t),math.cos(t))); p=c+u*.290+V((f*s*(e['width']/2-.003),0,0))
            for k in(.3,.6,1,2,4):
                d=(V((-f*s,0,0))+u*k).normalized(); q,nn,_,_=b.ray_cast(p-d*.1,d); n_+=q is not None and nn.dot(d)>1e-4
    ok(not n_,w,'no open ring between tyre and rim',n_)
ok(not hits(bvh([t for n in pal for t in T[n]])),'pallet free of bed',hits(bvh([t for n in pal for t in T[n]])))
G=[bvh(cube((0,0,.2975),(.436,.438,.595),spot(e))) for e in m['slots']]; H=[x for g in G for x in(hits(g),hits(g,pal)) if x]; ok(not H and not any(G[i].overlap(G[j]) for i in range(24) for j in range(i)),'24 cartons free of body, pallet and each other',H[:4])
# supply truck: same mesh without the podium, three pallets across, taken from the side by the fork
flat_={n:b for n,b in body.items() if 'Podium' not in n}; y0=m['pallets'][0]['center'][1]; P3=[bvh([t for n in pal for t in T[n]],M.Translation((0,y-y0,0))) for y in(.81,2.16,3.51)]
ok(not any(hits(b,flat_) for b in P3) and not any(P3[i].overlap(P3[j]) for i in range(3) for j in range(i)),'supply: three pallets free without podium')
D_=m['pallets'][0]['center'][2]; g=[(x/20,y/20) for x in range(-21,22) for y in range(1,86)]; z=[max((h[0].z for b in flat_.values() if (h:=b.ray_cast(V((x,y,D_+.3)),V((0,0,-1)),.6))[0] is not None),default=-9) for x,y in g]
ok(max(z)<=D_+1e-3 and min(z)>=D_-.02,'supply: bed flat and closed without podium',round(min(z),4),round(max(z),4))
ok(not [1 for y in(.81,2.16,3.51) for s in(-.35,.35) for i in range(9) if hits(bvh(cube((1.7-i*.2,y+s*.77,D_+.06),(1.2,.10,.05))),flat_)],'supply: fork reaches every pallet from the side')
# headboard foot: straight down in front of the headboard there is deck, not a slot
z=[max((h[0].z for b in flat_.values() if (h:=b.ray_cast(V((x/20,y/500,1.5)),V((0,0,-1)),.6))[0] is not None),default=-9) for x in range(-21,22) for y in range(-12,6)]
z_=[min(v,D_) for v in z]; ok(sum(v<D_-.003 for v in z_)<=len(z_)*.12,'headboard foot closed, share of plank joints',round(sum(v<D_-.003 for v in z_)/len(z_),3))
sup=body|pal
for e in m['slots'][:12]:
    p=V(e['point']); k=[(dx,dy) for dx in(-.17,-.06,.06,.17) for dy in(-.17,-.06,.06,.17) if any(b.ray_cast(p+V((dx,dy,.001)),V((0,0,-1)),.007)[0] is not None for b in sup.values())]
    ok({(x>0,y>0) for x,y in k}=={(a,b) for a in(True,False) for b in(True,False)},'slot',e['point'],'supported',len(k),'/16')
d0=V(m['slots'][0]['point'])-V(old['slots'][0]['point']); ok(len(m['slots'])==24 and all((V(a['point'])-V(b['point'])-d0).length<1e-3 for a,b in zip(m['slots'],old['slots'])) and [q['slots'] for q in m['pairs']]==[q['slots'] for q in old['pairs']],'slot order and spacing as in the old truck, shift',[round(x,3) for x in d0])
ok(all(m['objects'][n]['size']==old['objects'][n]['size'] and m['objects'][n]['color']==old['objects'][n]['color'] for n in m['objects'] if 'Pallet' in n),'pallet as before')
bed=[(-.08+4.40)/2]; ok(abs(sum(e['point'][1] for e in m['slots'])/24-bed[0])<1e-6,'load centred on the bed')
hu=m['hulls']; low=min(h[2]-h[5]/2 for h in hu); ok(len(hu)<=7 and low>=.25,'hulls',len(hu),'lowest',round(low,3))
ok(min(h[1]-h[4]/2 for h in hu)<=m['bounds']['min'][1]+.02 and max(h[3] for h in hu if h[1]<-2.5)>=2.2,'hulls cover the front corners')
wb=[n for n,e in m['wheels'].items() for a in (-37,-28,-14,0,14,28,37) for h in hu if bvh(cube(h[:3],h[3:])).overlap(bvh(wheelb[n],pose(V(e['center']),a if 'Front' in n else 0,.05)))]; ok(not [n for n in wb if 'Front' in n],'hulls free of front wheels',set(wb))
ok(not [1 for h in hu for e in m['slots'] if all(abs(h[i]-(e['point'][i]+(.2975 if i==2 else 0)))<h[3+i]/2+(.22,.22,.295)[i] for i in range(3))],'hulls leave the load free')
# the game hides back faces: rays from outside must meet front faces first
flat=[(n,t) for n,tl in T.items() if '83B4CB' not in n for t in tl]; B=bvh([t for _,t in flat]); rnd=random.Random(3); back=defaultdict(int); tot=0
for i in range(60000):
    a=rnd.uniform(0,2*math.pi); z=rnd.uniform(-.1,.7); d=V((math.cos(a)*math.sqrt(1-z*z),math.sin(a)*math.sqrt(1-z*z),z)); aim=V((rnd.uniform(-1.2,1.2),rnd.uniform(-3.1,4.4),rnd.uniform(.05,1.75)))
    q,nn,k,_=B.ray_cast(aim+d*12,-d)
    if k is None: continue
    tot+=1
    if nn.dot(d)<-1e-4: back[(flat[k][0],round(abs(q.x),2),round(q.y,1),round(q.z,1))]+=1
ok(sum(back.values())<=tot*.002,'back faces seen from outside',sum(back.values()),'of',tot,sorted(back.items(),key=lambda t:-t[1])[:12])
print('RESULT','ALL OK' if not bad else f'{len(bad)} BAD'); sys.exit(bool(bad))

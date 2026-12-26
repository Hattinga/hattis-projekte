"""bash run.sh verify.py   Re-import Van.glb into an empty scene and check it against manifest.json and the brief."""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,__file__.replace('\\','/').rsplit('/',1)[0])
from scene import *
import hashlib,re
from collections import defaultdict
from mathutils.bvhtree import BVHTree
bad=[]
def ok(c,*t):
    print('OK ' if c else 'BAD',*t)
    if not c: bad.append(t)
tris=lambda o:[[o.matrix_world@o.data.vertices[i].co for i in p.vertices] for p in o.data.polygons]
def bvh(tl,X=M.Identity(4)): return BVHTree.FromPolygons([X@v for t in tl for v in t],[(3*i,3*i+1,3*i+2) for i in range(len(tl))])
def cube(c,d):
    q=[V([c[i]+d[i]*s[i]/2 for i in range(3)]) for s in((x,y,z) for x in(-1,1) for y in(-1,1) for z in(-1,1))]
    return [[q[i] for i in f] for a in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)) for f in((a[0],a[1],a[2]),(a[0],a[2],a[3]))]
def flicker(T):
    "Overlapping faces in one plane with the same facing; also inside one mesh when the triangles really overlap"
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
fresh(); m=man; ok(hashlib.sha256((here/'Van.glb').read_bytes()).hexdigest()==m['sha256'],'sha256'); T={}; err=0
for o in van(paint=False):
    assert len(o.data.materials)==1 and re.fullmatch(r'Van(LFront|RFront|LBack|RBack|Bar|DoorL|DoorR)?_[0-9A-F]{6}',o.name),o.name
    e=m['objects'][o.name]; T[o.name]=tris(o); vs=[v for t in T[o.name] for v in t]; lo,hi=[V([f(v[i] for v in vs) for i in range(3)]) for f in(min,max)]
    err=max(err,((lo+hi)/2-V(e['center'])).length,((hi-lo)-V(e['size'])).length); assert len(T[o.name])==e['triangles']<=10000
ok(set(T)==set(m['objects']) and len(T)<30,'names',len(T)); ok(err<1e-4,'bounds error',round(err,7)); ok(m['triangles']<=12000,'triangles',m['triangles'])
s=m['bounds']['size']; ok(s[0]<=2.2 and 5.6<=s[1]<=5.9 and 2.6<=s[2]<=2.8 and abs(m['bounds']['min'][2])<2e-3,'size',s)
G=lambda p:[t for n in T if n.startswith(p) for t in T[n]]
fixed={n:bvh(t) for n,t in T.items() if n.startswith('Van_')}; doorT={k:G('VanDoor'+k+'_') for k in 'LR'}
def hits(B,D=fixed):
    h={}
    for n,b in D.items():
        o=b.overlap(B)
        if o: c=sum((sum(T[n][i],V())/3 for i,_ in o),V())/len(o); h[n]=(len(o),*[round(x,2) for x in c])
    return h
allb={**fixed,**{n:bvh(t) for n,t in T.items() if n.startswith('VanDoor')}}
for w,e in m['wheels'].items():
    c=V(e['center']); tl=G(w+'_'); h={}
    ok(all((V(m['objects'][n]['center'])-c).length<2e-5 for n in T if n.startswith(w+'_')) and abs(c.z-e['radius'])<1e-6,w,'centred on hub')
    # the game turns the front wheel about an upright axis 5 cm inside of its middle; full lock 35, checked to 37
    front='Front' in w; piv=c-V((math.copysign(.05,c.x),0,0)); lock=(0,7,14,21,28,35,37) if front else(0,)
    at=lambda a,dz:[(n,v) for n,v in hits(bvh(tl,M.Translation(piv+V((0,0,dz)))@M.Rotation(math.radians(a),4,'Z')@M.Translation(-piv)),allb).items()]
    for a in{q*g for q in lock for g in(1,-1)}:
        for dz in(-.09,-.045,0,.03,.06,.09): h.update({(a,dz):x for x in[at(a,dz)] if x})
    ok(not h,w,'free: 9 cm up and down'+(', steer 37 both ways' if front else ''),list(h.items())[:4])
    up=next((k/200 for k in range(1,61) if any(at(q*g,k/200) for q in lock for g in(1,-1))),.305)-.005; print('    free travel up',round(up*100,1),'cm at every angle checked')
# cartons, clear box
C=[]
for e in m['slots']:
    r=carton(spot(e)); C.append(bvh([t for o in r for t in tris(o)])); [bpy.data.objects.remove(o) for o in r]
h=[hits(b,allb) for b in C]; ok(not any(h),'12 cartons free of body and closed doors',[x for x in h if x][:3]); ok(not any(C[i].overlap(C[j]) for i in range(12) for j in range(i)),'cartons free of each other')
FZ=m['cargo']['min'][2]+.005
for t_,cb in(('1.30 x 2.7 x 1.6 on the floor between the wheel boxes',((0,1.60,FZ+.80),(1.30,2.7,1.60))),('1.5 x 2.7 x 1.5 above the wheel boxes',((0,1.60,.885+.75),(1.5,2.7,1.50)))):
    h=hits(bvh(cube(*cb)),allb); inside=[n for n,t in T.items() if any(all(abs(v[i]-cb[0][i])<cb[1][i]/2 for i in range(3)) for q in t for v in q)]; ok(not h and not inside,'clear box',t_,h,inside)
# doors
stand=[t for n,t in T.items() if not n.startswith('VanDoor')]; fw={**fixed,**{n:bvh(t) for n,t in T.items() if 'Back_' in n}}; far={}
for k,o in(('L','R'),('R','L')):
    h={}
    for a in(0,.5,1,*range(2,111,2)):
        b=bvh(doorT[k],swing(k,a)); x=hits(b,fw)
        if x: h[a]=x
        for q in(0,55,a):
            if b.overlap(bvh(doorT[o],swing(o,q))): h[(a,'other',q)]=1
        if any(b.overlap(c) for c in C): h[(a,'carton')]=1
    ok(not h,'door',k,'0..110 free of body, wheels, other door, cartons',list(h.items())[:5])
    ys=[(swing(k,110)@v) for t in doorT[k] for v in t]; ok(max(v.y for v in ys)>3.7,'door',k,'opens to the rear, reach y',round(max(v.y for v in ys),3),'x',round(max(abs(v.x) for v in ys),3))
for a in(0,55,110):
    U={n:([[swing(n[7],a)@v for v in t] for t in tl] if n.startswith('VanDoor') else tl) for n,tl in T.items()}; f=flicker(U); ok(not f,'coplanar, doors',a,sum(f.values()),list(f)[:10])
# holes: what a camera behind the open doors sees must be a front face
U=bvh(tt:=[t for n,tl in T.items() if not n.startswith(('VanDoor','VanBar')) for t in tl]); back=0; n_=0; miss=0
for i in range(41):
    for j in range(41):
        for eye in(V((0,6,1.7)),V((.9,5,1.2)),V((-.6,3.4,2.2)),V((.3,3.2,1.0))):
            p=V((-.76+1.52*i/40,2.94,.84+1.55*j/40)); d=(p-eye).normalized(); loc,no,ix,_=U.ray_cast(eye,d); n_+=1
            if loc is None: miss+=1
            elif (tt[ix][1]-tt[ix][0]).cross(tt[ix][2]-tt[ix][0]).dot(d)>1e-9: back+=1
ok(back+miss==0,'load space closed, rays',n_,'back faces',back,'misses',miss)
# lining: from inside the load space no paint may show; from the seats every way out must lead through glass
al_=[(n,t) for n,tl in T.items() for t in tl]; W_=bvh([t for n,t in al_]); nrm=[(t[1]-t[0]).cross(t[2]-t[0]) for n,t in al_]
def look(o,d,where=False):
    "names of the front faces a view ray meets, glass lets it pass"
    seen=[]
    for _ in range(60):
        loc,_n,ix,_d=W_.ray_cast(o,d)
        if loc is None: return ('OUT',o) if where else seen+['OUT']
        n=al_[ix][0]
        if '83B4CB' in n: seen.append('glass')
        elif nrm[ix].dot(d)<0: return (n,loc) if where else seen+[n]
        o=loc+d*2e-5
    return seen
ball=lambda N:[V((math.cos(i*2.399963)*math.sqrt(1-z*z),math.sin(i*2.399963)*math.sqrt(1-z*z),z)) for i in range(N) for z in(1-2*(i+.5)/N,)]
bl=defaultdict(int); lk=defaultdict(int)
for e in((0,.6,1.5),(0,2.4,1.9),(.4,1.75,1.3),(-.4,1.75,1.3)):
    e=V(e); tg=[V((s*(.878+q*.004),y0+k*.004,.815+j*.004)) for s in(1,-1) for y0 in(1.40,2.0) for k in range(28) for j in range(18) for q in(0,)]
    for d in ball(6000)+[(t-e).normalized() for t in tg]:
        h=look(e,d,True)
        if h[0]=='Van_3855FA' and h[1].y<2.90: bl[tuple(round(x,1) for x in e)]+=1
ok(not bl,'load space shows no paint before the rear frame',dict(bl))
for k in('seat','mate'):
    e=V(m[k]['point'])+V((0,-.05,.85)); tg=[V((s*(.86+.02*q),-1.02+.004*i,2.24+.004*j)) for s in(1,-1) for q in(0,2) for i in range(60) for j in range(30)]
    for d in ball(20000)+[(t-e).normalized() for t in tg]:
        h=look(e,d)
        if h[-1]=='OUT' and 'glass' not in h: lk[(k,)+tuple(round(x,2) for x in d)]+=1
for e in(V((2.6,-.9,1.7)),V((2.6,-1.2,1.6)),V((2.4,-.4,1.8)),V((2.6,-.9,1.95))):            # through one side window at the seams of the other door
    for s in(1,-1):
        for i in range(90):
            for j in range(50):
                o=V((e.x*s,e.y,e.z)); h=look(o,(V((-.90*s,-1.03+.004*i,2.22+.003*j))-o).normalized())
                if h[-1]=='OUT' and h.count('glass')<4: lk[('side',s,i,j)]+=1
ok(not lk,'cab closed, daylight only through glass',len(lk),list(lk)[:4])
# paint and black trim in the front arches and door seams: same facing layers at least 4.9 mm apart
box_=lambda p:.86<abs(p.x)<.99 and -1.36<p.y<-1.24 and .38<p.z<.75
lay=[(n,t,g.normalized()) for (n,t),g in zip(al_,nrm) if n in('Van_3855FA','Van_1D2126') and g.length>1e-7 and max(v.y for v in t)>-1.36 and min(v.y for v in t)<-1.24 and min(v.z for v in t)<.75]; thin=defaultdict(int)
for n,t,g in lay:
    o_=[q for q in lay if q[0]!=n and q[2].dot(g)>.97]
    if not o_: continue
    B_=bvh([q[1] for q in o_]); K=max(1,min(60,int(max((t[i]-t[i-1]).length for i in range(3))/.006)))
    for i in range(K+1):
        for j in range(K+1-i):
            p=t[0]+(t[1]-t[0])*(i/K)+(t[2]-t[0])*(j/K)
            if box_(p):
                hh=B_.ray_cast(p,g,.0049)
                if hh[0] is not None: thin[(n,round(hh[3]*1e3,1))+tuple(round(x,2) for x in p)]+=1
ok(not thin,'arch and door seam: no layers closer than 4.9 mm',len(thin),list(thin)[:6])
# people, steering
st=m['steering']; c=V(st['pivot'])
for w in('seat','mate'):
    fig=boxes(m[w]['point']); torso=bvh([t for q,d,k in fig[:2] for t in cube(q,d)]); hh={k:v for k,v in hits(torso).items() if v[3]>m[w]['point'][2]+.05}; ok(not hh,w,'torso and head free',hh)
    print('   ',w,'arms of the block figure touch',hits(bvh([t for q,d,k in fig for t in cube(q,d)])))
print('    steering wheel touches (column expected)',{a:hits(bvh(G('VanBar_'),M.Translation(c)@M.Rotation(math.radians(a),4,V(st['axis']))@M.Translation(-c))) for a in(-110,0,110)})
H=m['hulls']; ok(len(H)<=7 and min(h[2]-h[5]/2 for h in H)>=.25,'hulls',len(H),'lowest',round(min(h[2]-h[5]/2 for h in H),3))
ok(not [1 for h in H for e in m['slots'] if all(abs(h[i]-(V(e['point'])+V((0,0,.24)))[i])<h[i+3]/2+(.20,.20,.23)[i] for i in range(3))],'hulls leave cargo free')
print('RESULT','ALL OK' if not bad else f'{len(bad)} BAD'); sys.exit(bool(bad))

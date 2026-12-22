"""Prüft die exportierten GLBs gegen Manifest, Gelände, Straßen und Gebäude."""
import bpy,json,hashlib,re
from math import *
from pathlib import Path
from collections import defaultdict,Counter
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
root=Path(__file__).parent; wm=root.parents[1]/'wm01'; up=Path.home()/'RobloxUploads'
man=json.loads((root/'manifest.json').read_text()); lay=json.loads((root/'layout.json').read_text()); O=man['objects']; bad=[]
def need(c,*t):
    if not c: bad.append(t); print('FEHLER',*t)
geo={}; worst=0
for sec,sha in man['sha256'].items():
    need(hashlib.sha256((up/sec).read_bytes()).hexdigest()==sha,'sha',sec)
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(up/sec)); bpy.context.view_layer.update()
    ms=[o for o in bpy.data.objects if o.type=='MESH']; want={k for k,v in O.items() if v['file']==sec}
    need({o.name for o in ms}==want and len(bpy.data.objects)==len(ms),'Namen',sec)
    for o in ms:
        r=O[o.name]; v=[o.matrix_world@q.co for q in o.data.vertices]; o.data.calc_loop_triangles(); f=[tuple(t.vertices) for t in o.data.loop_triangles]
        lo=[min(q[i] for q in v) for i in range(3)]; hi=[max(q[i] for q in v) for i in range(3)]
        e=max(max(abs((a+b)/2-c) for a,b,c in zip(lo,hi,r['center'])),max(abs(b-a-c) for a,b,c in zip(lo,hi,r['size']))); worst=max(worst,e)
        need(e<.001,'Maß',o.name,e); need(len(f)==r['triangles']<=10000,'Dreiecke',o.name,len(f)); need(len(o.data.materials)==1 and o.data.materials[0].name.split('.')[0]==o.name[-6:],'Material',o.name)
        need(re.fullmatch(r'\w+_[0-9A-F]{6}',o.name),'Name',o.name); need(max(r['size'][:2])<150,'Zelle',o.name,r['size']); geo[o.name]=(v,f)
print('Import',len(geo),'größte Abweichung mm',round(worst*1000,3))
cc=Counter(k[:12] for k in O); need(max(len({k[-6:] for k in O if k[:12]==c}) for c in cc)<=6,'Farben je Zelle'); print('Farben je Zelle',Counter(len({k[-6:] for k in O if k[:12]==c}) for c in cc))
need(len(O)<=520 and sum(o['triangles'] for o in O.values())<=330000,'Budget')
bpy.ops.wm.open_mainfile(filepath=str(wm/'Werkstueck.blend'))
gv,gf,gm,ov,of,on=[],[],[],[],[],[]; old=set()
for o in bpy.data.objects:
    if o.type!='MESH': continue
    k=o.name.split('_')[0]
    if k in('Flora','Understory'): old.add(o.name); continue
    if k.startswith('City'): continue
    a,b=(gv,gf) if k=='Ground' else (ov,of); n=len(a); a+=[o.matrix_world@q.co for q in o.data.vertices]; b+=[tuple(i+n for i in p.vertices) for p in o.data.polygons]
    (gm if k=='Ground' else on).extend([o.name.split('_')[3] if k=='Ground' else o.name]*len(o.data.polygons))
need(old==set(man['replaces']),'replaces'); G=BVHTree.FromPolygons(gv,gf); S=BVHTree.FromPolygons(ov,of)
CL=dict(Asphalt=4.5,Curb=4.5,Walk=2.5,Yard=2.3,Paving=2.3); hits=Counter(); surf=Counter(); inside=0; sp=Counter(); low=defaultdict(list)
tri=[[V(q) for q in t] for t in lay['sight']]
for name,(v,f) in geo.items():
    for i,_ in BVHTree.FromPolygons(v,f).overlap(S): hits[name,on[_]]+=1
    for q in v:
        p,n,i,_=G.ray_cast(V((q.x,q.y,400)),V((0,0,-1)))
        if p is None: p,n,i,_=G.ray_cast(V((q.x+.004,q.y+.003,400)),V((0,0,-1)))
        if p is None: need(False,'ausserhalb',name,tuple(q)); continue
        m=gm[i]; d=q.z-p.z
        if m in CL and d<CL[m]: surf[name,m]+=1
        low[floor(q.x),floor(q.y)].append((q.x,q.y,d))
        if d<2.5 and any(min(s)>=0 or max(s)<=0 for t in tri for s in [[(b-a).x*(q.y-a.y)-(b-a).y*(q.x-a.x) for a,b in zip(t,t[1:]+t[:1])]]): inside+=1; sp[name,round(q.x),round(q.y),round(d,1)]+=1
need(not hits,'Gebäude',dict(hits)); need(not surf,'Flächen',dict(surf)); need(not inside,'Sichtdreieck',inside,list(sp)[:40])
ds=[]
for kind,x,y in [(k,x,y) for x,y,k in lay['stands']]+lay['placed']:
    q=[d for i in range(-3,4) for j in range(-3,4) for u,w,d in low[floor(x)+i,floor(y)+j] if hypot(u-x,w-y)<(.75 if kind in('fir','pine','round','oval','crown','birch') else dict(uferstein=1.9,stamm_liegend=2.4,bush=1.2,rock=1.2).get(kind,.9))]
    m=min(q,default=9); ds.append(m); need(-1.0<m<-.005,'Standhöhe',kind,round(x,1),round(y,1),round(m,3))
print('Einbindung cm min/mittel/max',[round(-100*z,1) for z in(max(ds),sum(ds)/len(ds),min(ds))])
# Deckungsgleiche Flächen: gleiche Ebene, gleiche Richtung, überlappend
P=defaultdict(list)
def feed(tag,v,f):
    for t in f:
        for k in range(1,len(t)-1):
            a,b,c=v[t[0]],v[t[k]],v[t[k+1]]; n=(b-a).cross(c-a)
            if n.length<1e-5: continue
            n.normalize(); m=(a+b+c)/3; P[round(n.x,2),round(n.y,2),round(n.z,2),round(n.dot(m),2),floor(m.x/4),floor(m.y/4)].append((tag,a,b,c,n))
for k,(v,f) in geo.items(): feed(k,v,f)
feed('Ground',gv,gf)
def over(A,B):
    n=A[4]
    if A[4].dot(B[4])<.9999 or abs(n.dot(B[1]-A[1]))>.002: return False
    for T,U in((A,B),(B,A)):
        q=T[1:4]
        for a,b in zip(q,q[1:]+q[:1]):
            e=n.cross(b-a)
            if min(e.dot(p-a) for p in U[1:4])>=-0.0005*e.length and True and min(e.dot(p-a) for p in q)<0: return False
            if max(e.dot(p-a) for p in U[1:4])<=0.0005*e.length and max(e.dot(p-a) for p in q)>0: return False
    return True
co=Counter()
for L in P.values():
    for i,A in enumerate(L):
        for B in L[:i]:
            if (A[0]!='Ground' or B[0]!='Ground') and over(A,B): co[A[0],B[0]]+=1; print(A[0],[[round(c,2) for c in p] for p in A[1:4]],[[round(c,2) for c in p] for p in B[1:4]])
need(not co,'Deckungsgleich',dict(co))
print('ERGEBNIS','BESTANDEN' if not bad else f'{len(bad)} Fehler',len(O),sum(o['triangles'] for o in O.values()))
assert not bad

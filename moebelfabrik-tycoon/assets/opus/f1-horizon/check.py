"""Checks the exported files against manifest, ground, old town and collision."""
import bpy,json,hashlib,sys
from math import *
from pathlib import Path
from collections import defaultdict
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
root=Path(__file__).parent; A=root.parents[1]; sys.path.insert(0,str(root)); from land import *
man=json.loads((root/'manifest.json').read_text()); lay=json.loads((root/'layout.json').read_text()); O=man['objects']; bad=0
def need(ok,*t):
    global bad
    if not ok: bad+=1; print('FAIL',*t)
bpy.ops.wm.read_factory_settings(use_empty=True); geo={}; worst=0
for f,sha in man['sha256'].items():
    p=Path.home()/'RobloxUploads'/f; need(hashlib.sha256(p.read_bytes()).hexdigest()==sha,'sha',f); bpy.ops.import_scene.gltf(filepath=str(p))
bpy.context.view_layer.update()
for o in bpy.data.objects:
    if o.type!='MESH': continue
    r=O.get(o.name); need(r,'name',o.name); v=[o.matrix_world@q.co for q in o.data.vertices]; o.data.calc_loop_triangles(); f=[tuple(t.vertices) for t in o.data.loop_triangles]; geo[o.name]=(v,f)
    lo=[min(q[i] for q in v) for i in range(3)]; hi=[max(q[i] for q in v) for i in range(3)]; e=max(max(abs((a+b)/2-c),abs(b-a-d)) for a,b,c,d in zip(lo,hi,r['center'],r['size'])); worst=max(worst,e)
    need(len(f)==r['triangles']<=10000,'triangles',o.name); need(len(o.data.materials)==1,'materials',o.name); need(max(hi[i]-lo[i] for i in range(3))<573,'size',o.name); need(bool(o.data.color_attributes)==r['vertexColor'],'vertex colour',o.name)
need(set(geo)==set(O),'missing',set(O)-set(geo)); print('import',len(geo),'largest error mm',round(worst*1000,3))
# final ground = old cells that stay + new
bpy.ops.wm.open_mainfile(filepath=str(A/'wm01/Werkstueck.blend')); gone={p.split('.')[-1] for p in man['replaces']}; gv,gf,ov,of,av,af=[],[],[],[],[],[]
def push(V_,F_,v,f): n=len(V_); V_+=v; F_+=[tuple(i+n for i in q) for q in f]
for o in bpy.data.objects:
    if o.type!='MESH' or not o.name.startswith('Ground_'): continue
    v=[o.matrix_world@q.co for q in o.data.vertices]; f=[tuple(p.vertices) for p in o.data.polygons]; push(av,af,v,f)
    if o.name not in gone: push(gv,gf,v,f)
for k,(v,f) in geo.items():
    if k.startswith(('F1H_Edge','F1H_Land')): push(gv,gf,v,f)
G,Old=BVHTree.FromPolygons(gv,gf),BVHTree.FromPolygons(av,af)
def z(b,x,y): h=b.ray_cast(V((x,y,600)),V((0,0,-1))); return h[0].z if h[0] else None
# 1. frozen ground is unchanged, 2. no holes, neither inside nor at the seam
from random import Random
r=Random(3); m=0; holes=0
for _ in range(60000):
    x,y=r.uniform(-FX,FX),r.uniform(FS,312)
    if not frozen(x,y,-.01): continue
    a,b=z(Old,x,y),z(G,x,y)
    if b is None: holes+=1
    elif a is not None: m=max(m,abs(a-b))
print('frozen ground largest difference mm',round(m*1000,3)); need(m<.002,'frozen ground changed',m)
for _ in range(80000):
    x,y=r.uniform(-740,740),r.uniform(-635,795)
    if z(G,x,y) is None: holes+=1
seams=[(FX,q) for q in range(-287,272)]+[(-FX,q) for q in range(-287,272)]+[(q,FS) for q in range(-391,392)]+[(q,FN) for q in range(-391,392)]
step=0
for x,y in seams:
    for e in(-.03,-.001,.001,.03): 
        if z(G,x+(e if abs(x)==FX else .37),y+(e if abs(x)!=FX else .37)) is None: holes+=1
    a,b=(z(G,x-.02,y+.37),z(G,x+.02,y+.37)) if abs(x)==FX else (z(G,x+.37,y-.02),z(G,x+.37,y+.02))
    if a is not None and b is not None: step=max(step,abs(a-b))
print('holes',holes,'largest step across the seam cm',round(step*100,2)); need(holes==0,'holes'); need(step<.06,'seam step',step)
# 3. every new tree touches the ground: the lowest points of its trunk are below the surface
low=defaultdict(list)
for k,(v,f) in geo.items():
    if k.startswith('F1H_Wood') and k.endswith('84664E'):
        for q in v: low[floor(q.x),floor(q.y)].append(q)
deep=[]; tall=0
for x,y,zz,k,_ in lay['stands']:
    q=[p for i in(-1,0,1) for j in(-1,0,1) for p in low[floor(x)+i,floor(y)+j] if hypot(p.x-x,p.y-y)<.9]; b=sorted(q,key=lambda p:p.z)[:3]
    need(b,'no trunk',x,y)
    if b: deep.append(max(p.z-z(G,p.x,p.y) for p in b)); need(deep[-1]<0,'floats',k,round(x),round(y),round(deep[-1],3)); need(min(p.z-z(G,p.x,p.y) for p in b)>-1.2,'buried',k,round(x),round(y))
print('trees',len(deep),'trunk foot below ground cm, least/mean',round(-100*max(deep),1),round(-100*sum(deep)/len(deep),1))
# 4. the wall is closed: fine walk along the fence line, 5. road and site do not touch the old town
def hit(x,y,h):
    for c in man['collision']:
        a=radians(c['yaw']); dx,dy=x-c['center'][0],y-c['center'][1]; u,w=dx*cos(a)+dy*sin(a),-dx*sin(a)+dy*cos(a)
        if abs(u)<=c['size'][0]/2+.001 and abs(w)<=c['size'][1]/2+.001 and abs(h-c['center'][2])<=c['size'][2]/2: return True
gaps=0
for a,b in zip(FENCE,FENCE[1:]+FENCE[:1]):
    n=int(dist(a,b)/.1)
    for i in range(n+1):
        x,y=a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n; g=z(G,x,y); gaps+=not all(hit(x,y,g+h) for h in(-1,.2,2,6,10))
print('wall gaps',gaps); need(gaps==0,'wall')
safe=json.loads((A/'wm01/network.json').read_text())['safe']; need(all(inside(p[0],p[1],FENCE) and min(line_dist(p[0],p[1],FENCE+FENCE[:1]),99)>2 for p in safe),'rescue point outside')
nv,nf,nn=[],[],[]
for k,(v,f) in geo.items():
    if k.startswith(('F1H_Site','F1H_Fence')): push(nv,nf,v,f); nn+=[k]*len(f)
N=BVHTree.FromPolygons(nv,nf); hits=defaultdict(int)
for f in('houses/Houses','houses/Landmarks','street/OP_Street','trade/OP_Dealer','trade/OP_Market'):
    with bpy.data.libraries.load(str(A/f'opus/{f}.blend'),link=False) as(s,d): d.objects=list(s.objects)
    for o in d.objects:
        if not o or o.type!='MESH' or '_' not in o.name: continue
        T=BVHTree.FromPolygons([o.matrix_world@q.co for q in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
        for i,_ in N.overlap(T): hits[nn[i],o.name]+=1
print('touches old town',dict(hits)); need(not hits,'overlap')
pv,pf=[],[]
for k,(v,f) in geo.items():
    if k.startswith('F1H_Nat'): push(pv,pf,v,f)
plant=BVHTree.FromPolygons(pv,pf).overlap(N); need(not plant,'plants in fence or site',{(round(pv[pf[i][0]].x),round(pv[pf[i][0]].y),round(pv[pf[i][0]].z,1)) for i,_ in plant})
t=man['triangles']; need(t['added']<=t['removed']+40000,'budget'); print(t); print('OK' if not bad else f'{bad} FAILED')

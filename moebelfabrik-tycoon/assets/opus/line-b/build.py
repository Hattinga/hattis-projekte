"""bash run.sh   builds, exports, reimports and checks OP_Paint, OP_Pack and OP_Goods2."""
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import op_paint, op_pack, op_goods2
op_paint.build(); op_pack.build(); op_goods2.build()
def load(n):
    bpy.ops.import_scene.gltf(filepath=str(UP/f'OP_{n}.glb'))
    for o in bpy.data.objects: o.data.transform(o.matrix_world); o.matrix_world=M.Identity(4)
bad=0
def hit(a,b,what,ok=False):
    global bad
    p=a.overlap(b); n=len(p); bad+=n
    if n or ok: print('#',what,'Schnitte',n)
    return n
bpy.ops.wm.read_factory_settings(use_empty=True)
for n in('Paint','Pack','Goods','Goods2'): load(n)
gm=json.loads((ST/'manifest-goods.json').read_text(encoding='utf8'))['cells']|json.loads((ME/'manifest-goods2.json').read_text(encoding='utf8'))['cells']
def ware(g,p,rot=0):
    vs=[];fs=[]; o0=V(gm[g]['origin']); R=M.Rotation(rot,3,'Z')
    for o in pick(g):
        k=len(vs); vs+=[R@(v.co-o0)+V(p) for v in o.data.vertices]; fs+=[[k+i for i in q.vertices] for q in o.data.polygons]
    return BVHTree.FromPolygons(vs,fs)
for s,cx in(('Paint',-23.85),('Pack',-19.80)):
    m=json.loads((ME/f'manifest-{s.lower()}.json').read_text(encoding='utf8')); g=s+'0'; body=tree(pick(g)); sup=tree(pick(g+'Supply')); allg=pick(g,g+'Supply',g+'Tool')
    lo=np.min([bounds(o)[0] for o in allg],0); hi=np.max([bounds(o)[1] for o in allg],0); print('#',s,'Grenzen relativ',np.round(lo-(cx,-6,0),3),np.round(hi-(cx,-6,0),3))
    assert lo[0]>=cx-.95 and hi[0]<=cx+2.75 and lo[1]>=-6.5 and hi[1]<=-5.45 and lo[2]>=-1e-4
    hit(sup,body,s+' Vorrat',1); rest=tree(pick(g+'Tool')); hit(rest,body,s+' Werkzeug Ruhe',1); hit(rest,sup,s+' Werkzeug/Vorrat',1)
    pts=dict(Station=m['goods']['Station']['center'],Output=m['goods']['Output']['center'],L=m['goods']['OutputExtra'][0],R=m['goods']['OutputExtra'][1])
    W={}
    for pn,p in pts.items():
        for w in('Stool','StoolPaint','Carton','Sanded','Kit'):
            t=W[pn,w]=ware(w,p); hit(t,body,f'{s} {pn} {w}'); hit(t,sup,f'{s} {pn} {w}/Vorrat'); hit(t,rest,f'{s} {pn} {w}/Werkzeug')
            d=min((h[3] for h in(body.ray_cast(V(p)+V((u,v,.002)),V((0,0,-1))) for u in(-.17,.17) for v in(-.17,.17)) if h[3] is not None),default=9); assert d<.004,(s,pn,'Auflage',d)
    mo=m['motion'][g+'Tool']; off,d,a=V(mo['workOffset']),V(mo['direction']),mo['amplitude']; stops=[V(mo['lift'])*q for q in(.5,1)]+[V(mo['lift']).lerp(off,q) for q in(.25,.5,.75)]+[off+d*a*q for q in(-1,-.5,0,.5,1)]
    for q in stops:
        t=tree(pick(g+'Tool'),q); hit(t,body,f'{s} Hub {tuple(round(x,2) for x in q)}'); hit(t,sup,f'{s} Hub/Vorrat')
        for w in('Stool','StoolPaint','Carton'): hit(t,W['Station',w],f'{s} Hub/{w}')
    print('#',s,'Hand rechts',mo['rightHandWork'],'links',mo['leftHand'])
    if s=='Paint':
        for i in range(1,8): t=ware('StoolPaint',pts['Station'],i*math.pi/16); hit(t,body,f'Drehteller {i}'); hit(tree(pick(g+'Tool'),off),t,f'Drehteller/Pistole {i}')
st,sp=[np.array([np.min([bounds(o)[0] for o in pick(k)],0)-gm[k]['origin'],np.max([bounds(o)[1] for o in pick(k)],0)-gm[k]['origin']]) for k in('Stool','StoolPaint')]
print('# Hocker Massdifferenz',np.abs(st-sp).max()); assert np.abs(st-sp).max()<1e-4
for k in('Sanded','Screws','Lacquer','Wrap'): b=np.array([np.min([bounds(o)[0] for o in pick(k)],0),np.max([bounds(o)[1] for o in pick(k)],0)]); print('#',k,np.round(b[1]-b[0],3),'z0',round(b[0][2],4))
print('# Fehler',bad)

"""bash run.sh   builds, exports, reimports and checks OP_Goods3 on every station."""
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import op_goods3
op_goods3.build()
bpy.ops.wm.read_factory_settings(use_empty=True)
for n in('Bench','Sand','Asm','Paint','Pack','Goods','Goods2','Goods3'):
    old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(UP/f'OP_{n}.glb'))
    for o in set(bpy.data.objects)-old: o.data.transform(o.matrix_world); o.matrix_world=M.Identity(4)
gm=cells(); NEW=('ChairKit','ChairSanded','Chair','ChairPaint','ChairCarton'); rep={}; bad=0
def size(g): return np.min([bounds(o)[0] for o in pick(g)],0)-gm[g]['origin'],np.max([bounds(o)[1] for o in pick(g)],0)-gm[g]['origin']
def verts(g,p,rot=0): R=M.Rotation(rot,3,'Z'); return [R@(v.co-V(gm[g]['origin']))+V(p) for o in pick(g) for v in o.data.vertices]
def ware(g,p,rot=0):
    fs=[]; k=0
    for o in pick(g): fs+=[[k+i for i in q.vertices] for q in o.data.polygons]; k+=len(o.data.vertices)
    return BVHTree.FromPolygons(verts(g,p,rot),fs)
def test(what,n):
    global bad; rep[what]=int(n); bad+=int(n)
    if n: print('  !',what,n)
hit=lambda what,a,b: test(what,len(a.overlap(b)))
A,B=size('Chair'),size('ChairPaint'); test('Stuhl roh und lackiert gleich gross',np.abs(np.subtract(A,B)).max()>1e-4)
st=size('Stool'); test('Grundflaeche hoechstens Hocker',(np.abs(A[0])[:2]>np.abs(st[0])[:2]+1e-4).any() or (A[1][:2]>st[1][:2]+1e-4).any()); print('# Stuhl',np.round(A,3).tolist(),'Hocker',np.round(st,3).tolist())
c=size('ChairCarton'); test('Stuhl passt in Karton',(A[1]>c[1]-.004).any() or (A[0][:2]<c[0][:2]+.004).any())
LA,LB=(.595,(-.95,2.75,-.5,.55)),(.605,None)
for s,cx,step in(('Cut',-36,.605),('Sand',-31.95,.595),('Asm',-27.90,.595),('Paint',-23.85,.605),('Pack',-19.80,.605)):
    g=s+'0'; body=tree(pick(g,g+'Slot1')); sup=tree(pick(g+'Supply')); T=pick(g+'Tool'); rest=tree(T); W={}
    pts=dict(Station=(cx,-6,.929),Mitte=(cx+1.85,-6,.769),Links=(cx+1.85-step,-6,.769),Rechts=(cx+1.85+step,-6,.769))
    for pn,p in pts.items():
        side=s=='Cut' and pn in('Links','Rechts')      # these places carry timber on the saw bench
        fr=tree(pick(g,g+'Slot1',*([g+'Slot0'] if pn=='Links' else [g+'Slot2']))) if side else body
        for w in NEW:
            if side or (s,pn,w)==('Asm','Station','ChairCarton'): continue    # like the stool carton, never placed between the clamps
            t=W[pn,w]=ware(w,p)
            for n,b in(('Station',fr),('Vorrat',sup),('Werkzeug',rest)): hit(f'{s} {pn} {w}/{n}',t,b)
            q={(v.x>p[0],v.y>p[1]) for v in verts(w,p) if v.z<p[2]+.001 and fr.ray_cast(v+V((0,0,.0006)),V((0,0,-1)),.004)[0] is not None}    # low corners, then strips under the item: up-ray meets the item, down-ray meets the station, gap below 4 mm
            for i in range(-26,27):
                for j in range(-19,20):
                    v=V(p)+V((i*.01+.003,j*.01+.003,-.0005)); u=t.ray_cast(v,V((0,0,1)),.003)[0]; h=fr.ray_cast(v+V((0,0,.0006)),V((0,0,-1)),.004)[0]
                    if u is not None and h is not None: q.add((i>=0,j>=0))
            test(f'{s} {pn} {w} liegt auf',len(q)<4)
    for w in NEW:    # neighbours on the output table, all pairs
        if s=='Cut': continue
        for v in NEW: hit(f'{s} Nachbarn {w}/{v}',W['Links',w],W['Mitte',v]); hit(f'{s} Nachbarn {v}/{w} rechts',W['Mitte',v],W['Rechts',w])
    man=json.loads(((ST/'manifest-bench.json') if s=='Cut' else OP/('line-a' if s in('Sand','Asm') else 'line-b')/f'manifest-{s.lower()}.json').read_text(encoding='utf8'))['motion'][g+'Tool']; d=V(man['direction'])
    if 'workOffset' in man:
        off,l,a=V(man['workOffset']),V(man['lift']),man['amplitude']; stops=[l*q for q in(.25,.5,.75,1)]+[l.lerp(off,q/8) for q in range(1,8)]+[off+d*a*q/4 for q in range(-4,5)]
    else: lo,hi=man.get('range',[-man['amplitude'],man['amplitude']]); stops=[d*(lo+(hi-lo)*i/8) for i in range(9)]
    for i,o in enumerate(stops):
        t=tree(T,o)
        for w in NEW:
          if ('Station',w) in W: hit(f'{s} Hub {i}/{w}',t,W['Station',w])
    if s=='Paint':
        near=9
        for i in range(48):
            for w in('Chair','ChairPaint'):
                t=ware(w,pts['Station'],i*math.tau/48); hit(f'Drehteller {i*7.5} {w}',t,body)
                for j,o in enumerate(stops[-9:]): hit(f'Drehteller {i*7.5} {w}/Pistole {j}',t,tree(T,o))
            near=min([near]+[body.find_nearest(v)[3] for v in verts('Chair',pts['Station'],i*math.tau/48) if v.z>1.0])
        print('# Lackierplatz, Stuhl gedreht: kleinster Abstand zur Kabine',round(near,4))
    for w in('Chair','ChairCarton'):
        n=min((body.find_nearest(v)[3],tuple(np.round(v-V((cx,-6,0)),3))) for v in verts(w,pts['Station']) if v.z>.98); m=min((sup.find_nearest(v)[3],tuple(np.round(v-V((cx,-6,0)),3))) for v in verts(w,pts['Station'])); print('#',s,w,'Abstand Station',round(n[0],4),n[1],'Vorrat',round(m[0],4),m[1])
print('# Pruefungen',len(rep),'Fehler',bad); (ME/'check.json').write_text(json.dumps(dict(checks=len(rep),errors=bad,failed={k:v for k,v in rep.items() if v}),indent=1)); assert not bad

"""bash run.sh check.py   Collisions, tunnel, lane and turning parts of the exported GLB. Writes check.json."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
bpy.ops.wm.read_factory_settings(use_empty=True); own_={}
for f in('Auto','Plot','Saw','Sand','Asm','Paint','Pack'):
    if not(UP/f'OP_{f}.glb').exists(): print('! fehlt',f); continue
    a=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(UP/f'OP_{f}.glb'))
    for o in set(bpy.data.objects)-a: own_[o]=f; o.data.transform(o.matrix_world); o.matrix_world=M.Identity(4)
m=json.loads((ME/'manifest.json').read_text(encoding='utf8')); A={}
for o,f in own_.items():
    if f=='Auto': A.setdefault(o.name.rsplit('_',1)[0],[]).append(o)
TR={g:tree(l) for g,l in A.items()}; res=[]; bad=0
def bb(l): return np.min([bounds(o)[0] for o in l],0),np.max([bounds(o)[1] for o in l],0)
BX={g:bb(l) for g,l in A.items()}
def rec(name,n,where=''):
    global bad
    res.append(dict(check=name,hits=n)); bad+=n
    if n: print('  !',name,n,where)
def cube(x0,x1,y0,y1,z0,z1):
    v=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]; return BVHTree.FromPolygons([V(p) for p in v],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
def inside(l,lo,hi): return sum(int(((lo<v.co)&(v.co<hi)).all()) if 0 else int(all(lo[i]<v.co[i]<hi[i] for i in range(3))) for o in l for v in o.data.vertices)
# 1 goods tunnel 0.80 x 0.48 above the belt, the highest carton is 0.41; the rubber strips of the hatches are the only exception
T={'Linie aussen':(-6.84,-3.5,8.4,9.2),'Linie innen':(-33.6,-7.40,8.4,9.2),'Wende':(-34.4,-33.6,8.4,12.6),'Rueckband innen':(-33.6,-7.40,11.8,12.6),'Rueckband aussen':(-6.84,-5.95,11.8,12.6)}
for n,(a,b,c,d) in T.items():
    q=(a+.001,b-.001,c+.001,d-.001,.9015,1.38); k=cube(*q)
    for g in TR: rec(f'Tunnel {n} / {g}',len(k.overlap(TR[g]))+inside(A[g],q[0::2],q[1::2])) if k.overlap(TR[g]) or inside(A[g],q[0::2],q[1::2]) else None
    res.append(dict(check=f'Tunnel {n}',hits=0))
# 2 hall. Base = floor and floor marks: feet stand 5 mm in the floor
for o,f in own_.items():
    n=o.name.rsplit('_',1)[0]
    if f!='Plot' or n in('Base','Button','Slat') or o.name.startswith(('Yard_9398','Yard_CBCC')): continue
    t=tree([o]); 
    for g in TR:
        p=t.overlap(TR[g])
        if p: rec(f'Halle {o.name} / {g}',len(p),bb([o]) and tuple(round(c,2) for c in next(iter([sum((A[g][0].data.vertices[0].co,),V())]))))
res.append(dict(check='Halle',hits=0))
# 3 groups against each other, 4 turning parts in 12 positions
gs=sorted(TR)
# Rails, heads and their tools of one machine belong together, motion.py checks their strokes.
part=lambda a:a.replace('Beam','').replace('Ring','').split('Head')[0]
moves=lambda a:any(w in a for w in('Beam','Head','Ring'))
pair=lambda a,b:part(a)==part(b) and (moves(a) or moves(b))
def near(a,b): return (BX[a][0]<=BX[b][1]).all() and (BX[b][0]<=BX[a][1]).all()
for i,a in enumerate(gs):
    for b in gs[i+1:]:
        if near(a,b) and not pair(a,b): rec(f'Gruppen {a} / {b}',len(TR[a].overlap(TR[b])))
for g,s in m['spin'].items():      # the tools of a head turn beside their own head, the gap is made for it
    c=V(s['center']); assert (np.abs((BX[g][0]+BX[g][1])/2-c)<2e-3).all()
    vs=[];fs=[]
    for o in A[g]: k=len(vs); vs+=[v.co-c for v in o.data.vertices]; fs+=[[k+i for i in p.vertices] for p in o.data.polygons]
    n=0
    for st in range(1,12):
        R=M.Rotation(st*math.pi/24,3,s['axis'].upper()); t=BVHTree.FromPolygons([R@v+c for v in vs],fs)
        n+=sum(len(t.overlap(TR[b])) for b in TR if b!=g and not pair(b,g))
    rec(f'Drehung {g}',n)
# 5 link belt against the hand stations and the shifted chair line
for f in('Saw','Sand','Asm','Paint','Pack'):
    l=[o for o,k in own_.items() if k==f]
    for n,off in(('Hocker',(0,0,0)),('Stuhl',(1.5,10,0))):
        t=tree(l,off)
        for g in TR: 
            p=len(t.overlap(TR[g]))
            if p: rec(f'{n} {f} / {g}',p)
        res.append(dict(check=f'{n} {f}',hits=0))
# 6 heights and vehicle lane
for g,(lo,hi) in BX.items():
    if g[:4] in('TSaw','TSan','TAsm','TPai') or g.startswith(('TPack1','TPack0S')): rec(f'Hoehe {g}',int(hi[2]>(2.45 if 'Head' in g else 2.3)))
    rec(f'Boden {g}',int(lo[2]<.015))
v=[o for o in A['TPack0']]; print('# TPack0 z',round(BX['TPack0'][1][2],3)); rec('Hoehe TPack0',int(BX['TPack0'][1][2]>2.3))
lane=cube(-14.4,-9.6,-10,7.0,.05,2.4); rec('Fahrgasse',sum(len(lane.overlap(t)) for t in TR.values()))
rec('Collision-Gruppen',len(set(m['collision'])^{g for g in TR if g[-1] in'01'}))
(ME/'check.json').write_text(json.dumps(dict(errors=bad,checks=len(res),results=res),indent=0),encoding='utf8'); print('# Pruefungen',len(res),'Fehler',bad)

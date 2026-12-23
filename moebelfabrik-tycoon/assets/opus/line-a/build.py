"""bash run.sh   builds, exports, reimports and checks OP_Sand and OP_Asm."""
import sys,os; sys.dont_write_bytecode=True; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import op_sand, op_asm
G=dict(Boards=(-1.75,2,0),Kit=(-1.0,2,0),Stool=(-.35,2,0),Large=(-2.63,2,1.25),Small=(-2.63,2,.72))
rep={}; bad=0
def load(n):
    bpy.ops.import_scene.gltf(filepath=str(UP/f'OP_{n}.glb'))
    for o in bpy.data.objects: o.data.transform(o.matrix_world); o.matrix_world=M.Identity(4)
def test(what,n):
    global bad; rep[what]=n; bad+=n
    if n: print('  !',what,n)
for A,cx in(('Sand',-31.95),('Asm',-27.90)):
    g=A+'0'; bpy.ops.wm.read_factory_settings(use_empty=True); load(A); mine=list(bpy.data.objects); load('Goods')
    m=json.loads((MY/f'manifest-{A.lower()}.json').read_text(encoding='utf8'))
    test(A+' Flackern',sum(map(len,flicker(mine).values())))
    B=[bounds(o) for o in mine]; lo=np.min([b[0] for b in B],0)-(cx,-6,0); hi=np.max([b[1] for b in B],0)-(cx,-6,0); print('#',A,'Grenzen',lo.round(3),hi.round(3))
    test(A+' Baufeld',int(lo[0]<-.95 or hi[0]>2.75 or lo[1]<-.5 or hi[1]>.55 or lo[2]<-1e-4))
    al=tree(mine); body=tree(pick(g)); tool=pick(g+'Tool')
    for s,e in m['goods'].items():
        if s=='note': continue
        for k in e['accepts']: test(f'{A} {s} {k}',len(tree(pick(k),V(e['point'])-V(G[k])).overlap(al)))
    mo=m['motion'][g+'Tool']; a,b=mo['range']
    ware=[tree(pick(k),V(m['goods']['Station']['point'])-V(G[k])) for k in('Boards','Kit','Stool','Large')]
    for i in range(9):
        q=V(mo['direction'])*(a+(b-a)*i/8); t=tree(tool,q); test(f'{A} Hub {i}/8 Station',len(t.overlap(body))); test(f'{A} Hub {i}/8 Ware',sum(len(t.overlap(w)) for w in ware))
    test(A+' Vorrat',len(tree(pick(g+'Supply')).overlap(body)))
    for n in('leftHand',): # hand point lies on the wood
        h=body.ray_cast(V(m['motion'][n])+V((0,0,.05)),V((0,0,-1))); print('#',A,n,'Abstand zur Platte',round(m['motion'][n][2]-h[0].z,4))
    # goods really rest on the strips
    for k in('Boards','Kit','Stool'):
        w=min((v.co.z for o in pick(k) for v in o.data.vertices)); foot=[v.co for o in pick(k) for v in o.data.vertices if v.co.z<w+.001]; off=V(m['goods']['Station']['point'])-V(G[k])
        on=sum((r:=body.ray_cast(f+off+V((0,0,.0005)),V((0,0,-1)),.003))[0] is not None for f in foot); print('#',A,k,'Auflage',on,'/',len(foot)); test(f'{A} {k} liegt nicht auf',int(on==0))
print('# Pruefungen',len(rep),'Fehler',bad); (MY/'check.json').write_text(json.dumps(dict(errors=bad,checks=rep),indent=1)); assert not bad

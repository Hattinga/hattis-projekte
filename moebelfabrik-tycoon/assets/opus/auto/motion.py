"""bash run.sh motion.py   Moves every tool head through its work and looks for parts that touch. Same strokes as op01-machine.luau."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(UP/'OP_Auto.glb')); A={}
for o in list(bpy.data.objects):
    if o.type=='MESH': o.data.transform(o.matrix_world); o.matrix_world=M.Identity(4); A.setdefault(o.name.rsplit('_',1)[0],[]).append(o)
def tr(gs,d):
    vs=[];fs=[]
    for g in gs:
        for o in A[g]: k=len(vs); vs+=[v.co+d for v in o.data.vertices]; fs+=[[k+i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(vs,fs)
# kind: (largest move along x, moves down). Wood is .17 m high, furniture and cartons .21 to .41.
W=dict(Saw=(.54,(-.5,)),Sand=(.25,(-.42,-.50)),Asm=(.06,(-.11,-.45)),Paint=(.35,(-.03,-.30)),Pack=(.36,(-.17,-.19)))
bad=0
for n,(sx,zs) in W.items():
    g=f'T{n}0'; own_=[k for k in A if k.startswith(g+'Head')]; still=[k for k in A if not k.startswith((g+'Head',g+'Beam'))]
    rest=tr(still,V())
    for z in (0,*[q*i/4 for q in zs for i in(1,2,3,4)]):
        for x in((-sx,0,sx) if z in(0,*zs) or n!='Saw' else(-sx,sx)):
            h=tr(own_,V((x,0,z))).overlap(rest)
            if h: bad+=1; print('! ',n,'head x',x,'z',round(z,2),len(h))
        b=[(i,j) for i,j in tr([g+'Beam'],V((0,0,z))).overlap(rest)]
        near=set()
        for k in still:
            if k!=g and tr([g+'Beam'],V((0,0,z))).overlap(tr([k],V())): near.add(k)
        if near: bad+=1; print('! ',n,'beam z',round(z,2),near)
        if b and z==0: print('  ',n,'beam on its rails',len(b))
r=[k for k in A if not k.startswith('TPack1Ring')]; c=V((-32.16,8.8,1.25)); T=tr(r,V())
for i in range(24):
    R=M.Rotation(i*math.pi/12,3,'X'); vs=[];fs=[]
    for o in A['TPack1Ring']: k=len(vs); vs+=[R@(v.co-c)+c for v in o.data.vertices]; fs+=[[k+q for q in p.vertices] for p in o.data.polygons]
    h=BVHTree.FromPolygons(vs,fs).overlap(T)
    if i in(0,6,9): print('   ring',i*15,len(h))
for z in(0,-.24,-.48):
    h=tr(['TSaw1Head','TSaw1HeadSpinA'],V((0,0,z))).overlap(tr([k for k in A if not k.startswith('TSaw1Head')],V())); print('   saw 2',z,len(h))
print('RESULT',bad,'BAD')

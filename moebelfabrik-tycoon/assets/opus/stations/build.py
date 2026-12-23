"""blender -b --factory-startup -t 2 --python-exit-code 1 -P build.py   builds, exports and checks all three assets."""
import sys, os; sys.dont_write_bytecode=True; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import op_bench, op_saw   # each module builds on import
import op_goods; reset(); op_goods.build()
def load(n): 
    bpy.ops.import_scene.gltf(filepath=str(UP/f'OP_{n}.glb'))
    for o in bpy.data.objects: o.data.transform(o.matrix_world); o.matrix_world=M.Identity(4)
def hit(a,b,what):
    n=len(a.overlap(b)); print('#',what,'Schnitte',n); return n
bad=0; bpy.ops.wm.read_factory_settings(use_empty=True); load('Bench'); load('Goods')
fixed=tree(pick('Cut0','Cut0Slot0','Cut0Slot1','Cut0Slot2','Cut0Supply','Cut0Tool'))
for s,p in(('Bench',(-36,-6,1.01)),('Output',(-34.15,-6,.85))):
    bad+=hit(tree(pick('Large'),V(p)-V((-2.63,2,1.334))),fixed,s+' Large')
    for dx in(-.16,.16): bad+=hit(tree(pick('Small'),V(p)+V((dx,0,0))-V((-2.63,2,.804))),fixed,f'{s} Small {dx}')
m=json.loads((HERE/'manifest-bench.json').read_text(encoding='utf8'))['motion']['Cut0Tool']; body=tree(pick('Cut0'))
for a in(-1,-.5,0,.5,1): bad+=hit(tree(pick('Cut0Tool'),V(m['direction'])*a*m['amplitude']),body,f'Handsaege Hub {a}')
bad+=hit(tree(pick('Cut0Supply')),body,'Vorrat'); bad+=hit(tree([bpy.data.objects[n] for n in bpy.data.objects.keys() if n.startswith('Cut0Slot')]),body,'Faecher')
for g,e in(('Large',.58),('Small',.28)):
    for k,sx in(('Oak',(e,.372,.16)),('OakDark',None),('Steel',(.362 if e>.5 else .188,.38,.168))):
        lo,hi=bounds(bpy.data.objects[f'{g}_{k}']); print('#',g,k,np.round((lo+hi)/2,4),np.round(hi-lo,4))
        if sx: assert np.abs(hi-lo-sx).max()<1e-3 and np.abs((lo+hi)/2-(-2.63,2,1.334 if e>.5 else .804)).max()<1e-3
bpy.ops.wm.read_factory_settings(use_empty=True); load('Saw'); st=tree(pick('Saw')); wk=tree(pick('SawWork'))
for q in(0,.3,.6): bad+=hit(tree(pick('SawDoor'),(0,0,q)),st,f'Tuer {q}')
for dx,dz in((0,0),(0,.09),(-.1,.09),(.1,.09)): hit(tree(pick('SawHead'),(dx,0,dz)),st,f'Kopf {dx},{dz} (Haube und Schienen erlaubt)'); bad+=hit(tree(pick('SawBlade'),(dx,0,dz)),st,f'Blatt {dx},{dz}'); bad+=hit(tree(pick('SawBlade'),(dx,0,dz)),wk,f'Blatt-Werkstueck {dx},{dz}')
bad+=hit(wk,st,'Werkstueck'); print('# Fehler',bad)

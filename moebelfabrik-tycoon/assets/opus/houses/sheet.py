"""Type sheet: every type side by side on its own plot. Also a quick geometry check."""
import bpy,sys,random
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from common import *
bpy.ops.wm.read_factory_settings(use_empty=True)
rot=float(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else 0
names=list(HOMES)+list(SHOPS);N=4
import hkit
k=Kit();tot={}
for i,n in enumerate(names):
    hkit.TALLY={};j=Kit();col,row=i%N,i//N
    with j.at(col*25,-row*30,0,rot):make(j,n,variant(n,i+3,random.Random(i*7+2)),random.Random(i+5))
    tot[n]=count(j)
    for c,f in j.faces.items():k.faces.setdefault(c,[]).extend(f)
    print('   ',sorted(hkit.TALLY.items(),key=lambda t:-t[1])[:11])
    bad=flicker(j)
    print(n,tot[n],'coplanar',len(bad),[(a,b,[round(x,2) for x in p]) for a,b,p in bad[:6]])
for o in objects(k,'Sheet'):bpy.context.scene.collection.objects.link(o)
box=Kit();box.box('Stone',40,-15,-.3,500,400,.28);[bpy.context.scene.collection.objects.link(o) for o in objects(box,'Base')]
light();sc=bpy.context.scene
x=33
cam=camera((x,-150,88),(x,-29,0),47) if '--big' not in sys.argv else camera((x-20,-60,14),(x-20,0,3),40)
view=[('Typenblatt' if rot==0 else f'_back{int(rot)}',cam)]
if 'norender' in sys.argv:sys.exit()
only=sys.argv[-1].split(',') if sys.argv[-1].startswith('_') or sys.argv[-1].startswith('Typ') else None
for n,c in view:
    if only and n not in only:continue
    render(n,c,flip=False)

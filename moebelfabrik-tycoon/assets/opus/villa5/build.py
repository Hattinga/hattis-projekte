"""bash run.sh   builds, exports, reimports OP_Villa5 and writes manifest.json."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
reset(); import villa,extras; villa.base(); villa.house(); extras.build(); cull()
sp=lib.flicker; lib.flicker=lambda obs:{k:v for k,v in sp(obs).items() if k[0][-6:]!=k[1][-6:]}   # same colour, same plane cannot flicker
finish('Villa5','local',14000,dict(collision=BOX,anchors=ANCH,buildOrder=G0,replaces=[]))
a=ME/'manifest-villa5.json'; m=json.loads(a.read_text(encoding='utf8')); m['cells']={}
for n,o in m['objects'].items():
    if n.endswith('_4CC3E0'): o['transparency']=.2
for g in G0:
    q=[(np.array(o['center']),np.array(o['size'])/2) for n,o in m['objects'].items() if n.rsplit('_',1)[0]==g]; lo,hi=np.min([c-s for c,s in q],0),np.max([c+s for c,s in q],0)
    m['cells'][g]=dict(origin=[dict(Statue=SX,Board=BX).get(g,0),0,0],min=np.round(lo,3).tolist(),max=np.round(hi,3).tolist(),size=np.round(hi-lo,3).tolist(),meshes=len(q),triangles=m['groups'][g])
(ME/'manifest.json').write_text(json.dumps(m,indent=1),encoding='utf8'); a.unlink(); print('#',{g:(c['meshes'],c['triangles'],c['size']) for g,c in m['cells'].items()}); assert len(m['objects'])<=90,len(m['objects'])

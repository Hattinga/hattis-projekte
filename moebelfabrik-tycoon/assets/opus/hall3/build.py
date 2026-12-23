"""bash run.sh   builds, exports, reimports OP_Hall3 and writes manifest.json."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
reset(); import hall,store,pal; hall.build(); store.build(); G=set(p.parts); p.cull({g:{g} for g in G}); take(); move=pal.build()
sp=lib.flicker; lib.flicker=lambda obs:{k:v for k,v in sp(obs).items() if k[0][-6:]!=k[1][-6:]}   # same colour, same plane cannot flicker
finish('Hall3','plot',24000,dict(collisionFormat='[x,y,width,depth,height,bottom]',collision=COLL,anchors=ANCH,move=move,hall2Shift=[DX,0],hall2Reuse=['H2Base','H2Left','H2Back','H2Roof','H2Gate','H2Lights','H2Shelf'],lineShift=LINES,replaces=['H2Front (nur Halle 3)','H2Right (nur Halle 3)']))
a=ME/'manifest-hall3.json'; m=json.loads(a.read_text(encoding='utf8')); gs=sorted(m['groups']); m['frames']={g:'plot' for g in gs}
for o in m['objects'].values(): o['frame']='plot'
(ME/'manifest.json').write_text(json.dumps(m,indent=1),encoding='utf8'); a.unlink(); t=m['groups']
print('# ZWalls+ZRoof',t['ZWalls']+t['ZRoof'],'Meshes',len(m['objects'])); assert t['ZWalls']+t['ZRoof']<=6000
print('# zu gross',{g:n for g,n in t.items() if n>2500}); assert max(t.values())<=2500

"""bash run.sh   builds, exports, reimports OP_Market4 and writes manifest.json."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
reset(); import market,shop; market.build(); p.cull({g:{g} for g in set(p.parts)}); take(); shop.build()
sp=lib.flicker; lib.flicker=lambda obs:{k:v for k,v in sp(obs).items() if k[0][-6:]!=k[1][-6:]}   # same colour, same plane cannot flicker
finish('Market4','plot',14000,dict(collisionFormat='[x,y,width,depth,height,bottom]',collision=COLL,anchors=ANCH,buildOrder=['KBase','KWalls','KRoof','KLights','KShelf','KTill','KDesk',*[f'KShow{i}' for i in range(1,9)],'KOrder'],pathWith='KBase',replaces=[]))
a=ME/'manifest-market4.json'; m=json.loads(a.read_text(encoding='utf8')); m['frames']={g:'plot' for g in sorted(m['groups'])}
for o in m['objects'].values(): o['frame']='plot'
(ME/'manifest.json').write_text(json.dumps(m,indent=1),encoding='utf8'); a.unlink(); t=m['groups']
print('# KWalls+KRoof',t['KWalls']+t['KRoof'],'Podest',max(t[f'KShow{i}'] for i in range(1,9)),'Meshes',len(m['objects'])); assert t['KWalls']+t['KRoof']<=4000 and max(t[f'KShow{i}'] for i in range(1,9))<=250

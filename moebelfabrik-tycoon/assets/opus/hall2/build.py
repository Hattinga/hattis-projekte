"""bash run.sh   builds, exports, reimports OP_Hall2 and writes manifest.json."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
reset(); import hall,gear; hall.build(); gear.build()
sp=lib.flicker; lib.flicker=lambda obs:{k:v for k,v in sp(obs).items() if k[0][-6:]!=k[1][-6:] and not(k[0][:8]!=k[1][:8] and 'H2Jack' in k[0]+k[1])}   # same colour, same plane cannot flicker
gs=sorted({g for g,_ in groups})
finish('Hall2','plot',26000,dict(frames={g:FRAME.get(g,'plot') for g in gs},collisionFormat='[x,y,width,depth,height,bottom]',collision=COLL,anchors=ANCH,lineShift=list(SHIFT),replaces=[]))
a=ME/'manifest-hall2.json'; m=json.loads(a.read_text(encoding='utf8'))
for n,o in m['objects'].items(): o['frame']=m['frames'][n.rsplit('_',1)[0]]
(ME/'manifest.json').write_text(json.dumps(m,indent=1),encoding='utf8'); a.unlink()
t=m['groups']; h=sum(t[k] for k in('H2Base','H2Left','H2Right','H2Front','H2Back','H2Roof','H2Gate','H2Lights')); print('# Halle',h)
assert h<=12000 and max(t['H2Shelf'],t['H2Rack'],t['H2Jack0'],t['H2Jack1'])<=2500 and t['TOffice1']<=1500

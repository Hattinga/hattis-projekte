"""bash run.sh   builds, exports, reimports OP_Hall4 and writes manifest.json."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
reset(); import hall; hall.build(); p.cull({g:{g} for g in set(p.parts)}); take()
ANCH['route']=dict(vehicle='Lift2',unit='Meter auf dem Hof',heading='0 = +y, 90 = -x (links)',loadAhead=LOAD,carry=.30,
    lane=LANE,alley=ALLEY,exit=[EXIT,ALLEY],storeAisle=-20.5,truckLane=TRUCK,hold=dict(point=[HOLD,ALLEY],heading=-90,note='Hier oder am Ziel warten, solange ein Lkw zwischen y -16 und 14 faehrt. Drehen auf lane und in der Ecke braucht die Lkw-Spur'),
    points=[[EXIT,-20.5],[EXIT,ALLEY],[LANE,ALLEY]],
    stops={n:dict(pallet=[x,y,z],lift=[round(x+LOAD,2),y],heading=90,task=t,way=way(y)) for n,(x,y,z,t) in STOPS.items()},
    note='points = Hinweg ab Lagergasse, danach [lane, y des Ziels], dort auf 90 Grad drehen und gerade einfahren. way = dieselben Ecken vom Ziel zum Lager, wie in wm02-lift.luau. In jeder Ecke auf der Stelle drehen, Last erst nach dem letzten Drehen heben')
sp=lib.flicker; lib.flicker=lambda obs:{k:v for k,v in sp(obs).items() if k[0][-6:]!=k[1][-6:]}   # same colour, same plane cannot flicker
finish('Hall4','plot',5000,dict(collisionFormat='[x,y,width,depth,height,bottom]',collision=COLL,anchors=ANCH,shift=list(SHIFT),hall2Reuse=REUSE,lineShift=LINES,replaces=['H2Front (nur Halle 4)','H2Right (nur Halle 4)']))
a=ME/'manifest-hall4.json'; m=json.loads(a.read_text(encoding='utf8')); m['frames']={g:'plot' for g in sorted(m['groups'])}
for o in m['objects'].values(): o['frame']='plot'
(ME/'manifest.json').write_text(json.dumps(m,indent=1),encoding='utf8'); a.unlink(); assert max(m['groups'].values())<=2500

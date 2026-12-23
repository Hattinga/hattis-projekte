"""bash run.sh render.py <waren rueck flach nah palette hand>   Light, floor and pallets as in ../r2vehicles/render.py"""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
ME=Path(__file__).resolve().parent; sys.path[:0]=[str(ME.parent/'r2vehicles')]
import render as R
from render import *
ME=Path(__file__).resolve().parent; G7=rd(ME/'manifest-goods7.json'); OLD=rd(ME.parent/'r3goods/manifest-goods6.json'); FITS={k:.29/c['size'][0] for m in(OLD,G7) for k,c in m['cells'].items()}
for k in('SofaCarton','VitrineCarton'): GOODS[k]=('OP_Goods6',tuple(OLD['cells'][k]['origin']))
for k,c in G7['cells'].items(): GOODS[k]=('OP_Goods7',tuple(c['origin']))
def paint():     # game colours and transparency instead of the materials in the file
    for k in G7['cells']:
        [bpy.data.objects.remove(o) for o in goods(k,T(0,0))]
        for q in cache[k]: e=G7['objects'][q.name.split('.')[0]]; q.data.materials.clear(); q.data.materials.append(mat(e['hex']+('G' if e['transparency'] else ''),e['color'],e['transparency'],e['material']))
def full(X,step=None,kinds=('BedCarton','DresserCarton'),count=12):
    "24 units: two units side by side per package, four packages a layer, as onPallet in wm02-quad.luau"
    goods('Pallet',X); h=step or max((G7['cells'].get(k) or OLD['cells'][k])['size'][2]*FITS[k] for k in kinds)+.0005
    for n in range(count):
        k=kinds[(n+n//4)%len(kinds)]
        for d in(-.16,.16): goods(k,X@M.Translation(((n%2-.5)*.61+d,(n//2%2-.5)*.4,.1457+n//4*h))@M.Scale(FITS[k],4))
if __name__=='__main__':
  for v in sys.argv[sys.argv.index('--')+1:]:
    s=fresh(); paint(); R.ME=ME; S=('Kit','Sanded','','Paint','Carton'); XS=(-1.55,-.80,-.15,.42,1.0)
    if v in('waren','rueck'):
        r=180 if v=='rueck' else 0
        for g,y in(('Dresser',.85),('Bed',0)): [goods(g+q,T(x,y,r)) for q,x in zip(S,XS)]
        goods('ClosetPaint',T(1.65,.85,r)); goods('ClosetCarton',T(1.65,0,r)); shoot(s,v,(.25,-3.4,1.9),(.10,.33,.22),33)
    if v=='flach': [goods(k,T(x,y)) for k,x,y in(('BedKit',-.68,0),('BedSanded',0,0),('ClosetKit',.68,0),('DresserKit',-.68,.55),('DresserSanded',0,.55),('ClosetSanded',.68,.55))]; shoot(s,v,(0,-1.9,1.75),(0,.22,.03),42)
    if v=='nah': [goods(k,T(x,0,20)) for k,x in(('Bed',-.85),('BedPaint',-.28),('Dresser',.28),('DresserPaint',.85))]; shoot(s,v,(0,-2.6,1.05),(0,0,.24),40)
    if v=='palette': full(T(-1.0,0,20),None,('BedCarton','SofaCarton','DresserCarton','VitrineCarton')); full(T(.75,.3,20),None,('BedPaint','DresserPaint'),4); person(T(2.0,-.2,-10)); shoot(s,v,(0,-5.2,2.0),(.35,0,.65),46)
    if v=='hand':
        for i,k in enumerate(('BedKit','BedSanded','BedPaint','DresserPaint','BedCarton','DresserCarton')):
            x=(i-2.5)*.95; person(T(x,0,-15)); sc_=1 if k.endswith(('Kit','Sanded')) else FITS[k]
            for d in((0,) if sc_==1 else(-.16,.16)): goods(k,T(x,0,-15)@M.Translation((d,-.42,.70))@M.Scale(sc_,4))
        shoot(s,v,(0,-7.6,1.9),(0,0,.75),46)

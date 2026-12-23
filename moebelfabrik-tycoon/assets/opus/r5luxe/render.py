"""bash run.sh render.py <moebel abstand nah kartons modul spieler schild>   At most two views per run. Light and floor as in ../r2vehicles/render.py"""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
ME=Path(__file__).resolve().parent; OP=ME.parent; sys.path[:0]=[str(OP/'r2vehicles')]
import render as R
from render import *
ME=Path(__file__).resolve().parent; LX=rd(ME/'manifest-luxe8.json'); AU=rd(OP/'auto/manifest.json'); NAMES=('Table','Closet','Sofa','Vitrine','Bed','Dresser')
SER=dict(Table=('Goods4','truck'),Closet=('Goods5','r2vehicles'),Sofa=('Goods6','r3goods'),Vitrine=('Goods6','r3goods'),Bed=('Goods7','r4goods'),Dresser=('Goods7','r4goods')); OBJ=dict(LX['objects'])
for k,c in LX['cells'].items(): GOODS[k]=('OP_Luxe8',tuple(c['origin']))
for n,(f,d) in SER.items():
    m=rd(OP/d/f'manifest-{f.lower()}.json')
    for q in('Paint','Carton'): GOODS[n+q]=('OP_'+f,tuple(m['cells'][n+q]['origin'])); OBJ|={o:e for o,e in m['objects'].items() if o.rsplit('_',1)[0]==n+q}
def put(k,X):     # game colours instead of the materials in the file
    new=k not in cache; r=goods(k,X)
    if new:
        for q in cache[k]+r:
            e=OBJ.get(q.name.split('.')[0])
            if e: q.data.materials.clear(); q.data.materials.append(mat(q.name.split('.')[0][-6:]+('G' if e['transparency'] else ''),e['color'],e['transparency'],e['material']))
    return r
def auto(keep,X=M.Identity(4)): return glb('OP_Auto',X,AU['objects'],keep=lambda n:keep(n.rsplit('_',1)[0]))
def carton(k,x,y,z,s=1): put(k,T(x,y)@M.Translation((0,0,z))@M.Scale(s,4))
if __name__=='__main__':
  for v in sys.argv[sys.argv.index('--')+1:]:
    s=fresh(); R.ME=ME
    if v=='moebel':
        for i,n in enumerate(NAMES): put(n+'Lux',T(-1.75+.7*i,0,14)); put(n+'Paint',T(-1.75+.7*i,.75,14))
        shoot(s,v,(0,-3.9,1.75),(0,.33,.22),34)
    if v=='nah':
        for i,n in enumerate(('Sofa','Bed','Dresser','Table','Vitrine','Closet')): put(n+'Lux',T(-.62+.62*(i%3)+.1*(i//3),.60*(i//3),16))
        shoot(s,v,(0,-2.35,1.35),(.03,.28,.24),40)
    if v=='abstand':     # market sample from 5 m at eye level
        for i,n in enumerate(NAMES): put(n+'Lux',T(-2.4+.86*i,0,14)); put(n+'Paint',T(-1.93+.86*i,.05,14))
        shoot(s,v,(0,-5,1.45),(0,0,.25),33)
    if v=='kartons':
        for i,n in enumerate(NAMES): put(n+'LuxCarton',T(-1.45+.58*i,0,12)); put(n+'Carton',T(-1.45+.58*i,1.5,12))
        for i in range(8): carton(NAMES[i%6]+'LuxCarton',2.1+.45*(i%2),.1+.45*(i//2%2),i//4*.5975)
        person(T(3.35,.35,-15)); shoot(s,v,(.6,-5.0,2.3),(.85,.4,.45),33)
    if v in('modul','spieler'):
        auto(lambda g:g.startswith(('TPack','TPaint','TLink'))); C=V(AU['spin']['TPack0SpinA']['center']); put('LuxModule',T(-30.5,8.8))
        for k,c in LX['cells']['MaxBadge']['mounts'].items():
            if k in('TPack0','TPaint0'): put('MaxBadge',M.Translation(c['plot']))
        carton('TableCarton',-30.5,8.8,.9); carton('TableLuxCarton',-32.98,8.8,.9); carton('TableLuxCarton',-33.8,8.8,.9); person(T(-29.4,6.6,20))
        shoot(s,v,*(((-36.2,4.0,3.0),(-31.6,8.9,1.15),32) if v=='modul' else ((-30.9,3.3,1.5),(-31.5,8.8,1.25),26)))
    if v=='schild':
        auto(lambda g:g.startswith(('TSaw','TSand','TAsm','TPaint','TPack')))
        for c in LX['cells']['MaxBadge']['mounts'].values(): put('MaxBadge',M.Translation(c['plot']))
        put('LuxModule',T(-30.5,8.8)); person(T(-23.9,6.9)); shoot(s,v,(-22.4,2.9,1.6),(-24.0,8.8,1.35),24)

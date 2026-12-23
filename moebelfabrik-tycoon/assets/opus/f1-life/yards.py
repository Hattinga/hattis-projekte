"""D4: the five decorative factories. Local frame as in houses/landmarks.py: hall x -21..15, y -9..17,
docks at x -17, -8.5, 0 on the front (-y), office x 12.5..25.5, y -14..2. Slab 59 x 45 m, drive in at x -5..5."""
from things import *
_van=None
def van(x,y,a,paint):
    global _van
    if _van is None: _van=lib('opus/street/OP_Cars.blend',lambda n:n.startswith('Van_'))
    M={'22303B':INK}
    with at(x,y,.02,a):
        for o in _van:
            h=o.name.split('_')[-1]; r,g,b_=[int(h[i:i+2],16) for i in(0,2,4)]; s=max(r,g,b_)-min(r,g,b_)
            c=paint if 'Body' in o.name and o.name==max((q for q in _van if 'Body' in q.name),key=lambda q:len(q.data.polygons)).name else INK if max(r,g,b_)<100 else WATER if b_>r+25 else RED if r>150 and g<110 else CREAM if min(r,g,b_)>200 else ZINC
            vs=[o.matrix_basis@v.co for v in o.data.vertices]; put(P,c,vs,[tuple(p.vertices) for p in o.data.polygons])
        hull('Van',0,0,2.0,4.9,2.1)
def lift(x,y,a,kind='box'):
    "Forklift with a pallet on the forks."
    forklift(x,y,a)
    with at(x,y,0,a):
        if kind=='timber': timber(0,-1.55,3,.8,2,0,.13,False)
        else: load(kind,0,-1.5,.13,0,False)
def lanes(z=.022):
    for d in(-17,-8.5,0): lines([(d-1.95,d-1.83,-19.5,-11.2),(d+1.83,d+1.95,-19.5,-11.2)],CREAM,z)
    lines([(-21.3,-21.15,-20,-11.2)],GOLD,z)
def edge(front=True,back=False):
    "Fence along the side of the yard and in front, open at the drive."
    p=[(-29.3,22.2),(-29.3,-22.2)]+([(-7.6,-22.2)] if front else []); fence(p,1.6)
    if back: fence([(-29.3,22.2),(12,22.2)],1.6)
def bale(x,y,z=0,h=True):
    b(WOOD,x,y,z+.5,1.5,1.05,.98,.05)
    for s in(-.4,.4): b(INK,x+s,y,z+.5,.05,1.09,1.01)
def y2():
    lanes(); edge()
    with at(-17,-11.0): truck(BLUE)
    with at(-8.5,-11.0): truck(CREAM,'flat',cargo=lambda:container(RED,6,1.12,180,0,-3.12,False))
    container(PETROL,6,x=-27.9,y=11.6); container(RED,6,x=-27.9,y=18.2); container(GOLD,6,2.56,0,-27.9,11.6); container(BLUE,12,x=-11,y=20.2,a=90); container(RED,6,x=-.6,y=20.2,a=90)
    hatch(-28.9,-25.6,-19.4,-8.4)
    for i,k in enumerate(('box','drum','box','bag')): load(k,-27.3+.1*(i%2),-9.8-2.6*i)
    lift(-23.4,-13.2,-70); bikes(9,-10.0,4,(BLUE,None,RED)); shelter(27.2,5.4,-90,c=BLUE)
    cat(-28.3,10.2,5.12)
def cat(x,y,z):
    "Egg: a cat asleep on the container stack."
    with at(x,y,z,30):
        import parks; parks.egg('Cat')
        post(P,WOOD,0,0,0,.2,.32,9,.8); post(P,CREAM,0,0,.2,.22,.12,6); post(P,WOOD,.25,-.2,.02,.3,.15,7,.8)
        for s in(-1,1): post(P,WOOD,.25+s*.08,-.2,.28,.4,.05,4,.2)
        cyl(P,GRAIN,(-.3,0,.06),(.02,-.36,.06),.05,5)
def y3():
    lanes(); edge()
    with at(-17,-11.0): truck(PETROL)
    with at(-8.5,-11.0): truck(RED)
    with at(-26.2,-9.0): truck(GOLD,'open',cargo=lambda:[load('box',s*.6,-.8-1.25*i,1.12,90,False,3-(i+s)%2) for i in range(4) for s in(-1,1) if (i,s) not in((0,1),(1,1))])
    lift(-22.6,-10.4,-90); hatch(-23.9,-21.9,-17.4,-12.6)
    for i in range(3): load(('box','box','bag')[i],-22.9,-13.6-1.4*i,0,90,True,(2,1,2)[i])
    skip(PETROL,(GRAIN,OAK,CREAM),-27.6,13.4); container(BLUE,6,x=-27.8,y=19.1); shelter(9,-10.8); bikes(28.4,-2.5,4,(GOLD,None,BLUE),90)
    for i in range(4): load(('box','drum','bag','box')[i],-15+3.2*i,20.6,0,0,True,2+(i==3))
def y4():
    lanes(); edge()
    with at(-17,-11.0): truck(RED,'flat',cargo=lambda:[timber(s*.58,-3.1,5.6,1.05,4,90,1.12,False) for s in(-1,1)])
    with at(-8.5,-11.0): truck(CREAM)
    for i in range(3): logs(-26.9,10.2+3.3*i,4.2,(3,4,3)[i])
    for i in range(3): timber(-26.7,-9.6-3.0*i,4,1.7,(4,3,5)[i])
    lift(-22.8,-19.6,0,'timber')
    for i in range(2): timber(-15+5.6*i,20.4,4.6,1.7,(5,3)[i])
    post(P,OAK,1.5,20.2,0,1.3,1.9,10,.12); hull('Sawdust',1.5,20.2,2.6,2.6,.9)
    shelter(27.2,5.4,-90,c=RED); bikes(9,-10.0,4,(RED,GOLD))
def y5():
    lanes(); edge()
    with at(-8.5,-11.0): truck(GOLD)
    van(-26.6,-19.0,180,CREAM);
    skip(BLUE,(CREAM,WATER,ZINC),-27.6,10.6); skip(PETROL,(OAK,GRAIN,WOOD),-27.6,16.6)
    for i in range(3):
        for j in range(3-i): bale(-27.4,-8.4-1.12*(j+i*.5),i*1.0)
    hull('Bales',-27.4,-9.5,1.5,3.4,2)
    for i in range(3): load(('ibc','box','drum')[i],-25.2,-8.4-1.2*i)
    lift(-20.8,-12.6,-40); hatch(-24.4,-21.6,-14.6,-12.2); container(RED,6,x=-13,y=20.1,a=90); container(PETROL,6,x=-6.4,y=20.1,a=90)
    shelter(9,-10.8,c=GOLD); bikes(28.4,-2.5,4,(None,RED,PETROL),90)
def y6():
    lanes(); edge()
    with at(-8.5,-11.0): truck(GOLD)
    with at(-26.1,-8.6): truck(PETROL,'tank')
    with at(-22.9,-10.4): b(ZINC,0,0,.6,.7,.6,1.2,.05); b(RED,0,-.31,.8,.4,.03,.3); cyl(P,INK,(-.3,0,.5),(-1.8,.9,.12),.07,6); hull('Pump',0,0,.7,.6,1.2)
    hatch(-29,-26.2,8.4,16.4)
    for i in range(4):
        for j in range(2): load('ibc' if (i+j)%3 else 'drum',-28.3+1.45*j,9.4+2.0*i)
    lift(-22.9,-15.6,150,'drum'); container(BLUE,6,x=-27.8,y=19.6); container(CREAM,6,x=-15,y=20.1,a=90); container(GOLD,6,x=-8.4,y=20.1,a=90)
    # pipe rack
    with at(1.4,20.2):
        for s in(-1.6,1.6):
            for t in(-.55,.55): b(STEEL,s,t,.8,.1,.1,1.6)
            for z in(.35,1.05): b(STEEL,s,0,z,.1,1.2,.1)
        for z in(.5,1.2):
            for i in range(4): cyl(P,(ZINC,BLUE,ZINC,RED)[i],(-2.4+.1*i,-.4+.27*i,z),(2.3+.1*i,-.4+.27*i,z),.11,6)
        hull('PipeRack',0,0,4.8,1.3,1.6)
    shelter(27.2,5.4,-90); bikes(9,-10.0,4,(PETROL,None,None,RED))
def yards():
    for i,f in((2,y2),(3,y3),(4,y4),(5,y5),(6,y6)):
        _,x,y,a=net['sites'][i]; yield f'Factory{i}',x,y,a,f

"""Strassenmoebel. Ursprung am Boden, Vorderseite nach -Y, F = Tiefe der Fuesse unter dem Boden."""
from geo import *
F=.22; g='Set'
def lamp():
    "Ausleger nach +X"
    lathe('Set','Dark',[(.19,-F),(.19,.62),(.105,.78),(.07,6.55)],seg=8,cap=(0,0))
    tube('Set','Dark',[(0,0,6.5),(.1,0,6.86),(.42,0,7.06),(.95,0,7.1)],.062,6,cap=(1,0))
    vs=[(.8,-.12,7.02),(1.0,-.21,6.98),(1.72,-.18,6.98),(1.8,-.09,7.0),(1.8,.09,7.0),(1.72,.18,6.98),(1.0,.21,6.98),(.8,.12,7.02)]
    n=8; top=[(1.3+(x-1.3)*.86,y*.72,z+.17) for x,y,z in vs]
    put('Set','Dark',vs+top,[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
    c=[(1.05,-.13),(1.66,-.12),(1.66,.12),(1.05,.13)]; prism('Lamp','Neon',c,6.935,6.99,caps=(1,0))
def pole(h,col='Silver',r=.04): lathe(g,col,[(r,-F-.1),(r,h)],seg=6,cap=(0,1))
def ngon(n,r,ph=0,z=0): return [(r*cos(ph+tau*i/n),z+r*sin(ph+tau*i/n)) for i in range(n)]
def plate(col,poly,y=-.045,t=.03): prism(g,col,poly,y-t,y,'xz')
def face(col,poly,y=-.086):
    "flache Auflage, Front -Y, Kontur gegen den Uhrzeiger von vorn"
    p=ccw([tuple(q) for q in poly]); put(g,col,[(x,y,z) for x,z in p],[tuple(range(len(p)))])
def rc(x,z,w,h): return [(x-w/2,z-h/2),(x+w/2,z-h/2),(x+w/2,z+h/2),(x-w/2,z+h/2)]
def sign(kind):
    h=2.35; pole(h+.42)
    if kind=='Stop': plate('White',ngon(8,.43,pi/8,h)); face('Red',ngon(8,.375,pi/8,h))
    if kind=='Yield': plate('Red',ngon(3,.52,-pi/2,h+.05)); face('White',ngon(3,.31,-pi/2,h+.05))
    if kind=='Priority': plate('White',ngon(4,.47,0,h)); face('Yellow',ngon(4,.35,0,h))
    if kind=='Zebra':
        plate('Blue',rc(0,h,.74,.74)); face('White',[(-.3,h-.27),(.3,h-.27),(0,h+.29)])
        for x in(-.13,0,.13): face('Dark',rc(x,h-.19,.06,.11),-.098)
        face('Dark',ngon(6,.045,0,h+.07),-.098); face('Dark',[(-.035,h-.1),(.035,h-.1),(.045,h+.02),(-.045,h+.02)],-.098)
    if kind=='DeadEnd':
        plate('Blue',rc(0,h,.74,.74)); face('White',rc(0,h-.09,.13,.42)); face('Red',rc(0,h+.2,.42,.14))
    if kind=='Bus':
        plate('Blue',rc(0,h,.74,.74)); face('White',rc(0,h+.02,.5,.4))
        for x in(-.15,0,.15): face('Dark',rc(x,h+.08,.11,.13),-.098)
        for x in(-.14,.14): face('Dark',[(x+a,b) for a,b in ngon(6,.06,0,h-.19)],-.098)
def sign_curve(q=1):
    "Pfeile zeigen von vorn gesehen nach rechts (q=1) oder links (q=-1)"
    for x in(-.5,.5):
        with at_((x,0,0)): pole(1.2)
    plate('White',rc(0,1.1,1.5,.5))
    for x in(-.5,0,.5):
        face('Red',[(q*(x+a),1.1+b) for a,b in((-.2,-.23),(.02,-.23),(.2,0),(-.02,0))]); face('Red',[(q*(x+a),1.1+b) for a,b in((-.02,0),(.2,0),(.02,.23),(-.2,.23))])
def nameplate(a1,a2):
    "zwei leere blaue Schilder, Winkel relativ"
    pole(2.72,'Dark')
    for a,z in((a1,2.36),(a2,2.6)):
        with at_((0,0,z),a): box(g,'Blue',(.62,0,0),(1.12,.035,.2)); box(g,'White',(.62,0,0),(1.16,.025,.24))
def bench(back=True):
    for x in(-.68,.68):
        prism(g,'Dark',[(-.24,-F),(-.16,-F),(-.13,.36),(.12,.36),(.2,-F),(.28,-F),(.2,.42),(.3,.86),(.24,.88),(.13,.43),(-.24,.43)],x-.03,x+.03,'yz')
    for y in(-.17,0,.15): box(g,'Wood',(0,y,.46),(1.7,.14,.05))
    for y,z in((.215,.62),(.26,.8)): box(g,'Wood',(0,y-.045,z),(1.7,.045,.13))
def bin_():
    lathe(g,'Dark',[(.05,-F),(.05,.3)],seg=6,cap=(0,0)); lathe(g,'Teal',[(.2,.24),(.25,.86)],seg=10,cap=(1,0)); lathe(g,'Dark',[(.27,.86),(.27,.93),(.17,1.02)],seg=10,cap=(1,1))
def hydrant():
    lathe(g,'Red',[(.17,-F),(.17,.07),(.11,.1),(.11,.55),(.15,.57),(.15,.63),(.1,.74),(0,.79)],seg=8,cap=(0,0))
    lathe(g,'Silver',[(.07,-.2),(.07,.2)],(0,0,.42),6,(1,0,0)); lathe(g,'Silver',[(.08,.05),(.08,.19)],(0,0,.42),6,(0,-1,0),cap=(0,1))
def mailbox():
    box(g,'Dark',(0,0,.2),(.1,.1,.84)); box(g,'Yellow',(0,0,.95),(.48,.36,.66),.05); box(g,'Dark',(0,-.17,1.12),(.34,.04,.05)); box(g,'White',(0,-.17,.9),(.26,.035,.18))
def powerbox():
    box(g,'Stone',(0,0,-.03),(1.12,.46,.3)); box(g,'Teal',(0,0,.63),(1.02,.36,1.05),.03); box(g,'Dark',(0,0,1.18),(1.1,.44,.07))
    box(g,'Dark',(0,-.17,.63),(.025,.03,.9))
    for x in(-.1,.1): box(g,'Silver',(x,-.18,.7),(.04,.05,.14))
def bollard():
    lathe(g,'Dark',[(.1,-F),(.1,.1),(.07,.13),(.07,.74),(.09,.77),(.07,.88),(0,.91)],seg=8,cap=(0,0)); lathe(g,'White',[(.074,.55),(.074,.66)],seg=8,cap=(0,0))
def planter(col='Red',r=.52):
    lathe(g,'Stone',[(r*.78,-F),(r*.8,.05),(r,.5),(r*.86,.5),(r*.84,.42)],seg=10,cap=(0,0)); lathe(g,'Leaf',[(r*.9,.4),(r*.98,.62),(r*.7,.84),(0,.93)],seg=8,cap=(0,0),ph=.3)
    for i in range(7):
        a=i*2.4; q=r*(.25+.09*i); z=.9-.34*(q/r)**2; lathe(g,col,[(.085,z-.03),(.1,z+.05),(0,z+.11)],(q*cos(a),q*sin(a),0),5,cap=(0,0))
def flowerbox(col='Yellow',w=1.8):
    box(g,'Stone',(0,0,.12),(w,.6,.64),.03); box(g,'Leaf',(0,0,.52),(w-.16,.46,.3),.1)
    n=int(w/.3)
    for i in range(n): lathe(g,col,[(.08,.64),(.1,.71),(0,.77)],((i-(n-1)/2)*.27,.11*(-1)**i,0),5,cap=(0,0))
def hoop(x): tube(g,'Silver',[(x,-.36,-F),(x,-.36,.62),(x,-.22,.78),(x,.22,.78),(x,.36,.62),(x,.36,-F)],.028,5,cap=(0,0))
def bike(x,col,z=0):
    r=.31; Y=lambda y,z_:(x,y,z_)
    for y in(-.48,.48): tube(g,'Rubber',[(x,y+r*cos(tau*i/10),r+r*sin(tau*i/10)) for i in range(10)],.026,3,closed=True); lathe(g,'Silver',[(.05,-.04),(.05,.04)],(x,y,r),5,(1,0,0))
    a,b,c,d=(-.48,r),(-.36,.8),(.14,.76),(.02,.3); e=(.48,r)
    for k,(p,q) in enumerate(((a,b),((-.37,.72),(.13,.68)),((-.4,.64),d),(c,d),(d,e),((.14,.68),e))): tube(g,col,[Y(*p),Y(*q)],.02+.0016*k,4,cap=(0,0))
    tube(g,'Dark',[Y(-.36,.8),Y(-.35,.92)],.018,4,cap=(0,0)); tube(g,'Dark',[(x-.24,-.3,.93),(x,-.37,.92),(x+.24,-.3,.93)],.02,4); box(g,'Rubber',(x,.17,.82),(.13,.26,.06))
def pillar():
    lathe(g,'Stone',[(.72,-F),(.72,.3),(.62,.36)],seg=12,cap=(0,0)); lathe(g,'Cream',[(.6,.34),(.6,2.5)],seg=12,cap=(0,0))
    lathe(g,'Teal',[(.62,2.46),(.76,2.5),(.76,2.62),(.5,2.86),(.16,3.0),(0,3.12)],seg=12,cap=(1,0))
    for i,(c,z,h) in enumerate([('Red',1.45,1.3),('Blue',1.75,1.0),('Yellow',1.3,1.1),('Teal',1.6,1.4),('White',1.35,.9),('Red',1.8,.95)]):
        a0=tau*i*2/12+.0; R=.615
        P=[(R*cos(a0+tau*k/12),R*sin(a0+tau*k/12)) for k in(0,1)] ; m=.12
        p=[(P[0][0]+(P[1][0]-P[0][0])*u,P[0][1]+(P[1][1]-P[0][1])*u) for u in(-.0+m*.5,1-m*.5)]
        vs=[(*p[0],z-h/2),(*p[1],z-h/2),(*p[1],z+h/2),(*p[0],z+h/2)]; put(g,c,vs,[(0,1,2,3)])
        # helles Bildfeld ohne Text
        q=[(p[0][0]*1.006+(p[1][0]-p[0][0])*u,p[0][1]*1.006+(p[1][1]-p[0][1])*u) for u in(.2,.8)]
        put(g,'White' if c!='White' else 'Dark',[(*q[0],z),(*q[1],z),(*q[1],z+h*.38),(*q[0],z+h*.38)],[(0,1,2,3)])
def shelter():
    "4,0 x 1,5 m, offen nach -Y"
    w,d=4.0,1.5
    for x in(-w/2+.12,w/2-.12):
        box(g,'Dark',(x,d/2-.12,1.13),(.09,.09,2.72)); box(g,'Dark',(x,-d/2+.25,1.13),(.07,.07,2.62))
        prism(g,'Dark',[(-d/2-.1,2.36),(d/2,2.52),(d/2,2.6),(-d/2-.1,2.44)],x-.05,x+.05,'yz')
        box(g,'Glass',(x,.05,1.3),(.03,d-.62,1.8)); 
    box(g,'Dark',(0,d/2-.12,1.13),(.07,.07,2.72))
    for x in(-.95,.95): box(g,'Glass',(x,d/2-.12,1.35),(1.72,.03,1.9))
    for z in(.36,2.34): box(g,'Dark',(0,d/2-.12,z),(w-.35,.05,.07))
    # Glasdach, zwei Felder, Randprofil
    for x in(-1.03,1.03): prism(g,'Glass',[(-d/2-.16,2.455),(d/2+.06,2.632),(d/2+.06,2.667),(-d/2-.16,2.49)],x-1.0,x+1.0,'yz')
    prism(g,'Dark',[(-d/2-.12,2.40),(d/2,2.55),(d/2,2.70),(-d/2-.12,2.52)],-.03,.03,'yz')
    box(g,'Blue',(0,-d/2-.19,2.47),(w+.12,.06,.15)); box(g,'Dark',(0,d/2+.09,2.65),(w+.12,.06,.12))
    box(g,'Wood',(-.35,.28,.5),(2.3,.42,.06))
    for x in(-1.3,.6): box(g,'Dark',(x,.3,.13),(.07,.3,.7))
    # leeres Fahrplanfeld
    box(g,'Dark',(1.35,d/2-.2,1.45),(.74,.07,1.0)); box(g,'White',(1.35,d/2-.215,1.45),(.62,.07,.86))
def fountain():
    n=12
    lathe(g,'Stone',[(1.95,-F-.1),(1.95,.12),(1.75,.12),(1.75,.5),(1.85,.54),(1.85,.66),(1.52,.66),(1.52,.3)],seg=n,cap=(0,0)); lathe(g,'Water',[(1.53,.5)],seg=n,cap=(0,1))
    lathe(g,'Stone',[(.42,.3),(.36,.55),(.2,.7),(.18,1.25),(.3,1.38),(.78,1.55),(.82,1.66),(.7,1.66),(.66,1.6)],seg=n,cap=(0,0)); lathe(g,'Water',[(.67,1.62)],seg=n,cap=(0,1))
    lathe(g,'Stone',[(.16,1.55),(.12,2.0),(.2,2.1),(.24,2.24),(.12,2.42),(0,2.5)],seg=8,cap=(0,0))
    for k in range(4):
        a=k*pi/2+pi/4; c,s=cos(a),sin(a); tube(g,'Water',[(.74*c,.74*s,1.66),(.93*c,.93*s,1.62),(1.04*c,1.04*s,1.3),(1.1*c,1.1*s,.48)],.045,5,cap=(1,0))

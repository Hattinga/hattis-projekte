"""KShelf, KTill, KDesk, KShow1..8 and the walking anchors."""
from common import *
def D(k,c,r,a,b,seg=12): C(k,(c[0],c[1],a),(c[0],c[1],b),r,seg)
def shelf():
    g='KShelf'; group(g); Z=FZ-.004; y0,y1=SY_-.28,SY_+.28; W=8*PITCH; X=[SX0+i*2*PITCH for i in range(5)]; slots=[]
    for x in X:
        for y in(y0+.03,y1-.03): B('Brand',x-.03,x+.03,y-.03,y+.03,Z,2.08); B('Steel',x-.05,x+.05,y-.05,y+.05,Z-.003,Z+.03)
        for z in(.2,1.0,1.95): B('Steel',x-.015,x+.015,y0+.05,y1-.05,z-.03,z+.03)
    for z in DECK:
        B('Wood',SX0-.02,SX0+W+.02,y0+.01,y1-.01,z-.03,z)
        B('Steel',SX0-.037,SX0+W+.037,y0-.012,y0+.012,z-.085,z-.012); B('Steel',SX0-.037,SX0+W+.037,y1-.012,y1+.012,z-.085,z+.05)
        for i in range(8): x=SX0+(i+.5)*PITCH; B('Panel',x-.16,x+.16,y0-.020,y0-.010,z-.076,z-.022)      # empty label of the place
        for i in range(1,8): 
            if i%2: x=SX0+i*PITCH; B('Steel',x-.012,x+.012,y0+.03,y1-.02,z-.002,z+.10)
    B('Steel',SX0-.037,SX0+W+.037,y0+.004,y0+.034,1.90,2.0); B('Brand',SX0-.042,SX0+W+.042,y0-.02,y0+.01,2.0,2.22); B('Steel',SX0-.037,SX0+W+.037,y1-.02,y1+.01,1.90,1.96)
    xm=SX0+W/2; B('Brand',xm-.42,xm+.42,y0-.035,y0+.0,1.96,2.62); parcel((xm,y0-.035,2.29),.46,(0,-1))
    for l,z in enumerate(DECK):
        for i in range(8):
            x=round(SX0+(i+.5)*PITCH,3); slots.append(dict(point=[x,SY_,z],packs=[[round(x-.235,3),SY_,z],[round(x+.235,3),SY_,z]],level=l+1,stand=[x,-25.78,FZ]))
    solid(g,xm,SY_,W+.06,.56,2.1)
    ANCH[g]=dict(slots=slots,units=32,carton=[.434,.434,.60],front=[0,-1,0],loadHeight=.72,note='Unterkante Mitte des Platzes und beider Pakete')
def parcel(c,s,n):
    "Flat parcel symbol on a board. n: outward direction in the plane, x or y"
    x,y,z=c; h=s/2
    def Q(k,a,b,l,u,d,e=0):
        if n[0]: B(k,*sorted((x+n[0]*e,x+n[0]*d)),y+a,y+b,z+l,z+u)
        else: B(k,x+a,x+b,*sorted((y+n[1]*e,y+n[1]*d)),z+l,z+u)
    Q('Panel',-h,h,-h*.92,h*.40,.016); Q('Panel',-h*1.06,h*1.06,h*.48,h*.92,.016); Q('Carton',-h*.2,h*.2,-h*.1,h*.37,.024,.010)
def pole(x,y,k,sym):
    "Board on a post, seen from the door side (-x) and from behind"
    B('Steel',x-.03,x+.03,y-.03,y+.03,.90,2.05); B('Steel',x-.05,x+.05,y-.41,y+.41,1.99,2.81,.012); 
    for s in(-1,1):
        B(k,*sorted((x+s*.045,x+s*.062)),y-.37,y+.37,2.03,2.77); X=x+s*.062
        if sym=='box': parcel((X,y,2.40),.44,(s,0))
        else:
            for dy,z,r in((.10,2.31,.17),(-.10,2.50,.17)):
                e=.0 if dy>0 else .012; C('Panel',(X-s*.004,y+dy,z),(X+s*(.016+e),y+dy,z),r+.02,16); C('Amber',(X+s*(.012+e),y+dy,z),(X+s*(.026+e),y+dy,z),r-.015,16); B('Panel',*sorted((X+s*(.02+e),X+s*(.034+e))),y+dy-.022,y+dy+.022,z-.09,z+.09)
def till():
    g='KTill'; group(g); y=TY; F=FZ-.004
    B('Steel',-.25,.27,y-1.12,y+1.12,F,.13); B('Panel',-.30,.32,y-1.17,y+1.17,.12,.93,.012); B('Brand',-.322,-.29,y-1.19,y+1.19,.58,.80,.006); B('Oak',-.40,.38,y-1.24,y+1.24,.93,.98,.012)
    for i in(-1,0,1): B('Steel',.31,.332,y+i*.72-.31,y+i*.72+.31,.22,.86); B('Nickel',.33,.35,y+i*.72-.10,y+i*.72+.10,.72,.75)
    # register: drawer, screen for the cashier, display for the customer
    B('Steel',-.14,.28,y-.24,y+.24,.975,1.08,.012); B('Nickel',.278,.292,y-.06,y+.06,1.015,1.04); B('Steel',.02,.08,y-.04,y+.04,1.07,1.26)
    with at((.07,y,1.36),(0,-.30,0)): B('Black',-.02,.02,-.22,.22,-.15,.15,.008); B('Screen',.018,.026,-.20,.20,-.13,.13)
    B('Black',-.15,-.11,y-.15,y+.15,1.17,1.32,.006); B('LampG',-.158,-.148,y-.12,y+.12,1.20,1.29); B('Steel',-.14,-.10,y-.02,y+.02,1.07,1.18)
    with at((.18,y+.36,1.0),(0,.0,0)): B('Black',-.12,.10,-.09,.09,-.022,.02,.004)
    with at((-.22,y+.46,1.04),(0,-.45,0)): B('Black',-.09,.09,-.05,.05,-.02,.025,.006); B('Screen',-.075,-.015,-.035,.035,.022,.030)
    B('Steel',-.28,-.16,y+.42,y+.50,.975,1.02)
    for i,k in enumerate(('Panel','Brand','Panel')): B(k,-.10,.18,y+.78-.05*i,y+.80-.05*i,.978,1.30-.02*i)       # paper bags
    B('Steel',-.13,.21,y+.62,y+.86,.975,1.05,.006)
    pole(.12,y-.98,'Brand','coin'); D('Steel',(.12,y-.98),.08,.975,1.0)
    B('Panel',1.32,1.655,y-.85,y+.85,.10,.90,.01); B('Steel',1.36,1.65,y-.80,y+.80,F,.11); B('Oak',1.29,1.66,y-.88,y+.88,.90,.94,.008)
    for i in(-1,1): B('Nickel',1.302,1.322,y+i*.42-.10,y+i*.42+.10,.76,.79)
    B('Steel',1.318,1.323,y-.006,y+.006,.12,.88)
    for i,x in enumerate(SLOT): D('Brand' if i else 'LampG',(x,y),.25,FZ-.002,FZ+.011,16)
    solid(g,-.01,y,.78,2.48,.98); solid(g,1.475,y,.37,1.76,.94)
    ANCH[g]=dict(staff=dict(point=[.84,y,FZ],look=[-1,0]),register=[0,y,1.1],queue=[dict(point=[round(x,2),y,FZ],look=[1,0]) for x in SLOT])
def desk():
    g='KDesk'; group(g); y=DY; F=FZ-.004
    B('Steel',-.28,.30,y-1.22,y+1.22,F,.84,.006)
    for i in range(12): v=y-1.12+i*2.24/11; B('Wood' if i%3 else 'WoodD',-.315,-.275,v-.085,v+.085,.12,.78)
    B('Amber',-.33,-.27,y-1.24,y+1.24,.78,.86,.006)
    # roller top for the parcels, open towards both sides, wooden end for the papers
    for x in(-.324,.27): B('Steel',x,x+.05,y-.60,y+1.232,.835,.93)
    for i in range(11): v=y-.52+i*.165; C('Nickel',(-.265,v,.885),(.265,v,.885),.045,8)
    B('Oak',-.36,.36,y-1.27,y-.62,.84,.93,.01)
    B('Black',-.10,.14,y-1.02,y-.84,.93,.955); 
    with at((.08,y-.93,1.10),(0,-.30,0)): B('Black',-.015,.015,-.17,.17,-.12,.12,.006); B('Screen',.013,.02,-.15,.15,-.10,.10)
    B('Steel',.03,.07,y-.95,y-.91,.95,1.05)
    pole(.12,y-1.17,'Amber','box')
    # rack for prepared parcels behind the desk
    for v in(y-1.1,y,y+1.1):
        for x in(1.33,1.63): B('Steel',x-.02,x+.02,v-.02,v+.02,F,1.62)
    for z in(.22,.90,1.58): B('Wood',1.308,1.655,y-1.126,y+1.126,z,z+.03); B('Amber',1.30,1.315,y-1.13,y+1.13,z-.035,z+.036)
    for i,x in enumerate(SLOT): D('Amber' if i else 'LampG',(x,y),.25,FZ-.002,FZ+.011,16)
    # planter as divider between till and desk
    c=(TY+DY)/2-.02; B('Steel',-.30,.30,c-.42,c+.42,F,.50,.02); B('Wood',-.32,.32,c-.44,c+.44,.36,.46,.006); B('WoodD',-.26,.26,c-.38,c+.38,.49,.515)
    for dx,dy,h,r in((-.10,-.20,.50,.20),(.10,.04,.66,.22),(-.08,.24,.46,.18)): C('Leaf',(dx,dy+c,.508),(dx,dy+c,.50+h*.45),r*.6,8,r); C('Leaf',(dx,dy+c,.50+h*.45),(dx,dy+c,.50+h),r,8,r*.25)
    solid(g,0,y,.72,2.54,.93); solid(g,1.48,y,.36,2.24,1.62); solid(g,0,c,.64,.88,1.0)
    ANCH[g]=dict(staff=dict(point=[.84,y,FZ],look=[-1,0]),handover=[0,round(y+.3,2),.93],queue=[dict(point=[round(x,2),y,FZ],look=[1,0]) for x in SLOT])
def show(i,x,y):
    "Podium. Local: width along y, front +x"
    g=f'KShow{i}'; group(g); F=FZ-.004; T=.24
    B('Steel',x-.45,x+.45,y-.60,y+.60,F,.09); B('Panel',x-.50,x+.50,y-.65,y+.65,.085,.20,.012); B('Brand',x+.498,x+.506,y-.58,y+.58,.12,.165); B('Wood',x-.46,x+.46,y-.61,y+.61,.195,T,.008)
    for k in(-1,0,1): B('WoodD',x-.45,x+.45,y+k*.305-.006,y+k*.305+.006,T-.004,T+.002)
    sx,sy=x+.465,y+.46; B('Steel',sx-.012,sx+.012,sy-.012,sy+.012,.2,.62); B('Steel',sx-.014,sx+.012,sy-.18,sy+.18,.62,.90,.004); B('Panel',sx+.010,sx+.018,sy-.165,sy+.165,.635,.885)
    solid(g,x,y,1.0,1.3,T)
    ANCH[g]=dict(top=[x,y,T],look=[1,0],free=dict(size=[.90,.90],note='Tiefe x Breite des Musters, Mitte = top'),price=dict(center=[round(sx+.018,3),round(sy,3),.76],size=[.33,.25],normal=[1,0,0]),view=[dict(point=[round(x+1.2,2),round(y+s*.33,2),FZ],look=[-1,0]) for s in(-1,1)])
def order():
    """Order terminal for the office in hall 1. Back to the right wall, front -x. Floor there is .025.
    Lower than 1.46: the wall board of TOffice1 hangs above it."""
    g='KOrder'; group(g); x,y=-7.64,.10; F=.021
    B('Steel',x-.20,x+.24,y-.36,y+.36,F,.09); B('Panel',x-.17,x+.25,y-.35,y+.35,.085,.90,.012); B('Brand',x-.188,x-.165,y-.36,y+.36,.78,.86)
    B('Oak',x-.27,x+.27,y-.42,y+.42,.90,.94,.01); B('Steel',x+.12,x+.20,y-.08,y+.08,.93,1.10)
    with at((x+.09,y,1.17),(0,.30,0)): B('Black',-.025,.025,-.38,.38,-.215,.215); B('Screen',-.034,-.02,-.35,.35,-.185,.185)
    f=x-.17
    def S(k,a,b,l,h,d=.012,e=-.004): B(k,f-d,f-e,y+a,y+b,l,h)
    # truck above (drives to the left of the reader: +y), loaded pallet below
    S('Brand',-.27,.10,.53,.71); S('Brand',.115,.27,.53,.645)
    for v in(-.15,.18): C('Steel',(f-.018,y+v,.525),(f+.003,y+v,.525),.045,8)
    for l,h in((.27,.30),(.17,.20)): S('Amber',-.23,.23,l,h)
    for v in(-.195,0,.195): S('Amber',v-.035,v+.035,.198,.272,.010)
    for a,b in((-.20,-.01),(.01,.20)): S('Carton',a,b,.302,.45,.010)
    solid(g,x,y,.54,.84,.94); solid(g,x+.12,y,.2,.76,.44,.94)
    q=M.Translation((x+.09,y,1.17))@M.Rotation(.30,4,'Y'); c=q@V((-.034,0,0)); d=q.to_3x3()@V((-1,0,0))
    ANCH[g]=dict(screen=dict(center=[round(v,3) for v in c],size=[.70,.37],normal=[round(v,3) for v in d]),stand=[x-.72,y,.025],look=[1,0],frame='Halle 1, Rahmen plot')
def routes():
    "Way points of the customers. z is None outside the plot: take the height of the pavement there."
    P=.065; Q=.046; r=lambda *a:[[*map(lambda v:round(v,2),q[:2]),q[2]] for q in a]
    IN=r((18.75,-58,None),(18.75,-46.4,None),(20.35,-45.3,None),(20.35,-42.95,.022),(18.9,-42.95,P),(-6.6,-42.95,P),(-6.6,-42.1,.118),(-6.6,-41.3,Q),(-6.6,-36.3,Q),(-6.6,-34.6,FZ))
    OUT=r((-5.4,-34.6,FZ),(-5.4,-36.3,Q),(-5.4,-41.3,Q),(-5.4,-42.1,.118),(-5.4,-42.48,.086),(18.9,-42.48,P),(20.95,-42.48,.022),(20.95,-45.6,None),(19.45,-46.7,None),(19.45,-58,None))
    S={}
    for i,(x,y) in enumerate(SHOWS,1):
        c=-30.8; a=ANCH[f'KShow{i}']['view']; v=x+1.2
        to=[(-6.6,y),(v,y)] if x==BX else [(-6.6,c),(-10.9,c),(v,y)]; back=[(v,y),(-6.0,y)] if x==BX else [(v,y),(-10.9,c),(-6.0,c)]
        S[i]=dict(toShow=r(*[(*q,FZ) for q in to]),toTill=r(*[(*q,FZ) for q in back+[(-6.0,TY),(-4.45,TY)]]),leave=r(*[(*q,FZ) for q in back+[(-6.0,-33.9)]]))
    ANCH['Customer']=dict(arrive=IN,shows=S,tillQueue=ANCH['KTill']['queue'],tillToDesk=r(*[(*q,FZ) for q in((-.85,TY),(-.85,-32.3),(-4.45,-32.3),(-4.45,DY))]),deskQueue=ANCH['KDesk']['queue'],deskToExit=r(*[(*q,FZ) for q in((-.85,DY),(-.85,-31.0),(-4.6,-31.0),(-5.4,-32.2))]),leave=OUT,
        order='arrive, shows[n].toShow, shows[n].toTill, tillQueue 4 bis 1, tillToDesk, deskQueue 4 bis 1, deskToExit, leave. Ohne Kauf: shows[n].leave, dann leave. Die Teile direkt verbinden.',bodyRadius=.3)
    ANCH['Staff']=dict(
        fromStorage=dict(points=r((14.05,-15.5,.04),(14.05,-12.4,.022),(9.0,-12.4,.022),(-1,-20.5,.022),(-1,-24.2,FZ)),then='toShelf',note='Lager hinten, Hof, Liefertor. Kreuzt keine Dock-Zufahrt, nur den Hofweg. Rueckweg in umgekehrter Folge'),cashier=ANCH['KTill']['staff'],desk=ANCH['KDesk']['staff'],helper=dict(point=[-3.0,-26.0,FZ],look=[0,1]),
        toCounters=r(*[(*q,FZ) for q in((-1,-24.2),(-1,-27.4),(.84,-27.9),(.84,DY),(.84,TY))]),toShelf=r(*[(*q,FZ) for q in((-1,-24.2),(-1,-25.78),(-11.26,-25.78))]),helperToDesk=r(*[(*q,FZ) for q in((-3.0,-26.0),(-1,-27.4),(.84,-27.9),(.84,DY))]))
def build():
    shelf(); till(); desk(); order()
    for i,q in enumerate(SHOWS,1): show(i,*q)
    routes()

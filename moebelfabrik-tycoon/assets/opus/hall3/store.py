"""Central storage: ZBase, ZWalls, ZRoof, ZLights, ZRack, ZDock1, ZDock2."""
from common import *
from hall import *
H=5.2; TOP=3.9
def zbay(g,l,r,kind,tl,tr):
    a,b=l+tl,r-tr; L=b-a; P=lambda c,z0,z1,o=1,e=0: pane(g,c,a+.02,b-.02,*((.07,.13+e) if o>0 else (-.07,-.12)),z0,z1)
    n=max(1,round(L/2.4))
    if kind!='slat':
        for i in range(n): pane(g,PAN,a+.015+L*i/n,a-.015+L*(i+1)/n,.07,.13,.45,2.08)
        P(BLU,2.11,2.33,1,.02)
    if kind=='win':
        bx(g,ZIN,l,r,-.08,.08,.36,3.0); bx(g,ZIN,l,r,-.08,.08,4.5,H); P(PAN,2.37,2.94); P(PAN,4.56,H-.06); P(PAN,.45,2.94,-1); P(PAN,4.56,H-.06,-1)
        rim(g,STE,a,b,2.97,4.53,.075,-.13,.16)
        for i in range(1,n): x=a+L*i/n; bx(g,STE,x-.04,x+.04,-.09,.13,3.035,4.465)
        bx(g,GLA,a+.07,b-.07,-.012,.012,3.04,4.46)
    else:
        bx(g,ZIN,l,r,-.08,.08,.36,H); P(PAN,.45,H-.06,-1)
    if kind=='solid':
        for i in range(n): pane(g,PAN,a+.015+L*i/n,a-.015+L*(i+1)/n,.07,.13,2.37,H-.06)
    if kind=='slat':
        pane(g,STE,a+.02,b-.02,.07,.11,.45,H-.06,.01); m=round(L/.42)
        for i in range(m):
            u=a+L*(i+.5)/m; d=.06 if i%3==1 else 0; ext(g,WOD if i%3==1 else WOO,[(u-.16,.10),(u+.16,.10),(u+.13,.20+d),(u-.13,.20+d)],.5,H-.12,'z')
def zwall(g,cols,lo,hi,kinds,ends=(),bare=()):
    ext(g,STE,[(-.155,0),(.165,0),(.165,.34),(.13,.42),(-.13,.42),(-.155,.38)],lo,hi,'x')
    for i,u in enumerate(cols):
        if i in bare: continue
        if i in ends: cb(g,STE,u-.17,u+.17,-.21,.21,0,H+.02,.03,'z')
        else: bx(g,STE,u-.13,u+.13,.13,.2,0,H+.01); bx(g,STE,u-.10,u+.10,-.20,.13,0,H-.02)
    for i,(a,b) in enumerate(zip(cols,cols[1:])):
        if kinds[i]: zbay(g,a,b,kinds[i],*[0 if k in bare else .17 if k in ends else .13 for k in(i,i+1)])
def lintel(g,a,b):
    bx(g,ZIN,a,b,-.08,.08,TOP+.1,H); bx(g,STE,a,b,-.16,.17,TOP,TOP+.14)
    for o in((.07,.13),(-.07,-.12)): pane(g,PAN,a+.02,b-.02,*o,TOP+.18,H-.06)
def walls():
    g='ZWalls'; S=[-26.82,-22.6,-18.4,-14.18]
    with p.frame(lambda u,w,z:(X0+.12-w,u,z)): zwall(g,S,Y0-.012,Y1+.012,('solid','win','solid'),(0,3))
    with p.frame(lambda u,w,z:(X1-.12+w,u,z)): zwall(g,S,Y0-.012,Y1+.012,('solid','win','solid'),(0,3))
    with p.frame(lambda u,w,z:(u,Y0+.13-w,z)):
        zwall(g,[X0+.33,14.83],X0+.2,14.99,('solid',),(1,),(0,)); zwall(g,[20.17,24,27.83],20.01,27.99,('slat','slat'),(0,2)); zwall(g,[33.17,X1-.33],33.01,X1-.2,('solid',),(0,),(1,))
        lintel(g,15,20); lintel(g,28,33)
    a,b=REAR
    with p.frame(lambda u,w,z:(u,Y1-.13+w,z)):
        zwall(g,[b+.17,21.7,26.7,31.7,X1-.33],b+.01,X1-.2,('solid','win','win','solid'),(0,),(4,)); lintel(g,a,b); bx(g,STE,X0+.32,a,-.18,.18,0,H)
        # rear gate: blue surround, open shutter
        for q in((a-.36,a-.02),(b+.02,b+.36)): fr(g,BLU,*q,.20,.30,.95,TOP+.02,.02,'y1'); fr(g,STE,q[0]-.01,q[1]+.01,.19,.33,0,.95,.02,'y1')
        fr(g,BLU,a-.36,b+.36,.17,.30,TOP+.04,TOP+.52,.02,'y1')
        cb(g,'3C515D',a+.02,b-.02,-.55,-.2,TOP+.02,TOP+.5,.05,'x'); bx(g,'CCD4CE',a+.06,b-.06,-.27,-.22,TOP-.2,TOP+.06); bx(g,STE,a+.06,b-.06,-.28,-.21,TOP-.26,TOP-.2)
        for x in(a+.004,b-.124): bx(g,STE,x,x+.12,-.52,-.10,TOP+.08,TOP+.44)
        for x in(a-.27,b+.30):
            lathe_(g,STE,x,.75,[(.145,0),(.145,.05),(.12,.08)],8); lathe_(g,AMB,x,.75,[(.105,.06),(.105,1.06),(.04,1.16)],8); solid(g,x,Y1-.13+.75,.29,.29,1.16)
    for x in(X0+.12,X1-.12): solid(g,x,-20.5,.42,13,H)
    m,n=Y0+.13,Y1-.13
    for l,r in((X0,15),(20,28),(33,X1)): solid(g,(l+r)/2,m,r-l,.42,H)
    for l,r in((15,20),(28,33)): solid(g,(l+r)/2,m,r-l,.34,H-TOP,TOP)
    solid(g,(b+X1)/2,n,X1-b,.42,H); solid(g,(X0+a)/2,n,a-X0,.42,H); solid(g,(a+b)/2,n-.1,b-a,.9,H-TOP+.26,TOP-.26)
    ANCH[g]=dict(gates=dict(front1=[17.5,Y0+.13,ZF,5.0,TOP],front2=[30.5,Y0+.13,ZF,5.0,TOP],rear=[round((a+b)/2,3),Y1-.13,ZF,5.0,TOP-.26]),gateFormat='[x,y,Boden,Breite,lichte Hoehe]')
def base():
    g='ZBase'; SUB='7E888C'; Z=ZF; grid(X0+.3,X1-.3,Y0+.3,Y1-.3,6,3,g,Z,'B9C0C2',.05,SUB)
    fr(g,SUB,X0,X1,Y0,Y0+.3,-.025,Z,.012,'z1'); fr(g,SUB,X0,X1,Y1-.3,Y1,-.025,Z,.012,'z1')
    for a,b in((X0,X0+.3),(X1-.3,X1)): bx(g,SUB,a,b,Y0+.3,Y1-.3,-.025,Z)
    ln=lambda c,x0,x1,y0,y1: bx(g,c,x0,x1,y0,y1,Z-.002,Z+.010)
    # rack zones, lane from the rear gate past both docks, door zones
    for y0,y1 in((-16.05,-14.45),(-26.55,-24.95)):
        e=y0 if y0>-20 else y1-.08; ln(AMB,22.3,25.7,e,e+.08)
        for x in(22.3,25.62): ln(AMB,x,x+.08,y0+.08 if y0>-20 else y0,y1 if y0>-20 else y1-.08)
    for y in(-22.75,-18.25): 
        for x in range(17,35,3): ln(WHI,x,x+1.8,y-.05,y+.05)
    for x in(12.0,15.9): ln(WHI,x,x+.1,-22.7,-14.6)
    for y,s in((-20.4,1),(-17.2,1)): ext(g,WHI,[(14-.16,y-.7),(14+.16,y-.7),(14+.16,y+.1),(14+.5,y+.1),(14,y+.8),(14-.5,y+.1),(14-.16,y+.1)],Z-.002,Z+.010,'z')
    for cx in(17.5,30.5):
        for i in range(5): x=cx-2.4+i*.96; ext(g,AMB,[(x,-26.6),(x+.35,-26.6),(x+.85,-25.8),(x+.5,-25.8)],Z-.002,Z+.010,'z')
    solid(g,24,-20.5,26,13,.025+Z,-.025)
def roof():
    g='ZRoof'; a0,a1,b0,b1=X0-.4,X1+.4,Y0-.4,Y1+.4; h0,h1,k0,k1=14,34,-22,-19; Z=H
    for l,r,b,t in((a0,a1,b0,k0),(a0,a1,k1,b1),(a0,h0,k0,k1),(h1,a1,k0,k1)):
        bx(g,MEM,l,r,b,t,Z,Z+.22); bx(g,PAN,max(l,X0+.3),min(r,X1-.3),max(b,Y0+.42),min(t,Y1-.42),Z-.035,Z)
        if r-l>9:
            for i in range(6): x=13+i*4.4; ext(g,ZIN,[(x-.06,Z+.21),(x-.03,Z+.245),(x+.03,Z+.245),(x+.06,Z+.21)],b+.3,t-.3,'y')
    for s,y in((-1,k0),(1,k1)): bx(g,STE,h0-.12,h1+.12,*sorted((y-s*.02,y+s*.12)),Z-.08,Z+.42)
    for s,x in((-1,h0),(1,h1)): bx(g,STE,*sorted((x-s*.02,x+s*.12)),k0,k1,Z-.08,Z+.42)
    ym,zr=-20.5,Z+1.15      # glazed ridge over the aisle
    for s in(-1,1):
        ext(g,GLA,[(ym+s*1.58,Z+.44),(ym+s*.05,zr-.03),(ym+s*.05,zr),(ym+s*1.58,Z+.47)],h0,h1,'x')
        for i in range(7): x=h0-.03+i*(h1-h0)/6; ext(g,PAN,[(ym+s*1.64,Z+.42),(ym+s*.03,zr-.05),(ym+s*.03,zr+.05),(ym+s*1.64,Z+.52)],x-.04,x+.04,'x')
    for x in(h0+.03,h1-.03): ext(g,PAN,[(ym-1.6,Z+.42),(ym+1.6,Z+.42),(ym,zr-.03)],x-.02,x+.02,'x')
    ext(g,ZIN,[(ym-.18,zr-.03),(ym+.18,zr-.03),(ym+.18,zr+.03),(ym,zr+.12),(ym-.18,zr+.03)],h0-.14,h1+.14,'x')
    def para(a,b,ax,at):
        ext(g,STE,[(at-.10,Z-.10),(at+.10,Z-.10),(at+.10,Z+.60),(at-.10,Z+.60)],a,b,ax); e=.08 if ax=='x' else -.02
        ext(g,ZIN,[(at-.17,Z+.58),(at+.17,Z+.58),(at+.17,Z+.64),(at+.09,Z+.69),(at-.09,Z+.69),(at-.17,Z+.64)],a-e,b+e,ax)
    para(a0-.1,a1+.1,'x',b0); para(a0-.1,a1+.1,'x',b1); para(b0+.1,b1-.1,'y',a0); para(b0+.1,b1-.1,'y',a1)
    ext(g,BLU,[(b0-.10,Z+.06),(b0-.16,Z+.10),(b0-.16,Z+.46),(b0-.10,Z+.50)],a0-.02,a1+.02,'x'); ext(g,BLU,[(b1+.10,Z+.06),(b1+.16,Z+.10),(b1+.16,Z+.46),(b1+.10,Z+.50)],a0-.02,a1+.02,'x')
    for x in(14.0,19.0,24.0,29.0,34.0):      # trusses
        for z in(4.66,5.10): bx(g,STE,x-.08,x+.08,Y0+.25,Y1-.25,z-.06,z+.06)
        n=8; d=12.4/n
        for i in range(n): y=Y0+.3+i*d; a,b=(5.08,4.68) if i%2==0 else (4.68,5.08); rod(g,STE,(x,y+.03,a),(x,y+d-.03,b),.05,4)
    for x in(12.6,35.4): lathe_(g,ZIN,x,-17,[(.40,Z+.2),(.30,Z+.38),(.30,Z+.85)],8); lathe_(g,STE,x,-17,[(.48,Z+.84),(.48,Z+.95),(.12,Z+1.15)],8)
    solid(g,24,-20.5,27,14,.6,H)
def lights():
    g='ZLights'
    for y in(-23.9,-17.1):
        for x in(13.2,16.5,21.5,26.5,31.5):
            if (x==13.2)==(y<-20) and x<17: continue
            ext(g,STE,[(y-.25,4.42),(y+.25,4.42),(y+.13,4.52),(y-.13,4.52)],x-1.3,x+1.3,'x')
            for s in(-.12,.12): bx(g,LAM,x-1.2,x+1.2,y+s-.05,y+s+.05,4.355,4.43)
            for e in(-1,1): rod(g,STE,(x+e,y,4.5),(x+e,y,H-.03),.02,4)
    for x,y,s in((22.2,-27,-1),(25.8,-27,-1),(24.2,-14,1),(34.2,-14,1)):   # wall lamps outside
        w=.30 if s<0 else .15; bx(g,STE,x-.09,x+.09,*sorted((y+s*(.02 if s<0 else -.02),y+s*w)),4.62,4.80); rod(g,STE,(x,y+s*(w-.02),4.71),(x,y+s*.72,4.71),.03,5); rod(g,STE,(x,y+s*.72,4.76),(x,y+s*.72,4.56),.05,8,.20); rod(g,LAM,(x,y+s*.72,4.562),(x,y+s*.72,4.545),.15,8)
def rack():
    "Two rows, front to the aisle. Local: x along the wall, front -y. Same parts as H2Rack."
    g='ZRack'; group(g); Z=ZF-.004; slots=[]
    for r,(yc,t) in enumerate(((-15.10,0),(-25.90,math.pi))):
        with at((24,yc,0),(0,0,t)):
            for s in(-1,1):
                X=s*1.43
                for y in(-.50,.50):
                    B('Brand',X-.045,X+.045,y-.045,y+.045,Z+.01,3.30 if y>0 else 2.30); B('Steel',X-.09,X+.09,y-.09,y+.09,Z,Z+.025)
                for z0,z1 in((.30,1.05),(1.80,1.05),(1.80,2.20)): C('Steel',(X,-.46,z0),(X,.46,z1),.022,6)
                B('Orange',X-.075,X+.075,-.66,-.60,Z+.003,.46,.012); B('Orange',X-.05,X+.05,-.61,-.53,Z+.003,.09)
                for z in(.14,.30): B('Seal',X-.077,X+.077,-.663,-.62,z,z+.06)
            for l,T in enumerate(LV):
                h=.085 if l==0 else .118
                for y in(-.50,.50): B('Orange',-1.39,1.39,y-.028,y+.028,T-.012-h,T-.012,.006)
                for i in(-1,0,1):
                    for e in(-.27,.27): B('Nickel',i*.9+e-.045,i*.9+e+.045,-.53,.53,T-.03,T)
                    if l: 
                        for k in range(i+2): u=i*.9+(k-(i+1)/2)*.075; B('Panel',u-.024,u+.024,-.5335,-.527,T-.095,T-.047)
                for z in((T+.09,T+.75) if l==0 else (T+.09,T+.70,T+1.30)): B('Steel',-1.385,1.385,.606,.636,z-.025,z+.025)
                for s in(-1,1):
                    B('Steel',s*.45-.015,s*.45+.015,.630,.650,T+.05,T+(.79 if l==0 else 1.34))
                    for z in((T+.09,T+.75) if l==0 else (T+.09,T+.70,T+1.30)): B('Steel',s*1.41-.03,s*1.41+.03,.50,.64,z-.03,z+.03)
            for s in(-1,1):
                with at((0,.672,1.32),(0,s*.145,0)): B('Steel',-1.40,1.40,-.008+.010*s,.008+.010*s,-.02,.02)
                for z in(1.12,1.52): B('Steel',s*1.41-.03,s*1.41+.03,.50,.69,z-.04,z+.04)
            for l,T in enumerate(LV):
                for i in(-1,0,1): slots.append(dict(point=P3(state['m'],(i*.9,0,T)),row=r+1,level=l+1,insert='+y' if r==0 else '-y'))
        solid(g,24,yc,3.0,1.15,LV[0]); solid(g,24,yc,3.0,1.15,.12,LV[1]-.12)
        for s in(-1,1): solid(g,24+s*1.43,yc,.12,1.15,3.3)
        solid(g,24,yc+(.63 if r==0 else -.63),2.8,.05,3.3)
    ANCH[g]=dict(pallets=slots,palletSize=[.8,1.2,.144],loadHeight=[1.48,1.50],aisle=9.6,note='Mitte der Palettenunterseite, lange Seite entlang y. loadHeight = groesste Hoehe ueber Palettenunterkante je Ebene beim Einfahren mit 0,12 m Hub')
D1=[(-.10,0),(.14,0),(.14,1),(-.04,1),(-.32,.80),(-.32,.58),(-.10,.72)]
D2=[(-.34,0),(.34,0),(.34,.19),(-.02,.19),(.34,.55),(.34,.86),(.20,1),(-.20,1),(-.34,.86),(-.34,.66),(-.12,.66),(-.12,.76),(-.06,.81),(.06,.81),(.12,.76),(.12,.62),(-.34,.17)]
def dock(n):
    g=f'ZDock{n}'; cx,ty=DOCK[n]; G='3C515D'; D=(D1,D2)[n-1]
    with p.shift(cx,0,0):
        for s in(-1,1):
            q=lambda a,b:sorted((s*a,s*b))
            cb(g,BLU,*q(2.52,2.92),-27.36,-27.03,.9,TOP+.02,.03,'z'); fr(g,STE,*q(2.51,2.95),-27.40,-27.02,0,.93,.03,'z1'); fr(g,LAM,*q(2.68,2.76),-27.385,-27.35,1.2,3.6,.01,'y0')
            for z in(.08,.36,.64): bx(g,AMB,*q(2.515,2.945),-27.415,-27.39,z,z+.17)
            bx(g,G,*q(2.505,2.63),-26.66,-26.50,ZF-.005,TOP+.05)
            lathe_(g,STE,s*2.98,-27.98,[(.145,0),(.145,.05),(.12,.08)],8); lathe_(g,AMB,s*2.98,-27.98,[(.105,.06),(.105,1.06),(.085,1.13),(.04,1.16)],8)
            for z in(.55,.85): lathe_(g,STE,s*2.98,-27.98,[(.112,z),(.112,z+.13)],8)
            solid(g,cx+s*2.98,-27.98,.29,.29,1.16); solid(g,cx+s*2.73,-27.2,.44,.4,TOP)
            fr(g,WOO,*q(1.02,2.92),-27.16,-27.02,TOP+.32,H-.13,.02,'y0')
            for k in range(3): x=s*(1.02+1.9*(k+1)/4); bx(g,WOD,x-.025,x+.025,-27.175,-27.15,TOP+.35,H-.16)
            bx(g,STE,*q(.55,.65),-27.60,-27.05,TOP+.40,TOP+.50)
            # stand of the truck: corner marks
            ext(g,WHI,[(s*4.8,ty-1.6),(s*3.6,ty-1.6),(s*3.6,ty-1.48),(s*4.68,ty-1.48),(s*4.68,ty-.6),(s*4.8,ty-.6)],.021,.046,'z'); ext(g,WHI,[(s*4.8,ty+1.6),(s*3.6,ty+1.6),(s*3.6,ty+1.48),(s*4.68,ty+1.48),(s*4.68,ty+.6),(s*4.8,ty+.6)],.021,.046,'z')
            bx(g,AMB,*q(2.45,2.57),-32.3,-28.35,.021,.046)
        cb(g,STE,-2.96,2.96,-27.40,-27.03,TOP+.03,TOP+.29,.03,'x')
        # open shutter inside: roll, last slats, seal, motor
        cb(g,G,-2.6,2.6,-26.66,-26.18,TOP+.06,TOP+.54,.07,'x'); bx(g,'CCD4CE',-2.50,2.50,-26.61,-26.55,TOP-.20,TOP+.10); bx(g,STE,-2.50,2.50,-26.62,-26.54,TOP-.27,TOP-.20); bx(g,AMB,2.60,2.86,-26.60,-26.26,TOP+.14,TOP+.44)
        # number board
        fr(g,BLU,-.84,.84,-27.76,-27.58,TOP+.36,TOP+1.98,.04,'y0'); fr(g,PAN,-.92,.92,-27.66,-27.56,TOP+.28,TOP+2.06,.03,'y1')
        ext(g,PAN,[(x*1.22,TOP+.56+z*1.22) for x,z in D],-27.80,-27.75,'y')
        # ground: number and hatched lane between gate and truck
        ext(g,WHI,[(x*1.9,ty-.95+z*1.9) for x,z in D],.021,.046,'z')
        for i in range(4): x=-2.1+i*1.08; ext(g,AMB,[(x,-32.15),(x+.4,-32.15),(x+.95,-31.35),(x+.55,-31.35)],.021,.046,'z')
        # signal, red on top
        x=3.42; bx(g,STE,x-.07,x+.07,-27.42,-26.98,2.78,2.92); fr(g,STE,x-.25,x+.25,-27.62,-27.40,2.30,3.40,.03,'y0'); fr(g,PAN,x-.29,x+.29,-27.46,-27.42,2.26,3.44,.01,'y0')
        for z,k,h in((3.11,'LampR','E5484D'),(2.59,'LampG','10B673')):
            rod(g+k,h,(x,-27.619,z),(x,-27.665,z),.17,12)
            for a in range(4):
                t=[math.pi*(.12+.19*(a+e)) for e in(0,1)]; loft_(g,G,[[(x+r*math.cos(u),y,z+r*math.sin(u)) for r,y in((.185,-27.61),(.205,-27.61),(.205,-27.83),(.185,-27.83))] for u in t])
    solid(g,cx+3.42,-27.4,.58,.6,1.18,2.26); solid(g,cx,-27.65,1.9,.3,1.8,TOP+.28)
    ANCH[g]=dict(truck=[cx,ty,.022],truckAxis='x',truckStand=[9.6,3.2],truckSides='beide Richtungen',gate=[cx,-26.87,ZF,5.0,round(TOP-.27,2)],lift=[cx,-29.8,.022],loadFrom='+y',liftAtTruck=ty+2.07,sign=[cx,-27.8,round(TOP+1.17,2)],lamps=dict(red=dict(group=g+'LampR',center=[cx+3.42,-27.642,3.11]),green=dict(group=g+'LampG',center=[cx+3.42,-27.642,2.59])),bollards=[[cx+s*2.98,-27.98] for s in(-1,1)])
def build():
    for f in(base,walls,roof,lights): f()
    dock(1); dock(2); rack()

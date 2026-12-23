"""H2Base ... H2Lights. Sections of the walls, portal, gate and eaves follow OP_Plot (../plot/build.py)."""
from common import *
from math import cos,sin,tau
bx,ext,fr,cb,rod,loft_,lathe_,flat=p.bx,p.ext,p.fr,p.cb,p.rod,p.loft,p.lathe,p.flat
SY=[19.16+4.92*i for i in range(5)]; BXs=[4.36+31.28*i/7 for i in range(8)]   # column axes: sides, back
def thin(g,c,x0,x1,y0,y1,z0,z1,b,face):
    ys=(y0,y1) if face=='y1' else (y1,y0)
    loft_(g,c,[[(x0+e,y,z0+e),(x1-e,y,z0+e),(x1-e,y,z1-e),(x0+e,y,z1-e)] for y,e in zip(ys,(0,b))])
def pane(g,c,u0,u1,w0,w1,z0,z1,b=.03): thin(g,c,u0,u1,min(w0,w1),max(w0,w1),z0,z1,b,'y1' if w1>0 else 'y0')
def rim(g,c,u0,u1,z0,z1,t,w0,w1):
    "Closed rectangular frame, 32 triangles"
    vs=[];fs=[]
    for a,b in((0,w0),(0,w1),(t,w1),(t,w0)): vs+=[(u0+a,b,z0+a),(u1-a,b,z0+a),(u1-a,b,z1-a),(u0+a,b,z1-a)]
    for k in range(4):
        for i in range(4): j=(i+1)%4; m=(k+1)%4; fs.append((k*4+i,k*4+j,m*4+j,m*4+i))
    p.add(g,c,vs,fs)
def turn_(fs):
    "Face order for the mirrored wall frames"
    X=p.state['X']; o,a,b,c=[V(X(*v)) for v in((0,0,0),(1,0,0),(0,1,0),(0,0,1))]; return fs if (a-o).cross(b-o).dot(c-o)>0 else [f[::-1] for f in fs]
def windows(g,a,b,n,z0,z1,half,wood):
    "n portrait windows with piers. a,b: clear bay"
    q=(b-a)/n; e=[a-.02]+[a+q*(i+.5)+s*half for i in range(n) for s in(-1,1)]+[b+.02]
    for i,(l,r) in enumerate(zip(e[::2],e[1::2])):
        bx(g,ZIN,l,r,-.08,.08,z0-.02,z1+.02); pane(g,wood,l+.015,r-.015,.07,.13,z0+.02,z1-.01,.02); pane(g,PAN,l+.015,r-.015,-.07,-.12,z0+.02,z1-.01,.02)
    for l,r in zip(e[1::2],e[2::2]):
        rim(g,STE,l-.01,r+.01,z0,z1,.075,-.13,.15); q=[(l+.055,z0+.065),(r-.055,z0+.065),(r-.055,z1-.065),(l+.055,z1-.065)]
        p.add(g,GLA,[(u,w,z) for w in(-.012,.012) for u,z in q],turn_([(0,1,2,3),(7,6,5,4)]),False)
def bay(g,l,r,kind,tl=.13,tr=.13):
    "One bay between two column axes, local axes u along the wall, w outward"
    a,b=l+tl,r-tr; L=b-a; core=lambda z0,z1: bx(g,ZIN,l,r,-.08,.08,z0,z1)
    n=max(1,round(L/1.55)); cas=lambda c,z0,z1: [pane(g,c,a+.015+L*i/n,a-.015+L*(i+1)/n,.07,.13,z0,z1) for i in range(n)]
    pane(g,PAN,a+.02,b-.02,.07,.13,4.92,5.92); 
    if kind in('win','solid'):
        cas(PAN,.45,2.08); pane(g,BLU,a+.02,b-.02,.07,.15,2.11,2.33,.02)
    if kind=='win':
        core(.36,2.42); core(4.80,5.96); pane(g,PAN,a+.02,b-.02,-.07,-.12,.45,2.32); pane(g,PAN,a+.02,b-.02,-.07,-.12,4.94,5.92)
        ext(g,STE,[(-.17,2.36),(.17,2.36),(.24,2.39),(.24,2.43),(-.17,2.46)],a,b,'x'); bx(g,STE,a,b,-.16,.18,4.78,4.88)
        windows(g,a,b,n,2.44,4.80,.50,WOO)
    if kind=='solid':
        core(.36,5.96); cas(PAN,2.37,4.86); [pane(g,PAN,a+.02,b-.02,-.07,-.12,*z) for z in((.45,2.32),(2.36,4.86),(4.94,5.92))]
    if kind=='slat':
        core(.36,5.96); [pane(g,PAN,a+.02,b-.02,-.07,-.12,*z) for z in((.45,2.32),(2.36,4.86),(4.94,5.92))]
        pane(g,STE,a+.02,b-.02,.07,.11,.45,4.88,.01)
        m=round(L/.33)
        for i in range(m):
            u=a+L*(i+.5)/m; d=.07 if i%3==1 else 0; ext(g,WOD if i%3==1 else WOO,[(u-.13,.10),(u+.13,.10),(u+.10,.23+d),(u-.10,.23+d)],.5,4.84,'z')
    if kind=='tall':
        core(.36,.78); core(4.62,5.96); pane(g,PAN,a+.02,b-.02,-.07,-.12,4.94,5.92); pane(g,PAN,a+.02,b-.02,.07,.13,.45,.68); pane(g,PAN,a+.02,b-.02,-.07,-.12,.45,.72)
        rim(g,STE,a+.02,b-.02,.70,4.70,.10,-.16,.34); windows(g,a+.12,b-.12,round(L/1.45),.80,4.60,.60,WOD)
def wall(g,cols,lo,hi,kinds,ends=(),corner=True):
    ext(g,STE,[(-.155,0),(.165,0),(.165,.34),(.13,.42),(-.13,.42),(-.155,.38)],lo,hi,'x')
    for i,u in enumerate(cols):
        if i in ends: cb(g,STE,u-.17,u+.17,-.21,.21,0,5.985,.03,'z')
        else:
            bx(g,STE,u-.13,u+.13,.13,.2,0,5.975); bx(g,STE,u-.04,u+.04,-.16,.13,0,5.975); bx(g,STE,u-.13,u+.13,-.22,-.16,0,5.94)
    for i,(a,b) in enumerate(zip(cols,cols[1:])): bay(g,a,b,kinds[i],.17 if i in ends else .13,.17 if i+1 in ends else .13)
def grid(x0,x1,y0,y1,nx,ny,g,z,c,gap,joint):
    xs=[x0+(x1-x0)*i/nx for i in range(nx+1)]; ys=[y0+(y1-y0)*i/ny for i in range(ny+1)]; h=gap/2; T=[];J=[]
    for a,b in zip(xs,xs[1:]):
        for q,d in zip(ys,ys[1:]): T.append([(a+h,q+h),(b-h,q+h),(b-h,d-h),(a+h,d-h)])
    cl=lambda v,l,r:(max(v-h,l),min(v+h,r))
    for x in xs: l,r=cl(x,x0,x1); J.append([(l,y0),(r,y0),(r,y1),(l,y1)])
    for y in ys:
        l,r=cl(y,y0,y1)
        for a,b in zip(xs,xs[1:]): J.append([(a+h,l),(b-h,l),(b-h,r),(a+h,r)])
    flat(g,c,T,z); flat(g,joint,J,z)
def base():
    g='H2Base'; SUB='7E888C'; grid(4.3,35.7,19.3,38.7,7,4,g,.025,'B9C0C2',.05,SUB)
    fr(g,SUB,4,36,19,19.3,-.025,.025,.012,'z1'); fr(g,SUB,4,36,38.7,39,-.025,.025,.012,'z1')
    for a,b in((4,4.3),(35.7,36)): bx(g,SUB,a,b,19.3,38.7,-.025,.025)
    for q in((4.01,4.23,19.02,38.98),(35.77,35.99,19.02,38.98),(4.25,35.75,38.76,38.98),(4.25,9.4,19.02,19.24),(14.6,35.75,19.02,19.24)): fr(g,SUB,*q,.02,.15,.02,'z1')
    def plate(x,y):
        fr(g,STE,x-.21,x+.21,y-.21,y+.21,.02,.17,.012,'z1')
        for i in(-1,1): rod(g,STE,(x+.13*i,y+.13*i,.16),(x+.13*i,y+.13*i,.27),.018,4)
    for y in SY[1:-1]: plate(4.12,y); plate(35.88,y)
    for x in BXs[1:-1]: plate(x,38.87)
    ln=lambda c,x0,x1,y0,y1: bx(g,c,x0,x1,y0,y1,.023,.035)
    # safety line in front of the machines, lane edge, door zone, shelf bay, parking place of the jack
    ln(AMB,9.2,35.2,30.25,30.35); ln(AMB,7.8,7.9,31.2,37.0); ln(AMB,7.9,35.2,36.9,37.0)
    for x in(9.0,14.9): ln(WHI,x,x+.1,19.9,24.6)
    for i in range(6): x=9.3+i*.92; ext(g,AMB,[(x,19.95),(x+.35,19.95),(x+.85,20.75),(x+.5,20.75)],.023,.035,'z')
    for x in range(17,33,5): ln(WHI,x,x+2.2,24.95,25.05)
    for x,s in((16.2,1),(33.6,-1)): 
        for i in range(2): ext(g,WHI,[(x+s*(.3*i),24.72),(x+s*(.28+.3*i),25),(x+s*.3*i,25.28),(x+s*(-.18+.3*i),25.28),(x+s*(.10+.3*i),25),(x+s*(-.18+.3*i),24.72)],.023,.035,'z')
    ln(AMB,5.45,5.53,23.1,26.9); 
    for y in(23.1,26.82): ln(AMB,4.5,5.45,y,y+.08)
    for x in(6.95,7.97): ln(WHI,x,x+.08,26.95,29.2)
    ln(WHI,7.03,7.97,29.12,29.2)
    solid(g,20,29,32,20,.05,-.025)
def sides():
    def one(g):
        wall(g,SY,19,39,('win',)*4,(0,4))
        for y,z in((19.64,0),(38.36,0)):
            rod(g,ZIN,(y,.32,.2),(y,.32,5.45),.078,8); fr(g,ZIN,y-.2,y+.2,.18,.67,5.45,5.84,.05,'z0'); rod(g,ZIN,(y,.32,.24),(y,.54,.05),.078,6)
            for h in(.75,2.65,5.1): bx(g,STE,y-.11,y+.11,.12,.42,h-.035,h+.035)
        for z0,z1 in((.5,5.7),(5.7,.5)): rod(g,STE,(SY[0]+.14,-.17,z0),(SY[1]-.1,-.17,z1),.028,4)
    with p.frame(lambda u,w,z:(4.12-w,u,z)): one('H2Left')
    with p.frame(lambda u,w,z:(35.88+w,u,z)): one('H2Right')
    for g,x in(('H2Left',4.12),('H2Right',35.88)): solid(g,x,29,.29,20,5.96)
    g='H2Back'
    with p.frame(lambda u,w,z:(u,38.87+w,z)):
        wall(g,BXs,4.24,35.76,('solid','win','solid','solid','solid','win','solid'))
        for u in((BXs[3]+BXs[4])/2,):       # ventilation louvre
            bx(g,STE,u-.95,u+.95,.12,.2,2.75,4.45)
            for k in range(6): ext(g,ZIN,[(.18,2.90+k*.25),(.29,2.84+k*.25),(.29,2.89+k*.25),(.18,3.08+k*.25)],u-.86,u+.86,'x')
    solid(g,20,38.87,31.52,.32,5.96)
def front():
    g='H2Front'
    with p.frame(lambda u,w,z:(u,19.13-w,z)):
        wall(g,[4.28,8.95],4.24,9.5,('win',),()); wall(g,[15.05,17.6,24.7,28.3,35.4],14.5,35.76,('slat','tall','slat','tall'),())
        for a,b in((8.95,9.49),(14.51,15.05),(35.4,35.75)): bx(g,ZIN,a,b,-.08,.08,.36,5.96)
        for a,b in((9.1,9.47),(14.53,14.9),(35.55,35.74)): pane(g,PAN,a,b,-.07,-.12,.45,5.92,.02)
        pane(g,PAN,35.55,35.74,.07,.13,.45,5.0,.02)
        for a,b in((3.9,8.88),(15.12,36.1)): ext(g,BLU,[(.11,5.08),(.29,5.08),(.37,5.16),(.37,5.74),(.29,5.82),(.11,5.82)],a,b,'x')
        for x in(21.15,31.85):   # wall lamps above the windows
            rod(g,STE,(x,.36,5.45),(x,.85,5.62),.03,5); rod(g,STE,(x,.94,5.60),(x,.78,5.42),.04,8,.14); rod(g,LAM,(x,.783,5.425),(x,.766,5.406),.10,8)
    # portal: timber piers, tower with cabinet symbol, canopy
    with p.shift(24,30):
        for s in(-1,1):
            x=-12+s*2.52; o=-12+s*2.98
            cb(g,BLU,*sorted((x,o)),-11.76,-10.69,.7,4.7,.03,'z'); fr(g,STE,*sorted((-12+s*2.5,-12+s*3.03)),-11.82,-10.64,0,.92,.03,'z1')
            fr(g,LAM,*sorted((-12+s*2.7,-12+s*2.8)),-11.785,-11.75,1.3,4.3,.01,'y0')
        cb(g,STE,-15.12,-8.88,-11.7,-10.66,4.66,7.04,.03,'z')
        for a,b in((-15.06,-13.54),(-10.46,-8.94)): fr(g,WOO,a,b,-11.8,-11.69,4.9,7.0,.03,'y0')
        for a,b in((-15.06,-13.54),(-10.46,-8.94)):
            for k in range(3): u=a+(b-a)*(k+1)/4; bx(g,WOD,u-.03,u+.03,-11.815,-11.79,4.94,6.96)
        fr(g,BLU,-13.5,-10.5,-11.86,-11.69,4.9,7.0,.03,'y0')
        for a,b in((-15.06,-12.03),(-11.97,-8.94)): fr(g,BLU,a,b,-10.67,-10.6,6.75,7.0,.02,'y1')
        for x,f in((-15.12,'x0'),(-8.88,'x1')): fr(g,BLU,x-.05,x+.05,-11.62,-10.74,5.86,7.0,.02,f)
        fr(g,ZIN,-15.24,-8.76,-11.9,-10.52,7.0,7.12,.03,'z1')
        S=lambda c,a,b,z0,z1,y=-11.95: bx(g,c,-12+a,-12+b,y,-11.85,z0+.13,z1+.13)
        S(PAN,-.66,.66,6.62,6.74); S(PAN,-.60,-.03,5.32,6.58); S(PAN,.03,.60,5.32,6.58); S(PAN,-.56,-.42,5.16,5.32); S(PAN,.42,.56,5.16,5.32)
        for s in(-1,1): S(BLU,*sorted((s*.10,s*.16)),5.78,6.12,-11.97)
        ext(g,STE,[(-11.7,4.66),(-13.42,4.70),(-13.42,4.88),(-11.7,4.98)],-15.4,-8.6,'x'); ext(g,BLU,[(-13.41,4.66),(-13.54,4.70),(-13.54,4.93),(-13.41,4.95)],-15.44,-8.56,'x')
        for i in range(9): x=-14.9+i*.725; ext(g,WOO,[(-11.88,4.625),(-13.36,4.66),(-13.36,4.72),(-11.88,4.70)],x-.25,x+.25,'x')
        for x in(-14.6,-9.4): rod(g,ZIN,(x,-13.2,4.86),(x,-11.76,6.2),.035,6); bx(g,STE,x-.09,x+.09,-11.86,-11.78,6.1,6.32)
    solid(g,6.87,19.13,5.26,.35,5.96); solid(g,25.13,19.13,21.26,.35,5.96); solid(g,12,18.45,5,2.4,1.31,4.65)
def gate():
    g='H2Gate'; G='3C515D'
    with p.shift(24,30):
        for s in(-1,1):
            x=-12+s*2.559; bx(g,G,x-.059,x+.059,-10.2225,-10.0775,0,4.36); bx(g,G,x-.059,x+.059,-9.83,-4.66,4.6075,4.7525)
            for i in range(5):
                r_=lambda t:[(x+e,-9.83-r*cos(t),4.36+r*sin(t)) for e,r in((-.058,.2475),(.058,.2475),(.058,.3925),(-.058,.3925))]; loft_(g,G,[r_(i*tau/20),r_((i+1)*tau/20)])
            bx(g,G,*sorted((-12+s*2.505,-12+s*2.64)),-10.72,-10.21,.02,4.69)
            for z in(.5,1.7,2.9,4.1): bx(g,G,*sorted((-12+s*2.6,-12+s*2.68)),-10.6,-10.05,z-.05,z+.05)
            bx(g,G,x-.04,x+.04,-5.97,-5.87,4.74,5.1); bx(g,G,x-.04,x+.04,-9.75,-9.65,4.7,5.98); cb(g,G,x-.13,x+.13,-10.62,-10.3,4.78,5.1,.03,'x')
            X=-12+s*2.7; Y=-12.21  # bollards and corner guards
            lathe_(g,STE,X,Y,[(.145,0),(.145,.05),(.12,.08)],8); lathe_(g,AMB,X,Y,[(.105,.06),(.105,1.06),(.085,1.13),(.04,1.16)],8)
            for z in(.55,.85): lathe_(g,STE,X,Y,[(.112,z),(.112,z+.13)],8)
            solid(g,X+24,Y+30,.29,.29,1.16)
            for z in(.06,.34,.62): bx(g,AMB,*sorted((-12+s*2.51,-12+s*3.05)),-11.86,-11.815,z,z+.2)
            bx(g,STE,*sorted((-12+s*2.52,-12+s*3.035)),-11.85,-11.812,.04,.86)
        bx(g,G,-14.64,-9.36,-10.655,-10.33,4.655,4.79); bx(g,G,-14.51,-9.49,-10.65,-10.37,4.48,4.66)
        rod(g,ZIN,(-14.5,-10.46,4.94),(-9.5,-10.46,4.94),.055,8)
        for x in(-13.7,-10.3): rod(g,G,(x-.12,-10.46,4.94),(x+.12,-10.46,4.94),.11,10)
        cb(g,AMB,-9.42,-8.98,-10.64,-10.28,4.81,5.13,.03,'x')
        # door leaf parked under the roof, eight panels of 0.58 as in OP_Plot
        for i in range(8):
            y=-9.2+i*.58; fr(g,'CCD4CE',-14.492,-9.508,y-.285,y+.285,4.648,4.712,.02,'z0')
            pass
        for x in(-13.6,-10.4): bx(g,G,x-.05,x+.05,-9.3,-5.05,4.70,4.735)
def roof():
    g='H2Roof'; X0,X1,N0,N1=3.675,36.325,8.88,15.12; O0,O1=6.4,33.6; R=[SY[i]+2.46 for i in range(4)]; H=1.45; T=[(X0,N0,18.64,19.3),(N1,X1,18.64,19.3)]; lo=19.3
    for c in R: T+=[(X0,X1,lo,c-H),(X0,O0,c-H,c+H),(O1,X1,c-H,c+H)]; lo=c+H
    T.append((X0,X1,lo,39.36))
    for l,r,b,t in T:
        bx(g,MEM,l,r,b,t,5.96,6.2)
        if b<19: continue
        il,ir,ib,it=max(l,4.3),min(r,35.7),max(b,19.42),min(t,38.66); bx(g,PAN,il,ir,ib,it,5.925,5.96)
        if r-l>9:
            for k in range(5): x=7.2+k*6.4; ext(g,ZIN,[(x-.06,6.19),(x-.03,6.225),(x+.03,6.225),(x+.06,6.19)],max(b,18.8)+.01,min(t,39.2)-.01,'y')
    for c in R:   # north light sheds, steep glass towards the front
        for s in(-1,1): bx(g,STE,O0-.17,O1+.17,*sorted((c+s*(H-.02),c+s*(H+.15))),5.9,6.46); bx(g,STE,*sorted(((O0 if s<0 else O1)-s*.02,(O0 if s<0 else O1)+s*.17)),c-H,c+H,5.9,6.46)
        a,b=O0-.12,O1+.12; f0,f1,zt=c-1.52,c-1.18,7.52
        ext(g,PAN,[(f1-.02,zt-.05),(c+1.55,6.44),(c+1.55,6.50),(f1-.02,zt+.01)],a,b,'x'); ext(g,ZIN,[(f1-.10,zt+.04),(f1-.02,zt+.005),(c+1.72,6.485),(c+1.72,6.55),(f1-.02,zt+.09)],a-.1,b+.1,'x')
        ext(g,STE,[(f0-.07,6.44),(f0+.09,6.44),(f0+.09,6.56),(f0-.07,6.56)],a-.012,b+.012,'x'); ext(g,STE,[(f1-.09,zt-.12),(f1+.05,zt-.12),(f1+.05,zt-.01),(f1-.09,zt+.03)],a-.012,b+.012,'x')
        ext(g,GLA,[(f0-.012,6.55),(f0+.012,6.55),(f1-.02+.012,zt-.11),(f1-.02-.012,zt-.11)],a+.03,b-.03,'x')
        n=6
        for i in range(n+1): x=a+.04+(b-a-.08)*i/n; ext(g,STE,[(f0-.045,6.55),(f0+.045,6.55),(f1+.025,zt-.1),(f1-.065,zt-.1)],x-.04,x+.04,'x')
        for x in(a-.03,b+.03): ext(g,BLU,[(f0-.02,6.45),(c+1.55,6.45),(c+1.55,6.49),(f1-.03,zt+.0),(f1-.07,zt+.0)],x-.035,x+.035,'x')
    def para(a,b,ax,at):
        e=.08 if ax=='x' else 0; ext(g,STE,[(at-.11,5.88),(at+.11,5.88),(at+.11,6.62),(at-.11,6.62)],a,b,ax); ext(g,ZIN,[(at-.19,6.6),(at+.19,6.6),(at+.19,6.66),(at+.1,6.71),(at-.1,6.71),(at-.19,6.66)],a-e,b+e,ax)
    para(3.55,N0-.12,'x',18.66); para(N1+.12,36.45,'x',18.66); para(3.55,36.45,'x',39.34); para(18.75,39.25,'y',3.66); para(18.75,39.25,'y',36.34)
    for s in(-1,1):
        X=lambda v:20+s*(16.34+v)
        ext(g,ZIN,[(X(.1),5.92),(X(.13),5.84),(X(.37),5.84),(X(.42),6.02),(X(.37),6.02),(X(.33),5.89),(X(.17),5.89),(X(.15),6.02),(X(.1),6.02)],18.6,39.4,'y')
        for y in(18.59,39.36): ext(g,ZIN,[(X(.1),5.92),(X(.13),5.83),(X(.37),5.83),(X(.43),6.03),(X(.1),6.03)],y,y+.05,'y')
        for y in(19.64,38.36): rod(g,ZIN,(X(.24),y,5.86),(X(.2),y,5.76),.07,6)
    for y in SY[1:-1]:
        for z in(5.14,5.82): bx(g,STE,4.32,35.68,y-.1,y+.1,z-.08,z+.08)
        n=10; d=31.36/n
        for i in range(n): x=4.32+i*d; a,b=(5.8,5.16) if i%2==0 else (5.16,5.8); rod(g,STE,(x+.04,y,a),(x+d-.04,y,b),.062,4)
    for a,b in((19.40,19.58),(38.45,38.6)): bx(g,STE,4.31,35.69,a,b,5.5,5.95)
    for x,y in((11,33.92),(29,33.92)):    # roof ventilators between the sheds
        lathe_(g,ZIN,x,y,[(.42,6.19),(.36,6.34),(.30,6.40),(.30,6.95)],8); lathe_(g,STE,x,y,[(.52,6.98),(.52,7.08),(.12,7.30)],8); lathe_(g,STE,x,y,[(.24,6.94),(.24,6.99)],6)
    solid(g,20,29,32.65,20.72,.24,5.96)
def lights():
    g='H2Lights'
    for y in SY[1:-1]:
        for x in(17.6,25,32.4) if y<25 else (8,16,24,32):
            ext(g,STE,[(y-.25,4.90),(y+.25,4.90),(y+.13,5.0),(y-.13,5.0)],x-1.5,x+1.5,'x')
            for s in(-.12,.12): bx(g,LAM,x-1.4,x+1.4,y+s-.05,y+s+.05,4.835,4.91)
            for e in(-1.1,1.1): rod(g,STE,(x+e,y,4.98),(x+e,y,5.09),.02,4)
def build():
    for f in(base,sides,front,gate,roof,lights): f()
    G={k for k in p.parts}; p.cull({g:{g} for g in G}); take()
    ANCH['H2Gate']=dict(opening=[12,19.4,.025,5.0,4.48]); 

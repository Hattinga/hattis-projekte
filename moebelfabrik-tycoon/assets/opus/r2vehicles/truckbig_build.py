"""OP_TruckBig. Front -Y, driver side L = +X, origin on the ground between the axles. Cab helpers follow ../truck/truck_build.py.  bash run.sh truckbig_build.py"""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
ME=Path(__file__).resolve().parent; sys.path[:0]=[str(ME.parent/'vehicles')]; sys.path.append(str(ME.parent/'truck'))
import common; from common import *
from pallet import pallet
common.here=ME
COL.update(WoodA='e8bf8c',WoodB='f0cfa0',WoodC='c8905b')
r4=lambda c:[round(float(x),4) for x in c]
def bx(n,lo,hi): return dict(name=n,center=r4([(a+b)/2 for a,b in zip(lo,hi)]),size=r4([b-a for a,b in zip(lo,hi)]),yaw=0)
def span(k,lo,hi,r=0,seg=1): box(k,[(a+b)/2 for a,b in zip(lo,hi)],[abs(b-a) for a,b in zip(lo,hi)],r if r>.006 else 0,seg)
def mirror(x0,x1,y,z,h,foot):
    xm=(x0+x1)/2
    for s in(-1,1): tube('Black',[(foot[0],foot[1],foot[2]+s*.17+.10),(xm,y+.01,z+s*(h/2-.05))],.014,6)
    loft('Black',[[V((xm+(px-xm)*k,yy,z+(pz-z)*k)) for px,pz in rnd_([(x0,z-h/2),(x1,z-h/2),(x1,z+h/2),(x0,z+h/2)],.03,2)] for yy,k in((y-.055,.62),(y-.02,.96),(y+.03,1))])
    skin('Nickel',rnd_([(x0+.012,z-h/2+.012),(x1-.012,z-h/2+.012),(x1-.012,z+h/2-.012),(x0+.012,z+h/2-.012)],.02,1),lambda u,v,d:V((u,y+.033-d,v)),.006,e=0)
def bench(w,y0,y1,z,top_,x):
    loft('Sand',[[V((xx,y,zz)) for y,zz in((y0,z-.16),(y0,z-.03),(y0+.03,z-.004),(y0+.12,z),(y1+.10,z),(y1+.10,z-.16))] for xx in(-w,w)],b_=.012)
    loft('Sand',[[V((xx,y,zz)) for y,zz in((y1+.0,z-.05),(y1+.045,top_-.03),(y1+.065,top_),(y1+.135,top_),(y1+.145,top_-.03),(y1+.125,z-.05))] for xx in(-w,w)],b_=.012)
    box('Black',(0,(y0+y1)/2+.05,z-.21),(2*w-.08,y1-y0,.13),0)
    for q in(x,-x): box('Black',(q,y1+.100,top_+.115),(.26,.055,.15),.016); box('Black',(q,y1+.105,top_+.02),(.06,.02,.08),0)
def steering(g,c,tilt,r,base):
    n=V((0,math.cos(tilt),math.sin(tilt))); c=V(c); d=(V(base)-c).normalized(); cyl('Black',c-n*.035,V(base),.022,8)
    g0=state['g']; group(g); q=frame(n)
    tube('Black',[c+q@V((r*math.cos(t),r*math.sin(t),0)) for t in[2*math.pi*i/16 for i in range(16)]],.0145,5,closed=True)
    lathe('Black',[(0,-.03),(.045,-.03),(.05,0),(.036,.014),(0,.014)],c,n,8)
    up=q.inverted()@V((0,0,1)); a0=math.atan2(up.y,up.x)
    for a in(math.pi/2,-math.pi/2,math.pi): t=a0+a; tube('Black',[c-n*.008,c+q@V((r*math.cos(t),r*math.sin(t),0))],.012,4)
    group(g0); return dict(pivot=r4(c),axis=[round(x,5) for x in n],radius=r,range=[-110,110],note='Achse zeigt zum Fahrer')
A=2.55; R,W,TX=.48,.26,.935; AR=.555; SILL=.52
D=1.14; B0,B1=-1.72,4.45; EDGE=1.09; LX=1.15              # deck height, deck length, deck half width, outermost point of the folded boards
PY=(-.50,1.35,3.20); POSTS=(B0+.05,.425,2.275,B1-.05); RU=2.86   # pallet centres, roof posts, lower edge of the roof frame
F0,CB,BELT_,TOPZ=-3.95,-1.86,1.62,2.66                      # cab: front edge of the sides, rear wall, window line, top of the sides
def truck():
    reset(); hub=dict(TruckLFront=(TX,-A,R),TruckRFront=(-TX,-A,R),TruckLBack=(TX,A,R),TruckRBack=(-TX,A,R))
    for n,c in hub.items(): wheel(n,c,R,W)
    group('Truck'); tab=[(.5,1.095),(1.13,1.140),(1.70,1.135),(2.20,1.110),(2.70,1.070)]
    fx=lambda y,z: lerp(tab,z)-.07*min(max((-3.60-y)/.35,0),1)
    P=lambda y,z,d:V((fx(y,z)-d,y,z)); VS=(1.70,2.20); US0=(-3.6,)
    ap=lambda z,o=0: F0+.15*max(z-BELT_,0)+o
    skirt=[(CB,SILL),(CB,1.125),(F0,1.125),(F0,.62),(F0+.10,.56),(F0+.10,SILL)]+arc(-A,R,AR,SILL)
    door=[(-3.70,1.135),(-2.42,1.135),(-2.42,TOPZ),(ap(TOPZ,.13),TOPZ),(-3.70,1.80)]
    dh=rnd_([(-3.60,1.68),(-2.53,1.68),(-2.53,2.53),(-3.62+.08,2.53),(-3.60,2.0)],.06)
    for m in(False,True):
        with at(mirror=m):
            skin('Brand',skirt,P,.04,us=US0,back_=False); skin('Brand',door,P,.042,[dh],us=US0,vs=VS); pane(dh,P,vs=(2.20,))
            skin('Brand',[(F0,1.135),(-3.714,1.135),(-3.714,1.795),(ap(TOPZ,.115),TOPZ),(ap(TOPZ),TOPZ),(F0,BELT_)],P,.045,vs=VS)
            skin('Brand',[(-2.406,1.135),(CB,1.135),(CB,TOPZ),(-2.406,TOPZ)],P,.045,vs=VS)
            for a in(-3.707,-2.413): skin('Black',[(a-.04,1.11),(a+.04,1.11),(a+.04,1.79),(a-.04,1.79)],lambda y,z,d:P(y,z,d+.018),.006,e=0,back_=False)
            skin('Black',[(F0+.02,1.11),(CB-.02,1.11),(CB-.02,1.15),(F0+.02,1.15)],lambda y,z,d:P(y,z,d+.02),.006,us=US0,e=0,back_=False)
            flare(-A,R,AR,SILL,1.135,1.195); house(-A,R,AR,.52,1.09,.55)
            for a,b in((F0+.01,-3.725),(-3.69,-2.43),(-2.395,CB-.01)):                 # double stripe, wider than on the small truck
                for z,h in((1.33,.09),(1.455,.025)): skin('Sand',[(a,z),(b,z),(b,z+h),(a,z+h)],lambda u,v,d:P(u,v,d-.0035),.012,us=US0,e=.003,back_=False)
            box('Black',(fx(-2.6,1.58)+.010,-2.62,1.585),(.026,.19,.036),0)
            tube('Black',[(1.12,-2.33,1.62),(1.175,-2.33,1.66),(1.155,-2.33,2.30),(1.085,-2.33,2.34)],.014,5)
            for i in range(5): span('Black',(fx(-2.1,2.0+i*.075)-.006,-2.24,1.985+i*.075),(fx(-2.1,2.0+i*.075)+.010,-1.96,2.020+i*.075))      # air intake in the rear corner
            mirror(1.125,1.262,-3.80,2.10,.52,(1.075,-3.73,2.0))
            span('Black',(.60,-3.86,.36),(1.075,-3.14,.50),.02); span('Nickel',(.80,-3.80,.500),(1.07,-3.20,.512)); span('Nickel',(1.02,-3.62,.79),(1.128,-3.24,.815)); span('Black',(1.00,-3.64,.815),(1.112,-3.22,.93))    # steps
            loft('Brand',[[V((x,y,z)) for x,z in((1.075+i,SILL),(1.115+i,SILL),(1.155+i,1.10),(1.10+i,1.10))] for y,i in((CB+.012,-.02),(CB+.10,-.02))])       # skirt behind the cab
    half=((0,0),(.5,.004),(.80,.018),(.92,.045),(1.0,.10),(1.014,.185)); RR=[]
    for y,z,b,q in((F0+.17,2.63,1,.2),(F0+.16,2.72,1,.6),(F0+.30,2.80,.7,1),(-3.2,2.835,0,1),(-2.4,2.835,0,1),(-1.93,2.81,0,.85),(-1.85,2.64,0,.2)):
        h=[(f*fx(y,z-dr*q),y+b*.06*f**3,z-dr*q) for f,dr in half]; RR.append([V((-x,yy,zz)) for x,yy,zz in h[:0:-1]]+[V(p) for p in h])
    sheet('Brand',RR,.03)
    # roof spoiler up to the tarp
    sp=[(-3.05,2.80),(-2.95,2.86),(-2.45,3.02),(-2.00,3.115),(-1.88,3.12),(-1.88,2.80)]
    loft('Brand',[[V((x,y+dy*(z>2.81),2.80+(z-2.80)*k)) for y,z in sp] for x,k,dy in((-1.00,.55,.10),(-.93,.90,.03),(-.60,1,0),(.60,1,0),(.93,.90,.03),(1.00,.55,.10))])
    for x in(-.70,-.35,0,.35,.70): box('Safety',(x,F0+.29-.02*(abs(x)<.4),2.812-.010*(abs(x)>.5)),(.13,.07,.045),0)
    # windscreen
    d_=V((0,.156,1.04)); sl=d_.normalized(); nr=V((0,-sl.z,sl.y)); base=V((0,F0-.06,BELT_)); Lw=d_.length
    W_=lambda u,v,d: base+V((u,.06*(u/1.07)**2,0))+sl*v-nr*d
    xs=lambda v:fx(F0+v*sl.y,BELT_+v*sl.z)-.004; US=(-.75,-.3,.3,.75)
    skin('Brand',[(-xs(0),0),(xs(0),0),(xs(Lw*.55),Lw*.55),(xs(Lw),Lw),(-xs(Lw),Lw),(-xs(Lw*.55),Lw*.55)],W_,.04,[wh:=rnd_([(-.985,.055),(.985,.055),(.945,Lw-.09),(-.945,Lw-.09)],.07)],us=US); pane(wh,W_,us=US)
    for x,q in((-.62,.52),(-.02,.52),(.55,.36)): tube('Black',[W_(x,.065,-.012),W_(x+q,.19,-.018)],.010,4)
    loft('Black',[[W_(u,v,d) for v,d in((Lw-.07,-.004),(Lw-.13,-.19),(Lw-.11,-.20),(Lw-.01,-.004))] for u in(-1.0,-.55,0,.55,1.0)])
    # face: tall grille, lamps low in the bumper
    yf=lambda x:F0-.115+.115*abs(x/1.07)**3
    F=lambda u,v,d:V((u,yf(u)+d,v)); UF=(-.95,-.75,-.4,.4,.75,.95); e=lambda z:fx(F0,z)
    skin('Brand',[(-e(.78),.78),(e(.78),.78),(e(1.13),1.13),(e(1.645),1.645),(-e(1.645),1.645),(-e(1.13),1.13)],F,.05,us=UF)
    skin('Black',rnd_([(-.70,.80),(.70,.80),(.84,1.50),(-.84,1.50)],.07,3),lambda u,v,d:F(u,v,d-.014),.03,us=UF,e=.006)
    for i in range(6): w=.655+i*.023; loft('Nickel',[[V((x,yf(x)-.014+dy,.875+i*.108+dz)) for dy,dz in((-.026,-.022),(-.032,.012),(-.006,.022),(-.002,-.022))] for x in(-w,-.4,.4,w)])
    for s in(-1,1):
        for z,h in((1.33,.09),(1.455,.025)):
            a,b=sorted((s*(e(z)-.01),s*.875)); skin('Sand',[(a,z),(b,z),(b,z+h),(a,z+h)],lambda u,v,d:F(u,v,d-.0035),.012,us=UF,e=.003,back_=False)
    skin('Black',[(-.98,1.555),(.98,1.555),(.98,1.615),(-.98,1.615)],lambda u,v,d:F(u,v,d-.006+(v-1.555)*.27),.012,us=UF,e=.003,back_=False)
    bz=lambda x:yf(x*.88)
    loft('Black',[[V((x,bz(x)+dy,z)) for dy,z in((.14,.34),(-.02,.34),(-.065,.40),(-.065,.70),(-.045,.775),(.14,.775))] for x in(-1.13,-.90,-.5,.5,.90,1.13)])
    for s in(-1,1):
        loft('Black',[[V((s*x,y,z)) for y,z in((y0,.34),(y0,.775),(y1,.775-t),(y1,.34+t))] for x,y0,y1,t in((1.0,F0-.05,-3.19,0),(1.13,F0-.03,-3.20,0))])
        q=lambda u,v,d:V((u,bz(u)-.065+d,v))
        skin('Nickel',rnd_([(s*.60,.47),(s*1.06,.47),(s*1.06,.69),(s*.60,.69)][::s],.035,2),lambda u,v,d:q(u,v,d-.012),.02,us=(-.9,.9),e=.004)
        for a,b in((.625,.80),(.82,.965)): skin('Lens',rnd_([(s*a,.495),(s*b,.495),(s*b,.665),(s*a,.665)][::s],.025,2),lambda u,v,d:q(u,v,d-.024),.012,us=(-.9,.9),e=.006,back_=False)
        skin('Safety',rnd_([(s*.985,.495),(s*1.04,.495),(s*1.04,.665),(s*.985,.665)][::s],.012,1),lambda u,v,d:q(u,v,d-.024),.012,e=.003,back_=False)
    y=bz(0)-.065; span('Nickel',(-.20,y-.012,.44),(.20,y+.01,.54)); span('Graphite',(-.48,y-.010,.60),(.48,y+.01,.70),.004)
    # rear wall
    f=lambda z:fx(0,z)
    skin('Brand',[(-f(1.13),1.13),(f(1.13),1.13),(f(1.70),1.70),(f(2.20),2.20),(f(TOPZ),TOPZ),(-f(TOPZ),TOPZ),(-f(2.20),2.20),(-f(1.70),1.70)],lambda u,v,d:V((u,CB-d,v)),.04)
    # inside
    S=(.46,-2.95,1.50)
    span('Black',(-1.09,-3.66,1.14),(1.09,CB-.03,1.225)); span('Black',(-1.02,F0+.02,1.14),(1.02,-3.66,1.225)); span('Black',(-.50,F0+.02,.62),(.50,CB-.06,1.14))
    loft('Black',[[V((x,yy,z)) for yy,z in((F0+.02,1.39),(-3.63,1.39),(-3.55,1.47),(-3.58,1.59),(-3.67,1.625),(F0+.03,1.63))] for x in(-1.03,1.03)],b_=.012)
    box('Lens',(.14,-3.562,1.53),(.20,.012,.06),0)
    bench(1.02,-3.23,-2.79,S[2],1.97,S[0]); st=steering('TruckBar',(S[0],-3.445,1.835),.74,.175,(S[0],-3.61,1.59))
    span('Sand',(-1.02,-2.42,1.225),(1.02,CB-.05,1.80),.02)                                   # bunk behind the seats
    # chassis
    for s in(-1,1):
        span('Black',(s*.43-.045,CB-.1,.72),(s*.43+.045,B1-.04,.94))
        for y in(-1.2,-.1,1.1,3.35,4.1): span('Black',(s*.44,y-.04,.94),(s*.80,y+.04,1.045))
        a=[math.radians(q) for q in(10,30,50,70,90,110,130,150,170)]
        loft('Black',[[V((x,A-r*math.cos(t),R+r*math.sin(t))) for x,r in((s*.765,.527),(s*1.085,.527),(s*1.085,.545),(s*.765,.545))] for t in a])
        for y in(A-.565,A+.550): span('Black',(s*.79,y,.24),(s*1.075,y+.015,.62))
    for y in(-1.3,.9,3.7): span('Black',(-.39,y-.04,.74),(.39,y+.04,.90))
    cyl('Black',(-.80,A,R),(.80,A,R),.065,8); cyl('Black',(-.60,-A,R),(.60,-A,R),.05,8); ball('Black',(0,A,R),.16,seg=8); cyl('Black',(0,-1.9,.70),(0,A,R+.03),.04,6)
    # tank left (+x), battery box and air bottles right, guards
    span('Nickel',(.55,-1.55,.44),(1.02,-.20,.90),.07,2)
    for y in(-1.25,-.50): span('Black',(.545,y-.025,.432),(1.028,y+.025,.908),.07,2)
    cyl('Black',(.95,-.42,.885),(.95,-.42,.945),.045,10)
    span('Graphite',(-1.02,-1.55,.46),(-.56,-.85,.90),.014); span('Black',(-1.035,-1.48,.52),(-1.018,-.92,.84)); box('Nickel',(-1.040,-1.20,.74),(.012,.14,.05),0)
    for z in(.58,.80): cyl('Nickel',(-.88,-.72,z),(-.88,-.02,z),.095,10)
    for s,y0 in((-1,.12),(1,-.06)):
        for z in(.56,.76): span('Nickel',(s*1.00,y0,z-.04),(s*1.03,1.90,z+.04))
        for y in(y0+.12,1.0,1.78): span('Black',(s*.96,y-.03,.50),(s*1.00,y+.03,1.045))
    for s in(-1,1): span('Graphite',(s*.56,3.24,.52),(s*1.02,3.98,.96),.014); span('Black',(s*1.015,3.31,.58),(s*1.032,3.91,.90)); box('Nickel',(s*1.036,3.61,.80),(.012,.16,.05),0)
    # deck
    span('Black',(-1.075,B0+.012,1.045),(1.075,B1-.012,1.125))
    for i in range(8): span('Sand',(-1.040+i*.2613,B0+.05,1.115),(-1.040+i*.2613+.2513,B1-.05,D))
    for s in(-1,1): span('Nickel',(s*1.052,B0,1.06),(s*EDGE,B1,D+.004))
    for y in(B0,B1-.04): span('Nickel',(-1.052,y,1.06),(1.052,y+.04,D+.004))
    for y in PY:                                                                                 # floor marks around every pallet place
        for sx in(-1,1):
            for sy in(-1,1): span('Safety',(sx*.425,y+sy*.40,D-.002),(sx*.465,y+sy*.665,D+.003)); span('Safety',(sx*.20,y+sy*.625,D-.002),(sx*.425,y+sy*.665,D+.003))
    # headwall, posts, roof frame, tarp
    span('Graphite',(-1.031,B0+.007,D-.01),(1.031,B0+.046,RU+.01))
    for i in range(7): x=-.90+i*.30; span('Nickel',(x-.03,B0+.030,D+.02),(x+.03,B0+.064,RU-.02))
    span('Brand',(-1.028,B0+.020,D-.008),(1.028,B0+.076,D+.36))
    for s in(-1,1):
        for y in POSTS: span('Nickel',(s*1.035,y-.03,D),(s*EDGE,y+.03,RU))
        span('Nickel',(s*1.035,B0,RU),(s*EDGE,B1,RU+.05))
        for y in POSTS[1:3]: span('Black',(s*1.028,y-.038,D+.02),(s*1.094,y+.038,D+.14))
    for y in(B0,.425-.03,2.275-.03,B1-.06): span('Nickel',(-1.035,y,RU),(1.035,y+.06,RU+.05))
    prof=[(-1.135,2.84),(-1.140,2.955),(-1.10,3.02),(-.80,3.09),(-.35,3.135),(0,3.145),(.35,3.135),(.80,3.09),(1.10,3.02),(1.140,2.955),(1.135,2.84)]
    ys=[B0-.03]+[B0+.02+(B1-B0-.04)*i/8 for i in range(9)]+[B1+.03]
    sheet('Brand',[[V((x*(1 if 0<i<10 else .985),y,z-(.012 if i%2==0 else 0)*(z>2.96)-(.03 if i in(0,10) else 0)*(z>2.96))) for x,z in prof] for i,y in enumerate(ys)],.022)
    for y,q in((B0-.022,1),(B1+.022,-1)): skin('Brand',[(-1.112,2.845),(1.112,2.845),(1.112,2.93),(1.07,2.985),(.80,3.045),(.35,3.09),(0,3.10),(-.35,3.09),(-.80,3.045),(-1.07,2.985),(-1.112,2.93)],lambda u,v,d:V((u,y+q*d,v)),.02,e=.004)
    for s in(-1,1):
        span('Sand',(s*1.134,B0+.0,2.870),(s*1.1425,B1,2.915))
        for i in range(12): y=B0+.25+i*(B1-B0-.5)/11; span('Black',(s*1.133,y-.02,2.80),(s*1.146,y+.02,2.865))                          # tarp buckles
        for a,b in((B0+.10,B0+.46),(B1-.46,B1-.10)):                                                                           # curtain pushed together
            n=6; st_=(b-a)/n; z=[(s*(1.052 if i%2 else 1.128),a+i*st_) for i in range(n+1)]
            prism('Sand',z+[(x-s*.020,yy) for x,yy in reversed(z)],D+.012,2.845,'xy')
            for q in(1.55,2.35): span('Black',(s*1.030,a-.012,q),(s*1.136,b+.012,q+.045))
    # side boards folded down
    for m in(False,True):
        with at(mirror=m):
            for a,b in zip(POSTS,POSTS[1:]):
                a+=.04; b-=.04
                span('Brand',(1.103,a,.715),(1.140,b,1.055),.009); span('Sand',(1.136,a+.03,.850),(1.1435,b-.03,.915)); span('Black',(1.099,a+.01,.700),(1.1445,b-.01,.728))
                for y in(a+.25,(a+b)/2,b-.25): span('Black',(1.075,y-.04,1.030),(1.147,y+.04,1.085))
                for y in(a+.09,b-.09): span('Black',(1.138,y-.03,.75),(1.150,y+.03,.82))
    # tail: board up, beam, lamps, bumper
    span('Brand',(-1.03,B1-.045,D+.012),(1.03,B1-.008,D+.42),.009); span('Black',(-1.034,B1-.05,D+.405),(1.034,B1-.003,D+.435)); span('Sand',(-.98,B1-.012,D+.18),(.98,B1-.003,D+.245))
    for x in(-.75,0,.75): span('Black',(x-.04,B1-.015,D-.06),(x+.04,B1+.010,D+.09))
    span('Black',(-1.06,B1-.10,.80),(1.06,B1-.002,1.04))
    for s in(-1,1):
        with at((s*.90,B1,0)):
            box('Black',(0,.018,.90),(.34,.070,.24),.012)
            for x,k in((-.105,'Stop'),(0,'Lens'),(.105,'Safety')): box(k,(-x*s,.052,.90),(.088,.018,.17),0)
        span('Black',(s*.52,B1-.06,.42),(s*.62,B1+.03,.85))
    loft('Black',[[V((x,yy-.04*(abs(x)>1.0),z)) for yy,z in((B1+.02,.40),(B1+.12,.40),(B1+.135,.42),(B1+.135,.53),(B1+.12,.55),(B1+.02,.55))] for x in(-1.10,-.95,.95,1.10)])
    for x in(-.75,.75): span('Stop',(x-.13,B1+.130,.445),(x+.13,B1+.141,.505))
    span('Nickel',(-.20,B1+.01,.70),(.20,B1+.022,.79))
    # pallets, places
    H=.43; Z=round(D+.145+.003,4); sl_=[]; pr=[]; pal=[]
    for p,cy in enumerate(PY,1):
        group(f'TruckPallet{p}'); pallet((0,cy,D+.0005),'WoodA','WoodB','WoodC',0,True)
        n0=len(pr)+1
        for l in range(3):
            for dy in(-.30,.30):
                for x in(-.207,.207): pr.append(dict(point=r4((x,cy+dy,Z+l*H)),yaw=90,pallet=p,layer=l+1,slots=[len(sl_)+1,len(sl_)+2])); sl_+=[[x,cy+dy+q,Z+l*H] for q in(-.15,.15)]
        pal.append(dict(group=f'TruckPallet{p}',center=r4((0,cy,D)),size=[.8,1.2,.145],pairs=[n0,len(pr)]))
    deliver('TruckBig',dict(wheels={n:dict(center=r4(c),axis=[1,0,0],radius=R,width=W) for n,c in hub.items()},recolor=['Truck_3855FA'],
      seat=dict(point=r4(S),forward=[0,-1,0],note='Oberkante Sitz unter der Hüfte; Platz für 1,12 m Armbreite und 0,95 m bis Scheitel'),steering=st,
      slots=[dict(point=r4(p),yaw=90) for p in sl_],pairs=pr,pallets=pal,goodsWidth=.29,layer=H,layerNote='Rohstuhl und lackierter Stuhl sind bei 0,29 m Breite 0,469 m hoch: Lagen auf 0,475 m setzen, Oberkante dann 2,71 m',
      lift=dict(side=LX,roof=2.80,note='Ein Stapler darf seitlich bis |x| = side + 0,03 heran. Ware beim Ein- und Ausfahren unter roof halten.'),
      door=[1.75,-3.10,0],rear=[0,5.35,0],
      collision=[bx('Base',(-.55,-4.05,.50),(.55,4.50,1.04)),bx('Cab',(-1.13,-4.10,1.13),(1.13,-1.86,2.83)),bx('Deck',(-1.15,-1.72,1.04),(1.15,4.45,1.14)),bx('Head',(-1.09,-1.72,1.14),(1.09,-1.65,2.86)),bx('Tail',(-1.04,4.40,1.14),(1.04,4.46,1.57)),bx('Roof',(-1.14,-1.75,2.86),(1.14,4.48,3.12))],replaces=[]))
truck()
for k,n in sorted(tally.items(),key=lambda t:-t[1])[:25]: print('  ',k,n)

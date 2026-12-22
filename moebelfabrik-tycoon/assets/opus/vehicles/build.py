"""OP_Pickup and OP_Van. Front -Y, driver side L = +X, origin on the ground between the axles.
blender -b --factory-startup -t 2 --python-exit-code 1 -P build.py"""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,__file__.replace('\\','/').rsplit('/',1)[0])
from common import *
SIDES=(False,True)
def side(fx): return lambda y,z,d: V((fx(y,z)-d,y,z))
def top(fx,rows,cols,bow,th=None,k='Brand',lift=0,part=1):
    R=[]
    for y,z,b,*q in rows:
        half=[]
        for f,dr in cols:
            dr*=q[0] if q else 1      # the skirt tucks in at the front and rear edge
            x=f*fx(y,z-dr)*part; half.append((x,y+b*bow*abs(f*part)**3,z-dr+lift))
        R.append([V((-x,y,z)) for x,y,z in half[:0:-1]]+[V(p) for p in half])
    sheet(k,R,th) if th else lid(k,R)
def lamps(yf,cz,x1,x2,r):
    for s in(-1,1):
        for x,rr in((x1,r),(x2,r*.8)):
            y=yf(x)-.004; lathe('Nickel',[(rr+.012,-.02),(rr+.010,.002)],(s*x,y,cz),(0,-1,0),12); lathe('Lens',[(rr,.0),(rr*.8,.012),(0,.018)],(s*x,y,cz),(0,-1,0),12)
def mirror(x0,x1,y,z,h,foot):
    for m in SIDES:
        with at(mirror=m):
            xm=(x0+x1)/2; tube('Black',[foot,(xm,y+.01,z-h/2+.02)],.013,6)
            loft('Black',[[V((xm+(px-xm)*k,yy,z+(pz-z)*k)) for px,pz in rnd_([(x0,z-h/2),(x1,z-h/2),(x1,z+h/2),(x0,z+h/2)],.03,2)] for yy,k in((y-.045,.62),(y-.02,.96),(y+.03,1))])
            skin('Nickel',rnd_([(x0+.012,z-h/2+.012),(x1-.012,z-h/2+.012),(x1-.012,z+h/2-.012),(x0+.012,z+h/2-.012)],.02,1),lambda u,v,d:V((u,y+.033-d,v)),.006,e=0)
def bench(w,y0,y1,z,top_,x):
    "Bench with driver headrest; the cushion top is the seat height"
    loft('Sand',[[V((xx,y,zz)) for y,zz in((y0,z-.16),(y0,z-.03),(y0+.03,z-.004),(y0+.12,z),(y1+.10,z),(y1+.10,z-.16))] for xx in(-w,w)],b_=.012)
    loft('Sand',[[V((xx,y,zz)) for y,zz in((y1+.0,z-.05),(y1+.045,top_-.03),(y1+.065,top_),(y1+.135,top_),(y1+.145,top_-.03),(y1+.125,z-.05))] for xx in(-w,w)],b_=.012)
    box('Black',(0,(y0+y1)/2+.05,z-.20),(2*w-.08,y1-y0,.10),0)
    for q in(x,-x-.16): box('Black',(q,y1+.100,top_+.115),(.26,.055,.15),.016); box('Black',(q,y1+.105,top_+.02),(.06,.02,.08),0)
def steering(g,c,tilt,r,base):
    "Wheel in its own group; column stays with the chassis"
    n=V((0,math.cos(tilt),math.sin(tilt))); c=V(c); d=(V(base)-c).normalized(); cyl('Black',c-n*.035,V(base),.022,8)
    g0=state['g']; group(g); q=frame(n)
    ring=[c+q@V((r*math.cos(t),r*math.sin(t),0)) for t in[2*math.pi*i/20 for i in range(16)]]; tube('Black',ring,.0145,5,closed=True)
    lathe('Black',[(0,-.03),(.045,-.03),(.05,0),(.036,.014),(0,.014)],c,n,8)
    up=q.inverted()@V((0,0,1)); a0=math.atan2(up.y,up.x)
    for a in(math.pi/2,-math.pi/2,math.pi):
        t=a0+a; e=c+q@V((r*math.cos(t),r*math.sin(t),0)); tube('Black',[c-n*.008,e],.012,4)
    group(g0); return dict(pivot=[round(x,4) for x in c],axis=[round(x,5) for x in n],radius=r,range=[-110,110],note='Achse zeigt zum Fahrer')
def stripes(P,parts,z0,z1):
    for a,b in parts: skin('Sand',[(a,z0),(b,z0),(b,z1),(a,z1)],lambda u,v,d:P(u,v,d-.0035),.012,us=(-1.6,),e=.003,back_=False)
r4=lambda c:[round(float(x),4) for x in c]
def info(hub,R,W,**k):
    return dict(wheels={n:dict(center=r4(c),axis=[1,0,0],radius=R,width=W) for n,c in hub.items()},recolor=[k.pop('paint')],**k)
def bx(n,lo,hi): return dict(name=n,center=r4([(a+b)/2 for a,b in zip(lo,hi)]),size=r4([b-a for a,b in zip(lo,hi)]),yaw=0)
def pickup():
    reset(); A=1.25; R,W,TX=.34,.22,.735; AR=.41; SILL=.36
    hub=dict(PickupLFront=(TX,-A,R),PickupRFront=(-TX,-A,R),PickupLBack=(TX,A,R),PickupRBack=(-TX,A,R))
    for n,c in hub.items(): wheel(n,c,R,W)
    group('Pickup'); tab=[(.30,.780),(.74,.812),(1.02,.796),(1.70,.735)]
    fx=lambda y,z: lerp(tab,z)-.05*min(max((-1.6-y)/.35,0),1)
    P=side(fx); VS=(.74,1.02)
    hz=lambda y: lerp([(-1.93,.875),(-1.88,.90),(-1.6,.95),(-1.2,.99),(-.74,1.025)],y)
    fend=[(-.735,SILL),(-.735,hz(-.735)-.045)]+[(y,hz(y)-.045) for y in(-1.2,-1.6)]+[(-1.86,hz(-1.86)-.05),(-1.86,.54),(-1.70,.50)]+arc(-A,R,AR,SILL)
    door=[(-.72,SILL),(.44,SILL),(.44,1.655),(-.30,1.655),(-.72,1.04)]; dh=rnd_([(-.585,1.075),(.365,1.075),(.365,1.595),(-.235,1.595)],.035)
    bed=[(.675,SILL)]+arc(A,R,AR,SILL)+[(2.13,.46),(2.13,.905),(.675,.905)]
    for m in SIDES:
        with at(mirror=m):
            skin('Brand',fend,P,.04,us=(-1.6,),vs=VS,back_=False); skin('Brand',door,P,.042,[dh],vs=VS); pane(dh,P)
            skin('Brand',[(-.815,1.0),(-.735,1.0),(-.735,1.045),(-.31,1.668),(-.385,1.668)],P,.045,vs=(1.02,))
            skin('Brand',[(.453,SILL),(.625,SILL),(.625,1.668),(.453,1.668)],P,.045,vs=VS); skin('Brand',bed,P,.045,vs=VS)
            [skin('Black',[(a-.04,.37),(a+.04,.37),(a+.04,1.02),(a-.04,1.02)],lambda y,z,d:P(y,z,d+.018),.006,vs=VS,e=0,back_=False) for a in(-.7275,.4465)]
            for cy in(-A,A): flare(cy,R,AR,SILL,.80,.870)
            house(-A,R,AR,.440,.79,.30); house(A,R,AR,.560,.785,.34)
            stripes(P,((-1.80,-.75),(-.708,.428),(.465,.613),(.69,2.115)),.828,.874)
            box('Black',(fx(.3,.95)+.010,.335,.955),(.026,.15,.030),.007)
            tube('Black',[(.70,-.70,.33),(.79,-.64,.30),(.79,.54,.30),(.70,.60,.33)],.028,6,.05,2)
            box('Black',(.768,1.405,.915),(.075,1.47,.030),.008)
            for y in(.95,1.86): tube('Nickel',[(.765,y-.05,.925),(.765,y-.04,.952),(.765,y+.04,.952),(.765,y+.05,.925)],.007,5)
    # bonnet, roof, windscreen frame, rear wall
    cols=((0,0),(.45,.003),(.72,.010),(.86,.020),(.95,.038),(1.004,.075))
    top(fx,[(-1.935,.785,1),(-1.955,.835,1),(-1.935,.872,1),(-1.86,.905,.9),(-1.6,.95,.5),(-1.2,.99,.15),(-.76,1.025,0)],cols,.12)
    top(fx,[(-1.86,.905,.9),(-1.80,.925,.8),(-1.6,.957,.5),(-1.2,.997,.15),(-.86,1.024,0)],((0,0),(.6,.0),(.9,.003),(1,.022)),.12,lift=.014,part=.52)
    top(fx,[(-.425,1.650,0,.2),(-.415,1.690,0,.6),(-.33,1.722,0),(.10,1.738,0),(.50,1.727,0),(.625,1.700,0,.75),(.645,1.650,0,.2)],((0,0),(.5,.004),(.80,.016),(.92,.034),(1.0,.062),(1.016,.085)),-.05,.03)
    sl=V((0,.42,.65)).normalized(); nr=V((0,-sl.z,sl.y)); base=V((0,-.835,1.0)); Lw=V((0,.42,.65)).length*1.03
    W_=lambda u,v,d: base+V((u,.05*(u/.75)**2,0))+sl*v-nr*d
    xs=lambda v:fx(-.5,1.0+v*sl.z)-.006
    skin('Brand',[(-xs(0),0),(xs(0),0),(xs(Lw),Lw),(-xs(Lw),Lw)],W_,.04,[wh:=rnd_([(-.705,.075),(.705,.075),(.655,Lw-.075),(-.655,Lw-.075)],.05)],us=(-.4,0,.4)); pane(wh,W_,us=(-.4,0,.4))
    for s in(-1,1): tube('Black',[W_(s*.12-.05,.085,-.012),W_(s*.12+.42*(1 if s>0 else .8),.17,-.014)],.008,4)
    Bk=lambda u,v,d:V((u,.628-d,v)); 
    skin('Brand',[(-.775,.42),(.775,.42),(.785,1.02),(.728,1.67),(-.728,1.67),(-.785,1.02)],Bk,.04,[rh:=rnd_([(-.56,1.13),(.56,1.13),(.53,1.56),(-.53,1.56)],.05)]); pane(rh,Bk)
    # nose
    yf=lambda x:-1.945+.12*abs(x/.74)**3
    F=lambda u,v,d:V((u,yf(u)+d,v))
    skin('Black',rnd_([(-.735,.52),(.735,.52),(.735,.81),(-.735,.81)],.03,1),F,.06,us=(-.62,-.42,.42,.62))
    for i in range(4): box('Nickel',(0,-1.950,.595+i*.052),(.62,.022,.018),0)
    lamps(yf,.688,.425,.572,.066)
    for s in(-1,1): skin('Safety',[(s*.655,.64),(s*.712,.64),(s*.712,.735),(s*.655,.735)][::s],lambda u,v,d:F(u,v,d-.008),.014,e=.003)
    loft('Black',[[V((x,yf(x*.92)+dy,z)) for dy,z in((.10,.30),(-.02,.30),(-.050,.35),(-.050,.47),(-.025,.52),(.10,.52))] for x in(-.80,-.62,-.35,.35,.62,.80)],b_=.0)
    loft('Nickel',[[V((x,y,z)) for y,z in((-2.004,.445),(-2.004,.36),(-1.94,.285),(-1.92,.30),(-1.985,.375),(-1.985,.445))] for x in(-.26,.26)])
    for s in(-1,1): lathe('Lens',[(.034,0),(.026,.007),(0,.010)],(s*.50,yf(.46)-.050,.41),(0,-1,0),12)
    mirror(.690,.868,-.845,1.165,.15,(.755,-.82,1.0))
    # inside
    box('Black',(0,-.07,.395),(1.53,1.34,.05),0); box('Black',(0,-.745,.68),(1.50,.03,.62),0); box('Black',(0,-1.27,.62),(.84,1.06,.50),0)
    loft('Black',[[V((x,y,z)) for y,z in((-.76,.78),(-.56,.80),(-.50,.86),(-.52,.955),(-.60,.985),(-.76,1.0))] for x in(-.745,.745)],b_=.012)
    box('Lens',(-.02,-.507,.905),(.17,.012,.055),.0)
    S=(.19,.17,.66); bench(.735,-.10,.33,S[2],1.10,S[0]); st=steering('PickupBar',(S[0],-.330,.985),.62,.150,(S[0],-.53,.86))
    # load bed
    box('Black',(0,1.400,.665),(1.10,1.44,.05),0)
    for s in(-1,1): box('Black',(s*.655,.76,.665),(.24,.16,.05),0); box('Black',(s*.655,1.900,.665),(.24,.44,.05),0)
    for i in range(7): box('Nickel',(-.45+i*.15,1.405,.695),(.045,1.40,.018),0)
    box('Brand',(0,.695,.77),(1.50,.035,.30),.006)
    tube('Black',[(-.755,.720,.91),(-.735,.720,1.40),(.735,.720,1.40),(.755,.720,.91)],.024,6,.14,2); 
    for x in(-.36,.36): cyl('Black',(x,.720,.90),(x,.720,1.40),.016,6)
    box('Black',(0,.05,.31),(.86,3.55,.12),0); cyl('Black',(-.60,A,R),(.60,A,R),.045,8); cyl('Black',(-.46,-A,R),(.46,-A,R),.04,8)
    G=lambda u,v,d:V((u,2.172-d,v))
    skin('Brand',[(-.665,.47),(.665,.47),(.665,.907),(-.665,.907)],G,.05,e=.010); skin('Brand',rnd_([(-.56,.55),(.56,.55),(.56,.755),(-.56,.755)],.03,1),lambda u,v,d:G(u,v,d-.010),.02,e=.010)
    box('Black',(0,2.180,.830),(.20,.024,.045),.008); box('Nickel',(0,2.186,.650),(.34,.010,.085),0); box('Black',(0,2.147,.918),(1.33,.060,.026),.008)
    for s in(-1,1):
        box('Black',(s*.728,2.125,.698),(.115,.100,.470),.010); box('Stop',(s*.730,2.174,.805),(.080,.016,.17),.005); box('Lens',(s*.730,2.174,.675),(.080,.016,.055),0); box('Safety',(s*.730,2.174,.600),(.080,.016,.055),0)
    loft('Black',[[V((x,y-.05*abs(x/.8)**4,z)) for y,z in((2.05,.33),(2.22,.33),(2.245,.36),(2.245,.445),(2.22,.468),(2.05,.468))] for x in(-.80,-.62,.62,.80)])
    for i in range(3): box('Nickel',(0,2.150+i*.026,.470),(.50,.010,.008),0)
    Z=.705; ys=(.985,1.425,1.865); sl_=[[s*.23,y,Z] for y in ys for s in(-1,1)]
    deliver('Pickup',info(hub,R,W,paint='Pickup_3855FA',seat=dict(point=r4(S),forward=[0,-1,0],note='Oberkante Sitz unter der Hüfte; Platz für 1,12 m Armbreite und 0,95 m bis Scheitel'),steering=st,
      slots=[dict(point=r4(p),yaw=0) for p in sl_],pairs=[dict(point=[0,y,Z],yaw=0,slots=[2*i+1,2*i+2]) for i,y in enumerate(ys)],
      door=[1.35,-.10,0],rear=[0,2.95,0],
      collision=[bx('Base',(-.54,-1.92,.28),(.54,2.20,.70)),bx('Nose',(-.74,-1.96,.76),(.74,-.76,1.0)),bx('Cab',(-.79,-.76,.36),(.79,.64,1.72)),bx('BedL',(.745,.67,.76),(.81,2.17,.93)),bx('BedR',(-.81,.67,.76),(-.745,2.17,.93))],replaces=[]))
def van():
    reset(); A=1.30; R,W,TX=.31,.20,.755; AR=.365; SILL=.36
    hub=dict(VanLFront=(TX,-A,R),VanRFront=(-TX,-A,R),VanLBack=(TX,A,R),VanRBack=(-TX,A,R))
    for n,c in hub.items(): wheel(n,c,R,W)
    group('Van'); tab=[(.30,.805),(.74,.840),(1.2,.832),(1.6,.812),(2.05,.772)]
    fx=lambda y,z: lerp(tab,z)-.075*min(max((-1.6-y)/.42,0),1)
    P=side(fx); VS=(.74,1.2,1.6)
    hz=lambda y: lerp([(-2.0,.96),(-1.92,1.0),(-1.6,1.10),(-1.14,1.215)],y); aline=lambda z,o=0:-1.16+.762*(z-1.2)+o
    fend=[(-.875,SILL),(-.875,1.215),(-1.10,1.19)]+[(y,hz(y)-.05) for y in(-1.35,-1.6)]+[(-1.92,hz(-1.92)-.055),(-1.92,.56),(-1.74,.50)]+arc(-A,R,AR,SILL)
    door=[(-.86,SILL),(.40,SILL),(.40,2.0),(aline(2.0,.09),2.0),(-.86,1.475)]; dh=rnd_([(-.775,1.25),(.315,1.25),(.315,1.885),(-.425,1.885),(-.775,1.425)],.04)
    cargo=[(.415,SILL)]+arc(A,R,AR,SILL)+[(2.395,SILL),(2.395,2.045),(.415,2.045)]
    ch=[rnd_([(a,1.03),(b,1.03),(b,1.83),(a,1.83)],.07) for a,b in((.56,1.345),(1.435,2.22))]
    for m in SIDES:
        with at(mirror=m):
            skin('Brand',fend,P,.04,us=(-1.6,),vs=VS,back_=False); skin('Brand',door,P,.042,[dh],vs=VS); pane(dh,P,vs=(1.6,))
            skin('Brand',[(aline(1.19)-.01,1.19),(aline(1.19,.075),1.19),(aline(2.02,.075),2.02),(aline(2.02)-.01,2.02)],P,.045,vs=(1.6,))
            skin('Black',[(aline(1.225,.085),1.225),(-.875,1.225),(-.875,aline(0)*0+1.445)],P,.02,e=.004)
            skin('Brand',cargo,P,.04,ch,vs=VS)
            for h in ch: pane(h,P,vs=(1.6,))
            [skin('Black',[(a-.04,.37),(a+.04,.37),(a+.04,1.19),(a-.04,1.19)],lambda y,z,d:P(y,z,d+.018),.006,vs=(.74,),e=0,back_=False) for a in(-.8675,.4075)]
            for cy in(-A,A): flare(cy,R,AR,SILL,.825,.888)
            house(-A,R,AR,.480,.82,.28); house(A,R,AR,.560,.82,.28,roof=False)
            stripes(P,((-1.86,-.89),(-.848,.388),(.427,2.38)),.835,.885)
            box('Black',(fx(.3,1.05)+.010,.285,1.05),(.026,.16,.030),.007)
            tube('Black',[(.72,-.84,.33),(.80,-.78,.30),(.80,.76,.30),(.72,.82,.33)],.026,6,.05,2)
            box('Sand',(.782,1.42,.862),(.016,1.86,.30),0)
    cols=((0,0),(.45,.004),(.72,.014),(.86,.028),(.95,.048),(1.004,.085))
    top(fx,[(-2.005,.835,1),(-2.030,.895,1),(-2.010,.950,1),(-1.92,1.000,.9),(-1.6,1.100,.5),(-1.35,1.165,.2),(-1.12,1.222,0)],cols,.15)
    top(fx,[(-1.90,1.007,.9),(-1.84,1.026,.8),(-1.6,1.101,.5),(-1.35,1.166,.2),(-1.21,1.198,0)],((0,0),(.6,0),(.9,.003),(1,.022)),.15,lift=.014,part=.55)
    top(fx,[(-.585,1.985,0,.2),(-.565,2.040,0,.6),(-.44,2.092,0),(0,2.128,0),(1.2,2.138,0),(2.2,2.125,0),(2.39,2.095,0,.75),(2.425,2.01,0,.2)],((0,0),(.5,.004),(.80,.020),(.92,.045),(1.0,.085),(1.012,.130)),-.07,.03)
    for i in range(4): box('Brand',(0,.45+i*.5,2.131-.004*abs(i-1.5)),(1.05,.09,.026),0)
    d_=V((0,.762*.80,.80)); sl=d_.normalized(); nr=V((0,-sl.z,sl.y)); base=V((0,-1.185,1.19)); Lw=d_.length*1.04
    W_=lambda u,v,d: base+V((u,.06*(u/.78)**2,0))+sl*v-nr*d
    xs=lambda v:fx(-1,1.19+v*sl.z)-.004
    skin('Brand',[(-xs(0),0),(xs(0),0),(xs(Lw/2),Lw/2),(xs(Lw),Lw),(-xs(Lw),Lw),(-xs(Lw/2),Lw/2)],W_,.04,[wh:=rnd_([(-.75,.075),(.75,.075),(.70,Lw-.085),(-.70,Lw-.085)],.06)],us=(-.45,0,.45)); pane(wh,W_,us=(-.45,0,.45))
    for s in(-1,1): tube('Black',[W_(s*.12-.05,.085,-.012),W_(s*.12+.46*(1 if s>0 else .8),.18,-.016)],.008,4)
    yf=lambda x:-2.020+.15*abs(x/.76)**3
    F=lambda u,v,d:V((u,yf(u)+d,v))
    skin('Black',rnd_([(-.745,.55),(.745,.55),(.745,.865),(-.745,.865)],.03,1),F,.06,us=(-.62,-.42,.42,.62))
    for i in range(4): box('Nickel',(0,-2.025,.630+i*.056),(.62,.022,.020),0)
    lamps(yf,.735,.425,.575,.070)
    for s in(-1,1): skin('Safety',[(s*.660,.685),(s*.720,.685),(s*.720,.79),(s*.660,.79)][::s],lambda u,v,d:F(u,v,d-.008),.014,e=.003)
    loft('Black',[[V((x,yf(x*.92)+dy,z)) for dy,z in((.10,.29),(-.01,.29),(-.040,.34),(-.040,.50),(-.018,.55),(.10,.55))] for x in(-.81,-.62,-.35,.35,.62,.81)])
    loft('Nickel',[[V((x,y,z)) for y,z in((-2.068,.42),(-2.068,.35),(-2.01,.275),(-1.99,.29),(-2.05,.365),(-2.05,.42))] for x in(-.28,.28)])
    for s in(-1,1): lathe('Lens',[(.034,0),(.026,.007),(0,.010)],(s*.50,yf(.46)-.040,.42),(0,-1,0),12)
    mirror(.715,.890,-1.235,1.40,.24,(.755,-1.20,1.17))
    # cab
    box('Black',(0,-.21,.47),(1.60,1.36,.06),0); box('Black',(0,-.90,.80),(1.54,.03,.70),0); box('Black',(0,-1.36,.66),(.92,.96,.52),0)
    loft('Black',[[V((x,y,z)) for y,z in((-1.10,.98),(-.62,.98),(-.55,1.04),(-.57,1.150),(-.66,1.185),(-1.10,1.195))] for x in(-.785,.785)],b_=.012)
    box('Lens',(-.02,-.557,1.095),(.18,.012,.06),0)
    S=(.22,.13,.84); bench(.755,-.14,.29,S[2],1.30,S[0]); st=steering('VanBar',(S[0],-.370,1.170),.62,.155,(S[0],-.58,1.04))
    box('Black',(0,.462,.93),(1.58,.03,.90),0); tube('Nickel',[(-.76,.462,1.40),(.76,.462,1.40)],.012,6)
    for x in(-.45,-.15,.15,.45): cyl('Nickel',(x,.462,1.37),(x,.462,2.09),.010,6)
    # load space
    box('Black',(0,1.42,.485),(1.10,1.89,.37),0); box('Black',(0,1.42,.685),(1.57,1.89,.03),0)
    for i in range(9): box('Nickel',(-.66+i*.165,1.42,.701),(.040,1.86,.012),0)
    box('Black',(0,-.30,.33),(.96,3.2,.12),0); cyl('Black',(-.60,A,R),(.60,A,R),.04,8); cyl('Black',(-.49,-A,R),(.49,-A,R),.04,8)
    G=lambda u,v,d:V((u,2.425-d,v)); f=lambda z:fx(0,z)
    skin('Brand',[(-f(.4),.40),(f(.4),.40),(f(.74),.74),(f(1.2),1.2),(f(1.6),1.6),(f(2.02)-.01,2.02),(-f(2.02)+.01,2.02),(-f(1.6),1.6),(-f(1.2),1.2),(-f(.74),.74)],G,.055,[oh:=rnd_([(-.700,.702),(.700,.702),(.690,1.88),(-.690,1.88)],.035)])
    skin('Black',grow(oh,.022),lambda u,v,d:G(u,v,d-.004),.02,[grow(oh,-.006)],e=.003,back_=False)
    for i in range(3): box('Nickel',(0,2.375,1.855-i*.058),(1.375,.022,.052),.006)
    box('Black',(0,2.378,1.700),(1.375,.034,.030),.006); tube('Black',[(-.09,2.40,1.70),(-.07,2.425,1.69),(.07,2.425,1.69),(.09,2.40,1.70)],.009,5)
    for s in(-1,1):
        with at((s*.778,2.426,0)): box('Black',(0,-.004,1.06),(.080,.022,.44),.008); box('Stop',(0,.008,1.165),(.056,.016,.19),.004); box('Lens',(0,.008,1.025),(.056,.016,.06),0); box('Safety',(0,.008,.935),(.056,.016,.08),0)
    box('Nickel',(0,2.430,.600),(.34,.010,.085),0); box('Nickel',(0,2.412,.704),(1.36,.055,.010),0)
    loft('Black',[[V((x,y-.05*abs(x/.8)**4,z)) for y,z in((2.30,.31),(2.485,.31),(2.510,.34),(2.510,.435),(2.485,.460),(2.30,.460))] for x in(-.81,-.62,.62,.81)])
    for i in range(2): box('Nickel',(0,2.450+i*.026,.462),(.70,.009,.008),0)
    Z=.708; ry=[.755+.435*i for i in range(4)]; sl_=[]; pr=[]
    for a in(0,2):
        for x in(-.44,0,.44): pr.append(dict(point=r4((x,(ry[a]+ry[a+1])/2,Z)),yaw=90,slots=[len(sl_)+1,len(sl_)+2])); sl_+=[[x,ry[a],Z],[x,ry[a+1],Z]]
    deliver('Van',info(hub,R,W,paint='Van_3855FA',seat=dict(point=r4(S),forward=[0,-1,0],note='Oberkante Sitz unter der Hüfte; Platz für 1,12 m Armbreite und 0,95 m bis Scheitel'),steering=st,
      slots=[dict(point=r4(p),yaw=90) for p in sl_],pairs=pr,door=[1.38,-.20,0],rear=[0,3.20,0],
      collision=[bx('Base',(-.55,-1.98,.28),(.55,2.45,.70)),bx('Nose',(-.74,-2.02,.72),(.74,-.93,1.18)),bx('Cab',(-.82,-.93,.36),(.82,.47,2.12)),bx('CargoL',(.79,.47,.72),(.84,2.42,2.02)),bx('CargoR',(-.84,.47,.72),(-.79,2.42,2.02))],replaces=[]))
pickup(); van()
for k,n in sorted(tally.items(),key=lambda t:-t[1])[:45]: print('  ',k,n)

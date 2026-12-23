"""OP_Truck. Front -Y, driver side L = +X, origin on the ground between the axles.  bash run.sh truck_build.py"""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
ME=Path(__file__).resolve().parent; sys.path[:0]=[str(ME),str(ME.parent/'vehicles')]
import common; from common import *
from pallet import pallet
common.here=ME                                   # deliver() writes here
COL.update(WoodA='e8bf8c',WoodB='f0cfa0',WoodC='c8905b')
SIDES=(False,True); r4=lambda c:[round(float(x),4) for x in c]
def side(fx): return lambda y,z,d: V((fx(y,z)-d,y,z))
def bx(n,lo,hi): return dict(name=n,center=r4([(a+b)/2 for a,b in zip(lo,hi)]),size=r4([b-a for a,b in zip(lo,hi)]),yaw=0)
def span(k,lo,hi,r=0,seg=1): box(k,[(a+b)/2 for a,b in zip(lo,hi)],[b-a for a,b in zip(lo,hi)],r if r>.006 else 0,seg)   # tiny bevels cost triangles and are not seen
def roof(fx,rows,cols,bow,th):
    R=[]
    for y,z,b,*q in rows:
        half=[]
        for f,dr in cols: dr*=q[0] if q else 1; half.append((f*fx(y,z-dr),y+b*bow*abs(f)**3,z-dr))
        R.append([V((-x,y,z)) for x,y,z in half[:0:-1]]+[V(p) for p in half])
    sheet('Brand',R,th)
def mirror(x0,x1,y,z,h,foot):
    xm=(x0+x1)/2
    for s in(-1,1): tube('Black',[(foot[0],foot[1],foot[2]+s*.12+.12),(xm,y+.01,z+s*(h/2-.05))],.012,6)
    loft('Black',[[V((xm+(px-xm)*k,yy,z+(pz-z)*k)) for px,pz in rnd_([(x0,z-h/2),(x1,z-h/2),(x1,z+h/2),(x0,z+h/2)],.03,2)] for yy,k in((y-.045,.62),(y-.02,.96),(y+.03,1))])
    skin('Nickel',rnd_([(x0+.012,z-h/2+.012),(x1-.012,z-h/2+.012),(x1-.012,z+h/2-.012),(x0+.012,z+h/2-.012)],.02,1),lambda u,v,d:V((u,y+.033-d,v)),.006,e=0)
def bench(w,y0,y1,z,top_,x):
    "Bench with driver headrest; the cushion top is the seat height"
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
A=1.70; R,W,TX=.42,.22,.86; AR=.485; SILL=.44; D=.95; B0,B1=-.95,3.14          # D = bed surface, B0..B1 = bed length
def truck():
    reset(); hub=dict(TruckLFront=(TX,-A,R),TruckRFront=(-TX,-A,R),TruckLBack=(TX,A,R),TruckRBack=(-TX,A,R))
    for n,c in hub.items(): wheel(n,c,R,W)
    group('Truck'); tab=[(.40,.905),(.95,.950),(1.35,.945),(1.85,.915),(2.30,.865)]
    fx=lambda y,z: lerp(tab,z)-.07*min(max((-2.3-y)/.32,0),1)
    P=side(fx); VS=(.95,1.35,1.85); CB=-1.06
    ap=lambda z,o=0: -2.62+.2732*max(z-1.32,0)+o                   # front edge of the cab side
    skirt=[(CB,SILL),(CB,.965),(-2.62,.965),(-2.62,.60),(-2.50,.56)]+arc(-A,R,AR,SILL)
    door=[(-2.42,.975),(-1.225,.975),(-1.225,2.29),(ap(2.29,.115),2.29),(-2.42,1.40)]
    dh=rnd_([(-2.325,1.43),(-1.305,1.43),(-1.305,2.175),(-2.165,2.175),(-2.325,1.60)],.05)
    for m in SIDES:
        with at(mirror=m):
            skin('Brand',skirt,P,.04,us=(-2.3,),back_=False); skin('Brand',door,P,.042,[dh],us=(-2.3,),vs=VS); pane(dh,P,vs=(1.85,))
            skin('Brand',[(-2.62,.975),(-2.434,.975),(-2.434,1.395),(ap(2.29,.10),2.29),(ap(2.29),2.29),(-2.62,1.32)],P,.045,vs=VS)
            skin('Brand',[(-1.212,.975),(CB,.975),(CB,2.29),(-1.212,2.29)],P,.045,vs=VS)
            for a in(-2.427,-1.2185): skin('Black',[(a-.04,.95),(a+.04,.95),(a+.04,1.39),(a-.04,1.39)],lambda y,z,d:P(y,z,d+.018),.006,e=0,back_=False)
            skin('Black',[(-2.60,.950),(CB+.02,.950),(CB+.02,.99),(-2.60,.99)],lambda y,z,d:P(y,z,d+.02),.006,us=(-2.3,),e=0,back_=False)
            flare(-A,R,AR,SILL,.945,1.02); house(-A,R,AR,.545,.90,.44)
            for a,b in((-2.61,-2.445),(-2.41,-1.235),(-1.20,CB-.01)): skin('Sand',[(a,1.20),(b,1.20),(b,1.26),(a,1.26)],lambda u,v,d:P(u,v,d-.0035),.012,us=(-2.3,),e=.003,back_=False)
            box('Black',(fx(-1.4,1.33)+.010,-1.40,1.335),(.026,.17,.032),0)
            tube('Black',[(.905,-1.14,1.52),(.965,-1.14,1.55),(.945,-1.14,1.98),(.875,-1.14,2.01)],.012,5)     # grab handle
            mirror(.945,1.095,-2.46,1.86,.36,(.905,-2.44,1.58))
            box('Black',(.90,-1.115,.56),(.12,.10,.20),0)
    cols=((0,0),(.5,.004),(.80,.020),(.92,.045),(1.0,.10),(1.014,.185))
    roof(fx,[(-2.425,2.255,1,.2),(-2.435,2.33,1,.6),(-2.31,2.405,.7),(-1.95,2.448,0),(-1.45,2.450,0),(-1.09,2.425,0,.85),(-1.040,2.27,0,.2)],cols,.06,.03)
    # windscreen
    d_=V((0,.265,.97)); sl=d_.normalized(); nr=V((0,-sl.z,sl.y)); base=V((0,-2.68,1.32)); Lw=d_.length*1.0
    W_=lambda u,v,d: base+V((u,.06*(u/.88)**2,0))+sl*v-nr*d
    xs=lambda v:fx(-2.62+v*sl.y,1.32+v*sl.z)-.004
    US=(-.6,-.25,.25,.6)
    skin('Brand',[(-xs(0),0),(xs(0),0),(xs(Lw*.55),Lw*.55),(xs(Lw),Lw),(-xs(Lw),Lw),(-xs(Lw*.55),Lw*.55)],W_,.04,[wh:=rnd_([(-.80,.075),(.80,.075),(.765,Lw-.10),(-.765,Lw-.10)],.07)],us=US); pane(wh,W_,us=US)
    for s in(-1,1): tube('Black',[W_(s*.14-.05,.085,-.012),W_(s*.14+.48*(1 if s>0 else .8),.18,-.018)],.009,4)
    loft('Black',[[W_(u,v,d) for v,d in((Lw-.085,-.004),(Lw-.115,-.125),(Lw-.100,-.130),(Lw-.035,-.004))] for u in(-.80,-.45,0,.45,.80)])      # sun visor
    for x in(-.42,0,.42): box('Safety',(x,-2.325,2.425-.012*(abs(x)>.1)),(.11,.06,.035),0)
    # face
    yf=lambda x:-2.735+.115*abs(x/.885)**3
    F=lambda u,v,d:V((u,yf(u)+d,v)); UF=(-.78,-.60,-.35,.35,.60,.78); e=lambda z:fx(-2.62,z)
    skin('Brand',[(-e(.60),.60),(e(.60),.60),(e(.95),.95),(e(1.345),1.345),(-e(1.345),1.345),(-e(.95),.95)],F,.05,us=UF)
    skin('Black',rnd_([(-.835,.715),(.835,.715),(.835,1.045),(-.835,1.045)],.09,3),lambda u,v,d:F(u,v,d-.014),.03,us=UF,e=.006)
    skin('Sand',[(-e(1.23)+.01,1.20),(e(1.23)-.01,1.20),(e(1.23)-.01,1.26),(-e(1.23)+.01,1.26)],lambda u,v,d:F(u,v,d-.0035),.012,us=UF,e=.003,back_=False)
    skin('Black',[(-.80,1.325),(.80,1.325),(.80,1.385),(-.80,1.385)],lambda u,v,d:F(u,v,d-.006+(v-1.325)*.27),.012,us=UF,e=.003,back_=False)
    for i in range(4): box('Nickel',(0,-2.752,.785+i*.063),(.78-.0*i,.022,.026),0)
    for s in(-1,1):
        x,y=s*.640,yf(.64)-.020
        lathe('Nickel',[(.128,-.03),(.126,.004)],(x,y,.88),(0,-1,0),16); lathe('Lens',[(.112,.0),(.092,.020),(0,.030)],(x,y,.88),(0,-1,0),16)
        skin('Safety',rnd_([(s*.785,.795),(s*.822,.795),(s*.822,.965),(s*.785,.965)][::s],.01,1),lambda u,v,d:F(u,v,d-.022),.014,e=.003)
        lathe('Lens',[(.045,0),(.034,.008),(0,.012)],(s*.62,yf(.6)-.062,.50),(0,-1,0),8)
        loft('Nickel',[[V((x_,yf(x_)+dy,z)) for dy,z in((-.050,.642),(-.050,.652),(.02,.652),(.02,.642))] for x_ in(s*.50,s*.80)])
    loft('Black',[[V((x,yf(x*.86)+dy,z)) for dy,z in((.12,.36),(-.03,.36),(-.062,.41),(-.062,.58),(-.040,.645),(.12,.645))] for x in(-1.0,-.80,-.45,.45,.80,1.0)])
    for s in(-1,1): loft('Black',[[V((s*x,y,z)) for y,z in((y0,.36),(y0,.645),(y1,.645-t),(y1,.36+t))] for x,y0,y1,t in((.88,-2.62,-2.20,0),(1.0,-2.60,-2.21,0))])
    box('Nickel',(0,-2.800,.50),(.36,.012,.095),0)
    Bk=lambda u,v,d:V((u,CB-d,v)); f=lambda z:fx(0,z)
    skin('Brand',[(-f(.95),.95),(f(.95),.95),(f(1.35),1.35),(f(1.85),1.85),(f(2.28),2.29),(-f(2.28),2.29),(-f(1.85),1.85),(-f(1.35),1.35)],Bk,.04,[rh:=rnd_([(-.60,1.60),(.60,1.60),(.58,2.13),(-.58,2.13)],.05)]); pane(rh,Bk)
    # inside
    span('Black',(-.905,-2.36,.930),(.905,-1.09,.995)); span('Black',(-.835,-2.60,.930),(.835,-2.36,.995)); span('Black',(-.535,-2.60,.52),(.535,-1.10,.93))
    loft('Black',[[V((x,y,z)) for y,z in((-2.60,1.16),(-2.30,1.16),(-2.22,1.24),(-2.25,1.36),(-2.34,1.395),(-2.56,1.40))] for x in(-.845,.845)],b_=.012)
    box('Lens',(-.02,-2.232,1.30),(.20,.012,.06),0)
    S=(.30,-1.62,1.27); bench(.845,-1.90,-1.46,S[2],1.74,S[0]); st=steering('TruckBar',(S[0],-2.115,1.605),.74,.165,(S[0],-2.28,1.36))
    # chassis
    for s in(-1,1):
        span('Black',(s*.43-.045,-1.15,.62),(s*.43+.045,B1-.04,.80))
        for y in(-.60,.35,1.15,2.25,2.85): span('Black',(min(s*.44,s*.72),y-.04,.80),(max(s*.44,s*.72),y+.04,.912))
        a=[math.radians(q) for q in(12,40,65,90,115,140,168)]
        loft('Black',[[V((x,A-r*math.cos(t),R+r*math.sin(t))) for x,r in((s*.735,.466),(s*.985,.466),(s*.985,.482),(s*.735,.482))] for t in a])
        span('Black',(min(s*.755,s*.975),2.165,.20),(max(s*.755,s*.975),2.180,.55))
    for y in(-.9,.55,2.6): span('Black',(-.39,y-.04,.64),(.39,y+.04,.78))
    cyl('Black',(-.75,A,R),(.75,A,R),.055,8); cyl('Black',(-.60,-A,R),(.60,-A,R),.05,8); ball('Black',(0,A,R),.13,seg=8); cyl('Black',(0,-1.1,.58),(0,A,R+.03),.035,6)
    # tank right, tool box left, side guards
    span('Nickel',(-.96,-.62,.44),(-.56,.22,.80),.05,1)
    for y in(-.42,.02): span('Black',(-.966,y-.02,.434),(-.55,y+.02,.806),.05,1)
    cyl('Black',(-.90,.12,.79),(-.90,.12,.845),.04,10)
    span('Graphite',(.56,-.62,.46),(.955,.10,.82),.012); span('Black',(.953,-.56,.50),(.968,.04,.78),.006); box('Nickel',(.972,-.26,.70),(.012,.12,.05),.004)
    for s in(-1,1):
        y0=.36 if s<0 else .24
        for z in(.52,.72): span('Nickel',(min(s*.930,s*.955),y0,z-.035),(max(s*.930,s*.955),1.13,z+.035))
        for y in(y0+.10,1.03): span('Black',(min(s*.90,s*.93),y-.025,.46),(max(s*.90,s*.93),y+.025,.912))
    # bed
    span('Black',(-.985,B0,.908),(.985,B1,.938))
    for i in range(7): span('Sand',(-.930+i*.2672,B0+.03,.932),(-.930+i*.2672+.2572,B1-.02,D))
    ys=(B0+.02,.40,1.75,B1-.045)
    for m in SIDES:
        with at(mirror=m):
            span('Black',(.975,B0,.885),(1.002,B1,.948))
            for i,y in enumerate(ys): span('Nickel',(.940,y-.028,.90),(1.0,y+.028,1.275 if i else 1.32),.006)
            for a,b in zip(ys,ys[1:]):
                a+=.036; b-=.036; span('Brand',(.947,a,.965),(.985,b,1.245),.008); span('Sand',(.980,a+.02,1.075),(.9885,b-.02,1.130),.002)
                span('Black',(.941,a+.01,1.240),(.991,b-.01,1.262),.005)
                for y in(a+.18,b-.18): span('Black',(.983,y-.03,.935),(1.004,y+.03,1.035),.004)
                span('Black',(.984,b-.115,1.165),(1.006,b-.02,1.20),.004)
    # headboard, pallet truck with strap
    span('Brand',(-.925,B0+.005,.955),(.925,B0+.045,1.40),.008); tube('Black',[(-.945,B0+.025,1.30),(-.945,B0+.025,1.98),(.945,B0+.025,1.98),(.945,B0+.025,1.30)],.026,8,.10,3)
    for z in(1.55,1.76): cyl('Black',(-.94,B0+.025,z),(.94,B0+.025,z),.014,6)
    for x in(-.47,.47): cyl('Black',(x,B0+.025,1.38),(x,B0+.025,1.975),.017,6)
    jack(-.46)
    # raised load deck, .145 above the bed, with a free lane for the pallet
    T=D+.145; y0,y1=.735,2.565
    for m in SIDES:
        with at(mirror=m):
            span('Black',(.425,y0,D-.005),(.905,y1,T-.016),.006)
            for i in range(4): span('Nickel',(.440+i*.117,y0+.02,T-.020),(.440+i*.117+.099,y1-.02,T),.004)
    for a,b in((y0,1.025),(2.300,2.500)): span('Black',(-.420,a,T-.075),(.420,b,T-.016),.006); [span('Nickel',(-.405,q-.045,T-.020),(.405,q+.045,T),.004) for q in((a+b)/2-.052,(a+b)/2+.052)]
    # tail: beam, lamps, folded lift
    span('Black',(-.985,B1-.09,.70),(.985,B1,.905))
    for s in(-1,1):
        with at((s*.885,B1,0)):
            box('Black',(0,.012,.745),(.20,.060,.33),.012); box('Stop',(0,.040,.835),(.150,.018,.105),0); box('Lens',(0,.040,.745),(.150,.018,.050),0); box('Safety',(0,.040,.665),(.150,.018,.080),0)
        for a,b in(((s*.58,2.62,.60),(s*.58,B1+.10,.585)),): cyl('Black',a,b,.045,8)
        cyl('Black',(s*.30,2.60,.70),(s*.30,2.92,.66),.045,10); cyl('Nickel',(s*.30,2.90,.662),(s*.30,B1+.09,.632),.026,8)
        span('Black',(s*.58-.05,B1+.02,.53),(s*.58+.05,B1+.085,.68))
        span('Black',(s*.70-.09,B1-.03,.36),(s*.70+.09,B1+.03,.70))
        for z,h in((.88,.16),): span('Stop',(s*.665-.035,B1+.143,z-h/2),(s*.665+.035,B1+.153,z+h/2),.003)
    y=B1+.08
    span('Nickel',(-.765,y,.565),(.765,y+.045,1.235),.010)
    span('Black',(-.775,y-.006,1.215),(.775,y+.052,1.245)); span('Black',(-.775,y-.006,.555),(.775,y+.052,.590))
    for x in(-.768,.768): span('Black',(x-.012,y-.004,.585),(x+.012,y+.050,1.22),.004)
    span('Nickel',(-.60,y+.043,.70),(.60,y+.070,1.13)); cyl('Black',(-.615,y+.060,.690),(.615,y+.060,.690),.020,8)
    for i in range(5): span('Black',(-.50+i*.225,y+.068,.76),(-.50+i*.225+.10,y+.074,1.07),.002)
    loft('Black',[[V((x,yy-.04*(abs(x)>.9),z)) for yy,z in((B1+.02,.36),(B1+.13,.36),(B1+.145,.375),(B1+.145,.465),(B1+.13,.48),(B1+.02,.48))] for x in(-.99,-.86,.86,.99)])
    box('Nickel',(0,B1+.150,.42),(.36,.010,.085),0)
    # pallet under the load
    cy=1.65; group('TruckPallet'); pallet((0,cy,D+.0005),'WoodA','WoodB','WoodC',0,True); group('Truck')
    Z=round(T+.003,4); H=.61; sl_=[]; pr=[]
    for l in(0,1):
        for r in(-1,0,1):
            for x in(-.45,.45): pr.append(dict(point=r4((x,cy+.61*r,Z+l*H)),yaw=0,slots=[len(sl_)+1,len(sl_)+2])); sl_+=[[x+q,cy+.61*r,Z+l*H] for q in(-.22,.22)]
    deliver('Truck',dict(wheels={n:dict(center=r4(c),axis=[1,0,0],radius=R,width=W) for n,c in hub.items()},recolor=['Truck_3855FA'],
      seat=dict(point=r4(S),forward=[0,-1,0],note='Oberkante Sitz unter der Hüfte; Platz für 1,12 m Armbreite und 0,95 m bis Scheitel'),steering=st,
      slots=[dict(point=r4(p),yaw=0) for p in sl_],pairs=pr,door=[1.58,-1.80,0],rear=[0,4.05,0],
      collision=[bx('Base',(-.52,-2.72,.45),(.52,3.20,.90)),bx('Cab',(-.93,-2.76,.93),(.93,-1.04,2.44)),bx('Deck',(-1.0,-.95,.90),(1.0,3.14,.95)),bx('Head',(-.95,-.95,.95),(.95,-.89,2.0)),bx('BoardL',(.94,-.95,.95),(1.0,3.14,1.26)),bx('BoardR',(-1.0,-.95,.95),(-.94,3.14,1.26)),bx('Lift',(-.78,3.21,.55),(.78,3.30,1.25))],replaces=[]))
def jack(y):
    "Hand pallet truck, forks to the rear, handle strapped to the headboard; y = fork root"
    with at((0,y,D)):
        for s in(-1,1):
            loft('Safety',[[V((s*.185+sx*w,yy,zz)) for sx,zz in((-1,.045),(1,.045),(1,t),(-1,t))] for yy,w,t in((-.02,.075,.105),(.80,.075,.100),(.98,.045,.075))])
            cyl('Rubber',(s*.185-.05,.78,.040),(s*.185+.05,.78,.040),.040,10)
            cyl('Rubber',(s*.085-.028,-.165,.090),(s*.085+.028,-.165,.090),.090,12); cyl('Nickel',(s*.085-.030,-.165,.090),(s*.085+.030,-.165,.090),.045,8)
        prism('Safety',[(-.255,.050),(.255,.050),(.255,.24),(.17,.36),(-.17,.36),(-.255,.24)],-.075,-.015,'xz',0,1)
        prism('Safety',[(-.02,.33),(-.02,.20),(-.20,.215),(-.22,.33)],-.10,.10,'yz',.008,1)
        cyl('Nickel',(0,-.165,.32),(0,-.165,.47),.036,10); cyl('Black',(0,-.165,.10),(0,-.165,.22),.05,10); box('Black',(0,-.18,.485),(.10,.12,.075),.012)
        tube('Safety',[(0,-.19,.50),(0,-.315,1.02)],.020,8)
        tube('Black',[(0,-.310,1.00),(-.135,-.335,1.10),(-.120,-.352,1.20),(.120,-.352,1.20),(.135,-.335,1.10)],.017,6,.03,2,closed=False); tube('Black',[(0,-.310,1.00),(.135,-.335,1.10)],.017,6)
        back=B0+.047-y; hy=-.283
        for z in(.83,): 
            o=[(-.20,back),(-.030,hy+.030),(.030,hy+.030),(.20,back)]; i=[(.19,back),(.026,hy+.024),(-.026,hy+.024),(-.19,back)]
            prism('Stop',o+i,z-.022,z+.022,'xy'); [box('Black',(s*.20,back,z),(.05,.02,.07),0) for s in(-1,1)]
truck()
for k,n in sorted(tally.items(),key=lambda t:-t[1])[:60]: print('  ',k,n)

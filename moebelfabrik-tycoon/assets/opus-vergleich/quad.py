import sys; sys.path.insert(0,__file__.rsplit('\\',1)[0].rsplit('/',1)[0])
from kit import *
reset()
def spline(pts,n):
    P=[V(p) for p in pts]; P=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; o=[]; S=len(P)-3
    for i in range(n):
        t=S*i/(n-1); j=min(int(t),S-1); f=t-j; a,b,c,d=P[j:j+4]
        o.append(.5*((2*b)+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
    return o
smooth=lambda t:t*t*(3-2*t)
# --- Wheels -------------------------------------------------------------
R=.31
def wheel(name,sx,cy):
    group(name,(sx*.418,cy,R)); 
    with at((0,cy,R),(0,0,0),sx<0):   # built on +X, outside is +X
        c=.418
        prof=[(.158,-.098),(.176,-.112),(.225,-.121),(.262,-.114),(.282,-.092),(.289,-.05),(.291,0),(.289,.05),(.282,.092),(.262,.114),(.225,.121),(.176,.112),(.158,.098)]
        lathe('Rubber',prof,(c,0,0),(1,0,0),28,closed=True)
        # directional lugs that wrap over the shoulder
        N=17
        for side in(-1,1):
            for i in range(N):
                a0=2*math.pi*(i+(.5 if side>0 else 0))/N; rings=[]
                for x,r,sw,w,h in((-.008,.288,0,.030,.020),(.045,.287,.085,.034,.021),(.088,.279,.15,.038,.020),(.112,.258,.17,.036,.012)):
                    a=a0+sw; n=V((0,math.sin(a),math.cos(a))); t=V((0,math.cos(a),-math.sin(a))); o=V((side*1,0,0))
                    if x>.10: n=(n*.6+o*.8).normalized()
                    p=V((c+side*x,r*math.sin(a),r*math.cos(a)))
                    rings.append([p-t*w/2-n*.004,p+t*w/2-n*.004,p+t*w*.36+n*h,p-t*w*.36+n*h])
                loft('Rubber',rings)
        for x in(-.099,.099): lathe('Rubber',[(.158,-.005),(.168,-.004),(.170,.004),(.158,.006)],(c+x,0,0),(1,0,0),28,closed=True)
        # dished rim, beadlock ring, six split spokes
        lathe('Graphite',[(.150,-.10),(.162,-.098),(.162,.100),(.150,.104),(.143,.092),(.138,.03),(.138,-.08)],(c,0,0),(1,0,0),28,closed=True)
        lathe('Nickel',[(.146,.101),(.150,.108),(.160,.108),(.163,.101)],(c,0,0),(1,0,0),28,closed=True)
        for i in range(8):
            a=2*math.pi*i/8; bolt((c+.107,.155*math.sin(a),.155*math.cos(a)),(1,0,0),.0045,'Graphite',.004)
        for i in range(6):
            with at((c,0,0),(i*math.pi/3,0,0)):
                for s in(-1,1):
                    loft('Graphite',[[V((.030+dx,s*y0+dy,z)) for dx,dy in((0,-w),(0,w),(.022,w*.7),(.022,-w*.7))] for z,y0,w in((.045,.012,.010),(.095,.018,.009),(.143,.030,.011))])
        lathe('Graphite',[(0,-.06),(.055,-.06),(.055,.035),(.046,.05),(0,.05)],(c,0,0),(1,0,0),24)
        lathe('Black',[(.030,.05),(.028,.066),(.020,.072),(0,.073)],(c,0,0),(1,0,0),20)
        for i in range(4):
            a=math.pi/4+i*math.pi/2; bolt((c+.049,.040*math.sin(a),.040*math.cos(a)),(1,0,0),.0065,'Nickel',.010)
        lathe('Nickel',[(.058,-.085),(.112,-.085),(.112,-.079),(.058,-.079)],(c,0,0),(1,0,0),28,closed=True) # brake disc
for n,sx,cy in(('QuadFL',-1,-.62),('QuadFR',1,-.62),('QuadBL',-1,.62),('QuadBR',1,.62)): wheel(n,sx,cy)
group('Quad')
# --- Bodywork: one continuous shell per axle ----------------------------
XS=[0,.09,.16,.21,.26,.31,.38,.44,.49,.525,.543,.550]
def weight(x): return smooth(min(max((x-.15)/.15,0),1))
def drop(x): t=min(max((x-.40)/.15,0),1); return .075*t**2.4
def shell(outer,inner,cy,n=17):
    O,I=spline(outer,n),spline(inner,n); rows=[]
    for i in range(n):
        half=[]
        for x in XS:
            w=weight(x); y,z=(I[i]*(1-w)+O[i]*w).xy; rad=V((y-cy,z-R)); rad=rad.normalized()*drop(x)
            half.append((x,y-rad.x,z-rad.y))
        rows.append([V((-x,y,z)) for x,y,z in half[:0:-1]]+[V(p) for p in half])
    sheet('Sand',rows,.009); return rows
fo=[(-.958,.545),(-.945,.625),(-.895,.695),(-.80,.735),(-.68,.752),(-.56,.750),(-.455,.722),(-.375,.655),(-.318,.555),(-.288,.45),(-.272,.365)]
fi=[(-.962,.575),(-.950,.655),(-.905,.715),(-.81,.750),(-.69,.767),(-.58,.775),(-.49,.782),(-.42,.792),(-.36,.806),(-.31,.820),(-.265,.828)]
ro=[(.272,.365),(.288,.45),(.318,.555),(.375,.655),(.455,.722),(.56,.750),(.68,.752),(.80,.735),(.895,.695),(.945,.625),(.958,.545)]
ri=[(.300,.62),(.315,.66),(.345,.70),(.395,.73),(.46,.75),(.56,.765),(.68,.768),(.80,.755),(.895,.715),(.945,.645),(.958,.565)]
F=shell(fo,fi,-.62); B=shell(ro,ri,.62)
for S in(F,B): # dark flares follow both outer edges
    for e in(0,-1): tube('Black',[r[e]+V((.002 if e else -.002,0,-.004)) for r in S],.0135,8)
# crease lines on the fenders
for S in(F,B):
    for j in(len(XS)-1-7,len(XS)-1+7):
        tube('Sand',[S[i][j]+V((0,0,.0015)) for i in range(3,14)],.0045,4)
# --- Chassis, engine, footwells -----------------------------------------
box('Black',(0,0,.30),(.26,1.62,.05),.014)
box('Graphite',(0,.02,.43),(.27,.50,.24),.03,3)
for i in range(6): box('Graphite',(0,-.05,.40+i*.027),(.33,.24,.010),.003)
for s in(-1,1):
    lathe('Graphite',[(0,0),(.085,0),(.092,.008),(.080,.030),(.05,.036),(0,.036)],(s*.135,.13,.40),(s,0,0),28)
    for i in range(5):
        a=2*math.pi*i/5; bolt((s*.158,.13+.074*math.sin(a),.40+.074*math.cos(a)),(s,0,0),.006)
    # side cowl joining hood and seat
    loft('Black',[[V((s*x,y,z)) for x,z in((.10,zt),(.15,zt-.012),(xm,zt-.09),(xm-.015,zb),(.10,zb))] for y,zt,zb,xm in((-.34,.80,.52,.185),(-.20,.815,.53,.195),(0,.70,.50,.195),(.20,.66,.50,.20),(.34,.68,.52,.20))],b_=.006)
    loft('Sand',[[V((s*x,y,z)) for x,z in((x0,a),(x0+.013,a-.01),(x0+.013,b+.01),(x0,b))] for y,a,b,x0 in((-.33,.775,.62,.182),(-.20,.765,.64,.192),(-.05,.70,.635,.196),(.10,.655,.63,.197))],b_=.003)
    # footwell with raised treads and heel guard
    box('Black',(s*.335,0,.305),(.27,.56,.022),.008)
    for i in range(9): box('Graphite',(s*.335,-.22+i*.055,.320),(.225,.018,.014),.004)
    tube('Black',[(s*.455,-.33,.36),(s*.485,-.25,.292),(s*.485,.25,.292),(s*.455,.33,.36)],.0165,8,.07)
    for y in(-.18,.18): tube('Black',[(s*.12,y,.295),(s*.48,y,.290)],.011,8)
    # suspension: A-arms, hub carrier, damper with a real coil
    for cy in(-.62,.62):
        for z0,z1 in((.285,.265),(.375,.345)):
            for d in(-.095,.095): tube('Black',[(s*.12,cy+d,z0),(s*.315,cy+d*.15,z1)],.0115,6)
        box('Graphite',(s*.322,cy,.305),(.035,.075,.125),.008); cyl('Nickel',(s*.33,cy,R),(s*.37,cy,R),.03,16)
        cyl('Graphite',(s*.10,cy,R),(s*.33,cy,R),.015,12)
        t=.075 if cy<0 else -.075; a,b=V((s*.265,cy+t,.36)),V((s*.155,cy+t*.85,.66)); d=b-a
        cyl('Nickel',a,b,.011,12); cyl('Black',a+d*.52,b,.023,16,b_=.003); cyl('Black',a+d*.10,a+d*.13,.036,16)
        q=frame(d); n=5*8
        tube('Safety',[a+d*(.14+.60*i/n)+q@V((.031*math.cos(2*math.pi*i/8),.031*math.sin(2*math.pi*i/8),0)) for i in range(n+1)],.0055,5)
# skid plate
loft('Graphite',[[V((x,y,z)) for x,z in((-.17,z0),(.17,z0),(.17,z0+.012),(-.17,z0+.012))] for y,z0 in((-.93,.40),(-.80,.285),(-.70,.262),(.70,.262),(.82,.30))],b_=.002)
# --- Seat ----------------------------------------------------------------
rings=[]
for y,w,z0,h in((-.262,.075,.752,.030),(-.24,.098,.742,.068),(-.15,.120,.712,.093),(-.02,.142,.682,.106),(.12,.168,.672,.116),(.24,.185,.680,.126),(.34,.188,.692,.134),(.42,.180,.703,.128),(.462,.160,.712,.100),(.478,.130,.722,.060)):
    ring=[]
    for i in range(18):
        a=2*math.pi*i/18; c,s=math.cos(a),math.sin(a); e=.62
        ring.append(V((w*math.copysign(abs(c)**e,c),y,z0+h/2+h/2*math.copysign(abs(s)**e,s))))
    rings.append(ring)
loft('Black',rings)
for y,w,z in((.05,.150,.792),(.21,.178,.803)): tube('Graphite',[(x*w,y+.012*(1-x*x),z-.011*abs(x)**3) for x in[-.92+i*.23 for i in range(9)]],.0028,6)
# --- Racks, load height 0.836 -------------------------------------------
def rack(cy,s):
    w,l=.365,.2385; r=.0115; z=.8245
    c=[(-w,-l),(w,-l),(w,l),(-w,l)]
    P=[V((x,cy+y,z)) for x,y in c]; loop=[]
    for i in range(4):
        a,b,d=P[i-1],P[i],P[(i+1)%4]; f=fillet([a.lerp(b,.5),b,b.lerp(d,.5)],.045,3); loop+=f[1:-1]
    tube('Black',loop,r,8,closed=True)
    for i in range(8): box('Black',(0,cy-l+.053+i*.0532,.8295),(.715,.030,.013),.004)
    for x in(-.19,.19): tube('Black',[(x,cy-l,.812),(x,cy+l,.812)],.0085,8)
    for x in(-.19,.19):
        for y in(-.13,.13): cyl('Black',(x,cy+y,.735),(x,cy+y,.815),.011,10); cyl('Graphite',(x,cy+y,.752),(x,cy+y,.762),.021,12)
    for x in(-.362,.362): # tie-down loops
        tube('Black',[(x,cy-.075,z),(x*1.055,cy-.055,z),(x*1.055,cy+.055,z),(x,cy+.075,z)],.006,8,.018)
rack(-.705,-1); rack(.735,1)
# --- Nose: grille, lamps, brush guard, winch -----------------------------
loft('Black',[[V((x*k,y,z)) for x,z in((-.15,.66),(.15,.66),(.185,.60),(.15,.42),(-.15,.42),(-.185,.60))] for y,k in((-.86,1.0),(-.948,1.0),(-.956,.96))],b_=.004)
for i in range(6): box('Graphite',(0,-.960,.45+i*.034),(.285-.006*abs(i-4),.018,.013),.004)
for s in(-1,1):
    # angular housing, two round lenses, light blade
    prism('Black',[(s*.200,.655),(s*.455,.632),(s*.485,.585),(s*.440,.545),(s*.215,.550)],-.968,-.90,'xz',.008,2)
    for x,r in((.262,.034),(.352,.034)):
        lathe('Graphite',[(r+.008,-.002),(r+.008,.012),(r,.014),(r,.002)],(s*x,-.964,.602),(0,-1,0),24,closed=True)
        lathe('Lens',[(r,.003),(r*.8,.010),(r*.45,.0145),(0,.016)],(s*x,-.964,.602),(0,-1,0),24)
    loft('Lens',[[V((s*x,y,z+d)) for y,d in((-.966,-.004),(-.974,-.004),(-.974,.005),(-.966,.005))] for x,z in((.222,.5605),(.40,.5565),(.440,.572),(.462,.594))])
    box('Safety',(s*.418,-.968,.600),(.026,.010,.026),.004)
    # brush guard tubes
    tube('Black',[(s*.12,-.80,.33),(s*.135,-.955,.37),(s*.135,-.985,.46),(s*.135,-.985,.63),(s*.135,-.955,.715),(s*.135,-.86,.765)],.0145,8,.05)
    tube('Black',[(s*.135,-.984,.505),(s*.30,-.984,.495),(s*.455,-.945,.525)],.0125,8,.06)
for z in(.44,.70): tube('Black',[(-.135,-.983 if z<.6 else -.962,z),(.135,-.983 if z<.6 else -.962,z)],.0125,8)
cyl('Graphite',(-.085,-.945,.395),(.085,-.945,.395),.030,18,b_=.004); lathe('Nickel',[(.031,-.045),(.034,-.03),(.034,.03),(.031,.045)],(0,-.945,.395),(1,0,0),20,closed=True)
tube('Stop',[(0,-.972,.385),(0,-.985,.365),(.013,-.985,.350),(0,-.985,.336),(-.010,-.985,.346)],.0052,8,.008)
# --- Steering --------------------------------------------------------------
cyl('Black',(0,-.42,.74),(0,-.315,.985),.024,14)
loft('Black',[[V((sx*w,y0+dy*(1 if q<2 else -1),z)) for q,(sx,dy) in enumerate(((-1,-d),(1,-d),(1,-d),(-1,-d)))] for z,w,y0,d in((.79,.115,-.37,.075),(.90,.075,-.345,.05),(.955,.055,-.332,.035))],b_=.012)
bar=[(-.40,-.235,1.035),(-.30,-.262,1.035),(-.13,-.30,1.005),(-.08,-.312,.985),(.08,-.312,.985),(.13,-.30,1.005),(.30,-.262,1.035),(.40,-.235,1.035)]
tube('Black',bar,.0125,8,.04)
box('Graphite',(0,-.312,.99),(.11,.045,.035),.008)
with at((0,-.335,1.035),(.62,0,0)): # instrument pod
    loft('Black',[[V((w*math.copysign(abs(math.cos(a))**.6,math.cos(a)),h*math.copysign(abs(math.sin(a))**.6,math.sin(a)),z)) for a in[2*math.pi*i/14 for i in range(14)]] for z,w,h in((-.05,.055,.032),(-.02,.092,.055),(.018,.098,.060),(.030,.088,.052))])
    box('Screen',(0,0,.0305),(.125,.070,.004),.0015); box('Lens',(-.028,.014,.0332),(.045,.020,.0015),0); box('Run',(.035,.014,.0332),(.020,.010,.0015),0)
for s in(-1,1):
    a,b=V((s*.30,-.262,1.035)),V((s*.45,-.222,1.035)); d=(b-a).normalized()
    lathe('Rubber',[(.0125,0),(.024,.0),(.024,.008),(.0175,.012)]+sum([[(.0175,.018+i*.024),(.0190,.0265+i*.024),(.0175,.035+i*.024)] for i in range(5)],[])+[(.0195,.148),(.0,.150)],a,d,10)
    box('Black',(s*.268,-.272,1.035),(.05,.040,.042),.008); cyl('Graphite',(s*.262,-.285,1.06),(s*.285,-.330,1.068),.017,12,b_=.003)
    tube('Nickel',[(s*.265,-.300,1.037),(s*.30,-.322,1.036),(s*.44,-.283,1.034)],.0055,8,.025)
    ball('Nickel',(s*.44,-.283,1.034),.0085,seg=10)
    tube('Black',[(s*.245,-.278,1.05),(s*.265,-.30,1.115),(s*.345,-.335,1.155)],.0065,8,.03)
    with at((s*.385,-.34,1.155),(.06,0,-s*.16)):
        loft('Black',[[V((x*kx,y,z*kx)) for x,z in[(.062*math.copysign(abs(math.cos(a))**.6,math.cos(a)),.040*math.copysign(abs(math.sin(a))**.6,math.sin(a))) for a in[2*math.pi*i/14 for i in range(14)]]] for y,kx in((-.022,.70),(-.014,.93),(.0,1.0),(.010,1.0))])
        loft('Nickel',[[V((.055*math.copysign(abs(math.cos(a))**.6,math.cos(a)),y,.034*math.copysign(abs(math.sin(a))**.6,math.sin(a)))) for a in[2*math.pi*i/14 for i in range(14)]] for y in(.0095,.0115)])
    tube('Black',[(s*.25,-.29,1.02),(s*.17,-.38,.95),(s*.10,-.40,.82)],.0055,6,.06)
# --- Rear: lamps, bumper, exhaust, hitch -----------------------------------
for s in(-1,1):
    prism('Black',[(s*.27,.63),(s*.47,.615),(s*.49,.575),(s*.27,.565)],.91,.962,'xz',.006)
    box('Stop',(s*.355,.964,.600),(.13,.010,.032),.005); box('Safety',(s*.450,.964,.594),(.030,.010,.026),.004)
box('Black',(0,.92,.55),(.42,.05,.18),.016); box('Graphite',(0,.95,.565),(.20,.012,.11),.004)
tube('Black',[(-.24,.88,.40),(-.20,.965,.42),(.20,.965,.42),(.24,.88,.40)],.0155,8,.06)
box('Graphite',(0,.93,.345),(.07,.12,.03),.006); ball('Nickel',(0,.975,.385),.021,seg=14); cyl('Nickel',(0,.975,.345),(0,.975,.37),.011,12)
with at((.165,.80,.475),(-.10,0,0)):
    lathe('Graphite',[(0,-.19),(.03,-.19),(.052,-.165),(.052,.10),(.045,.125),(.022,.13),(.022,.165),(.017,.165),(.017,.10)],(0,0,0),(0,1,0),22); lathe('Nickel',[(.0525,-.09),(.0545,-.088),(.0545,.06),(.0525,.062)],(0,0,0),(0,1,0),22,closed=True)
tube('Nickel',[(.10,.25,.40),(.15,.42,.40),(.165,.615,.49)],.014,8,.08)
finish('Quad'); save('Quad')

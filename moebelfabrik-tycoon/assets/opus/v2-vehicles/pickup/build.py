"""Pickup, second version. Front -Y, driver side L = +X, origin on the ground between the axles.
blender -b --factory-startup -t 4 --python-exit-code 1 -P build.py"""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,__file__.replace('\\','/').rsplit('/',1)[0])
from common import *
SIDES=(False,True)
A=1.80; R,W,TX=.50,.36,.965; SILL=.62; BED=1.10
tab=[(.60,.966),(.855,1.002),(.905,.945),(1.30,1.006),(1.40,1.004),(1.52,.982),(2.20,.822)]
VS=(.855,.905,1.30,1.40,1.52)
fx=lambda y,z: lerp(tab,z)-.05*min(max((-2.25-y)/.35,0),1)
P=lambda y,z,d: V((fx(y,z)-d,y,z))
def offs(L,d):
    "Offset an open outline to its left"
    L=[V(p) for p in L]; o=[]
    for i,b in enumerate(L):
        u=(b-L[i-1]).normalized() if i else None; w=(L[i+1]-b).normalized() if i<len(L)-1 else None; u=u or w; w=w or u
        m,q=V((-u.y,u.x)),V((-w.y,w.x)); o.append(b+(m+q)/(1+m.dot(q))*d)
    return o
def arch(cy,k,z0,z1):
    "High trapezoid opening, front end at height z0, rear end at z1"
    q=[(-.645,.02),(-.605,.36),(-.355,.70),(.355,.70),(.605,.36),(.645,.02)]
    q=[V((cy+y*k,R+z,0)) for y,z in q]; f=fillet(q,.13,2); f=[(p.x,p.y) for p in f]
    def cut(L,z):
        for i,(a,b) in enumerate(zip(L,L[1:])):
            if b[1]>=z: t=(z-a[1])/(b[1]-a[1]); return [(a[0]+(b[0]-a[0])*t,z)]+L[i+1:]
    return cut(cut(f,z0)[::-1],z1)[::-1]
def top(fx,rows,cols,bow,th=None,k='Brand',lift=0,part=1):
    Q=[]
    for y,z,b,*q in rows:
        half=[]
        for f,dr in cols:
            dr*=q[0] if q else 1
            x=f*fx(y,z-dr)*part; half.append((x,y+b*bow*abs(f*part)**3,z-dr+lift))
        Q.append([V((-x,y,z)) for x,y,z in half[:0:-1]]+[V(p) for p in half])
    sheet(k,Q,th) if th else lid(k,Q)
def tyre(name,c):
    "Mud tyre: long and short lugs that run down the side wall; matt black rim with split spokes"
    group(name,c); o=V(c); s=1 if c[0]>0 else -1; h=W/2; b=R-.024; ri=R*.535; N=22
    half=[(ri,h*.80),(ri+.05,h*.93),(b-.07,h*.93),(b,h*.70)]
    ringed('Rubber',[(r,-x) for r,x in half]+[(r,x) for r,x in half[::-1]],o,20)
    def lug(S,a,w,side):
        bm=bmesh.new(); q=lambda x,r,t:bm.verts.new(o+V((side*x,r*math.sin(t),r*math.cos(t))))
        lo=[[q(x0,r0,a+k+d) for d in(-w,w)] for x0,r0,_,_,k in S]; up=[[q(x1,r1,a+k+d*.8) for d in(-w,w)] for _,_,x1,r1,k in S]; n=len(S)-1
        for j in range(n):
            bm.faces.new((up[j][0],up[j][1],up[j+1][1],up[j+1][0]))
            for e in(0,1): bm.faces.new((lo[j][e],lo[j+1][e],up[j+1][e],up[j][e]))
        for j in(0,n): bm.faces.new((lo[j][0],lo[j][1],up[j][1],up[j][0]))
        addopen('Rubber',bm,o+V((side*h*.55,(b-.08)*math.sin(a),(b-.08)*math.cos(a))))
    for side in(-1,1):
        for i in range(N):
            a=2*math.pi*(i+(.5 if side>0 else 0))/N
            lug([(.008,b-.02,.008,R-.001,0),(h*.62,b-.02,h*.78,R-.001,0),(h*.88,b-.06,h,R-.050,0),(h*.88,b-.13,h*.975,b-.105,0)][:4 if i%2 else 3],a,math.pi/N*(.70 if i%2 else .60),side)
    ringed('Rim',[(ri+.008,s*h*.78),(ri+.012,s*h*.965),(ri-.026,s*h*.965),(ri-.044,s*h*.42)],o,20)
    ringed('Rim',[(ri+.004,-s*h*.965),(ri-.03,-s*h*.965)],o,20)
    for x in(h*.30,-h*.80): disc('Rubber',o,s*x,ri+.004,20,s if x>0 else -s)
    for i in range(6):
        with at(o,(i*math.pi/3,0,0)):
            sp=lambda y0,z0,y1,z1,w0,w1,f0,f1: loft('Rim',[[V((s*x,y+q,z)) for x,q in((h*.28,-w),(h*.28,w),(f,w*.75),(f,-w*.75))] for y,z,w,f in((y0,z0,w0,f0),(y1,z1,w1,f1))],cap=False)
            sp(0,.03,0,ri*.60,.024,.018,h*.62,h*.72)
            for t in(-1,1): sp(0,ri*.52,t*ri*.40,ri*.86,.015,.015,h*.70,h*.86)
    lathe('Rim',[(.070,h*.30),(.070,h*.68),(.050,h*.80)],o,(s,0,0),8)
def flare(L,x1=1.128):
    "Wide angular arch: flat face, hard edge, stands far out"
    a,b,c=offs(L,-.012),offs(L,.070),offs(L,.120); Q=[]
    for p,m,q in zip(a,b,c): Q.append([V((fx(p.x,p.y)-.035,p.x,p.y)),V((x1-.012,p.x,p.y)),V((x1,*(p.lerp(m,.35)).xy)),V((x1-.030,m.x,m.y)),V((fx(q.x,q.y)-.010,q.x,q.y))])
    loft('Black',Q)
def house(cy,L,xi,xo):
    L=[(p.x,p.y) for p in offs(L,-.0055)]; prism('Black',[(L[0][0],.565)]+L+[(L[-1][0],.565)],xi-.02,xi,'yz')
    loft('Black',[[V((x,cy+(y-cy)*k,R+(z-R)*k)) for x,k in((xi-.01,1),(xo,1),(xo,1.02),(xi-.01,1.02))] for y,z in L])
def coil(x,y,z0,z1,lean):
    a,b=V((x,y,z0)),V((x-lean,y,z1)); cyl('Nickel',a,b,.024,6)
    for i in range(3): t=.34+i*.20; p=a.lerp(b,t); d=(b-a).normalized(); cyl('Tow',p-d*.013,p+d*.013,.050,8)
def seat(x,w,y0,y1,z,top_,heads):
    loft('Sand',[[V((x+q,y,zz)) for y,zz in((y0,z-.16),(y0,z-.03),(y0+.04,z),(y1+.08,z),(y1+.08,z-.16))] for q in(-w,w)])
    loft('Sand',[[V((x+q,y,zz)) for y,zz in((y1,z-.02),(y1+.05,top_-.03),(y1+.07,top_),(y1+.13,top_),(y1+.13,z-.02))] for q in(-w,w)])
    box('Black',(x,(y0+y1)/2+.03,(z-.16+.68)/2),(2*w-.08,y1-y0-.04,z-.16-.68),0)
    for q in heads: box('Black',(q,y1+.10,top_+.085),(.25,.06,.14),.016)
def steering(c,tilt,r,base):
    n=V((0,math.cos(tilt),math.sin(tilt))); c=V(c); cyl('Black',c-n*.035,V(base),.024,8)
    group('PickupBar'); q=frame(n)
    tube('Black',[c+q@V((r*math.cos(t),r*math.sin(t),0)) for t in[2*math.pi*i/16 for i in range(16)]],.016,5,closed=True)
    lathe('Black',[(0,-.03),(.05,-.03),(.055,0),(.038,.014),(0,.014)],c,n,8)
    up=q.inverted()@V((0,0,1)); a0=math.atan2(up.y,up.x)
    for a in(math.pi/2,-math.pi/2,math.pi): tube('Black',[c-n*.008,c+q@V((r*math.cos(a0+a),r*math.sin(a0+a),0))],.013,4)
    group('Pickup'); return dict(pivot=r4(c),axis=[round(x,5) for x in n],radius=r,range=[-110,110],note='Achse zeigt zum Fahrer')
r4=lambda c:[round(float(x),4) for x in c]

reset(); hub=dict(PickupLFront=(TX,-A,R),PickupRFront=(-TX,-A,R),PickupLBack=(TX,A,R),PickupRBack=(-TX,A,R))
for n,c in hub.items(): tyre(n,c)
group('Pickup')
# ---- sides
hood=[(-2.650,1.380,1,.12),(-2.700,1.376,1,.15),(-2.724,1.412,1,.35),(-2.705,1.462,1,.75),(-2.61,1.484,.9),(-2.25,1.507,.5),(-1.75,1.517,.15),(-1.23,1.502,0),(-1.17,1.492,0)]
hz=lambda y: lerp([(r[0],r[1]) for r in hood[3:]],y)-.122
AF,AB=arch(-A,1,.94,SILL),arch(A,.94,SILL,.86); FF,FB=arch(-A,1,.885,.570),arch(A,.94,.570,.790)
fend=[(-.990,SILL),(-.990,hz(-.99))]+[(y,hz(y)) for y in(-1.23,-1.75,-2.25)]+[(-2.575,hz(-2.575)),(-2.575,.94)]+AF
fd=[(-.975,SILL),(.055,SILL),(.055,1.54),(-.002,2.13),(-.25,2.13),(-.975,1.545)]; fh=rnd_([(-.735,1.575),(-.005,1.575),(-.050,2.070),(-.262,2.070),(-.735,1.688)],.028)
rd=[(.070,SILL),(.975,SILL),(.975,1.54),(.870,2.13),(.013,2.13),(.070,1.54)]; rh_=rnd_([(.128,1.575),(.905,1.575),(.815,2.055),(.080,2.070)],.045)
bed=[(1.085,SILL)]+AB+[(2.60,.90),(2.60,1.515),(1.085,1.515)]
for m in SIDES:
    with at(mirror=m):
        skin('Brand',fend,P,.04,us=(-2.25,),vs=VS)
        for d,h in((fd,fh),(rd,rh_)): skin('Brand',d,P,.042,[h],vs=VS); pane(h,P,seal=.030)
        skin('Black',[(.010,1.555),(.114,1.555),(.064,2.088),(-.036,2.088)],lambda y,z,d:P(y,z,d-.012),.014,e=.003,back_=False)
        skin('Brand',[(-1.340,1.372),(-.990,1.372),(-.990,1.553),(-.262,2.122),(-.388,2.110),(-1.205,1.495),(-1.340,1.392)],P,.045,vs=(1.40,1.52))
        skin('Black',[(-1.18,1.345),(-1.0,1.345),(-1.0,1.395),(-1.18,1.395)],lambda y,z,d:P(y,z,d+.018),.006,e=0,back_=False)
        skin('Black',[(-.900,1.552),(-.715,1.552),(-.715,1.735),(-.900,1.585)],lambda y,z,d:P(y,z,d-.012),.016,e=.003,back_=False)
        skin('Brand',[(.988,SILL),(1.070,SILL),(1.070,1.54),(.962,2.105),(.886,2.118),(.988,1.54)],P,.045,vs=VS); skin('Brand',bed,P,.045,vs=VS)
        for a,b,zt in((-.9825,-.9825,1.50),(.9815,.9815,1.52),(1.0775,1.0775,1.50)): skin('Black',[(a-.03,.64),(a+.03,.64),(a+.03,zt),(a-.03,zt)],lambda y,z,d:P(y,z,d+.018),.006,vs=VS,e=0,back_=False)
        skin('Black',[(.0325,.64),(.0925,.64),(.0925,1.54),(.038,2.11),(-.022,2.11),(.0325,1.54)],lambda y,z,d:P(y,z,d+.018),.006,vs=VS,e=0)   # B seam, closed on both faces
        skin('Black',[(.953,1.51),(1.01,1.51),(1.01,1.55),(.905,2.12),(.850,2.12),(.953,1.55)],lambda y,z,d:P(y,z,d+.018),.006,vs=(1.52,),e=0)
        skin('Black',[(-1.02,1.405),(-.95,1.405),(-.95,1.535),(-.225,2.12),(-.30,2.12),(-1.02,1.54)],lambda y,z,d:P(y,z,d+.018),.006,vs=(1.52,),e=0)
        flare(FF); flare(FB); house(-A,FF,.495,.975); house(A,FB,.735,.975)
        coil(.60,-A,.50,1.17,.06); coil(.80-.13,A+.22,.46,1.02,.05)
        for y in(-.08,.84): box('Black',(fx(0,1.375)-.001,y,1.372),(.012,.17,.070),0); box('Brand',(fx(0,1.38)+.020,y-.01,1.382),(.030,.185,.036),.008)
        # vents behind the front wheel, dark blade under the pillar
        for k in range(6): z=1.005+k*.042; y0=[p.x for p in offs(AF,.140) if p.x>-A and p.y<z+.03][0]; box('Black',(fx(0,z)-.001,(max(y0,-1.20)-1.004)/2,z),(.014,abs(max(y0,-1.20)+1.004),.018),0)
        skin('Black',[(-1.37,1.355),(-1.20,1.325),(-1.07,1.255),(-1.005,1.255),(-1.005,1.305),(-1.12,1.355)],lambda y,z,d:P(y,z,d-.012),.02,vs=(1.30,),e=.005,back_=False)
        # tube step
        tube('Black',[(.84,-.96,.60),(1.015,-.92,.530),(1.015,1.00,.530),(.84,1.04,.60)],.046,8,.08,2)
        for y in(-.42,.52): box('Graphite',(1.015,y,.577),(.060,.55,.010),0)
        for y in(-.6,.1,.8): box('Black',(.80,y,.55),(.36,.06,.05),0)
        box('Black',(.930,.03,.605),(.05,1.98,.06),0)
        box('Black',(.945,1.845,1.520),(.095,1.54,.034),.008)
        # mirror in body colour on a black arm
        box('Black',(.985,-.745,1.625),(.13,.075,.050),.008)
        loft('Brand',[[V((1.082+(px-1.082)*k,yy,1.690+(pz-1.690)*k)) for px,pz in rnd_([(.990,1.595),(1.172,1.595),(1.172,1.785),(.990,1.785)],.035,2)] for yy,k in((-.86,.62),(-.82,.95),(-.72,1))])
        box('Black',(1.078,-.785,1.588),(.150,.110,.040),.008)
        skin('Nickel',rnd_([(1.004,1.610),(1.158,1.610),(1.158,1.770),(1.004,1.770)],.02,1),lambda u,v,d:V((u,-.712-d,v)),.006,e=0)
# ---- bonnet with power dome and black louvred vent, roof, glass
top(fx,hood,((0,0),(.38,.0),(.46,.052),(.78,.056),(.94,.070),(1.002,.108),(1.005,.140)),.15)
top(fx,[(-2.16,1.505,0),(-2.11,1.562,0),(-1.70,1.584,0),(-1.36,1.568,0),(-1.325,1.490,0)],((0,0),(.84,.003),(.93,.012),(1.022,.076)),0,k='Black',part=.33)
for k in range(5): box('Graphite',(0,-2.02+k*.145,1.573+.006*min(k,2)),(.54,.055,.030),0)
top(fx,[(-.395,2.125,0,.2),(-.375,2.165,0,.6),(-.26,2.195,0),(.20,2.220,0),(.62,2.212,0),(.89,2.185,0,.75),(.950,2.125,0,.2)],((0,0),(.5,.004),(.80,.014),(.92,.032),(1.0,.062),(1.010,.085)),-.05,.03)
sv=V((0,.83,.645)); sl=sv.normalized(); nr=V((0,-sl.z,sl.y)); base=V((0,-1.205,1.492)); Lw=sv.length*1.005
W_=lambda u,v,d: base+V((u,.06*(u/.95)**2,0))+sl*v-nr*d
xs=lambda v:fx(-.5,1.492+v*sl.z)-.006
skin('Brand',[(-xs(-.11),-.11),(xs(-.11),-.11),(xs(Lw),Lw),(-xs(Lw),Lw)],W_,.04,[wh:=rnd_([(-.880,.112),(.880,.112),(.770,Lw-.100),(-.770,Lw-.100)],.05)],us=(-.45,0,.45)); pane(wh,W_,seal=.030,us=(-.45,0,.45))
for s in(-1,1): tube('Black',[W_(s*.14-.05,.105,-.022),W_(s*.14+.52*(1 if s>0 else .8),.205,-.022)],.009,4)
def cowl(x,dr): b=.06*(x/.95)**2; h=1.512-dr; return [V((x,y+b,z)) for y,z in((-1.305,h-.035),(-1.305,h),(-1.158,1.541),(-1.158,1.45))]
loft('Black',[cowl(x,dr) for x,dr in((-.972,.074),(-.80,.057),(-.455,.052),(-.365,0),(.365,0),(.455,.052),(.80,.057),(.972,.074))])
Bk=lambda u,v,d:V((u,1.075-d-.193*max(v-1.54,0),v))
skin('Brand',[(-.92,.66),(.92,.66),(.955,1.54),(.836,2.108),(-.836,2.108),(-.955,1.54)],Bk,.04,[bh:=rnd_([(-.76,1.60),(.76,1.60),(.69,2.06),(-.69,2.06)],.05)],vs=(1.54,)); pane(bh,Bk,seal=.030)
cyl('Black',(-.80,-1.42,1.44),(-.80,-1.36,2.00),.008,4)
# ---- nose: near vertical, black frame joins both lamps, body colour strip below
yf=lambda x:-2.690+.15*abs(x/.95)**3
F=lambda u,v,d:V((u,yf(u)+d+.05*(v-1.0),v))
US=(-.80,-.62,-.3,.3,.62,.80)
skin('Brand',[(-.925,.925),(.925,.925),(.950,1.10),(.950,1.350),(.912,1.380),(.55,1.408),(.345,1.460),(-.345,1.460),(-.55,1.408),(-.912,1.380),(-.950,1.350),(-.950,1.10)],F,.05,us=US)
skin('Black',[(-.80,1.045),(-.64,1.005),(.64,1.005),(.80,1.045),(.905,1.120),(.918,1.372),(-.918,1.372),(-.905,1.120)],lambda u,v,d:F(u,v,d-.012),.03,us=US,e=.006,back_=False)
Y=-2.705
box('Graphite',(0,Y-.032,1.188),(1.17,.074,.128),.018)
for z,w,h_ in((1.040,1.16,.028),(1.095,1.18,.018),(1.285,1.20,.018),(1.325,1.20,.018)): box('Graphite',(0,Y-.008,z),(w,.030,h_),0)
for i in range(7): x=-.48+i*.16; box('Graphite',(x,Y-.004,1.29),(.018,.022,.085),0); box('Graphite',(x,Y-.004,1.09),(.018,.022,.10),0)
box('Black',(0,Y-.016,1.358),(1.24,.060,.036),.008)
for x in(-.24,0,.24): box('Safety',(x,Y-.050,1.360),(.105,.016,.022),0)
for s in(-1,1):
    def lamp(k,x0,x1,z0,z1,d,q=0): skin(k,[(s*x0,z0),(s*(x1-q),z0),(s*x1,z1),(s*x0,z1)][::s],lambda u,v,t:F(u,v,t-d),.02,us=(-.8,.8),e=.004)
    lamp('Lens',.640,.912,1.344,1.366,.026); lamp('Lens',.848,.910,1.105,1.330,.026,.020)
    lamp('Graphite',.650,.822,1.240,1.326,.024); lamp('Graphite',.650,.822,1.105,1.200,.024)
    lamp('Lens',.700,.765,1.262,1.302,.034); lamp('Lens',.700,.765,1.135,1.168,.034)
    # marker on the front edge of the arch
    a,b=offs(AF,.062)[:2]; q=a.lerp(b,(1.02-a.y)/(b.y-a.y)); box('Safety',(s*1.121,q.x,1.020),(.036,.050,.090),.004)
# ---- steel bumper with raised corners, hoop, light bar, skid plate, hooks
sec=[(-1.11,-2.470,.80,.955),(-.92,-2.640,.77,.950),(-.60,-2.820,.70,.935),(-.50,-2.880,.655,.930)]; sec+=[(-x,*r) for x,*r in sec[::-1]]
loft('Black',[[V((x,y,z)) for y,z in((-2.40,z0),(min(f+.07,-2.43),z0),(f,z0+.050),(f,z1-.050),(min(f+.05,-2.43),z1),(-2.40,z1))] for x,f,z0,z1 in sec])
box('Graphite',(0,-2.884,.800),(.80,.020,.095),.006); box('Lens',(0,-2.892,.800),(.56,.016,.036),0)
for s in(-1,1):
    d=V((.18,.32)).normalized(); 
    with at((s*.765,-2.732,.850),(0,0,s*math.atan2(.18,.32))): box('Graphite',(0,-.004,0),(.20,.020,.085),.004); box('Lens',(-.045,-.014,0),(.055,.012,.050),0); box('Lens',(.045,-.014,0),(.055,.012,.050),0)
    box('Tow',(s*.36,-2.862,.655),(.17,.080,.040),.012)
tube('Black',[(-.88,-2.600,.945),(-.47,-2.830,1.085),(.47,-2.830,1.085),(.88,-2.600,.945)],.030,8,.10,2)
for s in(-1,1): tube('Black',[(s*.34,-2.830,.925),(s*.42,-2.832,1.085)],.028,6)
loft('Nickel',[[V((-w,y,z)),V((w,y,z)),V((w,y+.02,z+.022)),V((-w,y+.02,z+.022))] for w,y,z in((.50,-2.800,.675),(.58,-2.770,.610),(.54,-2.680,.525),(.44,-2.48,.455))])
box('Black',(0,-2.800,.625),(.24,.050,.110),.006)
# ---- cab inside
box('Black',(0,.0075,.675),(1.89,2.075,.04),0); wz=(.660,.855,.905,1.30,1.44); prism('Black',[(fx(0,z)-.020,z) for z in wz]+[(.020-fx(0,z),z) for z in wz[::-1]],-1.045,-1.015); box('Black',(0,-1.83,.90),(.94,1.50,.62),0)
loft('Black',[[V((s*(fx(0,z)-.030),y,z)) for y,z in((-1.06,1.22),(-.80,1.24),(-.735,1.31),(-.75,1.42),(-.84,1.470),(-1.06,1.490))] for s in(-1,1)])
box('Screen',(0,-.742,1.385),(.28,.022,.11),0)
box('Black',(0,-.285,.90),(.235,.59,.44),0); box('Black',(0,-.325,1.325),(.32,.57,.41),.012); box('Black',(0,0,1.325),(.235,.09,.41),0)   # tall console, hides the inner arms
S=(.405,-.08,.93); sw=.235
for s in(-1,1): seat(s*S[0],sw,-.34,.080,S[2],1.48,(s*S[0],))
seat(0,.84,.46,.80,.94,1.50,(-.44,.44)); st=steering((S[0],-.565,1.315),.62,.170,(S[0],-.78,1.24))
# ---- bed: floor between the wheel boxes
Y0,Y1=1.10,2.60; ym=(Y0+Y1)/2
box('Black',(0,ym,1.080),(1.450,1.48,.016),0)
for s in(-1,1):
    for a,b in((1.100,1.33),(2.27,2.59)): box('Black',(s*.832,(a+b)/2,1.0815),(.235,b-a,.016),0)
    with at(mirror=s<0): prism('Black',[(1.32,1.07),(1.42,1.235),(2.18,1.235),(2.28,1.07),(2.255,1.07),(2.165,1.216),(1.435,1.216),(1.345,1.07)],.720,.938,'yz')
for i in range(7): box('Graphite',(-.60+i*.20,ym,1.0935),(.07,1.47,.013),0)
box('Brand',(0,1.108,1.30),(1.87,.030,.46),0); box('Black',(0,1.108,1.522),(1.80,.060,.034),.008)
box('Black',(0,2.545,.965),(1.60,.050,.235),0)
# ---- frame and running gear
for s in(-1,1):
    box('Black',(s*.40,.05,.565),(.10,4.90,.12),0)
    tube('Graphite',[(s*.36,-A-.16,.50),(s*.70,-A,.44)],.026,6); tube('Graphite',[(s*.36,-A+.16,.50),(s*.70,-A,.44)],.026,6)
    cyl('Nickel',(s*.60,2.44,.600),(s*.60,2.755,.600),.066,10); cyl('Black',(s*.60,2.750,.600),(s*.60,2.761,.600),.050,8)
box('Black',(0,.0,.55),(.72,1.7,.10),0)
cyl('Black',(-.76,A,R),(.76,A,R),.052,8); ball('Black',(0,A,R),.12,(1.15,1,1),8)
# ---- tail
for s in(-1,1):
    box('Brand',(s*.872,2.615,1.205),(.165,.060,.610),.010)
    box('Black',(s*.880,2.645,1.300),(.142,.026,.370),.008)
    box('Brand',(s*.960,2.5925,1.3525),(.030,.009,.305),0)   # closes the corner between side and lamp post
    box('Stop',(s*.918,2.657,1.300),(.052,.020,.335),.004); box('Stop',(s*.852,2.657,1.440),(.068,.020,.056),.004); box('Stop',(s*.852,2.657,1.160),(.068,.020,.056),.004)
    box('Lens',(s*.852,2.655,1.335),(.060,.016,.070),0); box('Safety',(s*.852,2.655,1.250),(.060,.016,.070),0)
bs=[(-1.09,2.560,.74,.930),(-.80,2.770,.70,.900),(-.45,2.790,.66,.880)]; bs+=[(-x,*r) for x,*r in bs[::-1]]
loft('Black',[[V((x,y,z)) for y,z in((2.44,z0),(f-.04,z0),(f,z0+.05),(f,z1-.04),(f-.03,z1),(2.44,z1))] for x,f,z0,z1 in bs])
box('Graphite',(0,2.690,.884),(.86,.110,.012),0); box('Nickel',(0,2.792,.770),(.36,.012,.095),0)
# ---- tailgate, hinged at its lower edge, dark centre field
group('PickupGate'); HY,HZ=2.615,.955
G=lambda u,v,d:V((u,2.645-d,v))
skin('Brand',[(-.782,.925),(.782,.925),(.782,1.510),(-.782,1.510)],G,.045,e=.010)
skin('Black',rnd_([(-.755,1.085),(.755,1.085),(.755,1.335),(-.755,1.335)],.02,1),lambda u,v,d:G(u,v,d-.014),.018,e=.008)
box('Brand',(0,2.650,1.425),(.30,.024,.050),.010)
box('Black',(0,2.625,1.520),(1.56,.090,.034),.008)
cen=lambda n,lo,hi:[*r4([(a+b)/2 for a,b in zip(lo,hi)]),*r4([b-a for a,b in zip(lo,hi)])]
ys=(1.42,1.86,2.30); H=[('Base',(-.48,-2.60,.42),(.48,2.60,1.06)),('Nose',(-.98,-2.72,.92),(.98,-1.02,1.52)),('Cab',(-.97,-1.02,.52),(.97,1.09,2.20)),('BedL',(.93,1.09,1.08),(1.0,2.66,1.54)),('BedR',(-1.0,1.09,1.08),(-.93,2.66,1.54)),('Bumper',(-1.10,-2.90,.62),(1.10,-2.44,.95)),('Tail',(-1.09,2.42,.66),(1.09,2.79,1.05))]
deliver('Pickup',dict(wheels={n:dict(center=r4(c),axis=[1,0,0],radius=R,width=W) for n,c in hub.items()},radius=R,width=W,track=TX,axle=A,axles=[-A,A],
  recolor=['Pickup_3855FA','PickupGate_3855FA'],
  seat=dict(point=r4(S),forward=[0,-1,0],note='Oberkante Sitz unter der Hüfte'),mate=dict(point=r4((-S[0],*S[1:])),forward=[0,-1,0]),
  steering=st,slots=[dict(point=[s*.23,y,BED],yaw=0) for y in ys for s in(-1,1)],pairs=[dict(point=[0,y,BED],yaw=0,slots=[2*i+1,2*i+2]) for i,y in enumerate(ys)],
  door=[1.75,-.10,0],rear=[0,3.60,0],hulls=[cen(*h) for h in H],hullNames=[h[0] for h in H],
  moving=dict(PickupGate=dict(meshes=['PickupGate_1D2126','PickupGate_3855FA'],pivot=[0,HY,HZ],axis=[-1,0,0],range=[0,90],note='0 zu, 90 nach hinten aufgeklappt')),replaces=[]))
for k,n in sorted(tally.items(),key=lambda t:-t[1])[:22]: print('  ',k,n)

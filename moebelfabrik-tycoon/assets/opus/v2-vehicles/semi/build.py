"""Semi tractor (tractor.glb) and box trailer (trailer.glb). Metres, front -Y, driver side L = +X. Cab helpers follow ../../r2vehicles/truckbig_build.py.
blender -b --factory-startup -t 4 --python-exit-code 1 -P build.py"""
import sys, math; sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
# ---- dimensions to change -------------------------------------------------------------------------------------------
TRACTOR_LENGTH=4.90; TRACTOR_WIDTH=2.35; WHEELBASE=3.10; TRACTOR_KINGPIN=1.20      # kingpin: y behind the middle between the axles
REAR_OVERHANG=.50                                                                  # rear axle to the end of the frame
TRAILER_LENGTH=8.00; TRAILER_WIDTH=2.40; TRAILER_FRONT=-3.95; TRAILER_KINGPIN=-3.10; TRAILER_AXLES=(2.00,3.05)   # y from the middle pallet
SIDE_HALF=3.00                                                                     # half length of the side walls that open
COUPLING_Z=1.04; CAB_CLEARANCE=.22                                                 # gap between cab and the circle of the trailer corners; at 8 degrees of pitch the upper corners come .19 closer
# ---------------------------------------------------------------------------------------------------------------------
import common; from common import *
from pallet import pallet
COL.update(WoodA='e8bf8c',WoodB='f0cfa0',WoodC='c8905b')
r4=lambda c:[round(float(x),4) for x in c]
def hull(n,lo,hi): return dict(name=n,box=r4([(a+b)/2 for a,b in zip(lo,hi)]+[b-a for a,b in zip(lo,hi)]))
def span(k,lo,hi,r=0,seg=1): box(k,[(a+b)/2 for a,b in zip(lo,hi)],[abs(b-a) for a,b in zip(lo,hi)],r if r>.006 else 0,seg)
A=WHEELBASE/2; R=.48; SW=TRACTOR_WIDTH/2.35; SWING=math.hypot(TRAILER_WIDTH/2,TRAILER_KINGPIN-TRAILER_FRONT)
REAR=A+REAR_OVERHANG; F0=REAR-TRACTOR_LENGTH+.238; K=TRACTOR_KINGPIN; CB=K-SWING-CAB_CLEARANCE      # rear end, front edge of the cab sides, rear wall
assert CB-F0>1.95,'cab too short for seats and bunk'; assert A-K<.75 and K<=A+.1,'kingpin must sit near the rear axle'
# ---- wheels ----
def face(k,prof,o,seg,s):
    "Single-sided lathe about X. prof runs from the outside to the centre as (radius, height along s)."
    bm=bmesh.new(); Q=[[bm.verts.new(o+V((s*a,r*math.sin(t),r*math.cos(t)))) for t in[2*math.pi*i/seg for i in range(seg)]] if r>1e-6 else None for r,a in prof]
    for (r0,a0),(r1,a1),P0,P1 in zip(prof,prof[1:],Q,Q[1:]):
        na,nr=r0-r1,a1-a0
        if P1 is None: f=[bm.faces.new(P0)]
        else: f=[bm.faces.new((P0[i],P0[(i+1)%seg],P1[(i+1)%seg],P1[i])) for i in range(seg)]
        for i,q in enumerate(f):
            q.normal_update(); t=2*math.pi*(i+.5)/seg
            if q.normal.dot(V((s*na,nr*math.sin(t),nr*math.cos(t))))<0: q.normal_flip()
    addraw(k,bm)
def wheel(name,c,R,tyres,deep,seg=20):
    "tyres: (offset from the hub, half width). deep: dished rear rim, otherwise a front rim with a standing hub."
    group(name,c); o=V(c); s=1 if c[0]>0 else -1; ri=R*.60
    for x,h in tyres:
        half=[(ri,h),(R-.05,h),(R,h*.74)]
        ringed('Rubber',[(r,-q) for r,q in half]+[(r,q) for r,q in half[::-1]],o+V((x,0,0)),seg)
    e=max(x+h for x,h in tyres)*.985
    d=(.40 if deep else .80)*e; q=.36*e if deep else .72*e
    face('Nickel',[(ri+.004,e),(ri-.018,e),(ri-.034,q),(.165,d),(.150,d),(.105,min(d+.03,e*.96)),(.095,e*(.80 if deep else 1)),(0,e*(.80 if deep else 1))],o,seg,s)
    face('Nickel',[(ri+.004,e),(ri-.03,e),(ri-.05,e*.45)],o,seg,-s); face('Rubber',[(ri-.05,e*.45),(0,e*.45)],o,seg,-s)
    r0,r1=ri-.040,.172; z=lambda r:q+(d-q)*(ri-.034-r)/(ri-.034-.165)+.0045
    for i in range(10):                                                                # hand holes
        t=2*math.pi*(i+.5)/10; bm=bmesh.new(); f=bm.faces.new([bm.verts.new(o+V((s*z(r),r*math.sin(t+a),r*math.cos(t+a)))) for r,a in((r1+.012,-.09),(r1+.012,.09),((r0+r1)/2+.01,.15),(r0-.008,.09),(r0-.008,-.09),((r0+r1)/2+.01,-.15))]); f.normal_update()
        if f.normal.x*s<0: f.normal_flip()
        addraw('Rubber',bm)
# ---- cab parts ----
def mirror(x0,x1,y,z,h,foot):
    xm=(x0+x1)/2
    for s,f in zip((-1,1),foot): tube('Black',[f,(xm,y+.01,z+s*(h/2-.05))],.016,5); box('Black',f,(.022,.06,.06),0)
    for a,b in((z-h/2,z-.10),(z-.085,z+h/2)):
        c,g=(a+b)/2,(b-a)/2
        loft('Brand',[[V((xm+(px-xm)*k,yy,c+(pz-c)*k)) for px,pz in rnd_([(x0,a),(x1,a),(x1,b),(x0,b)],.03,1)] for yy,k in((y-.065,.60),(y-.02,.96),(y+.03,1))])
        skin('Nickel',rnd_([(x0+.012,a+.012),(x1-.012,a+.012),(x1-.012,b-.012),(x0+.012,b-.012)],.02,1),lambda u,v,d:V((u,y+.0345-d,v)),.006,e=0)
def seat_(x,y,z,top_):
    w=.27
    loft('Sand',[[V((xx,yy,zz)) for yy,zz in((y-.28,z-.16),(y-.28,z-.03),(y-.25,z-.004),(y-.16,z),(y+.26,z),(y+.26,z-.16))] for xx in(x-w,x+w)],b_=.012)
    loft('Sand',[[V((xx,yy,zz)) for yy,zz in((y+.16,z-.05),(y+.205,top_-.03),(y+.225,top_),(y+.295,top_),(y+.305,top_-.03),(y+.285,z-.05))] for xx in(x-w,x+w)],b_=.012)
    span('Black',(x-w+.04,y-.22,z-.375),(x+w-.04,y+.22,z-.16)); box('Black',(x,y+.26,top_+.10),(.26,.055,.18),.016)
def steering(g,c,tilt,r,base):
    n=V((0,math.cos(tilt),math.sin(tilt))); c=V(c); cyl('Black',c-n*.035,V(base),.022,6)
    g0=state['g']; group(g); q=frame(n)
    tube('Black',[c+q@V((r*math.cos(t),r*math.sin(t),0)) for t in[2*math.pi*i/16 for i in range(16)]],.0145,5,closed=True)
    lathe('Black',[(0,-.03),(.045,-.03),(.05,0),(.036,.014),(0,.014)],c,n,8)
    up=q.inverted()@V((0,0,1)); a0=math.atan2(up.y,up.x)
    for a in(math.pi/2,-math.pi/2,math.pi): t=a0+a; tube('Black',[c-n*.008,c+q@V((r*math.cos(t),r*math.sin(t),0))],.012,4)
    group(g0); return dict(mesh=g+'_1D2126',pivot=r4(c),axis=[round(x,5) for x in n],radius=r,range=[-110,110],note='Achse zeigt zum Fahrer')
AR=.59; SILL=.52; BELT=1.74; TOPZ=2.70                                             # AR: wheel opening, room for 37 degrees of lock and 9 cm of travel
def tractor():
    reset(); TX=round(.930*SW,4); BX=round(.895*SW,4); TW=.27
    hub=dict(SemiLFront=(TX,-A,R),SemiRFront=(-TX,-A,R),SemiLBack=(BX,A,R),SemiRBack=(-BX,A,R)); twin=((-.13,.12),(.13,.12))
    for n,c in hub.items(): wheel(n,c,R,twin if 'Back' in n else ((0,TW/2),),'Back' in n)
    group('Semi'); tab=[(z,x*SW) for z,x in((.5,1.128),(1.13,1.160),(1.80,1.160),(2.30,1.140),(2.75,1.105),(3.05,1.06))]; w=SW
    t_=lambda y:min(max((F0+.42-y)/.42,0),1)
    fx=lambda y,z: lerp(tab,z)-.105*t_(y)**2
    P=lambda y,z,d:V((fx(y,z)-d,y,z)); VS=(1.80,2.30); US0=(F0+.12,F0+.26,F0+.42)
    ap=lambda z,o=0: F0+.15*max(z-BELT,0)+o
    D0,D1=F0+.25,F0+1.50                                                              # door
    skirt=[(CB,SILL),(CB,1.125),(F0,1.125),(F0,.62),(F0+.10,.56),(F0+.10,SILL)]+arc(-A,R,AR+.010,SILL,12)
    door=[(D0,1.135),(D1,1.135),(D1,TOPZ),(ap(TOPZ,.13),TOPZ),(D0,1.90)]
    dh=rnd_([(D0+.10,1.80),(D1-.11,1.72),(D1-.11,2.58),(D0+.10,2.58),(D0+.08,2.1)],.06)
    for m in(False,True):
        with at(mirror=m):
            skin('Brand',skirt,P,.04,us=US0); skin('Brand',door,P,.042,[dh],us=US0,vs=VS); pane(dh,P,us=US0,vs=(2.30,))
            skin('Brand',[(F0,1.135),(D0-.014,1.135),(D0-.014,1.895),(ap(TOPZ,.115),TOPZ),(ap(TOPZ),TOPZ),(F0,BELT)],P,.045,us=US0,vs=VS)
            skin('Brand',[(D1+.014,1.135),(CB,1.135),(CB,TOPZ),(D1+.014,TOPZ)],P,.045,vs=VS)
            for a in(D0-.007,D1+.007): skin('Black',[(a-.04,1.14),(a+.04,1.14),(a+.04,TOPZ-.02),(a-.04,TOPZ-.02)] if a>D0 else [(a-.04,1.14),(a+.04,1.14),(a+.04,1.89),(ap(TOPZ-.02,.158),TOPZ-.02),(ap(TOPZ-.02,.085),TOPZ-.02),(a-.04,1.90)],lambda y,z,d:P(y,z,d+.018),.016,us=US0,vs=VS,e=0)
            skin('Black',[(F0+.001,1.105),(CB-.001,1.105),(CB-.001,1.155),(F0+.001,1.155)],lambda y,z,d:P(y,z,d+.009),.007,us=US0,e=0)
            flare(-A,R,AR,SILL,1.145*w,1.175*w,12,.040); house(-A,R,AR,.495,1.10*w,.55,n=12)
            # the soft edge of a stripe ends 4 mm inside of the panel, so its outline stays clean
            q=lambda y,z,d:P(y,z,d-.005); g=1.15; g1=math.sqrt(1+g*g); gt=(g1-1)/g; a,b=D1+.026,CB-.016; m0=(a+b)/2-.08; Zs=1.30
            for z,h in((1.296,.108),(1.431,.038)):                                                  # double stripe of the fleet, climbing over the sleeper
                skin('Sand',[(D0+.006,z),(D1-.006,z),(D1-.006,z+h),(D0+.006,z+h)],q,.012,us=US0,e=.009,back_=False)
                lo,hi=z-Zs,z-Zs+h; up=lambda o:Zs+g*(b-m0)+o*g1
                skin('Sand',[(a,z),(m0-lo*gt,z),(b,up(lo)),(b,up(hi)),(m0-hi*gt,z+h),(a,z+h)],q,.012,vs=VS,e=.009,back_=False)
            box('Black',(fx(D1,1.64)+.010,D1-.16,1.64),(.026,.19,.036),0)
            tube('Black',[(1.145*w,D1+.09,1.25),(1.195*w-.02,D1+.09,1.29),(1.165*w,D1+.09,2.30),(1.11*w,D1+.09,2.34)],.014,5)
            for i in range(5): z=2.12+i*.08; span('Black',(fx(0,z)-.006,CB-.40,z-.018),(fx(0,z)+.010,CB-.09,z+.018))
            mirror(1.178*w,1.318*w,F0+.10,2.20,.62,[(fx(F0+.19,z)+.004,F0+.19,z) for z in(1.98,2.32)])
            y0,y1=F0+.17,-A-AR-.045                                                                # three steps between bumper and wheel
            skin('Black',[(y0,.36),(y1,.36),(y1,1.09),(y0,1.09)],lambda y,z,d:P(y,z,d-.005),.02,us=US0,e=0,back_=False); span('Black',(.70,y0,.30),(1.10*w,y1,.52))
            for z in(.40,.66,.92):
                yy=[y0+.05,(y0+y1)/2+.01,y1-.02]                                                 # treads follow the curve of the side
                for k,o,a_,b_ in(('Nickel',.026,z,z+.035),('Black',.008,z+.034,z+.050)): prism(k,[(.985*w,yy[0]),(.985*w,yy[-1])]+[(fx(y,z)+o,y) for y in yy[::-1]],a_,b_,'xy')
            # side fairing behind the cab: stays outside the circle of the trailer corners
            ye=min(K-math.sqrt((SWING+.05)**2-(1.02*w)**2),K-TRAILER_WIDTH/2-.04)
            skin('Brand',[(CB+.012,.98),(ye-.10,.98),(ye,1.10),(ye,2.62),(ye-.16,3.00),(CB+.012,3.00)],lambda y,z,d:P(y,z,d+.004),.035,vs=VS+(2.75,))
            skin('Black',[(CB-.012,1.0),(CB+.022,1.0),(CB+.022,2.685),(CB-.012,2.685)],lambda y,z,d:P(y,z,d+.012),.020,vs=VS,e=0)
    # high roof
    half=((0,0),(.45,.02),(.72,.07),(.88,.20),(.965,.48),(1.0,1.0)); E=TOPZ-.012; RR=[]
    def rim(y,z,b):                                                                      # b: sweep of the front edge, the same curve as the windscreen
        L=[]
        for f,dr in half: X_=f*(fx(y+b,TOPZ)-(z-TOPZ)*.12*(1-dr)+.003); L.append((X_,y+b*(X_/(1.05*w))**2,z-dr*(z-E)))
        return L
    full=lambda h:[V((-x,yy,zz)) for x,yy,zz in h[:0:-1]]+[V(p) for p in h]
    rows=[(F0+.036,E,.10),(F0+.066,2.80,.10),(F0+.17,2.91,.09),(F0+.42,3.01,.05),(F0+.80,3.065,0),(CB-.30,3.08,0),(CB-.04,3.06,0),(CB,3.02,0)]
    def roof(x,y):                                                                       # height of the roof skin
        f=[(r[0],rim(*r)) for r in rows]; hs=[(yy,lerp([(p[0],p[2]) for p in h],abs(x))) for yy,h in f]; return lerp(hs,y)
    sheet('Brand',[full(rim(*r)) for r in rows],.03)
    h=[(p.x*.985,p.z-.004) for p in full(rim(CB,3.02,0))]; skin('Brand',[(h[0][0],TOPZ-.04)]+h+[(h[-1][0],TOPZ-.04)],lambda u,v,d:V((u,CB-.006-d,v)),.02,e=0)
    # roof spoiler
    sp=[(F0+1.05,3.09),(CB-.55,3.19),(CB-.12,3.265),(CB+.016,3.275)]; SR=[]              # its foot follows the roof
    for x,k,dy in((-.96,.40,.12),(-.90,.80,.05),(-.78,.96,.01),(-.58,1,0),(.58,1,0),(.78,.96,.01),(.90,.80,.05),(.96,.40,.12)):
        ys=(F0+.95+dy,CB-.62,CB-.30,CB-.04); SR.append([V((x*w,ys[0],roof(x*w,ys[0])-.02))]+[V((x*w,y+(dy if i<1 else 0),3.03+(z-3.03)*k)) for i,(y,z) in enumerate(sp)]+[V((x*w,CB+.016,roof(x*w,CB)-.03))]+[V((x*w,y,roof(x*w,y)-.03)) for y in ys[:0:-1]])
    loft('Brand',SR)
    def front(x,z):                                                                      # y of the roof skin at a height
        H=[rim(*r) for r in rows[:5]]; at_=lambda h,i: lerp([(p[0],p[i]) for p in h],abs(x)); return lerp([(at_(h,2),at_(h,1)) for h in H],z)
    for x in(-.72,-.36,0,.36,.72):                                                       # lamps end inside of the skin, not in the cab
        z=2.885-.02*abs(x); z0,z1=z-.0225,z+.0225; loft('Safety',[[V((u*w,front(u*w,z0)-.018,z0)),V((u*w,front(u*w,z0)-.018,z1)),V((u*w,front(u*w,z1)+.012,z1)),V((u*w,front(u*w,z0)+.012,z0))] for u in(x-.07,x+.07)])
    for s in(-1,1):
        cyl('Nickel',(s*.44,F0+.64,3.105),(s*.44,F0+.98,3.105),.022,6); cyl('Nickel',(s*.44,F0+.50,3.108),(s*.44,F0+.66,3.105),.046,8,.024); box('Black',(s*.44,F0+.78,3.068),(.05,.10,.05),0)
    # windscreen and visor
    d_=V((0,.15*(TOPZ-BELT),TOPZ-BELT)); sl=d_.normalized(); nr=V((0,-sl.z,sl.y)); base=V((0,F0-.10,BELT)); Lw=d_.length
    W_=lambda u,v,d: base+V((u,.10*(u/(1.05*w))**2,0))+sl*v-nr*d
    xs=lambda v:fx(F0+v*sl.y,BELT+v*sl.z)-.004; US=(-.85,-.6,-.3,.3,.6,.85)
    skin('Brand',[(-xs(0),0),(xs(0),0),(xs(Lw*.58),Lw*.58),(xs(Lw),Lw),(-xs(Lw),Lw),(-xs(Lw*.58),Lw*.58)],W_,.04,[wh:=rnd_([(-.985*w,.045),(.985*w,.045),(.945*w,Lw-.06),(-.945*w,Lw-.06)],.07)],us=US); pane(wh,W_,us=US)
    for x,q in((-.62,.52),(-.02,.52),(.55,.36)): tube('Black',[W_(x,.055,-.012),W_(x+q,.18,-.018)],.011,4)
    loft('Black',[[W_(u*w,Lw-.015+(v-.015)*k,-.004+(d+.004)*k) for v,d in((0,-.004),(-.10,-.205),(-.135,-.215),(-.135,-.17),(-.085,-.004))] for u,k in((-1.075,.42),(-1.0,.86),(-.6,1),(0,1),(.6,1),(1.0,.86),(1.075,.42))])
    # face
    yf=lambda x:F0-.15+.15*abs(x/(1.055*w))**2.6
    F=lambda u,v,d:V((u,yf(u)+d,v)); UF=(-.98,-.88,-.70,-.4,.4,.70,.88,.98); e=lambda z:fx(F0,z)
    e=lambda z:fx(F0,z)-.018                                                             # ends behind the cover strip of the belt seam
    skin('Brand',[(-e(.76),.76),(e(.76),.76),(e(1.13),1.13),(e(BELT),1.765),(-e(BELT),1.765),(-e(1.13),1.13)],F,.05,us=UF)
    def grille(x0,x1,z0,z1,n,k='Black'):
        skin('Black',rnd_([(-x0,z0),(x0,z0),(x1,z1),(-x1,z1)],.05,2),lambda u,v,d:F(u,v,d-.014),.03,us=UF,e=.006)
        for i in range(n):
            t=(i+.5)/n; z=z0+.03+(z1-z0-.06)*t; ww=x0+(x1-x0)*t-.045
            loft(k,[[V((x,yf(x)-.014+dy,z+dz)) for dy,dz in((-.024,-.016),(-.030,.010),(-.006,.018),(-.002,-.016))] for x in(-ww,-.4,0,.4,ww)])
    grille(.84*w,.90*w,1.40,1.60,2,'Nickel'); grille(.62*w,.74*w,.80,1.24,4)
    skin('Black',[(-.98*w,1.664),(.98*w,1.664),(.98*w,1.692),(-.98*w,1.692)],lambda u,v,d:F(u,v,d-.006),.012,us=UF,e=.003,back_=False)
    # bumper in body colour, dark lip, lamps
    X=1.150*w; bz=lambda x:yf(x*.89)-.035
    loft('Brand',[[V((x,bz(x)+dy,z)) for dy,z in((.14,.385),(-.01,.385),(-.030,.42),(-.030,.70),(-.005,.775),(.14,.775))] for x in(-X,-.98*w,-.75*w,-.4,.4,.75*w,.98*w,X)])
    loft('Black',[[V((x,bz(x)+dy,z)) for dy,z in((.13,.27),(.02,.27),(-.022,.31),(-.022,.392),(.13,.392))] for x in(-X+.012,-.98*w,-.75*w,-.4,.4,.75*w,.98*w,X-.012)])
    q=lambda u,v,d:V((u,bz(u)-.030+d,v)); UB=(-.98*w,-.75*w,-.4,.4,.75*w,.98*w)
    skin('Black',rnd_([(-.56*w,.44),(.56*w,.44),(.60*w,.69),(-.60*w,.69)],.04,2),lambda u,v,d:q(u,v,d-.008),.02,us=UB,e=.004)
    for z in(.60,.655): loft('Black',[[V((x,bz(x)-.038+dy,z+dz)) for dy,dz in((-.020,-.012),(-.020,.012),(-.002,.012),(-.002,-.012))] for x in(-.55*w,-.4,.4,.55*w)])
    for s in(-1,1):
        loft('Brand',[[V((s*x,y,z)) for y,z in((y0,.385),(y0,.775),(y1,.775-t),(y1,.385+t))] for x,y0,y1,t in((1.0*w,F0-.02,F0+.20,0),(X,F0+.045,F0+.19,0))])
        loft('Black',[[V((s*x,y,z)) for y,z in((y0,.27),(y0,.392),(y1,.392),(y1,.27))] for x,y0,y1 in((.99*w,F0-.01,F0+.195),(X-.012,F0+.055,F0+.185))])
        c=lambda P_:[(s*x*w,z) for x,z in P_][::s]
        skin('Black',rnd_(c([(.62,.43),(1.085,.47),(1.10,.745),(.67,.745)]),.03,2),lambda u,v,d:q(u,v,d-.010),.02,us=UB+(-1.05*w,1.05*w),e=.004)
        for a,b in((.69,.84),(.86,.985)): skin('Lens',rnd_(c([(a,.50),(b,.50),(b,.72),(a,.72)]),.03,1),lambda u,v,d:q(u,v,d-.022),.012,us=UB,e=.006,back_=False)
        skin('Safety',rnd_(c([(1.005,.51),(1.062,.515),(1.07,.72),(1.005,.72)]),.012,1),lambda u,v,d:q(u,v,d-.022),.012,e=.003,back_=False)
        skin('Lens',c([(.80,.83),(.86,.83),(.955,1.18),(.915,1.18)]),lambda u,v,d:F(u,v,d-.012),.02,us=UF,e=.004,back_=False)       # day light, climbs from lamp towards the upper grille
        skin('Black',c([(.775,.80),(.885,.80),(.985,1.21),(.895,1.21)]),lambda u,v,d:F(u,v,d-.006),.02,us=UF,e=.004,back_=False)
    y=bz(0)-.038; span('Nickel',(-.22,y-.014,.47),(.22,y+.01,.565))
    # rear wall
    f=lambda z:fx(0,z)-.018
    skin('Brand',[(-f(.98),.98),(f(.98),.98),(f(1.13),1.13),(f(1.80),1.80),(f(2.30),2.30),(f(TOPZ),TOPZ),(-f(TOPZ),TOPZ),(-f(2.30),2.30),(-f(1.80),1.80),(-f(1.13),1.13)],lambda u,v,d:V((u,CB-d,v)),.04)
    # inside
    sx=.55*w; sy=F0+1.0; S=(sx,sy,1.60); fl=1.225
    span('Black',(-1.10*w,F0+.29,1.14),(1.10*w,CB-.05,fl)); ff=lambda y:fx(y,1.18)-.030; xf=[i*.2 for i in range(-5,6)]; prism('Black',[(x*w,yf(x*w)+.03) for x in xf]+[(ff(y),y) for y in(F0+.05,F0+.13,F0+.22,F0+.31)]+[(-ff(y),y) for y in(F0+.31,F0+.22,F0+.13,F0+.05)],1.142,fl-.002,'xy'); span('Black',(-.42,F0+.03,.62),(.42,CB-.06,1.14))
    loft('Black',[[V((k*(1.0*w if abs(k)<1 else fx(yy,1.6)-.035),yy-(.105 if abs(k)<.8 and yy<F0+.1 else 0),z)) for yy,z in((F0+.02,1.49),(F0+.32,1.49),(F0+.40,1.57),(F0+.37,1.69),(F0+.28,1.725),(F0+.03,1.73))] for k in(-1,-.6,.6,1)])
    box('Lens',(.14,F0+.388,1.63),(.22,.012,.07),0)
    for x in(sx,-sx): seat_(x,sy,S[2],2.10)
    st=steering('SemiBar',(sx,sy-.495,1.935),.74,.175,(sx,F0+.34,1.69))
    span('Sand',(-1.05*w,sy+.62,fl),(1.05*w,CB-.05,1.74),.02); span('Black',(-1.05*w,CB-.09,1.80),(1.05*w,CB-.045,2.62))
    # frame
    # everything between cab and rear axle stays under .915: there the front edge of the trailer passes when it pitches by 8 degrees
    for s in(-1,1): span('Black',(s*.43-.045,CB-.30,.68),(s*.43+.045,REAR-.03,.895))
    for y in(CB+.25,K-.52,REAR-.10): span('Black',(-.39,y-.05,.71),(.39,y+.05,.88))
    span('Nickel',(-.548,CB+.03,.88),(.548,K-.60,.905))                                                    # catwalk
    for i in range(5): y=CB+.10+i*(K-.70-CB-.05)/4; span('Black',(-.53,y-.012,.90),(.53,y+.012,.914))
    # fifth wheel: plate with a throat that is open to the rear
    n=[(.43*math.cos(t),K+.43*math.sin(t)*.98) for t in[math.radians(q) for q in range(75,-256,-15)]]                          # from the rear right round the front
    n=[p for p in n if p[1]<K+.36]; prism('Black',[(.20,K+.46),(.42,K+.30)]+n+[(-.42,K+.30),(-.20,K+.46),(-.075,K+.10)]+[(.075*math.cos(t),K+.075*math.sin(t)) for t in[math.radians(q) for q in(180,225,270,315,360)]]+[(.075,K+.10)],.985,COUPLING_Z-.002,'xy')
    for s in(-1,1): span('Black',(s*.24-.06,K-.16,.915),(s*.24+.06,K+.16,.987)); span('Nickel',(s*.30,K-.13,.93),(s*.475,K+.13,.965))
    span('Black',(-.475,K-.30,.885),(.475,K+.30,.930))
    # axles, guards over the twin tyres
    cyl('Black',(-.62,A,R),(.62,A,R),.065,8); cyl('Black',(-.62,-A,R),(.62,-A,R),.05,8); ball('Black',(0,A,R),.17,seg=8); cyl('Black',(0,CB-.1,.66),(0,A,R+.03),.045,6)
    for s in(-1,1):
        x0,x1=.63*w,1.146*w
        # two short pieces, open above the tyres: room for 9 cm of travel and for the pitching trailer floor
        for Q in((8,18,28,38,47),(133,141.5,150)): loft('Black',[[V((s*x,A-r*math.cos(t),R+r*math.sin(t))) for x,r in((x0,.558),(x1,.558),(x1,.572),(x0,.572))] for t in[math.radians(q) for q in Q]])
        span('Black',(s*(x0+.01),A+.484,.20),(s*(x1-.01),A+.496,.76))
        for y,z in((A-.492,.742),(A+.447,.82)): span('Black',(s*.47,y-.02,z-.02),(s*(x0+.02),y+.02,z+.02))
    # tank left (+x), boxes and air bottles right
    a,b=CB+.06,A-.62
    span('Nickel',(.56,a,.40),(1.10*w,b,.90),.09,2)
    for y in(a+.25,b-.25): span('Black',(.553,y-.025,.392),(1.108*w,y+.025,.908),.09,2)
    cyl('Black',(1.0*w,b-.12,.86),(1.0*w,b-.12,.945),.05,8)
    m=a+(b-a)*.52
    span('Graphite',(-1.10*w,a,.42),(-.56,m,.90),.02); span('Black',(-1.115*w,a+.07,.49),(-1.09*w,m-.07,.83)); box('Nickel',(-1.12*w,(a+m)/2,.74),(.014,.16,.05),0)
    for z in(.54,.78): cyl('Nickel',(-.96*w,m+.07,z),(-.96*w,b,z),.105,10)
    for y in(m+.16,b-.10): span('Black',(-.90*w,y-.02,.46),(-.46,y+.02,.88))
    # air lines, hanging behind the cab
    for x,k in((-.12,'Stop'),(0,'Safety'),(.12,'Black')): tube(k,[(x,CB-.01,1.55),(x,CB+.05,1.50),(x*1.3,CB+.055,1.18),(x*1.1,CB+.06,.895)],.017,5)
    box('Black',(0,CB+.02,1.56),(.40,.045,.09),0)
    # rear end
    span('Black',(.27-BX,REAR-.08,.60),(BX-.27,REAR-.012,.86))
    for s in(-1,1):
        for x,k in((BX-.55,'Safety'),(BX-.44,'Stop'),(BX-.33,'Stop')): span(k,(s*x-.048,REAR-.024,.65),(s*x+.048,REAR,.79))
    span('Nickel',(-.20,REAR-.016,.68),(.20,REAR-.002,.77))
    front=REAR-TRACTOR_LENGTH; W=TRACTOR_WIDTH/2
    deliver('tractor',dict(wheels={n:dict(center=r4(c),axis=[1,0,0],radius=R,width=.50 if 'Back' in n else TW) for n,c in hub.items()},
      radius=R,width=TW,track=TX,trackBack=BX,axle=A,axles=[-A,A],recolor=['Semi_3855FA'],
      kingpin=dict(point=r4((0,K,COUPLING_Z)),axis=[0,0,1],swing=round(SWING,4),range=[-90,90],note='Deckungsgleich mit kingpin im Auflieger; hier dreht das Gespann'),
      seat=dict(point=r4(S),forward=[0,-1,0],note='Oberkante Sitz unter der Hüfte'),mate=dict(point=r4((-sx,sy,S[2])),forward=[0,-1,0]),steering=st,
      door=r4((W+.60,(D0+D1)/2,0)),moving=[dict(mesh='SemiBar',point=st['pivot'],axis=st['axis'],angle=st['range'])],slots=[],
      hulls=[hull('Frame',(-.55,CB-.2,.36),(.55,REAR,.96)),hull('Bumper',(-W,front+.03,.27),(W,-A-.62,1.13)),hull('Cab',(-W,front+.03,1.13),(W,CB,3.05)),hull('Fairing',(-1.0*w,F0+1.0,3.05),(1.0*w,CB,3.27)),hull('Tanks',(-1.11*w,a,.40),(1.11*w,b,.91))]))
# ---- trailer ----
def wave(a,b,pitch,lo,hi,th=.014):
    "Trapezoid corrugation between a and b: closed outline (along, out). lo and hi are the outer faces of valley and crest."
    n=max(1,round((b-a)/pitch)); p=(b-a)/n; L=[]
    for i in range(n): s=a+i*p; L+=[(s,lo),(s+.18*p,lo),(s+.32*p,hi),(s+.86*p,hi)]
    L+=[(b,lo)]; return L+[(y,o-th) for y,o in L[::-1]]
def ribs(k,poly,a,b,plane='xy'):
    "prism without end caps, for corrugation whose ends sit in a frame"
    i,j=['xyz'.index(q) for q in plane]; o=3-i-j; s=1 if sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(poly,poly[1:]+poly[:1]))>0 else -1
    bm=bmesh.new(); Q=[]
    for h in(a,b):
        L=[]
        for p in poly: v=[0,0,0]; v[i],v[j],v[o]=p[0],p[1],h; L.append(bm.verts.new(v))
        Q.append(L)
    n=len(poly)
    for q in range(n):
        if (V(poly[q])-V(poly[(q+1)%n])).length<.03: continue                      # the two narrow edges at the ends are hidden as well
        f=bm.faces.new((Q[0][q],Q[0][(q+1)%n],Q[1][(q+1)%n],Q[1][q])); f.normal_update(); e=V(poly[(q+1)%n])-V(poly[q]); m=[0,0,0]; m[i],m[j]=s*e.y,-s*e.x
        if f.normal.dot(V(m))<0: f.normal_flip()
    addraw(k,bm)
def trailer():
    reset(); r=.46; W=TRAILER_WIDTH/2; B0=TRAILER_FRONT; B1=B0+TRAILER_LENGTH-.09; D=1.14; U=COUPLING_Z+.005; RU=3.03; T=3.17; SO=SIDE_HALF; PY=(-1.85,0,1.85); LX=W-.052; KP=TRAILER_KINGPIN
    assert B0+.3<-SO and SO<B1-.3 and SO>PY[2]+.62; AX=TRAILER_AXLES; w=W/1.2; TX=.945*w; TW=.36
    names=('TrailerLBack','TrailerRBack','TrailerLBack2','TrailerRBack2'); hub={n:((-1)**i*TX,AX[i//2],r) for i,n in enumerate(names)}
    for n,c in hub.items(): wheel(n,c,r,((0,TW/2),),True)
    out=lambda pts,s:[(s*(W+o),y) for y,o in pts]; PIT=.25; lo,hi=-.040,-.004; Z0,Z1=1.17,RU-.012; LOW=1.078                                             # LOW: lower edge of the sides, 11 cm of travel for the tyres of the tractor
    # side walls that open
    for s,n in((1,'TrailerSideL'),(-1,'TrailerSideR')):
        group(n); ribs('Brand',out(wave(-SO+.045,SO-.045,PIT,lo,hi),s),Z0-.01,Z1-.05,'xy')
        for a,b in((LOW+.003,Z0),(Z1-.06,Z1)): span('Brand',(s*(W-.048),-SO+.006,a),(s*(W-.002),SO-.006,b))
        for q in(-1,1): span('Brand',(s*(W-.050),q*(SO-.006),LOW+.011),(s*(W-.003),q*(SO-.05),Z1-.004))
    group('Trailer')
    for s in(-1,1):
        span('Brand',(s*(W-.115),B0+.15,RU),(s*(W-.0065),B1-.15,T))                                        # top rail, ends in the corner castings
        span('Brand',(s*(W-.112),-SO-.01,2.998),(s*(W-.058),SO+.01,RU+.015))                               # stop behind the upper edge of the side wall
        for y0,y1,o in((B0,-SO,1),(SO,B1,-1)):                                                            # fixed end bays
            post=(y0,y0+.13) if o>0 else (y1-.13,y1); inn=(-SO-.05,-SO) if o>0 else (SO,SO+.05)
            span('Brand',(s*(W-.13),post[0]+.006,U+.01),(s*(W-.008),post[1],RU+.02)); span('Nickel',(s*(W-.10),inn[0],LOW),(s*(W-.016),inn[1],RU+.01)); span('Nickel',(s*(W-.096),-o*(SO+.01),D),(s*(W-.058),-o*(SO-.03),2.999))   # and behind its ends
            a,b=(post[1],inn[0]) if o>0 else (inn[1],post[0]); ribs('Brand',out(wave(a-.004,b+.004,PIT,lo-.007,hi-.007),s),Z0-.01,RU+.01,'xy'); span('Brand',(s*(W-.09),a-(.01 if o>0 else 0),LOW),(s*(W-.0075),b+(0 if o>0 else .01),Z0))   # crests stay inside of rail and sill
        for y in(B0,B1-.17):
            for z,zt in((U-.003,Z0+.004),(RU,T+.012)):                                                     # corner castings, as high as sill and rail
                span('Brand',(s*(W-.17),y,z),(s*(W-.006),y+.17,zt)); z=(z+zt)/2-.058
                hole=[V((s*(W-.001),y+.085+.042*math.cos(t),z+.058+.026*math.sin(t))) for t in[2*math.pi*i/8 for i in range(8)]]; loft('Black',[hole,[p-V((s*.01,0,0)) for p in hole]])
                yy=y-.0052 if y<0 else y+.1752; hole=[V((s*(W-.085)+.042*math.cos(t),yy,z+.058+.026*math.sin(t))) for t in[2*math.pi*i/8 for i in range(8)]]; loft('Black',[hole,[p+V((0,.01 if y<0 else -.01,0)) for p in hole]])
        for i in range(4):                                                                                # warning marks at the front corners
            a=B0+.20+i*.11; loft('Safety',[[V((s*x,yy,z)) for yy,z in((a,RU+.03),(a+.05,RU+.03),(a+.09,T-.03),(a+.04,T-.03))] for x in(W-.02,W-.001)])
            a=W-.24-i*.11; loft('Safety',[[V((s*x,yy,z)) for x,z in((a,RU+.03),(a+.05,RU+.03),(a+.01,T-.03),(a-.04,T-.03))] for yy in(B0+.02,B0-.0015)])
    for y in(B0+.004,B1-.104): span('Brand',(-W+.16,y,RU),(W-.16,y+.10,T-.002))
    # roof: cross corrugation, slightly below the rails
    n=17; p=(B1-B0-.20)/n; L=[]
    for i in range(n): a=B0+.10+i*p; L+=[(a,T-.045),(a+.3*p,T-.045),(a+.42*p,T-.020),(a+.88*p,T-.020)]
    L+=[(B1-.10,T-.045)]; ribs('Brand',L+[(y,T-.062) for y in(B1-.10,B0+.10)],-W+.11,W-.11,'yz')
    for y in[-SO+.02+i*(2*SO-.04)/6 for i in range(7)]: span('Nickel',(-W+.112,y-.03,T-.105),(W-.112,y+.03,T-.060))
    # floor
    # floor: thin over the tractor, so its tyres stay free at 8 degrees of pitch and any bend; full height behind
    span('Black',(-1.095*w,B0+.03,1.126),(1.095*w,KP+1.51,1.1335)); span('Black',(-1.095*w,KP+1.50,U),(1.095*w,B1-.03,1.1335))
    for i in range(8): span('Sand',(-1.040+i*.2613,B0+.10,1.1325),(-1.040+i*.2613+.2513,B1-.10,D))
    for s in(-1,1): span('Nickel',(s*(LX-.096),-SO-.04,LOW+.002),(s*LX,SO+.04,D+.004))
    for y in PY:
        for sx in(-1,1):
            for sy in(-1,1): span('Safety',(sx*.425,y+sy*.40,D-.002),(sx*.465,y+sy*.665,D+.0075)); span('Safety',(sx*.20,y+sy*.625,D-.002),(sx*.425,y+sy*.665,D+.0075))   # beside the pallets, which stand on the floor
    # front wall, lined inside
    ribs('Brand',[(x,B0-o) for x,o in wave(-W+.12,W-.12,PIT,-.045,-.012)],U+.10,RU+.01,'xy'); span('Brand',(-W+.12,B0+.004,1.085),(W-.12,B0+.07,Z0))
    span('Sand',(-W+.10,B0+.085,D-.01),(W-.10,B0+.105,RU-.01))
    for z in(1.55,2.05,2.55): span('Nickel',(-W+.12,B0+.10,z-.035),(W-.12,B0+.118,z+.035))
    for s in(-1,1):                                                                                       # lining of the end bays
        for a,b in((B0+.10,-SO-.045),(SO+.045,B1-.10)): span('Sand',(s*(W-.082),a,D-.006),(s*(W-.098),b,RU-.01))
    span('Sand',(-W+.10,B1-.105,D-.01),(W-.10,B1-.085,RU-.01))
    # rear: two doors, four bars
    span('Brand',(-W+.12,B1-.10,U+.01),(W-.12,B1-.006,1.162)); span('Black',(-W+.126,B1-.08,1.15),(W-.126,B1-.056,RU+.01))
    for s in(-1,1):
        x0,x1=.012,W-.145
        ribs('Brand',[(s*x,B1+o) for x,o in wave(x0+.07,x1-.07,.23,-.046,-.018,.02)],1.25,RU-.075,'xy')
        for a,b in((x0,x0+.08),(x1-.08,x1)): span('Brand',(s*a,B1-.055,1.185),(s*b,B1-.014,RU-.012))
        for a,b in((1.185,1.262),(RU-.085,RU-.012)): span('Brand',(s*(x0+.075),B1-.055,a),(s*(x1-.075),B1-.0145,b))
        for z in(1.38,1.88,2.38,2.86): span('Nickel',(s*(x1-.06),B1-.02,z-.045),(s*(W-.05),B1+.006,z+.045))
        for x in(.20,.78):
            cyl('Nickel',(s*x,B1+.022,1.10),(s*x,B1+.022,T-.05),.019,6)
            for z in(1.135,T-.095): span('Nickel',(s*x-.05,B1-.01,z-.035),(s*x+.05,B1+.040,z+.035))
            for z in(1.62,2.55): span('Black',(s*x-.04,B1-.02,z-.03),(s*x+.04,B1+.043,z+.03))
            z=1.98 if x<.5 else 1.90; span('Nickel',(s*x-.012,B1+.030,z-.018),(s*x+s*(.33 if x<.5 else -.26),B1+.048,z+.018)); span('Black',(s*x+s*(.18 if x<.5 else -.14)-.04,B1-.02,z-.05),(s*x+s*(.18 if x<.5 else -.14)+.04,B1+.032,z+.05))
    # frame: flat neck over the tractor, deep beams behind it
    yk=KP+1.58
    for s in(-1,1):
        prism('Black',[(yk,U+.01),(yk,.97),(yk+.35,.70),(B1-.05,.70),(B1-.05,U+.01)],s*.41-.05,s*.41+.05,'yz')
        for y in[yk+.5+i*(B1-yk-.9)/7 for i in range(8)]: span('Black',(s*.45,y-.03,.93 if y<AX[0]-.6 else 1.0),(s*1.06*w,y+.03,U+.01))
    for y in(yk+.45,.2,1.4,B1-.15): span('Black',(-.37,y-.05,.74),(.37,y+.05,.92))
    span('Black',(-.40,.45,.52),(.40,1.05,.71)); cyl('Nickel',(-.38,-.62,.62),(.38,-.62,.62),.13,10); cyl('Nickel',(-.38,-.28,.62),(.38,-.28,.62),.13,10)           # box and air tanks between the beams
    cyl('Black',(0,KP,1.078),(0,KP,1.128),.22,16); cyl('Nickel',(0,KP,.965),(0,KP,1.08),.036,8); cyl('Nickel',(0,KP,.950),(0,KP,.970),.050,8)                              # kingpin
    # landing gear, wound up
    y=yk+.10
    for s in(-1,1):
        span('Black',(s*.70-.07,y-.06,.52),(s*.70+.07,y+.08,U+.01)); span('Nickel',(s*.70-.05,y-.04,.32),(s*.70+.05,y+.06,.54)); span('Black',(s*.70-.12,y-.09,.285),(s*.70+.12,y+.11,.325))
        prism('Black',[(y+.07,.60),(y+.07,.67),(yk+.472,.935),(yk+.528,.935)],s*.70-.03,s*.70+.03,'yz')   # brace, ends under the cross member
    cyl('Nickel',(-.64,y+.01,.80),(.64,y+.01,.80),.022,6); tube('Nickel',[(.76,y+.01,.80),(1.05,y+.01,.80),(1.05,y+.01,.62),(1.10,y+.01,.62)],.014,5)
    # side guards
    g0,g1=yk+.40,AX[0]-r-.14
    for s in(-1,1):
        for z in(.50,.76): span('Nickel',(s*1.100*w,g0,z-.055),(s*1.130*w,g1,z+.055))
        for y in(g0+.14,(g0+g1)/2,g1-.14): span('Black',(s*1.05*w,y-.035,.44),(s*1.101*w,y+.035,U+.02)); span('Safety',(s*1.128*w,y-.05,.735),(s*1.140*w,y+.05,.785))
    # axles and guards
    for y in AX:
        cyl('Black',(-.76,y,r),(.76,y,r),.06,8)
        for s in(-1,1):
            loft('Black',[[V((s*x,y-q*math.cos(t),r+q*math.sin(t))) for x,q in((.75*w,.523),(1.14*w,.523),(1.14*w,.537),(.75*w,.537))] for t in[math.radians(q) for q in(40,52.5,65,77.5,90,102.5,115,127.5,140)]])
            span('Black',(s*.36,y-.40,.50),(s*.44,y+.10,.72)); span('Black',(s*.44,y-.02,1.000),(s*.80,y+.02,1.03))
    yy=AX[1]+r+.09
    for s in(-1,1): span('Black',(s*.77,yy,.20),(s*1.12*w,yy+.015,U+.01))
    # tail: beam, lamps, bumper
    span('Black',(-1.10*w,B1-.13,.80),(1.10*w,B1-.02,U+.02))
    for s in(-1,1):
        for x,k in((1.0*w,'Safety'),(.85*w,'Stop'),(.70*w,'Stop')): span('Black',(s*x-.072,B1-.03,.845),(s*x+.072,B1+.010,.995)); span(k,(s*x-.055,B1+.0,.862),(s*x+.055,B1+.024,.978))
        span('Black',(s*.50,B1-.10,.42),(s*.60,B1+.02,.82))
    span('Black',(-1.10*w,B1+.0,.40),(1.10*w,B1+.085,.53))
    for i in range(6): x=-.92+i*.368; loft('Stop',[[V((x+a,yy,z)) for a,z in((-.10,.415),(.06,.415),(.10,.515),(-.06,.515))] for yy in(B1+.08,B1+.09)])
    span('Nickel',(-.22,B1-.03,.86),(.22,B1-.012,.97))
    # pallets and places: heights as on OP_TruckBig
    H=.43; Z=round(D+.145+.003,4); sl_=[]; pr=[]; pal=[]
    for p,cy in enumerate(PY,1):
        group(f'TrailerPallet{p}'); pallet((0,cy,D+.0005),'WoodA','WoodB','WoodC',0,True); n0=len(pr)+1
        for l in range(3):
            for dy in(-.30,.30):
                for x in(-.207,.207): pr.append(dict(point=r4((x,cy+dy,Z+l*H)),yaw=90,pallet=p,layer=l+1,slots=[len(sl_)+1,len(sl_)+2])); sl_+=[[x,cy+dy+q,Z+l*H] for q in(-.15,.15)]
        pal.append(dict(group=f'TrailerPallet{p}',center=r4((0,cy,D)),size=[.8,1.2,.145],pairs=[n0,len(pr)]))
    side=[dict(mesh=f'TrailerSide{c}_3855FA',point=r4((s*W,0,RU-.010)),axis=[0,1,0],angle=[0,-s*95],slide=[0,0,round(T-1.062+.02,3)],note='angle in Grad um axis (Rechte-Hand-Regel): Wand klappt nach außen hoch. Alternativ ausblenden oder um slide anheben.') for s,c in((1,'L'),(-1,'R'))]
    deliver('trailer',dict(wheels={n:dict(center=r4(c),axis=[1,0,0],radius=r,width=TW) for n,c in hub.items()},radius=r,width=TW,track=TX,axle=round((AX[1]-AX[0])/2,4),axles=list(AX),
      recolor=['Trailer_3855FA','TrailerSideL_3855FA','TrailerSideR_3855FA'],kingpin=dict(point=r4((0,KP,COUPLING_Z)),axis=[0,0,1],swing=round(SWING,4)),moving=side,
      slots=[dict(point=r4(p),yaw=90) for p in sl_],pairs=pr,pallets=pal,palletsNote='center ist die Unterseite (Ladeboden 1,14 m), wie in manifest-truckbig.json',goodsWidth=.29,layer=H,
      layerNote='Rohstuhl und lackierter Stuhl: Lagen auf 0,475 m setzen, Oberkante dann 2,71 m',
      lift=dict(side=1.15,roof=2.97,opening=[-SO,SO],note='Nur mit geöffneter Seitenwand. Ein Stapler darf seitlich bis |x| = side + 0,03 heran. Ware unter roof halten.'),rear=r4((0,B1+.9,0)),
      hulls=[hull('Frame',(-.60,yk,.32),(.60,B1,1.04)),hull('Deck',(-LX,B0,1.045),(LX,B1,1.14)),hull('Head',(-W,B0,1.14),(W,B0+.12,RU)),hull('Tail',(-W,B1-.11,1.14),(W,B1+.04,RU)),hull('Roof',(-W,B0,RU),(W,B1,T+.01)),hull('SideL',(W-.05,-SO,1.14),(W,SO,RU)),hull('SideR',(-W,-SO,1.14),(-W+.05,SO,RU))],hullsNote='SideL und SideR nur bei geschlossener Wand'))
if __name__=='__main__':
    for f in(tractor,trailer):
        f()
        print('  '.join(f'{k[1]}:{n}' for k,n in sorted(tally.items(),key=lambda t:-t[1])[:22])); tally.clear()

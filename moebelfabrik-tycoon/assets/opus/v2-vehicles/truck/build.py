"""Truck: bonneted 6x4 flatbed. Front -Y, driver side L = +X, origin on the ground midway between front and first rear axle.  bash run.sh build.py"""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
ME=Path(__file__).resolve().parent; sys.path.insert(0,str(ME))
from common import *
from pallet import pallet
COL.update(WoodA='e8bf8c',WoodB='f0cfa0',WoodC='c8905b')
SIDES=(False,True); r4=lambda c:[round(float(x),4) for x in c]
A,A2=2.30,3.35; R,TX=.48,.88; FW,DW,DO=.26,.235,.1475      # half wheelbase, second rear axle; radius, half track; front width, twin tyre width and offset
CF,CB=-1.60,-.36; B0,B1,D=-.08,4.40,1.16; HW=1.15           # cab front and rear, bed start, end, surface, half width
CY=round((B0+B1)/2,2); T=D+.145
def bx(n,lo,hi): return dict(name=n,center=r4([(a+b)/2 for a,b in zip(lo,hi)]),size=r4([b-a for a,b in zip(lo,hi)]),yaw=0)
def span(k,lo,hi,r=0,seg=1): box(k,[(a+b)/2 for a,b in zip(lo,hi)],[b-a for a,b in zip(lo,hi)],r if r>.006 else 0,seg)
def tyre(o,x0,W,lugs=(),gap=0,seg=20,N=8):
    "lugs: shoulders with tread blocks; gap: side that faces the twin tyre and is left open"
    h=W/2; b=R-.012 if lugs else R; ri=R*.60; half=[(ri,h-.016),(ri,h),(b-.035,h),(b,h*.72)]; prof=[(r,x0-x) for r,x in half]+[(r,x0+x) for r,x in half[::-1]]
    if gap: prof=prof[2:] if gap<0 else prof[:-2]
    ringed('Rubber',prof,o,seg)
    for side in lugs:
        for i in range(N):        # tread blocks over the shoulder, open underneath
            a=2*math.pi*(i+(.5 if side>0 else 0))/N; w=math.pi/N*.62; bm=bmesh.new()
            q=lambda x,r,t:bm.verts.new(o+V((x0+side*x,r*math.sin(t),r*math.cos(t))))
            S=[(.006,b-.012,b+.012),(h*.70,b-.012,b+.012),(h*.99,b-.045,b-.020)]
            lo=[[q(x,r0,a+d) for d in(-w,w)] for x,r0,_ in S]; up=[[q(x,r1,a+d*.84) for d in(-w,w)] for x,_,r1 in S]
            for j in(0,1):
                bm.faces.new((up[j][0],up[j][1],up[j+1][1],up[j+1][0]))
                for e in(0,1): bm.faces.new((lo[j][e],lo[j+1][e],up[j+1][e],up[j][e]))
            for j in(0,2): bm.faces.new((lo[j][0],lo[j][1],up[j][1],up[j][0]))
            addopen('Rubber',bm,o+V((x0+side*.03,(b-.09)*math.sin(a),(b-.09)*math.cos(a))))
def wheel6(name,c,dual):
    "Every mesh is symmetric about the hub, because the game centres a mesh by its box."
    group(name,c); o=V(c); s=1 if c[0]>0 else -1; ri=R*.60; seg=20; H=DO+DW/2 if dual else FW/2; dep=.15 if dual else .045; x=H-dep
    if dual:
        tyre(o,s*DO,DW,(s,),-s); tyre(o,-s*DO,DW,(),s)
        ringed('Rubber',[(R-.036,-.046),(R-.036,.046)],o,seg)
    else: tyre(o,0,FW,(s,))
    ringed('Nickel',[(ri+.004,s*(H-.022)),(ri+.006,s*(H-.006)),(ri-.022,s*(H-.006)),(ri-.040,s*x)],o,seg)
    ringed('Nickel',[(ri+.002,-s*(H-.006)),(ri-.03,-s*(H-.006))],o,seg); disc('Rubber',o,-s*(H-.03),ri+.004,seg,-s)
    disc('Nickel',o,s*x,ri-.036,seg,s)
    for i in range(8):            # hand holes
        t=2*math.pi*(i+.5)/8; disc('Rubber',o+V((0,.192*math.sin(t),.192*math.cos(t))),s*(x+.004),.030,6,s)
    k='Rubber' if dual else 'Nickel'
    lathe(k,[(.092,x),(.088,x+(.095 if dual else .025)),(.060,x+(.115 if dual else .038))],o,(s,0,0),8)
def mirror(x0,x1,y,z,h):
    xm=(x0+x1)/2
    for s in(-1,1): tube('Nickel',[(fx(0,z+s*(h/2-.02))-.020,y+.025,z+s*(h/2-.02)),(xm,y+.01,z+s*(h/2-.02)),(xm,y,z+s*(h/2-.06))],.013,6)
    loft('Black',[[V((xm+(px-xm)*k,yy,z+(pz-z)*k)) for px,pz in rnd_([(x0,z-h/2),(x1,z-h/2),(x1,z+h/2),(x0,z+h/2)],.03,2)] for yy,k in((y-.045,.70),(y-.02,.97),(y+.03,1))])
    skin('Nickel',rnd_([(x0+.012,z-h/2+.012),(x1-.012,z-h/2+.012),(x1-.012,z+h/2-.012),(x0+.012,z+h/2-.012)],.02,1),lambda u,v,d:V((u,y+.037-d,v)),.006,e=0)
def bench(w,y0,y1,z,top_,x):
    loft('Sand',[[V((xx,y,zz)) for y,zz in((y0,z-.16),(y0,z-.03),(y0+.03,z-.004),(y0+.12,z),(y1+.10,z),(y1+.10,z-.16))] for xx in(-w,w)],b_=.012)
    loft('Sand',[[V((xx,y,zz)) for y,zz in((y1,z-.05),(y1+.045,top_-.03),(y1+.065,top_),(y1+.135,top_),(y1+.142,top_-.03),(y1+.125,z-.05))] for xx in(-w,w)],b_=.012)
    span('Black',(-w+.04,y0+.05,1.05),(w-.04,y1+.08,z-.15))
    for q in(x,-x): box('Black',(q,y1+.098,top_+.115),(.26,.055,.15),.016); box('Black',(q,y1+.10,top_+.02),(.06,.02,.08),0)
def steering(g,c,tilt,r,base):
    n=V((0,math.cos(tilt),math.sin(tilt))); c=V(c); cyl('Black',c-n*.035,V(base),.022,8)
    g0=state['g']; group(g); q=frame(n)
    tube('Black',[c+q@V((r*math.cos(t),r*math.sin(t),0)) for t in[2*math.pi*i/16 for i in range(16)]],.0145,5,closed=True)
    lathe('Black',[(0,-.03),(.045,-.03),(.05,0),(.036,.014),(0,.014)],c,n,8)
    up=q.inverted()@V((0,0,1)); a0=math.atan2(up.y,up.x)
    for a in(math.pi/2,-math.pi/2,math.pi): t=a0+a; tube('Black',[c-n*.008,c+q@V((r*math.cos(t),r*math.sin(t),0))],.012,4)
    group(g0); return dict(pivot=r4(c),axis=[round(x,5) for x in n],radius=r,range=[-110,110],note='Achse zeigt zum Fahrer')
def roof(fx,rows,cols,bow,th,lip):
    "Closed shell with a flat lip. The inner side is scaled inwards, so tight corners cannot fold."
    G=[];H=[]; yc=(rows[0][0]+rows[-1][0])/2; L=(rows[-1][0]-rows[0][0])/2
    for j,(y,z,b,*q) in enumerate(rows):
        end=j in(0,len(rows)-1); g=[];h=[]
        for i,(f,dr) in enumerate(cols):
            dr*=q[0] if q else 1; low=end or i==len(cols)-1; f=cols[-1][0] if end and i==len(cols)-2 else f; zz=lip if low else max(z-dr,lip+.02); x=f*fx(y,zz); yy=y+b*bow*f**3
            g.append((x,yy,zz)); h.append((x*(1-th/1.075),yc+(yy-yc)*(1-(th+.015)/L),zz if low else zz-min(th,(zz-lip)*.6)))
        for Q,q in((G,g),(H,h)): Q.append([V((-x,y,z)) for x,y,z in q[:0:-1]]+[V(p) for p in q])
    bm=bmesh.new(); G,H=[[[bm.verts.new(p) for p in r] for r in Q] for Q in(G,H)]; n=len(G[0])
    for Q,s in((G,1),(H,-1)):
        for A_,B_ in zip(Q,Q[1:]):
            for j in range(n-1): bm.faces.new((A_[j],A_[j+1],B_[j+1],B_[j])[::s])
    for p,q in((G[0],H[0]),(G[-1],H[-1]),([r[0] for r in G],[r[0] for r in H]),([r[-1] for r in G],[r[-1] for r in H])):
        for j in range(len(p)-1): bm.faces.new((p[j],p[j+1],q[j+1],q[j]))
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6); put('Brand',bm)

# ---------------------------------------------------------------- front end
HF,HR=-2.96,CF+.03                                          # hood front, rear
hw=lambda y: lerp([(HF,.525),(HR,.735)],y)                   # half width
ht=lambda y: lerp([(HF,1.645),(-2.45,1.735),(HR,1.815)],y)   # crown height
zb=lambda y: lerp([(-2.70,1.08),(-2.45,1.13),(-2.15,1.13),(-2.0,1.08)],y)      # lower edge, stays above the wheel arch
def hood():
    ring=lambda y,k=0:[V((s*x,y,z)) for s,x,z in [(-1,hw(y)-k,zb(y)),(-1,hw(y)-k,ht(y)-.20),(-1,hw(y)-.035-k,ht(y)-.085),(-1,hw(y)-.13-k,ht(y)-.025),(-1,.20,ht(y)-k),(1,.20,ht(y)-k),(1,hw(y)-.13-k,ht(y)-.025),(1,hw(y)-.035-k,ht(y)-.085),(1,hw(y)-k,ht(y)-.20),(1,hw(y)-k,zb(y))]]
    loft('Brand',[ring(y) for y in(HF,-2.70,-2.45,-2.15,-2.0,HR)])
    span('Black',(-.47,HF+.02,.58),(.47,CF+.045,1.09))         # engine block between the wheels
    loft('Nickel',[[V((x,y,ht(y)+z)) for x,z in((-.014,-.02),(.014,-.02),(.010,.012),(-.010,.012))] for y in(HF-.010,-2.45,CF-.032)])
    for m in SIDES:
        with at(mirror=m):
            P=lambda y,z,d:V((hw(y)-d,y,z))
            skin('Sand',[(HF+.09,1.355),(CF-.005,1.355),(CF-.005,1.415),(HF+.09,1.415)],lambda u,v,d:P(u,v,d-.008),.014,e=.003)
            for i in range(5): y=-2.44+i*.105; skin('Black',[(y,1.435),(y+.058,1.435),(y+.058,1.522),(y,1.522)],lambda u,v,d:P(u,v,d-.008),.014,e=0)
            fender()
            # air cleaner in front of the cab corner
            cyl('Nickel',(.90,-1.755,1.04),(.90,-1.755,1.60),.105,12); lathe('Black',[(.116,0),(.116,.075),(.075,.10)],(.90,-1.755,1.595),(0,0,1),12)
            cyl('Black',(.90,-1.755,1.52),(.66,-1.755,1.52),.045,6)
    # radiator shell, upright
    sh=lambda w,z0,z1,r:rnd_([(-w,z0),(w,z0),(w,z1),(-w,z1)],r,3)
    prism('Nickel',sh(.555,.74,1.685,.07),-3.025,HF+.015,'xz',.014,1)
    prism('Black',sh(.485,.81,1.615,.045),-3.031,-3.00,'xz')
    for i in range(9): z=.875+i*.0845; span('Nickel',(-.470,-3.044,z-.014),(.470,-3.020,z+.014))
    # bumper
    loft('Nickel',[[V((x,-2.95+.06*(abs(x)/1.12)**4+dy,z)) for dy,z in((.10,.40),(-.075,.40),(-.105,.44),(-.105,.68),(-.075,.72),(.10,.72))] for x in(-1.12,-.98,-.55,.55,.98,1.12)])
    for m in SIDES:
        with at(mirror=m):
            span('Black',(.36,-2.96,.52),(.45,-1.5,.705)); box('Black',(.33,-3.055,.56),(.10,.02,.07),0)
def fender():
    cy,cz,ar=-A,R+.045,.575; t0,t1=math.asin((.700-cz)/ar),math.pi-math.asin((.52-cz)/ar)      # arch centre above the hub: room for 10 cm travel
    a=[(cy-ar*math.cos(t),cz+ar*math.sin(t)) for t in[t0+(t1-t0)*i/11 for i in range(12)]]
    prism('Brand',a+[(-1.645,.52),(-1.645,.93),(-1.72,1.075),(-1.90,1.170),(-2.16,1.205),(-2.55,1.205),(-2.80,1.175),(-2.92,1.10),(-2.955,1.00),(-2.955,.700)],.505,1.105,'yz',.028,1)
    # dark lip and liner
    loft('Black',[[V((x,cy+(y-cy)*k,cz+(z-cz)*k)) for x,k in((.52,.985),(1.113,.985),(1.113,1.045),(.52,1.004))] for y,z in a[::-1]])
    x=.835; y=-2.955
    skin('Nickel',rnd_([(x-.155,.80),(x+.155,.80),(x+.155,1.085),(x-.155,1.085)],.05,3),lambda u,v,d:V((u,y-.018+d,v)),.03,e=.006)
    lathe('Black',[(.122,0),(.122,.008)],(x,y-.016,.943),(0,-1,0),12); lathe('Lens',[(.106,0),(.080,.022),(0,.030)],(x,y-.022,.943),(0,-1,0),12)
    span('Safety',(1.035,-2.965,.83),(1.075,-2.945,1.03))
# ---------------------------------------------------------------- cab
tab=[(1.0,1.110),(1.8,1.110),(2.1,1.100),(2.5,1.055)]      # wide enough for both figures at seat x .51
fx=lambda y,z: lerp(tab,z)
S=(.51,-.72,1.50)
def cab():
    P=lambda y,z,d:V((fx(y,z)-d,y,z)); VS=(1.8,2.1); TP=2.47
    ap=lambda z,o=0: CF+.26*max(z-1.82,0)+o
    door=[(-1.49,1.03),(-.575,1.03),(-.575,TP),(ap(TP,.085),TP),(-1.49,1.88)]
    dh=rnd_([(-1.415,1.84),(-.650,1.84),(-.650,2.395),(-1.300,2.395),(-1.415,1.98)],.05)
    for m in SIDES:
        with at(mirror=m):
            skin('Brand',door,P,.042,[dh],vs=VS); pane(dh,P,depth=.006,vs=(2.1,))
            skin('Brand',[(CF,.98),(-1.504,.98),(-1.504,1.88),(ap(TP,.071),TP),(ap(TP),TP),(CF,1.82)],P,.045,vs=VS)
            skin('Brand',[(-.561,.98),(CB,.98),(CB,TP),(-.561,TP)],P,.045,vs=VS)
            for a,b in((-1.497,ap(TP,.078)),(-.568,-.568)):      # door gaps, closed from sill to roof on both sides
                c=[(a,1.0),(a,1.88),(b,TP-.005)]; skin('Black',[(y-.02,z) for y,z in c]+[(y+.02,z) for y,z in c[::-1]],lambda y,z,d:P(y,z,d+.018),.012,vs=VS,e=0)
            skin('Black',[(CF+.01,.955),(CB-.01,.955),(CB-.01,1.045),(CF+.01,1.045)],lambda y,z,d:P(y,z,d+.02),.006,e=0,back_=False)
            for a,b in((CF+.008,-1.512),(-1.482,-.583),(-.553,CB-.008)): skin('Sand',[(a,1.355),(b,1.355),(b,1.415),(a,1.415)],lambda u,v,d:P(u,v,d-.008),.014,e=.003)
            box('Black',(1.120,-.70,1.70),(.026,.17,.034),0)
            tube('Nickel',[(1.095,-.47,1.25),(1.150,-.47,1.28),(1.150,-.47,2.02),(1.095,-.47,2.05)],.014,6)      # grab handle
            mirror(1.140,1.293,-1.47,2.08,.46)
            # steps
            for z,x1 in((.42,1.115),(.70,1.10)):
                span('Nickel',(.60,-1.60,z-.02),(x1,-1.12,z+.02)); 
                span('Black',(x1-.20,-1.56,z+.012),(x1-.03,-1.16,z+.026))
            for y in(-1.61,-1.12): span('Black',(.58,y-.012,.38),(1.08,y+.012,.98))
            span('Black',(.58,-1.60,.38),(.60,-1.12,.98))
    cols=((0,0),(.5,.004),(.80,.018),(.92,.040),(1.0,.09),(1.014,.170))
    roof(fx,[(-1.512,2.44,1),(-1.503,2.525,1,.5),(-1.36,2.605,.7),(-1.10,2.645,0),(-.70,2.650,0),(-.40,2.612,0),(-.345,2.545,0,.6),(-.337,2.44,0)],cols,.05,.03,2.44)
    # split windscreen
    d_=V((0,.170,.655)); sl=d_.normalized(); nr=V((0,-sl.z,sl.y)); base=V((0,CF-.045,1.82)); Lw=d_.length
    W_=lambda u,v,d: base+V((u,.045*(u/1.05)**2,0))+sl*v-nr*d
    xs=lambda v:fx(0,1.82+v*sl.z)-.004; US=(-.75,-.40,.40,.75)
    hole=lambda s:rnd_([(s*.035,.055),(s*1.008,.055),(s*.968,Lw-.085),(s*.035,Lw-.085)][::s],.045); wh=[hole(-1),hole(1)]
    skin('Brand',[(-xs(0),0),(xs(0),0),(xs(Lw*.45),Lw*.45),(xs(Lw),Lw),(-xs(Lw),Lw),(-xs(Lw*.45),Lw*.45)],W_,.04,wh,us=US)
    for h in wh: pane(h,W_,us=US)
    for s in(-1,1): tube('Black',[W_(s*.12,.062,-.014),W_(s*.62,.20,-.020)],.010,4)
    loft('Black',[[W_(u,v,d) for v,d in((Lw-.028,-.004),(Lw-.085,-.150),(Lw-.068,-.156),(Lw-.004,-.004))] for u in(-1.0,-.55,0,.55,1.0)])
    for x in(-.62,-.31,0,.31,.62): box('Safety',(x,-1.345,2.622-.012*(abs(x)>.4)),(.10,.075,.045),.010)
    # firewall and back
    F=lambda u,v,d:V((u,CF+.010+d,v)); e=lambda z:fx(0,z)-.030
    skin('Brand',[(-e(1),.98),(e(1),.98),(e(1.8),1.822),(-e(1.8),1.822)],F,.04)
    loft('Black',[[V((x,y,z)) for y,z in((CF-.057,1.795),(CF-.057,1.830),(CF-.025+.045*(x/1.05)**2,1.848),(CF-.025+.045*(x/1.05)**2,1.795))] for x in(-1.075,-.75,-.4,0,.4,.75,1.075)])
    Bk=lambda u,v,d:V((u,CB-.010-d,v))
    skin('Brand',[(-e(1),.98),(e(1),.98),(e(1.8),1.80),(e(2.1),2.10),(e(TP),TP),(-e(TP),TP),(-e(2.1),2.10),(-e(1.8),1.80)],Bk,.035,[rh:=rnd_([(-.62,1.95),(.62,1.95),(.62,2.33),(-.62,2.33)],.05)]); pane(rh,Bk)
    # inside
    span('Black',(-1.071,CF+.02,.96),(1.071,CB-.02,1.055))
    loft('Black',[[V((x,y,z)) for y,z in((CF+.03,1.42),(-1.40,1.42),(-1.345,1.50),(-1.37,1.70),(-1.44,1.765),(CF+.03,1.775))] for x in(-1.060,1.060)],b_=.012)
    box('Lens',(0,-1.352,1.60),(.22,.012,.07),0)
    bench(1.045,S[1]-.28,S[1]+.165,S[2],1.97,S[0]); return steering('TruckBar',(S[0],S[1]-.495,S[2]+.335),.74,.17,(S[0],-1.375,1.60))
# ---------------------------------------------------------------- frame and running gear
def frame_():
    for m in SIDES:
        with at(mirror=m):
            span('Black',(.355,-1.52,.70),(.445,B1-.06,.93)); span('Graphite',(.345,B0+.02,.93),(.455,B1-.05,1.095))
            # polished round tank with straps, below cab and bed front
            lathe('Nickel',[(.225,0),(.275,.045),(.275,1.115),(.225,1.16)],(.815,-1.08,.665),(0,1,0),16)
            for y in(-.86,-.18): lathe('Black',[(.282,0),(.282,.05)],(.815,y-.025,.665),(0,1,0),16)
            cyl('Black',(.90,-.52,.90),(.90,-.52,.965),.045,10); 
            for y in(-.86,-.18): span('Black',(.44,y-.03,.40),(.60,y+.03,.90))
            # exhaust stack with heat shield and slanted tip
            x,y=.93,-.215
            tube('Nickel',[(.39,y,.88),(.39,y,1.035),(x,y,1.035),(x,y,1.60)],.050,10,bend=.11,n=4); cyl('Nickel',(x,y,1.42),(x,y,2.16),.086,10)
            for z in(1.405,2.145): lathe('Black',[(.100,0),(.100,.034)],(x,y,z),(0,0,1),10)
            tp=lambda r,z,k,g=0:[V((x+r*math.cos(t),y+r*math.sin(t)+k,z-r*math.sin(t)*g)) for t in[2*math.pi*i/10 for i in range(10)]]
            loft('Nickel',[tp(.050,2.0,0),tp(.050,2.70,0),tp(.050,2.77,.012,.3),tp(.053,2.845,.045,.9)]); loft('Black',[tp(.040,2.83,.045,.9),tp(.040,2.852,.045,.9)])
            box('Black',(.93,-.115,1.95),(.05,.14,.03),0)
            # mud flap with bracket behind the tandem
            span('Black',(.44,3.915,.965),(1.13,3.965,1.005)); span('Black',(.615,3.930,.17),(1.135,3.948,.97)); span('Nickel',(.625,3.946,.19),(1.125,3.955,.245))
            for z in(.52,): span('Safety',(1.02,3.946,z),(1.10,3.954,z+.20))
            # bogie
            loft('Black',[[V((x,y,z)) for y,z in((A-.05,.42),(A+.05,.42),(2.90,.66),(3.30,.42),(3.40,.42),(2.95,.80),(2.70,.80))] for x in(.46,.53)])
    for y in(-1.0,.5,1.55,2.825,3.9): span('Black',(-.37,y-.04,.73),(.37,y+.04,.90))
    cyl('Black',(-.56,-A,R),(.56,-A,R),.05,8)
    for y in(A,A2): cyl('Black',(-.62,y,R),(.62,y,R),.075,10); ball('Black',(0,y,R),.17,seg=8)
    cyl('Black',(0,-1.2,.70),(0,A,R+.03),.04,8); cyl('Black',(0,A,R+.03),(0,A2,R+.03),.04,8)
    # tool boxes: long one left, short one and air bottles right
    def chest(s,y0,y1):
        with at(mirror=s<0):
            span('Graphite',(.50,y0,.46),(1.085,y1,.975),.014); span('Black',(1.080,y0+.05,.51),(1.092,y1-.05,.925))
            for y in((y0+.22,y1-.22) if y1-y0>.9 else ((y0+y1)/2,)): box('Nickel',(1.096,y,.80),(.014,.13,.06),.003)
    chest(1,.28,1.58); chest(-1,.28,.92)
    for z in(.60,.83): lathe('Nickel',[(.10,0),(.10,.58)],(-.93,1.02,z),(0,1,0),10)
    for y in(1.10,1.50): span('Black',(-.95,y-.02,.55),(-.44,y+.02,.88))
def bed():
    ZB=1.085                                                # underside, 125 mm above the rear tyres
    n=9; w=(2*1.085)/n
    span('Black',(-1.09,B0+.030,1.110),(1.09,B1-.03,1.142))
    for i in range(n): span('Sand',(-1.085+i*w,B0+.045,1.136),(-1.085+(i+1)*w-.010,B1-.06,D))
    for i in range(11): y=.10+i*.42; span('Black',(-1.09,y-.03,ZB),(1.09,y+.03,1.112))
    for m in SIDES:
        with at(mirror=m):
            span('Brand',(1.085,B0+.0,ZB),(HW-.012,B1,D+.012),.008)
            span('Nickel',(HW-.013,B0+.03,1.100),(HW,B1-.05,1.127))                      # rub rail
            for i in range(5): y=.42+i*.84; span('Black',(HW-.020,y-.035,1.092),(HW-.006,y+.035,1.160))   # stake pockets
            for y in(1.95,3.99): span('Safety',(HW-.010,y-.06,1.133),(HW+.0,y+.06,1.160))
    # tail: beam, lamps, under-run bar
    span('Brand',(-HW+.012,B1-.062,ZB),(HW-.012,B1,D+.013),.008); span('Black',(-1.06,B1-.12,.86),(1.06,B1-.01,ZB+.003))
    for s in(-1,1):
        for x,k in((.93,'Stop'),(.78,'Stop'),(.65,'Safety')): span(k,(s*x-.055,B1-.014,.905),(s*x+.055,B1+.008,1.005))
        span('Lens',(s*.53-.04,B1-.014,.915),(s*.53+.04,B1+.004,.995))
        span('Stop',(s*1.05-.05,B1-.002,1.103),(s*1.05+.05,B1+.012,1.153)); span('Black',(s*.48-.04,B1-.14,.50),(s*.48+.04,B1-.06,.88))
    for x in(-.10,0,.10): span('Stop',(x-.03,B1-.002,1.113),(x+.03,B1+.010,1.143))
    span('Black',(-1.08,B1-.13,.46),(1.08,B1-.03,.58),.012)
    for i in range(6): x=-.95+i*.38; span('Stop' if i%2 else 'Lens',(x-.12,B1-.034,.495),(x+.12,B1-.024,.545))
    box('Nickel',(0,B1-.004,.94),(.36,.012,.10),0)
    # headboard: closed, ribbed, with a barred window in line with the cab window
    z1=2.44; Hb=lambda u,v,d:V((u,B0+.055-d,v)); win=[(-.50,1.98),(.50,1.98),(.50,2.28),(-.50,2.28)]
    skin('Brand',[(-1.10,D-.028),(1.10,D-.028),(1.10,z1-.03),(-1.10,z1-.03)],Hb,.035,[win],e=0)
    for s in(-1,1): span('Brand',(min(s*1.075,s*(HW-.012)),B0-.0,D),(max(s*1.075,s*(HW-.012)),B0+.085,z1),.010)
    span('Brand',(-1.08,B0+.001,z1-.075),(1.08,B0+.084,z1-.001),.010)
    for x in(-.80,.80,-.27,.27): span('Brand',(x-.03,B0+.035,D),(x+.03,B0+.082,1.94 if abs(x)<.5 else z1-.06),.008)
    for a,b in((1.93,1.992),(2.268,2.33)): span('Black',(-.525,B0+.012,a),(.525,B0+.066,b))
    for x in(-.506,.506): span('Black',(x-.019,B0+.012,1.985),(x+.019,B0+.066,2.275))
    for i in range(6): x=-.36+i*.144; cyl('Black',(x,B0+.037,1.97),(x,B0+.037,2.29),.012,6)
    # raised load deck beside and around the pallet: own meshes, the supply truck leaves them out
    group('TruckPodium')
    y0,y1=CY-.915,CY+.915
    for m in SIDES:
        with at(mirror=m):
            span('Graphite',(.425,y0,D-.005),(.905,y1,T-.016),.006)
            for i in range(4): span('Nickel',(.440+i*.117,y0+.02,T-.020),(.440+i*.117+.099,y1-.02,T))
    for s in(-1,1):
        a,b=sorted((CY+s*.625,CY+s*.915)); span('Graphite',(-.42,a,D-.005),(.42,b,T-.016))
        for q in(-.067,.067): span('Nickel',(-.405,(a+b)/2+q-.058,T-.020),(.405,(a+b)/2+q+.058,T))
    group('Truck')
def truck():
    reset(); hub=dict(TruckLFront=(TX,-A,R),TruckRFront=(-TX,-A,R),TruckLBack=(TX,A,R),TruckRBack=(-TX,A,R),TruckLBack2=(TX,A2,R),TruckRBack2=(-TX,A2,R))
    for n,c in hub.items(): wheel6(n,c,'Back' in n)
    group('Truck'); hood(); st=cab(); frame_(); bed()
    group('TruckPallet'); pallet((0,CY,D+.0005),'WoodA','WoodB','WoodC',0,True); group('Truck')
    Z=round(T+.003,4); sl_=[]; pr=[]
    for l in(0,1):
        for r in(-1,0,1):
            for x in(-.45,.45): pr.append(dict(point=r4((x,CY+.61*r,Z+l*.61)),yaw=0,pallet=1,layer=l+1,slots=[len(sl_)+1,len(sl_)+2])); sl_+=[[x+q,CY+.61*r,Z+l*.61] for q in(-.22,.22)]
    col=[bx('Base',(-.47,-2.98,.45),(.47,4.35,1.0)),bx('Hood',(-.74,-3.0,1.0),(.74,CF,1.75)),bx('Cab',(-1.115,CF,1.0),(1.115,CB,2.65)),bx('Deck',(-HW,B0,1.04),(HW,B1,D)),bx('Head',(-HW,B0,D),(HW,.0,2.44)),
         bx('Tanks',(-1.09,-1.08,.45),(1.09,1.58,1.0)),bx('Front',(-1.11,-3.06,.42),(1.11,-2.80,1.2))]
    seat=lambda x:dict(point=r4((x,S[1],S[2])),forward=[0,-1,0],note='Oberkante Sitz unter der Hüfte')
    deliver('Truck',dict(radius=R,width=FW,track=TX,axle=A,axles=[-A,A,A2],dual=dict(width=round(2*DO+DW,4),tyre=DW),
      wheels={n:dict(center=r4(c),axis=[1,0,0],radius=R,width=round(2*DO+DW,4) if 'Back' in n else FW) for n,c in hub.items()},recolor=['Truck_3855FA'],
      seat=seat(S[0]),mate=seat(-S[0]),steering=st,door=[1.75,-1.05,0],rear=[0,5.17,0],moving=[],
      slots=[dict(point=r4(p),yaw=0) for p in sl_],pairs=pr,layer=.61,pallets=[dict(group='TruckPallet',center=r4((0,CY,D)),size=[.8,1.2,.145],pairs=[1,12])],
      hulls=[c['center']+c['size'] for c in col],collision=col,replaces=[]))
truck()
for k,n in sorted(tally.items(),key=lambda t:-t[1])[:40]: print('  ',k,n)

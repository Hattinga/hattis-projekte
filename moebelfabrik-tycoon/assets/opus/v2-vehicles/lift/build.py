"""Lift, second version: electric counterbalance fork lift. Front -Y, origin on the ground.  bash run.sh build.py
All connection points come from ../../r2vehicles/manifest-lift.json, only the looks are new."""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
ME=Path(__file__).resolve().parent; sys.path.insert(0,str(ME))
from common import *
OLD=json.loads((ME.parent.parent/'r2vehicles/manifest-lift.json').read_text(encoding='utf8'))
MF=OLD['mast']['front']; TOP=OLD['mast']['top']; FK=dict(OLD['fork'],travel=[0,2.4]); HEEL,TIP,FX,FW,REST=[FK[k] for k in('heel','tip','x','width','top')]
Y='Safety'; sin,cos,pi=math.sin,math.cos,math.pi
def span(k,lo,hi,r=0,seg=1): box(k,[(a+b)/2 for a,b in zip(lo,hi)],[abs(b-a) for a,b in zip(lo,hi)],r,seg)
def sides():
    for m in(False,True):
        with at(mirror=m): yield -1 if m else 1
def sweep(k,pts,w,d,r=0):
    "Rectangular bar along a path in the YZ plane, mitred corners. w across X, d in the plane."
    P=[V(p) for p in pts]; R=[]
    for i,p in enumerate(P):
        a=(p-P[i-1]).normalized() if i else (P[1]-p).normalized(); b=(P[i+1]-p).normalized() if i<len(P)-1 else a
        t=(a+b).normalized(); n=V((0,-t.z,t.y)).normalized(); q=n*(d/2/max(.5,t.dot(a))); x=V((w/2,0,0)); R.append([p-x-q,p+x-q,p+x+q,p-x+q])
    loft(k,R,b_=r)
def quad(k,rows,out):
    "One-sided sheet facing away from point out"
    bm=bmesh.new(); G=[[bm.verts.new(p) for p in r] for r in rows]
    for A,B in zip(G,G[1:]):
        for j in range(len(A)-1): bm.faces.new((A[j],A[j+1],B[j+1],B[j]))
    bm.normal_update(); f=max(bm.faces,key=lambda f:f.calc_area())
    if f.normal.dot(f.calc_center_median()-V(out))<0: bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
    addraw(k,bm)

# ---------------------------------------------------------------- wheels
def tyre(name,c,R,W,N):
    "Solid industrial tyre with deep lugs on a dished steel rim. Everything symmetric about the hub."
    group(name,c); o=V(c); s=1 if c[0]>0 else -1; h=W/2; b=R-.020; ri=R*.60; S=16
    half=[(ri,h*.92),(b-.030,h*.985),(b,h*.80)]; ringed('Rubber',[(r,-x) for r,x in half]+[(r,x) for r,x in half[::-1]],o,S)
    for side in(-1,1):
        for i in range(N):
            a=2*pi*(i+(.5 if side>0 else 0))/N; w=pi/N*.62; bm=bmesh.new()
            q=lambda x,r,t:bm.verts.new(o+V((side*x,r*sin(t),r*cos(t))))
            A=[(.004,b-.012,R,0),(h*.74,b-.012,R,.10),(h*.998,b-.060,R-.040,.15)]
            lo=[[q(x,r0,a+k+d) for d in(-w,w)] for x,r0,_,k in((A[0],A[1],(h*.93,max(b-.060,ri+.012),*A[2][2:])))]; up=[[q(x,r1,a+k+d*.80) for d in(-w,w)] for x,_,r1,k in A]
            for j in(0,1):
                bm.faces.new((up[j][0],up[j][1],up[j+1][1],up[j+1][0]))
                for e in(0,1): bm.faces.new((lo[j][e],lo[j+1][e],up[j+1][e],up[j][e]))
            for j in(0,2): bm.faces.new((lo[j][0],lo[j][1],up[j][1],up[j][0]))          # closed ends, the foot is sunk in the tyre
            addopen('Rubber',bm,o+V((side*.03,(b-.09)*sin(a+.06),(b-.09)*cos(a+.06))))
    lathe('Nickel',[(ri+.008,-h),(ri+.008,h),(ri-.016,h),(ri-.034,h*.40),(ri*.50,h*.30),(ri*.42,h*.78),(0,h*.86)],o,(s,0,0),S)
    for i in range(5):
        t=2*pi*i/5; p=o+V((s*h*.28,ri*.65*sin(t),ri*.65*cos(t))); cyl('Rubber',p,p+V((s*h*.20,0,0)),R*.060,5)

# ---------------------------------------------------------------- rear body
CR=.20                                                          # plan radius of the counterweight corners
def outline():
    "Half plan of the rear body from the hood to the middle of the tail: (point, normal)"
    P=[((.500,y),(1,0)) for y in(.17,.225,.27,.33,.40,.50,.60,.66)]
    P+=[((.300+CR*cos(a),.66+CR*sin(a)),(cos(a),sin(a))) for a in[math.radians(q) for q in(14,25,27,45,62,78)]]
    return P+[((.30,.860),(.07,1)),((.15,.868),(.04,1)),((0,.870),(0,1))]
OUT=outline(); OUT=OUT+[((-x,y),(-a,b)) for (x,y),(a,b) in OUT[-2::-1]]
PROF=[(.170,-.040),(.200,-.020),(.360,-.004),(.500,0),(.700,0),(.850,-.012),(.925,-.040),(.965,-.085),(.980,-.130)]
def off(z): return lerp(PROF,z)
def top(y): return .735+.245*smooth((y-.17)/.30)
def low(y):
    if y>.748: return .170
    d=.296**2-(y-.50)**2; return max(.20,.21+math.sqrt(d)) if d>0 else .20
def rear():
    R=[]
    for (x,y),(a,b) in OUT:
        t=top(y); z0=low(y); zs=[]          # same heights in every column, so no row jumps at the edge behind the wheel; the arch only cuts the lowest ones
        for i,p in enumerate(PROF): z=p[0] if p[0]<=.5 else .5+(p[0]-.5)/.48*(t-.5); zs.append(max(z,z0+i*.012 if i<4 else z))
        o=[p[1] if i>2 else off(z) if y>.70 else 0 for i,(p,z) in enumerate(zip(PROF,zs))]          # soft top all along, tucked-in foot only at the tail
        ix=max(-.19,min(.19,x*.4)); tx=max(-.255,min(.255,x*.55)); iy=min(y,.60); foot=.770 if y>.748 else y; mid=max(z0+.01,.52)
        R.append([V((ix,iy,mid)),V((ix,foot,mid-.005)),V((ix,foot,z0))]+[V((x+a*q,y+b*q,z)) for q,z in zip(o,zs)]+[V((tx,iy,t))])
    loft(Y,R)
def skinpt(u,z,d):
    "Point on the tail: u in outline steps, d above the paint"
    i=min(int(u),len(OUT)-2); f=u-i; (p,n),(q,m)=OUT[i],OUT[i+1]; P=V(p).lerp(V(q),f); N=V(n).lerp(V(m),f).normalized(); P=P+N*(off(z)+d); return V((P.x,P.y,z))
MID=(len(OUT)-1)/2
LEN=[0]
for (p,_),(q,_) in zip(OUT,OUT[1:]): LEN.append(LEN[-1]+(V(p)-V(q)).length)
def at_(d):
    "Outline step at d metres from the middle of the tail"
    d+=LEN[-1]/2; i=max(j for j in range(len(LEN)-1) if LEN[j]<=d); return i+(d-LEN[i])/(LEN[i+1]-LEN[i])
EDGE=.512                                                       # stripes stop here, in front of the edge behind the wheel
def patch(k,u0,u1,z0,z1,d,lean=0,n=6,edge=True):
    "Raised plate that follows the tail"
    us=sorted({u0,u1}|{i for i in range(math.ceil(u0),int(u1)+1)}) if not lean else [u0+(u1-u0)*i/n for i in range(n+1)]
    A=[skinpt(u,z0,d) for u in us]; B=[skinpt(u+lean,z1,d) for u in us]; rows=[A,B]
    if edge: rows=[[skinpt(u,z0-.004,-.01) for u in us]]+rows+[[skinpt(u+lean,z1+.004,-.01) for u in us]]
    quad(k,rows,(0,.3,(z0+z1)/2))
    if edge:
        for e,w in((0,u0-.02),(-1,u1+.02)): quad(k,[[A[e],B[e]],[skinpt(w,z0,-.01),skinpt(w+lean,z1,-.01)]],skinpt((u0+u1)/2,(z0+z1)/2,-.03))

# ---------------------------------------------------------------- mast: outer rail, inner rail, carriage from outside to inside
def channel(k,x0,x1,z0,z1,y0,y1,t,f):
    "C profile, web on the outside, open to the middle"
    prism(k,[(x1,y0),(x1,y1),(x0,y1),(x0,y1-f),(x1-t,y1-f),(x1-t,y0+f),(x0,y0+f),(x0,y0)],z0,z1,'xy')
CYL=(.215,-.738); SPR=(.136,-.836,2.500)
def mast():
    group('Lift')
    for s in sides():
        channel('Graphite',.262,.308,.055,2.555,MF,MF+.105,.016,.018)
        cyl('Graphite',(*CYL,.10),(*CYL,2.40),.026,10); 
        lathe('Nickel',[(.0195,0),(.031,0),(.031,.035),(.0195,.035)],(*CYL,2.395),(0,0,1),10,closed=True)
        for z in(.15,1.30,2.33): span('Graphite',(.250,MF+.104,z-.035),(.306,-.675,z+.035))
        cyl('Nickel',(.262,-.690,.86),(.262,-.52,.60),.017,8); cyl('Graphite',(.262,-.60,.722),(.262,-.47,.523),.027,8); span('Graphite',(.240,-.715,.82),(.284,-.670,.90),.006)
        for i in range(4): z=1.62+i*.17; quad(Y,[[V((.3125,MF+.004,z)),V((.3125,MF+.101,z+.07))],[V((.3125,MF+.004,z+.085)),V((.3125,MF+.101,z+.155))]],(0,-.83,z))
    for z in(.15,1.30,2.33): span('Graphite',(-.252,-.708,z-.035),(.252,-.677,z+.035),.004)
    group('LiftMast')
    for s in sides():
        channel('Graphite',.212,.254,.075,2.565,MF+.006,MF+.097,.015,.016)
        span('Nickel',(.216,MF+.001,.10),(.238,MF+.012,2.53))
        cyl('Nickel',(*CYL,1.05),(*CYL,2.570),.0165,8)
        x,y,z=SPR; cyl('Nickel',(x-.018,y,z),(x+.018,y,z),.0255,12); cyl('Black',(x-.031,y,z),(x+.031,y,z),.009,6); 
        for e in(-1,1): span('Graphite',(x+e*.022-.004,y-.014,z-.03),(x+e*.022+.004,-.785,2.57))
        # endless chain: links in front, over the roller, plain strand behind. Both ends sit in the block on the lower cross bar, so no end is ever free.
        L=(z-.13)/12; row=lambda w,yy,zz,ny,nz:[V((x+a*w,yy+b*.0045*ny,zz+b*.0045*nz)) for a,b in((-1,1),(1,1),(1,-1),(-1,-1))]
        loft('Black',[row(w,y-.0325,zz,-1,0) for i in range(12) for zz,w in((.13+i*L,.015),(.13+(i+.85)*L,.010))]+[row(.015,y-.0325*cos(t),z+.0325*sin(t),-cos(t),sin(t)) for t in[pi*j/5 for j in range(6)]]+[row(.013,y+.0325,.13,1,0)])
        span('Graphite',(x-.024,-.882,.085),(x+.024,-.780,.165),.005)
    span('Graphite',(-.306,-.799,2.562),(.306,-.705,TOP),.010)
    for z in(.14,1.35): span('Graphite',(-.240,-.788,z-.03),(.240,-.772,z+.03))
def carriage():
    group('LiftFork'); z0=FK['bottom']
    for a,b in((.09,.17),(.41,.49)):
        span('Graphite',(-.40,HEEL+.047,a),(.40,HEEL+.100,b),.008)
        for x in(-.36,-.09,0,.09,.36): span('Black',(x-.005,HEEL+.0415,b-.022),(x+.005,HEEL+.0475,b-.004))    # notches of the fork bar
    for s in sides():
        span('Graphite',(.172,HEEL+.099,.10),(.194,-.806,.48)); span('Graphite',(.330,HEEL+.052,.165),(.372,HEEL+.095,.415))
        for z in(.15,.43): cyl('Nickel',(.193,-.8275,z),(.208,-.8275,z),.026,10)
        span('Black',(.109,HEEL+.099,.42),(.163,-.880,.47)); [span('Black',(a,-.881,.42),(a+.008,-.852,.47)) for a in(.109,.155)]; cyl('Nickel',(.136,-.925,.47),(.136,-.925,.56),.010,6)
        loft('Steel',[[V((FX+sx*w,y,z)) for sx,z in((-1,a),(1,a),(1,b),(-1,b))] for y,w,a,b in((HEEL+.045,FW/2,z0+.012,REST),(HEEL+.02,FW/2,z0,REST),(HEEL-.90,FW/2,z0,REST),(TIP+.09,FW*.44,z0+.012,REST-.004),(TIP+.02,FW*.33,z0+.017,REST-.008),(TIP,FW*.24,z0+.021,REST-.012))])
        loft('Steel',[[V((FX+sx*w,y,z)) for sx,y in((-1,HEEL),(1,HEEL),(1,HEEL+b),(-1,HEEL+b))] for z,w,b in((REST-.02,FW/2,.045),(.42,FW/2,.045),(.515,FW/2,.036),(.535,FW*.42,.030))])
        span('Steel',(FX-FW/2+.006,HEEL+.030,.475),(FX+FW/2-.006,HEEL+.085,.512)); cyl('Nickel',(FX,HEEL+.056,.505),(FX,HEEL+.056,.545),.012,6)
        sweep_=[(.420,HEEL+.0675,.12),(.420,HEEL+.0675,1.06),(.335,HEEL+.0675,1.1375),(0,HEEL+.0675,1.1375)]
        R=[]                                             # load backrest frame with cut corners
        for (x,y,z),(nx,nz) in zip(sweep_,((1,0),(1,.38),(.38,1),(0,1))): R.append([V((x+e*nx*.0175 +(0),y+f,z+e*nz*.0175)) for e,f in((-1,-.0165),(1,-.0165),(1,.0165),(-1,.0165))])
        loft('Black',R)
        for x in(.055,.165,.275): span('Black',(x-.009,HEEL+.058,.48),(x+.009,HEEL+.077,1.125))
    span('Black',(-.405,HEEL+.054,.775),(.405,HEEL+.081,.803))

# ---------------------------------------------------------------- body
def body():
    group('Lift')
    # chassis between the wheels
    span('Black',(-.30,-.665,.13),(.30,.21,.50)); span('Black',(-.195,.20,.14),(.195,.765,.52)); cyl('Black',(-.205,.50,.21),(.205,.50,.21),.040,8); cyl('Black',(-.330,-.62,.26),(.330,-.62,.26),.055,8)
    rear()
    for s in sides():
        # front fender, sill with step pocket
        sec=((.318,.326),(.535,.326),(.545,.336),(.545,.352),(.520,.374),(.318,.374))
        loft(Y,[[V((x,-.62-q*cos(t),.26+q*sin(t))) for x,q in sec] for t in[math.radians(a) for a in(48,68,90,112,134,154,170)]])
        span(Y,(.29,-.275,.375),(.497,.185,.500),.010); span(Y,(.29,.10,.20),(.497,.185,.385)); span(Y,(.29,-.275,.20),(.497,-.215,.385))
        span('Black',(.295,-.22,.205),(.350,.105,.38)); span('Graphite',(.33,-.225,.212),(.507,.110,.240),.006)
        for x in(.40,.44,.48): span('Black',(x-.008,-.20,.2395),(x+.008,.085,.247))
        # overhead guard: one angular hoop per side
        G=[(.469,-.518,.602),(.452,-.395,1.99),(.452,-.330,2.0975),(.452,.400,2.0975),(.452,.500,2.02),(.462,.665,.90)]
        sweep('Black',G,.058,.065,.007)
        span(Y,(.480,-.30,2.078),(.4865,.37,2.117)) 
        prism('Black',[(-.405,1.86),(-.375,1.80),(-.235,2.07),(-.29,2.07)],.438,.466,'yz'); prism('Black',[(.505,1.82),(.485,1.76),(.31,2.07),(.37,2.07)],.438,.466,'yz')
        # work lights
        for (y,z,d) in((-.452,1.88,-1),(.565,1.90,1)):
            box('Black',(.445,y,z),(.110,.062,.088),.014); box('Lens',(.445,y+d*.031,z),(.084,.010,.062),0)
        span('Wait',(.419,-.474,1.777),(.4895,-.425,1.813))
    # roof bars
    for i in range(7):
        y=-.255+i*.105; loft('Black',[[V((x,y+a,2.0975+b)) for a,b in((-.030,-.022),(-.016,-.022),(.030,.022),(.016,.022))] for x in(-.43,.43)])
    span('Black',(-.43,-.365,2.030),(.43,-.325,2.085)); span('Black',(-.43,.440,2.030),(.43,.480,2.085))
    lathe('Black',[(.055,0),(.055,.018),(.046,.024)],(.30,.375,2.122),(0,0,1),10); span('Black',(.24,.325,2.068),(.36,.425,2.126))
    lathe('Wait',[(.044,0),(.044,.045),(.030,.078),(0,.088)],(.30,.375,2.144),(0,0,1),10)
    # floor, cowl, dash
    span('Graphite',(-.490,-.300,.500),(.490,.10,.547),.006); span('Graphite',(-.315,-.66,.500),(.315,-.29,.546))
    for i in range(4): span('Black',(-.29,-.375+i*.075,.546),(.29,-.340+i*.075,.553))
    loft(Y,[[V((x*w,y,z)) for y,z in((-.655,.54),(-.480,.54),(-.455,.80),(-.470,.93),(-.640,.93))] for x,w in((-.31,1),(.31,1))],b_=.012)
    loft('Black',[[V((x,y,z)) for y,z in((-.645,.925),(-.452,.925),(-.430,.965),(-.475,1.035),(-.600,1.045))] for x in(-.285,.285)],b_=.012)
    quad('Lens',[[V((.10,-.4366,.9860)),V((.22,-.4366,.9860))],[V((.10,-.4635,1.0285)),V((.22,-.4635,1.0285))]],(.16,-.60,.90))
    st=OLD['anchors']['hands']['L']; c=V((0,st[1],st[2])); n=V((0,cos(.95),sin(.95))); cyl('Black',c-n*.03,V((0,-.48,.975)),.028,8,.020)
    x0,y0,z0=OLD['anchors']['lever']
    for i in range(3): x=x0-.045+i*.045; cyl('Nickel',(x,-.50,1.02),(x,y0,z0),.007,5); ball('Stop' if i==0 else 'Black',(x,y0,z0+.005),.018,seg=6)
    for x in(-.14,.10): prism('Black',[(-.445,.62),(-.435,.62),(-.40,.575),(-.41,.57)],x-.04,x+.04,'yz')
    # seat box: grey hood that runs into the counterweight
    for s in sides():
        loft('Graphite',[[V((x,y,z)) for x,z in((0,.49),(w,.49),(w,h-.07),(w-.05,h),(0,h))] for y,w,h in((-.075,.430,.650),(-.045,.452,.680),(.24,.452,.712))])
        prism('Black',[(-.01,.555),(.12,.555),(.15,.625),(.02,.625)],.444,.4568,'yz')
    # rear deck and battery cover
    loft('Black',[[V((x,y,z)) for x,z in((-w,.69),(w,.69),(w,h+.008),(w-.014,h+.022),(.014-w,h+.022),(-w,h+.008))] for y,w,h in((.345,.345,.886),(.40,.345,.946),(.50,.345,.98),(.66,.345,.98),(.70,.330,.98),(.724,.290,.98))])     # stands on the flat crown and follows it
    for i in range(3): span('Graphite',(-.24,.53+i*.060,.990),(.24,.555+i*.060,1.012))
    # seat
    span('Graphite',(-.23,-.04,.70),(.23,.36,.735)); span('Black',(-.215,-.075,.725),(.215,.36,.798),.020,2)
    for s in sides():
        loft('Black',[[V((x,y,z)) for x,z in((.195,.73),(w,.73),(w,h-.014),(w-.018,h),(.200,h-.018))] for y,w,h in((-.050,.250,.785),(-.030,.267,.812),(.0,.272,.822),(.34,.272,.822))])
        loft('Black',[[V((x,y,z)) for x,y in((.170,a),(.265,a-.028),(.272,a+.03),(.262,a+.085),(.170,a+.085))] for a,z in((.300,.80),(.330,1.12),(.342,1.20))],b_=.008)
    loft('Black',[[V((x*w,y,z)) for x in(-1,1) for y in((a,b) if x<0 else (b,a))] for a,b,w,z in((.292,.385,.20,.78),(.322,.412,.20,1.17),(.345,.420,.175,1.27),(.365,.412,.13,1.30))],b_=.010)
    quad('Graphite',[[V((x,.292+(z-.78)*.0769-.006,z)) for x in(-.13,.13)] for z in(.86,1.12)],(0,.5,1))
    # tail: dark insert with lamps, tow pin, warning stripes
    W=4.6; patch('Black',MID-W,MID+W,.715,.835,.006)
    for z in(.745,.775,.805): patch('Graphite',MID-1.5,MID+1.5,z-.006,z+.006,.0112,edge=False)
    for e in(-1,1):
        for k,a,b in(('Stop',2.9,4.3),('Wait',2.45,2.8),('Lens',2.0,2.35)):
            a,b=sorted((MID+e*a,MID+e*b)); patch(k,a,b,.735,.815,.013)
    span('Black',(-.085,.80,.50),(.085,.880,.62),.010); cyl('Nickel',(0,.866,.49),(0,.866,.645),.012,6)
    for i in range(-5,5):
        d=i*.110+.028; rows,foot=[[[skinpt(at_(max(-EDGE,min(EDGE,d+e*.055+l*.060))),.225+l*.125,q) for e in(0,.5,1)] for l in(0,.5,1)] for q in(.0065,-.006)]; quad('Black',rows,(0,.3,.29))
        rim=lambda g:(g[0],g[2],[r[0] for r in g],[r[2] for r in g])          # side walls down into the paint
        for a,b in zip(rim(rows),rim(foot)):
            if (a[0]-a[2]).length>.004: quad('Black',[a,b],sum((p for r in foot for p in r),V())/9)
    # fire extinguisher on the right rear pillar
    cyl('Stop',(-.385,.600,1.03),(-.385,.600,1.27),.043,10); cyl('Black',(-.385,.600,1.27),(-.385,.600,1.315),.016,6); span('Black',(-.402,.555,1.305),(-.368,.625,1.322)); span('Black',(-.455,.585,1.12),(-.34,.615,1.15))
def bar():
    c=V((0,OLD['anchors']['hands']['L'][1],OLD['anchors']['hands']['L'][2])); n=V((0,cos(.95),sin(.95))); q=frame(n); group('LiftBar')
    ring=lambda t:c+q@V((.150*cos(t),.150*sin(t),0))
    tube('Black',[ring(2*pi*i/14) for i in range(14)],.015,5,closed=True); lathe('Black',[(0,-.028),(.045,-.028),(.045,.004),(.030,.014),(0,.014)],c,n,10)
    for a in(0,2.0944,4.1888): tube('Black',[c-n*.006,ring(a+pi/2)],.012,4)
    p=ring(2.2); cyl('Black',p,p+n*.050,.017,6)
    return c,n
reset()
for w,e in OLD['wheels'].items(): tyre(w,e['center'],e['radius'],e['width'],12 if 'Front' in w else 10)
mast(); carriage(); body(); c,n=bar(); r4=lambda v:[round(float(x),4) for x in v]
keep={k:OLD[k] for k in('wheels','anchors','mast','collision')}|dict(fork=FK)
deliver('Lift',dict(**keep,steer='Hinterräder, geprüft bis 35 Grad und 5 cm Einfedern',steering=dict(group='LiftBar',pivot=r4(c),axis=r4(n)),
    innerMast=dict(group='LiftMast',axis=[0,0,1],travel=[0,FK['travel'][1]/2],ratio=.5,top=[TOP,round(TOP+FK['travel'][1]/2,3)],note='Versatz in z = halber Gabelhub. Muss mitfahren, sonst steht die Gabel ab etwa 1,4 m über der Mastspitze.'),
    paint='Lift_FCB739',replaces=['OP_Lift']))
for k,v in sorted(tally.items(),key=lambda t:-t[1])[:14]: print('  ',k,v)

"""Angular quad, second version. Local frame: metres, front -Y, ground z=0, origin between the axles.
blender -b --factory-startup -t 4 --python-exit-code 1 -P build.py"""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,__file__.replace('\\','/').rsplit('/',1)[0])
from common import *
DZ=-.05   # numbers below stand 5 cm higher, as in the old model with its hub at .35
reset(); R=.30; TX=.44; AY=.62; SD=(-1,1)
HUB=dict(QuadLFront=(TX,-AY,R),QuadRFront=(-TX,-AY,R),QuadLBack=(TX,AY,R),QuadRBack=(-TX,AY,R))
for n,c in HUB.items(): wheel(n,c)
group('Quad'); state['m']=M.Translation((0,0,DZ))
def pt(s,x,p): return V((s*x,p[0],p[1]))
def slab(k,quad,poly,up=.003,dn=.006):
    "Raised flat piece on a four-cornered face. poly in face coordinates 0..1, quad a b c d counted around."
    a,b,c,d=quad; P=[a.lerp(b,u).lerp(d.lerp(c,u),v) for u,v in poly]; n=(b-a).cross(d-a).normalized(); m=(a+b+c+d)/4
    if n.dot(m-V((0,m.y*.7,.40)))<0: n=-n
    loft(k,[[p-n*dn for p in P],[p+n*up for p in P]])
# --- Fenders ---------------------------------------------------------------
# One arch line per axle. Sheet and flare are parallel offsets of it, so every fold is flat and nothing skims.
# Tyre room: 12 cm of travel, front also 34 degrees of steering about an axis 5 cm inside of the hub.
ARF=[(-.978,.555),(-.972,.62),(-.80,.772),(-.44,.772),(-.268,.62),(-.262,.395)]
ARR=[(.275,.395),(.300,.62),(.44,.772),(.80,.772),(.945,.65),(.962,.585)]
def off(P,d):
    "Mitred offset of an arch line, away from the wheel"
    Q=[V(p) for p in P]; n=[V((-(b-a).y,(b-a).x)).normalized() for a,b in zip(Q,Q[1:])]; o=[]
    for i,q in enumerate(Q):
        u,w=n[max(i-1,0)],n[min(i,len(n)-1)]; o.append(tuple(q+(u+w)*d/(1+u.dot(w))))
    return o
XI,XR,XW,XO=.15,.435,.508,.530      # inner edge, ridge, inside of the side wall, side wall
FACE={}
def fender(key,A,end,ends):
    "end: number of the station at the open end. ends: lines of the end piece: under inside, under outside, wall foot, top inner, ridge, outer."
    u,a,b,c=[off(A,d) for d in(.004,.017,.040,.021)]; st=range(1,5) if end==0 else range(1,5)
    idx=[2,3,4,5] if end==0 else [0,1,2,3]
    S=[(u[i],u[i],u[i],a[i],b[i],c[i]) for i in idx]; S=[ends]+S if end==0 else S+[ends]
    for s in SD:
        loft('Sand',[[pt(s,XI,ui),pt(s,XI,ti),pt(s,XR,tr),pt(s,XO,to),pt(s,XO,uw),pt(s,XW,uw),pt(s,XW,uo)] for ui,uo,uw,ti,tr,to in S])
        for i in range(4): p,q=S[i],S[i+1]; FACE[key,s,i]=(pt(s,XR,p[4]),pt(s,XR,q[4]),pt(s,XO,q[5]),pt(s,XO,p[5])); FACE[key,s,i,'top']=(pt(s,XI,p[3]),pt(s,XI,q[3]),pt(s,XR,q[4]),pt(s,XR,p[4]))
fl=lambda y,z0,k:(y,z0-k*(abs(y)-.80))
fender('F',ARF,0,((-1.066,.7075),(-1.004,.714),(-.965,.660),fl(-1.075,.789,.2167),fl(-1.040,.812,.2167),fl(-1.005,.793,.2167)))
fender('R',ARR,9,((1.012,.742),(1.008,.742),(.955,.668),fl(1.035,.789,.0245),fl(1.055,.812,.0245),fl(1.025,.793,.0245)))
# spine of the tail, stands clear above the sheets, and black inserts in the walls beside the foot wells
loft('Sand',[[V((x,y,z)) for x,z in((-.17,z0),(-.17,z1),(-.05,z1+.006),(.05,z1+.006),(.17,z1),(.17,z0))] for y,z0,z1 in((.480,.765,.797),(1.020,.742,.797),(1.050,.742,.785))])
for s in SD:
    for q,lo,hi in((FACE['F',s,3,'top'],1,0),(FACE['R',s,0,'top'],0,1)):
        slab('Black',q,[(lo+(hi-lo)*u,w) for u,w in((.04,.20),(.04,.95),(.55,.95),(.80,.60),(.80,.20))],.008,.010)
# painted wedges for recolouring, 5 mm proud, they end in front of the flare
for s in SD:
    slab('Brand',FACE['F',s,1],((.06,.13),(.95,.13),(.84,.74),(.06,.74)),.005)
    slab('Brand',FACE['F',s,0],((.40,.13),(.95,.13),(.95,.74),(.56,.74)),.005)
    slab('Brand',FACE['F',s,2],((.08,.13),(.66,.13),(.46,.74),(.08,.74)),.005)
    slab('Brand',FACE['R',s,2],((.05,.13),(.94,.13),(.94,.74),(.16,.74)),.005)
    slab('Brand',FACE['R',s,3],((.06,.13),(.74,.13),(.54,.74),(.06,.74)),.005)
    slab('Brand',FACE['R',s,1],((.34,.13),(.92,.13),(.92,.74),(.54,.74)),.005)
# black flares: broken line, thick lip, a bolt on the outer face at every fold
for A in(ARF,ARR):
    q0,q1,q2,qi,qb=[off(A,d) for d in(0,.028,.045,.030,.014)]     # inner edge 1 mm inside of the side wall, top falls inward so that the sheet stays visible
    for s in SD:
        loft('Black',[[pt(s,XO-.001,q0[i]),pt(s,.614,q0[i]),pt(s,.617,q1[i]),pt(s,.580,q2[i]),pt(s,XO-.001,qi[i])] for i in range(6)])
        for i in(1,2,3,4): cyl('Graphite',pt(s,.612,qb[i]),pt(s,.6245,qb[i]),.009,6)
# --- Hood, beak and grille -------------------------------------------------
loft('Sand',[[V((x,y,z)) for x,z in((-w,z0),(-w,z1),(-.05,z2),(.05,z2),(w,z1),(w,z0))] for y,w,z0,z1,z2 in((-1.100,.110,.700,.722,.728),(-1.075,.158,.702,.738,.746),(-.80,.158,.74,.797,.802),(-.436,.158,.74,.797,.802))])
def hz(y): return .746+.056*(y+1.075)/.275 if y>-1.075 else .728+.018*(y+1.1)/.025
loft('Brand',[[V((x,y,z)) for x,z in((-w,hz(y)-.006),(w,hz(y)-.006),(w,hz(y)+.005),(-w,hz(y)+.005))] for y,w in((-1.092,.020),(-1.075,.036),(-.965,.036))])
box('Black',(0,-.61,.60),(.23,.66,.30),.01); box('Black',(0,.60,.60),(.23,.64,.30),.01)
yf=lambda x:-1.060+.17*(max(x,.12)-.12)
for s in SD:
    P=[(.115,.724),(.485,.724),(.500,.651),(.385,.531),(.150,.456),(.115,.466)]        # mask, swept back
    loft('Black',[[V((s*x,yf(x),z)) for x,z in P],[V((s*x,-.968,z)) for x,z in P]])
    F=lambda p,d:[V((s*x,yf(x)-d,z-.014)) for x,z in p]
    L=[(.158,.592),(.315,.612),(.452,.664),(.470,.697),(.310,.660)]                      # narrow lamp, falls towards the middle
    G=[(.138,.572),(.318,.594),(.466,.652),(.488,.708),(.310,.678),(.138,.600)]
    loft('Graphite',[F(G,-.004),F(G,.006)]); loft('Lens',[F(L,.001),F(L,.014)])
    B=[(.128,.602),(.310,.672),(.492,.708),(.492,.7155),(.300,.7155),(.128,.655)]        # brow
    loft('Black',[F(B,-.009),F(B,.036)])
    K=[(.262,.545),(.366,.556),(.455,.640),(.443,.642),(.360,.571),(.262,.556)]          # light blade
    loft('Lens',[F(K,-.002),F(K,.008)])
    box('Safety',(s*.616,-.990,.585),(.016,.018,.046),0)
for i in range(4): loft('Graphite',[[V((x,y,z)) for x,z in((-w,z0),(w,z0),(w-.004,z0+.020),(-w+.004,z0+.020))] for y,w,z0 in((-1.062,.108,.500+i*.048),(-1.00,.108,.512+i*.048))])
box('Black',(0,-.985,.59),(.24,.055,.24),0)
# --- Bull bar: heavy tubes, only the outer hoops rise above the rack -------------
for s in SD:
    tube('Black',[(s*.095,-.78,.337),(s*.115,-.86,.330),(s*.135,-1.060,.375),(s*.135,-1.135,.445),(s*.135,-1.135,.600),(s*.115,-1.085,.665)],.027,6)
    tube('Black',[(s*.135,-1.135,.475),(s*.400,-1.110,.475),(s*.545,-1.078,.600),(s*.530,-1.064,.770),(s*.480,-.985,.836),(s*.364,-.918,.806)],.028,6)
    tube('Black',[(s*.400,-1.110,.475),(s*.300,-1.020,.400),(s*.115,-.93,.350)],.021,6)
    prism('Black',[(-1.150,.43),(-1.118,.40),(-1.06,.43),(-1.09,.62),(-1.150,.60)],s*.150,s*.166,'yz')
tube('Black',[(-.135,-1.135,.590),(.135,-1.135,.590)],.023,6); tube('Black',[(-.135,-1.135,.475),(.135,-1.135,.475)],.027,6)
box('Graphite',(0,-1.05,.425),(.19,.09,.07),.012); cyl('Nickel',(-.075,-1.098,.425),(.075,-1.098,.425),.022,8)
tube('Stop',[(0,-1.118,.418),(0,-1.150,.400),(.016,-1.150,.380),(0,-1.150,.362),(-.014,-1.150,.374)],.008,4)
# skid plate
loft('Graphite',[[V((x,y,z)) for x,z in((-w,z0),(w,z0),(w,z0+.014),(-w,z0+.014))] for y,z0,w in((-1.105,.415,.105),(-.90,.325,.095),(-.80,.310,.095),(-.70,.305,.15),(.70,.305,.15),(.93,.38,.12))])
# --- Chassis, engine, foot wells --------------------------------------------
box('Black',(0,0,.345),(.22,1.62,.05),0); box('Graphite',(0,.02,.44),(.27,.44,.20),.02)
for i in range(4): box('Graphite',(0,-.0775,.40+i*.036),(.33,.185,.014),0)
for s in SD:
    lathe('Graphite',[(0,0),(.090,0),(.090,.016),(.060,.036),(0,.036)],(s*.135,.12,.42),(s,0,0),8)
    # flank: black wedge, painted blade that points to the rear, accent slash
    loft('Black',[[V((s*x,y,z)) for x,z in((.06,zt),(.135,zt-.004),(xm,zt-.075),(xm-.03,zb),(.06,zb))] for y,zt,zb,xm in((-.42,.79,.50,.160),(-.24,.785,.52,.170),(-.02,.705,.50,.185),(.28,.70,.50,.200))])
    loft('Sand',[[V((s*x,y,z)) for y,z,x in((-.436,.782,.140),(-.22,.788,.150),(-.03,.700,.150),(.13,.652,.200),(-.06,.600,.200),(-.25,.570,.190),(-.2585,.6245,.180))],
                 [V((s*x,y,z)) for y,z,x in((-.430,.777,.168),(-.22,.774,.186),(-.03,.688,.206),(.10,.652,.216),(-.06,.610,.216),(-.25,.580,.216),(-.2585,.6245,.210))]])
    box('Black',(s*.335,.0,.310),(.27,.46,.022),0)
    for i in range(6): box('Graphite',(s*.335,-.165+i*.066,.3235),(.215,.024,.013),0)
    tube('Black',[(s*.46,-.245,.375),(s*.500,-.20,.328),(s*.500,.20,.328),(s*.46,.245,.375)],.019,6)
    for y in(-.15,.15): tube('Black',[(s*.10,y,.316),(s*.49,y,.322)],.012,4)
    for cy in(-AY,AY):          # A-arms, hub carrier, spring strut
        for z0,z1 in((.335,.345),(.415,.374)):
            for d in(-.10,.10): tube('Black',[(s*.10,cy+d,z0),(s*.315,cy+d*.14,z1)],.013,4)
        box('Graphite',(s*.325,cy,.351),(.035,.050,.055),0); cyl('Graphite',(s*.10,cy,.35),(s*.35,cy,.35),.017,6)
        x0,o=.176,-.070;     # rear struts stand in front of the axle, clear of the exhaust pot
        a,b=V((s*x0,cy+o,.385)),V((s*.165,cy+o*1.5,.745)); d=b-a
        cyl('Nickel',a,a+d*.9,.014,6); cyl('Graphite',a+d*.62,b,.026,6); cyl('Graphite',a+d*.10,a+d*.14,.042,8); cyl('Graphite',a+d*.76,a+d*.80,.042,8)
        fr=frame(d); n=5*6
        tube('Stop',[a+d*(.14+.62*i/n)+fr@V((.040*math.cos(2*math.pi*i/6),.040*math.sin(2*math.pi*i/6),0)) for i in range(n+1)],.0095,4)
# --- Seat: folded, not round ------------------------------------------------
loft('Black',[[V((x,y,z)) for x,z in((-w*.8,z0),(-w,z1-.045),(-w+.045,z1),(w-.045,z1),(w,z1-.045),(w*.8,z0))] for y,w,z0,z1 in((-.275,.080,.70,.806),(-.13,.115,.69,.790),(.06,.155,.68,.792),(.20,.185,.68,.820),(.41,.185,.70,.820),(.485,.140,.72,.807))])
for s in SD: loft('Graphite',[[V((s*x,y,z)) for x,z in((w-.045-.030,z1-.004),(w-.045-.022,z1+.0055),(w-.045-.010,z1+.0055),(w-.045-.004,z1-.004))] for y,w,z1 in((.06,.155,.792),(.20,.185,.820),(.41,.185,.820))])
box('Black',(0,.10,.61),(.23,.70,.20),0)
# --- Racks, top .836 ----------------------------------------------------------
for cy in(-.705,.735):
    w,l,c=.365,.2385,.055; z=.8225
    lp=[V((x,y)) for x,y in((-w+c,-l),(w-c,-l),(w,-l+c),(w,l-c),(w-c,l),(-w+c,l),(-w,l-c),(-w,-l+c))]; ed=[(lp[(i+1)%8]-lp[i]).normalized() for i in range(8)]
    def rim(i,d): u,q=[V((e.y,-e.x)) for e in(ed[i-1],ed[i])]; p=lp[i]+(u+q)*d/(1+u.dot(q)); return p.x,cy+p.y
    bm=bmesh.new(); rg=[[bm.verts.new((*rim(i,d),h)) for d,h in((-.0115,.809),(.0115,.809),(.0115,.836),(-.0115,.836))] for i in range(8)]     # square section
    for i in range(8):
        for j in range(4): bm.faces.new((rg[i][j],rg[i][(j+1)%4],rg[(i+1)%8][(j+1)%4],rg[(i+1)%8][j]))
    put('Black',bm)
    for i in range(6): box('Black',(0,cy-.180+i*.072,.8275),(.720,.036,.014),0)      # ends lie inside of the frame
    for x in(-.20,.20):
        box('Black',(x,cy,.815),(.022,.47,.014),0)
        for y in(-.14,.14): box('Black',(x,cy+y,.792),(.030,.040,.04),0)
# --- Steering --------------------------------------------------------------------
loft('Black',[[V((x,y,z)) for x,y in((-w,y0),(w,y0),(w*.75,y1),(-w*.75,y1))] for z,w,y0,y1 in((.775,.125,-.462,-.27),(.88,.075,-.415,-.285),(.945,.045,-.375,-.300))])
cyl('Black',(0,-.42,.74),(0,-.315,.985),.022,6)
group('QuadBar')
tube('Black',[(-.40,-.235,1.035),(-.30,-.262,1.035),(-.13,-.30,1.005),(-.08,-.312,.985),(.08,-.312,.985),(.13,-.30,1.005),(.30,-.262,1.035),(.40,-.235,1.035)],.015,6)
box('Graphite',(0,-.312,.990),(.12,.05,.042),0)
with at((0,-.335,1.045),(.62,0,0)):    # instrument pod, a cut wedge
    loft('Black',[[V((x*k,y*k,z)) for x,y in((-.060,-.055),(.060,-.055),(.098,.005),(.070,.060),(-.070,.060),(-.098,.005))] for z,k in((-.055,.54),(-.015,1),(.028,.94))])
    loft('Screen',[[V((x,y,z)) for x,y in((-.045,-.038),(.045,-.038),(.070,.004),(.052,.042),(-.052,.042),(-.070,.004))] for z in(.022,.0335)])
    loft('Lens',[[V((x,y,z)) for x,y in((-.040,.008),(.010,.008),(.022,.026),(-.034,.026))] for z in(.029,.0390)])
for s in SD:
    a,b=V((s*.30,-.262,1.035)),V((s*.45,-.222,1.035)); d=(b-a).normalized()
    lathe('Black',[(.0,0),(.027,0),(.027,.010),(.019,.013),(.021,.140),(.024,.143),(.024,.152),(0,.152)],a,d,8)
    p,e=V((s*.262,-.2705,1.0283)),V((s*.17,.038,.030)).normalized(); fw=(V((0,1,0))-e*e.y).normalized(); up=e.cross(fw)
    loft('Black',[[p+e*k+fw*i*.024+up*j*.025 for i,j in((-1,-1),(1,-1),(1,1),(-1,1))] for k in(-.028,.028)])      # switch block, square on the bar
    tube('Nickel',[(s*.262,-.305,1.037),(s*.31,-.328,1.034),(s*.44,-.292,1.032)],.007,4)
    # hand guard, a folded blade in front of the fingers
    loft('Black',[[V((s*x,y,z)) for y,z in((y0,z0),(y0-.012,zm),(y0+.010,z1),(y0+.022,z1),(y0,zm),(y0+.012,z0))] for x,y0,z0,zm,z1 in((.235,-.350,1.005,1.030,1.052),(.350,-.385,.975,1.030,1.085),(.475,-.330,.990,1.035,1.080))])
    tube('Black',[(s*.475,-.322,1.035),(s*.470,-.225,1.035),(s*.445,-.224,1.035)],.010,4)
    tube('Black',[(s*.255,-.285,1.05),(s*.285,-.315,1.125),(s*.365,-.345,1.175)],.009,4)
    with at((s*.405,-.345,1.185),(.06,0,-s*.16)):
        H=[(-.075,-.030),(.045,-.048),(.080,-.005),(.066,.042),(-.050,.048)]
        loft('Black',[[V((s*x*k,y,z*k)) for x,z in H] for y,k in((-.032,.55),(-.004,1),(.012,1))]); loft('Nickel',[[V((s*x*.86,y,z*.84)) for x,z in H] for y in(.008,.0175)])
group('Quad'); state['m']=M.Translation((0,0,DZ))
# --- Tail: slanted lamps, bumper, exhaust, hitch ------------------------------------
for s in SD:
    P=[(.100,.760),(.488,.760),(.500,.690),(.420,.585),(.100,.560)]; yb=lambda x:1.000-.05*(x-.1)
    loft('Black',[[V((s*x,yb(x),z)) for x,z in P],[V((s*x,.957,z)) for x,z in P]])
    L=[(.180,.628),(.330,.640),(.470,.690),(.476,.716),(.320,.672),(.180,.652)]
    loft('Stop',[[V((s*x,yb(x)+d,z)) for x,z in L] for d in(-.004,.012)])
    box('Safety',(s*.375,yb(.375)+.003,.622),(.055,.010,.018),0)
    tube('Black',[(s*.115,.90,.40),(s*.150,1.005,.42),(s*.340,1.005,.455),(s*.440,.985,.550),(s*.430,.965,.60)],.018,6)
box('Black',(0,.945,.655),(.21,.10,.20),0); box('Graphite',(0,1.000,.65),(.16,.012,.095),0)
tube('Black',[(-.150,1.005,.42),(.150,1.005,.42)],.018,6)
box('Graphite',(0,.975,.431),(.06,.17,.022),0); box('Graphite',(0,.90,.40),(.09,.06,.07),0)
BALL=(0,1.038,.47); ball('Nickel',BALL,.025,seg=8); cyl('Nickel',(0,1.038,.438),(0,1.038,.455),.014,8)
with at((.185,.83,.515),(-.10,0,0)):
    lathe('Graphite',[(0,-.18),(.036,-.18),(.056,-.15),(.056,.12),(.034,.175),(.026,.175),(.026,.13),(0,.13)],(0,0,0),(0,1,0),6)
tube('Nickel',[(.10,.25,.42),(.09,.34,.48),(.09,.56,.50),(.185,.665,.531)],.016,6)
W={n:dict(center=list(c),axis=[1,0,0],radius=R,width=.25) for n,c in HUB.items()}
deliver('Quad',dict(wheels=W,radius=R,width=.25,track=TX,axle=AY,axles=[-AY,AY],prefix='Quad',kind='Quad',chassis=dict(center=[0,0,.52]),
  seat=[0,.25,.77],mate=[0,-.705,.786],door=[.95,.1,0],
  steering=dict(mesh='QuadBar_',pivot=[0,-.42,.69],axis=[0,round(.105/math.hypot(.105,.245),5),round(.245/math.hypot(.105,.245),5)],range=[-46,46],grips=[[.375,-.242,.985],[-.375,-.242,.985]]),
  feet=[[.322,.028,.285],[-.322,.028,.285]],rackTop=.786,slots=[dict(point=[0,.735,.786],yaw=0)],hitch=[0,1.038,.42],recolor=['Quad_3855FA'],moving=['QuadBar_'],
  hulls=[[0,0,.505,.40,1.90,.50],[0,-.705,.75,1.10,.50,.07],[0,.735,.75,1.10,.50,.07],[0,-1.05,.55,.90,.18,.40]]))

"""OP_Sand: sanding place. Local origin = station centre (-31.95,-6)."""
from common import *
CX=-31.95; reset((CX,-6,0)); group('Sand0')
SX,SY,Z0=.56,-.16,.9425; HZ=Z0+.047   # sander centre, pad underside, hose axis
top(-.42,.84); rest(0,H-.001,.9288)
# Straight frame
for x in(-.33,.75):
    for sy in(-1,1):
        y=sy*.335; box('Steel',(x,y,.42),(.08,.08,.782),.007); box('Seal',(x,y,.014),(.10,.10,.028),0)
        if sy<0: [bolt((x,y+sy*.039,z),(0,sy,0),.011) for z in(.70,.64)]
    box('Steel',(x,0,.765),(.05,.60,.085),.005); box('Steel',(x,0,.165),(.04,.60,.06),.005)
for sy in(-1,1): box('Steel',(.21,sy*.335,.163),(1.02,.04,.06),.005)
box('Steel',(.21,.335,.765),(1.02,.05,.085),.005); shelf(-.30,.72)
# Blue apron with spare discs on hooks
box('Brand',(.21,-.352,.715),(.996,.024,.190),.006)
for i,k in enumerate(('Safety','OakDark','Nickel')):
    x=-.13+i*.175; cyl(k,(x,-.363,.712),(x,-.381,.712),.068,16)
    for a in range(6): t=a*math.pi/3; dot('Seal',(x+.040*math.cos(t),-.3818,.712+.040*math.sin(t)),(0,-1,0),.0085)
    cyl('Steel',(x,-.380,.712),(x,-.398,.712),.012,8)
box('Seal',(.555,-.363,.715),(.17,.012,.10),.004); box('Panel',(.555,-.369,.715),(.150,.012,.080),.004)   # switch plate
cyl('Safety',(.52,-.374,.715),(.52,-.390,.715),.020,12); cyl('Steel',(.59,-.374,.715),(.59,-.387,.715),.020,12)
# Extraction grille with the board being sanded
box('Panel',(SX,-.10,H+.002),(.42,.56,.010),.003)
for i in range(4):
    for sx in(-1,1):
        for j in range(5): dot('Seal',(SX+sx*(.122+.052*(i%2)),-.32+j*.105+(i//2)*.052,H+.0078),(0,0,1),.020,4,.009)
plank('OakLight',(SX-.0425,-.10,H+.024),(.082,.50,.034),.003,1); plank('Oak',(SX+.0425,-.10,H+.024),(.082,.50,.034),.003,1)
box('Brand',(SX,.168,H+.020),(.22,.030,.030),.005)
for s in(-1,1): cyl('Nickel',(SX+s*.07,.168,H+.034),(SX+s*.07,.168,H+.041),.011,8)
for x,y,r in((-.12,-.33,.010),(.13,-.02,.012),(.11,-.16,.008),(-.13,.05,.012),(-.115,-.09,.007),(.125,-.30,.009)): ball('OakLight',(SX+x,y,H+.007),r,(1.5,1.2,.5),4)
# Paper roll holder at the back
for x in(-.335,.255):
    box('Steel',(x,.335,H+.095),(.022,.05,.19),0); box('Steel',(x,.335,H+.004),(.06,.09,.010),.003)
cyl('Nickel',(-.355,.335,1.065),(.275,.335,1.065),.010,8)
for x in(-.360,.280): ball('Brand',(x,.335,1.065),.018,seg=8)
for i,(k,r) in enumerate((('Safety',.072),('OakDark',.060),('Nickel',.066))):
    x=-.225+i*.185; lathe(k,[(r-.006,-.075),(r,-.070),(r,.070),(r-.006,.075)],(x,.335,1.065),(1,0,0),14)
    cyl('Panel',(x-.0765,.335,1.065),(x+.0765,.335,1.065),.028,12)
    prism(k,[(.335-r+.0005,1.065),(.335-r+.0035,1.065),(.335-r-.006,.945),(.335-r-.009,.945)],x-.066,x+.066,'yz')
# Hose gallows behind the table
box('Steel',(.69,.495,1.025),(.05,.05,1.49),.006); box('Steel',(.69,.445,.60),(.05,.06,.05),0); box('Steel',(.69,.459,.855),(.09,.022,.07),0)
box('Steel',(.325,.495,1.757),(.77,.036,.036),.005); beam('Steel',(.665,.495,1.55),(.50,.495,1.745),.035,.026,0)
for x in(-.057,.717): box('Brand',(x,.495,1.757),(.022,.046,.046),0)
def hose(k,pts,r,bend,step=.030,seg=8):
    p=fillet(pts,bend,7); L=[0]
    for a,b in zip(p,p[1:]): L.append(L[-1]+(b-a).length)
    n=int(L[-1]/step)|1; q=[]; j=0
    for i in range(n+1):
        s=L[-1]*i/n
        while j<len(p)-2 and L[j+1]<s: j+=1
        q.append(p[j].lerp(p[j+1],(s-L[j])/max(L[j+1]-L[j],1e-9)))
    kit.tube(k,q,r,seg,radii=[r if i%2 else r*.84 for i in range(n+1)])
cyc=(-.69,.05)
hose('Seal',[(SX,.450,HZ),(SX,.500,HZ),(SX,.495,1.66),(-.06,.495,1.66),(-.36,.40,1.52),(-.42,.155,1.285),(-.53,.155,1.285)],.031,.17,.044,7)
for x in(.33,.02):
    cyl('Nickel',(x-.012,.495,1.66),(x+.012,.495,1.66),.038,12); box('Nickel',(x,.495,1.718),(.016,.010,.046),0)
cyl('Nickel',(SX,.4975,1.286),(SX,.4975,1.314),.038,12); box('Nickel',(.632,.4975,1.30),(.070,.014,.020),0)
# Sleeve: the hose of the sander slides inside it
lathe('Brand',[(.0325,0),(.040,-.012),(.046,-.010),(.041,.012),(.041,.200),(.0325,.200)],(SX,.255,HZ),(0,1,0),16,True)
box('Steel',(.655,.449,HZ),(.114,.044,.034),0)
# Dust collector: drum on castors, cyclone, motor
with at((*cyc,0)):
    for sx in(-1,1):
        for sy in(-1,1): cyl('Seal',(sx*.135-.014,sy*.135,.035),(sx*.135+.014,sy*.135,.035),.034,8); box('Steel',(sx*.135,sy*.135,.082),(.05,.05,.030),0)
    cyl('Steel',(0,0,.092),(0,0,.122),.225,20,b_=.006)
    lathe('Panel',[(.200,.120),(.210,.130),(.210,.600),(.200,.612)],(0,0,0),(0,0,1),20)
    for z in(.20,.545): cyl('Steel',(0,0,z-.014),(0,0,z+.014),.2165,20)
    cyl('Steel',(0,0,.608),(0,0,.650),.224,20,b_=.008)
    for a in(.9,2.6,4.1,5.6):
        with at((0,0,0),(0,0,a)): box('Safety',(.227,0,.612),(.016,.034,.075),0)
    box('Seal',(0,-.2115,.372),(.085,.020,.270),.006); box('OakLight',(0,-.2165,.315),(.058,.014,.125),0)   # level window
    lathe('Panel',[(.060,.648),(.060,.70),(.165,1.12),(.165,1.150)],(0,0,0),(0,0,1),20)
    cyl('Steel',(0,0,.690),(0,0,.722),.071,16)
    lathe('Brand',[(.165,1.140),(.172,1.146),(.172,1.385),(.165,1.392)],(0,0,0),(0,0,1),20)
    cyl('Steel',(0,0,1.390),(0,0,1.415),.182,20,b_=.005)
    lathe('Steel',[(.105,1.412),(.105,1.500),(.085,1.525),(.03,1.532)],(0,0,0),(0,0,1),16)
    box('Brand',(.110,.105,1.285),(.100,.084,.090),.008); cyl('Steel',(.150,.105,1.285),(.190,.105,1.285),.039,12)
    for a in(-math.pi/2,math.pi/2+.5,math.pi-.2):   # struts from drum lid to cyclone
        c,s=math.cos(a),math.sin(a); beam('Steel',(c*.185,s*.185,.645),(c*.176,s*.176,1.16),.022,.022,0)
output()
# Supply: sawn slats and legs, stacked crosswise on the shelf
group('Sand0Supply'); z=.2125
for u in(-.05,.21,.47): plank('OakDark',(u,0,z+.0105),(.035,.46,.021),.003,1)
for l in range(3):
    zz=z+.021+l*.058
    for j in range(5):
        d=kit.rnd.uniform(-.014,.014); plank(('OakLight','Oak','OakDark')[(j*2+l)%3],(.21+d,-.196+j*.098,zz+.018),(.74,.092,.036),.004 if l==2 else 0,0)
    if l<2:
        for u in(-.05,.21,.47): plank('OakDark',(u,0,zz+.047),(.030,.46,.0215),.003,1)
zz=z+.021+2*.058+.0362
for j in range(4): plank(('Oak','OakLight')[j%2],(.10+kit.rnd.uniform(-.01,.01),-.10+j*.060,zz+.0225),(.44,.045,.045),.004,0)
# Random orbit sander
group('Sand0Tool')
with at((SX,SY,Z0)):
    cyl('Safety',(0,0,0),(0,0,.004),.074,20); cyl('Seal',(0,0,.0035),(0,0,.015),.077,20,b_=.003)
    lathe('Brand',[(.062,.014),(.070,.022),(.070,.040),(.056,.066),(.045,.080),(.044,.094)],(0,0,0),(0,0,1),20)
    lathe('Seal',[(.043,.092),(.054,.100),(.057,.113),(.050,.128),(.030,.137),(.0,.139)],(0,0,0),(0,0,1),20)
    box('Steel',(0,-.056,.056),(.040,.030,.022),.004); box('Safety',(0,-.0715,.057),(.020,.006,.010),.002)
    cyl('Steel',(0,.045,.047),(0,.140,.047),.0265,12)
    hose('Seal',[(0,.132,.047),(0,.330,.047),(0,.520,.047)],.0255,0,.026)
assert MAT
if True:
    d=[0,1,0]; g=(SX,SY,Z0+.125)
    finish('Sand','plot',8000,dict(
      collision=[dict(name='Sand0',center=[CX+.21,-5.97,.47],size=[1.26,.86,.94],yaw=0),dict(name='Sand0Extractor',center=[CX-.69,-5.95,.76],size=[.46,.46,1.52],yaw=0),dict(name='Sand0Output',center=[CX+1.84,-6,.37],size=[1.80,.58,.74],yaw=0)],
      goods=goods(CX),
      motion=dict(space='plot',Sand0Tool=dict(type='stroke',rest=P(CX,(SX,SY,Z0)),restNote='Modelllage = Mitte des Hubs, Punkt = Mitte Schleifteller unten',direction=d,directionRoblox=rbx(d),range=[-.07,.07],amplitude=.07,
        gripRight=P(CX,g),gripNote='Handflaeche von oben auf den Knauf, wandert mit dem Hub'),leftHand=P(CX,(-.30,-.32,H+.002)),stand=P(CX,(.14,-.60,0)),lookAt=[0,1,0]),
      replaces=[]))

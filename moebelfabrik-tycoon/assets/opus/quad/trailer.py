"""OP-01 trailer for the quad, later stage. Local frame: origin on z = 0 below the coupling ball,
drawbar towards -Y, tyres stand on z = 0.07 like the quad's.
blender -b --factory-startup -t 2 --python-exit-code 1 -P trailer.py"""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,__file__.replace('\\','/').rsplit('/',1)[0])
from common import *
reset()
Y0,Y1=.66,2.26; YM=(Y0+Y1)/2; W=.50; F=.52; H=.27     # deck 1.60 x 1.00, floor top, side height
AX=YM+.06; WX=.655; WZ=.32
HUB=dict(TrailerL=(WX,AX,WZ),TrailerR=(-WX,AX,WZ))
for n,c in HUB.items(): wheel(n,c,(.78,.81,.81),24,12,True)
group('Trailer')
# deck boards over a steel frame
for i in range(6): box('Plank',(-W+(i+.5)/6,YM,F-.012),(1/6-.007,Y1-Y0,.024),.003)
for s in(-1,1):
    box('Black',(s*(W-.03),YM,F-.052),(.06,Y1-Y0,.055),0)
    box('Black',(s*.17,YM,F-.052),(.05,Y1-Y0-.1,.055),0)
for y in(Y0+.03,YM,Y1-.035): box('Black',(0,y,F-.054),(2*W-.13,.06,.050),0)
# side walls with posts and top rail, blue stripe as its own mesh
for s in(-1,1):
    x=s*(W+.0125)
    box('Sand',(x,YM-.008,F+H/2-.02),(.021,Y1-Y0,H+.03),.004)
    for y in(Y0+.02,Y0+.54,Y1-.54,Y1-.021): box('Black',(s*(W+.034),y,F+H/2-.03),(.026,.042,H+.075),.005)
    tube('Black',[(x,Y0-.02,F+H+.012),(x,Y1-.004,F+H+.012)],.0165,8)
    box('Brand',(s*(W+.0235),YM,F+H*.70),(.006,Y1-Y0-.09,.05),0)
    for y in(Y0+.28,Y1-.28): # lashing rings
        tube('Nickel',[(s*(W+.021),y-.03,F+.10),(s*(W+.040),y-.025,F+.085),(s*(W+.040),y+.025,F+.085),(s*(W+.021),y+.03,F+.10)],.0055,5)
# headboard
box('Sand',(0,Y0-.012,F+H/2-.02),(2*W+.010,.021,H+.03),.004); tube('Black',[(-W-.012,Y0-.012,F+H+.012),(W+.012,Y0-.012,F+H+.012)],.0165,8)
box('Brand',(0,Y0-.0235,F+H*.70),(2*W-.10,.006,.05),0)
# axle, leaf springs, mudguards
cyl('Graphite',(-WX+.07,AX,WZ),(WX-.07,AX,WZ),.024,10)
for s in(-1,1):
    x=s*(W-.05)
    loft('Graphite',[[V((x-.022,y,z)),V((x+.022,y,z)),V((x+.022,y,z+.018)),V((x-.022,y,z+.018))] for y,z in((AX-.28,F-.10),(AX-.14,WZ+.045),(AX,WZ+.026),(AX+.14,WZ+.045),(AX+.28,F-.10))])
    for y in(AX-.275,AX+.275): box('Graphite',(x,y,F-.09),(.05,.03,.05),0)
    box('Graphite',(x,AX,WZ+.012),(.065,.09,.05),.004)
    G=[]; r=.285
    for i in range(11):
        a=math.radians(-78+156*i/10); G.append([V((s*q,AX+(r-d)*math.sin(a),WZ+(r-d)*math.cos(a))) for q,d in((.545,0),(.600,0),(.720,0),(.752,.010),(.766,.028))])
    sheet('Black',G,.006)
    for y in(AX-.12,AX+.12): cyl('Black',(s*.50,y,WZ+.245),(s*.60,y,WZ+.245),.009,6)
# A-frame drawbar and coupler
box('Black',(0,.41,.445),(.055,.62,.05),.006)
for s in(-1,1): tube('Black',[(s*.012,.20,.443),(s*(W-.06),Y0+.06,.443)],.020,6)
loft('Graphite',[[V((x*k,y,z)) for x,z in((-.036,.462),(-.030,zt),(.030,zt),(.036,.462))] for y,zt,k in((-.043,.500,.70),(-.02,.512,1),(.05,.512,1),(.16,.498,.95))],b_=.003)
cyl('Graphite',(0,0,.462),(0,0,.476),.0345,12)
tube('Nickel',[(0,.055,.508),(0,.075,.535),(0,.17,.548)],.008,6); tube('Stop',[(0,.165,.5475),(0,.215,.554)],.0115,6)
# jockey wheel, swung up
cyl('Nickel',(.075,.40,.40),(.075,.40,.66),.015,8); cyl('Graphite',(.075,.40,.42),(.075,.40,.58),.022,8); box('Graphite',(.045,.40,.455),(.05,.05,.045),0)
tube('Nickel',[(.075,.40,.655),(.075,.40,.675),(.13,.40,.675),(.13,.40,.715)],.006,5)
box('Graphite',(.075,.40,.375),(.040,.03,.06),0); cyl('Black',(.060,.40,.335),(.090,.40,.335),.045,14,b_=.006)
# rear lamps under the deck, side markers
box('Black',(0,Y1-.012,F-.115),(2*W,.022,.075),.004)
for s in(-1,1):
    box('Stop',(s*.40,Y1+.001,F-.115),(.13,.012,.042),.003); box('Safety',(s*.305,Y1+.001,F-.115),(.04,.012,.042),.003)
    box('Safety',(s*(W+.0235),Y0+.10,F+.05),(.008,.05,.025),0)
# tailgate: own group, closed; turns about the hinge below its lower edge
group('TrailerGate'); HG=(0,Y1+.024,F-.026)
box('Sand',(0,Y1+.0125,F+H/2+.004),(2*W-.03,.020,H-.012),.004)
for s in(-1,1):
    box('Black',(s*(W-.035),Y1+.026,F+H/2+.004),(.045,.014,H-.004),.004)
    box('Nickel',(s*(W-.035),Y1+.036,F+H-.045),(.022,.012,.05),.003); cyl('Nickel',(s*(W-.035),Y1+.036,F+H-.03),(s*(W-.085),Y1+.036,F+H-.03),.005,6)
    box('Nickel',(s*.28,Y1+.0275,F+.022),(.05,.010,.07),0); cyl('Nickel',(s*.28-.035,HG[1],HG[2]),(s*.28+.035,HG[1],HG[2]),.010,8)
tube('Black',[(-W+.01,Y1+.0145,F+H+.012),(W-.01,Y1+.0145,F+H+.012)],.0145,8)
box('Brand',(0,Y1+.0245,F+H*.70),(2*W-.13,.006,.05),0)
deliver('OP_Trailer',(0,0,0),'local',dict(
  wheels={n:dict(center=list(c),axis=[1,0,0],tyreRadius=.25,width=.19) for n,c in HUB.items()},
  coupling=[0,0,.47],plotPositionWest=[-19,-13.962,0],deck=dict(center=[0,YM,F],size=[2*W,Y1-Y0]),
  tailgate=dict(meshes='TrailerGate_*',hinge=list(HG),axis=[1,0,0],open=170,note='open turns the top edge backwards (+Y) and down'),
  recolor=['Trailer_3855FA','TrailerGate_3855FA'],
  collision=[dict(name=n,center=c,size=s,yaw=0) for n,c,s in(('Deck',[0,YM,F-.04],[1.05,1.62,.08]),('SideL',[W+.02,YM,F+H/2],[.05,1.62,H]),('SideR',[-W-.02,YM,F+H/2],[.05,1.62,H]),('Front',[0,Y0-.012,F+H/2],[1,.03,H]),('Gate',[0,Y1+.02,F+H/2],[1,.03,H]),('Drawbar',[0,.36,.445],[.08,.7,.06]))],
  replaces=[]),'OP_Trailer.glb','Trailer.blend','manifest-trailer.json')

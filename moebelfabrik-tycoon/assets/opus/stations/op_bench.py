"""OP_Bench: workbench and output table, plot frame. Local origin of this file = bench centre (-36,-6)."""
from lib import *
reset((-36,-6,0)); H=.90; F=-.40   # F: front edge of the top; the vise handle ends at y=-.47
group('Cut0')
# Top: staves with shadow joints, end caps, apron with a flush vise jaw, tool well at the back
z=H-.045; tone=['Oak','OakLight','Oak','Oak','OakLight','Oak']
box('OakDark',(0,-.045,H-.054),(1.49,.60,.07),0)             # dark core seen through the joints
for i in range(5): w=.1205; plank(tone[i],(0,-.342+w/2+i*w,z),(1.50,w-.005,.09),.004,0)
plank('OakLight',(-.21,F+.0275,z),(1.08,.052,.09),.004,0); plank('OakLight',(.709,F+.0275,z),(.082,.052,.09),.004,0)
for s in(-1,1): plank('OakDark',(s*.796,-.0685,z),(.088,.663,.094),.006,1)
plank('Oak',(0,.36,H-.075),(1.60,.19,.022),.002,0); plank('OakDark',(0,.457,H-.045),(1.68,.026,.094),.005,0)
for s in(-1,1): plank('OakDark',(s*.827,.353,H-.045),(.026,.178,.094),.005,1)
for x in(.38,.52,.66): cyl('Seal',(x,-.285,H-.004),(x,-.285,H+.0008),.0105)
# Rest for the goods: strips between the straps, top 1 mm below the wood
rest=(-.275,-.125,0,.125,.275)
def strips(cx,z0,z1):
    for x in rest: box('Seal',(cx+x,0,(z0+z1)/2),(.036 if abs(x)>.2 else .044,.37,z1-z0),.003,1,1)
strips(0,H-.001,.9288)
# Steel frame
for sx in(-1,1):
    for sy in(-1,1):
        x,y=sx*.70,sy*.345
        box('Steel',(x,y,.42),(.09,.09,.782),.007); box('Seal',(x,y,.014),(.112,.108,.028),.007)
        for z_ in(.70,.64): bolt((x,y+sy*.044,z_),(0,sy,0),.011)
    box('Steel',(sx*.70,0,.765),(.05,.61,.085),.005); box('Steel',(sx*.70,0,.165),(.04,.61,.06),.005)
for sy in(-1,1): box('Steel',(0,sy*.345,.163),(1.32,.04,.06),.005)
box('Steel',(0,.345,.765),(1.32,.05,.085),.005); box('Steel',(.47,-.335,.755),(.39,.05,.065),.005)
for i in range(5): box('Panel',(0,-.264+i*.132,.2012),(1.30,.126,.022),.004)
# Drawer cabinet: closed carcass hung under the top between the left legs, fronts sit inside its frame
x0,x1,z0,z1,yf,yb=-.656,.285,.585,.811,-.372,.30; t=.022
box('Steel',((x0+x1)/2,(yf+yb)/2,z0+t/2),(x1-x0-.002,yb-yf-.002,t),.004); box('Steel',((x0+x1)/2,(yf+yb)/2,z1-t/2-.001),(x1-x0-.002,yb-yf-.002,t),.004)
for x in(x0+t/2,(x0+x1)/2,x1-t/2): box('Steel',(x,(yf+yb)/2,(z0+z1)/2),(t,yb-yf-.003,z1-z0-.012),.003)
box('Steel',((x0+x1)/2,yb-.012,(z0+z1)/2),(x1-x0-.006,.02,z1-z0-.01),0)
wd=(x1-x0-3*t)/2; hd=z1-z0-2*t
for x in(x0+t+wd/2,x1-t-wd/2):
    box('Seal',(x,yf+.030,(z0+z1)/2),(wd+.004,.01,hd+.004),0)     # dark gap behind the front
    box('Brand',(x,yf+.014,(z0+z1)/2-.001),(wd-.012,.022,hd-.012),.005)
    tube('Nickel',[(x-.075,yf+.006,.70),(x-.075,yf-.024,.70),(x+.075,yf-.024,.70),(x+.075,yf+.006,.70)],.0065,6,.012,2)
# Vise: outer jaw flush with the apron, screw boss and handle in front
plank('OakDark',(.50,F+.024,.812),(.30,.05,.172),.008,0); plank('OakDark',(.50,F+.078,.775),(.30,.05,.075),.004,0)
for x in(.405,.595): cyl('Nickel',(x,F-.006,.775),(x,F+.10,.775),.012)
cyl('Steel',(.50,F-.012,.775),(.50,F+.004,.775),.034,12); cyl('Nickel',(.50,-.459,.775),(.50,F,.775),.017,12)
cyl('Nickel',(.41,-.455,.775),(.59,-.455,.775),.008)
for x in(.41,.59): ball('Brand',(x,-.455,.775),.015,seg=8)
# Sawing place at the left end: bench hook, lath with a started cut
SX=-.57; Y0=-.10
plank('OakDark',(SX,-.02,H+.0065),(.42,.20,.015),.002,0); plank('Oak',(SX,.066,H+.024),(.42,.028,.022),.003,0)
for a,b in((-.215,-.003),(.003,.20)): plank('OakLight',(SX+(a+b)/2,.014,H+.039),(b-a,.07,.05),.003,0)
box('Oak',(SX,.014,H+.026),(.008,.062,.022),0)
for i,(u,v) in enumerate(((0,0),(-.028,-.012),(.030,-.018),(.006,-.034),(-.050,-.040),(.055,-.052),(-.015,-.065))): ball('OakLight',(SX+u,-.150+v,H+.001),.010-.0008*i,(1.4,1,.5),5)
# Right end: try square and pencil; tool well: chisels and mallet
with at((.44,.14,H-.0005),(0,0,-.30)):
    plank('OakDark',(0,-.03,.012),(.028,.17,.024),.003,1); box('Nickel',(.118,.045,.012),(.225,.034,.003),0)
with at((.62,-.13,H+.0055),(0,0,.75)): cyl('Safety',(-.075,0,0),(.06,0,0),.0065,6); kit.cyl('OakLight',(.06,0,0),(.082,0,0),.0065,6,.001)
with at((.50,.355,H-.018)):
    cyl('Oak',(-.25,0,0),(.05,0,0),.0145,8); cyl('OakDark',(.09,-.070,0),(.09,.070,0),.045,12,b_=.006)
for i in range(3):
    with at((-.60+.02*i,.305+i*.048,H-.0505),(0,0,.04*(i-1))):
        cyl('Brand',(-.075,0,0),(.02,0,0),.0125,8); box('Nickel',(.085,0,-.002),(.13,.012+.006*i,.005),0)
# Output table, y within +-.29
OX=1.81; 
for sx in(OX-.80,OX+.80):
    for sy in(-.235,.235): box('Steel',(sx,sy,.347),(.06,.06,.665),.005); box('Seal',(sx,sy,.012),(.078,.078,.024),.006)
    box('Steel',(sx,0,.165),(.035,.44,.045),.004)
for sy in(-.235,.235): box('Steel',(OX,sy,.65),(1.56,.04,.06),.004)
box('Steel',(OX,0,.163),(1.60,.035,.04),.004)
box('Panel',(OX,0,.7085),(1.86,.57,.063),.010,2)
for c in(-.605,0,.605): box('Brand',(1.85+c,-.2855,.7085),(.53 if c else .62,.009,.032),.003)
strips(1.85,.739,.7688)
for i,(c,wx) in enumerate(((-.605,.54),(0,.634),(.605,.54))):   # Slot1 stays free for the goods at x=-34.15
    x=1.85+c; group(f'Cut0Slot{i}'); wy=.436; h=.030 if i!=1 else .024
    for s in(-1,1): box('Steel',(x+s*(wx/2-.006),0,.7407+h/2),(.012,wy,h),.002); box('Steel',(x,s*(wy/2-.006),.7407+h/2-.001),(wx-.02,.012,h-.002),.002)
    if i==1: continue
    box('Seal',(x,0,.7429),(wx-.022,wy-.022,.004),0)
    for j in range(3): plank(('Oak','OakLight','Oak')[j],(x-.19+j*.105,0,.7555),(.100,.37,.024),.003,1)  # seat staves
    for j in range(3): plank(('OakLight','Oak','OakLight')[j],(x-.19+j*.105,0,.776),(.060,.33,.017),.003,1)
    for j in range(3): plank(('OakDark','Oak','OakDark')[j],(x+.128+j*.046,0,.7625),(.040,.38,.038),.003,1)
# Material supply on the lower shelf, same place and outer size as before
group('Cut0Supply'); from op_goods import bundle
bundle((0,0,.297),'Large')
# Moving hand saw. Teeth stay above the hook in every phase of the stroke.
group('Cut0Tool'); TILT=.12
with at((SX,Y0,H+.072),(-TILT,0,0)):
    n=22; y0,y1=.32,-.13; teeth=[]
    for i in range(n): y=y0+(y1-y0)*i/n; teeth+=[(y,0),(y+(y1-y0)/n*.5,-.0075)]
    prism('Nickel',teeth+[(-.13,0),(-.13,.125),(.315,.052)],-.0015,.0015,'yz')
    out=[(-.115,.140),(-.105,.03),(-.135,-.012),(-.19,-.022),(-.238,.0),(-.225,.05),(-.232,.095),(-.262,.128),(-.235,.160),(-.175,.156)]
    inn=[(-.142,.108),(-.138,.045),(-.155,.022),(-.182,.018),(-.196,.036),(-.190,.06),(-.196,.095),(-.195,.112),(-.180,.124),(-.160,.122)]
    t=.0125; R=lambda P,h:[V((h,a,b)) for a,b in P]
    mid=lambda f:[(a[0]*(1-f)+b[0]*f,a[1]*(1-f)+b[1]*f) for a,b in zip(out,inn)]
    rings=[R(out,-t*.5),R(out,t*.5),R(mid(.25),t),R(mid(.75),t),R(inn,t*.5),R(inn,-t*.5),R(mid(.75),-t),R(mid(.25),-t)]
    loft('Brand',rings+[rings[0]],cap=False)
    for z_ in(.05,.10): cyl('Nickel',(-.0150,-.122,z_),(.0150,-.122,z_),.007,8)
if True:
    d=[0,math.cos(TILT),-math.sin(TILT)]
    finish('Bench','plot',8500,dict(
     collision=[dict(name='Cut0',center=[-36,-6,.45],size=[1.68,.94,.90],yaw=0),dict(name='Cut0Output',center=[-34.19,-6,.37],size=[1.86,.58,.74],yaw=0)],
     sockets=dict(Bench=dict(center=[-36,-6,1.01],clear=[.58,.38,.168]),Output=dict(center=[-34.15,-6,.85],clear=[.62,.38,.168]),SupplyCenter=[-36,-6,.297]),
     motion=dict(Cut0Tool=dict(type='stroke',direction=[round(x,5) for x in d],directionRoblox=[0,round(d[2],5),round(-d[1],5)],amplitude=.06,space='plot',rest='Modelllage = Mitte des Hubs')),
     replaces=['West_Cut0_Oak','West_Cut0_Panel','West_Cut0_Steel','West_Cut0_Nickel','West_Cut0_Brand','West_Cut0Tool_Brand','West_Cut0Tool_Nickel','West_Cut0Tool_Steel']+[f'West_Cut0{g}_{k}' for g in('Supply','Slot0','Slot1','Slot2') for k in('Oak','OakDark','Steel')]))

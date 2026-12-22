"""OP_Asm: assembly place. Local origin = station centre (-27.90,-6)."""
from common import *
CX=-27.90; reset((CX,-6,0)); group('Asm0')
DX=.57; DZ=1.128      # screwdriver axis
top(-.80,.84); rest(0,H-.001,.9288)
# Trestle frame: splayed legs, cross tie
for x in(-.68,.72):
    for sy in(-1,1):
        beam('Steel',(x,sy*.355,.02),(x,sy*.215,.812),.085,.085,.007); box('Seal',(x,sy*.357,.014),(.110,.125,.028),0)
        if sy<0: bolt((x,sy*.2805,.70),(0,sy,.17),.013)
    box('Steel',(x,0,.775),(.062,.56,.070),.005); box('Steel',(x,0,.165),(.045,.60,.06),.005)
for sy in(-1,1): box('Steel',(.02,sy*.305,.163),(1.38,.04,.055),.005)
box('Steel',(.02,.20,.775),(1.36,.05,.070),.005)
shelf(-.65,.69,.2012,-.285,.285,4)
box('Brand',(.02,-.338,.780),(1.50,.022,.058),.005)
for s in(-1,1): box('Steel',(.02+s*.70,-.306,.780),(.05,.06,.045),0)
# Stool clamp: two posts beside the free place, spindles press on the seat edge
for s in(-1,1):
    x=s*.350
    box('Steel',(x,0,H+.006),(.075,.20,.014),.004); box('Steel',(x,0,1.150),(.048,.060,.480),.006)
    for y in(-.075,.075): bolt((x,y,H+.0125),(0,0,1),.011)
    beam('Steel',(x,.080,H+.012),(x,.030,1.10),.020,.030,0)
    box('Brand',(x,0,1.352),(.074,.082,.090),.008)
    cyl('Nickel',(s*.205,0,1.352),(s*.440,0,1.352),.0135,8)
    cyl('Brand',(s*.193,0,1.352),(s*.210,0,1.352),.030,12); cyl('Seal',(s*.1835,0,1.352),(s*.194,0,1.352),.034,12)
    cyl('Steel',(s*.430,0,1.352),(s*.458,0,1.352),.022,10)
    cyl('Nickel',(s*.444,0,1.287),(s*.444,0,1.417),.0075,8)
    for z in(1.287,1.417): cyl('Safety',(s*.444,0,z-.013),(s*.444,0,z+.013),.0155,8)
# Work holder with a stool side: the screw sits in front of the bit
box('Steel',(.655,.045,H+.006),(.290,.150,.014),.004)
for x in(DX,.74): plank('Oak',(x,.020,H+.163),(.042,.040,.300),.004,2)
plank('OakLight',(.655,.020,DZ),(.127,.026,.052),.003,0); plank('OakLight',(.655,.020,DZ-.13),(.127,.022,.034),.003,0)
box('Brand',(.655,.066,H+.066),(.235,.050,.108),.006)
for x in(.535,.775): box('Brand',(x,.044,H+.040),(.022,.090,.056),.005)
kit.cyl('Nickel',(DX,.002,DZ),(DX,-.0065,DZ),.0125,8); kit.cyl('Nickel',(DX,.002,DZ-.13),(DX,-.0045,DZ-.13),.0105,8)
kit.cyl('Nickel',(.74,.002,DZ),(.74,-.0045,DZ),.0105,8); kit.cyl('Nickel',(.74,.002,DZ-.13),(.74,-.0045,DZ-.13),.0105,8)
# Charger with spare battery at the back right
box('Steel',(.69,.255,H+.030),(.150,.130,.062),.008); box('Seal',(.69,.255,H+.0625),(.086,.100,.008),.002); box('Brand',(.69,.255,H+.090),(.078,.112,.050),.007); box('Safety',(.69,.187,H+.034),(.060,.010,.016),.003)
# Screw magazine: back board with two rows of open bins
for x in(-.74,.78): box('Steel',(x,.465,1.18),(.050,.050,1.04),.006); box('Steel',(x,.440,.80),(.056,.09,.050),0)
box('Panel',(.02,.470,1.335),(1.47,.018,.530),.004)
box('Brand',(.02,.465,1.640),(1.62,.062,.056),.006)
N=6; bw=.222; fill=[]
for r,z in enumerate((1.115,1.365)):
    box('Steel',(.02,.4545,z+.112),(1.45,.016,.026),.003)
    for i in range(N):
        x=.02+(i-(N-1)/2)*.240; k='Safety' if (i+r)%3==1 else 'Brand'
        with at((x,.446,z),(-.10,0,0)):   # front lip towards -Y
            t=.006; d=.180; h=.125
            for s in(-1,1): prism(k,[(0,0),(-d,0),(-d-.012,.052),(-.075,.080),(-.055,h),(0,h)],s*(bw/2-t/2)-t/2,s*(bw/2-t/2)+t/2,'yz')
            box(k,(0,-d/2,t/2+.0004),(bw-2*t,d-.002,t),0); box(k,(0,-t/2-.0004,h/2),(bw-2*t+.002,t,h-.002),0)
            prism(k,[(-d+.0008,.001),(-d+t,.001),(-d+t-.012,.051),(-d-.0112,.051)],-bw/2+t-.002,bw/2-t+.002,'yz')
            dot('Panel',(0,-d-.0072,.028),(0,-1,-.23),.040,4,.012)
            fill.append((state['m'].copy(),(i+r*2)%4))
output()
# Supply: fasteners in the bins, seats, legs and rails on the shelf
group('Asm0Supply'); old=state['m']
for m,c in fill:
    state['m']=m; R=kit.rnd.uniform
    if c==2:      # dowels
        for j in range(5): u=-.072+j*.036; cyl(('Oak','OakLight')[j%2],(u,-.160,.028+.012*(j%2)),(u+R(-.006,.006),-.030,.034+.012*(j%2)),.0155,5)
    else:
        k=('Nickel','Steel',0,'Nickel')[c]; loft(k,[[V((sx*a,-.092+sy*b,q)) for sx,sy in((-1,-.6),(-.6,-1),(.6,-1),(1,-.6),(1,.6),(.6,1),(-.6,1),(-1,.6))] for a,b,q in((.100,.078,.008),(.098,.076,.030),(.050,.036,.052))])
        for j in range(4):
            p=V((R(-.065,.065),-.092+R(-.045,.045),.044)); kit.cyl('Nickel' if c!=3 else 'Seal',p,p+V((R(-.012,.012),R(-.012,.012),.016)),.013,5)
state['m']=old; z=.2125
for n in range(3):    # seats
    zz=z+n*.0365
    for j in range(4): plank(('Oak','OakLight')[(j+n)%2],(-.38+.006*(n%2),-.135+j*.09,zz+.018),(.36,.0875,.0355),.005 if n==2 else 0,0)
for l,m in enumerate((5,4,3)):   # legs
    for j in range(m): plank(('Oak','OakDark','OakLight')[(j+l)%3],(.06,-.115+j*.049+l*.0245,z+.0222+l*.0445),(.42,.044,.044),.004 if l==2 or j in(0,m-1) else 0,0)
for l in range(3):    # rails, with a steel tray around them
    for j in range(6): plank(('OakLight','Oak')[(j+l)%2],(.47,-.118+j*.047,z+.0225+l*.0285),(.27,.040,.028),.003,0)
box('Steel',(.47,0,z+.004),(.326,.330,.0072),.002)
for s in(-1,1): box('Steel',(.47,s*.161,z+.030),(.317,.010,.0585),.002); box('Steel',(.47+s*.155,0,z+.0295),(.010,.313,.057),.002)
# Cordless screwdriver, stands on its battery and slides 1.5 mm above the wood
group('Asm0Tool')
with at((DX,0,0)):
    b=H+.0015
    box('Seal',(0,-.300,b+.024),(.078,.128,.048),.007); box('Brand',(0,-.300,b+.0555),(.070,.116,.017),.004)
    box('Safety',(0,-.3645,b+.026),(.040,.004,.014),0)
    loft('Seal',[[V((sx*wx,y0+sy*wy,q)) for sx,sy in((-.6,-1),(.6,-1),(1,-.6),(1,.6),(.6,1),(-.6,1),(-1,.6),(-1,-.6))] for y0,q,wx,wy in((-.303,b+.060,.022,.031),(-.300,b+.090,.019,.026),(-.292,b+.150,.020,.028),(-.288,DZ-.012,.023,.034))])
    box('Safety',(0,-.258,DZ-.052),(.016,.018,.032),.004)
    ax=(0,1,0)
    lathe('Brand',[(.024,-.372),(.035,-.362),(.039,-.330),(.039,-.235),(.036,-.215)],(0,0,DZ),ax,16)
    for q in(-.350,-.338): cyl('Seal',(0,q-.003,DZ),(0,q+.003,DZ),.0405,16)
    lathe('Steel',[(.036,-.216),(.036,-.190),(.030,-.186)],(0,0,DZ),ax,16)
    lathe('Seal',[(.026,-.188),(.028,-.180),(.028,-.150),(.013,-.126)],(0,0,DZ),ax,12)
    kit.cyl('Nickel',(0,-.128,DZ),(0,-.058,DZ),.0065,6); kit.cyl('Nickel',(0,-.059,DZ),(0,-.044,DZ),.0065,6,.0035)
d=[0,1,0]
finish('Asm','plot',8000,dict(
  collision=[dict(name='Asm0',center=[CX+.02,-5.97,.47],size=[1.64,.86,.94],yaw=0),dict(name='Asm0Bins',center=[CX+.02,-5.62,1.30],size=[1.62,.24,.74],yaw=0),dict(name='Asm0Output',center=[CX+1.84,-6,.37],size=[1.80,.58,.74],yaw=0)],
  goods=goods(CX),
  motion=dict(space='plot',Asm0Tool=dict(type='stroke',rest=P(CX,(DX,-.044,DZ)),restNote='Modelllage = hinterer Umkehrpunkt, Punkt = Bitspitze',direction=d,directionRoblox=rbx(d),range=[0,.036],amplitude=.018,
    spinAxis=d,gripRight=P(CX,(DX,-.297,H+.120)),gripNote='Pistolengriff, wandert mit dem Hub'),leftHand=P(CX,(-.28,-.32,H+.002)),stand=P(CX,(.15,-.72,0)),lookAt=[0,1,0]),
  replaces=[]))

"""OP_Pack: packing table with foam roll and carton blanks, plot frame. File origin = station centre (-19.80,-6)."""
from common import *
O=(-19.80,-6,0); H=.90; Y0,Y1=-.485,.505
def blank(w,h,flap=.105,n=4,g=.012):
    "Outline of a folding carton blank in xz, slots between the flaps on both long sides"
    xs=[-w/2+w*i/n for i in range(1,n)]; top=[]
    for x in xs: top+=[(x-g/2,h),(x-g/2,h-flap),(x+g/2,h-flap),(x+g/2,h)]
    bot=[(x,h-z) for x,z in reversed(top)]
    return [(-w/2,h)]+top+[(w/2,h),(w/2,0)]+bot+[(-w/2,0)]
def tape(c,axis=(0,0,1),r=.052,w=.048):
    a=V(axis)*w; ring('Tape',V(c)-a/2,.036,r,w,axis,14); ring('Carton',V(c)-a/2-V(axis)*.0008,.030,.0375,w+.0016,axis,10)
def build():
    reset(O); group('Pack0'); base(H,Y0,Y1)
    z=H-.0225; tone=['OakLight','Oak','Oak','OakLight','Oak','OakDark','Oak']
    box('OakDark',(0,0,H-.042),(1.58,.95,.03),0)
    for i in range(7): w=(Y1-Y0)/7; plank(tone[i],(0,Y0+w*(i+.5),z),(1.60,w-.005,.045),.004,0)
    for s in(-1,1): plank('OakDark',(s*.819,(Y0+Y1)/2,H-.024),(.034,Y1-Y0,.050),.006,1)
    strips(0,H-.001,.9288)
    # Drawer row
    box('Steel',(0,-.26,H-.135),(1.34,.37,.165),.004)
    for i in(-1,0,1):
        x=i*.436; box('Seal',(x,-.4455,H-.135),(.420,.004,.142),0); box('Brand',(x,-.453,H-.135),(.406,.018,.128),.005)
        tube('Nickel',[(x-.065,-.460,H-.12),(x-.065,-.482,H-.12),(x+.065,-.482,H-.12),(x+.065,-.460,H-.12)],.0065,6,.010,2)
    # Gantry for the foam roll
    RZ,RY=1.70,.300
    for s in(-1,1):
        x=s*.775; box('Steel',(x,.440,H+.485),(.055,.055,.975),.006); box('Steel',(x,.440,H+.006),(.105,.105,.014),.003)
        for u in(-.036,.036): bolt((x+u,.440-.036,H+.012),(0,0,1),.008)
        box('Steel',(x,.352,RZ-.034),(.036,.150,.036),.004)
        prism('Steel',[(.416,1.50),(.416,1.655),(.31,1.655)],x-.008,x+.008,'yz')
        prism('Brand',[(RY-.045,RZ-.045),(RY+.045,RZ-.045),(RY+.045,RZ+.026),(RY+.021,RZ+.026),(RY+.021,RZ+.0),(RY-.021,RZ+.0),(RY-.021,RZ+.026),(RY-.045,RZ+.026)],x-.024,x+.024,'yz')
    box('Steel',(0,.440,1.862),(1.61,.062,.050),.005); cyl('Nickel',(-.82,RY,RZ+.0205),(.82,RY,RZ+.0205),.019,12)
    # Upright rack for the blanks at the back
    for y in(.358,.489): box('Steel',(0,y,H+.055),(1.22,.012,.105),.003)
    box('Steel',(0,.4235,H+.005),(1.22,.125,.012),0)
    for s in(-1,1): box('Steel',(s*.612,.4235,H+.090),(.014,.145,.178),.003)
    box('Brand',(0,.3505,H+.055),(1.06,.006,.050),.002)
    # Stand for the tape dispenser, cutter
    G=(.50,-.40,1.02); ry=G[1]+.075
    box('Steel',(G[0],ry,H+.006),(.110,.080,.014),.003); box('Steel',(G[0],ry,H+.056),(.040,.034,.094),.003)
    box('Seal',(G[0],ry,H+.1065),(.046,.040,.010),.002)
    for s in(-1,1): box('Steel',(G[0]+s*.046,ry,H+.075),(.007,.050,.135),.002)
    box('Steel',(G[0],ry,H+.090),(.092,.030,.012),0)
    with at((-.45,-.36,H+.0085),(0,0,.35)): box('Brand',(0,0,0),(.125,.024,.016),.005); box('Nickel',(.080,0,0),(.045,.014,.002),0); box('Seal',(.02,0,.0085),(.030,.010,.005),.001)
    output()
    group('Pack0Supply')
    prof=[(.040,0),(.142,0)]; n=7; L=1.10       # ribbed foam roll
    for i in range(n): u=L*i/n; d=L/n; prof+=[(.146,u+.12*d),(.146,u+.88*d),(.139,u+d)]
    kit.lathe('Panel',prof+[(.040,L)],(-L/2,RY,RZ+.0205),(1,0,0),18,True)
    for s in(-1,1):
        for r in(.075,.112): ring('Nickel',(s*(L/2+.0004)-.001,RY,RZ+.0205),r-.004,r+.004,.002,(1,0,0),18)
        ring('Carton',(s*(L/2-.02)-.024,RY,RZ+.0205),.0205,.0415,.048,(1,0,0),10)
    prism('Panel',[(.1605,1.700),(.1545,1.700),(.150,1.60),(.155,1.545),(.161,1.545),(.156,1.60)],-.50,.50,'yz')
    for i,(w,h,dx) in enumerate(((1.02,.43,0),(1.10,.47,.02),(1.06,.51,-.03),(1.14,.55,.01))):
        y=.380+i*.027
        with at((dx,0,H+.0115)): prism('Carton',blank(w,h),y-.006,y+.006,'xz')
        if i==0:
            for q in(h-.1095,.1095): box('OakDark',(dx,y-.0062,H+.0115+q),(w-.02,.0030,.004),0)
            for j in(-1,0,1): box('OakDark',(dx+j*w/4,y-.0062,H+.0115+(h+.02)/2),(.004,.0016,h-.24),0)
    for i in range(4):   # flat bundle on the shelf
        with at((.006*((i*2)%3-1),.02+.005*(i%2),.2128+i*.0245),(0,0,.012*((i*3)%4-1.5))): flat(.92,.52,.0225)
    for u in(-.27,.27):
        box('Brand',(u,.0225,.3137),(.030,.568,.003),0)
        for s in(-1,1): box('Brand',(u,.0225+s*.281,.2625),(.0296,.003,.0985),0)
    tape((-.62,-.22,H+.0255)); tape((-.615,-.215,H+.0758))
    group('Pack0Tool')
    with at(G):
        tape((0,.075,.045),(1,0,0)); kit.cyl('Brand',(-.036,.075,.045),(.0275,.075,.045),.0295,14); kit.cyl('Steel',(.027,.075,.045),(.031,.075,.045),.020,10)
        prism('Steel',[(-.020,-.012),(.060,-.012),(.150,-.018),(.176,-.006),(.176,.020),(.150,.030),(.120,.075),(.090,.082),(.055,.078),(-.018,.026)],-.0345,-.0305,'yz')
        loft('Brand',[[V((sx*a-.006,y+sy*.018,z)) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))] for y,z,a in((-.004,.020,.017),(-.012,-.040,.015),(-.024,-.090,.017))],True,.006)
        box('Steel',(-.018,.000,.010),(.030,.034,.028),.003)
        cyl('Seal',(-.030,.166,.002),(.026,.166,.002),.0155,12); cyl('Nickel',(-.036,.166,.002),(.030,.166,.002),.006,8)
        prism('Nickel',[(-.026,.040),(.024,.040)]+[(.024-.05*i/8,.030-(.006 if i%2 else 0)) for i in range(9)],.170,.1725,'xz')
        box('Steel',(-.0165,.160,.037),(.032,.022,.004),.001)
        prism('Tape',[(.118,.071),(.120,.073),(.158,.0185),(.156,.0165)],-.0235,.0235,'yz')
    c=lambda n,x,y,z: dict(name=n,center=world(O,[sum(a)/2 for a in(x,y,z)]),size=[round(a[1]-a[0],4) for a in(x,y,z)],yaw=0)
    finish('Pack','plot',8000,dict(
        collision=[c('Pack0',(-.84,.84),(Y0,Y1),(0,H)),c('Pack0Output',(.88,2.74),(-.29,.29),(0,.74)),c('Pack0Back',(-.80,.80),(.35,.50),(H,1.89))],
        motion=dict(Pack0Tool=motion(O,G,(-.006,-.014,-.045),(-.44,0,.08),(0,0,1),.08,(-.30,-.44,H+.01),'Erst um lift anheben, dann seitlich vor die Ware. Hub senkrecht an der Vorderseite des Kartons.',roller=world(O,V(G)+V((0,.1815,.002))))),
        goods=goods(O),replaces=[]))
def flat(w,d,t):
    "Blank lying flat, slots in both long edges"
    kit.prism('Carton',[(x,z-d/2) for x,z in blank(w,d,.12)],0,t,'xy')

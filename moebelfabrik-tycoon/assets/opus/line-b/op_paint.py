"""OP_Paint: spray booth with turntable, plot frame. File origin = station centre (-23.85,-6)."""
from common import *
O=(-23.85,-6,0); H=.86; Y0,Y1=-.485,.535
def can(c,r,h,k,open_=False):
    x,y,z=c; s=12; e=r-.012
    kit.lathe('Nickel',[(r,0),(r,h),(e,h),(e,h-.008)],c,(0,0,1),s); kit.cyl(k,(x,y,z+h*.16),(x,y,z+h*.80),r+.0025,s)
    if open_: kit.cyl(k,(x,y,z+h-.009),(x,y,z+h-.004),e-.0008,s)
    else: kit.cyl(k,(x,y,z+h-.009),(x,y,z+h-.0045),r*.5,8)
def build():
    reset(O); group('Paint0'); base(H,Y0,Y1)
    # Top: staves behind a hose slot in the front edge
    z=H-.0225; tone=['Oak','OakLight','Oak','OakDark','Oak','OakLight','Oak']; S0,S1=-.02,.57
    box('OakDark',(0,.075,H-.040),(1.58,.90,.03),0)
    for i in range(7): w=.92/7; plank(tone[i],(0,-.385+w*(i+.5),z),(1.60,w-.005,.045),.004,0)
    plank('OakLight',(0,-.4605,z),(1.60,.045,.045),.004,0)
    for a,b in((-.80,S0),(S1,.80)): plank('Oak',((a+b)/2,-.4115,z),(b-a,.047,.045),.003,0)
    for s in(-1,1): plank('OakDark',(s*.819,(Y0+Y1)/2,H-.024),(.034,Y1-Y0,.050),.006,1)
    for y in(-.4325,-.3905): box('Seal',((S0+S1)/2,y,H-.006),(S1-S0-.006,.011,.016),.002)       # brush lips
    for y in(-.4395,-.3835): box('Seal',((S0+S1)/2,y,H-.086),(S1-S0+.02,.008,.080),0)
    box('Seal',((S0+S1)/2,-.4115,H-.128),(S1-S0+.024,.070,.008),0)
    # Front fascia with gauge
    box('Steel',(0,-.452,H-.125),(1.34,.022,.150),.004)
    box('Brand',(-.115,-.4665,H-.125),(1.03,.012,.112),.004)
    kit.lathe('Nickel',[(.047,0),(.050,.008),(.043,.014)],(.525,-.462,H-.125),(0,-1,0),18); kit.cyl('Panel',(.525,-.470,H-.125),(.525,-.4775,H-.125),.040,18)
    with at((.525,-.4785,H-.125),(0,.7,0)): box('Lack',(0,0,.010),(.005,.002,.036),0)
    for i in range(5):
        a=-2.1+i*1.05; box('Steel',(.525+.031*math.sin(a),-.478,H-.125+.031*math.cos(a)),(.005,.0018,.005),0)
    # Turntable
    box('Steel',(0,-.005,H+.004),(.66,.62,.010),.003)
    for s in(-1,1): box('Steel',(s*.3275,-.005,H+.0106),(.012,.632,.022),.003); box('Steel',(0,-.005+s*.311,H+.0103),(.64,.012,.021),.003)
    kit.lathe('Steel',[(.13,0),(.13,.010),(.075,.018),(.060,.042)],(0,0,H+.008),(0,0,1),20)
    kit.lathe('Nickel',[(.262,0),(.275,.006),(.275,.017),(.270,.0215)],(0,0,H+.042),(0,0,1),28)
    ring('Seal',(0,0,H+.062),.205,.260,.0068,seg=28); ring('Seal',(0,0,H+.062),.050,.092,.0068,seg=14)
    for i,(x,y,r) in enumerate(((-.27,-.245,.017),(-.235,-.272,.010),(.262,-.262,.013))): kit.ball('Lack',(x,y,H+.0092),r,(1,1,.16),6)
    # Booth: side sheets with edge profile, extraction box, pleated filter
    P=[(-.10,H),(-.10,1.12),(.16,1.62),(.385,1.62)]
    def off(d):
        out=[]
        for i,p in enumerate(P):
            ns=[]
            for a,b in((i-1,i),(i,i+1)):
                if a>=0 and b<len(P): u=(V(P[b])-V(P[a])).normalized(); ns.append(V((-u.y,u.x)))
            m=sum(ns,V((0,0))).normalized(); out.append(tuple(V(p)+m*d/m.dot(ns[0])))
        return out
    for s in(-1,1):
        x=s*.70; prism('Brand',[(-.0995,H+.001)]+P[1:3]+[(.381,1.6195),(.381,H+.001)],min(x-s*.009,x+s*.009),max(x-s*.009,x+s*.009),'yz')
        prism('Steel',off(.012)+off(-.012)[::-1],x-.018,x+.018,'yz')
        box('Steel',(x,.15,H+.012),(.040,.456,.0236),.003)
        for y in(.0,.30): bolt((x+s*.0185,y,H+.014),(s,0,0),.008)
    box('Steel',(0,.460,1.265),(1.46,.146,.808),.008)                                    # box behind
    fx,z0,z1=.655,.925,1.565
    for s in(-1,1): box('Steel',(s*(fx+.0125),.362,(z0+z1)/2),(.032,.056,z1-z0+.06),.004)
    for q in(z0-.014,z1+.014): box('Steel',(0,.362,q),(2*fx,.054,.030),.004)
    n=19; pts=[]; w=2*(fx-.002)/n
    for i in range(n): pts+=[(-fx+.002+w*i,.384),(-fx+.002+w*(i+.5),.345)]
    pts.append((fx-.002,.384)); prism('Panel',pts+[(fx-.002,.3885),(-fx+.002,.3885)],z0,z1,'xy')
    for q in(1.14,1.35): box('Nickel',(0,.341,q),(2*fx,.005,.007),0)
    box('Steel',(0,.310,1.625),(1.36,.156,.030),.005); box('Lens',(0,.285,1.606),(1.10,.040,.010),.002)
    # Fan on top: scroll housing, motor and outlet pipe
    fc=(-.18,.455,1.850); R=.165
    kit.cyl('Panel',(fc[0],.385,fc[2]),(fc[0],.525,fc[2]),R,20); kit.lathe('Steel',[(R+.008,0),(R+.008,.014)],(fc[0],.448,fc[2]),(0,1,0),20)
    box('Panel',(fc[0]+R-.062,.455,1.945),(.124,.138,.19),.006); box('Steel',(fc[0],.455,1.678),(.20,.120,.030),.004)
    kit.cyl('Steel',(fc[0],.3865,fc[2]),(fc[0],.370,fc[2]),.085,16); kit.cyl('Brand',(fc[0],.371,fc[2]),(fc[0],.285,fc[2]),.060,14,b_=.008)
    px=fc[0]+R-.062; box('Steel',(px,.455,2.044),(.150,.150,.012),.002)
    kit.cyl('Nickel',(px,.455,2.048),(px,.455,2.30),.058,14)
    for q in(2.055,2.19): kit.cyl('Nickel',(px,.455,q),(px,.455,q+.018),.066,14)
    kit.cyl('Seal',(px,.455,2.299),(px,.455,2.3012),.050,14)
    # Pressure tank on the shelf, fixed line up to the slot
    tz=.36; tx=.33
    kit.lathe('Safety',[(.03,0),(.085,.012),(.115,.05),(.115,.41),(.085,.448),(.03,.46)],(tx-.23,.02,tz),(1,0,0),14)
    for u in(-.13,.13): box('Steel',(tx+u,.02,.232),(.030,.19,.044),.004); kit.cyl('Steel',(tx+u-.012,.02,tz),(tx+u+.012,.02,tz),.1185,14)
    kit.cyl('Nickel',(tx,.02,tz+.10),(tx,.02,tz+.155),.018,10); kit.cyl('Brand',(tx,.02,tz+.150),(tx,.02,tz+.180),.034,12)
    tube('Seal',[(tx+.015,.02,tz+.135),(tx+.12,.02,tz+.135),(tx+.12,-.36,tz+.135),(tx+.12,-.4115,tz+.20),(tx+.12,-.4115,H-.13)],.010,6,.05,2)
    # Cradle for the gun
    G=(.36,-.41,1.07); cy=G[1]+.060
    box('Steel',(G[0],cy+.004,H+.005),(.090,.055,.012),.003)
    prism('Steel',[(G[0]-.030,H+.008),(G[0]+.030,H+.008),(G[0]+.012,H+.09),(G[0]+.030,G[2]-.032),(G[0]+.030,G[2]+.010),(G[0]+.0195,G[2]+.010),(G[0]+.0195,G[2]-.018),(G[0]-.0195,G[2]-.018),(G[0]-.0195,G[2]+.010),(G[0]-.030,G[2]+.010),(G[0]-.030,G[2]-.032),(G[0]-.012,H+.09)],cy-.006,cy+.006,'xz')
    output()
    group('Paint0Supply')
    for x,y,k in((-.53,-.14,'Lack'),(-.33,-.14,'Safety'),(-.13,-.14,'Lack'),(-.43,.08,'Brand'),(-.23,.08,'Lack')): can((x,y,.2125),.080,.185,k)
    can((-.43,-.03+.055,.3995+.0005),.068,.150,'Safety')
    can((-.585,-.27,H+.0005),.055,.125,'Lack',True); can((-.455,-.33,H+.0005),.045,.100,'Safety')
    group('Paint0Tool')
    with at(G):
        cyl('Nickel',(0,-.03,0),(0,.085,0),.0155,12); kit.lathe('Steel',[(.020,0),(.026,.006),(.026,.018),(.012,.030)],(0,.078,0),(0,1,0),12); kit.cyl('Nickel',(0,.105,0),(0,.115,0),.006,8)
        prism('Brand',[(-.056,-.020),(.046,-.020),(.046,.017),(.030,.026),(-.040,.026),(-.056,.014)],-.017,.017,'yz')
        loft('Brand',[[V((sx*.0145,y+sy*.019,z)) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))] for y,z in((-.030,-.015),(-.036,-.065),(-.046,-.112))],True,.005)
        cyl('Nickel',(0,-.046,-.108),(0,-.046,-.128),.011,10); cyl('Nickel',(0,-.054,.004),(0,-.066,.004),.010,8)
        prism('Nickel',[(.020,-.018),(.028,-.018),(.014,-.055),(.018,-.082),(.011,-.084),(.005,-.054)],-.007,.007,'yz')
        kit.cyl('Nickel',(0,.012,.022),(0,.012,.040),.012,10); kit.lathe('Lack',[(.014,0),(.040,.024),(.040,.088)],(0,.012,.036),(0,0,1),14)
        kit.lathe('Steel',[(.043,0),(.043,.012),(.012,.017)],(0,.012,.122),(0,0,1),14)
        tube('Seal',[(0,-.046,-.120),(0,-.046,-.172),(.150,0,-.135),(.150,0,-.300)],.0105,8,.05,4)
    c=lambda n,x,y,z: dict(name=n,center=world(O,[sum(a)/2 for a in(x,y,z)]),size=[round(a[1]-a[0],4) for a in(x,y,z)],yaw=0)
    table=c('Paint0',(-.84,.84),(Y0,Y1),(0,H)); out=c('Paint0Output',(.88,2.74),(-.29,.29),(0,.74))
    finish('Paint','plot',8000,dict(
        collision=[table,out,c('Paint0Booth',(-.72,.72),(-.112,Y1),(H,1.67))],
        collisionExact=[table,out,c('Paint0Back',(-.73,.73),(.334,Y1),(H,1.67)),c('Paint0SheetL',(-.72,-.68),(-.112,.334),(H,1.632)),c('Paint0SheetR',(.68,.72),(-.112,.334),(H,1.632))],
        collisionNote='collision: Kabine als ein Quader, Aussenflaechen wie Bleche und Rueckwand. collisionExact: Bleche und Rueckwand einzeln, Innenraum frei. Nur eine der beiden Listen verwenden.',
        motion=dict(Paint0Tool=motion(O,G,(0,-.036,-.065),(-.32,0,.06),(1,0,0),.16,(-.30,-.46,H+.01),'Erst um lift anheben, dann seitlich zur Mitte des Hubs. Schlauchende bleibt im Schlitz verdeckt.',nozzle=world(O,V(G)+V((0,.115,0))),
            turntable=dict(center=world(O,(0,0,.929)),axis=[0,0,1],note='Teller ist rund, es genuegt, die Ware zu drehen'))),
        goods=goods(O),replaces=[]))

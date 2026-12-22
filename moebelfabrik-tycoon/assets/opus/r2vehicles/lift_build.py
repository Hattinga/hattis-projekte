"""OP_Lift, electric fork lift. Front -Y, origin on the ground in the middle of the body.  bash run.sh lift_build.py"""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
ME=Path(__file__).resolve().parent; sys.path[:0]=[str(ME.parent/'vehicles')]
import common; from common import *
common.here=ME
r4=lambda c:[round(float(x),4) for x in c]
def bx(n,lo,hi): return dict(name=n,center=r4([(a+b)/2 for a,b in zip(lo,hi)]),size=r4([b-a for a,b in zip(lo,hi)]),yaw=0)
def span(k,lo,hi,r=0,seg=1): box(k,[(a+b)/2 for a,b in zip(lo,hi)],[abs(b-a) for a,b in zip(lo,hi)],r,seg)
def beam(k,a,b,w,d,r=0): loft(k,[[V((p[0]+sx*w/2,p[1]+sy*d/2,p[2])) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))] for p in(a,b)],b_=r)
MF=-.88                       # front plane of mast and front wheels
HEEL=MF-.17; TIP=HEEL-1.25    # front face of the fork shanks, fork tips
FX,FW=.225,.10                # fork centre and width: fits both sides of the pallet
S=(0,.14,.80); TRAVEL=2.10; REST=.070
def lift():
    reset(); hub=dict(LiftWheelLFront=((.43,-.62,.26),.26,.19),LiftWheelRFront=((-.43,-.62,.26),.26,.19),LiftWheelLBack=((.40,.50,.21),.21,.16),LiftWheelRBack=((-.40,.50,.21),.21,.16))
    for n,(c,r,w) in hub.items(): wheel(n,c,r+.012,w,seg=16,N=0)   # without tread blocks the tyre ends 12 mm lower
    group('Lift'); Y='Safety'
    # frame, floor, battery box, hood
    span('Black',(-.30,-.74,.11),(.30,.30,.50)); span('Graphite',(-.315,-.60,.505),(.315,-.06,.55)); span('Graphite',(-.50,-.285,.508),(.50,-.06,.547))
    for i in range(3): span('Black',(-.27,-.36+i*.09,.549),(.27,-.32+i*.09,.556))
    for m in(False,True):
        with at(mirror=m):
            loft(Y,[[V((x,-.62-q*math.cos(t),.26+q*math.sin(t))) for x,q in((.325,.313),(.545,.313),(.545,.338),(.325,.338))] for t in[math.radians(a) for a in(40,65,90,115,140,165)]])
            span('Graphite',(.30,-.29,.20),(.49,.17,.27),.01); span('Black',(.32,-.27,.268),(.47,.15,.276))              # step
            span(Y,(.30,-.29,.27),(.33,.20,.51))
            loft(Y,[[V((x,y,z)) for x,z in((0,.50),(.50,.50),(.50,h-.05),(.45,h),(0,h))] for y,h in((-.06,.70),(-.05,.72),(.46,.72))],b_=0)
            # counterweight with wheel recess
            box('Stop',(.36,.868,.70),(.07,.018,.10),0); box('Lens',(.27,.868,.70),(.07,.018,.10),0)
            # overhead guard
            beam('Black',(.475,-.50,.585),(.455,-.36,2.08),.050,.060); beam('Black',(.455,.66,.93),(.44,.44,2.08),.050,.060)
            span('Black',(.43,-.40,2.08),(.485,.50,2.13)); span(Y,(.486,-.37,2.088),(.494,.47,2.122))
            box('Black',(.455,-.475,1.88),(.10,.06,.10),.012); lathe('Lens',[(.040,0),(.030,.012),(0,.016)],(.455,-.505,1.88),(0,-1,0),8)
            # mast rail with chain
            span('Graphite',(.240,MF,.055),(.300,MF+.095,2.62),.008); span('Nickel',(.262,MF-.0025,.075),(.278,MF+.02,2.60))
            span('Black',(.085,MF+.045,.10),(.110,MF+.060,2.53)); cyl('Black',(.070,MF+.052,2.53),(.125,MF+.052,2.53),.045,10)
            cyl('Nickel',(.23,-.70,.80),(.23,-.47,.46),.018,6)                                                                  # tilt cylinder
    loft(Y,[[V((x,y,z)) for x,z in((-w,.46),(w,.46),(w,h-.10),(w-.09,h),(-w+.09,h),(-w,h-.10))] for y,w,h in((.46,.50,.98),(.70,.50,.98),(.83,.46,.94),(.87,.42,.88))])
    span('Graphite',(-.205,.30,.13),(.205,.80,.47)); span('Black',(-.22,.860,.53),(.22,.880,.61)); span('Black',(-.24,.52,.96),(.24,.72,.992),.010)
    for i in range(3): span('Black',(-.20,.862,.71+i*.045),(.20,.874,.733+i*.045))
    for y in(-.38,-.19,0,.19,.38): span('Black',(-.435,y+.05-.018,2.092),(.435,y+.05+.018,2.120))
    for z in(.16,1.32,2.575): span('Graphite',(-.27,MF+.095,z-.04),(.27,MF+.135,z+.04))
    cyl('Graphite',(0,MF+.055,.10),(0,MF+.055,1.36),.036,10); cyl('Nickel',(0,MF+.055,1.36),(0,MF+.055,2.52),.024,8); span('Black',(-.13,MF+.035,2.49),(.13,MF+.075,2.545))
    lathe('Wait',[(.050,0),(.050,.055),(.030,.085),(0,.090)],(.30,.38,2.13),(0,0,1),10)
    # dash, steering wheel, levers
    loft('Black',[[V((x,y,z)) for y,z in((-.60,.55),(-.47,.55),(-.43,.94),(-.47,1.02),(-.58,1.03))] for x in(-.27,.27)],b_=.012)
    n=V((0,math.cos(.95),math.sin(.95))); c=V((0,-.275,1.135)); q=frame(n); cyl('Black',c-n*.03,V((0,-.47,.985)),.020,8)
    tube('Black',[c+q@V((.150*math.cos(t),.150*math.sin(t),0)) for t in[2*math.pi*i/14 for i in range(14)]],.014,5,closed=True); lathe('Black',[(0,-.025),(.04,-.025),(.042,.005),(0,.012)],c,n,8)
    for a in(0,2.09,4.19): tube('Black',[c-n*.006,c+q@V((.150*math.cos(a+1.57),.150*math.sin(a+1.57),0))],.011,4)
    for i in range(3): x=-.235+i*.045; cyl('Nickel',(x,-.50,1.02),(x,-.465,1.12),.006,5); ball('Stop' if i==0 else 'Black',(x,-.465,1.125),.016,seg=6)
    # seat
    span('Black',(-.27,-.07,.72),(.27,.40,.80),.022,2); loft('Black',[[V((x,y,z)) for y,z in((.33,.76),(.29,.80),(.355,1.22),(.385,1.25),(.43,1.24),(.42,.76))] for x in(-.25,.25)],b_=.014)
    # carriage, backrest, forks
    group('LiftFork'); z0=REST-.040
    for a,b in((.09,.17),(.41,.49)): span('Graphite',(-.40,HEEL+.047,a),(.40,HEEL+.100,b),.006)
    for s in(-1,1):
        span('Graphite',(s*.200,HEEL+.100,.09),(s*.232,MF+.085,.49)); span('Graphite',(s*.330,HEEL+.052,.17),(s*.370,HEEL+.095,.41))
        for z in(.15,.43): cyl('Nickel',(s*.232,MF+.048,z),(s*.2375,MF+.048,z),.030,8)
        span('Black',(s*.405,HEEL+.050,.12),(s*.440,HEEL+.085,1.12))
        x=s*FX; h=FW/2
        loft('Steel',[[V((x+sx*w,y,z)) for sx,z in((-1,a),(1,a),(1,b),(-1,b))] for y,w,a,b in((HEEL+.045,h,z0,REST),(HEEL-.95,h,z0,REST),(TIP+.02,h*.78,z0+.014,REST-.006),(TIP,h*.60,z0+.018,REST-.010))])
        span('Steel',(x-h,HEEL,REST-.002),(x+h,HEEL+.045,.52)); span('Steel',(x-h,HEEL+.045,.47),(x+h,HEEL+.09,.51))
    span('Black',(-.440,HEEL+.050,1.12),(.440,HEEL+.085,1.155)); 
    for x in(-.27,-.09,.09,.27): span('Black',(x-.011,HEEL+.055,.49),(x+.011,HEEL+.080,1.12))
    ps=[.264,.186]
    deliver('Lift',dict(wheels={n:dict(center=r4(c),axis=[1,0,0],radius=r,width=w) for n,(c,r,w) in hub.items()},steer='Hinterräder, geprüft bis 30 Grad',
      anchors=dict(seat=dict(point=r4(S),forward=[0,-1,0],note='Oberkante Sitz unter der Hüfte'),hands=dict(L=r4((.150,-.275,1.135)),R=r4((-.150,-.275,1.135)),note='Lenkradkranz; L = +X'),lever=r4((-.19,-.465,1.12)),feet=dict(L=[.14,-.26,.556],R=[-.14,-.26,.556]),exit=[.95,.05,0]),
      fork=dict(group='LiftFork',axis=[0,0,1],travel=[0,TRAVEL],top=REST,bottom=round(z0,4),heel=round(HEEL,4),tip=round(TIP,4),x=FX,width=FW,
        load=[0,round(HEEL-1.02,4),0],contact=dict(long=.122,short=.100),
        note='load = Palettenmitte vor dem Ursprung, gleich auf Lkw, Boden und Regal. Einfahren bei Hub = Palettenunterkante, Palette hebt ab Hub + contact - top. long = Einfahrt in die 1,2-m-Seite, short = in die 0,8-m-Seite'),
      mast=dict(front=MF,top=2.62),collision=[bx('Body',(-.52,-.88,.10),(.52,.87,.98)),bx('Guard',(-.50,-.55,.98),(.50,.68,2.13)),bx('Mast',(-.31,-.88,.98),(.31,-.74,2.62))],replaces=[]))
lift()
for k,n in sorted(tally.items(),key=lambda t:-t[1])[:12]: print('  ',k,n)

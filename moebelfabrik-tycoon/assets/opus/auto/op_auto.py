"""OP_Auto: automatic table line, pallets, link belt and office. World = plot frame of docs/design/R101.md."""
from common import *
T=lambda x,y=Y,rot=0: at((x,y,0),(0,0,rot))
BEAM=1.80     # parked height of the beam that carries the tool
def gantry(g):
    "Rails, beam and carriage. <g>Beam goes up and down, <g>Head also moves along x. OP01Motion drives both."
    for s in(-1,1): C('Nickel',(s*1.055,.50,.775),(s*1.055,.50,1.945),.022,10)
    with own(g+'Beam'):
        B('Steel',-1.02,1.02,.465,.535,BEAM-.045,BEAM+.045)
        for s in(-1,1): B('Steel',s*1.055-.045,s*1.055+.045,.455,.545,BEAM-.075,BEAM+.075)
    with own(g+'Head'): B('Brand',-.11,.11,.36,.462,BEAM-.07,BEAM+.07,.008)
def saw():
    g='TSaw0'; cx=CX['Saw']; group(g)
    with T(0): rollers(WOUT+.075,-3.4); legs((-3.6,-5.1,-6.55),fl=YARD); rollers(cx+1.30,WIN-.075); legs((-7.75,-9.3,-10.85))
    B('Orange',-3.40,-3.37,Y-.44,Y+.44,.79,.93); hatch(Y)
    solid(g,-5.13,Y,3.46,.9,.93); solid(g,-9.28,Y,3.84,.9,.93); solid(g,-14.5,Y,1.5,.9,.93)
    with T(cx):
        belt(-2.745,1.295,arrows=(-.6,-2.25)); legs((-2.1,-2.62)); shell(g,cx,spare=.36,glass=-.60)
        # Blade guard: raised blue hood, open to the front
        for s in(-1,1): B('Brand',s*.33-.03,s*.33+.03,-.985,.62,1.885,2.22)
        B('Brand',-.367,.367,-.99,.625,2.20,2.255,.012); B('Brand',-.31,.31,.575,.612,1.93,2.21); B('Orange',-.34,.34,-.998,-.98,2.215,2.24)
        B('Panel',-.355,.355,.60,.95,1.94,2.02)
        # Saw head: blade beside the belt drive, motor behind the wood
        gantry(g); z=1.64
        with own(g+'Head'):
            C('Orange',(0,.10,z+.15),(0,.38,z+.15),.105,16); B('Brand',-.045,.045,.10,.15,z-.03,z+.24,.008)
            prism('Orange',[(r*math.cos(t),z+r*math.sin(t)) for r,ts in((.272,range(0,9)),(.248,range(8,-1,-1))) for t in[math.radians(20+17.5*i) for i in ts]],-.11,-.01,'xz')
            B('Orange',-.03,.03,-.02,.11,z+.235,z+.262)
        with own(g+'HeadSpinA'): star('Nickel',16,.200,.235,-.066,-.054,'xz',(0,z),0); C('Nickel',(0,-.10,z),(0,.105,z),.024,8); C('Nickel',(0,-.09,z),(0,-.03,z),.036,8)
        # Offcut bin on the deck
        for a,b,c,d in((-1.0,-.42,-.86,-.845),(-1.0,-.42,-.655,-.64),(-1.0,-.985,-.845,-.655),(-.435,-.42,-.845,-.655)): B('Brand',a,b,c,d,.774,.925)
        for i in range(7): 
            with at((-.93+i*.073,-.75,.865+.012*(i%3)),(.35*((i%3)-1),.5,.25*((i%2)*2-1))): box('Oak',(0,0,0),(.05,.13,.10),0)
        tube('Nickel',[(-.5,.74,2.0),(-.5,.74,2.145),(-1.0,.74,2.145),(-1.0,.74,2.0)],.075,10,.10,3)
        for x in(-.5,-1.0): C('Orange',(x,.74,2.015),(x,.74,2.04),.10,12)
    group('TSaw1')
    with T(cx):
        portal('Brand','Orange'); x=-1.54
        B('Brand',x-.20,x+.20,-.20,.34,1.90,2.115); z=1.62
        with own('TSaw1Head'):
            for s in(-1,1): C('Nickel',(x+s*.07,.17,z+.20),(x+s*.07,.17,z+.76),.018,8)
            C('Orange',(x,.07,z+.14),(x,.29,z+.14),.10,16); B('Brand',x-.045,x+.045,.05,.10,z-.03,z+.22,.008); C('Steel',(x,.285,z+.14),(x,.31,z+.14),.075,12)
        with own('TSaw1HeadSpinA'): star('Nickel',16,.18,.21,-.066,-.054,'xz',(x,z),0); C('Nickel',(x,-.10,z),(x,.055,z),.022,8); C('Nickel',(x,-.09,z),(x,-.03,z),.034,8)
    for s in(-1,1): solid('TSaw1',cx-1.54,Y+s*.56,.5,.18,2.18)
def sand():
    g='TSand0'; cx=CX['Sand']; group(g); solid(g,cx+1.48,Y,.55,.9,.93); solid(g,cx-1.98,Y,1.55,.9,.93)
    with T(cx):
        belt(-2.745,1.745,arrows=(1.5,0,-2.25)); legs((1.55,-2.1,-2.62)); shell(g,cx)
        gantry(g); z=1.62
        with own(g+'Head'):
            B('Brand',-.34,.34,-.42,.37,z+.165,z+.235,.010); B('Orange',-.341,.341,-.435,-.415,z+.17,z+.23)
            for y in(-.425,.325):
                for s in(-1,1): B('Steel',s*.17-.035,s*.17+.035,y-.012,y+.012,z-.04,z+.17)
        for s,n in((-1,'A'),(1,'B')):
            with own(g+'HeadSpin'+n): star('Orange',12,.115,.150,-.40,.30,'xz',(s*.17,z))
            C('Brand',(s*.43,.1,2.015),(s*.43,.1,2.12),.21,14,.09); C('Nickel',(s*.43,.1,2.11),(s*.43,.1,2.17),.075,12)
        C('Nickel',(-.95,.1,2.185),(.72,.1,2.185),.085,12); C('Orange',(.71,.1,2.185),(.75,.1,2.185),.10,12); C('Orange',(-.99,.1,2.185),(-.94,.1,2.185),.10,12)
        tube('Nickel',[(-.8,.1,2.185),(-.8,.70,2.185),(-.8,.70,2.0)],.075,10,.10,3); B('Steel',-.92,-.68,.58,.82,2.015,2.05)
        # Spare sanding discs on the deck
        for i,(x,n) in enumerate(((-.90,4),(-.60,2),(-.30,3))):
            C('Steel',(x,-.72,.774),(x,-.72,.79),.125,14)
            for j in range(n): C('Orange' if j%2 else 'Panel',(x,-.72,.79+j*.028),(x,-.72,.815+j*.028),.11,14)
            C('Steel',(x,-.72,.788),(x,-.72,.83+n*.028),.02,8)
    group('TSand1')
    with T(cx):
        portal('Brand','Orange',y=.66,w=.10); B('Brand',-1.75,-1.33,-.62,.62,1.66,1.80); x=-1.54
        for s,n in((-1,'A'),(1,'B')):
            with own('TSand1Spin'+n): star('Orange',8,.052,.078,.98,1.62,'xy',(x,s*.51))
            C('Nickel',(x,s*.51,.95),(x,s*.51,.975),.05,8); B('Steel',x-.05,x+.05,s*.51-.05,s*.51+.11,.925,.952) if s>0 else B('Steel',x-.05,x+.05,s*.51-.11,s*.51+.05,.925,.952)
        B('Panel',-1.70,-1.38,-.40,.40,1.795,2.12); C('Orange',(x,-.44,1.96),(x,-.395,1.96),.12,16)
        for y in(-.35,.35): C('Brand',(x,y,2.18),(x,y,2.27),.13,14)
    for s in(-1,1): solid('TSand1',cx-1.54,Y+s*.66,.5,.16,2.18)
def asm():
    g='TAsm0'; cx=CX['Asm']; group(g); solid(g,cx+1.48,Y,.55,.9,.93); solid(g,cx-1.98,Y,1.55,.9,.93)
    with T(cx):
        belt(-2.745,1.745,arrows=(1.5,0,-2.25)); legs((1.55,-2.1,-2.62)); shell(g,cx,bar=False)
        gantry(g)
        with own(g+'Head'): B('Brand',-.27,.27,-.12,.37,1.70,1.86,.010); B('Orange',-.24,.24,-.135,-.115,1.73,1.80)
        for x,n in((-.16,'A'),(.16,'B')):
            with own(g+'HeadSpin'+n): star('Nickel',4,.030,.042,1.52,1.71,'xy',(x,-.02)); C('Nickel',(x,-.02,1.42),(x,-.02,1.525),.014,6)
            C('Brand',(x,0,2.01),(x,0,2.17),.13,14); C('Orange',(x,0,2.165),(x,0,2.205),.10,14)
            B('Brand',x-.14,x+.14,.70,.875,1.28,1.52,.010); B('Orange',x-.10,x+.10,.69,.71,1.34,1.40)
        B('Steel',-1.09,.66,-.94,-.90,.77,.815); B('Steel',-1.09,.66,-.56,-.53,.77,.815)
        group(g+'Supply')
        import random; R=random.Random(4)
        for i in range(4):
            x=-.87+i*.43; k='Orange' if i%2 else 'Brand'; x0,x1,y0,y1,z0,z1=x-.18,x+.18,-.885,-.575,.777,.955
            B(k,x0,x1,y0,y1,z0,z0+.02); B(k,x0,x0+.016,y0,y1,z0+.02,z1); B(k,x1-.016,x1,y0,y1,z0+.02,z1); B(k,x0+.016,x1-.016,y0,y0+.016,z0+.02,z1-.03); B(k,x0+.016,x1-.016,y1-.016,y1,z0+.02,z1)
            B('Nickel',x0+.02,x1-.02,y0+.02,y1-.02,z0+.025,z1-.06)
            for j in range(9):
                a=R.uniform(0,3.14); p=V((x+(j%3-1)*.095,-.73+(j//3-1)*.08,z1-.050+.008*(j%2))); d=V((math.cos(a),math.sin(a),R.uniform(-.1,.3)))*.045
                C('Nickel',p-d,p+d,.011,5); C('Nickel',p+d,p+d*1.25,.024,6)
    group('TAsm1')
    with T(cx):
        x,y=-1.60,.74; B('Steel',x-.23,x+.23,y-.20,y+.20,FL,.07); B('Brand',x-.16,x+.16,y-.16,y+.16,.06,.94,.015); B('Orange',x-.165,x+.165,y-.165,y+.165,.70,.76)
        C('Steel',(x,y,.93),(x,y,1.02),.15,16); C('Orange',(x,y,1.02),(x,y,1.16),.13,16)
        S,E,W=V((x,y-.02,1.20)),V((x-.10,y-.08,2.02)),V((x+.08,-.10,1.96))
        def arm(a,b,r0,r1): C('Orange',a,b,r0,10,r1)
        arm(S,E,.105,.08); arm(E,W,.085,.06)
        C('Brand',S-V((.15,0,0)),S+V((.15,0,0)),.125,14); C('Brand',E-V((.13,0,0)),E+V((.13,0,0)),.115,14); C('Brand',W-V((.09,0,0)),W+V((.09,0,0)),.085,12)
        C('Steel',W,W-V((0,0,.16)),.05,10); tube('Seal',[S+V((.06,.10,.1)),E+V((.10,.10,.10)),E+V((.12,-.25,.13)),W+V((.05,.10,.09))],.02,6,.1,3)
        with own('TAsm1SpinA'): star('Nickel',4,.034,.050,1.655,1.795,'xy',(W.x,W.y)); C('Nickel',(W.x,W.y,1.605),(W.x,W.y,1.66),.014,6)
    solid('TAsm1',cx-1.60,Y+.74,.46,.40,2.1)
def paint():
    g='TPaint0'; cx=CX['Paint']; group(g); solid(g,cx+1.48,Y,.55,.9,.93); solid(g,cx-1.98,Y,1.55,.9,.93)
    with T(cx):
        belt(-2.745,1.745,arrows=(1.5,0,-2.25)); legs((1.55,-2.1,-2.62)); shell(g,cx,bar=False,glass=-.50)
        gantry(g)
        with own(g+'Head'): B('Brand',-.25,.25,-.07,.37,1.72,1.86,.010)
        for x,n in((-.16,'A'),(.16,'B')):
            with own(g+'HeadSpin'+n): star('Orange',8,.052,.066,1.50,1.55,'xy',(x,0)); C('Orange',(x,0,1.545),(x,0,1.73),.026,8)
        # Extraction: fan with a long shaft in front of the filter wall
        fx,fz=-.24,1.45; ring=[(.235,0),(.285,0),(.285,.10),(.235,.10)]; kit.lathe('Steel',ring,(fx,.78,fz),(0,1,0),20,True)
        with own(g+'SpinC'):
            C('Nickel',(fx,.64,fz),(fx,.865,fz),.035,8)
            for i in range(4):
                with at((fx,.80,fz),(0,i*math.pi/2,0)): prism('Nickel',[(.031,-.029),(.21,-.075),(.21,.05),(.031,.029)],-.008,.008,'xz')
        for a in(-.90,.42):
            for j in range(4): B('Nickel',a-.17,a+.17,.85,.875,1.02+j*.17,1.12+j*.17)
        C('Nickel',(-.24,.35,2.01),(-.24,.35,2.20),.20,16); C('Orange',(-.24,.35,2.05),(-.24,.35,2.10),.212,16); C('Steel',(-.24,.35,2.195),(-.24,.35,2.25),.25,16,.12)
        B('Brand',.25,.75,.10,.60,2.015,2.16,.012); B('Steel',.74,.76,.18,.52,2.05,2.13)
        B('Steel',-1.09,.60,-.94,-.91,.77,.81)
        group(g+'Supply')
        for i,k in enumerate(('Red','Orange','Brand','Red','Orange')):
            x,y=-.93+i*.34,-.72; C('Nickel',(x,y,.777),(x,y,.985),.105,14); C(k,(x,y,.81),(x,y,.945),.109,14); C(k,(x,y,.98),(x,y,.991),.088,14)
            tube('Nickel',[(x-.108,y,.90),(x-.112,y-.05,.86),(x,y-.128,.835),(x+.112,y-.05,.86),(x+.108,y,.90)],.006,4)
    group('TPaint1')
    with T(cx):
        x=-1.54
        for s,k in((-1,'Orange'),(1,'Brand')):
            y=s*.68; C('Steel',(x,y,FL),(x,y,.08),.20,16); C(k,(x,y,.075),(x,y,1.50),.17,16); C(k,(x,y,1.495),(x,y,1.60),.17,16,.07); C('Steel',(x,y,.45),(x,y,.50),.176,16); C('Steel',(x,y,1.15),(x,y,1.20),.176,16)
            C('Nickel',(x,y,1.59),(x,y,1.90),.05,10)
        B('Brand',x-.20,x+.20,-.86,.86,1.84,2.10,.015); B('Orange',x-.205,x+.205,-.70,.70,2.095,2.15)
        B('Panel',x-.15,x+.15,-.875,-.855,1.89,2.05)
        for y,n in((-.22,'A'),(.22,'B')):
            with own('TPaint1Spin'+n): star('Nickel',8,.050,.064,1.63,1.68,'xy',(x,y)); C('Nickel',(x,y,1.675),(x,y,1.835),.026,8)
    for s in(-1,1): solid('TPaint1',cx-1.54,Y+s*.68,.40,.40,2.1)
def pallet(x,y,z,R=None):
    "Wooden pallet 1.20 x 1.00 x 0.144 m, underside at z"
    for j in(-.43,0,.43):
        plank('OakDark',(x,y+j,z+.011),(1.2,.10,.022),0,0)
        for i in(-.53,0,.53): box('OakDark',(x+i,y+j,z+.061),(.14,.10,.078),0)
    for i in(-.53,0,.53): plank('Oak',(x+i,y,z+.111),(.14,1.0,.022),0,1)
    for j in range(6): plank('Oak' if j%2 else 'OakLight',(x,y-.44+j*.176,z+.133),(1.2,.12,.022),0,0)
def corners(x,y,w,d,fl,h=.055):
    "Floor frame for a pallet, open for forks"
    for s in(-1,1):
        B('Steel',x-w/2-.06,x+w/2+.06,y+s*(d/2+.03)-.03,y+s*(d/2+.03)+.03,fl,fl+h); B('Steel',x+s*(w/2+.03)-.03,x+s*(w/2+.03)+.03,y-d/2,y+d/2,fl,fl+h-.004)
        for t in(-1,1): B('Orange',x+s*(w/2-.10)-.17,x+s*(w/2-.10)+.17,y+t*(d/2+.03)-.034,y+t*(d/2+.03)+.034,fl+.004,fl+h+.004); B('Orange',x+s*(w/2+.03)-.034,x+s*(w/2+.03)+.034,y+t*(d/2-.1175)-.1125,y+t*(d/2-.1175)+.1125,fl+.003,fl+h+.002)
def corner(x,y,sx,sy):
    "Square transfer deck. Rails on the outer sides sx and sy."
    B('Steel',x-.445,x+.445,y-.445,y+.445,.79,.888)
    B('Steel',x+sx*.402,x+sx*.448,y-.448,y+.448,.775,.935); B('Steel',x-sx*.448,x+sx*.4015,y+sy*.402,y+sy*.448,.775,.934)
    B('Brand',x+sx*.44,x+sx*.453,y-.43,y+.43,.82,.895); B('Brand',x-.43,x+.43,y+sy*.44,y+sy*.453,.82,.895)
    for i in range(4):
        for j in range(4): C('Nickel',(x-.3+.2*i,y-.3+.2*j,.88),(x-.3+.2*i,y-.3+.2*j,.9),.035,6,.022)
    for i in(-1,1):
        for j in(-1,1): B('Steel',x+i*.37-.03,x+i*.37+.03,y+j*.37-.03,y+j*.37+.03,.03,.795); B('Seal',x+i*.37-.05,x+i*.37+.05,y+j*.37-.05,y+j*.37+.05,FL,.042)
def pack():
    g='TPack0'; cx=CX['Pack']; group(g); solid(g,cx+1.48,Y,.55,.9,.93); solid(g,-32.85,Y,3.2,.9,.93); solid(g,-34,10.5,.9,2.5,.93); solid(g,-20.9,YR,27.1,.9,.93); solid(g,-6.39,YR,.98,.9,.93)
    with T(cx):
        belt(-3.045,1.745,arrows=(1.5,0,-2.6)); legs((1.55,-2.25,-2.8)); shell(g,cx,bar=False)
        # Tape head: the roll runs over the carton
        gantry(g); z=1.62
        with own(g+'Head'):
            for s in(-1,1): B('Brand',-.045,.045,s*.19-.012,s*.19+.012,z-.04,z+.20)
            B('Brand',-.10,.10,-.20,.37,z+.165,z+.235,.008); B('Orange',-.101,.101,-.215,-.195,z+.17,z+.23)
        with own(g+'HeadSpinA'): star('Foil',12,.118,.135,-.165,.165,'xz',(0,z)); C('Foil',(0,-.185,z),(0,.185,z),.045,12)
        # Blank magazine at the back, tray in front
        B('Steel',-1.0,.9,.50,.525,.771,.90); B('Steel',-.99,.89,.505,.86,.773,.80)
        for x in(-1.0,.88): B('Brand',x-.017,x+.017,.495,.865,.769,1.30)
        for x in(-1.05,.63): B('Brand',x-.015,x+.015,-.92,-.52,.77,.86)
        for x in(-.55,.15): B('Brand',x-.10,x+.10,-.35,.45,2.015,2.12,.01)
        group(g+'Supply')
        for i in range(4): B('Carton',-.95+.03*(i%2),.83-.02*(i%3),.545+i*.075,.575+i*.075,.803,1.50+.05*i)
        for i in range(5): dx=.012*((i*2)%3-1); B('Carton' if i%2==0 else 'OakDark',-1.0+dx,.58+dx,-.88+.01*(i%2),-.55-.008*(i%2),.777+i*.030,.804+i*.030)
        for x in(-.6,.2): B('Brand',x-.03,x+.03,-.887,-.545,.80,.932)
    group(g); corner(-34,Y,-1,-1); corner(-34,YR,-1,1)
    with T(-34,0,math.pi/2): belt(Y+.455,YR-.455,flow=1,step=1.6); legs((10.5,))
    with T(0,YR):
        belt(-33.545,WIN-.075,flow=1,step=2.2); legs([-32.2+i*2.47 for i in range(10)]+[-7.75]); belt(WOUT+.075,-5.9,flow=1); legs((-6.45,),fl=YARD); C('Nickel',(-5.9,-.40,.865),(-5.9,.40,.865),.032,8)
    hatch(YR)
    corners(-4.7,YR,1.28,1.08,YARD)
    # Pallet magazine, open towards the yard (+x)
    x,y=-4.7,14.4; corners(x,y,1.28,1.08,YARD)
    for sx in(-1,1):
        for sy in(-1,1):
            h=1.62 if sx<0 else 1.10; B('Brand',x+sx*.67-.035,x+sx*.67+.035,y+sy*.60-.035,y+sy*.60+.035,YARD+.002,h); B('Orange',x+sx*.67-.04,x+sx*.67+.04,y+sy*.60-.04,y+sy*.60+.04,h-.07,h+.01)
    for sy in(-1,1):
        for z in(.55,1.0): B('Steel',x-.65,x+.65,y+sy*.60-.018,y+sy*.60+.018,z-.03,z+.03)
    for z in(.55,1.0,1.5): B('Steel',x-.688,x-.652,y-.58,y+.58,z-.03,z+.03)
    solid(g,x,y,1.42,1.27,1.1)
    group('TPallet0Supply')
    for i in range(5): dx,dy=((0,0),(.012,-.010),(-.010,.008),(.008,.012),(-.006,-.012))[i]; pallet(x+dx,y+dy,.024+i*.1445)
    group('TPack1')
    with T(cx):
        x=-1.66
        with own('TPack1Ring'):   # turns around the belt and carries the film
            kit.lathe('Orange',[(.668,0),(.79,0),(.79,.16),(.668,.16)],(x-.08,0,1.25),(1,0,0),28,True); C('Foil',(x-.33,.60,1.70),(x-.10,.60,1.70),.075,12); C('Foil',(x-.33,-.60,.80),(x-.10,-.60,.80),.075,12)
        kit.lathe('Steel',[(.685,0),(.765,0),(.765,.19),(.685,.19)],(x-.095,0,1.25),(1,0,0),28,True)
        B('Brand',x-.22,x+.22,-.58,.58,.05,.60,.02); B('Steel',x-.25,x+.25,-.61,.61,FL,.07)
        for s in(-1,1): B('Brand',x-.14,x+.14,s*.72-.09,s*.72+.09,.05,1.30,.015); B('Steel',x-.17,x+.17,s*.73-.115,s*.73+.115,FL,.065); B('Panel',x-.10,x+.10,s*.812-.004,s*.812+.004,.35,1.15)
        for s in(-1,1): B('Brand',x+s*.19-.02,x+s*.19+.02,-.09,.09,1.98,2.20)
        B('Brand',x-.195,x+.195,.06,.095,1.985,2.115)
    solid('TPack1',cx-1.66,Y,.5,1.7,2.1)
def tin():
    group('TIn0'); x,y=-4.8,6.9; f=YARD
    corners(x,y,1.36,1.16,f)
    B('Steel',x-.62,x+.62,y-.48,y+.48,f+.002,.06)
    for s in(-1,1):
        for t in(-1,1):
            with at((x,y+s*(.40 if t>0 else .355),.155),(0,t*.145,0)): box('Orange',(0,0,0),(1.12,.035,.045),0)
        C('Nickel',(x,y+s*.33,.155),(x,y+s*.43,.155),.028,8)
    B('Brand',x-.65,x+.65,y-.55,y+.55,.245,.292,.008); B('Steel',x-.62,x+.62,y-.52,y+.52,.29,.302)
    for s in(-1,1):
        for i in range(5): B('Orange',x-.56+i*.26-.05,x-.56+i*.26+.05,y+s*.55-.004,y+s*.55+.004,.250,.287)
    # Pump unit and control post
    px,py=x-.98,y+.35; B('Steel',px-.17,px+.17,py-.16,py+.16,f,.05); B('Brand',px-.13,px+.13,py-.13,py+.13,.045,.42,.012); B('Steel',px-.025,px+.025,py-.025,py+.025,.41,1.02); B('Steel',px-.09,px+.09,py-.06,py+.04,1.0,1.22,.01); B('Orange',px-.05,px+.05,py-.085,py-.055,1.12,1.18); B('Panel',px-.05,px+.05,py-.08,py-.055,1.04,1.09)
    tube('Seal',[(px+.13,py,.14),(px+.24,py,.14),(x-.60,py-.1,.045)],.018,6,.05,2)
    solid('TIn0',x,y,1.48,1.28,.30); solid('TIn0',px,py,.34,.32,1.22)
def lift(cx,cy,g='TLink0'):
    "Hoist: mast on the -x side, platform at table height, delivers to +x at 2.60"
    m=cx-.33
    B('Steel',cx-.38,cx+.24,cy-.27,cy+.27,FL,.06); B('Orange',cx-.24,cx+.245,cy-.275,cy+.275,.03,.052)
    for s in(-1,1): B('Steel',m-.03,m+.03,cy+s*.21-.03,cy+s*.21+.03,.05,3.22)
    B('Steel',m-.035,m+.035,cy-.246,cy+.246,3.16,3.25); B('Orange',m-.10,m+.12,cy-.13,cy+.13,3.245,3.42,.012); B('Nickel',m-.012,m+.012,cy-.03,cy+.03,.06,3.17)
    B('Brand',m-.045,m+.05,cy-.17,cy+.17,.60,.95,.01); B('Brand',cx-.27,cx+.245,cy-.25,cy+.25,.70,.735); B('Seal',cx-.24,cx+.235,cy-.235,cy+.235,.734,.745)
    for s in(-1,1): B('Orange',cx-.25,cx+.248,cy+s*.245-.01,cy+s*.245+.01,.705,.80)
    B('Steel',cx-.30,cx-.27,cy-.23,cy+.23,2.62,2.70)
    solid(g,cx-.07,cy,.66,.56,.8); solid(g,m,cy,.08,.5,3.2)
def high(a,b,flow,step):
    "Overhead belt along local x, 0.60 wide, top 2.600"
    B('Steel',a+.01,b-.01,-.263,.263,2.50,2.565); B('Seal',a,b,-.26,.26,2.56,2.597)
    for s in(-1,1): B('Steel',a,b,s*.262,s*.298,2.475,2.66); B('Brand',a+.02,b-.02,s*.29,s*.303,2.525,2.60)
    n=max(1,int((b-a)/step))
    for i in range(n): x=a+(b-a)*(i+.5)/n; prism('Orange',[(x+flow*p,q) for p,q in((.09,0),(0,.13),(-.06,.13),(.03,0),(-.06,-.13),(0,-.13))],2.59,2.6,'xy')
def link():
    group('TLink0'); X=-15.2
    with T(X,0,math.pi/2): high(-6.0,11.93,1,2.2)
    with T(0,-5.2): high(-17.03,X-.31,1,1.4)
    lift(-17.3,-5.2); lift(-15.80,4.8)
    for y in(-5.85,-3.2,-.5,2.3,5.75,7.45,10.25):
        for s in(-1,1): B('Steel',X+s*.33-.025,X+s*.33+.025,y-.025,y+.025,.03,2.56); B('Seal',X+s*.33-.055,X+s*.33+.055,y-.055,y+.055,FL,.045); solid('TLink0',X+s*.33,y,.06,.06,2.5)
        B('Steel',X-.33,X+.33,y-.03,y+.03,2.42,2.48)
        for s in(-1,1): B('Orange',X+s*.33-.03,X+s*.33+.03,y-.03,y+.03,1.0,1.10)
    for y in(-5.35+.08,): B('Steel',-16.36,-16.31,y-.025+.07,y+.025+.07,.03,2.51); B('Seal',-16.39,-16.28,y+.015,y+.125,FL,.045)
    # Hoist over the return belt
    for sx in(-1,1):
        for sy in(-1,1):
            x,y=X+sx*.36,YR+sy*.54; B('Steel',x-.03,x+.03,y-.03,y+.03,.03,3.22); B('Seal',x-.06,x+.06,y-.06,y+.06,FL,.045); solid('TLink0',x,y,.06,.06,3.2)
        B('Steel',X+sx*.36-.028,X+sx*.36+.028,YR-.52,YR+.52,3.15,3.21)
    B('Steel',X-.34,X+.34,YR+.512,YR+.568,3.155,3.205); B('Steel',X-.34,X+.34,YR-.568,YR-.512,3.155,3.205); B('Orange',X-.15,X+.15,YR-.13,YR+.13,3.20,3.38,.012); B('Steel',X-.34,X+.34,YR-.05,YR+.05,3.145,3.20)
    B('Brand',X-.27,X+.27,YR-.25,YR+.28,2.53,2.565); B('Seal',X-.25,X+.25,YR-.24,YR+.24,2.56,2.597)
    for s in(-1,1): B('Nickel',X+s*.29-.012,X+s*.29+.012,YR-.02,YR+.02,2.53,3.16); B('Brand',X+s*.29-.025,X+s*.29+.025,YR-.255,YR+.285,2.525,2.66)
def office():
    group('TOffice0'); y=1.9
    B('Oak',-8.12,-7.46,y-.85,y+.85,.735,.775,.006)
    for s in(-1,1): B('Steel',-8.06,-7.52,y+s*.80-.025,y+s*.80+.025,FL,.737)
    B('Steel',-7.54,-7.51,y-.78,y+.78,.30,.70)
    B('Panel',-8.06,-7.56,y+.34,y+.77,.08,.72,.006)
    for i in range(3): B('Brand',-8.075,-8.05,y+.355,y+.755,.10+i*.205,.285+i*.205); B('Nickel',-8.095,-8.07,y+.48,y+.63,.20+i*.205,.22+i*.205)
    # Monitor looks to -x
    B('Steel',-7.80,-7.58,y-.16,y+.16,.774,.79); B('Steel',-7.70,-7.65,y-.03,y+.03,.785,1.0); B('Steel',-7.74,-7.69,y-.36,y+.36,.90,1.34,.008); B('Screen',-7.746,-7.735,y-.335,y+.335,.925,1.315)
    for i,h in enumerate((.10,.17,.13,.24)): B('Orange' if i==3 else 'Panel',-7.751,-7.743,y+.27-i*.085-.028,y+.27-i*.085+.028,.965,.965+h)
    prism('LampG',[(y-.08,1.0),(y-.17,1.09),(y-.21,1.05),(y-.30,1.24),(y-.30,1.20),(y-.21,1.01),(y-.17,1.05),(y-.08,.96)],-7.751,-7.743,'yz') if 0 else [B('Brand',-7.751,-7.743,y-.30,y-.10,.98+i*.10,1.03+i*.10) for i in range(3)]
    B('Panel',-8.05,-7.90,y-.24,y+.20,.774,.792); B('Seal',-8.04,-7.93,y-.34,y-.28,.774,.795)
    C('Orange',(-7.85,y-.55,.774),(-7.85,y-.55,.87),.042,10); B('Panel',-7.98,-7.68,y-.80,y-.62,.774,.80); B('Brand',-7.97,-7.69,y-.795,y-.625,.80,.825)
    # Chair
    cx=-8.52; C('Steel',(cx,y,.12),(cx,y,.44),.032,8)
    for i in range(5):
        a=i*2*math.pi/5; d=V((math.cos(a),math.sin(a),0)); C('Steel',V((cx,y,.13)),V((cx,y,.075))+d*.25,.022,6); C('Seal',V((cx,y,.047))+d*.25-d.cross(V((0,0,1)))*.02,V((cx,y,.047))+d*.25+d.cross(V((0,0,1)))*.02,.028,8)
    box('Brand',(cx,y,.475),(.46,.46,.075),.025); 
    with at((cx-.235,y,.84),(0,-.10,0)): box('Brand',(0,0,0),(.065,.42,.48),.025); box('Steel',(-.036,0,-.16),(.02,.08,.44),0)
    for s in(-1,1): B('Steel',cx-.12,cx+.14,y+s*.255-.02,y+s*.255+.02,.66,.69); B('Steel',cx-.01,cx+.03,y+s*.255-.015,y+s*.255+.015,.44,.665)
    # Wall board in front of the column
    x=-7.352; B('Steel',x-.03,x,y-.92,y+.92,1.50,2.62,.006); B('Panel',x-.038,x-.025,y-.88,y+.88,1.54,2.58)
    for i,h in enumerate((.20,.34,.28,.50,.66)): B('Orange' if i==4 else 'Brand',x-.045,x-.035,y+.72-i*.16-.055,y+.72-i*.16+.055,1.66,1.66+h)
    B('Steel',x-.044,x-.035,y-.02,y+.80,1.63,1.655)
    for i in range(4): B('Brand' if i<2 else 'Orange',x-.045,x-.035,y-.74,y-.20-.09*(i%3),2.36-i*.17,2.43-i*.17); B('Steel',x-.045,x-.035,y-.16,y-.11,2.365-i*.17,2.425-i*.17)
    solid('TOffice0',-7.79,y,.66,1.7,.78); solid('TOffice0',cx,y,.5,.5,1.05)
def build():
    reset()
    for f in(saw,sand,asm,paint,pack,tin,link,office): f()
    spin={}
    for (g,k),bm in groups.items():
        if 'Spin' in g and bm.verts:
            lo=[min(v.co[i] for v in bm.verts) for i in range(3)]; hi=[max(v.co[i] for v in bm.verts) for i in range(3)]; s=[b-a for a,b in zip(lo,hi)]
            i=min(range(3),key=lambda i:abs(s[i-1]-s[i-2])); r=[s[j] for j in range(3) if j!=i]; assert abs(r[0]-r[1])<2e-3 and abs(s[i]-max(r))>.03*max(r),(g,s)
            assert g not in spin; spin[g]=dict(axis='xyz'[i],center=[round((a+b)/2,4) for a,b in zip(lo,hi)])
    finish('Auto','plot',45000,dict(collisionFormat='[x,y,width,depth,height,bottom]',collision=COLL,spin=spin,
        anchors=dict(beltTop=.9,linkTop=2.6,palletSize=[1.2,1.0,.144],palletFinished=[-4.7,12.2,.022],palletMagazine=[-4.7,14.4,.024],palletWood=[-4.8,6.9,.302]),replaces=[]))
    a=ME/'manifest-auto.json'; (ME/'manifest.json').write_text(a.read_text(encoding='utf8'),encoding='utf8'); a.unlink()

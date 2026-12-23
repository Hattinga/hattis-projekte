"""VGarden, VPool, VCar, Statue, Board and the anchors."""
from common import *
Z=.011            # feet 4 mm in the lawn
def tree(x,y,h,r):
    C('Trunk',(x,y,Z),(x,y,h*.55),.15,6,.09)
    blob('Leaf',x-.25*r,y+.1,h*.60,r*.88,r*.72); blob('LeafL',x+.38*r,y-.22*r,h*.66,r*.70,r*.60); blob('LeafL',x-.02,y+.05,h*.60+r*.72,r*.62,r*.55)
def bed(x0,x1,y0,y1,n,ks):
    B('Stone',x0,x1,y0,y1,Z,.16); B('Trunk',x0+.08,x1-.08,y0+.08,y1-.08,.15,.175); r=kit.rnd; along=x1-x0>y1-y0; l=max(x1-x0,y1-y0)-.5; w=min(x1-x0,y1-y0)-.45; m=max(2,round(l/1.0))
    for i in range(m):
        u=-l/2+l*(i+.5)/m; a,b=(u,0) if along else (0,u); s=l/m*.60; blob('LeafL' if i%2 else 'Leaf',(x0+x1)/2+a,(y0+y1)/2+b,.25,s if along else w*.62,.16,w*.62 if along else s,j=.05)
    for i in range(n):
        u=-l/2+l*(i+.5)/n; v=(w/2)*(-.75,.7,0)[i%3]; a,b=(u,v) if along else (v,u); flower(ks[i//2%len(ks)],(x0+x1)/2+a,(y0+y1)/2+b,.40+r.uniform(-.03,.04),.105)
def garden():
    g='VGarden'; group(g)
    def hedge(ax,c0,c1,u0,u1,n,h):
        d=(u1-u0)/n
        for i in range(n): e=.02*(i%2); L(ax,'LeafL' if i%2 else 'Leaf',u0+i*d,u0+(i+1)*d,c0+e,c1-e,Z,h-.05*(i%2),.06)
        solid(f'Hecke{len(BOX)}',*((u0,u1,c0,c1) if ax=='x' else (c0,c1,u0,u1)),0,h)
    hedge('y',-12.4,-11.8,-12.4,12.4,5,1.15); hedge('x',11.8,12.4,-11.79,11.79,5,1.35); hedge('y',11.8,12.4,-12.4,-2.0,3,1.15); hedge('x',-12.4,-11.8,-11.79,-3.75,2,.70); hedge('x',-12.4,-11.8,3.75,11.79,2,.70)
    for x,y,h,r in((-10.2,8.6,4.6,1.35),(-10.2,1.6,3.9,1.15),(10.2,-3.9,4.2,1.25),(4.5,-9.9,3.5,1.0)): tree(x,y,h,r); solid(f'Baum{len(BOX)}',x-.15,x+.15,y-.15,y+.15,0,2)
    for x in(6.2,7.9,9.6,11.2): C('Trunk',(x,11.38,Z),(x,11.38,.30),.06,5); C('Leaf',(x,11.38,.25),(x,11.38,1.0),.22,7,.36); C('Leaf',(x,11.38,1.0),(x,11.38,3.1),.36,7,.03)
    bed(2.4,3.3,-8.4,-4.9,9,('Red','Amber')); bed(2.4,3.3,-3.7,-2.0,5,('Violet','White')); bed(5.6,9.4,-11.5,-10.6,10,('Violet','White')); bed(-11.5,-10.6,3.3,6.6,9,('Amber','Red')); bed(6.0,8.6,-2.75,-1.95,7,('Red','White'))
    for i,q in enumerate(((2.4,3.3,-8.4,-4.9),(2.4,3.3,-3.7,-2.0),(5.6,9.4,-11.5,-10.6),(-11.5,-10.6,3.3,6.6),(6.0,8.6,-2.75,-1.95))): solid(f'Beet{i+1}',*q,0,.18)
    # path of slabs to the seat, path on the left of the house
    for x,y in((2.75,-4.3),(3.75,-4.45),(4.65,-4.85),(5.45,-5.45)): B('Tile',x-.38,x+.38,y-.30,y+.30,Z,.035)
    for i in range(8): B('Tile',-9.55,-8.85,-1.1+i*1.42,-.05+i*1.42,Z,.035)
    X,Y=7.5,-7.0; C('Stone',(X,Y,Z),(X,Y,.04),2.05,20); C('Tile',(X,Y,.036),(X,Y,.055),1.9,20)
    C('Steel',(X,Y,.05),(X,Y,.42),.09,8); C('Wood',(X,Y,.42),(X,Y,.48),.48,12); C('Nickel',(X,Y,.478),(X,Y,.60),.10,8,.13); blob('Leaf',X,Y,.70,.16,.14); solid('Tisch',X-.4,X+.4,Y-.4,Y+.4,0,.48)
    for t,w in((0,1.7),(math.pi*.5,.95),(math.pi,1.7)):
        with at((X,Y,.055),(0,0,t)):
            B('WoodD',-w/2+.05,w/2-.05,.92,1.42,-.004,.26); B('Wood',-w/2,w/2,.88,1.50,.25,.31); B('White',-w/2+.05,w/2-.05,.89,1.36,.305,.42); B('Brand',-w/2+.06,w/2-.06,1.30,1.44,.41,.78); B('Wood',-w/2,w/2,1.44,1.50,.30,.80)
    solid('BankH',X-.85,X+.85,Y+.88,Y+1.5,0,.8); solid('Sessel',X-1.5,X-.88,Y-.475,Y+.475,0,.8); solid('BankV',X-.85,X+.85,Y-1.5,Y-.88,0,.8)
    for x,y in((2.55,-10.9),(2.6,-1.95+.0-7.1),(-2.5,-10.9),(-2.5,-3.0),(10.6,-6.6),(4.9,-7.6),(-8.75,10.6)): lantern(x,y,Z)
def pool():
    g='VPool'; group(g); x0,x1,y0,y1=-11.1,-4.9,-11.0,-6.5; r=.40; H=.5
    B('Tile',x0,x1,y0+.0,y0+r,Z,H-.06); B('Tile',x0,x1,y1-r,y1,Z,H-.06)
    for a,b in((x0,x0+r),(x1-r,x1)): B('Tile',a,b,y0+r,y1-r,Z,H-.06)
    e=.05; B('White',x0-e,x1+e,y0-e,y0+r+e,H-.06,H); B('White',x0-e,x1+e,y1-r-e,y1+e,H-.06,H)
    for a,b in((x0-e,x0+r+e),(x1-r-e,x1+e)): B('White',a,b,y0+r+e,y1-r-e,H-.06,H)
    B('Screen',x0+r-.01,x1-r+.01,y0+r-.01,y1-r+.01,Z,.05); quad('Water',x0+r,x1-r,y0+r,y1-r,.40)
    for x,y,w in((-9.6,-9.7,1.1),(-7.6,-8.2,1.4),(-9.3,-7.7,.8),(-6.6,-9.6,.9)): quad('White',x-w/2,x+w/2,y-.03,y+.03,.412); quad('White',x+w*.1,x+w*.85,y+.17,y+.22,.412)
    B('Brand',x0-.012,x1+.012,y0-.012,y0+.02,.22,.34); B('Brand',x1-.02,x1+.012,y0+.02,y1-.0,.22,.34)
    # deck with loungers and steps
    dx0,dx1,dy0,dy1=-11.1,-3.3,-6.5,-2.3; B('WoodD',dx0,dx1,dy0,dy1,Z,.09); n=14; tiles(('Wood',),dx0,dx1,dy0+.0,dy1,.105,1,n,.03)
    B('WoodD',dx1-.02,dx1+.0,dy0,dy1,.08,.10)
    for i,(d,h) in enumerate(((.95,.235),(.62,.37))): B('Tile',-6.9,-5.5,y1-.01,y1+d,.085+i*.145,h-.04); B('White',-6.92,-5.48,y1-.02,y1+d+.02,h-.04,h); solid(f'Tritt{i+1}',-6.9,-5.5,y1,y1+d,0,h)
    for x in(-6.55,-5.85): tube('Nickel',[(x,y1+.12-.2,.496),(x,y1-.08,1.15),(x,y1-.62,1.15),(x,y1-.62,.2)],.025,6,.16,2)
    for x in(-10.1,-8.3):
        with at((x,-4.4,.105)):
            for a in(-.30,.30): B('Steel',a-.03,a+.03,-.95,.85,.16,.22); [B('Steel',a-.03,a+.03,b-.03,b+.03,-.004,.17) for b in(-.85,.75)]
            B('White',-.36,.36,-1.0,.28,.215,.32,.03)
            with at((0,.26,.24),(.62,0,0)): B('White',-.36,.36,0,.80,-.02,.085,.03); B('Brand',-.30,.30,.50,.77,.08,.15,.03)
            B('Brand',-.365,.365,-.95,-.55,.31,.335)
    x,y=-9.2,-3.3; C('Steel',(x,y,.10),(x,y,.17),.32,10); C('White',(x,y,.165),(x,y,2.6),.035,6)
    for i in range(8):        # sunshade, alternating colours
        a,b=[i*math.pi/4+q*math.pi/4 for q in(0,1)]; R=1.45; P=lambda t,r_,z:(x+r_*math.cos(t),y+r_*math.sin(t),z); bm=bmesh.new(); vs=[bm.verts.new(p) for p in(P(a,R,2.15),P(b,R,2.15),(x,y,2.62),P(a,R,2.05),P(b,R,2.05),(x,y,2.54))]
        for f in((0,1,2),(4,3,5),(3,4,1,0),(1,4,5,2),(3,0,2,5)): bm.faces.new([vs[j] for j in f])
        put(('Brand','White')[i%2],bm)
    ball('Brand',(x,y,2.66),.06,seg=6)
    B('WoodD',-4.35,-3.75,-4.7,-4.1,.10,.5); B('White',-4.42,-3.68,-4.77,-4.03,.5,.55); C('Amber',(-4.05,-4.4,.548),(-4.05,-4.4,.72),.05,8); C('Red',(-3.88,-4.25,.548),(-3.88,-4.25,.68),.045,8)
    solid('Deck',dx0,dx1,dy0,dy1,0,.105); solid('RandV',x0,x1,y0,y0+r,0,H); solid('RandH',x0,x1,y1-r,y1,0,H); solid('RandL',x0,x0+r,y0,y1,0,H); solid('RandR',x1-r,x1,y0,y1,0,H)
    solid('LiegeL',-10.46,-9.74,-5.4,-3.5,.1,.4); solid('LiegeR',-8.66,-7.94,-5.4,-3.5,.1,.4); solid('Schirm',-9.3,-9.1,-3.4,-3.2,0,2.6); solid('Tischchen',-4.42,-3.68,-4.77,-4.03,0,.55)
def car():
    "Low sports car, front -y, origin between the wheels on the ground"
    wy,R=1.36,.33
    def arch(c): return [(c+.42*math.cos(t),.30+.42*math.sin(t)) for t in[math.pi*(1-i/6) for i in range(7)]]
    prof=[(-2.18,.20),*[(y,max(z,.20)) for y,z in arch(-wy)],*[(y,max(z,.20)) for y,z in arch(wy)],(2.12,.24),(2.20,.55),(2.14,.86),(1.5,.90),(.6,.86),(-.7,.80),(-1.45,.72),(-2.05,.56),(-2.25,.44)]
    bm=bmesh.new(); hw=.95; a=[bm.verts.new((-hw,*p)) for p in prof]; b=[bm.verts.new((hw,*p)) for p in prof]; bm.faces.new(a); bm.faces.new(b)
    for i in range(len(prof)): j=(i+1)%len(prof); bm.faces.new((a[i],a[j],b[j],b[i]))
    bm.normal_update(); T_=[e for e in bm.edges if len(e.link_faces)==2 and abs(e.verts[0].co.x-e.verts[1].co.x)<1e-6 and min(v.co.z for v in e.verts)>.42 and not any(abs(abs(v.co.y)-wy)<.43 and v.co.z<.725 and abs(math.hypot(abs(v.co.y)-wy,v.co.z-.3)-.42)<.01 for v in e.verts)]
    bmesh.ops.bevel(bm,geom=T_,offset=.09,segments=2,profile=.5,affect='EDGES',clamp_overlap=True)
    for v in bm.verts:       # narrower nose, sides lean in at the bottom
        s=1-.10*max(0,(-v.co.y-1.3)/.95)**1.5-.05*max(0,(v.co.y-1.6)/.6); v.co.x*=s*(1-.05*max(0,.5-v.co.z)/.3)
    put('Brand',bm)
    B('Black',-.80,.80,-2.05,2.05,.15,.34); B('Black',-.90,.90,-.92,.92,.13,.215)
    for s in(-1,1): B('Black',*sorted((s*.70,s*.90)),-1.70,1.70,.285,.60)
    # cabin
    q=lambda z,h,a,b:[(-h,a,z),(h,a,z),(h,b,z),(-h,b,z)]
    kit.loft('Screen',[[V((-.76,-.86,.78)),V((.76,-.86,.78)),V((.78,1.55,.86)),V((-.78,1.55,.86))],[V(p) for p in q(1.17,.57,-.05,.72)]]); 
    kit.loft('Brand',[[V(p) for p in q(1.155,.59,-.09,.78)],[V(p) for p in q(1.205,.54,-.02,.68)]])
    for s in(-1,1):           # pillars
        for a,b in(((s*.765,-.86,.775),(s*.575,-.05,1.18)),((s*.785,1.50,.85),(s*.575,.70,1.18)),((s*.785,.42,.83),(s*.58,.36,1.18))): kit.tube('Brand',[a,b],.035,4)
        B('Brand',*sorted((s*.80,s*1.0)),-.60,-.44,.84,.96,.02)
        B('Lamp',*sorted((s*.44,s*.80)),-2.135,-2.00,.50,.575); B('Red',*sorted((s*.35,s*.85)),2.10,2.195,.70,.77)
        B('Steel',*sorted((s*.955,s*.965)),.02,.20,.70,.73)
        for y in(-wy,wy):
            C('Black',(s*.70,y,R),(s*.94,y,R),R,14); C('Nickel',(s*.93,y,R),(s*.948,y,R),.235,10); C('Steel',(s*.945,y,R),(s*.953,y,R),.17,10)
            for i in range(5):
                with at((s*.955,y,R),(i*math.tau/5,0,0)): B('Nickel',-.008,.008,-.022,.022,0,.20)
    B('Black',-.55,.55,-2.265,-2.10,.27,.41); B('Black',-.70,.70,2.10,2.225,.32,.50); B('White',-.12,.12,-.0+2.215,2.232,.36,.46)
    for x in(-.42,.42): C('Nickel',(x,2.14,.27),(x,2.25,.27),.06,8)
    B('Black',-.78,.78,1.86,2.14,1.06,1.10); [B('Black',x-.025,x+.025,1.93,2.03,.86,1.07) for x in(-.55,.55)]
def carport():
    g='VCar'; group(g); x0,x1,y0,y1=6.75,11.75,2.9,9.4; c=(x0+x1)/2; m=6.0; H=2.75; z=-.004
    B('White',x0-.2,x1+.2,y0-.35,y1+.25,H,H+.24,.02); quad('Joint',x0-.02,x1+.02,y0-.17,y1+.07,H+.255); B('Brand',x0-.2,x1+.2,y0-.39,y0-.35,H+.05,H+.18); B('Wood',x0,x1,y0-.2,y1+.05,H-.03,H+.004)
    for x in(x0+.1,x1-.1):
        for y in(y0+.1,y1-.1): B('Steel',x-.07,x+.07,y-.07,y+.07,z,H-.02)
    n=16
    for i in range(n): u=x0+.22+(x1-x0-.44)*(i+.5)/n; B(('Wood','WoodD')[i%3==0],u-.108,u+.108,y1-.14,y1-.08,.10,H-.03)
    B('Steel',x0+.17,x1-.17,y1-.08,y1-.03,.4,.5); B('Steel',x0+.17,x1-.17,y1-.08,y1-.03,2.1,2.2)
    for y in(4.4,6.0,7.6): B('Lamp',c-1.2,c+1.2,y-.04,y+.04,H-.045,H-.028)
    C('Steel',(c,m,z),(c,m,.05),2.42,20); C('Tile',(c,m,.045),(c,m,.075),2.32,20)       # turntable: the plot has no driveway
    with at((c,m,.073),(0,0,math.radians(-14))): car()
    B('Steel',x1-.62,x1-.22,3.35,3.75,z,.09); B('White',x1-.55,x1-.29,3.42,3.68,.08,1.15); B('LampG',x1-.50,x1-.34,3.41,3.425,.85,1.0); B('Brand',x1-.555,x1-.285,3.415,3.685,.45,.58)   # charging post
    solid('Dach',x0-.2,x1+.2,y0-.35,y1+.25,H,H+.25); solid('Wand',x0,x1,y1-.17,y1-.03,0,H); solid('PfostenL',x0+.03,x0+.17,y0+.03,y0+.17,0,H); solid('PfostenR',x1-.17,x1-.03,y0+.03,y0+.17,0,H); solid('Saeule',x1-.62,x1-.22,3.35,3.75,0,1.15); solid('Drehteller',c-1.7,c+1.7,m-1.7,m+1.7,0,.075)
    solid('Wagen',c-.95,c+.95,m-2.2,m+2.2,.07,.88); BOX[-1]['yaw']=-14; solid('Kabine',c-.7,c+.7,m-.5,m+1.3,.88,1.2); BOX[-1]['yaw']=-14
def statue():
    g='Statue'; group(g)
    with at((SX,0,0)):
        B('Steel',-.80,.80,-.80,.80,0,.16,.02); B('White',-.66,.66,-.66,.66,.155,.74,.02); B('Steel',-.72,.72,-.72,.72,.735,.86,.02); B('Brand',-.67,.67,-.67,.67,.56,.64)
        B('Gold',-.36,.36,-.685,-.655,.26,.48)
        # saw blade, stands in the plinth
        cz,R=1.36,.62; n=18; pr=[]
        for i in range(n):
            a=math.tau*i/n; w=math.tau/n; pr+=[((R-.10)*math.sin(a),cz+(R-.10)*math.cos(a)),(R*math.sin(a+w*.12),cz+R*math.cos(a+w*.12)),((R-.03)*math.sin(a+w*.55),cz+(R-.03)*math.cos(a+w*.55))]
        prism('Nickel',pr,-.045,.045,'xz'); C('Gold',(0,-.075,cz),(0,.075,cz),.20,14); C('Steel',(0,-.095,cz),(0,.095,cz),.085,6)
        for s in(-1,1): B('Gold',s*.40-.10,s*.40+.10,-.13,.13,.855,1.02,.015)
        # chair on the blade
        z=1.93; B('Gold',-.16,.16,-.12,.12,z,z+.09,.01); B('Gold',-.44,.44,-.40,.40,z+.085,z+.14,.015); z+=.135
        for x in(-1,1): 
            taper('Gold',(x*.34,-.30,z-.004),(x*.27,-.24,z+.40),.055,.085); taper('Gold',(x*.34,.31,z-.004),(x*.27,.25,z+.40),.055,.085); taper('Gold',(x*.27,.25,z+.44),(x*.30,.33,z+1.02),.085,.06)
        B('Gold',-.36,.36,-.34,.34,z+.39,z+.48,.03)
        with at((0,.298,z+.88),(-.14,0,0)): B('Gold',-.35,.35,-.03,.03,-.13,.16,.025)
        with at((0,.272,z+.63),(-.14,0,0)): B('Gold',-.27,.27,-.022,.022,-.045,.045)
        solid('Sockel',-.8,.8,-.8,.8,0,.86); solid('Figur',-.62,.62,-.36,.36,.86,3.1)
def board():
    g='Board'; group(g); P=[]; w,h,d=1.7,2.1,2.0
    with at((BX,0,0)):
        B('Steel',-3.2,3.2,-.35,.35,-.15,.12,.02); B('Stone',-3.1,3.1,-.28,.28,.115,.22)
        for x in(-3,-1,1,3): B('Steel',x-.10,x+.10,-.10,.14,.21,4.06)
        for i,x in enumerate((-d,0,d)):
            B('White',x-.9,x+.9,-.07,.09,.60,.80); B('Brand',x-.91,x+.91,-.085,.10,.68,.74); B('Screen',x-w/2,x+w/2,-.05,.05,.9,.9+h)
            for a,b in((x-.9,x-w/2),(x+w/2,x+.9)): B('White',a,b,-.075,.075,.80,3.1)
            for a,b in((.80,.9),(.9+h,3.1)): B('White',x-w/2,x+w/2,-.075,.075,a,b)
            B('Brand',x-.9,x+.9,-.075,.075,3.1,3.96); P.append(dict(center=[BX+x,-.05,round(.9+h/2,3)],size=[w,h],normal=[0,-1,0]))
            B('Steel',x-.02,x+.02,-.52,-.06,4.0,4.057); B('Lamp',x-.55,x+.55,-.56,-.44,3.985,4.01); B('Steel',x-.6,x+.6,-.58,-.42,4.008,4.06)
        B('Steel',-3.2,3.2,-.16,.18,4.055,4.16,.02); f=-.075; z=3.52
        # coins
        X=-d
        for i in range(4): x=X-.24+.012*(i%2); C('Gold',(x,f-.03,z-.29+i*.115),(x,f-.03,z-.29+i*.115+.095),.17,8)
        C('Gold',(X+.17,f+.004,z-.08),(X+.17,f-.05,z-.08),.23,14); C('Amber',(X+.17,f-.04,z-.08),(X+.17,f-.062,z-.08),.15,10)
        # price tag
        with at((0,f,z),(0,math.radians(38),0)):
            prism('White',[(-.38,-.19),(.18,-.19),(.36,0),(.18,.19),(-.38,.19)],-.03,.004,'xz'); C('Brand',(.17,-.036,0),(.17,-.02,0),.055,10); B('Gold',-.27,.02,-.04,-.02,-.10,-.055); B('Gold',-.27,.02,-.04,-.02,.05,.095)
        # carton
        X=d; B('Carton',X-.32,X+.32,f-.03,f+.004,z-.29,z+.12); B('OakDark',X-.35,X+.35,f-.04,f+.004,z+.13,z+.27); B('Tape',X-.07,X+.07,f-.05,f+.0,z-.04,z+.275)
        solid('Tafel',-3.1,3.1,-.14,.18,0,4.16); solid('Fuss',-3.2,3.2,-.35,.35,0,.22)
    ANCH[g]=dict(origin=[BX,0,0],panels=P,order=['Vermoegen: Muenzstapel','Umsatz: Preisschild','Produktion: Karton'],view=[BX,-3.5,0])
def anchors():
    ANCH.update(VBase=dict(buy=[0,-20,None],origin=[0,0,0],landing=[0,-12,0],stairs=dict(top=[0,-13,0],bottom=[0,-17.9,-3],width=3.0),note='z null = Gelaendehoehe'),
        VHouse=dict(buy=[0,-.8,0],door=dict(center=[0,3.12,1.3],size=[2.0,2.49],normal=[0,-1,0]),inside=[-1.2,6.2,.07]),VGarden=dict(buy=[4.7,-6.4,.015],seat=[7.5,-5.6,.055]),VPool=dict(buy=[-2.9,-8.6,.015],water=dict(center=[-8,-8.75,.225],size=[5.4,3.7,.35]),deck=[-7.2,-3.2,.105]),
        VCar=dict(buy=[9.25,.6,0],car=dict(center=[9.25,6.0,.073],yaw=-14)),Statue=dict(origin=[SX,0,0],buy=[SX,-1.8,0]))
def build(): garden(); pool(); carport(); statue(); board(); anchors()

"""D6: the empty yard. Plot metres. Calm ground in one plane and building site clutter, all of it in the folder OPSite,
which the game already takes away with the first of Yard, H2Base, H3Base, H4Base, ZBase and KBase."""
from things import *
from base import _put
SAND,PALE,EARTH='BBA887','C8BA9A','AD9A79'
TRK=[(24,-28),(23.4,-24.5),(19,-21.5),(9,-19.6),(-2,-18.6),(-9,-17.6),(-12,-15),(-12,-10)]
def blob(x,y,rx,ry,a=0,s=0,n=9):
    r=random.Random(s); p=[]
    for i in range(n):
        t=tau*i/n; k=r.uniform(.84,1.14); u,v=rx*k*cos(t),ry*k*sin(t); c,q=cos(radians(a)),sin(radians(a)); p.append((x+u*c-v*q,y+u*q+v*c))
    return smooth(p,True,3)
def rounded(x0,x1,y0,y1,r):
    return [(cx+r*cos(a+i*pi/8),cy+r*sin(a+i*pi/8)) for cx,cy,a in((x1-r,y0+r,-pi/2),(x1-r,y1-r,0),(x0+r,y1-r,pi/2),(x0+r,y0+r,pi)) for i in range(5)]
def soil():
    cur['group']='LifeGround'
    out=[(-49.9,-44.9),(19.5,-44.9),(19.5,-28),(28.5,-28),(28.5,-44.9),(49.9,-44.9),(49.9,44.9),(-49.9,44.9)]
    # Soft edge of the lawn all around, open at the drive
    e=[]; r=random.Random(5)
    def w(k): return 2.2+1.5*sin(k*.9)+.9*sin(k*2.3+1)
    ex=lambda x,y,i:(x,y)
    for i,x in enumerate(range(31,45,5)): e.append((x+.5,-42.9+abs(w(i))*.45))
    for i,y in enumerate(range(-38,42,6)): e.append((46.9-w(i+3)*.8,y))
    for i,x in enumerate(range(42,-46,-6)): e.append((x,42.1-w(i+17)*.8))
    for i,y in enumerate(range(38,-42,-6)): e.append((-46.9+w(i+32)*.8,y))
    for i,x in enumerate(range(-42,18,6)): e.append((x,-42.6+w(i+46)*.7))
    edge=smooth(e[:-1],False,2)+[(17.6,-41.6),(19.5,-40),(19.5,-28),(28.5,-28),(28.5,-40),(30.2,-41.8)]
    hallpad=rounded(-40.6,-5.4,-12.6,16.6,3)
    lane=ribbon(smooth([(24,-28.05),(23.2,-24),(18.5,-20.8),(9,-19),(-2,-18.2),(-8.6,-16.9),(-11.6,-14.8),(-12.4,-12.75)],k=3),5.4)
    pale=[hallpad,lane,blob(21,27,10,5.6,-8,3),blob(33,-14,6.4,3.6,30,4)]
    dark=[blob(8,2,6.6,3.8,20,6),blob(-26,28,8,4.4,-6,7),blob(32,9,5.8,3.6,-25,8),blob(-22,-31,9,4,4,9),blob(39,-31,3.6,4.6,0,10)]
    green=[blob(-2,33,4.6,3.2,30,11),blob(12,-36,4.2,2.8,0,12),blob(-41.5,24.5,2.6,4.6,0,13,8) if 0 else blob(38,24,3.2,5,10,13)]
    loops=[out,edge]+pale+dark+green
    # Kept apart so that every inner loop has one colour
    def near(p,q): return min(hypot(a[0]-c[0],a[1]-c[1]) for a in p for c in q)
    for i,p in enumerate(loops[2:]):
        for q in loops[3+i:]: assert near(p,q)>.25 or {id(p),id(q)}=={id(hallpad),id(lane)},(p[0],q[0],near(p,q))
    vs,fs=fill(loops,0,lambda m:inside(m,out)); by={}
    for f in fs:
        m=sum((vs[i] for i in f),V((0,0)))/3
        c=LIMEG if not inside(m,edge) or any(inside(m,q) for q in green) else PALE if any(inside(m,q) for q in pale) else EARTH if any(inside(m,q) for q in dark) else SAND
        by.setdefault(c,[]).append(f)
    for c,q in by.items():
        ids=sorted({i for f in q for i in f}); k={i:j for j,i in enumerate(ids)}; _put('LifeGround',c,[(vs[i].x,vs[i].y,.01) for i in ids],[tuple(k[i] for i in f) for f in q])
LIMEG='8BAC56'
def barrow(x,y,a=0,full=GRAIN):
    with at(x,y,0,a):
        put(P,RED,[(-.24,-.34,.32),(.24,-.34,.32),(.24,.3,.32),(-.24,.3,.32),(-.36,-.62,.72),(.36,-.62,.72),(.36,.42,.66),(-.36,.42,.66)],[(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]); b(full,0,-.08,.71,.6,.84,.1)
        cyl(P,INK,(-.05,-.72,.2),(.05,-.72,.2),.2,8)
        for s in(-1,1): cyl(P,STEEL,(s*.05,-.72,.2),(s*.3,.95,.6),.025,4); b(STEEL,s*.24,.36,.17,.05,.05,.34)
def digger(x,y,a):
    with at(x,y,0,a):
        for s in(-1,1): xpr(INK,[(-1.15,.12),(-.95,0),(.95,0),(1.15,.12),(1.15,.42),(.95,.54),(-.95,.54),(-1.15,.42)],s*.72-.2,s*.72+.2); b(ZINC,s*.93,0,.27,.03,1.5,.2)
        b(STEEL,0,0,.5,1.1,1.0,.24); b(GOLD,0,.3,.98,1.6,1.7,.66,.08); b(INK,0,1.05,1.0,1.5,.34,.6,.06)
        # cab
        b(WATER,-.38,-.15,1.85,.78,1.0,1.1); b(GOLD,-.38,-.15,2.45,.92,1.16,.1)
        for s in(-.4,.4):
            for t in(-.52,.52): b(INK,-.38+s,-.15+t,1.86,.07,.07,1.14)
        # boom, arm, bucket
        cyl(P,GOLD,(.3,-.5,1.1),(.3,-1.7,2.75),.17,6,.13); cyl(P,GOLD,(.3,-1.6,2.8),(.3,-3.1,1.55),.13,6,.1); cyl(P,ZINC,(.3,-.7,.95),(.3,-1.45,2.2),.06,5); cyl(P,ZINC,(.3,-1.5,2.95),(.3,-2.5,2.3),.05,5)
        xpr(STEEL,[(-3.0,1.6),(-3.45,1.2),(-3.35,.75),(-2.85,.62),(-2.7,.95)],.0,.62)
        hull('Digger',0,.1,1.9,2.4,2.5); hull('DiggerArm',.3,-2.2,.7,2.0,1.6,.7)
def heap(x,y,r,h,c,s=0):
    n=9; R=random.Random(s); k=[R.uniform(.85,1.15) for _ in range(n)]
    put(P,c,[(x+r*f*k[i]*cos(tau*i/n),y+r*f*k[i]*sin(tau*i/n),h*z) for f,z in((1,0),(.62,.62),(.16,1)) for i in range(n)],[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(2) for i in range(n)]+[tuple(range(2*n,3*n))])
    hull('Heap',x,y,r*1.35,r*1.35,h*.62)
def trailer():
    with at(-43.25,-34,0,90):               # door towards the yard (+x)
        for u in(-2.2,0,2.2): b(ZINC,u,0,.17,.4,2.0,.34)
        b(CREAM,0,0,1.62,6,2.4,2.5,.05); b(BLUE,0,0,.56,6.04,2.44,.3); b(STEEL,0,0,2.9,6.2,2.6,.12)
        b(BLUE,1.7,-1.22,1.5,.95,.05,2.0); b(ZINC,2.02,-1.26,1.45,.06,.05,.2)
        for u in(-1.9,-.1): b(STEEL,u,-1.21,1.85,1.3,.05,1.0); b(WATER,u,-1.23,1.85,1.14,.05,.84)
        for i in range(2): b(GRAIN,1.7,-1.45-.32*(1-i),.12+.22*i,1.1,.36,.1); 
        b(GRAIN,1.7,-1.6,.05,1.0,.7,.1); hull('SiteTrailer',0,0,6,2.4,2.95)
def clutter():
    cur['group']='LifeSite'
    trailer()
    with at(-43.5,-29.6,0,90): b(RED,0,0,1.15,1.1,1.1,2.1,.04); b(CREAM,0,0,2.26,1.16,1.16,.14); b(CREAM,0,-.55,1.1,.76,.05,1.75); b(STEEL,.26,-.59,1.1,.05,.05,.18); b(STEEL,0,0,.06,1.2,1.2,.12); hull('Toilet',0,0,1.2,1.2,2.3)
    with at(-43.6,-26.1,0,90):               # frame for a sign, empty
        for s in(-1.3,1.3): b(GRAIN,s,.06,1.3,.12,.12,2.6)
        b(CREAM,0,0,1.75,2.9,.06,1.5); b(GOLD,0,-.04,2.38,2.8,.04,.16); b(BLUE,0,-.04,1.6,1.3,.04,.9); xpr(CREAM,[(0,0)]*0 or [(-.1,1.3),(-.08,1.3),(-.08,1.9),(-.1,1.9)],-.3,.3); hull('SiteSign',0,0,2.9,.2,2.6)
    # Digger at the east edge with its heap and trench
    digger(41.2,-7.2,20); heap(42.6,-12.2,2.0,1.15,GRAIN,3); barrow(38.2,-11.6,-60)
    for u,v in((38.9,-4.2),(39.4,-14.6)): cone(u,v)
    # Timber and bricks beside the outline of the second hall
    timber(28.2,31.6,4.6,1.7,4,12); timber(27.4,28.4,3.6,1.3,2,12); load('brick',21.6,32.0,0,8); load('bag',22.9,30.2,0,20); barrow(23.6,28.6,150,ZINC)
    for u,v in((24.6,33.4),): cone(u,v)
    with at(17.4,30.6,0,-30):                # mixer
        for s in(-1,1): cyl(P,STEEL,(s*.5,.45,0),(s*.42,0,.95),.04,5); cyl(P,STEEL,(s*.5,-.45,0),(s*.42,0,.95),.04,5)
        cyl(P,GOLD,(0,.3,.85),(0,-.12,1.12),.3,9,.44); cyl(P,GOLD,(0,-.12,1.12),(0,-.5,1.36),.44,9,.25); b(BLUE,.56,.1,.9,.2,.4,.36); hull('Mixer',0,0,1.2,1.1,1.5)
    # In the middle of the field: table with the plan, covered stack, panels
    with at(13,7,0,25):
        for s in(-.7,.7):
            for t in(-1,1): cyl(P,GRAIN,(s,t*.42,0),(s,t*.08,.84),.045,4)
        b(OAK,0,0,.87,2.1,.95,.06); b(BLUE,.1,0,.905,1.2,.7,.012); b(CREAM,.1,.05,.914,.7,.03,.008); b(CREAM,-.15,0,.914,.03,.5,.008); post(P,GOLD,-.8,.1,.9,1.05,.15,8,.7); post(P,GOLD,-.8,.1,.9,.92,.2,8); hull('PlanTable',0,0,2.1,1,1)
    with at(17.2,9.6,0,-12):
        pallet(P,-.65,0,0,low=True); pallet(P,.65,0,0,low=True); prism(P,BLUE,mesh.R(-1.25,1.25,-.5,.5),.12,1.05,.9); [b(CREAM,s*.6,0,.6,.05,1.0,.98) for s in(-1,1)]; hull('Covered',0,0,2.5,1.05,1.05)
    with at(11.8,11.4,0,60):
        for i in range(5): b((WOOD,OAK)[i%2],.04*(i%3),0,.08+.09*i,2.4,1.2,.08)
        hull('Panels',0,0,2.5,1.2,.5)
    cone(9.8,9.6)
    # Pipes in the north west
    with at(-31.5,31.5,0,8):
        for j,n in enumerate((3,2)):
            for i in range(n):
                y=(i-(n-1)/2)*.66; z=.33+.57*j; cyl(P,STONE,(-1.9,y,z),(1.9,y,z),.32,9,None,False)
                for s in(-1,1): put(P,INK,[(s*1.905,y+.24*cos(tau*k/7),z+.24*sin(tau*k/7)) for k in range(7)],[tuple(range(7))[::s]])
        for s in(-1.2,1.2): b(GRAIN,s,1.12,.12,.2,.3,.24); b(GRAIN,s,-1.12,.12,.2,.3,.24)
        hull('Pipes',0,0,3.8,2.1,1.2)
    heap(-25.6,33.4,1.9,.9,STONE,7); cone(-34.4,29.6)
    # Survey stakes, marking corners outside of every building
    for u,v in((37,13.2),(37,18.4),(3.2,40.2),(-5.6,40.2),(-41.2,17.2),(37.6,-28.2),(37.9,32.0)):
        b(OAK,u,v,.45,.07,.07,.9); b(RED,u,v,.84,.09,.09,.14); prism(P,RED,[(u+.04,v-.01),(u+.34,v-.01),(u+.34,v+.01),(u+.04,v+.01)],.62,.8)
    # Barrier in the south east corner
    for u in(39.6,):
        for s in(-.8,.8): b(STEEL,u+s,-41.4,.5,.06,.4,1.0)
        b(CREAM,u,-41.4,.86,2.0,.05,.24); [b(RED,u+s,-41.43,.86,.34,.03,.24) for s in(-.75,0,.75)]
        hull('Barrier',u,-41.4,2.0,.4,1)
def build(): soil(); clutter(); tracks()
def tracks():
    "Copy of the smooth tyre tracks of the package f1-fixes (B4), which there share a mesh with the old patches."
    f=here.parent/'f1-fixes'/'F1_Fixes.blend'
    if not f.exists(): print('WARNING no f1-fixes, no tyre tracks'); return
    cur['group']='LifeTrack'
    for o in lib('opus/f1-fixes/F1_Fixes.blend',lambda n:n in('Ground_A58E6B','Ground_BBA887')):
        q=[o.matrix_basis@v.co for v in o.data.vertices]; fs=[tuple(p.vertices) for p in o.data.polygons if min(q[i].z for i in p.vertices)>.0112]
        ids=sorted({i for t in fs for i in t}); k={i:j for j,i in enumerate(ids)}; print('track',o.name,len(fs),sorted({round(q[i].z,4) for i in ids})); _put('t',o.name[-6:],[tuple(q[i]) for i in ids],[tuple(k[i] for i in t) for t in fs])

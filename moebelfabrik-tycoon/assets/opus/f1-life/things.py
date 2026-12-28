"""Props for yards, parks and building sites. Front is -y, origin on the ground."""
from base import *
b=lambda c,*a,**k: box(P,c,*a,**k)
def wheel(x,y,r,w,n=10):
    s=1 if x>0 else -1
    cyl(P,INK,(x-w/2,y,r),(x+w/2,y,r),r,n); cyl(P,ZINC,(x+s*w/2,y,r),(x+s*(w/2+.03),y,r),r*.5,6)
def container(c,L=6,z=0,a=0,x=0,y=0,h=True):
    "Long side along y, doors at -y."
    with at(x,y,z,a):
        W,H=2.4,2.55; n=round(L/1.2); e=[]
        for i in range(n):
            t=-L/2+.12+(L-.24)*i/n; d=(L-.24)/n; e+=[(W/2-.03,t),(W/2-.03,t+d*.45),(W/2-.1,t+d*.55),(W/2-.1,t+d*.95)]
        prism(P,c,e+[(-u,-v) for u,v in e],.14,H-.1,1,False)
        for s in(-1,1):
            b(c,s*(W/2-.06),0,H-.07,.12,L-.02,.16)
            for t in(-1,1): b(c,s*(W/2-.07),t*(L/2-.07),H/2+.01,.15,.15,H)
            b(CREAM,s*.58,-L/2+.06,H/2,1.02,.05,H-.36); 
            for u in(.3,.84): b(STEEL,s*u,-L/2+.02,H/2,.045,.05,H-.3)
        b(c,0,L/2-.09,H/2,W-.3,.06,H-.3)
        for t in(-1,1):
            for z_ in(.09,H-.07): b(c,0,t*(L/2-.07),z_,W-.2,.12,.16)
        if h: hull('Container',0,0,W,L,H)
def carton(x,y,z,w,d,h,c=OAK): b(c,x,y,z+h/2,w,d,h); b(CREAM,x,y,z+h+.004,.09,d+.01,.012)
def load(kind,x,y,z=0,a=0,h=True,n=2):
    "Loaded pallet."
    with at(x,y,z,a):
        b(GRAIN,0,0,.05,1.1,.7,.1); b(WOOD,0,0,.122,1.2,.8,.046); t=.146
        if kind=='box':
            for i in range(n): b((OAK,WOOD)[i%2],0,0,t+.24+.47*i,1.1-.05*(i%2),.74,.45,.02)
            b(CREAM,0,0,t+.47*n*.5,.1,.78,.47*n-.02); t+=.47*n
        elif kind=='bag':
            for i in range(n+1):
                for s in(-1,1): b(CREAM,s*.28,0,t+.1+.19*i,.53,.74-.06*(i%2),.17,.05)
            t+=.19*(n+1)
        elif kind=='brick': b(RED,0,0,t+.33,1.05,.72,.66); b(CREAM,0,0,t+.33,.08,.74,.68); b(CREAM,.35,0,t+.33,.08,.74,.68); t+=.66
        elif kind=='drum':
            for i in range(4): post(P,(BLUE,RED,BLUE,GOLD)[i],(i%2-.5)*.56,(i//2-.5)*.38,t,t+.7,.19,8)
            t+=.7
        elif kind=='ibc':
            b(CREAM,0,0,t+.5,1.04,.74,.94,.05)
            for z_ in(.05,.36,.67,.98): b(ZINC,0,0,t+z_,1.12,.8,.035)
            for s in(-1,1):
                for u in(-.54,-.18,.18,.54): b(ZINC,u,s*.39,t+.5,.035,.035,1)
            post(P,INK,0,0,t+.96,t+1.05,.14,8); t+=1
        if h: hull('Load',0,0,1.2,.8,t)
        return t
def timber(x,y,L=4,W=1.6,n=4,a=0,z=0,h=True,c=(OAK,WOOD)):
    "Sawn boards in layers with stickers."
    with at(x,y,z,a):
        for s in(-.36,0,.36): b(GRAIN,s*L,0,.06,.14,W,.12)
        for i in range(n):
            m=3
            for k in range(m): b(c[(i+k)%2],.05*((i*2+k)%3-1),(k-1)*W/m,.12+.13+.29*i,L-.12*((i+k)%2),W/m-.04,.25)
            if i<n-1:
                for s in(-.36,.36): b(GRAIN,s*L,0,.12+.29*i+.27,.08,W,.04)
        for s in(-.25,.25): b(INK,s*L,0,.13+.145*n,.05,W+.03,.29*n)
        if h: hull('Timber',0,0,L,W,.12+.29*n)
def logs(x,y,L=4,n=4,a=0,r=.24,z=0,h=True):
    with at(x,y,z,a):
        for j in range(n):
            for i in range(n-j):
                Y,Z=(i-(n-j-1)/2)*2*r*1.01,r+j*r*1.74; d=.12*((i*3+j)%3-1); q=r*(.9+.05*((i+j)%3))
                cyl(P,GRAIN,(-L/2+d,Y,Z),(L/2+d,Y,Z),q,6,None,False)
                for s in(-1,1): put(P,OAK,[(s*(L/2+.01)+d,Y+q*cos(tau*i_/6),Z+q*sin(tau*i_/6)) for i_ in range(6)],[tuple(range(6))[::s]])
        for s in(-.4,.4):
            for t in(-1,1): b(STEEL,s*L,t*(n*r+.09),.62,.1,.1,1.24)
        if h: hull('Logs',0,0,L,n*r*2,n*r*1.8)
def truck(c,body='box',L=6.2,cargo=None):
    "Rear end at y=0, cab towards -y. Load floor 1.1 m."
    F=-L-.25
    for s in(-1,1):
        b(INK,s*.42,-L/2-.7,.72,.16,L+1.2,.24)
        wheel(s*.98,-1.5,.48,.4); wheel(s*1.0,F-.75,.48,.3)
        b(INK,s*1.0,-1.5,1.03,.44,1.3,.06); b(ZINC,s*.92,-L*.55,.66,.3,1.2,.5); b(RED,s*.95,.0,.78,.3,.05,.16)
    b(INK,0,-.06,.56,2.2,.08,.14)
    # Cab
    xpr(c,[(F,.62),(F,2.62),(F-.45,2.75),(F-1.35,2.62),(F-1.72,1.72),(F-1.8,.62)],-1.13,1.13)
    xpr(INK,[(F-1.42,2.5),(F-1.74,1.76),(F-1.76,1.76),(F-1.44,2.5)],-1.0,1.0); b(INK,0,F-.85,.56,2.3,1.94,.26); b(ZINC,0,F-1.8,1.12,1.5,.07,.5); b(INK,0,F-1.86,.55,2.32,.14,.32)
    for s in(-1,1):
        xpr(WATER,[(F-.4,1.72),(F-.4,2.42),(F-1.2,2.42),(F-1.5,1.72)],s*1.14-.012,s*1.14+.012); b(INK,s*1.31,F-1.52,1.95,.1,.16,.5); b(CREAM,s*.85,F-1.93,.6,.34,.04,.18)
    if body=='box':
        b(CREAM,0,-L/2,2.42,2.44,L,2.6,.04)
        for z_ in(1.13,3.7): b(c,0,-L/2,z_,2.48,L+.03,.12)
        b(c,0,-L/2,2.25,2.47,L*.985,.42); b(STEEL,0,.02,2.4,2.1,.03,2.2)
        for u in(-.3,.3): b(ZINC,u,.05,2.4,.05,.05,2.2)
        H=3.76
    else:
        b(STEEL,0,-L/2,1.02,2.5,L,.18); b(c,0,-L-.02,1.65,2.44,.1,1.4 if body=='flat' else 2.7); H=1.12
        if body=='open':
            for s in(-1,1):
                for y in(-.06,-L/2,-L+.1): b(ZINC,s*1.17,y,2.3,.09,.09,2.4)
                for y in(-.5,-L+.55): b(c,s*1.2,y,2.28,.05,.75,2.3)
            b(CREAM,0,-L/2,3.55,2.46,L,.12); H=3.6
        elif body=='tank':
            n=12; cyl(P,CREAM,(0,-.25,2.2),(0,-L+.2,2.2),1.08,n); cyl(P,c,(0,-1.5,2.2),(0,-1.9,2.2),1.1,n,None,False); cyl(P,c,(0,-L+1.9,2.2),(0,-L+1.5,2.2),1.1,n,None,False)
            b(STEEL,0,-L/2,3.32,.5,L-1.4,.06)
            for y in(-1.9,-L+1.7): b(STEEL,0,y,1.3,1.9,.3,.5); post(P,STEEL,0,y,3.3,3.5,.24,8)
            H=3.3
        if cargo: cargo()
    hull('Truck',0,-L/2,2.5,L,H); hull('Cab',0,F-.9,2.3,1.95,2.72)
def cone(x,y,z=0): b(INK,x,y,z+.02,.36,.36,.04); post(P,RED,x,y,z+.04,z+.3,.13,5,.62,False,0,False); post(P,CREAM,x,y,z+.3,z+.42,.082,5,.68,False,0,False); post(P,RED,x,y,z+.42,z+.6,.055,5,.3,False,0)
def bin4(x,y,c,a=0,z=0):
    with at(x,y,z,a):
        prism(P,c,mesh.R(-.62,.62,-.42,.42),.16,1.05,1.12); b(INK,0,.02,1.1,1.42,1.0,.09); b(INK,0,-.52,.98,1.0,.06,.06)
        for s in(-1,1): b(INK,s*.5,0,.09,.1,.6,.16)
def skip(c,cargo,x=0,y=0,a=0):
    "Open roll-off skip, 5 m."
    with at(x,y,0,a):
        for s in(-1,1): xpr(c,[(-2.5,.75),(-2.1,.2),(2.3,.2),(2.5,1.5),(-2.5,1.5)],s*1.1-.05,s*1.1+.05); b(STEEL,s*.6,0,.1,.16,4.4,.2)
        for y_ in(-1.5,-.5,.5,1.5):
            for s in(-1,1): b(c,s*1.17,y_,.86,.06,.1,1.24)
        xpr(c,[(-2.5,.75),(-2.1,.2),(2.3,.2),(2.5,1.5),(2.42,1.5),(2.22,.3),(-2.05,.3),(-2.42,.8),(-2.42,1.5),(-2.5,1.5)],-1.06,1.06)
        for s in(-1,1): b(STEEL,s*1.1,0,1.52,.14,5.04,.08)
        for i in range(9): 
            w=rnd.uniform(.5,1.3)
            with at(rnd.uniform(-.55,.55),-1.8+i*.46,1.25+rnd.uniform(-.1,.2),rnd.uniform(0,90),rnd.uniform(-25,25)): b(cargo[i%len(cargo)],0,0,0,w,rnd.uniform(.2,.6),.14 if i%2 else .34)
        b(cargo[0],0,.1,1.0,2.0,4.2,.4); hull('Skip',0,0,2.3,5,1.55)
def fence(pts,H=1.7,c=STEEL,rails=2,bars=0,z=lambda u,v:0,h=True):
    for p,q in zip(pts,pts[1:]):
        l=hypot(q[0]-p[0],q[1]-p[1]); n=max(1,round(l/4.4)); a=degrees(atan2(q[1]-p[1],q[0]-p[0]))
        for i in range(n+1): 
            u,v=p[0]+(q[0]-p[0])*i/n,p[1]+(q[1]-p[1])*i/n
            if i<n or q==pts[-1] and q!=pts[0]: b(c,u,v,z(u,v)+H/2-.05,.08,.08,H+.1)
        for i in range(n):
            s=[(p[0]+(q[0]-p[0])*t/n,p[1]+(q[1]-p[1])*t/n) for t in(i,i+1)]; e=[z(*k) for k in s]
            for j in range(rails):
                zz=.18+(H-.3)*j/max(1,rails-1); cyl(P,c,(*s[0],e[0]+zz),(*s[1],e[1]+zz),.028,4,None,False)
            for j in range(bars):
                t=(j+1)/(bars+1); u,v=s[0][0]+(s[1][0]-s[0][0])*t,s[0][1]+(s[1][1]-s[0][1])*t; zz=e[0]+(e[1]-e[0])*t
                b(c,u,v,zz+H/2,.09,.03,H-.12,0,a) if H<1.3 else rod(P,c,(u,v,zz+.18),(u,v,zz+H-.12),.02)
        if h:
            m=((p[0]+q[0])/2,(p[1]+q[1])/2); hull('Fence',*m,l,.12,H,min(z(*p),z(*q)),a)
def bench(x,y,a=0,z=0,h=True):
    with at(x,y,z,a):
        for s in(-1,1): b(STEEL,s*.66,.02,.2,.07,.42,.46); b(STEEL,s*.66,.25,.62,.07,.06,.5)
        for i in(-1,1): b(WOOD,0,i*.12,.45,1.7,.2,.05)
        b(WOOD,0,.22,.74,1.7,.045,.22)
        if h: hull('Bench',0,.05,1.7,.5,.5)
def litter(x,y,z=0,c=PETROL): post(P,c,x,y,z+.02,z+.8,.2,8,1.12); post(P,INK,x,y,z+.8,z+.9,.24,8,.8)
def bike(x,c,z=0):
    r=.32
    for y in(-.5,.5):
        q=[ring(0,0,k,8) for k in(r,r-.055)]; vs=[]
        for i in range(8): vs+=[(x-.02,y+q[0][i][0],z+r+q[0][i][1]),(x+.02,y+q[0][i][0],z+r+q[0][i][1]),(x,y+q[1][i][0],z+r+q[1][i][1])]
        put(P,INK,vs,[f for i in range(8) for f in((3*i,3*i+1,3*((i+1)%8)+1,3*((i+1)%8)),(3*i+1,3*i+2,3*((i+1)%8)+2,3*((i+1)%8)+1),(3*i+2,3*i,3*((i+1)%8),3*((i+1)%8)+2))])
    k=lambda a,b_,w=.022: rod(P,c,(x,a[0],z+a[1]),(x,b_[0],z+b_[1]),w)
    A,B,C,D=(-.5,r),(-.38,.84),(.16,.8),(.03,.3); k(A,B); k((-.42,.7),C); k((-.42,.66),D); k(C,D); k(D,(.5,r)); k((.12,.7),(.5,r))
    rod(P,INK,(x-.25,-.34,z+.95),(x+.25,-.34,z+.95),.022); rod(P,INK,(x,-.38,z+.84),(x,-.34,z+.95),.022); b(INK,x,.2,z+.85,.13,.26,.06)
def bikes(x,y,n,cs,a=0,z=0):
    "Rack with roofless hoops; None leaves a place empty."
    with at(x,y,z,a):
        for i in range(n):
            u=(i-(n-1)/2)*.75
            for s in(-.32,.32): b(ZINC,u,s,.35,.05,.05,.74)
            b(ZINC,u,0,.73,.05,.68,.05)
            if i<len(cs) and cs[i]: bike(u+.2,cs[i])
        hull('BikeRack',0,0,n*.75,.9,.8)
def shelter(x,y,a=0,z=0,c=PETROL):
    "Small smoking place: roof, bench, ash stand, screen of shrubs."
    with at(x,y,z,a):
        flat(P,STONE,mesh.R(-1.7,1.7,-1.1,1.1),.025)
        for s in(-1,1):
            for t in(-.9,.9): b(STEEL,s*1.45,t,1.15,.08,.08,2.3+(.12 if t>0 else 0))
        xpr(c,[(-1.25,2.28),(1.2,2.44),(1.2,2.54),(-1.25,2.38)],-1.7,1.7); b(WATER,0,.92,1.35,2.76,.03,1.3); b(STEEL,0,.92,.66,2.8,.05,.06)
        bench(-.2,.45,0,0,False); post(P,ZINC,1.12,-.35,0,.85,.09,7); post(P,INK,1.12,-.35,.85,.92,.15,7)
        b(STEEL,-2.15,0,.24,.5,1.9,.48); [shrub(P,-2.15,v,.45,.34,.65) for v in(-.6,0,.6)]
        hull('Shelter',0,.92,3,.12,2.4); hull('ShelterRoof',0,0,3.4,2.4,.2,2.35)
def lines(rects,c=CREAM,z=.02):
    for r in rects: flat(P,c,mesh.R(*r),z)
def hatch(x0,x1,y0,y1,c=GOLD,z=.02,w=.16):
    lines([(x0,x1,y0,y0+w),(x0,x1,y1-w,y1),(x0,x0+w,y0+w,y1-w),(x1-w,x1,y0+w,y1-w)],c,z); R=mesh.R(x0+w,x1-w,y0+w,y1-w); t=x0-(y1-y0)+.8
    while t<x1:
        p=mesh.clip([(t,y0),(t+.22,y0),(t+.22+y1-y0,y1),(t+y1-y0,y1)],R)
        if len(p)>2: flat(P,c,p,z)
        t+=1.1
def parasol(x,y,c,z=0):
    post(P,ZINC,x,y,z,z+2.3,.035,5); n=8; r=ring(x,y,1.35,n); o=(x,y,z+2.75)
    for i in range(n): t=[(*r[i],z+2.2),(*r[(i+1)%n],z+2.2),o]; put(P,(c,CREAM)[i%2],t+[(u,v,w-.02) for u,v,w in t],[(0,1,2),(5,4,3)])
def table(x,y,z=0,c=OAK): post(P,STEEL,x,y,z,z+.7,.05,6); post(P,c,x,y,z+.7,z+.76,.5,10,1,True); hull('Table',x,y,.8,.8,.76,z)
def picnic(x,y,a=0,z=0):
    with at(x,y,z,a):
        for i in(-1,0,1): b(WOOD,0,i*.26,.74,1.9,.23,.06)
        for s in(-1,1):
            b(WOOD,0,s*.72,.45,1.9,.28,.06); b(GRAIN,s*.65,0,.4,.09,1.6,.08)
            for t in(-1,1): cyl(P,GRAIN,(s*.65,t*.62,-.05),(s*.65,t*.22,.72),.05,4)
        hull('Picnic',0,0,1.9,1.7,.76)
def flowers(x,y,r,z=0,cs=(RED,GOLD,CREAM),n=7):
    "Low mound with coloured heads."
    post(P,LEAF,x,y,z-.05,z+.22,r,8,.8)
    for i in range(n):
        q=r*.72*sqrt((i+.5)/n); a=i*2.4; u,v=x+q*cos(a),y+q*sin(a); post(P,cs[i%len(cs)],u,v,z+.2,z+.37,.1,5,.7)
def bed(pts,cs=(RED,GOLD,CREAM),lift=.12,gap=.85):
    "Planted bed that belongs to a path or a square."
    drape(GRAIN,pts,lift,1.6,.25); xs=[p[0] for p in pts]; ys=[p[1] for p in pts]; k=0; y=min(ys)+gap/2
    while y<max(ys):
        x=min(xs)+gap/2+(k%2)*gap/2
        while x<max(xs):
            if inside((x,y),pts) and min(hypot(x-p[0],y-p[1]) for p in pts)>.28:
                z=G(x,y)+lift-.02; j=int(x*7+y*13)%5
                if j==0: shrub(P,x,y,z,.27,.5)
                else: post(P,LEAF,x,y,z,z+.2,.24,6,.7); post(P,cs[j%len(cs)],x,y,z+.2,z+.36,.17,6,.55)
            x+=gap
        y+=gap; k+=1
def forklift(x,y,a):
    "Light version of the forklift in trade/parts.py, same size and colours."
    with at(x,y,0,a):
        b(GOLD,0,.25,.62,1.1,1.5,.62,.05); b(INK,0,1.15,.66,1.14,.5,.86,.06); b(GOLD,0,.98,1.02,1.0,.5,.3); b(INK,0,.45,1.05,.56,.55,.16); b(INK,0,.74,1.34,.54,.14,.6)
        cyl(P,INK,(0,-.38,.9),(0,-.12,1.25),.03,4,None,False); cyl(P,INK,(0,-.13,1.23),(0,-.09,1.29),.2,7)
        for s in(-1,1):
            wheel(s*.53,-.35,.32,.22,8); wheel(s*.53,.95,.27,.22,8)
            b(STEEL,s*.47,-.4,1.5,.07,.07,1.25); b(STEEL,s*.47,.9,1.62,.07,.07,.95); b(STEEL,s*.3,-.72,1.35,.1,.14,2.5); b(ZINC,s*.28,-1.38,.1,.13,1.1,.05); b(ZINC,s*.28,-.86,.4,.13,.06,.6)
        b(STEEL,0,.25,2.14,1.02,1.4,.07)
        for z in(.35,2.5): b(STEEL,0,-.72,z,.7,.12,.1)
        b(STEEL,0,-.84,.5,.9,.06,.3); post(P,RED,.3,.8,2.17,2.31,.07,5); hull('Forklift',0,.35,1.2,2.1,2.15); hull('ForkliftForks',0,-1.3,.7,1.25,.6)

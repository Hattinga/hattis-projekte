"""Shop types. Same frame as homes.py. Signs carry symbols only."""
from hkit import *
from homes import steps,lamp,dormer,canopy
def awning(k,x,y,z,w,a,b='White',d=1.35,drop=.55,n=None):
    n=n or max(4,round(w/.6))
    for i in range(n):
        c=a if i%2==0 else b;x0,x1=x-w/2+i*w/n,x-w/2+(i+1)*w/n
        k.poly(c,[(x0,y-d,z),(x1,y-d,z),(x1,y,z+drop),(x0,y,z+drop)])
        k.poly(c,[(x1,y-d,z-.02),(x0,y-d,z-.02),(x0,y,z+drop-.02),(x1,y,z+drop-.02)])
        k.poly(c,[(x0,y-d,z-.25),(x1,y-d,z-.25),(x1,y-d,z),(x0,y-d,z)])
        k.poly(c,[(x1,y-d+.02,z-.25),(x0,y-d+.02,z-.25),(x0,y-d+.02,z-.02),(x1,y-d+.02,z-.02)])
def disc(k,col,r,y0,y1,n=14):
    k.extrude(col,[(r*cos(tau*i/n),r*sin(tau*i/n)) for i in range(n)],y0,y1,'t')
def cup(k,c):
    k.extrude(c,[(-.3,-.3),(.2,-.3),(.32,.12),(-.42,.12)],-.2,-.1,'t')
    k.box(c,.44,-.15,.02,.24,.08,.07);k.box(c,.52,-.15,-.17,.07,.08,.2);k.box(c,.38,-.15,-.2,.2,.08,.07)
    k.box(c,-.05,-.15,-.45,.9,.1,.08)
    for x in(-.25,.1):k.beam(c,(x,-.15,.2),(x+.09,-.15,.36),.07);k.beam(c,(x+.09,-.15,.36),(x,-.15,.52),.07)
def pretzel(k,c):
    P=[(-.12,-.42),(.3,.2),(.5,.12),(.52,-.18),(.2,-.42),(-.2,-.42),(-.52,-.18),(-.5,.12),(-.3,.2),(.12,-.42)]
    P=[(-.34,.36),(.02,.02),(.36,-.32)]
    L=[(-.32,-.34),(.05,.0),(.34,.32),(.55,.2),(.56,-.1),(.3,-.42),(0,-.5),(-.3,-.42),(-.56,-.1),(-.55,.2),(-.34,.32),(-.05,.0),(.32,-.34)]
    for i,(a,b) in enumerate(zip(L,L[1:])):k.beam(c,(a[0],-.17-.012*(i%2)-.02*(i>8),-a[1]),(b[0],-.17-.012*(i%2)-.02*(i>8),-b[1]),.14)
def wrench(k,c,g):
    n=7
    for i in range(n):
        a=tau*i/n
        k.beam(g,(.42*cos(a),-.15,.42*sin(a)),(.68*cos(a),-.15,.68*sin(a)),.17)
    k.extrude(g,[(.5*cos(tau*i/12),.5*sin(tau*i/12)) for i in range(12)],-.2,-.1,'t')
    k.extrude(c,[(.2*cos(tau*i/8),.2*sin(tau*i/8)) for i in range(8)],-.24,-.2,'t')
def sign(k,x,y,z,sym,back,*c,r=.95):
    with k.at(x,y,z):disc(k,back,r,-.1,0);sym(k,*c)
def table(k,x,y,z,top,par=None):
    with k.at(x,y,z):
        k.cyl(top,0,0,.72,.45,.05,6,cap='t');k.box('Slate',0,0,0,.09,.09,.72,'tb');pass
        for q in(-1,1):
            k.box(top,q*.8,0,.4,.42,.42,.06);k.box(top,q*1.0,0,.4,.05,.42,.45,'b');k.box('Slate',q*.8,0,0,.3,.3,.4,'tb')
        if par:
            k.box('White',0,0,.77,.06,.06,1.6,'tb');n=6;R=1.45
            for i in range(n):
                a,b=tau*i/n,tau*(i+1)/n;c=par if i%2 else 'White'
                p,q=(R*cos(a),R*sin(a),2.1),(R*cos(b),R*sin(b),2.1)
                k.poly(c,[p,q,(0,0,2.75)]);k.poly(c,[(q[0],q[1],2.08),(p[0],p[1],2.08),(0,0,2.73)])
def tub(k,x,y,c,z=.08):
    k.box('Brown',x,y,z,1.3,.5,.45,'b');k.box('Hedge',x,y,z+.45,1.2,.42,.3,'b')
    k.box(c,x,y,z+.72,.95,.26,.13,'b')
def cafe(k,v,r):
    w,d,h,g=12.4,8.4,6.1,3.5;cy=3.4;f=cy-d/2;W,R=v['wall'],v['roof'];A=v['acc']
    with k.at(0,cy):
        P=[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]
        k.wall(v['wall2'],P[0],P[1],0,3.3,[glass(-3.7,.55,3.8,2.1,mull=(1/3,2/3)),door(0,v['door'],w=1.5,h=2.35),glass(3.7,.55,3.8,2.1,mull=(1/3,2/3))],0,.3,trim=v['trim'])
        k.wall(W,P[0],P[1],3.3,h,[win(-3.9,4.2,1.35,1.4),win(3.9,4.2,1.35,1.4)],0)
        for a in(1,3):k.wall(W,P[a],P[(a+1)%4],0,h,[lite(-2,1.2),lite(0,4.2),lite(0,h+.7,1.1,1.1)],g,.3)
        k.wall(W,P[2],P[3],0,h,[door(-3.8,v['door']),lite(0,1.2),lite(3.6,1.2),lite(-3.6,4.2),lite(3.6,4.2)],0,.3)
        k.box('White',0,-d/2-.06,3.22,w+.12,.12,.2,'n')
        k.gable(R,w,d,h,g,.65,.5)
        for x in(-3.4,3.4):dormer(k,x,-2.9,d,h,g,h+.75,W,R,1.7,1.35)
        k.chimney(4.2,1.3,h+1.8,h+g+.6);lamp(k,-1.1,-d/2,2.4);lamp(k,1.1,-d/2,2.4)
    awning(k,-3.7,f,2.62,4.2,A);awning(k,3.7,f,2.62,4.2,A)
    sign(k,0,f-.02,4.7,cup,A,'White')
    steps(k,0,f,2.4,.9)
    for x,y in((-5.6,-5.2),(5,-5.4)):table(k,x,y,.1,'Oak',A)
    for x in(-8.6,-5.2,5.2,8.6):tub(k,x,-9.2,v['fl'] or 'Gold')
    return dict(boxes=[(0,cy,0,w,d,h+g*.5)],keep=[(-6.9,6.9,f-1.4,cy+5)],doors=[(0,f-1.2)],back=cy+d/2,terr=None,deck=(-10,10,-9.6,f))
def bakery(k,v,r):
    W,R=v['wall'],v['roof'];A=v['acc'];cy=1.6;w,d,c=12,9.6,3.2;H=6.3
    P=[(-w/2,-d/2),(w/2-c,-d/2),(w/2,-d/2+c),(w/2,d/2),(-w/2,d/2)]
    n=len(P)
    with k.at(0,cy):
        lo=[[glass(-1.9,.55,3.4,2.1,mull=(1/3,2/3)),glass(2.2,.55,3.2,2.1,mull=(1/3,2/3))],[door(0,v['door'],w=1.7,h=2.4)],[glass(-.6,.55,3.4,2.1,mull=(1/3,2/3))],[door(3.6,v['door']),lite(-.4,1.2),lite(-3.6,1.2)],[lite(-2,1.2),lite(2,1.2)]]
        up=[[win(-2.6,4.2,1.35,1.4),win(0,4.2,1.35,1.4),win(2.6,4.2,1.35,1.4)],[],[win(-1.3,4.2,1.35,1.4),win(1.4,4.2,1.35,1.4)],[lite(-3.6,4.2),lite(0,4.2),lite(3.6,4.2)],[lite(-2,4.2),lite(2,4.2)]]
        cen=(0,.4)
        def off(o):
            Q=[]
            for i in range(n):
                a,b,e=P[i-1],P[i],P[(i+1)%n]
                u=(Vector(b)-Vector(a)).normalized();t=(Vector(e)-Vector(b)).normalized()
                N1,N2=Vector((u.y,-u.x)),Vector((t.y,-t.x));m=(N1+N2);m=m/(m.dot(N1))
                Q.append((b[0]+m.x*o,b[1]+m.y*o))
            return Q
        for i in range(n):
            a,b=P[i],P[(i+1)%n]
            k.wall(v['wall2'],a,b,0,3.2,lo[i],0,.3,trim=v['trim']);k.wall(W,a,b,3.2,H,up[i])
        def ring(col,prof,cap=''):k.rings(col,[[(*p,z) for p in off(o)] for o,z in prof],cap)
        ring('White',[(0.0,3.1),(.14,3.16),(.14,3.34),(0,3.4)]);ring('White',[(0,H-.25),(.3,H-.05),(.45,H-.05),(.45,H+.12)])
        # stepped mansard
        ring(R,[(.45,H+.12),(.2,H+.75),(.26,H+.75),(0,H+1.4),(.06,H+1.4),(-.2,H+2.05),(-.14,H+2.05),(-.42,H+2.7)])
        ring('White',[(-.42,H+2.7),(-.34,H+2.72),(-.34,H+2.86),(-.6,H+2.86),(-.6,H+2.66)]);k.poly('Stone',[(*p,H+2.66) for p in off(-.6)])
        k.chimney(-3,2,H+2.5,H+3.9)
        for x in(-3.6,-.6):
            with k.at(x,-d/2-.32):k.body(1.6,1.2,H+.4,H+2.2,'White',[lite(0,H+.75,1.05,1.2,sill=0)],plinth=0,skip='b');k.box(R,0,-.05,H+2.2,1.9,1.4,.14)
        # corner entrance
        a,b=P[1],P[2];mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2
        with k.at(mx,my,0,45):
            steps(k,0,0,2.4,.9);sign(k,0,-.02,4.75,pretzel,A,'Gold',r=1);lamp(k,-1.25,0,2.3);lamp(k,1.25,0,2.3);awning(k,0,0,2.75,2.7,A,d=1,drop=.45)
        awning(k,-3.5,-d/2,2.62,3.7,A);awning(k,.6,-d/2,2.62,3.5,A)
        with k.at(6,.95-.6+.0,0,90):awning(k,0,0,2.62,3.7,A)
    y=cy-d/2
    # bread stand
    with k.at(-3.6,y-1.7,.08):
        k.box('Oak',0,0,0,1.9,.8,.75,'b')
        for i in range(4):k.box('Gold' if i%2 else 'Clay',-.7+.46*i,0,.75,.34,.6,.18,'b')
    table(k,-7.3,-6.7,.1,'Oak',A)
    for x in(-8.6,-5.2,5.2,8.6):tub(k,x,-9.2,v['fl'] or 'Gold')
    return dict(boxes=[(-c/2+.0,cy,0,w-c,d,H+2.6),(w/2-c/2,cy+c/2,0,c,d-c,H+2.6),(mx-c/4,cy+my+c/4,0,c*2**.5,c/2**.5,H+2.6,45)],keep=[(-6.6,7.6,y-1.6,cy+5)],doors=[(mx,cy+my-1.2)],back=cy+d/2,terr=None,deck=(-10,10,-9.6,y))
def car(k,x,y,yaw,c):
    with k.at(x,y,.06,yaw):
        k.extrude(c,[(-1.95,.32),(1.95,.32),(1.98,.72),(1.1,.86),(-1.9,.9),(-1.98,.6)],-.8,.8)
        k.extrude('Glass',[(-1.75,.88),(1.0,.84),(.35,1.36),(-1.35,1.38)],-.68,.68)
        k.extrude(c,[(-1.38,1.36),(.38,1.34),(.3,1.42),(-1.3,1.44)],-.7,.7)
        for X in(-1.2,1.2):
            for q in(-1,1):
                with k.at(X,q*.72,.33):
                    p=[(.33*cos(tau*i/7),.33*sin(tau*i/7)) for i in range(7)];k.extrude('Slate',p,-.13,.13)
        for q in(-.55,.55):k.box('Gold',1.97,q,.52,.06,.3,.14);k.box('Tile',-1.97,q,.6,.06,.3,.14)
def garage(k,v,r):
    w,d,h,g=15,8.6,4.7,1.7;cy=2.6;W=v['wall'];A=v['acc'];R=v['roof'];f=cy-d/2
    with k.at(0,cy):
        k.body(w,d,0,h,W,[gate(-4.9,'White',3.6,3.5,ribs=5,lite=1,trim='Slate'),gate(-.5,'White',3.6,3.5,ribs=5,lite=1,trim='Slate'),door(3.1,v['door']),glass(5.6,.9,2.6,1.7,mull=(.5,))],
            [win(-2,1.3,2,1.3),win(1.8,1.3,2,1.3)],[win(-4.5,2.2,2.2,1.2),win(0,2.2,2.2,1.2),door(4.5,v['door'])],[win(-2,2.2,2.2,1.2),win(2,2.2,2.2,1.2)],g,trim='Slate')
        k.gable(R,w,d,h,g,.45,.35,5,barge=A)
        k.box(A,0,-d/2-.08,3.75,w+.16,.16,.55,'n')
        for q in(-1,1):k.box(A,q*(w/2+.08),0,3.75,.16,d,.55,'w' if q>0 else 'e')
        for x in(-4.5,0,4.5):
            for q in(0,180):
                with k.at(x,0,0,q):
                    s=g/(d/2);z=lambda y:h+g+s*y+.24
                    a,b=-2.9,-1.1;p=[(-.9,a,z(a)),(.9,a,z(a)),(.9,b,z(b)),(-.9,b,z(b))]
                    k.poly('Glass',p);
                    lo=[(u,vv,zz-.2) for u,vv,zz in p]
                    for i in range(4):j=(i+1)%4;k.poly('White',[lo[i],lo[j],p[j],p[i]])
        lamp(k,2.25,-d/2,2.4)
    canopy(k,3.1,f,2.75,1.7,A,1,'Slate');k.box('Stone',3.1,f-.5,0,1.8,1,.27,'bn')
    # roof sign on posts
    for q in(-1,1):k.box('Slate',-2.7+q*.7,f-.02,h-.2,.12,.12,1.2)
    sign(k,-2.7,f-.12,h+1.05,wrench,'White','Slate',A,r=1.1)
    # yard
    for x,y,n in((-9.2,-2,3),(-9.2,-3,2)):
        for i in range(n):k.cyl('Slate',x,y,.08+.25*i,.45,.22,7,cap='t')
    for x in(8.9,9.6):k.cyl(A,x,-1.3,.08,.3,.95,7);k.cyl('White',x,-1.3,.5,.31,.12,7,cap='')
    car(k,6.6,-5.6,72,v['fl'] or 'Blue')
    k.box('Oak',9.2,1.2,.08,1.2,.9,.7,'b')
    return dict(boxes=[(0,cy,0,w,d,h+g*.6)],keep=[(-7.9,7.9,f-1.3,cy+4.8),(-10.2,10,-7.8,2)],doors=[],back=cy+d/2,terr=None,deck=(-10.2,10.2,-9.9,f))
SHOPS=dict(cafe=cafe,bakery=bakery,garage=garage)

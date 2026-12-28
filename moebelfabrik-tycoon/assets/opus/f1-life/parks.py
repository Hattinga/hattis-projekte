"""D5: the water tower and five more empty lawns. World axes, metres from the middle of each place. D7: eggs."""
from things import *
tower_land=None
eggs={}
def egg(n): p=world(0,0,.3); eggs[n]=[round(v,3) for v in p]
def disc(r,n=20,x=0,y=0,a=0): return ring(x,y,r,n,a)
def sidewalk(p,w=1.7,via=()):
    "Path from p to the pavement."
    q=to_walk(); path([p,*via,q],w); return q
def tower():
    global tower_land
    if tower_land is None: tower_land=bvh(lib('wm01/Werkstueck.blend',lambda n:'_Tower_' in n))
    t=radians(24.3); S=lambda u,v:(u*cos(t)-v*sin(t),u*sin(t)+v*cos(t))
    # The bare square becomes lawn, only the ring at the foot and the drive stay paved.
    sq=[S(u,v) for u,v in((-11.48,-11.48),(11.48,-11.48),(11.48,-8),(10.4,-7),(10.4,-3),(7.9,-2.4),(7.9,2.4),(10.4,3),(10.4,7),(11.48,8),(11.48,11.48),(-11.48,11.48))]
    drape(LIME,[sq,disc(7.8,24)],.075,2.6,.14)
    drape(ZINC,[disc(7.75,24),disc(5.45,24)],.03,3,.05)
    gate=t; n=14; P_=[(7.6*cos(gate+.3+(tau-.6)*i/n),7.6*sin(gate+.3+(tau-.6)*i/n)) for i in range(n+1)]
    fence(P_,1.5,STEEL,2,0,lambda u,v:G(u,v),False)
    for i in range(0,n,2): p,q=P_[i],P_[i+2]; hull('Fence',(p[0]+q[0])/2,(p[1]+q[1])/2,hypot(q[0]-p[0],q[1]-p[1]),.14,1.5,G(*p),degrees(atan2(q[1]-p[1],q[0]-p[0])))
    for s in(-1,1): u,v=S(7.4,s*2.25); b(GOLD,u,v,G(u,v)+.85,.2,.2,1.7,0,24.3)
    with on(*S(6.6,3.9),24.3+180): b(ZINC,0,0,.6,1.5,.7,1.2,.05); b(BLUE,0,-.36,.75,1.1,.04,.6); hull('Pump',0,0,1.5,.7,1.2)
    with on(*S(6.6,-3.9),24.3):
        cyl(P,BLUE,(-.9,0,.45),(.9,0,.45),.2,8); [cyl(P,BLUE,(s*.9,0,-.05),(s*.9,0,.62),.2,8) for s in(-1,1)]; cyl(P,RED,(0,0,.95),(0,0,1.0),.26,8); b(STEEL,0,0,.75,.08,.08,.4); hull('Valve',0,0,2.2,.5,1)
    for a0,a1 in((1.15,1.95),(2.25,3.05),(3.35,4.15)):
        k=[a0+(a1-a0)*i/6 for i in range(7)]; bed([(8.35*cos(a),8.35*sin(a)) for a in k]+[(9.75*cos(a),9.75*sin(a)) for a in k[::-1]])
    # Path across the lawn, square with kiosk, playground
    path([(-21.0,9.6),(-15,11.6),(-8,12.6),(-1,13.2),(5,13.3),(7.7,13.4)],1.9)
    drape(STONE,[(p[0]*1.05+2.2,p[1]*.68+16.2) for p in disc(3.7,18)],.055,1.6)
    with on(2.3,17.3,0,1.2,0):
        kiosk()
    for u,v,c in((-.6,15.6,RED),(5.0,15.7,PETROL)):
        z=G(u,v)+.05; table(u,v,z); parasol(u,v,c,z)
        for a in(20,140,260): post(P,c,u+.85*cos(radians(a)),v+.85*sin(radians(a)),z,z+.44,.2,7,1.15)
    drape(OAK,smooth([(-19.4,16.2),(-14,14.8),(-8.6,16.0),(-7.6,20.0),(-10,23.3),(-15,24.0),(-18.8,21.4)],True,3),.05,1.6)
    playground()
    for u,v,a in((-6.6,14.4,0),(-17.4,12.9,15)):
        with on(u,v,a): bench(0,0)
    with on(-5.1,14.4): litter(0,0)
    for u,v,h in((-19,3,5.6),(-17.4,-4.6,6.2),(-5.2,22.4,5.4)): 
        with on(u,v): tree(0,0,h,0)
def kiosk():
    b(STONE,0,0,.0,3.3,2.5,.24); b(PETROL,0,0,.62,2.96,2.16,1.0); b(CREAM,0,.96,1.75,2.9,.18,1.3)
    for s in(-1,1): b(CREAM,s*1.36,0,1.76,.18,2.1,1.3); b(WATER,s*1.46,0,1.75,.02,1.2,.8)
    b(OAK,0,-1.12,1.14,3.1,.5,.08); b(INK,0,.8,1.75,2.5,.1,1.2); b(OAK,0,.68,1.55,2.3,.2,.05)
    for i in range(6): post(P,(RED,GOLD,CREAM)[i%3],-.95+i*.38,.68,1.58,1.82,.09,6,.8)
    b(PETROL,0,0,2.48,3.5,2.7,.16); b(CREAM,0,0,2.62,3.1,2.3,.14)
    for i in range(6): xpr((RED,CREAM)[i%2],[(-1.3,2.42),(-2.05,2.1),(-2.05,2.02),(-1.3,2.34)],-1.65+i*.55,-1.1+i*.55)
    # sign: a cup, no writing
    post(P,CREAM,0,-.2,2.72,3.3,.3,9,1.25); b(CREAM,.46,-.2,3.05,.2,.08,.26); b(GRAIN,0,-.2,3.31,.5,.5,.02); hull('Kiosk',0,0,3.3,2.6,2.6)
def playground():
    with on(-15.4,19.2,20,1.5):          # swings
        for s in(-1.7,1.7):
            for t in(-1,1): cyl(P,RED,(s*1.12,t*.95,-.1),(s,0,2.4),.06,6)
        cyl(P,GOLD,(-1.8,0,2.4),(1.8,0,2.4),.06,6)
        for u,t in((-.7,.25),(.7,-.15)):
            for s in(-.22,.22): rod(P,ZINC,(u+s,0,2.38),(u+s,t,.52),.018)
            b(BLUE,u,t,.5,.5,.24,.05)
        for s in(-1,1): hull('Swing',s*1.8,0,.3,2,2.4)
    with on(-10.4,19.6,-35,1.0):         # tower with slide
        for s in(-.6,.6):
            for t in(-.6,.6): b(OAK,s,t,1.25,.14,.14,2.6)
        b(WOOD,0,0,1.3,1.4,1.4,.1); [b(PETROL,s*.62,0,1.75,.05,1.2,.5) for s in(-1,1)]
        for i in range(2): put(P,RED,[((-.85,.85)[j],(-.85,.85)[k],2.5) for j,k in((0,0),(1,0),(1,1),(0,1))]+[(0,0,3.3)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(3,2,1,0)]) if i==0 else None
        xpr(GOLD,[(-.7,1.36),(-3.0,.2),(-3.5,.18),(-3.5,.1),(-2.96,.12),(-.7,1.26)],-.33,.33)
        for s in(-1,1): xpr(GOLD,[(-.7,1.6),(-3.0,.42),(-3.5,.36),(-3.5,.1),(-2.96,.12),(-.7,1.26)],s*.36-.03,s*.36+.03)
        for i in range(4): b(OAK,0,.72+.16*(3-i),.25+.3*i,.9,.08,.07)
        for s in(-.42,.42): cyl(P,OAK,(s,1.3,0),(s,.66,1.3),.045,5,None,False)
        hull('Slide',0,0,1.5,1.5,1.4); hull('SlideRamp',0,-2.1,.8,2.8,.5)
    with on(-13.6,16.4,40):              # rocker shaped like an armchair
        post(P,STEEL,0,0,0,.35,.12,7); b(RED,0,0,.45,.62,.6,.2,.04); b(RED,0,.26,.75,.62,.14,.5,.04); [b(GOLD,s*.3,-.02,.64,.12,.5,.2) for s in(-1,1)]; hull('Rocker',0,0,.7,.7,.9)
def giant():
    "Square with a giant chair. Egg: a tiny factory underneath."
    drape(STONE,disc(5.2,20),.06,2); q=sidewalk((-3.6,-3.6))
    z=G(0,0)
    with at(0,0,z,215):
        for u in(-1.45,1.45):
            for v in(-1.35,1.35): b(OAK if v<0 else WOOD,u,v,(1.4 if v<0 else 2.9)-.15,.42,.42,2.8 if v<0 else 5.8,.05); hull('GiantLeg',u,v,.42,.42,2.8 if v<0 else 5.8)
            b(WOOD,u,0,1.0,.24,2.4,.26)
        for v in(-1.35,1.35): b(WOOD,0,v,2.4,2.6,.24,.42)
        b(RED,0,-.05,2.78,3.4,3.2,.36,.09); hull('GiantSeat',0,0,3.4,3.2,.5,2.5)
        for zz in(3.7,4.5,5.3): b(OAK,0,1.4,zz,2.6,.2,.46,.04)
        minifactory()
    for a in(80,170,280):
        u,v=4.1*cos(radians(a)),4.1*sin(radians(a))
        with at(u,v,G(u,v)+.05,a-90): bench(0,0)
    for a in(35,125,325):
        k=[radians(a-17+34*i/5) for i in range(6)]; bed([(5.55*cos(t),5.55*sin(t)) for t in k]+[(7.3*cos(t),7.3*sin(t)) for t in k[::-1]])
    for u,v,h in((-1.5,9.6,6),(8.6,4.6,5.4),(7.0,-7.6,6.2)):
        with on(u,v): tree(0,0,h,0)
def minifactory():
    egg('MiniFactory')
    b(LIME,0,0,.1,1.9,1.7,.1); b(CREAM,-.1,.15,.38,1.0,.7,.48); b(PETROL,-.1,.15,.65,1.06,.76,.07)
    for i in range(3): xpr(STEEL,[(-.2,.68),(.5,.68),(.5,.7),(-.2,.7)],-.55+.32*i,-.27+.32*i); b(WATER,-.41+.32*i,.15,.74,.24,.5,.09)
    for i in range(3): b(INK,-.42+.32*i,-.205,.27,.22,.02,.24)
    for u in(.6,.78): post(P,RED,u,.35,.15,1.15,.075,7,.8); post(P,CREAM,u,.35,.95,1.03,.07,7)
    b(BLUE,-.42,-.5,.26,.17,.3,.18); b(CREAM,-.42,-.71,.24,.16,.1,.14); b(INK,-.42,-.55,.17,.19,.34,.05)
    for i in range(3): b(OAK,.35+.12*i,-.45,.19,.09,.3,.07+.05*i)
    fence([(-.9,-.8),(-.9,.8),(.9,.8),(.9,-.8)],.24,WOOD,2,0,lambda u,v:.13,False)
def pond():
    out=smooth([(-6.6,-1),(-4.6,-4),(0,-4.6),(4.6,-3.6),(6.4,0),(4.4,3.8),(-.4,4.3),(-5,3.2)],True,3); k=.8; inn=[(u*k,v*k) for u,v in out]; low=[(u*1.22,v*1.24) for u,v in out]
    top=max(G(u,v) for u,v in inn)+.16; n=len(out)
    put(P,LIME,[(u,v,G(u,v)-.02) for u,v in low]+[(u,v,max(top+.12,G(u,v)+.06)) for u,v in out]+[(u,v,top-.05) for u,v in inn],[f for i in range(n) for j in[(i+1)%n] for f in((i,j,n+j),(i,n+j,n+i),(n+i,n+j,2*n+j,2*n+i))])
    flat(P,WATER,inn,top)
    for i in range(0,n,2):
        u,v=out[i]; r=.3+.1*((i*7)%4); post(P,(STONE,ZINC)[i%4//2],u*.86,v*.86,top-.1,top+.18+.05*(i%3),r,6,.7,False,i)
    hull('Pond',0,0,9.6,6.6,.3,top-.25)
    for i in range(14):
        a=.3+i*.11; u,v=out[0][0]*-.74*cos(a),3.2*sin(a); cyl(P,LEAF,(u,v,top-.02),(u+.1*sin(i*3),v+.1*cos(i*5),top+.8+.12*(i%4)),.035,3,.01,False)
        if i%3==0: cyl(P,LEAF,(u+.12,v,top-.02),(u+.12,v,top+.75),.02,3,None,False); cyl(P,GRAIN,(u+.12,v,top+.7),(u+.12,v,top+1.02),.055,5)
    with at(-1.2,-4.3,top,8):              # jetty
        for i in range(8): b((WOOD,OAK)[i%2],0,-1.5+i*.42,.26,1.7,.38,.07)
        for s in(-.75,.75):
            for t in(-1.5,1.4): b(GRAIN,s,t,.05,.15,.15,.9)
        b(GRAIN,0,-1.95,.0,1.5,.36,.24); hull('Jetty',0,0,1.7,3.4,.1,.2)
    with at(1.7,.7,top,-150):               # egg: frog in a floating armchair
        egg('Frog')
        b(RED,0,0,.12,1.0,.9,.26,.05); b(RED,0,.42,.5,1.0,.2,.8,.05); [b(RED,s*.45,-.04,.34,.2,.86,.3,.05) for s in(-1,1)]
        post(P,LEAF,0,.05,.25,.55,.25,8,.8); post(P,LEAF,0,-.03,.52,.76,.22,8,.85)
        for s in(-1,1): post(P,LEAF,s*.12,-.1,.74,.9,.08,6); post(P,CREAM,s*.12,-.17,.77,.88,.05,5); b(LEAF,s*.22,-.2,.3,.11,.4,.1)
        post(P,GOLD,0,-.02,.9,.99,.1,6,1.25)
    for i,(u,v) in enumerate(((-2.6,.6),(-3.3,1.2),(-3.7,.5))): duck(u,v,top,40+30*i,.5 if i else 1)
    sidewalk((-1.6,-6.1) if to_walk()[1]<0 else (-7.8,0))
    for u,v,a in((3.6,-6.4,0),(-7.9,4.0,-125)):
        with on(u,v,a+180 if a==0 else a): bench(0,0)
    with on(6.4,6.2): tree(0,0,6.4,0)
    with on(-4.6,7.0): tree(0,0,5.4,0)
def duck(x,y,z,a,k=1,hat=False,c=GOLD):
    with at(x,y,z,a,0,k):
        n=8; q=[(.2*s*sin(tau*i/n),-.33*s*cos(tau*i/n)+(.1 if zz>.3 and i==4 else 0),zz+(.1 if zz>.3 and i==4 else 0)) for s,zz in((.6,-.03),(1,.13),(.66,.31)) for i in range(n)]; put(P,c,q,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(2) for i in range(n)]+[(16,17,18,19),(16,19,20),(16,20,21),(16,21,22,23)])
        post(P,c,0,-.22,.26,.5,.13,8,.8); cyl(P,RED,(0,-.32,.37),(0,-.47,.35),.05,4)
        for s in(-1,1): b(INK,s*.1,-.3,.42,.03,.03,.04)
        if hat: post(P,RED,0,-.2,.49,.52,.17,8); post(P,RED,0,-.2,.52,.62,.12,8,.65)
def allotment():
    "Kitchen gardens. Eggs: gnome with a saw, scarecrow in office clothes."
    sidewalk((-.3,-2.0)); path([(-6.4,-1.0),(0,-1.2),(6.2,-.8)],1.3,GRAIN)
    crops=(LEAF,LIME,RED,LEAF,GOLD,LIME)
    for i,(u,v) in enumerate(((-4.6,1.4),(-.8,1.4),(3.0,1.4),(-4.6,4.4),(1.4,-4.6))):
        with on(u,v,0,1.2,0):
            for s in(-1,1): b(OAK,0,s*.72,.16,3.0,.08,.5); b(OAK,s*1.46,0,.16,.08,1.36,.5)
            b(GRAIN,0,0,.2,2.86,1.36,.3); hull('Bed',0,0,3,1.5,.42)
            for j in range(5):
                for s in(-.35,.35):
                    w=-1.15+j*.57
                    if i in(4,): cyl(P,LEAF,(w,s,.3),(w,s,1.3),.03,4); post(P,GOLD,w,s,1.3,1.38,.2,7); post(P,GRAIN,w,s,1.38,1.4,.09,6)
                    else: post(P,LEAF if i==2 else crops[i],w,s,.33,.62 if i%2 else .55,.2,6,.55); (post(P,RED,w+.08,s-.12,.5,.62,.07,5,.8) if i==2 else None)
    with on(5.0,5.4,-20,1.2,0):            # shed
        b(PETROL,0,0,1.0,2.6,2.0,2.1); xpr(GRAIN,[(-1.25,1.95),(0,2.75),(1.25,1.95),(1.25,2.07),(0,2.87),(-1.25,2.07)],-1.5,1.5); [xpr(PETROL,[(-1,2.0),(1,2.0),(0,2.66)],s*1.28-.02,s*1.28+.02) for s in(-1,1)]
        b(CREAM,-.5,-1.01,.95,.9,.05,1.9); b(OAK,-.5,-1.03,.93,.78,.05,1.8); b(CREAM,.7,-1.01,1.3,.7,.05,.6); b(WATER,.7,-1.03,1.3,.56,.05,.46)
        post(P,BLUE,1.65,-.6,0,1.0,.34,9); post(P,WATER,1.65,-.6,.98,1.01,.3,9); hull('Shed',.1,0,3,2.1,2.6)
    with on(1.4,6.5,15,.5):                # gnome behind the beds
        gnome()
    with on(-2.7,2.9,0,.3):               # scarecrow
        egg('Scarecrow')
        cyl(P,GRAIN,(0,0,0),(0,0,1.9),.05,5); cyl(P,CREAM,(-.75,0,1.35),(.75,0,1.35),.1,6); b(CREAM,0,0,1.15,.5,.26,.7); b(RED,0,-.15,1.15,.1,.03,.55); post(P,OAK,0,0,1.52,1.86,.18,8); post(P,GRAIN,0,0,1.84,1.87,.34,9); post(P,GRAIN,0,0,1.87,2.06,.18,8,.8); b(STEEL,0,-.02,.72,.46,.28,.2)
        b(INK,-.75,-.02,1.0,.36,.12,.28); b(GOLD,-.75,-.09,1.05,.07,.02,.05); hull('Scarecrow',0,0,.5,.3,2)
    fence([(-7.6,-5.2),(-7.6,6.0),(-6.2,6.0)],.9,CREAM,2,1,G); 
    with on(4.6,-3.4,10,1): picnic(0,0)
    with on(7.6,-2.6): tree(0,0,5.2,0)
def gnome():
    egg('Gnome')
    post(P,GRAIN,-.0,-.55,0,.26,.2,7,.9); cyl(P,GRAIN,(-.45,-.62,.36),(.5,-.5,.36),.12,7); cyl(P,OAK,(.5,-.5,.36),(.52,-.498,.36),.12,7)
    post(P,INK,0,0,0,.12,.17,7); post(P,BLUE,0,0,.12,.52,.2,8,.78); post(P,OAK,0,0,.52,.7,.13,8,.9); post(P,CREAM,0,-.07,.36,.62,.06,6,2.1); post(P,RED,0,0,.68,1.12,.17,8,.06)
    for s in(-1,1): cyl(P,BLUE,(s*.17,0,.46),(s*.1,-.3,.44),.05,5)
    b(RED,0,-.3,.47,.08,.1,.12); put(P,ZINC,[(0,-.34,.52),(0,-.34,.4),(0,-.95,.36),(0,-.95,.42)],[(0,1,2,3)]); put(P,ZINC,[(.006,-.34,.52),(.006,-.34,.4),(.006,-.95,.36),(.006,-.95,.42)],[(3,2,1,0)])
def rest():
    "Picnic place at the road to the dealer, with a coffee trailer."
    q=to_walk(); d=V(q).normalized(); a=degrees(atan2(d.y,d.x)); 
    with at(0,0,0,a):                      # +x points to the pavement
        path([to_walk(),(5.6,0),(3,0)],2.2); drape(STONE,smooth([(4,-3.6),(4.2,3.6),(0,4.8),(-3.6,3.0),(-3.8,-2.6),(0,-4.6)],True,3),.055,1.8)
        with on(-1.9,-.2,90,1.2,-.04):
            b(CREAM,0,0,1.35,3.4,1.9,1.7,.08); b(RED,0,0,.72,3.44,1.94,.42); b(INK,.2,-.96,1.6,2.0,.03,.8); b(OAK,.2,-1.14,1.18,2.2,.36,.06); xpr(RED,[(-.95,2.12),(-1.9,2.36),(-1.9,2.42),(-.95,2.18)],-1.0,1.4)
            for s in(-1,1): wheel(s*1.02,0,.34,.2)
            cyl(P,STEEL,(1.7,0,.5),(2.7,0,.45),.05,6); b(STEEL,2.6,0,.22,.08,.08,.5); post(P,CREAM,-.9,.3,2.2,2.7,.26,9,1.2); b(GRAIN,-.9,.3,2.71,.42,.42,.02); hull('Trailer',0,0,3.4,2,2.3)
        for u,v,t in((1.6,-2.7,10),(1.6,2.7,-12),(-7.0,2.2,70)):
            with on(u,v,t,1,-.03 if u>0 else .02): picnic(0,0)
        z=G(3.0,0)+.05; parasol(1.6,-2.7,PETROL,G(1.6,-2.7)+.05); parasol(1.6,2.7,GOLD,G(1.6,2.7)+.05)
        with on(5.0,2.2,-90): litter(0,0)
        with on(6.6,-1.9,0,.5): bikes(0,0,2,(PETROL,GOLD),0)
        with on(-6.0,-2.4,40):             # map board, no writing
            for s in(-.7,.7): b(GRAIN,s,0,1.05,.12,.12,2.1)
            b(CREAM,0,-.05,1.35,1.5,.06,1.0); b(LIME,0,-.09,1.35,1.36,.03,.86); b(STEEL,-.1,-.11,1.3,.1,.02,.8); b(STEEL,.1,-.112,1.45,1.2,.02,.1); post(P,RED,.3,-.13,1.5,1.62,.06,6); xpr(GRAIN,[(-.4,2.1),(.3,2.1),(.3,2.18),(-.4,2.18)],-.95,.95); hull('Map',0,0,1.6,.2,2.1)
        for k in((-1,5.0),(3.4,-4.8)):
            e=[(k[0]+1.7*cos(t)*1.2,k[1]+.8*sin(t)+(.9 if k[1]>0 else -.8)) for t in[tau*i/9 for i in range(9)]]; bed(e)
        for u,v,h in((-6.6,-5.4,6),(-4.6,6.6,5.6),(6.2,6.0,5)):
            with on(u,v): tree(0,0,h,0)
def orchard():
    "Apple trees and beehives. Egg: one hive is a block of flats."
    path([(-1.2,1.8),(-3.6,5),(-4.0,9.7)]); drape(OAK,disc(2.0,12,0,0),.08,1.5)
    for i,(u,v) in enumerate(((-5.4,-2.8),(-5.6,2.6),(5.6,-3.0),(5.2,3.6),(-.2,-6.0))):
        with on(u,v):
            tree(0,0,4.3,0)
            for j in range(7): a=j*2.4; r=.98; q=(-.05+r*cos(a),.05+r*sin(a),2.35+.3*(j%3)); cyl(P,RED,q,(q[0],q[1],q[2]+.17),.1,6)
    with on(0,0,20,1,-.04): picnic(0,0)
    for i,u in enumerate((-2.7,-1.2,.4)):
        with on(u,-3.9,172+7*i): hive((GOLD,CREAM,WATER)[i])
    with on(2.3,-4.1,192):                  # the flats
        egg('HiveFlats')
        b(STONE,0,0,.15,.8,.8,.3); b(CREAM,0,0,1.0,.66,.66,1.4); b(RED,0,0,1.74,.8,.8,.09); b(INK,0,-.34,.42,.16,.02,.22)
        for z in(.72,1.06,1.4):
            for s in(-1,1): b(WATER,s*.17,-.34,z+.06,.15,.02,.18); b(GOLD,s*.17,-.41,z-.07,.25,.14,.04); b(STEEL,s*.17,-.475,z,.25,.015,.09)
        post(P,ZINC,.2,.1,1.78,2.0,.03,4); cyl(P,ZINC,(.2,.08,2.0),(.2,.0,2.04),.13,7); hull('Hives',-1.1,0,6.4,.9,1.2) if 0 else hull('Hive',0,0,.8,.8,1.8)
    with on(6.6,.2,70):
        for s in(-.24,.24): cyl(P,WOOD,(s,0,0),(s*.8,-.5,2.6),.04,5)
        for i in range(6): cyl(P,WOOD,(-.24,-.08-.075*i,.35+.38*i),(.24,-.08-.075*i,.35+.38*i),.03,4)
    for u,v in((3.0,-1.4),(3.7,-.6),(3.1,-.5)):
        with on(u,v,u*50): b(WOOD,0,0,.2,.62,.44,.36); b(RED,0,0,.4,.52,.34,.06)
def hive(c):
    for s in(-1,1): b(GRAIN,s*.2,0,.14,.08,.5,.3)
    for i in range(3): b(c if i!=1 else CREAM if c!=CREAM else GOLD,0,0,.44+.27*i,.56,.5,.26)
    b(STEEL,0,0,1.14,.66,.6,.07); b(INK,0,-.26,.37,.26,.02,.05); hull('Hive',0,0,.6,.55,1.2)
def small():
    "Eggs outside of the places: duck in the fountain on the village square, chair on the canopy of a loading bay."
    with at(-41,-1,gz(-41+2.6,-1)+.5): egg('FountainDuck'); duck(0,-.95,0,90,1.1,True)
def roofchair():
    _,x,y,a=net['sites'][3]; L=bvh(lib('opus/houses/Landmarks.blend',lambda n:n.startswith('Factory')))
    with at(x,y,0,a):
        p=world(.7,-10.6); r=L.ray_cast(V((p.x,p.y,60)),V((0,0,-1)))[0]
        with at(.7,-10.6,r.z,0): chair(P,0,0,.01,RED); egg('RoofChair'); parasol(-.8,0,GOLD,.01); stool(P,.5,-.1,.01,CREAM,0,.35); post(P,CREAM,.5,-.1,.37,.47,.05,6,1.2)
def places():
    yield 'Tower',*net['sites'][1][1:3],0,tower
    yield 'GiantChair',-228,-29,0,giant
    yield 'Pond',186,31,0,pond
    yield 'Allotment',106,85,0,allotment
    yield 'RestStop',290,87,0,rest
    yield 'Orchard',-102,-87,0,orchard

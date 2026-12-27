"""Layout of both trade lots in u/y. u runs from the hall towards the shop; the dealer is the mirrored lot (x=-u)."""
from parts import *
import parts
FLOOR,PAINT=.012,.024
BAYS=(-27,-17,-7,3)
DRIVE=[R(-6,6,-45,-22),R(-33.5,10.5,-22,8)]          # stays free of solids
HALL=R(-34.2,10.5,8.3,39.2); SHOP=R(10.5,39.5,4,36.1)
def openings(g,c,u0,u1,z0,z1,holes,y,t):
    "Wall slab in x/z with real openings, front at y, thickness t to the back."
    for p in minus(R(u0,u1,z0,z1),holes): plate(g,c,p,y+t,t,True)
def cladding(g,cols,u0,u1,z0,z1,holes,y,w,t=.07,gap=.05):
    n=max(1,round((u1-u0)/w)); s=(u1-u0)/n
    for i in range(n):
        for p in minus(R(u0+i*s+gap/2,u0+(i+1)*s-gap/2,z0,z1),holes): plate(g,cols[i%len(cols)],p,y,t)
def ground(kind,H):
    A,A2,SL,SL2,J='565F66','636C72','ABAAA1','9B9D96','7C807C'
    lane=[R(-6,6,-45,-22),R(-33.5,10.5,-22,-6.6),[(-14,-22),(-6,-30),(-6,-22)],R(6,42.5,-34,-27),R(6,10.5,-27,-22),[(6,-34),(6,-38.5),(10.5,-34)],R(12,42.2,-40,-34)]
    drain=[R(-33.5,10.5,-6.6,-6.35)]; path=[R(23.2,26.8,-27,4)]
    isl=[(-49.8,-46.4,-44.7,44.7,.6),(-45.4,-39,-41,-29,1.2),(-31,-9.2,-44.7,-39.6,1),(10.5,42.2,-44.7,-40.6,.6),(43,49.8,-44.7,-27,1.2),(47.9,49.8,-25,44.7,.5)]
    islands=[octa(*i) for i in isl]
    for i in isl: island(*i)
    seam=[R(-33.5,-6,-14.3,-14.2),R(6,10.5,-14.3,-14.2),R(-22.05,-21.95,-22,-14.3),R(-5.9,-5.8,-20,-6.6),R(20,20.1,-34,-27),R(32,32.1,-34,-27)]
    patch=[R(-31,-24.5,-20.5,-17.4),R(-3.6,-1.2,-24,-15.5),R(3.6,8.4,-12,-9.8),R(29,31.4,-32,-28.6),R(-5,-2.2,-39,-36.4),R(-19,-13,-11,-9)]; cover=[ring(-16,-17.5,.42,10),ring(1.8,-26,.42,10),ring(16,-30.6,.42,10)]
    for p in lane[:-1]:
        for q in minus(p,seam+patch+cover): flat('Yard',A,q,FLOOR)
        for q in seam: 
            if clip(p,q): flat('Yard',STEEL,clip(p,q),FLOOR)
        for q in patch:
            if clip(p,q): flat('Yard','4C555D',clip(p,q),FLOOR)
    for q in cover: flat('Yard',GREY,q,FLOOR); flat('Yard',STEEL,[(x*.7+sum(a for a,b in q)*.03,y*.7+sum(b for a,b in q)*.03) for x,y in q],PAINT)
    flat('Yard',A2,lane[-1],FLOOR); flat('Yard',STEEL,drain[0],FLOOR)
    block=lane+drain+path+islands+[HALL,SHOP]
    S=6.25; J_=.03
    for i in range(16):
        for j in range(15):
            x,y=-50+i*S,-45+j*6
            for p in minus(R(x+J_,x+S-J_,y+J_,y+6-J_),block): flat('Yard',(SL,SL2)[(i*7+j*3+(i*j)%3)%2],p,FLOOR)
            for q in (R(x-J_,x+J_,y-(J_ if j else 0),y+6-J_) if i else None,R(x+J_,x+S-J_,y-J_,y+J_) if j else None):
                if q:
                    for p in minus(q,block): flat('Yard',J,p,FLOOR)
    for i in range(3):
        for j in range(21):
            y=-27+j*31/21
            for p in minus(R(23.2+i*1.2+.03,24.4+i*1.2-.03,y+.03,y+31/21-.03),[]): flat('Yard',('B98E64','C6A077')[(i+j)%2],p,FLOOR)
            flat('Yard',J,R(23.2+i*1.2+.03,24.4+i*1.2-.03,y-.03 if j else y,y+.03),FLOOR)
        flat('Yard',J,R(24.4+i*1.2-.03,24.4+i*1.2+(.03 if i<2 else 0),-27,4),FLOOR)
    flat('Yard',J,R(23.2,23.23,-27,4),FLOOR)
    # paint
    W='DAD6C8'; line=lambda c,x0,x1,y0,y1:flat('Paint',c,R(min(x0,x1),max(x0,x1),min(y0,y1),max(y0,y1)),PAINT)
    for i in range(11): line(W,12.05+i*3,12.17+i*3,-40,-34.1)
    for i in range(10):
        box('Yard',ZINC,13.6+i*3,-39.5,.075,1.8,.22,.13,.03)
    for i in range(6): line(W,23.4+i*.56,23.7+i*.56,-33.7,-27.3)
    for y in (-42.5,-38,-33.5,-29): line(W,-.07,.07,y,y+2.2)
    for u in BAYS:
        for s in(-1,1): line(GOLD,u+s*3.08,u+s*3.24,-6.2,5.4)
        for i in range(4): line(GOLD,u-2.6+i*1.4,u-1.9+i*1.4,-6.2,-6.0)
        for s in(-1,1): flat('Paint',W,[(u,-8.4),(u+s*.75,-9.3),(u+s*.75,-9.65),(u,-8.75)],PAINT)
    for x0,x1,y0,y1 in((-33.3,10.3,-21.8,-21.7),(12,23,-27.3,-27.2),(27,42.3,-27.3,-27.2),(-33.3,-33.2,-21.6,-7.4),(10.2,10.3,-21.6,-7.4),(-5.8,-5.7,-44.6,-31),(5.7,5.8,-44.6,-39)):
        for p in minus(R(x0,x1,y0,y1),[R(-14.2,10.6,-22,-21)]): flat('Paint',W,p,PAINT)
    for i in range(9): # dashed guide along the row of bays
        line(GOLD,-30+i*4.4,-28+i*4.4,-13.1,-12.98)
    for k,s in enumerate((-1,1)): # entry and exit arrows
        x=3*s; d=1 if s>0 else -1; y=-31 if s>0 else -31
        line(W,x-.12,x+.12,y-1.2*d,y+.6*d); flat('Paint',W,[(x-.5,y+.6*d),(x+.5,y+.6*d),(x,y+1.7*d)],PAINT)
def bay_doors(kind,h,accent):
    g='Hall'; holes=[R(u-2.7,u+2.7,-.1,5) for u in BAYS]; wins=[R(u-4.2,u+4.2,h-2.75,h-1.45) for u in BAYS]
    box(g,'8C989B',-12,24.05,h/2,44,29.9,h); z0=.02
    openings(g,'A9B2B0',-34,10,z0,h,holes+wins,8.6,.5)
    cladding(g,(PANEL,WALL),-34,10,.72,h-1.3,[R(u-3.1,u+3.1,-1,5.4) for u in BAYS]+[R(u-4.35,u+4.35,h-2.9,h-1.3) for u in BAYS]+[R(-35,11,5.5,6.05)],8.6,1.1)
    for p in minus(R(-34.1,10.1,.02,.66),[R(u-3.1,u+3.1,-1,6) for u in BAYS]): plate(g,GREY,p,8.6,.16)
    box(g,accent,-12,8.5,h-.62,44.5,.36,1.12,.03); box(g,STEEL,-12,8.42,h-.02,44.7,.6,.14)
    for i,u in enumerate(BAYS):
        n=i+1 if state['s']>0 else 4-i
        # recessed sectional door
        for j in range(8): box(g,ZINC if j%2 else '9DABB0',u,9.0,.33+j*.61,5.4,.08,.58)
        for dx in(-1.75,0,1.75): box(g,SEAL,u+dx,8.94,2.16,1.3,.06,.42); box(g,WINDOW,u+dx,8.905,2.16,1.12,.02,.28)
        for s in(-1,1):
            box(g,SEAL,u+s*2.86,8.34,2.6,.42,.62,5.2); box(g,GOLD,u+s*2.86,8.02,1.0,.2,.03,1.6)
            for q in range(2): box(g,SEAL,u+s*2.86,8.0,.65+q*.7,.2,.02,.24)
            box(g,STEEL,u+s*1.1,8.45,.32,.4,.34,.5)
        box(g,SEAL,u,8.34,5.2,6.14,.62,.46)
        box(g,WINDOW,u,8.86,h-2.1,8.3,.06,1.2)
        for q in range(5): box(g,STEEL,u-4.2+q*2.1,8.74,h-2.1,.12,.2,1.34)
        for z in(h-2.76,h-1.44): box(g,STEEL,u,8.7,z,8.6,.25,.12)
        # number plate with dots on the canopy edge
        box(g,STEEL,u,4.06,6.35,2.7,.1,.98,.04); box(g,accent,u,4.0,6.35,2.5,.06,.8,.03); dots(g,CREAM,n,u,3.97,6.35,.19,.54)
        box(g,NEON,u,6.4,5.52,2.4,.24,.05)
        box(g,STEEL,u,6.4,5.57,2.56,.36,.06)
        for s in(-1,1):
            post('Props',GOLD,u+s*3.23,7.3,0,1.1,.15,8); post('Props',SEAL,u+s*3.23,7.3,.7,.88,.16,8,1,False); hull('Bollard',u+s*3.23,7.3,.32,.32,1.1)
            box('Props',SEAL,u+s*1.55,5.85,.09,1.6,.32,.17,.03)
            box('Props',GOLD,u+s*1.55,5.85,.183,.8,.2,.02)
    # canopy with ribs, tie rods, gutter and downpipes
    box(g,STEEL,-12,6.5,5.735,44.3,4.7,.2); box(g,accent,-12,4.18,5.78,44.5,.14,.46,.03); box(g,ZINC,-12,8.3,5.94,44.3,.14,.1)
    for i in range(12): box(g,ZINC,-34+i*4,6.4,5.62,.1,4.3,.08)
    for u in(-32,-22,-12,-2,8):
        cyl(g,STEEL,(u,8.5,7.7),(u,4.5,5.86),.045,6); box(g,STEEL,u,8.5,7.7,.3,.12,.3,.03)
    for u in(-22,-12,-2): cyl(g,ZINC,(u,8.38,6.0),(u,8.38,h-1.2),.075,8,None,False); cyl(g,ZINC,(u,8.38,.2),(u,8.38,5.6),.075,8,None,False)
    # sides and back
    side=(PANEL,WALL)
    for end,a in((-34,-90),(10,90)):
        with at(end,24,0,a):
            L=14.95 if end<0 else 14.95
            z1=h-3; cladding(g,side,-L,L,.72,z1,[],0,2.99); plate(g,GREY,R(-L,L,.02,.66),0,.14)
            plate(g,WINDOW,R(-L,L,h-2.9,h-1.4),0,.05)
            for q in range(9): box(g,STEEL,-L+q*2*L/8,-.09,h-2.15,.12,.18,1.62)
            for z in(h-2.96,h-1.34): box(g,STEEL,0,-.1,z,2*L,.2,.12)
            box(g,accent,0,-.09,h-.66,2*L+.1,.18,1.04,.03); box(g,STEEL,0,-.1,h-.02,2*L+.5,.6,.14)
            for q in range(1,6): box(g,GREY,-L+q*5,-.13,(h-3)/2,.26,.26,h-3.1,.03)
    with at(-12,39,0,180):
        cladding(g,side,-22,22,.72,h-1.25,[],0,2.93); plate(g,GREY,R(-22,22,.02,.66),0,.14); box(g,accent,0,-.1,h-.66,44.2,.2,1.04,.03); box(g,STEEL,0,-.1,h-.02,44.7,.6,.14)
        for q in(-14,0,14): cyl(g,ZINC,(q,-.16,.2),(q,-.16,h-1.2),.075,8,None,False)
    # roof
    box('Roof','8E9BA0',-12,24,h+.02,43.4,29.4,.08); 
    for i in range(1,11): box('Roof',ZINC,-34+i*4,24,h+.09,.1,29.2,.08)
    for i in range(4):
        for y in(17,30.5):
            u=-27+i*10; box('Roof',STEEL,u,y,h+.32,4.2,8.6,.6); box('Roof',WINDOW,u,y,h+.66,3.8,8.2,.1)
            for d in(-2,0,2): box('Roof',ZINC,u,y+d,h+.72,3.9,.12,.08)
    for u in(-32,8): box('Roof',ZINC,u,24,h+.6,1.6,2.4,1.1,.06); post('Roof',STEEL,u,24,h+1.15,h+1.3,.6,10)
    hull('Hall',-12,23.8,44.2,30.6,h+.1); hull('HallCanopy',-12,6.35,44.4,4.6,.5,5.55); hull('BayPlates',-12,4.04,34,.2,.8,6.0)
def shop(kind,h,top,accent):
    g='Shop'; X=25
    # real walls: outer cladding, inner lining, dealer with side windows
    wins=[R(q-2.6,q+2.6,3.5,6.4) for q in(-10,-2,6)] if kind=='Dealer' else [R(q-3.3,q+3.3,5.3,6.5) for q in(-10,-2,6,12.2)][:3]
    with at(39.5,20,0,90):  # outward front of the free side wall; local x = +y
        for p in minus(R(-16,16,0,h),wins): plate(g,WALL,p,.3,.3)
        cladding(g,(PANEL,WALL),-16,16,.72,h-.3,[[(a-.12 if i in(0,3) else a+.12,b-.12 if i<2 else b+.12) for i,(a,b) in enumerate(w)] for w in wins],0,2.9); plate(g,GREY,R(-16,16,.02,.66),0,.14)
        for w in wins:
            x0,x1,z0,z1=w[0][0],w[1][0],w[0][1],w[2][1]; box('Glass',GLASS,(x0+x1)/2,.12,(z0+z1)/2,x1-x0-.06,.05,z1-z0-.06)
            for x in(x0+.05,(x0+x1)/2,x1-.05): box(g,STEEL,x,.06,(z0+z1)/2,.1,.26,z1-z0)
            for z in(z0-.035,z1+.035): box(g,STEEL,(x0+x1)/2,.0,z,x1-x0+.24,.36,.1)
        for q in(-12.8,9.6): cyl(g,ZINC,(q,-.17,.2),(q,-.17,h-.1),.075,8,None,False)
    box(g,WALL,10.67,20.0,h/2,.3,32,h); box(g,WALL,X,35.9,h/2,28.4,.24,h)
    if h>9: # visible part above the lower hall
        with at(10.52,20,0,-90): cladding(g,(PANEL,WALL),-16,16,.0+8.9,h-.3,[],0,2.9)
    with at(25,36.02,0,180): cladding(g,(PANEL,WALL),-14.5,14.5,.72,h-.3,[],0,2.9); plate(g,GREY,R(-14.5,14.5,.02,.66),0,.14)
    hull('WallHall',10.65,20,.3,32,h); hull('WallSide',39.4,20,.4,32,h); hull('WallBack',X,35.9,29,.35,h)
    # shop front
    for s in(-1,1):
        m=X+s*8.75; box('Glass',GLASS,m,4,top/2+.1,11.26,.06,top-.3); hull('ShopGlass',m,4,11.5,.2,top)
        box(g,GREY,m,3.99,.17,11.24,.42,.3,.03)
        for i in range(6): box(g,SEAL,X+s*(3.08+2.25*i),4,top/2+.02,.14,.34,top-.04)
        for z in((2.95,top-.12) if top<7 else (2.95,5.7,top-.12)): box(g,STEEL,m,4,z,11.28,.24,.12)
        with at(X+s*4.6,4.32): # parked sliding leaf
            box('Glass',GLASS,0,0,1.55,2.7,.04,2.7)
            for q in(-1,1): box(g,STEEL,q*1.35,0,1.55,.09,.1,2.9)
            for z in(.16,2.96): box(g,STEEL,0,0,z,2.8,.1,.12)
        post(g,STEEL,X+s*3.4,.15,0,3.4,.13,10); box(g,ZINC,X+s*3.4,.15,.09,.42,.42,.16,.03); hull('PorchPost',X+s*3.4,.15,.28,.28,3.4)
    box('Glass',GLASS,X,4,(3.72+top)/2,5.96,.06,top-3.9); box(g,STEEL,X,4,3.55,6.0,.3,.3); box(g,SEAL,X,4.24,3.18,12.0,.16,.14)
    # fascia with panel joints, lit edge and gutter
    n=12; w=29/n; fz=(top+h)/2
    box(g,SEAL,X,3.98,fz,28.9,.5,h-top-.04)
    for i in range(n): box(g,accent,10.5+w*(i+.5),3.62,fz-.02,w-.05,.26,h-top-.12)
    box(g,ZINC,X,3.36,h-.1,29.1,.24,.16,.03); box(g,STEEL,X,3.55,top+.02,29,.36,.08); hull('Fascia',X,3.8,29,.9,h-top,top)
    for u in(12.5,16.5,33.5,37.5): box(g,STEEL,u,3.3,top+.42,.3,.4,.2,.03); box(g,NEON,u,3.24,top+.31,.2,.22,.03)
    # porch
    box(g,accent,X,1.9,3.58,8.4,4.3,.34,.05); box(g,STEEL,X,1.95,3.4,8.0,3.9,.06)
    for u in(22.4,25,27.6): box(g,NEON,u,1.9,3.35,.9,.3,.05)
    hull('Porch',X,1.9,8.4,4.3,.4,3.38)
    sz=h-.85 if kind=='Market' else h-1.5
    box(g,STEEL,X,2.62,sz,7.4,.5,4.9,.06); box(g,accent,X,2.3,sz,7.1,.3,4.6,.06)
    for s in(-1,1): box(g,CREAM,X,2.14,sz+s*2.08,6.7,.04,.07); box(g,CREAM,X+s*3.32,2.14,sz,.07,.04,4.09)
    icon(g,'wood' if kind=='Market' else 'seat',X,2.15,sz,1.75 if kind=='Market' else 1.55,.14); hull('SignBoard',X,2.45,7.4,.8,4.9,sz-2.45)
    for s in(-1,1): box(g,STEEL,X+s*2.6,3.05,sz-1.2,.2,.7,.2)
    fins=9 if kind=='Market' else 9
    for i in range(fins): box(g,GRAIN if kind=='Market' else OAK,33.1+i*.75,3.3,top/2+.02,.24,.5,top-.1,.03)
    for z in(.5,top-.5): box(g,SEAL,36.1,3.535,z,6.4,.06,.12)
    hull('Fins',36.1,3.3,6.3,.55,top)
    # roof
    box('Roof','B7B6AC',X,19.65,h+.21,30.4,33.3,.34,.06); box('Roof','8E9BA0',X,19.65,h+.4,29.4,32.3,.06); hull('ShopRoof',X,19.65,30.4,33.3,.45,h)
    for u in(X-6,X+6):
        box('Roof',ZINC,u,26,h+1.12,5,3.4,1.38,.08); box('Roof',GREY,u,24.28,h+1.05,4.4,.06,.9)
        for d in(-1.2,1.2): post('Roof',SEAL,u+d,26,h+1.8,h+1.94,.95,12); post('Roof',ZINC,u+d,26,h+1.94,h+2.02,.28,8)
def yard(kind,accent):
    for y in(-40,-22,-3,17,38): tree(-47.6,y,rnd.uniform(5.6,7.4))
    for y in range(-43,44,4):
        if (y+43)%8!=0 or y%5<3: shrub('Flora',-48.1+rnd.uniform(-.5,.5),y,.2,.55,.8)
    lamp(-42.2,-35,.2,90); tree(-42.2,-38.6,6); tree(-42.2,-31.4,5.4)
    for u in(-43.6,-40.8):
        for y in(-37,-33): shrub('Flora',u,y,.2,.5,.7)
    # sign island with pylon and flags
    with at(-12.4,-41.8):
        box('Props',ZINC,0,0,.4,2.4,.9,.5,.05)
        for s in(-1,1): box('Props',STEEL,s*.7,0,4,.28,.28,7.4)
        box('Props',STEEL,0,0,8.7,6.1,.5,4.6,.08)
        for a in(0,180):
            with at(0,0,0,a): box('Props',accent,0,-.27,8.7,5.8,.12,4.3,.04); icon('Props','wood' if kind=='Market' else 'seat',0,-.33,8.7,1.5,.1)
        hull('Pylon',0,0,2.4,.9,11)
    for i,u in enumerate((-18,-22.5,-27)): flagpole(u,-42.4,accent if i!=1 else GOLD)
    for i in range(12):
        if abs(-29.6+i*1.7+12.4)>1.6 and i%4!=2: shrub('Flora',-29.6+i*1.7,-41,.2,.42,.62)
    for u in(14,22,30,38): tree(u,-42.7,rnd.uniform(5,6.4))
    for i in range(12): 
        if i%4!=1: shrub('Flora',12.4+i*2.6,-42.6+.3*(i%2),.2,.55,.85)
    lamp(46.4,-35.6,.2,90); tree(46.4,-40.6,6.4); tree(46.4,-30.4,5.6)
    for y in(-42.6,-38,-33,-28.6): shrub('Flora',44.7,y,.2,.55,.8); shrub('Flora',48.3,y+.8,.2,.5,.7)
    for y in range(-23,44,4): shrub('Flora',48.85,y,.2,.5,.75)
    lamp(13.2,-24.6,0,0); lamp(-37.5,-25,0,90)
    # forecourt
    trolley_bay(16.2,-17,-90,accent); bikes(30,-8.6,5); bench(20.6,-13.2,90); bench(29.4,-13.2,-90)
    for y in(-23.5,-18.6,-7.6,-2.4):
        for u in(21.8,28.2): tub(u,y,tall=(1.5 if y in(-18.6,-2.4) else 0))
    # goods area beside the hall, outside the turning area
    forklift(-39.4,-13,205)
    pallets(-43.2,-20.2,5); pallets(-43.4,-17.6,2,90); pallets(-41.2,-20.4,3)
    for i,y in enumerate((-8.4,-7.3,-6.2,-5.1)): cage(-43.6,y,0,(accent,'C08A52',GREY,GOLD)[i])
    cage(-43.6,-7.3,1.0,accent,solid=False); hull('CageTop',-43.6,-7.3,1.24,.84,.96,1.0)
    for x,y,n in((-40.6,-3.6,4),(-40.4,-1,3)):
        pallet('Props',x,y,0)
        for m in range(n): box('Props',(OAK,'C08A52')[m%2] if kind=='Market' else ('C08A52',CREAM)[m%2],x,y,.3+m*.3,1.12-.04*(m%2),.76,.28,.015)
        hull('Load',x,y,1.2,.8,.15+n*.3)
    for u in(-42.6,-39.4): # recycling containers
        with at(u,12): 
            prism('Props',GREY if u<-41 else accent,R(-1.1,1.1,-.75,.75),.12,1.35,1.12); box('Props',SEAL,0,0,1.4,2.55,1.75,.1,.03)
            for s in(-1,1): box('Props',SEAL,s*.9,0,.07,.2,1.3,.12); box('Props',SEAL,s*1.25,0,1.1,.12,.6,.12)
            hull('Container',0,0,2.5,1.75,1.45)
def timber_store(accent):
    for i in range(5):
        for u in(37.7,46.3): box('Props',STEEL,u,-22+i*6,2.7,.26,.26,5.4,.03); box('Props',ZINC,u,-22+i*6,.12,.5,.5,.24,.03); hull('StorePost',u,-22+i*6,.32,.32,5.4)
        box('Props',STEEL,42,-22+i*6,5.34,8.9,.18,.3)
    box('Props',STEEL,42,-10,5.62,10,25.2,.22); box('Props',accent,42,-10,5.8,10.3,25.5,.18,.04); hull('StoreRoof',42,-10,10.3,25.5,.4,5.5)
    for i in range(12): box('Props','C4561F',42,-21.5+i*2.09,5.93,10.1,.08,.08)
    for i in range(4):
        y=-19+i*6; n=(3,2,3,1)[i]; hull('LumberStack',42,y,7,3.4,n*1.3)
        for j in range(n):
            z=j*1.3
            for d in(-2.6,0,2.6): box('Props',GRAIN,42+d,y,z+.09,.2,3.3,.18)
            for k in range(5):
                for q in (range(3) if k==4 else (1,)): box('Lumber',(OAK,PINE,'C08A52')[(k*2+q+j+i)%3],42+.06*((k+q)%3-1),y-1.12+q*1.12,z+.29+k*.215,6.9-.1*((q+k)%2),1.08 if k==4 else 3.3-.08*(k%2),.2)
            for d in(-2,2): box('Props',SEAL,42+d,y,z+.715,.1,3.38,1.09)
def terrace(accent):
    "Dealer: pergola with garden furniture instead of the timber store"
    n=0
    for i in range(12):
        for j in range(3): box('Props',(OAK,'C08A52')[(i+j)%2],42,-20.5+i*1.5+.75*0,.07,8.6,1.44,.12) if j==0 else None
    hull('Deck',42,-12.25,8.6,18,.13)
    for y in(-20.8,-12.25,-3.7):
        for u in(38,46): box('Props',STEEL,u,y,1.55,.16,.16,3.1); hull('PergolaPost',u,y,.2,.2,3.1)
        box('Props',STEEL,42,y,3.16,8.6,.16,.24)
    for i in range(11): box('Props',OAK,38.1+i*.78,-12.25,3.38,.1,18.2,.2)
    for u in(38,46): box('Props',STEEL,u,-12.25,3.2,.14,17.1,.14)
    z=.13; g='Props'
    with at(42,0,z):
        table(g,0,-17.6,0,2.0,.95)
        for s in(-1,1):
            for q in(-1,1): chair(g,s*.55,-17.6+q*.78,0,CORAL,180 if q<0 else 0)
        sofa(g,0,-9.4,0,2.3,GREY,0); table(g,0,-11,0,1.1,.7,0,.38); sofa(g,2.4,-11,0,1.0,CORAL,-90,CREAM); sofa(g,-2.4,-11,0,1.0,CORAL,90,CREAM)
        bench(0,-5.4)
    for u,y in((38.7,-14.6),(45.3,-14.6),(38.7,-7.2),(45.3,-7.2)):
        with at(0,0,z): tub(u,y,tall=1.2)
def interior_lights(h,z,xs,ys):
    for y in ys:
        box('Inside',STEEL,25,y,h-.27,28,.2,.44)
        for x in xs:
            for d in(-1.3,1.3): rod('Inside',SEAL,(x+d,y,z),(x+d,y,h-.48),.025)
            box('Inside',SEAL,x,y,z,3.2,.42,.13); box('Inside',NEON,x,y,z-.075,2.9,.26,.03)
    for y in(9,17,25,32): lamps.append(dict(position=[25*state['s'],y,min(z-.5,5.3)],range_m=13,brightness=1.0,color=[1,.95,.86]))
def market_inside(h):
    g='Inside'; block=[R(21.4,21.6,4,16),R(28.4,28.6,4,16)]
    for i in range(12):
        for j in range(13):
            w,d=28.2/12,31.7/13; x,y=10.85+i*w,4+j*d
            for p in minus(R(x,x+w,y,y+d),block): flat('Floor',('A9A496','9C988C')[(i+j)%2],p,FLOOR)
    for b in block: flat('Floor','C4561F',b,FLOOR)
    interior_lights(h,5.9,(14.5,20,25,30,35.5),(7,13,19,25,31))
    # checkout, same position and footprint
    t='Till'; hull('Till',25,10,5,1.1,1.08)
    box(t,STEEL,25,10,.1,4.9,1.0,.18); box(t,ORANGE,25,10,.56,5,1.08,.76,.04); box(t,SEAL,25,10,1.0,5.1,1.16,.13,.03)
    for i in range(9): box(t,'C4561F',22.9+i*.525,9.452,.56,.04,.02,.62)
    box(t,ZINC,25,9.42,.24,4.9,.06,.09)
    for s in(-1,1):
        x=25+s*1.45; box(t,GREY,x,9.8,1.075,1.5,.46,.03); box(t,SEAL,x,9.8,1.095,1.36,.4,.02)
        box(t,STEEL,x+s*.3,10.28,1.2,.12,.12,.28); box(t,SEAL,x+s*.3,10.26,1.5,.7,.07,.46,.03); box(t,'3F8E96',x+s*.3,10.215,1.5,.6,.02,.36)
        box(t,GREY,x-s*.95,9.72,1.13,.2,.26,.1,.02); box(t,GOLD,x-s*.95,9.7,1.19,.14,.16,.02)
        box(t,CREAM,x-s*.6,10.2,1.17,.26,.3,.2,.03); box(t,SEAL,25+s*1.1,10,5.6,.05,.05,3.2)
    box(t,ORANGE,25,10,3.34,3.4,.24,1.3,.05); icon(t,'wood',25,9.88,3.34,.55,.05); icon(t,'box',25,9.45,.56,.26,.04)
    for i,(x,y) in enumerate((x,y) for x in(14.5,20,30,35.5) for y in(18,28)): rack(x,y,('plant','panel','paint','tool','screw','mix','wood','wood')[i],i)
    # walls: bands, posts, tool boards, back display
    for x,s in((10.82,1),(39.2,-1)):
        box(g,GREY,x+s*.035,20,.3,.06,31.6,.56); box(g,'C4561F',x+s*.035,20,4.72,.06,31.6,.4)
        for y in range(5,36,5): box(g,STEEL,x+s*.095,y,h/2-.2,.16,.2,h-.5)
        with at(x+s*.02,0,0,90*s):
            for c in(12.5,22.5):
                L=c*s; box(g,'8A7B63',L,-.05,2.0,3.8,.08,2.2)
                box(g,GRAIN,L,-.088,3.14,4.0,.14,.1); box(g,GRAIN,L,-.088,.86,4.0,.14,.1)
                for i in range(6):
                    X=L-1.55+i*.62; y=-.12; k=(i+int(c))%6
                    if k==0: box(g,GRAIN,X,y,1.95,.05,.05,1.0); box(g,STEEL,X,y,2.45,.34,.07,.13)
                    elif k==1: plate(g,ZINC,[(X-.12,1.4),(X+.02,1.4),(X+.16,2.3),(X-.16,2.3)],y+.03,.03); box(g,CORAL,X,y,2.45,.32,.06,.26,.02)
                    elif k==2: box(g,GOLD,X,y-.05,2.35,.2,.16,.34,.03); box(g,SEAL,X,y-.05,2.08,.12,.12,.3,.02); box(g,GOLD,X-.02,y-.05,1.88,.2,.14,.12,.02)
                    elif k==3: box(g,ZINC,X,y,1.75,.05,.04,.9); box(g,PETROL,X,y,2.4,.08,.07,.4)
                    elif k==4: cyl(g,ORANGE,(X,y+.03,2.2),(X,y-.05,2.2),.24,10); cyl(g,SEAL,(X,y-.05,2.2),(X,y-.07,2.2),.13,8)
                    else: box(g,GRAIN,X,y,2.0,.045,.045,1.5); box(g,LEAF,X,y,1.25,.36,.07,.1)
    box(g,ORANGE,25,35.72,5.6,28,.1,1.9,.03); icon(g,'wood',25,35.66,5.6,.7,.06); icon(g,'panel',18,35.66,5.55,.62,.03); icon(g,'paint',32,35.66,5.5,.6,.05)
    for x in(16,20,30,34):
        hull('Display',x,34.96,3,1.2,.56); box('Rack',STEEL,x,34.96,.28,3,1.2,.54,.04)
        if x in(16,34):
            for i in range(9): box('Rack',(GRAIN,OAK,'C08A52')[i%3],x+(i-4)*.31,34.95-.02*(i%2),2.1+.12*((i*2)%3),.27,.34,3.0+.24*((i*2)%3),.015)
        else: # sample doors and tiles
            for i in(-1,1):
                box(g,OAK if i*x>0 and x==20 else CREAM,x+i*.7,34.95,1.75,1.1,.1,2.36,.02); box(g,GREY,x+i*.7,34.89,2.2,.7,.03,.9); box(g,GREY,x+i*.7,34.89,1.1,.7,.03,.6); box(g,SEAL,x+i*.7+.42,34.86,1.7,.05,.08,.18)
    for i in range(6):
        for j in range(5): box(g,(CORAL,GOLD,LEAF,PETROL,GREY,OAK)[(i+j*2)%6],22.9+i*.84,35.7,1.0+j*.62,.74,.06,.52)
    hull('Swatches',25,35.68,5.2,.2,3.8)
    # promo tables by the window
    for x in(14.2,18.4):
        with at(x,7.2):
            box('Rack','C08A52',0,0,.35,2.3,1.1,.66,.03); box('Rack',GRAIN,0,0,.1,2.4,1.2,.16); hull('Promo',0,0,2.4,1.25,1.1)
            for i in range(4):
                for q in(-.28,.28):
                    if x<16: post(g,(CORAL,GOLD)[i%2],-.85+i*.56,q,.67,.88,.13,7,1.3); shrub('Stock',-.85+i*.56,q,.88,.2,.45,n=6)
                    else: post(g,CREAM,-.85+i*.56,q,.67,1.05,.18,8,1.05); post(g,(PETROL,ORANGE,GOLD,LEAF)[i],-.85+i*.56,q,1.05,1.1,.195,8)
    for i in range(3): trolley(31.2+i*.75,6.1,0,FLOOR,g=g)
    hull('Trolleys',31.95,6.2,2.2,1.1,1.05)
def dealer_inside(h):
    g='Inside'
    path=[R(23.4,26.6,4,24)]
    for i in range(47):
        w=28.2/47; x=10.85+i*w; off=(i*37%10)*.35
        ys=[4]+[y for y in(4+off+k*4 for k in range(9)) if 4.2<y<35.5]+[35.7]
        for q,(a,b) in enumerate(zip(ys,ys[1:])):
            for p in minus(R(x,x+w,a,b),path): flat('Floor',('B58452','A87645','BE8F5D')[(i*2+q)%3],p,FLOOR)
    flat('Floor','8F9694',path[0],FLOOR)
    interior_lights(h,7.6,(14.5,20,25,30,35.5),(8,14.5,21,27.5,33))
    for x,s in((10.82,1),(39.2,-1)): box(g,GRAIN,x+s*.03,20,.12,.05,31.6,.2)
    box(g,PETROL,10.86,20,8.2,.08,31.4,1.0); box(g,PETROL,25,35.72,7.2,28.2,.1,3.0,.03); icon(g,'seat',25,35.66,7.2,1.05,.1)
    def stage(u,y,w,d,col,rug,name,wall=1):
        "Low plinth, back wall towards the outer side, symbol plate"
        s=1 if u>25 else -1
        box(g,CREAM,u,y,.07,w,d,.1,.02); hull('Stage',u,y,w,d,.12)
        if rug: box(g,rug,u-s*.2,y,.13,w-1.5,d-1.3,.03,.01)
        if wall:
            box(g,col,u+s*(w/2-.1),y,1.67,.16,d,3.1,.02); hull('Partition',u+s*(w/2-.1),y,.16,d,3.2)
    zoom=lambda u,y,k=1.2:at(u*(1-k),y*(1-k),.12*(1-k),0,0,k)
    z=.12; zr=.147
    stage(33.6,9.5,7.2,5.6,PETROL,CORAL,'sofa')
    with zoom(33.6,9.5):
        sofa(g,35.6,9.5,zr,2.7,GREY,-90); table(g,33.8,9.5,zr,1.0,1.4,0,.38); sofa(g,33.6,11.1,zr,1.05,GOLD,0,CREAM); floorlamp(g,36.1,7.6,z,1.75,CREAM); potted(g,35.9,11.4,z)
        table(g,33.2,7.7,zr,.6,.6,0,.45)
    stage(16.4,9.5,7.2,5.6,CORAL,GREY,'table')
    with zoom(16.4,9.5):
        table(g,16.4,9.5,zr,2.2,1.0); post(g,CREAM,16.4,9.5,zr+.75,zr+.9,.1,8,1.5); shrub(g,16.4,9.5,zr+.88,.13,.25)
        for s in(-1,1):
            for q in(-.6,.6): chair(g,16.4+q,9.5+s*.82,zr,(PETROL,GOLD)[(s>0)^(q>0)],0 if s>0 else 180)
        for q in(-.6,.6): pendant(g,16.4+q,9.5,1.75,6.25,GOLD,.27)
        shelf(g,13.75,9.5,z,90,1.8,1.1,OAK,PETROL,3)
    stage(33.6,17.5,7.2,6.2,GOLD,PETROL,'bed')
    with zoom(33.6,17.5):
        bed(g,34.9,17.5,zr,-90,CORAL); nightstand(g,36.05,19.0,z); nightstand(g,36.05,16.0,z); wardrobe(g,33.2,19.55,z,1.7,2,GREY,0); box(g,OAK,32.9,17.5,zr+.2,.5,1.5,.4,.06); hull('Bench',32.9,17.5,.5,1.5,.45,z)
    stage(16.4,17.5,7.2,6.2,PETROL,None,'chairs')
    with zoom(16.4,17.5):
        for i in range(6):
            px,py=15+(i%2)*2.3,15.7+(i//2)*1.8; k=.24+.2*(i//2); box(g,(GOLD,OAK)[i%2],px,py,.121+k/2,.95,.95,k,.03); chair(g,px,py,.121+k,(CORAL,CREAM,GREY)[i%3],70+20*(i%2),(OAK,GRAIN)[i%2]); hull('ChairPlinth',px,py,.95,.95,1.2)
    stage(33.6,25.6,7.2,6.0,GREY,None,'wardrobe')
    with zoom(33.6,25.6): wardrobe(g,36.05,25.2,z,2.8,4,PETROL,-90); wardrobe(g,33.6,27.65,z,1.9,2,GOLD,0); stool(g,34.4,25.0,z,CORAL); hull('Stool',34.4,25,.5,.5,.5); floorlamp(g,31.6,27.5,z,1.6,CORAL,1); table(g,32,24.4,z,.8,1.3,0,.75)
    stage(16.4,25.6,7.2,6.0,GOLD,GREY,'shelf')
    with zoom(16.4,25.6): shelf(g,13.75,24.2,z,90,1.7,2.1); shelf(g,13.75,26.05,z,90,1.7,1.7,GRAIN,OAK); shelf(g,16.6,27.8,z,0,1.7,1.5,OAK,PETROL,4); sofa(g,16.6,25.2,zr,1.05,PETROL,40,CORAL); floorlamp(g,15.2,24.4,zr,1.7,GOLD)
    for s in(-1,1):
        for y in(10.5,20.5): 
            with at(25+s*2.2,y): tub(0,0,g,.27,.5,1.1)
        for y,c in((9.5,(CORAL,PETROL)),(17.5,(PETROL,GOLD)),(25.6,(GOLD,GREY))): # framed colour panels on the partitions
            for q in(-1.5,0,1.5):
                if y==9.5 and s>0 or y==17.5 or y==25.6 and s<0 and q>0 or y==9.5: tagbox(g,CREAM,25+s*12.0,y+q,2.45,s,1.1,.62); tagbox(g,c[int(q)%2],25+s*11.98,y+q,2.45,s,.94,.46)
    # stools and lamps along the back wall
    for i in range(6):
        k=.22+.16*(i%3); box(g,(OAK,CREAM)[i%2],32.2+i*1.05,33.6,k/2+.012,.8,.8,k,.03); stool(g,32.2+i*1.05,33.6,k+.012,(CORAL,PETROL,GOLD)[i%3],i*17,.46 if i%2 else .62); hull('StoolPlinth',32.2+i*1.05,33.6,.8,.8,1.0)
    box(g,CREAM,15.2,33.7,.13,6.6,1.5,.24,.03); hull('LampPlinth',15.2,33.7,6.6,1.5,.25)
    for i in range(6): floorlamp(g,12.6+i*1.05,33.6+.25*(i%2),.25,(1.8,1.45,1.95)[i%3],(GOLD,CORAL,PETROL,CREAM)[i%4],i%3)
    for i in range(5): pendant(g,12.8+i*1.2,32.6,3.0+.35*(i%2),7.6,(PETROL,GOLD,CORAL)[i%3],.3)
    # counter
    hull('Counter',25,28,4.2,.95,1.08); hull('CounterWall',25,31.2,6,.25,3.2)
    box(g,GRAIN,25,28,.1,4,.8,.18); box(g,PETROL,25,28,.58,4.2,.9,.8,.05); box(g,OAK,25,27.98,1.03,4.4,1.05,.1,.03)
    for i in range(9): box(g,OAK,23.2+i*.45,27.53,.58,.1,.04,.68)
    box(g,SEAL,26.1,28.1,1.32,.62,.06,.4,.02); box(g,STEEL,26.1,28.15,1.13,.1,.1,.12); box(g,'3F8E96',26.1,28.065,1.32,.54,.012,.32); lampshade(g,23.5,28,1.08,.42)
    box(g,SEAL,25.0,27.8,1.09,.3,.22,.03)
    box(g,OAK,25,31.2,1.6,6,.2,3.18,.03); box(g,PETROL,25,31.06,2.2,3.0,.08,1.6,.03); icon(g,'seat',25,31.02,2.2,.6,.05)
    # signature chair on a round plinth
    post(g,OAK,25,16,.012,.3,1.25,16); post(g,CREAM,25,16,.3,.36,1.1,16); sofa(g,25,16,.36,1.15,CORAL,18,GOLD); hull('RoundPlinth',25,16,2.2,2.2,1.2)
    for s in(-1,1): 
        with at(25+s*2.55,5.6): tub(0,0,g,.3,.5,1.2)
def tagbox(g,c,x,y,z,s,w,h): box(g,c,x,y,z,.05,w,h)
def potted(g,x,y,z):
    with at(x,y,z): tub(0,0,g,.22,.4,1.1)
def site(kind):
    reset(1 if kind=='Market' else -1); rnd.seed(11); accent=ORANGE if kind=='Market' else PETROL
    h=11 if kind=='Market' else 8.6; H,top=(7.4,5.95) if kind=='Market' else (11.6,8.7)
    ground(kind,H); bay_doors(kind,h,accent); shop(kind,H,top,accent); yard(kind,accent)
    if kind=='Market': timber_store(accent); market_inside(H)
    else: terrace(accent); dealer_inside(H)

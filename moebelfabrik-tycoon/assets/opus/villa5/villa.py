"""VBase and VHouse."""
from common import *
RUN,RISE,N=.35,.20,14          # stairs: tread, riser, treads below the terrace
def base():
    g='VBase'; group(g); W=12.85
    B('Stone',-W,W,-W,W,-3,-.05); quad('Joint',-12.6,12.6,-12.6,12.6,-.018)
    # retaining wall: piers and a coping all around, open at the stairs
    P=[-12.7+i*25.4/6 for i in range(7)]
    for s in(-1,1):
        for i,u in enumerate(P):
            L('y','White',u-.27,u+.27,*sorted((s*(W-.02),s*12.97)),-3,-.10)
            if s>0 or i!=3: L('x','White',*((u-.27,u+.27) if 0<i<6 else (u-.12,u+.12)),*sorted((s*(W-.02),s*12.97)),-3,-.10)
        B('Steel',*sorted((s*12.5,s*13)),-13,13,-.10,.05)
        if s>0: B('Steel',-12.5,12.5,12.5,13,-.10,.05)
        B('Steel',*sorted((s*1.95,s*12.5)),-13,-12.5,-.10,.05)
        # piers at the top of the stairs with a light
        a=sorted((s*1.5,s*1.95)); B('White',*a,-13,-12.5,-.10,1.12,.02); B('Lamp',a[0]+.06,a[1]-.06,-12.94,-12.56,1.115,1.25); B('Steel',a[0]-.03,a[1]+.03,-13.03,-12.47,1.248,1.32,.015)
        # cheek and handrail of the stairs
        k=RISE/RUN; e=-13-N*RUN; prism('Stone',[(-13.0,-3),(-13.0,.28),(e,.28-k*N*RUN),(e,-3)],*sorted((s*1.5,s*1.8)),'yz')
        h=lambda y,d:(y+13)*k+d; x=s*1.65
        for y in(-13.9,-15.4,-17.7): B('Steel',x-.03,x+.03,y-.03,y+.03,h(y,.20),h(y,1.02))
        prism('Steel',[(-13,h(-13,1.0)),(-13,h(-13,1.07)),(e,h(e,1.07)),(e,h(e,1.0))],x-.04,x+.04,'yz')
        prism('Glass',[(-13,h(-13,.40)),(-13,h(-13,.94)),(e+.2,h(e+.2,.94)),(e+.2,h(e+.2,.40))],x-.01,x+.01,'yz')
        solid('Wange'+'LR'[s>0],*sorted((s*1.5,s*1.8)),-13,-12.5,0,1.3)
        rail('y',s*12.75,-12.75,12.75,.05,8)
        rail('x',-12.75,*sorted((s*12.75,s*1.95)),.05,4,ends=(0,0)); solid('ZaunV'+'LR'[s>0],*sorted((s*1.95,s*13)),-12.85,-12.65,0,1.1); solid('Zaun'+'LR'[s>0],*sorted((s*12.65,s*12.85)),-13,13,0,1.1)
        solid('Gelaender'+'LR'[s>0]+'1',*sorted((s*1.5,s*1.8)),-15.45,-13,-3,.45); solid('Gelaender'+'LR'[s>0]+'2',*sorted((s*1.5,s*1.8)),e,-15.45,-3,-.95)
    rail('x',12.75,-12.75,12.75,.05,8,ends=(0,0)); solid('ZaunH',-13,13,12.65,12.85,0,1.1); solid('Platte',-13,13,-13,13,-3,0)
    for i in range(1,N+1):
        y=-13-RUN*i; z=-RISE*i; face('Tile',[(-1.5,y,max(-3,z-RISE-.004)),(1.5,y,max(-3,z-RISE-.004)),(1.5,y,z-.046),(-1.5,y,z-.046)]); B('White',-1.52,1.52,y-.03,y+RUN+.004,z-.05,z); solid(f'Stufe{i:02d}',-1.5,1.5,y,y+RUN,-3,z)
    # paving and lawns
    T=('Tile',)
    tiles(T,-2,2,-13,-1.6,0,3,9,.04); tiles(T,-8.4,12.5,-1.6,3,0,14,3,.04,1); tiles(T,4.8,12.5,3,10.8,0,5,5,.04); tiles(('White',),-8.4,4.8,3,10.8,0,5,3,.06)
    for a,b,c,d in((-12.5,-2.14,-12.5,-1.74),(-12.5,-8.54,-1.74,12.5),(-8.54,12.5,10.94,12.5),(2.14,12.5,-12.5,-1.74)): quad('Grass',a,b,c,d,.015)
    e=lambda *a:B('Stone',*a,-.02,.04)
    for s in(-1,1): e(*sorted((s*2,s*2.14)),-12.5,-1.74)
    e(-8.54,-2,-1.74,-1.6); e(2,12.5,-1.74,-1.6); e(-8.54,-8.4,-1.6,10.94); e(-8.4,12.5,10.8,10.94)
    # two planters on the landing, so that the empty plot does not look bare
    for s in(-1,1):
        x=s*3.1; B('Steel',x-.38,x+.38,-12.2,-11.44,0,.55,.03); B('Trunk',x-.32,x+.32,-12.14,-11.5,.54,.565); blob('Leaf',x,-11.82,.93,.40,.46,j=.03); solid('Kuebel'+'LR'[s>0],x-.38,x+.38,-12.2,-11.44,0,1.35)
GX0,GX1,GY0,GY1=-8,4.6,3,10.6     # ground floor
UX0,UX1,UY0,UY1=-3.4,5.4,2,10     # upper floor
F=.07; H1=3.2; S1=3.5; H2=6.4; T=.24
def clad(ax,c0,c1,u0,u1,z0,z1,n):
    d=(u1-u0)/n
    for i in range(n): L(ax,('Wood','WoodD','Wood','Wood')[i%4],u0+i*d+.012,u0+(i+1)*d-.012,c0,c1,z0,z1)
def shell():
    g='VHouse'; group(g)
    B('Stone',GX0-.12,GX1+.12,GY0-.12,GY1+.12,-.004,.055); tiles(('Oak','Oak','OakLight'),GX0+T,GX1-T,GY0+T,GY1-T,F,4,12,.012,1); quad('OakDark',GX0+T,GX1-T,GY0+T,GY1-T,.062)
    B('Tile',-1.6,1.6,1.9,GY0-.12,-.004,.045)
    # ground floor
    A,Bk=[(-7.6,-3.7,.12,2.95),(-3.0,2.2,.05,2.95)],[(-6.5,-1.5,.12,2.75),(1.0,3.6,1.2,2.4)]
    wall('x','White',GX0,GX1,GY0,GY0+T,.05,H1,A); wall('x','White',GX0,GX1,GY1-T,GY1,.05,H1,Bk)
    wall('y','White',GY0+T,GY1-T,GX0,GX0+T,.05,H1,[(4.2,8.6,.5,2.75)]); wall('y','White',GY0+T,GY1-T,GX1-T,GX1,.05,H1,[(5,8.6,1.95,2.75)])
    c=GY0+.13; win('x',c,-7.6,-3.7,.12,2.95,3); win('x',c,-3.0,-1.16,.05,2.95,1); win('x',c,1.16,2.2,.05,2.95,1)
    win('x',GY1-.12,-6.5,-1.5,.12,2.75,4); win('x',GY1-.12,1,3.6,1.2,2.4,2); win('y',GX0+.12,4.2,8.6,.5,2.75,3); win('y',GX1-.12,5,8.6,1.95,2.75,3)
    # portal in the company colour, open passage 2.0 x 2.5 m
    for s in(-1,1): B('Brand',*sorted((s*1.0,s*1.16)),GY0-.22,GY0+.32,.05,2.56); B('Nickel',*sorted((s*1.16,s*1.20)),GY0-.0,GY0+.04,.9,1.7)
    B('Brand',-1.16,1.16,GY0-.22,GY0+.32,2.56,2.95); clad('x',GY0-.05,GY0+.01,2.28,4.58,.10,3.18,8); clad('y',GX1-.01,GX1+.04,3.05,GY1-.05,.10,1.85,12)
    # slab between the floors = roof of the entrance, balcony and roof terrace
    B('White',-8.4,5.7,.7,11,H1,S1); B('Brand',-8.4,5.7,.655,.70,H1+.07,H1+.21)
    B('Wood',-8.1,-3.85,.95,2.98,H1-.03,H1+.004); B('Wood',-3.3,5.4,.95,2.98,H1-.03,H1+.004)
    for x in(-6.9,-5,-2.2,0,2.2,4.3): B('Lamp',x-.09,x+.09,1.8,1.98,H1-.045,H1-.028)
    for x in(-8.05,5.35): C('Steel',(x,1.05,-.004),(x,1.05,H1+.01),.075,10)
    B('Brand',-3.8,-3.4,.45,3.0,-.004,7.15,.02)      # blade
    # upper floor
    wall('x','White',UX0,UX1,UY0,UY0+T,S1,H2,[(-3.0,1.4,3.56,6.15),(2.6,4.6,4.35,5.85)]); wall('x','White',UX0,UX1,UY1-T,UY1,S1,H2,[(-2.4,.2,4.3,5.9),(2,4.4,4.3,5.9)])
    wall('y','White',UY0+T,UY1-T,UX0,UX0+T,S1,H2,[(3.6,7.2,3.56,5.95)]); wall('y','White',UY0+T,UY1-T,UX1-T,UX1,S1,H2,[(3.4,4.8,4.2,5.9),(6.6,8,4.2,5.9)])
    win('x',UY0+.13,-3,1.4,3.56,6.15,4); win('x',UY0+.06,2.6,4.6,4.35,5.85,2); win('x',UY1-.12,-2.4,.2,4.3,5.9,2); win('x',UY1-.12,2,4.4,4.3,5.9,2)
    win('y',UX0+.12,3.6,7.2,3.56,5.95,3); win('y',UX1-.12,3.4,4.8,4.2,5.9,1); win('y',UX1-.12,6.6,8,4.2,5.9,1)
    d=(5.38-1.5)/12       # timber around the bedroom window
    for i in range(12):
        a,b=1.5+i*d+.012,1.5+(i+1)*d-.012; k=('Wood','WoodD','Wood','Wood')[i%4]
        for z0,z1 in(((3.52,4.33),(5.87,6.38)) if b>2.6 and a<4.6 else ((3.52,6.38),)): B(k,a,b,UY0-.05,UY0+.01,z0,z1)
    B('Oak',-3.1,5.1,5.0,5.1,S1,H2)                 # partition: from outside the rooms look finished, not empty
    for a,b in((-2.9,-2.3),(.75,1.32),(2.62,2.95),(4.25,4.58)):
        for i in range(3): q=(b-a)/3; B('White',a+i*q,a+(i+.75)*q,UY0+.36+.05*(i%2),UY0+.44+.05*(i%2),3.52 if a<1.4 else 4.2,6.2)
    B('Brand',-1.9,.1,4.0,4.95,3.62,3.98); B('White',-1.85,-.95,4.55,4.93,3.96,4.12); B('White',-.85,.05,4.55,4.93,3.96,4.12); B('WoodD',-2.0,.2,4.92,4.99,3.5,4.6)
    for x in(-2.4,.65): C('Lamp',(x,4.6,4.45),(x,4.6,4.7),.13,8,.09); C('Steel',(x,4.6,S1-.01),(x,4.6,4.46),.03,6)
    # roof
    B('White',-4.0,6.0,.9,10.5,H2,6.72,.03); quad('Joint',-3.7,5.7,1.2,10.2,6.735); B('Brand',-4.0,6.0,.86,.90,H2+.09,H2+.22); B('Wood',-3.35,5.8,1.05,UY0-.06,H2-.03,H2+.004)
    for x in(-2.4,-.6,3.2,4.7): B('Lamp',x-.08,x+.08,1.45,1.61,H2-.045,H2-.028)
    for i in range(4):
        for j in(0,1):
            with at((-2.2+1.35*i,5.4+2.1*j,6.98),(.26,0,0)): B('Nickel',-.63,.63,-.9,.9,-.04,-.005); B('Screen',-.59,.59,-.86,.86,-.006,.012)
        for x in(0,): B('Steel',-2.2+1.35*i+x-.03,-2.2+1.35*i+x+.03,6.1,6.16,6.73,7.12); B('Steel',-2.2+1.35*i+x-.03,-2.2+1.35*i+x+.03,8.2,8.26,6.73,7.12)
    B('Steel',3.6,5.0,2.4,3.8,6.72,6.92); B('Glass',3.7,4.9,2.5,3.7,6.915,6.95)
    # roof terrace
    tiles(('Wood','Wood','WoodD'),-8.15,-3.45,3.05,10.75,S1+.02,1,14,.03); quad('Joint',-8.15,-3.45,3.05,10.75,S1+.008)
    rail('y',-8.25,.85,10.85,S1,4); rail('x',.85,-8.25,-3.85,S1,2,ends=(0,1)); rail('x',.85,-3.35,5.55,S1,4); rail('y',5.55,.85,1.97,S1,1,ends=(0,0)); rail('x',10.85,-8.25,-3.45,S1,2,ends=(0,1))
    for y in(8.6,10.0): B('Steel',-7.95,-7.4,y-.35,y+.35,S1+.016,S1+.5,.02); blob('Leaf',-7.67,y,S1+.78,.36,.44)
    sofa(-6.0,5.3,S1+.02,1.9,0,'White',0)
def sofa(x,y,z,w,t,k,r=.03):
    "Low lounge, front +x, turned by t. y is the middle of the length w"
    with at((x,y,z),(0,0,t)):
        B('Steel',-.40,.36,-w/2+.06,w/2-.06,-.004,.12); B(k,-.45,.45,-w/2,w/2,.10,.34,r); B(k,-.45,-.22,-w/2,w/2,.33,.76,r)
        for s in(-1,1): B(k,-.23,.45,*sorted((s*w/2,s*(w/2-.2))),.33,.52)
        n=round((w-.4)/.8)
        for i in range(n): q=(w-.42)/n; a=-w/2+.21+i*q; B('Brand',-.21,.47,a+.01,a+q-.01,.335,.45,r)
def rooms():
    g='VHouse'; group(g)
    B('White',-6.35,-4.0,4.2,7.6,F-.004,F+.012); B('Brand',-6.2,-4.15,4.35,7.45,F+.01,F+.018); sofa(-6.95,5.9,F,2.7,0,'Tile')
    B('WoodD',-5.55,-4.75,5.3,6.5,F+.28,F+.36,.015); 
    for x in(-5.45,-4.85):
        for y in(5.4,6.4): B('Steel',x-.03,x+.03,y-.03,y+.03,F+.012,F+.29)
    B('Nickel',-5.25,-5.05,5.8,6.0,F+.355,F+.42); blob('Leaf',-5.15,5.9,F+.52,.13,.13)
    # shelf on the back wall
    x0,x1,y0,y1=-1.1,.7,10.0,GY1-T; B('WoodD',x0,x1,y1-.03,y1+.004,F-.004,2.4)
    for x in(x0,(x0+x1)/2-.02,x1-.04): B('Wood',x,x+.04,y0,y1-.03,F-.004,2.4)
    for z in(.10,.66,1.22,1.78,2.36): 
        for a,b in((x0+.04,(x0+x1)/2-.02),((x0+x1)/2+.02,x1-.04)): B('Wood',a,b,y0+.01,y1-.03,z,z+.04)
    for x,z,w,h,k in((-.95,.70,.35,.34,'Brand'),(-.55,.70,.25,.28,'Amber'),(.1,.70,.4,.3,'Tile'),(-.9,1.26,.5,.22,'Steel'),(.05,1.26,.22,.38,'White'),(.35,1.26,.2,.3,'Brand'),(-.8,1.82,.22,.36,'Amber'),(.15,1.82,.4,.24,'Steel'),(-.95,.14,.6,.36,'Tile')): B(k,x,x+w,y0+.05,y0+.26,z-.002,z+h)
    # kitchen along the right wall, island with stools
    w=GX1-T; B('Steel',w-.55,w,4.31,9.69,F-.004,.17); B('White',w-.62,w+.004,4.3,8.3,.165,.95); B('Oak',w-.66,w+.004,4.26,8.3,.95,1.0); B('WoodD',w-.66,w+.004,8.3,9.7,.165,2.5)
    for i in range(1,5): B('Steel',w-.628,w-.61,4.3+i*.8-.008,4.3+i*.8+.008,.2,.93)
    B('Steel',w-.67,w-.65,8.98,9.0,.2,2.45); 
    for y in(8.88,9.1): B('Nickel',w-.70,w-.655,y-.015,y+.015,1.1,1.6)
    B('Black',w-.52,w-.10,5.0,5.8,.998,1.012); B('Nickel',w-.5,w-.12,6.9,7.5,.998,1.010); C('Nickel',(w-.08,7.2,.99),(w-.08,7.2,1.28),.02,6); B('Nickel',w-.30,w-.06,7.18,7.22,1.27,1.31)
    B('Steel',1.65,2.35,5.7,8.1,F-.004,.17); B('White',1.62,2.38,5.65,8.15,.165,.95); B('Brand',1.60,1.63,5.64,8.16,.75,.90); B('Oak',1.4,2.44,5.58,8.22,.95,1.01,.01)
    for y in(6.1,6.9,7.7): C('Oak',(1.1,y,.68),(1.1,y,.74),.19,8); C('Steel',(1.1,y,F+.02),(1.1,y,.69),.035,4); C('Steel',(1.1,y,F-.004),(1.1,y,F+.022),.17,8); C('Steel',(1.95,y,2.35),(1.95,y,H1+.01),.012,4); C('Amber',(1.95,y,2.12),(1.95,y,2.36),.17,8,.05); C('Lamp',(1.95,y,2.10),(1.95,y,2.125),.10,8)
    for x,y in((-5.4,5.9),(-1.6,5.2),(-1.6,8.4),(-5.4,8.9)): C('Lamp',(x,y,H1-.02),(x,y,H1+.004),.22,8)
    B('Steel',-7.55,-7.05,9.6,10.1,F-.004,.5,.02); blob('Leaf',-7.3,9.85,1.05,.38,.6); B('WoodD',GX0+T-.004,GX0+T+.03,8.9,9.5,1.2,2.2)
def house():
    shell(); rooms(); group('VHouse')
    # walls as boxes, the passage 2.0 m wide stays free
    solid('WandVL',GX0,-1.0,GY0,GY0+T,0,H1); solid('WandVR',1.0,GX1,GY0,GY0+T,0,H1); solid('WandH',GX0,GX1,GY1-T,GY1,0,H1); solid('WandL',GX0,GX0+T,GY0,GY1,0,H1); solid('WandR',GX1-T,GX1,GY0,GY1,0,H1)
    solid('Sturz',-1,1,GY0,GY0+T,2.56,H1); solid('Boden',GX0-.12,GX1+.12,GY0-.12,GY1+.12,0,F); solid('Decke',-8.4,5.7,.7,11,H1,S1); solid('Oben',UX0,UX1,UY0,UY1,S1,H2); solid('Dach',-4,6,.9,10.5,H2,6.75)
    solid('Scheibe',-3.8,-3.4,.45,3,0,7.15); solid('SaeuleL',-8.13,-7.97,.97,1.13,0,H1); solid('SaeuleR',5.27,5.43,.97,1.13,0,H1)
    solid('Sofa',-7.4,-6.5,4.55,7.25,F,.8); solid('Tisch',-5.55,-4.75,5.3,6.5,F,.43); solid('Regal',-1.1,.7,10.0,GY1-T,F,2.4); solid('Kueche',GX1-T-.66,GX1-T,4.26,9.7,F,1.0); solid('Insel',1.4,2.44,5.58,8.22,F,1.01); solid('Pflanze',-7.55,-7.05,9.6,10.1,F,1.6)

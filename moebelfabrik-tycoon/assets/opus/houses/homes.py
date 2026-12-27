"""House types. Origin = plot centre, street at -Y (plate 23 x 21 m, front edge y=-10.5).
Each type returns dict(boxes=[(x,y,z,w,d,h)], keep=[(x0,x1,y0,y1)], paths=[...], front=door x)."""
from hkit import *
F0=.3
def steps(k,x,y,w=1.9,d=1.1):
    """Two steps against a wall whose face is at y."""
    k.box('Stone',x,y-d/2,0,w,d,.27,'bn');k.box('Stone',x,y-d-.17,0,w+.3,.34,.15,'bn')
def canopy(k,x,y,z,w,col,d=1.15,wood='Oak'):
    """Small lean-to with brackets."""
    H=w/2
    k.plane(col,(x-H,y-d,z),(x+H,y-d,z),(x+H,y,z+.45),(x-H,y,z+.45),2,.04,False)
    k.poly('White',[(x+H,y-d,z-.12),(x-H,y-d,z-.12),(x-H,y,z+.33),(x+H,y,z+.33)])
    k.poly(wood,[(x-H,y-d,z-.12),(x+H,y-d,z-.12),(x+H,y-d,z),(x-H,y-d,z)])
    for q in(-1,1):
        X=x+q*H;p=[(X,y-d,z-.12),(X,y-d,z+.04),(X,y,z+.49),(X,y,z+.33)]
        k.poly(wood,p[::-1] if q>0 else p)
        k.beam(wood,(X-q*.12,y-d+.2,z-.06),(X-q*.12,y-.02,z-.75),.1);k.box(wood,X-q*.12,y-.05,z-.95,.12,.1,1.15,'n')
def lamp(k,x,y,z=2):
    k.box('Slate',x,y-.07,z,.13,.14,.05,'nb');k.box('Gold',x,y-.08,z-.22,.12,.13,.22,'tn')
def dormer(k,x,yw,D,h,rise,z,wall,roof,w=1.7,ht=1.45,trim='White',wh=1.05):
    """Gabled dormer on the front slope of a ridge-along-x roof; front wall at y=yw."""
    s=rise/(D/2);base=h+s*(yw+D/2);top=z+ht;r=.75
    # The sill stays above the tiles, the upper edge of the window does not move.
    lo=max(base+.22,top-1.15);up=max(0,base+.32-lo)
    with k.at(x,yw,0):
        k.wall(wall,(-w/2,0),(w/2,0),base,top,[lite(0,lo+up,w-.55,wh-up,sill=0)],r,trim=trim)
        L=(top-base)/s
        k.poly(wall,[(-w/2,0,base),(-w/2,0,top),(-w/2,L,top)]);k.poly(wall,[(w/2,0,top),(w/2,0,base),(w/2,L,top)])
        E=(top+r-base)/s+.1
        with k.at(0,E/2,0,90):
            k.gable(roof,E,w,top,r,.22,.28,1,trim,trim,None,ends=(1,0),cap=True,t=.1)
def bench(k,x,y,yaw=0,c='Oak'):
    with k.at(x,y,0,yaw):
        k.box(c,0,0,.4,1.5,.42,.07);k.box(c,0,.22,.62,1.5,.06,.3)
        for q in(-.6,.6):k.box('Slate',q,.03,.05,.08,.4,.36,'tb')

def giebel(k,v,r):
    w,d,h,g=8.8,10.8,5.75,4.1;cy=.7;f=cy-d/2;W,R=v['wall'],v['roof']
    with k.at(0,cy):
        sh=v['acc'] if v['sh'] else None
        P=[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]
        k.wall(W,P[0],P[1],0,h,[win(-2.35,1.2,1.5,1.4,fl=v['fl']),door(0,v['door']),win(2.35,1.2,1.5,1.4,fl=v['fl']),lite(-2.7,4.05,1.15,1.35,sh=sh),glass(0,3.45,1.7,2.05,mull=(.5,)),lite(2.7,4.05,1.15,1.35,sh=sh)],0,F0)
        k.wall(W,P[2],P[3],0,h,[glass(-1.9,.32,2.3,2.2,mull=(.5,)),win(2,1.2,1.5,1.35),lite(-2,4.1),lite(2,4.1)],0,F0)
        for a,b in((1,2),(3,0)):k.wall(W,P[a],P[b],0,h,[lite(-2.4,1.25,1.1,1.35),lite(2.4,4.1),lite(-2.4,4.1)],0,F0)
        for a,b,o in((0,1,[lite(0,h+.85,1.3,1.3)]),(2,3,[lite(0,h+.85,1.2,1.2)])):
            k.wall(v['wood'],P[a],P[b],h,h+.0001,[],g) if 0 else k.wall(v['wood'],P[a],P[b],h,h+.02,o,g-.02,batten=(v['wood'],1.05),sill=v['wood'])
        for y,s in((-d/2,-1),(d/2,1)):k.box('White',0,y+s*.05,h-.12,w,.12,.2,'n' if s<0 else 's')
        with k.at(0,0,0,90):k.gable(R,d,w,h,g,.65,.75)
        # Balcony in front of the door only, the windows beside it and their shutters stay free.
        y=-d/2;k.box(v['wood'],0,y-.65,3.12,2.94,1.3,.18,'n')
        with k.at(0,0):
            k.rail((-1.42,y-1.24),(1.42,y-1.24),3.3,1,v['wood'],.2366)
            for q in(-1,1):
                a,b=((q*1.42,y-1.24),(q*1.42,y));k.rail(*((b,a) if q<0 else (a,b)),3.3,1,v['wood'],.4)
                k.beam(v['wood'],(q*1.3,y-1.05,3.14),(q*1.3,y-.03,2.35),.13)
        steps(k,0,y);lamp(k,.85,y,2.3);k.chimney(1.9,2,h+1.5,h+g+.55)
    return dict(boxes=[(0,cy,0,w,d,h+g*.55)],keep=[(-5.1,5.1,f-1.6,cy+d/2+.2)],doors=[(0,f-1.4)],back=cy+d/2,terr=(-3.2,3.6))

def traufe(k,v,r):
    w,d,h,g=13,9,3.35,4.15;cy=1;W,R=v['wall'],v['roof'];sh=v['acc'] if v['sh'] else None
    with k.at(0,cy):
        k.body(w,d,0,h,W,[win(-4.9,1.2,1.35,1.4,sh=sh),win(-2.3,1.2,1.35,1.4,sh=sh),door(.2,v['door']),win(2.7,1.2,1.35,1.4,sh=sh),win(5.0,1.2,1.35,1.4,sh=sh)],
            back=[glass(-1.2,.32,2.6,2.2,mull=(1/3,2/3)),win(-4.4,1.2),win(3.6,1.2)],
            left=[win(-1.6,1.2),lite(-1.1,4.2,1.1,1.3),lite(1.1,4.2,1.1,1.3)],right=[lite(2.2,1.2),win(0,4.2,1.7,1.35)],gable=g)
        k.gable(R,w,d,h,g,.7,.55)
        for x in(-3.6,.2,4)[::2 if v['n']%2 else 1]:dormer(k,x,-3.35,d,h,g,3.75,v['wall2'],R,wh=.74)
        with k.at(0,0,0,180):dormer(k,0,-3.2,d,h,g,3.85,v['wall2'],R,2.6,wh=.62)
        canopy(k,.2,-d/2,2.75,2.2,R);steps(k,.2,-d/2);lamp(k,-.65,-d/2,2.1)
        k.chimney(-4.4,1.1,h+2.2,h+g+.6)
        with k.at(-3.6,-d/2-.55):bench(k,0,0)
    return dict(boxes=[(0,cy,0,w,d,h+g*.5)],keep=[(-7.1,7.1,cy-5.9,cy+4.8)],doors=[(.2,cy-d/2-1.4)],back=cy+d/2,terr=(-1.2,4.2))

def walm(k,v,r):
    w,d,h=11.6,9.4,6;cy=.9;W,R=v['wall'],v['roof'];sh=v['acc'] if v['sh'] else None
    with k.at(0,cy):
        T=v['trim'];hd=dict(head='White') if not v['sh'] else dict(sh=sh)
        k.body(w,d,0,h,W,[win(-4,1.2,1.4,1.5,**hd),door(0,v['door'],w=1.4,h=2.35),win(4,1.2,1.4,1.5,**hd),lite(-4,4.1,1.25,1.4,**hd),glass(0,3.5,1.5,2.05,mull=(.5,)),lite(4,4.1,1.25,1.4,**hd)],
            back=[glass(-1.8,.32,2.6,2.25,mull=(1/3,2/3)),win(2.8,1.2),lite(-3.2,4.1),lite(0,4.1),lite(3.2,4.1)],
            left=[lite(-2,1.2),lite(-2,4.1),lite(2,4.1)],right=[win(0,1.2,2,1.4),win(0,4.1,2,1.4)],trim=T)
        k.box('White',0,-d/2-.04,3.02,w+.08,.08,.16,'n')
        for q in(-1,1):k.box('White',q*(w/2+.04),0,3.02,.08,d,.16,'w' if q>0 else 'e')
        k.hip(R,w,d,h,3.0,.65)
        y=-d/2;k.box('Stone',0,y-.95,0,3.8,1.9,.27,'bn');k.box('Stone',0,y-2.07,0,2.6,.34,.14,'bn')
        for q in(-1,1):
            k.cyl('White',q*1.55,y-1.6,.27,.16,2.6,8,.13,'');k.box('White',q*1.55,y-1.6,.27,.42,.42,.14,'b')
        k.box('White',0,y-.98,2.87,3.9,1.96,.3,'n')
        k.rail((-1.85,y-1.86),(1.85,y-1.86),3.17,.95,'White',.4)
        k.rail((-1.85,y-.05),(-1.85,y-1.8),3.17,.95,'White',.45);k.rail((1.85,y-1.8),(1.85,y-.05),3.17,.95,'White',.45)
        lamp(k,-1.05,y,2.3);k.chimney(2.6,1,h+1.6,h+3.9)
    return dict(boxes=[(0,cy,0,w,d,h+1.6)],keep=[(-6.6,6.6,cy-d/2-2.3,cy+5.4)],doors=[(0,cy-d/2-2.2)],back=cy+d/2,terr=(-.6,4.6))

def modern(k,v,r):
    cy=1.2;W=v['wall'];wood=v['wood'];w,d,h=12.4,8.6,3.15;T='Slate'
    with k.at(0,cy):
        k.body(w,d,0,h,W,[glass(-3.7,.32,3.6,2.35,mull=(1/3,2/3)),door(.2,v['door'],w=1.3,h=2.35),lite(4.3,1.5,2.4,.9)],
            [win(2,1.4,2,1.1),lite(-2,1.4)],[glass(2.6,.32,4.6,2.45,mull=(.25,.5,.75)),win(-3.4,1.2,2,1.3)],[win(0,1.3,2.4,1.2)],trim=T,sill=T)
        with k.at(.0,0):k.flat('White',w,d,h,'White','Stone',.05,.0) if 0 else None
        # slab with roof terrace on the right, timber box above on the left
        k.box('White',0,-.1,h,w+.5,d+.8,.22)
        uw,ud,ux,uy=8,9.6,-2.1,-.6
        with k.at(ux,uy):
            k.body(uw,ud,h+.22,h+3.1,wood,[glass(-1.6,h+.75,3.6,1.9,mull=(1/3,2/3)),lite(2.5,h+1.2,1.3,1.45)],[glass(1.2,h+.27,2.2,2.2,mull=(.5,)),lite(-2.8,h+1.6,1.4,.9)],
                [win(-1.8,h+1.1,1.9,1.4),win(1.8,h+1.1,1.9,1.4)],[lite(-2.4,h+1.5,1.4,.9),lite(2.2,h+1.5,1.4,.9)],plinth=0,trim=T,sill=T,batten=('Brown' if wood=='Oak' else 'Oak',2.0))
            k.box(wood,0,-ud/2+.45,h+.0,uw,.9,.22,'t') if 0 else None
            k.flat(T,uw,ud,h+3.1,T,'Stone',.2,.12)
        x0=ux+uw/2;k.rail((x0+.1,-d/2-.35),(w/2+.12,-d/2-.35),h+.22,1,T,infill='glass')
        k.rail((w/2+.12,-d/2-.35),(w/2+.12,d/2+.15),h+.22,1,T,infill='glass');k.rail((w/2+.05,d/2+.15),(x0+.1,d/2+.15),h+.22,1,T,infill='glass')
        for x in(3,5.4):
            k.box('Slate',x,2.9,h+.22,.75,.75,.6,'b');k.cyl('Hedge',x,2.9,h+.82,.42,.9,6,.12)
        k.box(T,-5.9,-d/2-.85,0,.16,.16,h,'tb');k.box(T,1.7,-d/2-.85,0,.16,.16,h,'tb')
        steps(k,.2,-d/2,2.2);lamp(k,1.25,-d/2,2.2)
        k.box(wood,2.25,-d/2-.06,.3,.9,.12,h-.32,'nb')
    return dict(boxes=[(0,cy,0,w,d,h+.22),(ux,cy+uy,h,uw,ud,3.3)],keep=[(-6.6,6.6,cy-5.8,cy+4.7)],doors=[(.2,cy-d/2-1.4)],back=cy+d/2,terr=(-5.4,.4))

def lform(k,v,r):
    W,R=v['wall'],v['roof'];w,d,h,g=15,7.6,3.1,2.75;cx,cy=-1.3,2.2;s=g/(d/2);ww=5.4;wx=1.2;f=cy-d/2;L=4.6
    with k.at(cx,cy):
        k.body(w,d,0,h,W,[win(-5.6,1.15,1.7,1.4,fl=v['fl']),win(-3.1,1.15,1.7,1.4,fl=v['fl']),door(-.95,v['door']),lite(6.3,1.2,1.1,1.3)],
            [win(-1.6,1.2),win(1.7,1.2),lite(0,h+.55,1,1)],[glass(3.2,.32,3.6,2.2,mull=(1/3,2/3)),win(-.4,1.2,1.6),win(-4.6,1.2,1.6)],[win(0,1.2,2,1.3),lite(0,h+.55,1,1)],g)
        k.gable(R,w,d,h,g,.6,.5);k.chimney(-4.8,.9,h+1.2,h+g+.7)
    with k.at(wx,f-L/2):
        k.body(ww,L,0,h,v['wall2'],[gate(0,'White' if v['wall2']!='White' else v['acc'],3.5,2.45,ribs=4,lite=1,trim='White')],(),(),[lite(0,1.3,1.3,1.1)],0,skip='br')
        k.wall(v['wall2'],(ww/2,-L/2),(ww/2,L/2),0,h,[lite(0,1.3,1.3,1.1)],0,.3)
        G=s*ww/2;k.wall(v['wood'],(-ww/2,-L/2),(ww/2,-L/2),h,h+.02,[],G-.02,batten=(v['wood'],.8))
        k.box('White',0,-L/2-.05,h-.1,ww,.1,.18,'n')
        E=L+ww/2+.2
        with k.at(0,(E-L)/2,0,90):k.gable(R,E,ww,h,G,.5,.6,4,ends=(1,0),pipes=False)
    x=cx-.95;canopy(k,x,f,2.65,1.9,R,1.1);steps(k,x,f);lamp(k,x-.85,f,2.1)
    y0=f-L
    return dict(boxes=[(cx,cy,0,w,d,h+g*.5),(wx,y0+L/2,0,ww,L,h+1)],keep=[(cx-8.1,cx+8.1,f-.9,cy+4.6),(wx-3.2,wx+3.2,y0-.8,f)],doors=[(x,f-1.4)],
        drive=(-1.65,3.05,-10.45,y0),back=cy+d/2,terr=(-6,-1.4),elbow=1)

def stadt(k,v,r):
    w,d,h,g=7.4,10,8.6,3.9;cx,cy=-1.8,.6;W,R=v['wall'],v['roof'];f=cy-d/2
    with k.at(cx,cy):
        hd=dict(head='White')
        P=[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]
        k.wall(v['wall2'],P[0],P[1],0,3.1,[door(2.2,v['door'],w=1.2,h=2.35),win(-1.2,1.1,2.4,1.5,head='White')],0,F0)
        k.wall(W,P[0],P[1],3.1,h,[lite(2.3,4,1.15,1.5,**hd),lite(2.3,6.7,1.15,1.35,**hd),lite(-1.2,6.75,1.15,1.3),],g)
        k.wall(W,P[2],P[3],0,h,[glass(-1.6,.32,2.2,2.2,mull=(.5,)),lite(1.8,1.2),lite(-1.8,4.1),lite(1.8,4.1),lite(-1.8,6.8),lite(1.8,6.8)],g,F0)
        k.wall(W,P[1],P[2],0,h,[lite(1.8,1.2),lite(-2.6,4.1),lite(1.8,4.1),lite(-.4,6.8)],0,F0)
        k.wall(W,P[3],P[0],0,h,[lite(-2.4,4.1),lite(2,4.1),lite(-2.4,6.8)],0,F0)
        k.box('White',0,-d/2-.07,3.0,w+.14,.14,.2,'n');k.box('White',0,-d/2-.05,h-.15,w,.1,.18,'n')
        with k.at(0,0,0,90):k.gable(R,d,w,h,g,.45,.4,6)
        # bay window with its own hipped cap
        with k.at(-1.2,-d/2-.45):
            k.body(2.7,.9,3.35,6.1,v['wall2'],[win(0,4.05,1.9,1.5)],[lite(0,4.05,.55,1.5,sill=0,mull=())],(),[lite(0,4.05,.55,1.5,sill=0,mull=())],plinth=0,skip='b')
            k.box('White',0,0,3.2,2.8,1,.16,'n')
            a=[(-1.5,-.6),(1.5,-.6),(1.5,.45),(-1.5,.45)];z=6.1
            k.plane(R,(-1.5,-.6,z),(1.5,-.6,z),(1,.45,z+.6),(-1,.45,z+.6),2,.05,False)
            k.poly(R,[(1.5,-.6,z),(1.5,.45,z),(1,.45,z+.6)]);k.poly(R,[(-1.5,.45,z),(-1.5,-.6,z),(-1,.45,z+.6)]);k.poly('White',[(*p,z) for p in a][::-1])
            for q in(-1,1):k.beam('White',(q*1.1,-.35,3.22),(q*1.1,.42,2.7),.14)
        k.wall(W,P[0],P[1],h,h+.001,[]) if 0 else None
        k.cyl('Glass',0,-d/2-.03,h+1.2,.01,.01,3) if 0 else None
        with k.at(0,-d/2):k.box('White',0,-.03,h+1.0,1.0,.06,1.25,'n');k.box('Glass',0,-.05,h+1.08,.84,.04,1.09,'n');k.box('White',0,-.08,h+1.08,.06,.03,1.09,'n')
        steps(k,2.2,-d/2);canopy(k,2.2,-d/2,2.85,1.7,'Slate',.9);lamp(k,1.3,-d/2,2.2);k.chimney(1.8,2.4,h+1.2,h+g+.6)
    return dict(boxes=[(cx,cy,0,w,d,h+g*.5)],keep=[(cx-4.3,cx+4.3,f-1.5,cy+5.2)],doors=[(cx+2.2,f-1.4)],back=cy+d/2,terr=(-4.6,-.6),elbow=1)

def doppel(k,v,r):
    u,d,h,g=7.5,9,5.6,3.4;cy=1;R=v['roof']
    for q,W,D in((-1,v['wall'],v['door']),(1,v['wall2'],v['door2'])):
        with k.at(q*u/2,cy,0,0,q>0):
            k.body(u,d,0,h,W,[win(-1.9,1.15,1.9,1.4),door(1.6,D),lite(-1.9,4.05,1.2,1.35),lite(1.6,4.05,1.2,1.35)],(),
                [glass(-1.4,.32,2.4,2.2,mull=(.5,)),lite(1.6,4.1),lite(-1.6,4.1)],[lite(-1.8,1.2),lite(0,4.1),lite(0,h+.75)],g,skip='r')
            dormer(k,-1.6,-3.0,d,h,g,h+.75,W,R,1.8,1.35,wh=.9)
            canopy(k,1.6,-d/2,2.75,1.8,R);steps(k,1.6,-d/2);lamp(k,.75,-d/2,2.15)
    with k.at(0,cy):
        k.gable(R,2*u,d,h,g,.6,.45)
        s=g/(d/2);Y=d/2+.1
        p=[(-Y,h+.1),(Y,h+.1),(Y,h+.42-.1*s),(0,h+g+.55),(-Y,h+.42-.1*s)]
        with k.at(0,0,0,90):k.extrude('White',p,-.14,.14)
        k.box('Stone',0,-d/2-.05,0,.12,.1,h,'n') if 0 else None
        for q in(-1,1):k.chimney(q*1.3,1.2,h+1.6,h+g+.55)
    with k.at(0,cy):k.box(v['wood'],0,d/2+1.3,.05,.12,2.6,1.9,'bs')
    return dict(boxes=[(0,cy,0,2*u,d,h+g*.5)],keep=[(-8.1,8.1,cy-5.9,cy+4.7),(-.2,.2,cy,cy+7.2)],doors=[(-2.15,cy-d/2-1.4),(2.15,cy-d/2-1.4)],back=cy+d/2,terr=(-4,-.6),terr2=(.6,4))

def reihe(k,v,r):
    u,d,g=5.4,9.4,2.5;R=v['roof'];Ws=[v['wall'],v['wall2'],v['wall3']];doors=[v['door'],v['door2'],v['acc']]
    info=[]
    for i,(yo,h) in enumerate(((.0,5.6),(-1.0,6.0),(.0,5.6))):
        x=(i-1)*u;cy=1.3+yo
        with k.at(x,cy):
            skip='' if i==1 else ('r' if i==0 else 'l')
            sd=[lite(-1.2,3.9)] if i!=1 else []
            k.body(u,d,0,h,Ws[i],[win(-1.05,1.15,1.8,1.4),door(1.45,doors[i],w=1.1),lite(-1.15,3.95,1.15,1.35,fl=v['fl']),lite(1.25,3.95,1.15,1.35)],sd if i==2 else [],[glass(-1,.32,2,2.2,mull=(.5,)),win(0,4,1.9,1.3)],sd if i==0 else [],g,'y')
            with k.at(0,0,0,90):k.gable(R,d,u-.04,h,g,.0,.35,4,gutter=None)
            with k.at(0,-d/2):k.box('White',0,-.03,h+.35,.9,.06,1,'n');k.box('Glass',0,-.05,h+.43,.74,.04,.84,'n')
            k.box('White',0,-d/2-.05,2.95,u,.1,.16,'n')
            k.box('Slate',1.45,-d/2-.55,2.72,1.7,1.1,.1,'n');k.box('Stone',1.45,-d/2-.55,0,1.6,1.1,.27,'bn')
            if i!=1:k.chimney(-1 if i else 1,1.6,h+.8,h+g+.6,w=.6)
        info.append((x+1.45,cy-d/2-1.4))
    return dict(boxes=[(0,1.3,0,3*u,d,6.9),(0,.3,0,u,d,7.3)],keep=[(-8.5,8.5,-6,6.4)],doors=info,back=6,terr=(-6.6,-3.4),terr2=(3.8,7))
HOMES=dict(giebel=giebel,traufe=traufe,walm=walm,modern=modern,lform=lform,stadt=stadt,doppel=doppel,reihe=reihe)

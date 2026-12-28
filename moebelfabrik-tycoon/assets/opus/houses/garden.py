"""Plot dressing. Everything stays inside the 23 x 21 m plate."""
from hkit import *
from homes import bench
PX,PY=11.2,10.2
def shed(k,v,r):
    c=v['wood'];k.body(2.3,1.9,.05,2,c,[door(0,v['acc'],.1,.9,1.7,light=0)],[lite(0,1,.7,.7)],gable=.7,ridge='y',plinth=0,sill=c)
    with k.at(0,0,0,90):k.gable(v['roof'],1.9,2.3,2,.7,.25,.2,2,gutter=None,barge='White',t=.08)
def beds(k,v,r):
    for x in(-.75,.75):
        k.box('Oak',x,0,.05,1.2,1.8,.36,'b')
        k.box('Brown',x,0,.41,1.05,1.65,.02,'b')
        for i in range(3):k.box(('Hedge',v['fl'] or 'Gold','Hedge')[i],x,(i-1)*.52,.42,.8,.3,(.3,.34,.24)[i],'b')
def flowers(k,v,r):
    k.lathe('Hedge',0,0,[(1.0,.05),(.95,.3),(.6,.42)],7)
    for i in range(5):
        a=tau*i/5;c=('Gold','Tile','White')[i%3];k.cyl(c,.62*cos(a),.62*sin(a),.36,.2,.2,4,.12)
    k.cyl('Tile',0,0,.42,.22,.26,6,.1)
def dryer(k,v,r):
    k.box('White',0,0,.05,.08,.08,2.0,'tb')
    for i in range(4):
        a=tau*i/4;k.beam('White',(0,0,1.7),(1.35*cos(a),1.35*sin(a),2.1),.06)
        b=tau*(i+1)/4;p,q=[(1.25*cos(t),1.25*sin(t)) for t in(a,b)];k.beam('White',(*p,2.07),(*q,2.07),.03)
        c=('Sky','White',v['acc'],'Butter')[i]
        s,e=lerp(p,q,.22),lerp(p,q,.72);z0=1.15+.2*(i%2)
        for A,B in((s,e),(e,s)):k.poly(c,[(*A,z0),(*B,z0),(*B,2.05),(*A,2.05)])
def tree(k,v,r):
    k.cyl('Brown',0,0,.0,.13,1.4,6,.1,'');k.lathe('Hedge',0,0,[(.35,1.05),(1.05,1.5),(1.1,2.2),(.55,2.85)],6,'tb')
    pass
def sand(k,v,r):
    for q in(-1,1):k.box('Oak',q*.95,0,.05,.16,2.06,.24,'b');k.box('Oak',0,q*.95,.05,1.74,.16,.24,'bew')
    k.box('Cream',0,0,.05,1.74,1.74,.1,'bnsew');k.box('Tile',.3,.2,.15,.3,.3,.25,'b');k.cyl('Blue',-.35,-.3,.15,.16,.25,6,.2)
def wood(k,v,r):
    k.box('Oak',0,0,.05,2,.7,.95,'b')
    for i in range(5):
        for j in range(2):x,z=-.8+.4*i,.2+.42*j;k.poly('Cream',[(x-.13,-.37,z),(x+.13,-.37,z),(x+.13,-.37,z+.26),(x-.13,-.37,z+.26)])
    k.box(v['roof'],0,-.02,1.1,2.3,1,.1);k.box('Brown',1.06,0,.05,.1,.75,1.05,'bt');k.box('Brown',-1.06,0,.05,.1,.75,1.05,'bt')
def swing(k,v,r):
    for q in(-1,1):
        for s in(-1,1):k.beam(v['acc'],(q*1.2,s*.8,.05),(q*1.2,0,2.1),.1)
    k.beam(v['acc'],(-1.3,0,2.1),(1.3,0,2.1),.11,cap='tb');k.box('Gold',0,0,.6,.7,.3,.06)
    for q in(-1,1):k.box('Slate',q*.3,0,.64,.03,.03,1.42,'tb')
ITEMS=[(shed,2.9,2.4),(beds,2.8,2),(flowers,2.1,2.1),(dryer,2.9,2.9),(tree,2.4,2.4),(sand,2.1,2.1),(wood,2.4,1.1),(swing,2.6,1.8)]
def mailbox(k,x,y,c):
    k.box('Slate',x,y,.05,.09,.09,1.0,'tbn');k.box(c,x,y,1.0,.32,.46,.3);k.poly('White',[(x-.11,y-.25,1.12),(x+.11,y-.25,1.12),(x+.11,y-.25,1.18),(x-.11,y-.25,1.18)])
def fence(k,kind,a,b,v):
    L=hypot(b[0]-a[0],b[1]-a[1])
    with k.at((a[0]+b[0])/2,(a[1]+b[1])/2,.0,degrees(atan2(b[1]-a[1],b[0]-a[0]))):
        if kind=='hedge':
            h=.95;k.rings('Hedge',[[(-L/2+e,-w,z),(L/2-e,-w,z),(L/2-e,w,z),(-L/2+e,w,z)] for e,w,z in((0,.36,.04),(0,.4,h-.2),(.16,.22,h))],'t')
        elif kind=='picket':
            c='White';n=round(L/.6)
            for z in(.3,.68):k.box(c,0,.05,z,L,.05,.09,'bew')
            for i in range(n):
                x=-L/2+(i+.5)*L/n;k.poly(c,[(x-.13,0,.12),(x+.13,0,.12),(x+.13,0,.86),(x,0,.98),(x-.13,0,.86)]);k.poly(c,[(x+.13,.02,.12),(x-.13,.02,.12),(x-.13,.02,.86),(x,.02,.98),(x+.13,.02,.86)])
        else:
            c=v['wood'];n=max(2,round(L/3)+1)
            for i in range(n):k.box(c,-L/2+.07+(L-.14)*i/(n-1),.0,.04,.14,.14,1.05,'b')
            for z in(.32,.6,.88):k.box(c,0,-.09,z,L,.04,.17,'ewb')
def dress(k,s,v,r,shop,n0=0):
    if shop:
        k.box('Lawn',0,0,0,22.4,20.4,.05,'b');x0,x1,y0,y1=s['deck'];k.box('Stone',(x0+x1)/2,(y0+y1)/2,0,x1-x0,y1-y0,.09,'b')
        k.box('Stone',0,-10.02,0,3.3,.84,.075,'bn')
        occ=list(s['keep'])+[(x0,x1,y0,y1)]
        for q in(-1,1):fence(k,'hedge',(q*10.75,-3) if q>0 else(q*10.75,9.7),(q*10.75,9.7) if q>0 else(q*10.75,-3),v)
        items=r.sample([1,2,4,6],1)
    else:
        k.box('Lawn',0,0,0,22.4,20.4,.05,'b')
        occ=list(s['keep'])
        def path(x0,x1,y0,y1,h=.09,c='Stone'):
            k.box(c,(x0+x1)/2,(y0+y1)/2,0,x1-x0,y1-y0,h,'b');occ.append((x0-.1,x1+.1,y0-.1,y1+.1))
        D=s['doors']
        if 'drive' in s:
            path(*s['drive']);x,y=D[0];path(x-.8,s['drive'][0]-.0,y-1.3,y,.085);
        elif s.get('elbow') or len(D)>1:
            y=-8.4 if len(D)<3 else -8.3;xs=[p[0] for p in D]
            path(-1.2,1.2,-10.45,y-.6)
            path(min(xs+[-1.2])-.0-(.8 if min(xs)<-1.2 else 0),max(xs+[1.2])+(.8 if max(xs)>1.2 else 0),y-.6,y+.6,.09)
            for x,b in D:path(x-.75,x+.75,y+.6,b+.45)
        else:
            x,y=D[0];path(x-.9,x+.9,-10.45,y+.45)
        b=s['back']
        for t in('terr','terr2'):
            if s.get(t):
                a,c=s[t];path(a,c,b+.05,min(b+2.9,9.6),.12)
                with k.at((a+c)/2,b+1.65,.12):
                    k.box('Oak',0,0,.68,1.5,.85,.07);k.box('Slate',0,0,0,.9,.1,.68,'tb')
                    for q in(-1,1):k.box('Oak',0,q*.75,.4,1.4,.32,.06);k.box('Slate',0,q*.75,0,.9,.08,.4,'tb')
        g=1.75 if 'drive' not in s else 0
        k0=v['fence'];fx=(-2.2,2.2) if 'drive' not in s else(s['drive'][0]-.4,s['drive'][1]+.4)
        yf=-9.75
        fence(k,k0,(-10.9,yf),(fx[0],yf),v);fence(k,k0,(fx[1],yf),(10.9,yf),v)
        side='hedge'
        fence(k,side,(10.75,yf+.5),(10.75,9.7),v);fence(k,side,(-10.75,9.7),(-10.75,yf+.5),v)
        if v['n']%2:fence(k,side,(10.2,9.75),(-10.2,9.75),v)
        occ+=[(-11.5,11.5,-11,yf+.45),(-11.5,-10.3,-11,11),(10.3,11.5,-11,11),(-11,11,9.35,11)]
        mailbox(k,fx[1]+.55 if 'drive' not in s else fx[0]-.5,yf+.75,v['acc'])
        occ.append((fx[1]+.2,fx[1]+.9,yf,yf+1.2) if 'drive' not in s else(fx[0]-.9,fx[0]-.1,yf,yf+1.2))
        items=r.sample(range(len(ITEMS)),4)
    placed=0;mx=2 if sum(len(f)-2 for fs in k.faces.values() for f in fs)-n0<1190 else 1
    for i in items:
        fn,w,d=ITEMS[i]
        if placed==mx:break
        for _ in range(90):
            yaw=r.choice([0,90,180,270]) if fn is not shed else 0
            W,D_=(w,d) if yaw%180==0 else(d,w)
            x=r.uniform(-10.2+W/2,10.2-W/2);y=r.uniform(-9.2+D_/2,9.3-D_/2) if fn in(flowers,tree) else r.uniform(-4+D_/2,9.3-D_/2)
            R=(x-W/2-.15,x+W/2+.15,y-D_/2-.15,y+D_/2+.15)
            if all(R[1]<=o[0] or R[0]>=o[1] or R[3]<=o[2] or R[2]>=o[3] for o in occ):
                # A shed close behind the house opens towards the garden.
                if fn is shed and 0<y-.95-s['back']<1.2:yaw=180
                with k.at(x,y,0,yaw):fn(k,v,r)
                occ.append(R);placed+=1
                if fn is shed:s['boxes'].append((x,y,0,2.3,1.9,2.4))
                break
    return placed

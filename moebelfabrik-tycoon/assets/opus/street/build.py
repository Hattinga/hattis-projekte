"""OP_Street und OP_Cars bauen, exportieren, Manifest schreiben. Vorher einmal extract.py."""
import sys,random,hashlib; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from cars import *
import props as P
bpy.ops.wm.read_factory_settings(use_empty=True)
rng=random.Random(91); OUT=Path.home()/'RobloxUploads'; col_=[]; log={}; placed=[]
def count(k,n=1): log[k]=log.get(k,0)+n
def coll(name,c,size,yaw=0):
    q=st['m']@V(c); y=st['m'].to_euler().z+yaw
    col_.append(dict(name=f'{name}_{len(col_):03}',center=[round(x,3) for x in q],size=[round(x,3) for x in size],yaw=round(degrees(y),2)))
def spread(c,w,d,yaw):
    h=[H(p) for p in rect(c,w,d,yaw)+[tuple(c)]]; return min(h),max(h),sum(h)/len(h)
def put_at(kind,c,w,d,yaw,fn,tall=0,slack=.3,**kw):
    r=why(c,w,d,yaw,**kw)
    if r: return r
    lo,hi,m=spread(c,w,d,yaw)
    if hi-lo>slack: return 'Hang'
    cell(c); book(kind,c,w,d,yaw)
    with at_((c[0],c[1],m+(.045 if kw.get('allow')==('Meadow',) else 0)),yaw): fn()
    placed.append((kind,[float(x) for x in c],w,d,yaw)); count(kind)
def facing(n): return atan2(n[1],n[0])-pi/2      # +Y zeigt nach n
def seek(kind,i,s,sides,offs,w,d,fn,turn=None,ds=(0,1,-1,2,-2,3,-3,4,-4,5,-5,6,-6,7,-7,8,-8),**kw):
    "neben der Strasse suchen, Vorderseite zur Fahrbahn"
    for q in ds:
        if not 4<s+q<L[i]-3: continue
        p,t=at(i,s+q)
        for sd in sides:
            n=right(t)*sd
            for o in offs:
                c=p+n*(HALF[i]+o); y=facing(n) if turn is None else turn(t,n)
                if not put_at(kind,c,w,d,y,fn,**kw): return s+q,sd,c,y
    return None
# ---- Laternen
for x,y,z,a in lamps:
    cell((x,y))
    with at_((x,y,H((x,y))),a): P.lamp(); coll('Laterne',(0,0,3.3),(.3,.3,7.1))
    count('Laterne')
# ---- Bodenmarkierungen
gm=[('Mittelstrich',m.mean(0),2.95,.16,yaw_of(m[1]-m[0])) for m in marks]
def free(c,w,d,yaw,gap=.25):
    pts=samples(c,w,d,yaw,.25)
    return all(hypot(*(np.asarray(c)-c2))>(hypot(w,d)+hypot(w2,d2))/2+gap or (rd(pts,c2,w2,d2,y2).min()>gap and rd(samples(c2,w2,d2,y2,.25),c,w,d,yaw).min()>gap) for k,c2,w2,d2,y2 in gm)
LIFT=.012
def width(i,s):
    p,t=at(i,s); n=right(t); r=[]
    for sd in(1,-1):
        o=2.0
        while hit(p+n*sd*o)[1]=='Asphalt' and o<9: o+=.1
        r.append(o)
    return r
zebras=[]
def zebra(i,s0,signs=True):
    for q in sorted(np.arange(-24,24.1,.5),key=abs):
        s=s0+q
        if not 12<s<L[i]-12: continue
        p,t=at(i,s); W=2*HALF[i]
        if any(abs(sum(width(i,s+e))-W)>.35 for e in(-3.2,-1.5,0,1.5,3.2)): continue
        if min(rdist(p,j) for j in range(14) if j!=i)<13 or not free(p,3.0,W-.3,yaw_of(t),.3): continue
        if rd(safe,p,3,W,yaw_of(t)).min()<0: continue
        n=right(t); y=yaw_of(t); k=int((W-.5)//.95); cell(p)
        try:
            for a in range(k): drape('Mark','Paint',rect(p+n*((a-(k-1)/2)*.95),2.8,.5,y),LIFT)
        except ValueError: continue
        gm.append(('Zebra',p,3.0,W,y)); zebras.append((i,s)); count('Zebrastreifen')
        if signs:
            for sd in(1,-1):
                d=t*sd; seek('Schild Zebra',i,s-sd*2.6,(sd,),(1.3,1.5,1.7,2.0),.8,.16,lambda:(P.sign('Zebra'),coll('Schild',(0,0,1.25),(.14,.14,2.9))),turn=lambda t_,n_:facing(d),ds=(0,-sd*.5,sd*.4,-sd,-sd*1.5,-sd*2))
        return s
    print('! kein Zebrastreifen',i,s0)
near=lambda i,p:min(np.arange(0,L[i],1.0),key=lambda s:hypot(*(at(i,s)[0]-p)))
for i,p in [(0,(-22,-17)),(0,(28,-6)),(6,(-31,8)),(0,(100,16)),(0,(-120,-19)),(0,(225,24)),(1,(-170,32)),(1,(-20,141)),(1,(130,58)),(2,(-45,-61)),(2,(150,-131)),(2,(-205,-140)),(8,(38,75)),(10,(286,-20))]:
    zebra(i,near(i,np.array(p)))
# Einmuendungen: Ende der Nebenstrasse auf einer anderen Strasse
ends=[]
for i in range(1,14):
    for e in(0,1):
        p=roads[i][-e]; ms=[j for j in range(14) if j!=i and rdist(p,j)<.2]
        if ms: ends.append((i,e,ms[0],p))
kinds={}
for n,(i,e,j,p) in enumerate(ends):
    stop=(j in(0,2) and i not in(4,5,3)) ; kind='Stop' if stop else 'Yield'
    for back in np.arange(8.2,30,.4):
        s=back if e==0 else L[i]-back; c,t=at(i,s); d=t if e else -t; r=right(d); w=HALF[i]-.35
        if min(rdist(c,j) for _ in [0])<7.6: continue
        cc=c+r*(.15+w/2)
        if width(i,s)[0 if e else 1]>HALF[i]+1.3 or not free(cc,.7,w,yaw_of(d)): continue
        try:
            cell(cc)
            if stop: drape('Mark','Paint',rect(cc,.4,w,yaw_of(d)),LIFT)
            else:
                k=5
                for a in range(k):
                    b=c+r*(.15+w*(a+.5)/k); drape('Mark','Paint',[b-r*.2+d*.28,b+r*.2+d*.28,b-d*.28],LIFT)
        except ValueError: continue
        gm.append(('Haltelinie',cc,.7,w,yaw_of(d))); count('Haltelinie' if stop else 'Wartelinie'); break
    else: print('! keine Linie',i,e,back)
    sd=1 if e else -1
    r=seek('Schild '+kind,i,s-sd*.6,(sd,),(1.3,1.6,1.9,2.3),.9,.16,lambda:(P.sign(kind),coll('Schild',(0,0,1.25),(.14,.14,2.9))),turn=lambda t_,n_:facing(d),ds=[-sd*k*.5 for k in range(0,24)]+[sd*.5,sd,sd*1.5])
    if not r: print('! kein Schild',kind,i,e)
    # Strassennamen: gegenueberliegende Ecke
    dj=at(j,near(j,p))[1]; a0=yaw_of(d)
    for b2 in np.arange(6.5,13,.5):
        s2=b2 if e==0 else L[i]-b2; c2,_=at(i,s2); hitn=False
        for o in(1.3,1.6,1.9,2.4,3,3.6,4.3):
            q=c2-r_*(HALF[i]+o) if (r_:=right(d)) is not None else 0
            arm=lambda v:min(dist('Asphalt',q+v*e_) for e_ in(.6,1.2))
            a1,a2=max((d,-d),key=arm),max((dj,-dj),key=arm)
            if min(arm(a1),arm(a2))<1.05: continue
            if not put_at('Strassenname',q,.5,.5,a0,lambda:(P.nameplate(yaw_of(a1)-a0,yaw_of(a2)-a0),coll('Schild',(0,0,1.25),(.14,.14,2.8)))): hitn=True; break
        if hitn: break
    # Vorfahrt auf der Hauptstrasse
    if n%2==0 or j==0:
        sj=near(j,p)
        for sg in(1,-1):
            d2=at(j,sj)[1]*sg
            seek('Schild Vorfahrt',j,sj-sg*20,(sg,),(1.3,1.6,1.9,2.3),.95,.16,lambda:(P.sign('Priority'),coll('Schild',(0,0,1.25),(.14,.14,2.9))),turn=lambda t_,n_:facing(t_*sg),ds=[-sg*k for k in range(0,12)],gap=2.5)
# Sackgassen
for i,s,sg in [(10,16,1),(11,16,1),(12,18,1),(13,16,1),(2,46,-1),(2,L[2]-70,1),(0,L[0]-52,1)]:
    if not seek('Schild Sackgasse',i,s,(sg,),(1.3,1.6,1.9,2.4),.8,.16,lambda:(P.sign('DeadEnd'),coll('Schild',(0,0,1.25),(.14,.14,2.9))),turn=lambda t_,n_:facing(t_*sg),ds=[sg*k*.7 for k in range(0,24)]): print('! Sackgasse',i)
# Kurvenpfeile aussen an engen Kurven
curves=[]
for i in range(14):
    for s in np.arange(16,L[i]-16,2):
        a,b=at(i,s-9)[1],at(i,s+9)[1]; k=degrees(atan2(a[0]*b[1]-a[1]*b[0],a@b))
        if abs(k)>27: curves.append((abs(k),i,s,k))
done=[]
for _,i,s,k in sorted(curves,reverse=True):
    if any(j==i and abs(s-t)<34 for j,t in done): continue
    done.append((i,s)); lf=k>0
    for sg in(1,-1):
        p0,d0=at(i,s-sg*11); out=1 if lf else -1; tr=(-1 if lf else 1)*sg
        def fn(): P.sign_curve(tr); coll('Schild',(0,0,.7),(1.5,.14,1.4))
        seek('Schild Kurve',i,s+sg*3.5,(out,),(2.4,2.9,3.4,4),1.55,.16,fn,turn=lambda t_,n_:facing(t_*sg*.55+n_*.83),ds=(0,sg,2*sg,3*sg,4*sg,-sg,5*sg,6*sg,7*sg),gap=1.6)
    if len(done)>=11: break
# ---- Dorfplatz westlich der Kirche
def paving(c,w,d,yaw,lift=.045,edge=True):
    b=.16; cell(c); drape('Set','Sett',rect(c,w-2*b,d-2*b,yaw),lift,layers=('Meadow',))
    ca,sa=cos(yaw),sin(yaw); T=lambda u,v:(c[0]+ca*u-sa*v,c[1]+sa*u+ca*v)
    for u,v,a,e in[(0,-(d-b)/2,w,b),(0,(d-b)/2,w,b),(-(w-b)/2,0,b,d-2*b),((w-b)/2,0,b,d-2*b)]: drape('Set','Stone',rect(T(u,v),a,e,yaw),lift+.03,.2,layers=('Meadow',))
    return T
def slope(c,w,d,yaw):
    r=[H(p) for p in rect(c,w,d,yaw)]; return max(abs(r[0]-r[1])/w,abs(r[1]-r[2])/d,abs(r[2]-r[3])/w,abs(r[3]-r[0])/d),abs(r[0]-r[1]+r[2]-r[3])
best=None
for s in np.arange(12,30,.5):
    for size in((14,13),(13,12),(12,11.5),(11,11)):
        p,t=at(6,s); n=-right(t); y=facing(n)
        for o in(2.02,2.15,2.3,2.5):
            c=p+n*(3.15+o+size[1]/2)
            if not why(c,*size,y,allow=('Meadow',),walk=.05,crown=.12,road=1.9):
                if best is None or size[0]*size[1]>best[1][0]*best[1][1]: best=(c,size,y,n,t)
                break
if best is None: raise SystemExit('kein Platz')
c,(w,d),y,n,t=best; print('Dorfplatz',c.round(1),w,d,'Neigung',slope(c,w,d,y),'Fahrbahnabstand',min(dist('Asphalt',p) for p in samples(c,w,d,y)))
T=paving(c,w,d,y); SQ=('Meadow',); placed.append(('Dorfplatz',[float(q) for q in c],w,d,y)); count('Dorfplatz')
drape('Set','SettDark',[(c[0]+3.5*cos(tau*k/20),c[1]+3.5*sin(tau*k/20)) for k in range(20)],.06,layers=SQ)
sq=lambda kind,u,v,a,b,yy,fn,**k:(lambda r:r and print('! Platz',kind,u,v,r))(put_at(kind,np.array(T(u,v)),a,b,yy,fn,allow=SQ,road=1.9,**{**dict(gap=.25,crown=.1),**k}))
sq('Brunnen',0,0,3.9,3.9,y,lambda:(P.fountain(),coll('Brunnen',(0,0,.3),(3.8,3.8,.8)),coll('Brunnensaeule',(0,0,1.3),(.9,.9,2.4))),slack=.6)
B2=lambda:(P.bench(),coll('Bank',(0,.05,.4),(1.7,.6,.95)))
for u,v,a in[(0,d/2-.95,0),(-w/2+1.0,1.6,pi/2),(w/2-1.0,1.6,-pi/2),(-w/2+1.0,-1.8,pi/2)]: sq('Bank',u,v,1.75,.65,y+a,B2)
PL=lambda c_:lambda:(P.planter(c_),coll('Kuebel',(0,0,.35),(1.0,1.0,.9)))
for k,(u,v) in enumerate([(-w/2+.95,-d/2+.95),(w/2-.95,-d/2+.95),(-w/2+.95,d/2-.95),(w/2-.95,d/2-.95)]): sq('Blumenkuebel',u,v,1.1,1.1,y,PL(('Red','Yellow')[k%2]))
sq('Muelleimer',2.2,d/2-.95,.56,.56,y,lambda:(P.bin_(),coll('Eimer',(0,0,.45),(.5,.5,1.1))))
sq('Plakatsaeule',w/2-1.35,-2.6,1.55,1.55,y,lambda:(P.pillar(),coll('Plakatsaeule',(0,0,1.45),(1.3,1.3,3.1))))
for k in range(5): sq('Poller',(k-2)*1.75,-d/2+.45,.22,.22,y,lambda:(P.bollard(),coll('Poller',(0,0,.35),(.2,.2,1.05))))
def rack(b=True):
    for x in(-.75,0,.75): P.hoop(x)
    if b: P.bike(-.6,'Red'); P.bike(.15,'Blue')
    coll('Fahrradstaender',(0,0,.4),(1.9,1.6 if b else .8,.95))
sq('Fahrradstaender',-2.8,d/2-1.15,2.0,1.6,y,rack)
# ---- Bushaltestellen
def stopfn(): P.shelter(); coll('Haltestelle_Rueckwand',(0,.63,1.25),(4.0,.14,2.6)); coll('Haltestelle_Dach',(0,0,2.56),(4.1,1.8,.2)); [coll('Haltestelle_Seite',(x,.05,1.25),(.1,1.1,2.6)) for x in(-1.88,1.88)]; coll('Haltestelle_Bank',(-.35,.28,.3),(2.3,.42,.55))
stops=[]
for i,p in [(0,(-12,-16)),(0,(112,16)),(2,(-30,-60)),(1,(-60,132)),(1,(150,57)),(2,(140,-124))]:
    if len(stops)>=3: break
    s0=near(i,np.array(p)); ok=None
    for q in sorted(range(-30,31),key=abs):
        s=s0+q; pp,t=at(i,s)
        for sd in(1,-1):
            n=right(t)*sd; yy=facing(n)
            for o in(2.05,2.2,2.4):
                cc=pp+n*(HALF[i]+o+1.15)
                if min(rdist(pp,j) for j in range(14) if j!=i)<14: continue
                if why(cc,5.6,2.3,yy,allow=('Meadow',),walk=.05) or slope(cc,5.6,2.3,yy)[0]>.075: continue
                ok=(cc,yy,s,sd,t); break
            if ok: break
        if ok: break
    if not ok: print('! keine Haltestelle',i,p); continue
    cc,yy,s,sd,t=ok; T2=paving(cc,5.6,2.3,yy); stops.append((i,s,sd,cc,yy)); placed.append(('Parktasche Halt',[float(x) for x in cc],5.6,2.3,yy))
    put_at('Haltestelle',np.array(T2(.45,.22)),4.2,1.75,yy,stopfn,allow=SQ,slack=.42) and print('! Halt')
    r=put_at('Schild Bus',np.array(T2(-2.35,-.75)),.8,.16,facing(t*(1 if sd>0 else -1)),lambda:(P.sign('Bus'),coll('Schild',(0,0,1.25),(.14,.14,2.9))),allow=SQ,gap=.12)
    r and print('! Busschild',r)
    r=put_at('Muelleimer',np.array(T2(-2.35,.65)),.5,.5,yy,lambda:(P.bin_(),coll('Eimer',(0,0,.45),(.5,.5,1.1))),allow=SQ,gap=.1); r and print('! Eimer',r)
    book('Halt',cc,5.6,2.3,yy)
# ---- Autos
PAINT=['Red','Teal','Cream','Yellow','Blue','White']; TYPES=['Hatch','Wagon','Hatch','Van','Wagon','Pickup']; ncar=0
def carat(c,yaw,lift,layer,dry=False,k=0):
    global ncar
    name=TYPES[(ncar+k)%6]; paint=PAINT[(ncar*5+ncar//6)%6]
    if name=='Van' and paint in('Red','Teal'): paint='White'
    s=SPEC[name]; hx=s['W']/2-.12; ca,sa=cos(yaw),sin(yaw); pts=[]
    for a in s['ax']:
        for b in(-hx,hx): x_,y_=c[0]+ca*b-sa*a,c[1]+sa*b+ca*a; pts.append(V((x_,y_,H((x_,y_))+lift)))
    X=((pts[1]-pts[0])+(pts[3]-pts[2])).normalized(); Y=((pts[2]-pts[0])+(pts[3]-pts[1])).normalized(); Z=X.cross(Y).normalized(); Y=Z.cross(X)
    o=sum(pts,V())/4; am=sum(s['ax'])/2; o=o-Y*am
    res=max(abs((p-o).dot(Z)) for p in pts)
    if res>(.024 if dry else .03): return 'uneben %.3f'%res
    if dry: return
    cell(c); R=M((X,Y,Z)).transposed().to_4x4(); X0=st['m']; st['m']=M.Translation(o+Z*.004)@R
    car(name,paint); h=dict(Hatch=1.48,Wagon=1.55,Van=2.38,Pickup=1.75)[name]; coll('Auto_'+name,(0,0,h/2),(s['W'],s['L']+.1,h)); st['m']=X0
    placed.append(('Auto '+name,[float(c[0]),float(c[1])],s['W'],s['L'],yaw)); count('Auto '+name); count('Farbe '+paint); ncar+=1
# Werkstore: Stellplaetze auf der Platte neben der Zufahrt
fac=[(x,yy,radians(a)) for k,x,yy,a in net['sites'] if k=='factory']
for fi,(fx,fy,a) in enumerate(fac):
    T3=lambda u,v:np.array((fx+cos(a)*u-sin(a)*v,fy+sin(a)*u+cos(a)*v)); us=[15.2,18.0,20.8,23.6,26.4] if fi%2 else [15.2,18.0,20.8]
    row=[u for u in us if not why(T3(u,-19.6),2.7,5.5,a,allow=('Paving',),gap=0,ignore=('Stellplatz',))]
    pick=set(rng.sample(row,min(len(row),3 if fi%2 else 2)))
    for u in row:
        cc=T3(u,-19.6); cell(cc)
        for e in([-1.4,1.4] if u==row[0] else [1.4]): drape('Mark','Paint',rect(T3(u+e,-19.6),.1,5.2,a),LIFT,layers=('Paving',))
        if u in pick:
            r=carat(cc+T3(0,.05)-T3(0,0),a+(pi if rng.random()<.6 else 0),0,'Paving'); r and print('! Werk',fi,r)
        book('Stellplatz',cc,2.8,5.5,a)
# Parktaschen am Strassenrand
def pocket(i,s,sd,n):
    w,d=n*5.75+.5,2.6; p,t=at(i,s); nn=right(t)*sd; yy=facing(nn)
    if min(rdist(p,j) for j in range(14) if j!=i)<15: return 'Kreuzung'
    r='?'
    for o in(2.02,2.12,2.25,2.4,2.6):
        cc=p+nn*(HALF[i]+o+d/2); r=why(cc,w,d,yy,allow=('Meadow',),walk=.05,road=1.9,crown=.27)
        if not r: break
    if r: return r
    m,tw=slope(cc,w,d,yy)
    if m>.1 or tw>.16: return 'Hang'
    if any(kk=='Tasche' and hypot(*(cc-c2))<26 for kk,c2,*_ in used): return 'dicht'
    for k in range(n):
        q=cc+nn*0+np.array((cos(yy),sin(yy)))*((k-(n-1)/2)*5.75)
        if any(carat(q,yy+pi/2+e,.045,'Meadow',True,k) for e in(0,pi)): return 'uneben'
    T4=paving(cc,w,d,yy); u0=-(n-1)/2*5.75; k0=0
    for k in range(n):
        q=np.array(T4(u0+k*5.75,0)); r=carat(q,yy-pi/2+(pi if rng.random()<.12 else 0),.045,'Meadow')
        if r: print('! Tasche',i,round(s),r)
        else: k0+=1
        if k: drape('Mark','Paint',rect(T4(u0+k*5.75-2.875,0),.1,2.2,yy),.045+LIFT,layers=SQ)
    book('Tasche',cc,w,d,yy); placed.append(('Parktasche',[float(x) for x in cc],w,d,yy)); count('Parktasche')
order=[(6,1),(0,1),(0,-1),(1,-1),(1,1),(2,1),(2,-1),(8,1),(9,1),(10,1),(11,1),(13,1),(7,1),(8,-1),(9,-1),(6,-1),(12,1)]
reasons={}; TARGET=28
for rnd_ in range(4):
    for i,sd in order:
        if ncar>=TARGET: break
        S=list(np.arange(14,L[i]-12,1.5)); rng.shuffle(S); ctr=np.array((-10,0)); S.sort(key=lambda s:hypot(*(at(i,s)[0]-ctr))>150 if rnd_<1 else 0)
        for s in S:
            r=pocket(i,s,sd,2 if rnd_%2==0 and TARGET-ncar>1 else 1); reasons[r]=reasons.get(r,0)+1
            if r is None: break
print('Autos',ncar,'Suchgruende',reasons)
# ---- Kleinteile
def scatter(kind,n,w,d,fn,offs,rs=range(14),step=None,**kw):
    k=0; tries=0
    while k<n and tries<400:
        tries+=1; i=rng.choices(list(rs),[L[j] for j in rs])[0]; s=rng.uniform(12,L[i]-12); cc=at(i,s)[0]
        if any(q[0]==kind and hypot(q[1][0]-cc[0],q[1][1]-cc[1])<(step or 30) for q in placed): continue
        if seek(kind,i,s,rng.sample((1,-1),2),offs,w,d,fn,ds=(0,2,-2),**kw): k+=1
    if k<n: print('!',kind,k,'statt',n)
W1=(1.35,1.5,1.7)
def benchbin(): P.bench(); coll('Bank',(0,.05,.4),(1.7,.6,.95))
def b2():
    benchbin()
    with at_((1.35,0,0)): P.bin_(); coll('Eimer',(0,0,.45),(.5,.5,1.1))
scatter('Bank mit Eimer',14,3.3,.75,lambda:(st.__setitem__('m',st['m']@M.Translation((-.45,0,0))),b2()),(2.4,2.6),step=34,slack=.36)
scatter('Hydrant',14,.42,.42,lambda:(P.hydrant(),coll('Hydrant',(0,0,.35),(.35,.35,.95))),(1.4,1.6),step=55)
scatter('Briefkasten',7,.55,.45,lambda:(P.mailbox(),coll('Briefkasten',(0,0,.6),(.5,.4,1.4))),(1.55,1.7),step=80)
scatter('Stromkasten',9,1.2,.55,lambda:(P.powerbox(),coll('Stromkasten',(0,0,.55),(1.1,.45,1.3))),(2.3,2.5),step=70)
scatter('Muelleimer',8,.56,.56,lambda:(P.bin_(),coll('Eimer',(0,0,.45),(.5,.5,1.1))),(1.5,1.65),step=50)
scatter('Fahrradstaender',3,2.0,1.7,rack,(2.95,3.1),rs=(0,1,2,8),step=90,slack=.36)
FB=lambda:(P.flowerbox(rng.choice(['Red','Yellow','White'])),coll('Kuebel',(0,0,.3),(1.8,.6,.8)))
for i,x0 in [(0,-18),(0,-2),(0,6),(0,22),(0,33),(6,-30),(6,-32),(0,-62),(0,-90),(7,16)]:
    s0=near(i,np.array((x0,-12 if i!=6 else (-6 if x0==-30 else 22))))
    seek('Blumenkasten',i,s0,(1,-1),(2.4,2.6),1.85,.65,FB)
scatter('Blumenkuebel',10,1.1,1.1,lambda:PL(rng.choice(['Red','Yellow']))(),(2.65,2.9),rs=(0,6,8),step=22)
scatter('Plakatsaeule',1,1.55,1.55,lambda:(P.pillar(),coll('Plakatsaeule',(0,0,1.45),(1.3,1.3,3.1))),(2.95,3.2),rs=(1,),step=60)
for i,s in zebras[:3]:
    for sd in(1,-1):
        for e in(-2.0,2.0): seek('Poller',i,s+e,(sd,),(1.2,1.35),.22,.22,lambda:(P.bollard(),coll('Poller',(0,0,.35),(.2,.2,1.05))),ds=(0,.4,-.4))
# ---- Deckel, Gullys, Flicken
def decal(kind,i,s,o,w,d,polys,turn=0):
    p,t=at(i,s); cc=p+right(t)*o; y=yaw_of(t)+turn
    if not free(cc,w,d,y) or min(dist('Asphalt',q) for q in rect(cc,w,d,y))>0: return False
    if abs(sum(width(i,s))-2*HALF[i])>.4 and kind=='Gully': return False
    snap={k:(len(v[0]),len(v[1])) for k,v in bat.items()}; cell(cc); ca,sa=cos(y),sin(y)
    try:
        for c_,pl in polys: drape('Mark',c_,[(cc[0]+ca*u-sa*v,cc[1]+sa*u+ca*v) for u,v in pl],LIFT)
    except ValueError:
        for k,v in bat.items():
            a,b=snap.get(k,(0,0)); del v[0][a:],v[1][b:]
        return False
    gm.append((kind,cc,w,d,y)); count(kind); return True
R8=lambda r,k=10:[(r*cos(tau*i/k),r*sin(tau*i/k)) for i in range(k)]
ring=lambda a,b,k=10:[[R8(a,k)[i],R8(b,k)[i],R8(b,k)[(i+1)%k],R8(a,k)[(i+1)%k]] for i in range(k)]
cover=[('Dark',R8(.27))]+[('Patch',q) for q in ring(.27,.36)]
bx=lambda u,v,a,b:[(u-a/2,v-b/2),(u+a/2,v-b/2),(u+a/2,v+b/2),(u-a/2,v+b/2)]
grate=[('Dark',bx(0,0,.62,.36))]
for i in range(14):
    for s in np.arange(22,L[i]-10,46):
        for q in(0,3,-3,6,-6):
            if decal('Kanaldeckel',i,s+q,rng.choice((-1.5,1.5,1.3)),.74,.74,cover): break
    for k,s in enumerate(np.arange(15,L[i]-10,30)):
        for q in(0,2,-2,5,-5,8):
            if decal('Gully',i,s+q,(HALF[i]-.3)*(1 if k%2 else -1),.62,.36,grate): break
n=0
for _ in range(300):
    if n>=30: break
    i=rng.choices(range(14),L)[0]; a,b=rng.uniform(1.4,3.6),rng.uniform(.9,1.7); c_=.18
    pl=[(-a/2+c_,-b/2),(a/2-.05,-b/2),(a/2,b/2-c_),(a/2-c_*1.6,b/2),(-a/2,b/2-.06),(-a/2,-b/2+c_)]
    n+=decal('Flicken',i,rng.uniform(12,L[i]-12),rng.choice((-1,1))*rng.uniform(1.4,HALF[i]-1.2),a,b,[('Patch',pl)],rng.uniform(-.12,.12))
# ---- Ausgabe
(root/'work'/'placed.json').write_text(json.dumps(dict(counts=log,oldLampTriangles=int(G['oldtris'].sum()),placed=placed,gm=[(k,[float(c[0]),float(c[1])],float(w),float(d),float(y)) for k,c,w,d,y in gm],stops=[(int(i),float(s),sd,[float(x) for x in c],float(y)) for i,s,sd,c,y in stops],square=[float(x) for x in best[0]]),indent=0))
col,ob=finish('OP_Street','OPS')
tri=sum(o['triangles'] for o in ob.values()); print('OP_Street Meshes',len(ob),'Dreiecke',tri,'max',max(o['triangles'] for o in ob.values())); print(log); print('Kollision',len(col_))
bygroup={}
for k,o in ob.items(): bygroup[k.split('_')[3]]=bygroup.get(k.split('_')[3],0)+o['triangles']
print(bygroup)
import collections as C_; print(C_.Counter(k.split('_')[3]+k.split('_')[4] for k in ob)); print(sorted((ce,g_) for ce,g_ in __import__('collections').Counter(k.split('_')[1]+'_'+k.split('_')[2] for k in ob).items()))
assert tri<=75000 and len(ob)<=260
def export(coll_,name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in coll_.objects: o.select_set(True)
    f=OUT/(name+'.glb'); bpy.ops.export_scene.gltf(filepath=str(f),use_selection=True,export_format='GLB',export_apply=True,export_animations=False,export_cameras=False,export_lights=False,export_yup=True); return hashlib.sha256(f.read_bytes()).hexdigest()
old=[str(x) for x in G['oldnames']]
sha=export(col,'OP_Street')
(root/'manifest.json').write_text(json.dumps(dict(asset='OP_Street',sha256=sha,frame='world',objects=ob,collision=col_,replaces=old),indent=1))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'OP_Street.blend'),compress=True)
# ---- Fahrzeugvorlagen
bpy.ops.wm.read_factory_settings(use_empty=True); mats.clear(); st['cell']=''; st['m']=M.Identity(4); cc=[]
for n_,p_ in(('Hatch','Red'),('Wagon','Teal'),('Van','White')):
    car(n_,p_,n_+'_Body',wheels=n_); s=SPEC[n_]; h=dict(Hatch=1.48,Wagon=1.55,Van=2.38)[n_]
    cc.append(dict(name=n_,center=[0,0,round(h/2+.08,3)],size=[s['W'],s['L']+.1,h-.16],yaw=0))
col,ob=finish('OP_Cars'); 
for n_ in('Hatch','Wagon','Van'): print(n_,sum(o['triangles'] for k,o in ob.items() if k.startswith(n_)),sum(k.startswith(n_) for k in ob))
sha=export(col,'OP_Cars')
(root/'manifest-cars.json').write_text(json.dumps(dict(asset='OP_Cars',sha256=sha,frame='local',objects=ob,collision=cc,replaces=[]),indent=1))
bpy.ops.wm.save_as_mainfile(filepath=str(root/'OP_Cars.blend'),compress=True)

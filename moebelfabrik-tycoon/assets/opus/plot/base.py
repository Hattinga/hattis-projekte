# Executed by build.py: OP_PlotBase, the empty site. Same emitters and colours.
lib.parts.clear()
T1,T2,T3,GR,GT='BBA887','CDBF9F','A58E6B','8BAC56','5F8A3C'
Z=.010
trk=[(24,-28),(23.4,-24.5),(19,-21.5),(9,-19.6),(-2,-18.6),(-9,-17.6),(-12,-15),(-12,-10)]
def dseg(x,y,a,b):
    vx,vy=b[0]-a[0],b[1]-a[1]; t=max(0,min(1,((x-a[0])*vx+(y-a[1])*vy)/(vx*vx+vy*vy))); return hypot(x-a[0]-t*vx,y-a[1]-t*vy)
def near(x,y): return min(dseg(x,y,a,b) for a,b in zip(trk,trk[1:]))
n3=lambda x,y,s,o: noise.noise(V((x/s+o,y/s-o,o*1.7)))
def fields(x,y):
    d=min(49.9-abs(x),44.9-abs(y)); hall=min(x+39,-7-x,y+11,15-y)
    g=2.1+1.6*n3(x,y,5,3)-d
    t=max(3.1-near(x,y),hall+.001)
    free_=min(near(x,y)-5.5,-hall-3,hypot(x+19,y+15)-5)
    g=max(g,min(free_,6*(n3(x,y,8,31)-.27)))
    return g,t,n3(x,y,7,7)+.5*n3(x,y,3.6,9)-.25,n3(x,y,6,21)+.5*n3(x,y,3.4,5)-.25+.1*max(0,min(1,(8-d)/8))
def lines(a,b,fix,step):
    q=[a]+sorted(fix)+[b]; o=[]
    for u,v in zip(q,q[1:]): n=max(1,round((v-u)/step)); o+=[u+(v-u)*i/n for i in range(n)]
    return o+[b]
gx=lines(-49.9,49.9,[-39,-7,19.5,28.5],4.9); gy=lines(-44.9,44.9,[-28,-11,15],4.9)
def cut(poly,k):
    "Split a convex polygon with interpolated field k: (inside, outside)."
    I_,O=[],[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        fa,fb=a[1][k],b[1][k]; (I_ if fa>0 else O).append(a)
        if (fa>0)!=(fb>0):
            t=fa/(fa-fb); m=((a[0][0]+(b[0][0]-a[0][0])*t,a[0][1]+(b[0][1]-a[0][1])*t),tuple(p+(q-p)*t for p,q in zip(a[1],b[1]))); I_.append(m); O.append(m)
    return I_,O
lay={c:[] for c in(GR,T2,T3,T1)}
for i in range(len(gx)-1):
    for j in range(len(gy)-1):
        x0,x1,y0,y1=gx[i],gx[i+1],gy[j],gy[j+1]
        if x0>=19.49 and x1<=28.51 and y1<=-27.99: continue
        q=[((x,y),fields(x,y)) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
        cx,cy=(x0+x1)/2,(y0+y1)/2
        if -39<cx<-7 and -11<cy<15: lay[T2].append([p[0] for p in q]); continue
        for tri in([q[0],q[1],q[2]],[q[0],q[2],q[3]]) if (i+j)%2 else ([q[0],q[1],q[3]],[q[1],q[2],q[3]]):
            for k,c in((0,GR),(1,T2),(3,T3),(2,T2)):
                a,tri=cut(tri,k) if len(tri)>2 else ([],[])
                if len(a)>2: lay[c].append([p[0] for p in a])
            if len(tri)>2: lay[T1].append([p[0] for p in tri])
for c,p in lay.items(): flat('Grass' if c==GR else 'Ground',c,p,Z)
grid(0,0,0,0,[19.5,22.5,25.5,28.5],[-44.9,-41.5,-38.1,-34.7,-31.3,-28],'Ground',Z,['C6C9C3'],.1,T1)
R=random.Random(12)
# West edge of yard Au drops up to 2.4 m: a retaining wall closes it and stays underground elsewhere
for a in((-49.98,-49.8,-44.95,44.95),(-49.8,-44,-44.95,-44.8),(-49.8,-44,44.8,44.95)): bx('Ground','C6C9C3',*a,-2.5,.03)
free=lambda x,y,r: all(hypot(x-m[0],y-m[1])>r for m in markers.values()) and near(x,y)>3 and not(-39.8<x<-6.2 and -11.8<y<15.8) and hypot(x+19,y+15)>4 and not(18<x<30 and y<-26)
def tuft(g,c,x,y,s,n):
    for k in range(n):
        a=k*tau/n+R.random(); r=.09*s*R.uniform(.4,1.3); l=.16*s; h=s*.34*R.uniform(.65,1.1); bx_,by=x+r*cos(a),y+r*sin(a)
        w=.035*s; tip=(bx_+l*cos(a),by+l*sin(a),h); b=[(bx_+w*cos(a+t),by+w*sin(a+t),0) for t in(0,tau/3,2*tau/3)]
        add(g,c,b+[tip],[(0,1,3),(1,2,3),(2,0,3),(2,1,0)])
for _ in range(400):
    x,y=R.uniform(-49.4,49.4),R.uniform(-44.4,44.4); d=min(49.9-abs(x),44.9-abs(y))
    if d<2 and not 18.8<x<29.2 or (d<2 and y>0): tuft('Grass',GT,x,y,R.uniform(.6,.75) if abs(x)>45 else R.uniform(.7,1.2),3)
    if len(lib.parts['Grass'])>70*3: break
for s in(-.55,.55):        # tyre ruts on the haul road
    for (a,b),(c,d) in zip(trk[1:],trk[2:-1]):
        l=hypot(c-a,d-b); u=((c-a)/l,(d-b)/l); m=lambda x,y,k:(x-u[1]*(s+k),y+u[0]*(s+k)); flat('Ground',T3,[[m(a,b,-.13),m(c,d,-.13),m(c,d,.13),m(a,b,.13)]],.016)
# survey: stakes exactly on the later wall axes, so walls swallow stakes and string
SW,SO='D9A566','F0552D'
def stake(x,y): bc('Survey',SW,x,y,.34,.07,.07,.68); bx('Survey',SO,x-.042,x+.042,y-.042,y+.042,.66,.82)
def cord(a,b,m):
    for i in range(m+1): stake(a[0]+(b[0]-a[0])*i/m,a[1]+(b[1]-a[1])*i/m)
    rod('Survey',SO,(*a,.56),(*b,.56),.013,3)
    L_=hypot(b[0]-a[0],b[1]-a[1]); u=((b[0]-a[0])/L_,(b[1]-a[1])/L_); k=1.4
    while k<L_-.8:
        p=(a[0]+u[0]*k,a[1]+u[1]*k); w=.004
        q=[(p[0]+u[0]*e-u[1]*s*w,p[1]+u[1]*e+u[0]*s*w,z) for s in(-1,1) for e,z in((-.09,.565),(.09,.565),(0,.40))]
        loft('Survey',SO,[q[:3],q[3:]]); k+=2.6
cord((-38.88,-10.87),(-38.88,14.87),5); cord((-7.12,-10.87),(-7.12,14.87),5); cord((-38.79,14.87),(-7.21,14.87),6); cord((-38.79,-10.87),(-14.72,-10.87),5); cord((-9.28,-10.87),(-7.21,-10.87),1)
# site props, to be removed together with the paving purchase
PL='CFA36A'
def pallet(x,y,z,turn=0):
    with shift(x,y,z,turn):
        for i in(-.52,0,.52): bx('Site',PL,-.6,.6,i*.76-.05,i*.76+.05,0,.1)
        for i in range(4): bx('Site',PL,-.6+i*.35,-.6+i*.35+.15,-.4,.4,.1,.13)
for x,y,n,t in((-43.4,39.6,2,0),(-41.6,39.9,1,1),(43.2,39.8,2,0),(43.6,-39.2,1,1),(-43.6,-39.6,1,0)):
    for k in range(n): pallet(x,y,k*.13,t)
for i in range(4): fr('Site','B7BBB6',-43.95+.36*i,-43.62+.36*i,39.25,39.95,.26,.49,.03,'z1')
for i in range(5): bx('Site','E2B983',42.65,43.75,39.42+.16*i,39.56+.16*i,.26,.34); bx('Site','E2B983',42.7,43.7,39.44+.16*i,39.58+.16*i,.34,.42)
def heap(x,y,r,h,c):
    m=9; rr=[]
    for f,z in((1,0),(.62,.6),(.12,1)): rr.append([(x+r*f*cos(i*tau/m)*(1+.16*n3(i,f,1.3,x)),y+r*f*sin(i*tau/m)*(1+.16*n3(i,f,1.3,y)),z*h) for i in range(m)])
    loft('Site',c,rr)
heap(36.5,38.2,2.7,1.25,T2); heap(32.6,39.6,1.8,.8,'94754F'); heap(-36.5,40.2,1.9,.85,'94754F')
def fence(x,y,turn):
    with shift(x,y,0,turn):
        for s in(-1.7,1.7):
            rod('Site','8E9AA0',(s,0,.12),(s,0,2.05),.03,6); fr('Site','B7BBB6',s-.32,s+.32,-.13,.13,0,.15,.03,'z1')
        for z in(.25,1.15,2.03): rod('Site','8E9AA0',(-1.7,0,z),(1.7,0,z),.022,4)
        for i in range(1,9): rod('Site','8E9AA0',(-1.7+.378*i,0,.25),(-1.7+.378*i,0,2.03),.0125,3)
fence(-45,34.6,1); fence(-45,38.2,1); fence(33.2,42.2,0); fence(36.8,42.2,0); fence(40.4,42.2,0)
# blank site board near the entrance, crane-free icon only: chair on blue
bxs=lambda c,*a: bx('Site',c,*a)
with shift(33.6,-41.6):
    for s in(-1.35,1.35): bxs(PL,s-.07,s+.07,-.05,.09,0,3.1); rod('Site',PL,(s,.05,1.7),(s,1.0,.05),.05,4)
    fr('Site',WHI,-1.7,1.7,-.12,-.04,1.0,3.0,.025,'y0'); fr('Site',BLU,-1.64,1.64,-.14,-.11,2.42,2.94,.015,'y0'); fr('Site',BLU,.62,1.5,-.14,-.11,1.12,2.3,.015,'y0'); chair('Site',WHI,1.05,1.26,.62,-.16,-.135)
    for k,w in enumerate((1.9,1.6,1.75)): fr('Site','C9CDC6',-1.52,-1.52+w,-.135,-.11,2.05-.38*k,2.24-.38*k,.01,'y0')
# loose stones and weeds: outside every driving, walking and button area
k=0
while k<26:
    x,y=R.uniform(-46,46),R.uniform(-41,41)
    if not free(x,y,2.5): continue
    r=R.uniform(.05,.15); a=R.random(); lathe('Site','A9A392',x,y,[(r,0),(r*.45,r*.9)],5,a); k+=1
k=0
while k<18:
    x,y=R.uniform(-45,45),R.uniform(-40,40)
    if not free(x,y,3) or n3(x,y,11,21)<-.05: continue
    tuft('Site',GT,x,y,R.uniform(1.1,1.7),5); k+=1
bc2=[dict(name=n,center=c,size=s,yaw=0) for n,c,s in(('WestEdge',[-47,0,-1.25],[6,90,2.5]),('Pallet',[-42.6,39.75,.25],[3,1.3,.5]),('Pallet',[43.2,39.8,.21],[1.3,.9,.42]),('Pallet',[43.6,-39.2,.07],[.9,1.3,.14]),('Pallet',[-43.6,-39.6,.07],[1.3,.9,.14]),('Heap',[36.5,38.2,.4],[3.6,3.6,.8]),('SiteFence',[-45,36.4,1.05],[.3,7.4,2.1]),('SiteFence',[36.8,42.2,1.05],[11,.3,2.1]),('SiteBoard',[33.6,-41.6,1.5],[3.4,.3,3]))]
for g,ps in lib.parts.items():
    items=ps; alive=[i for i,t in enumerate(items) if t[1][2]<=.02]; seen=set(alive)
    while alive:
        _,a,b=items[alive.pop()]
        for i,(c,p,q) in enumerate(items):
            if i not in seen and all(p[d]<=b[d]+.004 and q[d]>=a[d]-.004 for d in range(3)): seen.add(i); alive.append(i)
    print('#',g,'schwebend:',len(items)-len(seen),[items[i] for i in range(len(items)) if i not in seen][:3])
cull({g:{g} for g in lib.parts}|{'Survey':{'Survey'}})
cb_,rep2=finish('OP_PlotBase',OUT,here,bc2,dict(replaces=[]))

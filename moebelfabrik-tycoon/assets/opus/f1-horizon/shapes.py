"""F1 horizon: batches by colour, simple solids, construction props."""
from math import *
from collections import defaultdict
from mathutils import Vector as V, Matrix as M
class Batch:
    def __init__(s): s.b=defaultdict(lambda:[[],[]]); s.m=M.Identity(4); s.g=''
    def at(s,g,m=None): s.g=g; s.m=m or M.Identity(4)
    def raw(s,c,vs,fs):
        v,f=s.b[s.g,c]; k=len(v); v.extend(s.m@V(p) for p in vs); f.extend(tuple(i+k for i in q) for q in fs)
    def solid(s,c,vs,fs):
        vs=[V(p) for p in vs]; mid=sum(vs,V())/len(vs); out=[]
        for f in fs:
            n=(vs[f[1]]-vs[f[0]]).cross(vs[f[2]]-vs[f[0]]); q=sum((vs[i] for i in f),V())/len(f)
            out.append(f if n.dot(q-mid)>0 else f[::-1])
        s.raw(c,vs,out)
    def prism(s,c,lo,hi,skip=()):
        n=len(lo); fs=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n) if i not in skip]
        if 'lo' not in skip: fs.append(tuple(range(n)))
        if 'hi' not in skip: fs.append(tuple(range(n,2*n)))
        s.solid(c,list(lo)+list(hi),fs)
    def box(s,c,x,y,z,w,d,h,yaw=0,skip=()):
        """Centre x,y, underside z. Sides: 0 south, 1 east, 2 north, 3 west."""
        k,q=cos(yaw),sin(yaw); r=[(x+k*a-q*b,y+q*a+k*b) for a,b in((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))]
        s.prism(c,[(*p,z) for p in r],[(*p,z+h) for p in r],skip)
    def beam(s,c,a,b,w,h=None,skip=()):
        a,b=V(a),V(b); d=(b-a).normalized(); u=d.cross(V((0,0,1))); u=(u if u.length>.01 else V((1,0,0))).normalized(); n=u.cross(d); h=h or w
        r=[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]; s.prism(c,[a+u*p+n*q for p,q in r],[b+u*p+n*q for p,q in r],skip)
    def rod(s,c,a,b,r,n=8,r2=None,skip=()):
        a,b=V(a),V(b); d=(b-a).normalized(); u=d.orthogonal().normalized(); w=d.cross(u); r2=r if r2 is None else r2
        s.prism(c,[a+(u*cos(tau*i/n)+w*sin(tau*i/n))*r for i in range(n)],[b+(u*cos(tau*i/n)+w*sin(tau*i/n))*r2 for i in range(n)],skip)
    def mound(s,c,x,y,z,r,h,rnd,n=9,sy=1.):
        a=rnd.random()*tau; o=[];m=[]
        for i in range(n):
            q=r*rnd.uniform(.85,1.12); k=a+tau*i/n; o.append((x+cos(k)*q,y+sin(k)*q*sy,z-.25)); q*=rnd.uniform(.42,.6); m.append((x+cos(k+.2)*q,y+sin(k+.2)*q*sy,z+h*rnd.uniform(.55,.75)))
        vs=o+m+[(x,y,z+h)]; s.solid(c,vs,[f for i in range(n) for j in[(i+1)%n] for f in((i,j,n+i),(j,n+j,n+i),(n+i,n+j,2*n))])
YEL,DARK,RED,WHITE,DIRT,DEEP,CONC,LAMP,STEEL,ASPH,BLUE='F2B632','34393F','D8452F','F3EFE3','96704C','5F4A37','BBB8AE','FFA126','8C979E','505961','2F6DB5'
# Local frame of a site: +Y along the road to the city, +X right, origin in the middle of the front line.
def barrier(p,x,y,z,yaw=0,light=True):
    """Water filled barrier, 2 m, red or white blocks with a lamp."""
    k,q=cos(yaw),sin(yaw); P=lambda a,b,c:(x+k*a-q*b,y+q*a+k*b,z+c)
    for i in range(4):
        a,b=-1+.5*i,-.5+.5*i; c=(RED,WHITE)[i%2]; r=[(-.27,-.08),(.27,-.08),(.27,.22),(.12,.5),(.09,.95),(-.09,.95),(-.12,.5),(-.27,.22)]
        p.prism(c,[P(a,u,v) for u,v in r],[P(b,u,v) for u,v in r],{0} if i in(0,3) else {0,'lo','hi'})
    if light:
        p.rod(DARK,P(0,0,.93),P(0,0,1.05),.07,6,skip={'lo'}); p.rod(LAMP,P(0,0,1.05),P(0,0,1.27),.13,8,.10,{'lo'})
def fence(p,a,b,za,zb):
    """Mesh fence panel, open frame with a few wires."""
    A,B=V((*a,za)),V((*b,zb)); u=V((0,0,1))
    for e in(A,B): p.beam(STEEL,e-u*.15,e+u*2.02,.055,skip={'lo'}); p.box(CONC,e.x,e.y,e.z-.1,.62,.24,.24,atan2(b[1]-a[1],b[0]-a[0])+pi/2,{'lo'})
    for h in(.16,1.98): p.beam(STEEL,A+u*h,B+u*h,.045,skip={'lo','hi'})
    for i in range(1,8): q=A.lerp(B,i/8); p.rod(STEEL,q+u*.16,q+u*1.98,.014,3,skip={'lo','hi'})
    for h in(.62,1.07,1.52): p.rod(STEEL,A+u*h,B+u*h,.014,3,skip={'lo','hi'})
def flat(p,c,pts,x,y,z,s):
    """Symbol on a plate that looks to -Y. Convex outline in plate units, counter-clockwise from the front."""
    p.raw(c,[(x+a*s,y,z+b*s) for a,b in pts],[tuple(range(len(pts)))])
def disc(n,r): return [(r*cos(tau*i/n+pi/n),r*sin(tau*i/n+pi/n)) for i in range(n)]
def plate(p,c,pts,x,y,z,s,t=.05):
    p.prism(c,[(x+a*s,y,z+b*s) for a,b in pts],[(x+a*s,y+t,z+b*s) for a,b in pts])
def pole(p,x,y,z,h): p.rod(STEEL,(x,y+.09,z-.2),(x,y+.09,z+h),.045,6,skip={'lo'}); p.box(DARK,x,y+.09,z-.04,.62,.5,.14)
def sign_stop(p,x,y,z):
    pole(p,x,y,z,2.75); plate(p,RED,disc(14,.5),x,y,z+2.3,1); flat(p,WHITE,[(-.36,-.09),(.36,-.09),(.36,.09),(-.36,.09)],x,y-.015,z+2.3,1)
def tri(r): return [(-r*.866,-r*.5),(r*.866,-r*.5),(0,r)]
def sign_warn(p,x,y,z):
    pole(p,x,y,z,2.6); plate(p,RED,tri(.62),x,y,z+2.1,1); flat(p,WHITE,tri(.43),x,y-.015,z+2.1,1)
    flat(p,DARK,[(-.03,-.05),(.03,-.05),(.055,.2),(-.055,.2)],x,y-.03,z+2.1,1); flat(p,DARK,disc(6,.045),x,y-.03,z+1.985,1)
def sign_detour(p,x,y,z,side=-1):
    """Yellow board, bent arrow: detour to one side."""
    for a in(-.6,.6): pole(p,x+a,y,z,1.75)
    plate(p,YEL,[(-1,-.42),(1,-.42),(1,.42),(-1,.42)],x,y,z+1.45,1)
    f=lambda q:[(a*side,b) for a,b in q][::side]
    for q in([(-.55,-.28),(-.4,-.28),(-.4,.02),(-.55,.17)],[(-.55,.17),(-.4,.02),(.3,.02),(.3,.17)],[(.3,-.14),(.68,.095),(.3,.33)]): flat(p,DARK,f(q),x,y-.015,z+1.45,1)
def chevrons(p,x,y,z,w=4.4):
    """Wide red and white guide board."""
    for a in(-w*.36,w*.36): pole(p,x+a,y,z,1.5)
    plate(p,WHITE,[(-w/2,-.33),(w/2,-.33),(w/2,.33),(-w/2,.33)],x,y,z+1.3,1)
    n=int(w/.74)
    for i in range(n):
        a=-w/2+.12+i*w/n
        flat(p,RED,[(a+.3,-.33),(a+.62,-.33),(a+.32,0),(a,0)],x,y-.015,z+1.3,1); flat(p,RED,[(a,0),(a+.32,0),(a+.62,.33),(a+.3,.33)],x,y-.015,z+1.3,1)
def cone(p,x,y,z):
    p.box(DARK,x,y,z-.03,.42,.42,.08,skip={'lo'}); q=[.15,.115,.08,.03]
    for i,c in enumerate((RED,WHITE,RED)): p.rod(c,(x,y,z+.05+.2*i),(x,y,z+.25+.2*i),q[i],8,q[i+1],{'lo'}|({'hi'} if i<2 else set()))
def excavator(p,x,y,z,yaw,turn=.5):
    keep=p.m; p.m=keep@M.Translation((x,y,z))@M.Rotation(yaw,4,'Z')
    for s in(-1,1):
        r=[(-1.75,.42),(-1.42,.02),(1.42,.02),(1.75,.42),(1.45,.86),(-1.45,.86)]
        p.prism(DARK,[(s*1.18-.3,a,b) for a,b in r],[(s*1.18+.3,a,b) for a,b in r])
        r=[(-1.35,.44),(-1.2,.2),(1.2,.2),(1.35,.44),(1.2,.68),(-1.2,.68)]; p.prism(STEEL,[(s*1.18+s*.29,a,b) for a,b in r],[(s*1.18+s*.35,a,b) for a,b in r])
    p.box(DARK,0,0,.35,1.9,1.6,.5); p.rod(DARK,(0,0,.8),(0,0,1.05),.72,12,skip={'lo','hi'})
    p.m=p.m@M.Rotation(turn,4,'Z')
    p.box(YEL,0,-.35,1.02,2.5,2.9,.42); p.box(YEL,.42,-.75,1.44,1.62,1.7,.72)
    p.prism(DARK,[(a,-1.62,b) for a,b in((-1.25,1.02),(1.25,1.02),(1.25,2.0),(1.0,2.2),(-1.0,2.2),(-1.25,2.0))],[(a,-2.12,b) for a,b in((-1.1,1.1),(1.1,1.1),(1.1,1.9),(.9,2.06),(-.9,2.06),(-1.1,1.9))])
    p.rod(DARK,(.9,-1.1,2.1),(.9,-1.1,2.62),.07,6,skip={'lo'})
    p.box(YEL,-.78,.3,1.44,.94,1.5,.55)
    r=[(-.44,1.99),(1.02,1.99),(.86,3.0),(-.44,3.0)]; p.prism('8FC3D6',[(-1.2,a,b) for a,b in r],[(-.36,a,b) for a,b in r]); p.box(YEL,-.78,.22,2.98,1.02,1.52,.12)
    for a,b,c in((-.44,-1.21,-.44),(-.44,-.35,-.44)): p.beam(DARK,(b,a,1.99),(b,c,3.0),.09,skip={'lo','hi'})
    for b in(-1.21,-.35): p.beam(DARK,(b,1.03,1.99),(b,.87,3.0),.08,skip={'lo','hi'})
    p.rod(LAMP,(-.78,-.2,3.1),(-.78,-.2,3.28),.1,8,.08,{'lo'})
    A,B,C,D=V((.12,1.0,1.5)),V((.12,2.7,3.75)),V((.12,4.75,3.25)),V((.12,5.05,1.15))
    p.beam(YEL,A,B,.36,.62); p.beam(YEL,B-(C-B).normalized()*.2,C,.32,.5); p.beam(YEL,C+(C-D).normalized()*.55,D,.26,.36)
    p.beam(STEEL,(.12,1.35,1.35),B.lerp(C,.2)-V((0,0,.35)),.12); p.beam(DARK,(.12,1.35,1.35),V((.12,1.35,1.35)).lerp(B.lerp(C,.2)-V((0,0,.35)),.55),.19)
    p.beam(STEEL,B.lerp(C,.25)+V((0,0,.38)),C+(C-D).normalized()*.5,.11)
    r=[(5.25,1.2),(4.95,1.25),(4.45,.95),(4.3,.45),(4.6,.1),(5.05,.02)]
    p.prism(DARK,[(-.38,a,b) for a,b in r],[(.62,a,b) for a,b in r])
    for i in range(4): p.box(STEEL,-.27+i*.26,5.12,.0,.12,.24,.1)
    p.m=keep

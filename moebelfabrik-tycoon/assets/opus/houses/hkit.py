"""Small flat-shaded mesh kit. Metres, Z up, front -Y. Outer faces only, one batch per colour."""
from math import pi,cos,sin,radians,tau,hypot,atan2,degrees
from mathutils.geometry import delaunay_2d_cdt
from mathutils import Vector
C=dict(White='F7F1E3',Cream='EED9AE',Butter='EBC981',Clay='DDA486',Sage='A9C3A2',Sky='A3C2D3',
 Tile='B4503B',Slate='46535F',Brown='77493A',Oak='C08B55',Stone='B9B4A6',Glass='5F9DB8',
 Lawn='84AB52',Hedge='4C7A43',Teal='2F827B',Blue='3B6EA2',Gold='F0B23F',
 Copper='4B9A86',Metal='D3DAD6',Dark='2B3A47')
def lerp(a,b,t):return tuple(p+(q-p)*t for p,q in zip(a,b))
TALLY=None
class Kit:
    def __init__(s):s.faces={};s.stack=[(0,0,0,1,0,1)]
    class _At:
        def __init__(s,k,f):s.k,s.f=k,f
        def __enter__(s):s.k.stack.append(s.f)
        def __exit__(s,*a):s.k.stack.pop()
    def at(s,x=0,y=0,z=0,yaw=0,mir=False):
        """Child frame. Mirroring flips local x before the rotation."""
        X,Y,Z=s.pt((x,y,z));ox,oy,oz,c,q,m=s.stack[-1]
        a=radians(yaw)
        # R(parent)*M(parent)*R(a) = R(parent+-a)*M(parent)
        b=atan2(q,c)+(a if m>0 else -a)
        return Kit._At(s,(X,Y,Z,cos(b),sin(b),m*(-1 if mir else 1)))
    def pt(s,p):
        ox,oy,oz,c,q,m=s.stack[-1];x=p[0]*m
        return (ox+c*x-q*p[1],oy+q*x+c*p[1],oz+p[2])
    def yaw(s):f=s.stack[-1];return degrees(atan2(f[4],f[3]))
    def poly(s,col,pts):
        q=[s.pt(p) for p in pts]
        if s.stack[-1][5]<0:q.reverse()
        s.faces.setdefault(col,[]).append(q)
        if TALLY is not None:
            import sys;f=sys._getframe(1)
            while f.f_code.co_name in('box','beam','rings','cyl','lathe','extrude','plane','tally'):f=f.f_back
            TALLY[f.f_code.co_name]=TALLY.get(f.f_code.co_name,0)+len(q)-2
    def box(s,col,x,y,z,w,d,h,skip='',yaw=0):
        """z is the BOTTOM. skip: letters of t b s n e w."""
        if yaw:
            with s.at(x,y,z,yaw):return s.box(col,0,0,0,w,d,h,skip)
        a,b,c,e,f,g=x-w/2,x+w/2,y-d/2,y+d/2,z,z+h
        F=dict(t=[(a,c,g),(b,c,g),(b,e,g),(a,e,g)],b=[(a,c,f),(a,e,f),(b,e,f),(b,c,f)],
          s=[(a,c,f),(b,c,f),(b,c,g),(a,c,g)],n=[(b,e,f),(a,e,f),(a,e,g),(b,e,g)],
          e=[(b,c,f),(b,e,f),(b,e,g),(b,c,g)],w=[(a,e,f),(a,c,f),(a,c,g),(a,e,g)])
        for k,p in F.items():
            if k not in skip:s.poly(col,p)
    def rings(s,col,rs,cap='tb'):
        for A,B in zip(rs,rs[1:]):
            n=len(A)
            for i in range(n):
                j=(i+1)%n;s.poly(col,[A[i],A[j],B[j],B[i]])
        if 't' in cap:s.poly(col,rs[-1])
        if 'b' in cap:s.poly(col,rs[0][::-1])
    def cyl(s,col,x,y,z,r,h,n=8,r2=None,cap='t',ph=0):
        r2=r if r2 is None else r2
        s.rings(col,[[(x+q*cos(tau*i/n+ph),y+q*sin(tau*i/n+ph),zz) for i in range(n)] for q,zz in((r,z),(r2,z+h))],cap)
    def lathe(s,col,x,y,prof,n=8,cap='t',ph=0):
        s.rings(col,[[(x+r*cos(tau*i/n+ph),y+r*sin(tau*i/n+ph),z) for i in range(n)] for r,z in prof],cap)
    def beam(s,col,a,b,w,h=None,cap=''):
        """Square bar between two points."""
        h=h or w;a,b=Vector(a),Vector(b);d=(b-a).normalized()
        u=d.cross(Vector((0,0,1)));u=Vector((1,0,0)) if u.length<1e-4 else u.normalized()
        v=u.cross(d)
        R=[[tuple(p+u*w/2*i+v*h/2*j) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))] for p in(a,b)]
        # Keep faces outward whatever the direction.
        n=(Vector(R[0][1])-Vector(R[0][0])).cross(Vector(R[0][2])-Vector(R[0][1]))
        if n.dot(d)<0:R=[r[::-1] for r in R]
        s.rings(col,R,cap)
    def extrude(s,col,pts,y0,y1,cap='tb'):
        """Outline in x,z (counter-clockwise seen from -Y), extruded from y0 to y1>y0."""
        A=[(x,y0,z) for x,z in pts];B=[(x,y1,z) for x,z in pts];n=len(pts)
        for i in range(n):
            j=(i+1)%n;s.poly(col,[A[j],A[i],B[i],B[j]])
        if 't' in cap:s.poly(col,A)
        if 'b' in cap:s.poly(col,B[::-1])
    # ---- facades
    def wall(s,col,p0,p1,z0,z1,op=(),gable=0,plinth=0,trim='White',sill='Stone',batten=None,pc='Stone'):
        """Footprint edge, walked counter-clockwise. Openings use u from the middle of the edge."""
        dx,dy=p1[0]-p0[0],p1[1]-p0[1];L=hypot(dx,dy)
        with s.at((p0[0]+p1[0])/2,(p0[1]+p1[1])/2,0,degrees(atan2(dy,dx))):
            H=L/2
            assert all(abs(o['r'][0])+o['r'][2]/2<H-.05 for o in op),('opening off wall',op,L)
            out=[(-H,z0),(H,z0),(H,z1)]+([(0,z1+gable)] if gable else [])+[(-H,z1)]
            loops=[[Vector((x,z,0)) for x,z in out]]
            for o in op:
                u,z,w,h=o['r']
                if o['k']=='arch':loops.append([Vector((*p,0)) for p in arch(*o['r'])][::-1]);continue
                loops.append([Vector(p) for p in((u-w/2,z,0),(u-w/2,z+h,0),(u+w/2,z+h,0),(u+w/2,z,0))])
            flat=[p.to_2d() for l in loops for p in l];ed=[];i0=0
            for l in loops:ed+=[(i0+i,i0+(i+1)%len(l)) for i in range(len(l))];i0+=len(l)
            V2,_,F2,*_=delaunay_2d_cdt(flat,ed,[],0,1e-5)
            for t in F2:
                m=sum((V2[i] for i in t),Vector((0,0)))/3
                if m.y>z1+(gable*(1-abs(m.x)/H) if gable else 0) or any(abs(m.x-o['r'][0])<o['r'][2]/2 and o['r'][1]<m.y<o['r'][1]+o['r'][3] for o in op):continue
                a,b,c=[V2[i] for i in t]
                if (b-a).cross(c-a)<0:b,c=c,b
                if (b-a).cross(c-a)>1e-7:s.poly(col,[(p.x,0,p.y) for p in(a,b,c)])
            if batten:
                bc,step=batten;n=int(L/step)
                for i in range(n):
                    x=-H+(i+.5)*L/n
                    top=z1+(gable*(1-abs(x)/H) if gable else 0)-.02
                    cuts=sorted((o['r'][1]-.09,o['r'][1]+o['r'][3]+.03) for o in op if abs(x-o['r'][0])<o['r'][2]/2+.12)
                    z=z0+.02
                    for lo,hi in cuts+[(top,top)]:
                        if lo-z>.15:s.box(bc,x,-.025,z,.09,.05,lo-z,'nb')
                        z=max(z,hi)
            if plinth:
                gaps=sorted((o['r'][0]-o['r'][2]/2,o['r'][0]+o['r'][2]/2) for o in op if o['r'][1]<plinth-.01)
                x=-H
                for lo,hi in gaps+[(H+.05,0)]:
                    if lo-x>.02:s.box(pc,(x+lo)/2,-.025,z0,lo-x,.05,plinth,'nb')
                    x=hi
            for o in op:s.opening(col,o,trim,sill)
    def opening(s,col,o,trim,sill):
        u,z,w,h=o['r'];k=o['k'];trim=o.get('trim',trim)
        if k=='arch':
            r=o.get('deep',.3);A=arch(u,z,w,h);B=arch(u,z+.12,w-.24,h-.24);n=len(A)
            for i in range(n):
                p,q=A[i],A[(i+1)%n];s.poly(col,[(p[0],0,p[1]),(q[0],0,q[1]),(q[0],r,q[1]),(p[0],r,p[1])])
            s.poly(trim,[(x,r,y) for x,y in A]);s.poly(o.get('c','Glass'),[(x,r-.05,y) for x,y in B])
            # Raised surround
            S=arch(u,z,w+.44,h+.22);S[0]=(S[0][0],z);S[1]=(S[1][0],z)
            for i in range(1,n):
                p,q,a,b=S[i],S[(i+1)%n],A[(i+1)%n],A[i]
                s.poly(o.get('sur','Stone'),[(p[0],-.07,p[1]),(q[0],-.07,q[1]),(a[0],-.07,a[1]),(b[0],-.07,b[1])])
                s.poly(o.get('sur','Stone'),[(q[0],-.07,q[1]),(p[0],-.07,p[1]),(p[0],0,p[1]),(q[0],0,q[1])])
                s.poly(o.get('sur','Stone'),[(b[0],-.07,b[1]),(a[0],-.07,a[1]),(a[0],0,a[1]),(b[0],0,b[1])])
            if o.get('sill',1):s.box('Stone',u,-.09,z-.16,w+.7,.2,.16,'n')
            for x in o.get('mull',()):s.box(trim,u+x*w,r-.08,z+.12,.07,.06,h-.12-w*.5*(abs(x)>0)-.12,'n')
            for y in o.get('bars',()):s.box(trim,u,r-.08,z+y*h,w-.24,.05,.07,'n')
            for i in range(o.get('slats',0)):
                y=z+.25+i*(h-w/2-.1)/o['slats'];s.box('Oak',u,r-.12,y,w-.24,.14,.09,'n')
            return
        a,b,c,d=u-w/2,u+w/2,z,z+h
        r=o.get('deep',.14)
        for p,q in(((a,c),(b,c)),((b,c),(b,d)),((b,d),(a,d)),((a,d),(a,c)))[1 if z>1.8 and k=='win' else 0:]:
            s.poly(col if k!='gate' else trim,[(p[0],0,p[1]),(q[0],0,q[1]),(q[0],r,q[1]),(p[0],r,p[1])])
        if k=='blind':
            s.poly(o['c'],[(a,r,c),(b,r,c),(b,r,d),(a,r,d)]);return
        f=.08 if k!='gate' else .12
        lo=f if k=='win' else .03
        I=[(a+f,c+lo),(b-f,c+lo),(b-f,d-f),(a+f,d-f)];O=[(a,c),(b,c),(b,d),(a,d)]
        # Frame plate at the back of the reveal, pane just in front of it: the depth comes from the reveal.
        g=r-.03
        s.poly(trim,[(p,r,q) for p,q in O])
        a,b,c,d=I[0][0],I[1][0],I[0][1],I[2][1]
        s.poly('Glass' if k in('win','glass') else o['c'],[(a,g,c),(b,g,c),(b,g,d),(a,g,d)])
        for m in o.get('mull',()):
            x=a+(b-a)*m;s.poly(trim,[(x-.03,g-.02,c),(x+.03,g-.02,c),(x+.03,g-.02,d),(x-.03,g-.02,d)])
        if k=='door':
            if o.get('light',1):
                m=(a+b)/2
                for col_,e,l,t_,y in((trim,.31,.52,.9,.025),('Glass',.25,.56,.86,.05)):
                    e*=b-a;s.poly(col_,[(m-e,g-y,c+(d-c)*l),(m+e,g-y,c+(d-c)*l),(m+e,g-y,c+(d-c)*t_),(m-e,g-y,c+(d-c)*t_)])
            s.box('Gold',b-.1,g-.035,c+(d-c)*.4,.05,.07,.2,'nbt')
        if k=='gate':
            n=o.get('ribs',4)
            for i in range(1,n):s.box(trim,(a+b)/2,g-.015,c+(d-c)*i/n-.03,b-a,.03,.06,'new')
            if o.get('lite'):
                for i in range(4):
                    x=a+(b-a)*(i+.5)/4;y0=c+(d-c)*(n-1)/n+.1;y1=d-.12;e=(b-a)*.09
                    s.poly('Glass',[(x-e,g-.02,y0),(x+e,g-.02,y0),(x+e,g-.02,y1),(x-e,g-.02,y1)])
        if k=='win' and o.get('sill',1):s.box(sill,u,-.05,z-.07,w+.2,.12,.075,'n' if z>1.8 else 'nb')
        sh=o.get('sh')
        if sh:
            for q in(-1,1):
                x=u+q*(w/2+.33);s.box(sh,x,-.03,z,.52,.06,h,'nb')
                s.poly(trim,[(x-.26,-.075,z+h*.46),(x+.26,-.075,z+h*.46),(x+.26,-.075,z+h*.54),(x-.26,-.075,z+h*.54)])
        if o.get('fl'):
            s.box('Brown',u,-.12,z-.13,w+.05,.24,.2,'n');s.box('Hedge',u,-.13,z+.07,w,.26,.13,'bn')
            for i in range(3):s.box(o['fl'],u+(i-1)*w*.32,-.15,z+.16,.2,.26,.13,'bn')
        if o.get('head'):s.box(o['head'],u,-.05,z+h+.04,w+.3,.1,.14,'n')
    def body(s,w,d,z0,z1,col,front=(),right=(),back=(),left=(),gable=0,ridge='x',plinth=.3,skip='',**kw):
        P=[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]
        for i,(n,op) in enumerate((('f',front),('r',right),('b',back),('l',left))):
            if n in skip:continue
            g=gable if (n in 'fb')==(ridge=='y') else 0
            s.wall(col,P[i],P[(i+1)%4],z0,z1,op,g,plinth,**kw)
    # ---- roofs
    def plane(s,col,a,b,c,d,n=6,lip=.05,ends=True):
        up=lambda p:(p[0],p[1],p[2]+lip)
        for i in range(n):
            p,q,u,v=lerp(a,d,i/n),lerp(b,c,i/n),lerp(b,c,(i+1)/n),lerp(a,d,(i+1)/n)
            s.poly(col,[up(p),up(q),u] if hypot(u[0]-v[0],u[1]-v[1])<1e-4 else [up(p),up(q),u,v])
            s.poly(col,[p,q,up(q),up(p)])
            if ends:s.poly(col,[p,up(p),v]);s.poly(col,[q,u,up(q)])
    def gable(s,col,L,D,h,rise,oe=.6,og=.5,n=5,soffit='White',barge='White',gutter='Slate',ends=(1,1),pipes=True,cap=True,t=.14):
        """Ridge along x, walls L by D, eave line at h."""
        k=rise/(D/2);X0,X1=-L/2-(og if ends[0] else 0),L/2+(og if ends[1] else 0);Y=D/2+oe;ze=h-oe*k;zr=h+rise
        for q in(0,180):
            with s.at(0,0,0,q):
                x0,x1=(X0,X1) if q==0 else(-X1,-X0)
                s.plane(col,(x0,-Y,ze+t),(x1,-Y,ze+t),(x1,0,zr+t),(x0,0,zr+t),n,ends=False)
                s.poly(soffit,[(x1,-Y,ze),(x0,-Y,ze),(x0,0,zr),(x1,0,zr)])
                s.poly(barge,[(x0,-Y,ze),(x1,-Y,ze),(x1,-Y,ze+t),(x0,-Y,ze+t)])
                if gutter:
                    y=-Y;z=ze+.05;p=[(y,z-.1),(y,z),(y-.15,z),(y-.15,z-.05),(y-.1,z-.11)]
                    A=[(x0+.02,*q_) for q_ in p];B=[(x1-.02,*q_) for q_ in p]
                    for i in range(5):
                        j=(i+1)%5;s.poly(gutter,[A[i],B[i],B[j],A[j]][::-1])
                    s.poly(gutter,A[::-1]);s.poly(gutter,B)
                    if pipes:
                        x=x1-(og if ends[1 if q==0 else 0] else 0)-.12
                        s.beam(gutter,(x,-Y-.07,z-.1),(x,-D/2-.08,z-.35),.08)
                        s.beam(gutter,(x,-D/2-.1,z-.33),(x,-D/2-.1,.06),.08)
        for e,x,o in((ends[0],X0,-1),(ends[1],X1,1)):
            if not e:continue
            for q in(-1,1):
                # Barge board: a mitred strip that hides the tile ends.
                lo,hi=(q*(Y+.02),ze-.05-.02*k),(0,zr-.05);H=.27
                a,b=(x,x+.07*o)
                O=[(b,lo[0],lo[1]),(b,hi[0],hi[1]),(b,hi[0],hi[1]+H),(b,lo[0],lo[1]+H)]
                N=[(a-.0,p[1],p[2]) for p in O]
                f=(o*q>0)
                s.poly(barge,O[::-1] if f else O)
                for i in(0,2,3):
                    j=(i+1)%4;v=[O[j],O[i],N[i],N[j]];s.poly(barge,v[::-1] if f else v)
                s.poly(barge,N if f else N[::-1])
        if cap:s.box(col,(X0+X1)/2,0,zr+t-.16,X1-X0+.02,.3,.24,'b')
    def hip(s,col,W,D,z,rise,o=.6,n=5,soffit='White',gutter='Slate',pipes=True):
        X,Y=W/2+o,D/2+o;m=min(X,Y);rx,ry=X-m,Y-m;t=.2
        P=[(-X,-Y),(X,-Y),(X,Y),(-X,Y)];R=[(-rx,-ry),(rx,-ry),(rx,ry),(-rx,ry)]
        s.poly(soffit,[(x,y,z) for x,y in P][::-1])
        for i in range(4):
            j=(i+1)%4;a,b,c,d=P[i],P[j],R[j],R[i]
            s.poly(gutter,[(*a,z),(*b,z),(*b,z+t),(*a,z+t)])
            s.plane(col,(*a,z+t),(*b,z+t),(*c,z+t+rise),(*d,z+t+rise),n,ends=False)
            s.beam(col,(P[i][0]*.995,P[i][1]*.995,z+t+.05),(*R[i],z+t+rise+.04),.17,.1,'b')
        if rx>.1 or ry>.1:s.box(col,0,0,z+t+rise-.02,2*rx+.3,2*ry+.3,.14,'b')
        # gutter lip
        g=.12
        for i in range(4):
            a,b=P[i],P[(i+1)%4]
            q=lambda p:(p[0]+g*(1 if p[0]>0 else -1),p[1]+g*(1 if p[1]>0 else -1))
            A,B=q(a),q(b)
            s.poly(gutter,[(*A,z+.12),(*B,z+.12),(*B,z+.22),(*A,z+.22)])
            s.poly(gutter,[(*A,z+.22),(*B,z+.22),(*b,z+.19),(*a,z+.19)])
            s.poly(gutter,[(*a,z+.04),(*b,z+.04),(*B,z+.12),(*A,z+.12)])
        if pipes:
            for u,v in((1,-1),(-1,1)):
                x,y=u*(W/2-.12),v*(D/2+.08)
                s.beam(gutter,(x,v*(Y+.02),z+.03),(x,y,z-.3),.08);s.beam(gutter,(x,y,z-.28),(x,y,.06),.08)
    def flat(s,col,w,d,z,cap='White',floor='Stone',par=.35,o=.1):
        """Parapet roof: z is the top of the walls."""
        A=[(-w/2-o,-d/2-o),(w/2+o,-d/2-o),(w/2+o,d/2+o),(-w/2-o,d/2+o)];t=.22+o
        B=[(p[0]-(t if p[0]>0 else -t),p[1]-(t if p[1]>0 else -t)) for p in A]
        E=[(p[0]-(o if p[0]>0 else -o),p[1]-(o if p[1]>0 else -o)) for p in A]
        for i in range(4):
            j=(i+1)%4
            s.poly(cap,[(*E[i],z),(*E[j],z),(*A[j],z),(*A[i],z)])
            s.poly(cap,[(*A[i],z),(*A[j],z),(*A[j],z+.16),(*A[i],z+.16)])
            s.poly(cap,[(*A[i],z+.16),(*A[j],z+.16),(*B[j],z+.16),(*B[i],z+.16)])
            s.poly(cap,[(*B[i],z+.16),(*B[j],z+.16),(*B[j],z-par),(*B[i],z-par)])
        s.poly(floor,[(*p,z-par) for p in B])
    def chimney(s,x,y,z,top,col='Stone',w=.75):
        s.box(col,x,y,z,w,w*.9,top-z,'bt');s.box('Slate',x,y,top,w+.2,w*.9+.2,.14,'')
        s.cyl('Tile',x,y,top+.14,.18,.35,5)
    def rail(s,a,b,z,h,col,step=.45,post=None,infill='bar'):
        L=hypot(b[0]-a[0],b[1]-a[1])
        with s.at((a[0]+b[0])/2,(a[1]+b[1])/2,z,degrees(atan2(b[1]-a[1],b[0]-a[0]))):
            s.box(post or col,0,0,h-.08,L,.12,.08)
            if infill=='glass':s.box('Glass',0,0,.08,L-.1,.04,h-.2,'tb')
            else:
                s.box(col,0,0,.08,L,.06,.07,'ewt')
                n=max(1,int(L/step))
                for i in range(n):s.box(col,-L/2+(i+.5)*L/n,0,.15,.13,.04,h-.23,'tbew')
            for q in(-1,1):s.box(post or col,q*(L/2-.05),0,0,.1,.1,h-.08,'tb' if infill=='bar' else 'tbn')
def arch(u,z,w,h,n=8):
    R=w/2;return [(u-R,z),(u+R,z)]+[(u+R*cos(pi*i/n),z+h-R+R*sin(pi*i/n)) for i in range(n+1)]
# opening helpers
def win(u,z,w=1.3,h=1.35,**k):
    k.setdefault('mull',(.5,) if w<1.7 else (1/3,2/3));return dict(k='win',r=(u,z,w,h),**k)
def lite(u,z,w=1.1,h=1.2,**k):
    k.setdefault('mull',(.5,));return dict(k='win',r=(u,z,w,h),**k)
def glass(u,z,w,h,**k):return dict(k='glass',r=(u,z,w,h),**k)
def door(u,c,z=.3,w=1.15,h=2.2,**k):return dict(k='door',c=c,r=(u,z,w,h),**k)
def gate(u,c,w=3.2,h=2.5,**k):return dict(k='gate',c=c,r=(u,0,w,h),**k)

"""Small mesh kit: flat shaded solids collected per group and colour, plus box colliders. Metres, Z up."""
from math import *
from collections import defaultdict
from mathutils import Matrix, Vector as V
batches=defaultdict(lambda:[[],[]]); hulls=[]; lamps=[]
state=dict(m=Matrix.Identity(4),s=1)
def reset(s): batches.clear(); hulls.clear(); lamps.clear(); state.update(m=Matrix.Identity(4),s=s)
class at:
    def __init__(o,x=0,y=0,z=0,a=0,tilt=0,k=1): o.m=Matrix.Translation((x,y,z))@Matrix.Rotation(radians(a),4,'Z')@Matrix.Rotation(radians(tilt),4,'X')@Matrix.Scale(k,4)
    def __enter__(o): o.old=state['m']; state['m']=o.old@o.m
    def __exit__(o,*a): state['m']=o.old
GROUP=dict(Paint='Yard',Flora='Yard',Props='Yard',Hall='House',Shop='House',Roof='House',Floor='Inside',Till='Inside',Rack='Inside',Stock='Inside',Lumber='Yard')
def put(g,c,vs,fs):
    B,F=batches[GROUP.get(g,g)+'_'+c]; n=len(B); s=state['s']
    for v in vs:
        p=state['m']@V(v); B.append((p.x*s,p.y,p.z))
    F.extend(tuple(n+i for i in (f if s>0 else reversed(f))) for f in fs)
def hull(name,x,y,w,d,h,z0=0,a=0):
    m=state['m']; p=m@V((x,y,z0+h/2)); k=m.to_scale().x; yaw=degrees(atan2(m[1][0],m[0][0]))+a
    hulls.append(dict(name=name,center=[p.x*state['s'],p.y,p.z],size=[w*k,d*k,h*k],yaw=round(yaw*state['s'],3)))
def box(g,c,x,y,z,w,d,h,b=0,a=0):
    if a:
        with at(x,y,z,a): return box(g,c,0,0,0,w,d,h,b)
    if b and g in('Stock','Props','Rack','Till'): # standing goods: chamfered top, open underside
        b=min(b,w*.45,d*.45,h*.8); q=lambda k,zz:[(x-w/2+k,y-d/2+k,zz),(x+w/2-k,y-d/2+k,zz),(x+w/2-k,y+d/2-k,zz),(x-w/2+k,y+d/2-k,zz)]
        put(g,c,q(0,z-h/2)+q(0,z+h/2-b)+q(b,z+h/2),[(8,9,10,11)]+[(i+k,(i+1)%4+k,(i+1)%4+k+4,i+k+4) for k in(0,4) for i in range(4)]); return
    H=(w/2,d/2,h/2); P=lambda sx,sy,sz:(x+sx,y+sy,z+sz)
    if not b:
        vs=[P(sx*H[0],sy*H[1],sz*H[2]) for sz in(-1,1) for sy in(-1,1) for sx in(-1,1)]
        put(g,c,vs,([] if g in('Stock','Lumber') else [(0,2,3,1)])+[(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]); return
    b=min(b,*(e*.49 for e in H)); vs=[]; ix={}
    for sx in(-1,1):
        for sy in(-1,1):
            for sz in(-1,1):
                for ax in range(3):
                    ix[sx,sy,sz,ax]=len(vs); S=(sx,sy,sz); vs.append(P(*[S[i]*(H[i]-(0 if i==ax else b)) for i in range(3)]))
    fs=[]; R=(-1,1)
    def key(ax,s,u,v): t=[0,0,0]; t[ax]=s; t[(ax+1)%3]=u; t[(ax+2)%3]=v; return tuple(t)
    for ax in range(3):
        for s in R: fs.append([ix[key(ax,s,u,v)+(ax,)] for u,v in((-1,-1),(1,-1),(1,1),(-1,1))])
        p,q=(ax+1)%3,(ax+2)%3
        for u in R:
            for v in R:
                A,B=key(ax,-1,u,v),key(ax,1,u,v); fs.append([ix[A+(p,)],ix[B+(p,)],ix[B+(q,)],ix[A+(q,)]])
    for sx in R:
        for sy in R:
            for sz in R: fs.append([ix[sx,sy,sz,i] for i in range(3)])
    o=V((x,y,z))
    for f in fs:
        a_,b_,c_=(V(vs[i]) for i in f[:3])
        if (b_-a_).cross(c_-a_).dot((a_+b_+c_)/3-o)<0: f.reverse()
    put(g,c,vs,fs)
def ccw(p): return p if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:]+p[:1]))>0 else p[::-1]
def prism(g,c,poly,z0,z1,k=1,bottom=True,ox=0,oy=0,top=True):
    "Vertical extrusion; k scales the top outline around (ox,oy)."
    poly=ccw(list(poly)); n=len(poly); vs=[(x,y,z0) for x,y in poly]+[(ox+(x-ox)*k,oy+(y-oy)*k,z1) for x,y in poly]
    put(g,c,vs,([tuple(range(n,2*n))] if top else [])+([tuple(reversed(range(n)))] if bottom else [])+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
def ring(x,y,r,n=8,a=0): return [(x+r*cos(a+tau*i/n),y+r*sin(a+tau*i/n)) for i in range(n)]
def post(g,c,x,y,z0,z1,r,n=8,k=1,bottom=False,a=.39,top=True): prism(g,c,ring(x,y,r,n,a),z0,z1,k,bottom,x,y,top)
def plate(g,c,poly,y,t,back=False):
    "Outline in x/z, extruded t towards the viewer (-y)."
    with at(0,y,0,0,90): prism(g,c,poly,0,t,1,back)
def tag(g,c,x,y,z,s,w,h):
    'Single quad facing +-x'
    q=[(x,y-w/2,z-h/2),(x,y+w/2,z-h/2),(x,y+w/2,z+h/2),(x,y-w/2,z+h/2)]; put(g,c,q,[(0,1,2,3) if s>0 else (3,2,1,0)])
def rod(g,c,p,q,r=.014): cyl(g,c,p,q,r,3,None,False)
def cyl(g,c,p,q,r,n=8,r2=None,caps=True):
    p,q=V(p),V(q); d=(q-p).normalized(); R=d.to_track_quat('Z','Y').to_matrix(); r2=r if r2 is None else r2
    vs=[p+R@V((r*cos(tau*i/n),r*sin(tau*i/n),0)) for i in range(n)]+[q+R@V((r2*cos(tau*i/n),r2*sin(tau*i/n),0)) for i in range(n)]
    put(g,c,vs,([tuple(reversed(range(n))),tuple(range(n,2*n))] if caps else [])+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
def flat(g,c,poly,z): put(g,c,[(x,y,z) for x,y in ccw(list(poly))],[tuple(range(len(poly)))])
def R(x0,x1,y0,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def area(p): return abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:]+p[:1])))/2
def cut(p,a,b,sign):
    "Part of convex p left (sign=1) or right of line a-b."
    f=lambda q:sign*((b[0]-a[0])*(q[1]-a[1])-(b[1]-a[1])*(q[0]-a[0])); o=[]
    for u,v in zip(p,p[1:]+p[:1]):
        fu,fv=f(u),f(v)
        if fu>=0:o.append(u)
        if fu*fv<0: t=fu/(fu-fv); o.append((u[0]+t*(v[0]-u[0]),u[1]+t*(v[1]-u[1])))
    return o
def clip(p,q):
    q=ccw(list(q))
    for a,b in zip(q,q[1:]+q[:1]):
        p=cut(p,a,b,1)
        if len(p)<3:return []
    return p if area(p)>1e-5 else []
def sub(polys,q):
    q=ccw(list(q)); out=[]
    for p in polys:
        if not clip(p,q): out.append(p); continue
        rest=p
        for a,b in zip(q,q[1:]+q[:1]):
            o=cut(rest,a,b,-1)
            if len(o)>2 and area(o)>1e-4: out.append(o)
            rest=cut(rest,a,b,1)
            if len(rest)<3:break
    return out
def minus(p,qs):
    ps=[p]
    for q in qs: ps=sub(ps,q)
    return ps

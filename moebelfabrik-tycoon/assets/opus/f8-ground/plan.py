"""F8 ground: where the six yards lie, what stays fixed around them, how the height changes. Blender metres, +Z up, +Y north."""
import json,sys
import numpy as np
from pathlib import Path
from math import sin,cos,radians
root=Path(__file__).resolve().parent; assets=root.parents[1]
net=json.loads((assets/'wm01/network.json').read_text())
SHIFT=dict(West=10,Heide=1,Hang=10,Au=10,Muehle=10,Sued=-4)     # docs/plan/F8-hof.md: the origin moves that far along the yard's own north
X0,X1,Y0,Y1=-50.,50.,-55.,57.                                   # new yard around the new origin
R=24.                                                           # width of the slope
GONE=(30,82)                                                    # houses of Sued that go
VILLA=dict(West=(63.6,54.3,0),Heide=(89.3,60.4,3),Hang=(82,43.6,3),Au=(28.7,75.6,0),Muehle=(-128.7,-1,1),Sued=(-48.4,141.9,0))
LOTS={n:(x,y,a) for n,x,y,a in net['lots']}
class Yard:
    def __init__(s,n):
        x,y,a=LOTS[n]; s.name=n; s.yaw=a; s.c,s.s=cos(radians(a)),sin(radians(a)); d=SHIFT[n]
        s.ox,s.oy=x-d*s.s,y+d*s.c; s.z=.028*y                   # the height stays the one of the OLD origin
    def world(s,p): p=np.asarray(p,float); u,v=p[...,0],p[...,1]; return np.stack([s.ox+u*s.c-v*s.s,s.oy+u*s.s+v*s.c],-1)
    def local(s,p): p=np.asarray(p,float); u,v=p[...,0]-s.ox,p[...,1]-s.oy; return np.stack([u*s.c+v*s.s,-u*s.s+v*s.c],-1)
    def nearest(s,q): return np.stack([np.clip(q[...,0],X0,X1),np.clip(q[...,1],Y0,Y1)],-1)
    def outside(s,p):
        """Distance to the new yard, 0 inside."""
        q=s.local(p); return np.linalg.norm(q-s.nearest(q),axis=-1)
YARDS={n:Yard(n) for n in SHIFT}
def segdist(p,a,b):
    a,b=np.asarray(a,float),np.asarray(b,float); d=b-a; t=np.clip(((p-a)@d)/max(d@d,1e-12),0,1); return np.linalg.norm(p-a-t[...,None]*d,axis=-1)
def rectdist(p,x,y,a,w,d,cx=0,cy=0):
    c,s=cos(radians(a)),sin(radians(a)); u,v=p[...,0]-x,p[...,1]-y; q=np.stack([np.abs(u*c+v*s-cx)-w/2,np.abs(-u*s+v*c-cy)-d/2],-1); return np.linalg.norm(np.maximum(q,0),axis=-1)
ROADS=[np.array(l) for l in net['roads']]; HALF=[3.75 if i<3 else 3.15 for i in range(len(ROADS))]
BULBS=[ROADS[i][j] for i,j in[(0,-1),(2,0),(2,-1),(10,-1),(11,-1),(12,-1),(13,-1)]]
def road(p):
    """Distance to the edge of the asphalt of the streets, negative on it. No driveways."""
    d=np.full(p.shape[:-1],1e9)
    for l,h in zip(ROADS,HALF):
        for a,b in zip(l,l[1:]): d=np.minimum(d,segdist(p,a,b)-h)
    for b in BULBS: d=np.minimum(d,np.linalg.norm(p-b,axis=-1)-9)
    return d
def parcel(k): return (59,45) if k=='factory' else (23,21)
size=parcel
def river(p): return np.abs(p[...,1]-(-251+9*np.sin(p[...,0]/48)+4*np.cos(p[...,0]/21)))-6
def onroad(x,y):
    p=np.array([x,y]); best=None
    for l in ROADS:
        for a,b in zip(l,l[1:]):
            d=b-a; t=np.clip((p-a)@d/max(d@d,1e-12),0,1); q=a+t*d; e=np.linalg.norm(p-q)
            if best is None or e<best[0]: best=(e,q)
    return best[1]
RAMPS=[]                                                        # front path of every house to the street
for i,(k,x,y,a) in enumerate(net['sites']):
    w,d=size(k); c,s=cos(radians(a)),sin(radians(a)); f=np.array([x+d/2*s,y-d/2*c]); RAMPS.append((f,onroad(*f),3.7 if k=='factory' else 1.65))
def fixed(y,p):
    """Distance to everything that keeps its height around yard y."""
    d=np.maximum(0,road(p)-2.2); d=np.minimum(d,np.maximum(0,river(p)-.5))
    for i,(k,x,yy,a) in enumerate(net['sites']):
        if i in GONE: continue
        w,h=size(k); d=np.minimum(d,rectdist(p,x,yy,a,w,h)); f,e,r=RAMPS[i]; d=np.minimum(d,np.maximum(0,segdist(p,f,e)-r-2.2))
    for n in('Market','Dealer'): x,yy,a=LOTS[n]; d=np.minimum(d,rectdist(p,x,yy,a,100,90))
    for n,o in YARDS.items():
        if n!=y.name: d=np.minimum(d,o.outside(p))
    return d
def smooth(t): t=np.clip(t,0,1); return t*t*(3-2*t)
def weight(y,p):
    """1 at the yard, 0 where nothing changes, no kink at either end."""
    a=y.outside(p); f=np.minimum(fixed(y,p),np.maximum(0,R-a)); return np.where(a<=0,1.,1-smooth(a/np.maximum(a+f,1e-9)))
# ---------- The mouths of streets that change: Sued gets one of 12 m, two house drives go
def solve(f,a,b):
    for _ in range(60):
        m=(a+b)/2
        if (f(a)<0)!=(f(m)<0): b=m
        else: a=m
    return (a+b)/2
class Gate:
    def __init__(s,y,half=6.,r=4.,out=2.5):
        s.y,s.h,s.r=y,half,r; rd=lambda u,v: float(road(y.world((u,v)))); s.c=[]
        for sx in(-1,1): u=24+sx*(half+r); s.c.append(np.array((u,solve(lambda v: rd(u,v)-r,Y0,Y0-9))))
        s.top=[(24-4,Y0),(24-half,Y0-out),(24+half,Y0-out),(24+4,Y0)]
    def near(s,p): return (s.y.local(p)[...,1]>Y0-14)&(road(p+np.array((-s.y.s,s.y.c))*.02)>road(p)) # this side of the street only
    def box(s,p): q=s.y.local(p); m=(np.abs(q[...,0]-24)<s.h+s.r+1.2)&(q[...,1]<Y0+.01)&(q[...,1]>Y0-14); m[m]=s.near(p[m]); return m
    def drive(s,p):
        """Signed distance to the asphalt."""
        q=s.y.local(p); d=road(p); u,v=q[...,0]-24,q[...,1]; L=np.where(u<0,Y0-s.c[0][1],Y0-s.c[1][1])
        half=4+(s.h-4)*np.clip((Y0-v)/L,0,1); d=np.minimum(d,np.where(v>s.c[0][1]-9,np.maximum((np.abs(u)-half)*np.where(Y0-v<L,L/np.hypot(L,s.h-4),1),v-Y0),1e9))
        for c,sx in zip(s.c,(-1,1)):
            w=q-c; a=np.linalg.norm(w,axis=-1); e=s.foot(c); inside=(w[...,0]*sx<=0)&(np.abs(w[...,0])<=s.r)&(w[...,1]<=0)&(a<s.r*1.42)&(np.cross(np.append(e-c,0),np.concatenate([w,np.zeros(w.shape[:-1]+(1,))],-1))[...,2]*sx<=0)
            d=np.where(inside,np.minimum(d,s.r-a),d)
        return d
    def foot(s,c):
        """Where the fillet meets the street."""
        g=[float(road(s.y.world(c+e))-road(s.y.world(c-e))) for e in(np.array((.01,0)),np.array((0,.01)))]; g=np.array(g)/np.linalg.norm(g); return c-g*s.r
    def lines(s,d):
        out=[]
        for c,sx in zip(s.c,(-1,1)):
            a,b=np.array((24+sx*4,Y0)),np.array((24+sx*s.h,c[1])); n=np.array((b-a)[::-1]*(1,-1)); n=n/np.linalg.norm(n); n=n if n[0]*sx>0 else -n
            # the offset of the slanted piece, cut at the yard
            a2,b2=a+n*d,np.array((24+sx*(s.h+d),c[1])); t=(Y0-a2[1])/(b2[1]-a2[1]); p=[a2+(b2-a2)*t] if d else [a]
            e=s.foot(c)-c; t0,t1=(np.pi if sx>0 else 0),np.arctan2(e[1],e[0]); t1=t1+2*np.pi if sx>0 and t1<0 else t1
            t0=np.pi if sx>0 else 0.; p+= [c+(s.r-d)*np.array((np.cos(t),np.sin(t))) for t in np.linspace(t0,t1,7)]
            out.append(s.y.world(np.array(p)))
        return out
class Closed:
    """A house drive that is gone, the street runs through."""
    def __init__(s,i): s.f,s.e,s.r=RAMPS[i]; k,x,y,a=net['sites'][i]; s.site=(x,y,a,*size(k))
    def near(s,p): return (p-s.e)@(s.f-s.e)>0 # this side of the street only
    def box(s,p): return (segdist(p,s.f,s.e)<s.r+4+1.6)&s.near(p)
    def drive(s,p): return road(p)
    def lines(s,d): return [None]
SU=YARDS['Sued']; MOUTHS=dict(Sued=[Gate(SU),Closed(30),Closed(82)])

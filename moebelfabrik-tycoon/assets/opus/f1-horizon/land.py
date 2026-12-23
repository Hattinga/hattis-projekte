"""F1 horizon: layout, height field and helpers. Blender metres, +Z up, +Y north."""
from math import *
from random import Random
from mathutils import Vector as V, noise
FX,FS,FN=392,-288,272            # frozen rectangle: old ground stays exactly as it is
BUMP=(-8,64,312)                 # frozen extension round the villa of Heide
EX,ES,EN=390,-286,270            # fence and wall line, 2 m inside of the frozen ground
def frozen(x,y,e=.02): return abs(x)<=FX+e and y>=FS-e and (y<=FN+e or BUMP[0]-e<=x<=BUMP[1]+e and y<=BUMP[2]+e)
FENCE=[(-EX,ES),(EX,ES),(EX,EN),(62,EN),(62,310),(-6,310),(-6,EN),(-EX,EN)]
def chaikin(p,k=3):
    for _ in range(k): p=[p[0]]+[(a+(c-a)*s,b+(d-b)*s) for (a,b),(c,d) in zip(p,p[1:]) for s in(.25,.75)]+[p[-1]]
    return p
# Three roads to the city, each starts in a turning circle that exists, and an avenue that joins them.
ROADS=dict(A=chaikin([(75,224),(78,250),(78,300),(74,345),(62,392),(60,470)]),
           B=chaikin([(377,49),(396,48.5),(424,48),(441,70),(438,140),(424,220),(396,290),(340,345),(300,392),(290,470)]),
           C=chaikin([(-355,99),(-372,107),(-392,113),(-424,122),(-438,160),(-430,230),(-392,290),(-300,345),(-215,392),(-200,470)]),
           D=chaikin([(-215,392),(-100,398),(62,392),(190,398),(300,392)]))
CITY=[(-285,272),(372,272),(455,420),(600,900),(-520,900),(-370,420)]
def river(x): return -251+9*sin(x/48)+4*cos(x/21)
def seg(px,py,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]; t=max(0,min(1,((px-a[0])*dx+(py-a[1])*dy)/(dx*dx+dy*dy))); return hypot(px-a[0]-dx*t,py-a[1]-dy*t)
def line_dist(x,y,l): return min(seg(x,y,a,b) for a,b in zip(l,l[1:]))
def inside(x,y,p):
    r=False
    for (a,b),(c,d) in zip(p,p[1:]+p[:1]):
        if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a: r=not r
    return r
def poly_dist(x,y,p): return 0 if inside(x,y,p) else line_dist(x,y,p+p[:1])
def S(t): t=max(0,min(1,t)); return t*t*(3-2*t)
def fbm(x,y,w,s=0,o=2): return sum(noise.noise(V((x/w*2**i,y/w*2**i,s+i*7.3)))/2**i for i in range(o))
def along(l,s):
    for a,b in zip(l,l[1:]):
        d=dist(a,b)
        if s<=d or b is l[-1]: t=s/d; return a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,(b[0]-a[0])/d,(b[1]-a[1])/d
        s-=d
def crossing(l):
    """First point of a road on the wall line, and the length up to there."""
    s=0
    while True:
        x,y,u,v=along(l,s)
        if abs(x)>EX or y>EN: return s
        s+=.05
# Sites: front line 1 m before the wall line, straight compound W wide and L long.
W,L=15.,30.
SITES={}
for k in 'ABC':
    s=crossing(ROADS[k])-1.2; x,y,u,v=along(ROADS[k],s); x2,y2,_,_=along(ROADS[k],s+L*.8)
    n=hypot(x2-x,y2-y); a=dict(A=(0,1),B=(1,0)).get(k,((x2-x)/n,(y2-y)/n)); SITES[k]=(x,y,a[0],a[1],s)
def site_xy(k,s,t):
    """s along the road towards the city, t to the right."""
    x,y,u,v,_=SITES[k]; return x+u*s+v*t,y+v*s-u*t
def base(x,y):
    z=.028*y
    if y>272: z+=(10-z)*S((y-272)/70)
    if y<-219: z=max(z,.028*-245)-min(1,(-y-219)/11)*1.8
    return z
def open_dist(x,y):
    dx=max(0,abs(x)-FX); dy=max(0,y-FN,FS-y); d=[hypot(dx,dy),poly_dist(x,y,CITY)]
    if y<-60: d.append(max(0,abs(y-river(x))-13)+max(0,abs(x)-520)*.9)
    if y>0: d+=[max(0,line_dist(x,y,ROADS[k])-10) for k in 'ABC']
    for k in SITES: d.append(max(0,seg(x,y,site_xy(k,0,0),site_xy(k,L+6,0))-17))
    m=min(d); k=14
    return max(0,-k*log(sum(exp(-(q-m)/k) for q in d))+m) if m>0 else 0
def height(x,y):
    d=open_dist(x,y)
    a=36*S(d/170)*(.62+.85*max(-.6,fbm(x,y,210,1)))+62*S((d-130)/260)*(.62+.95*max(-.6,fbm(x,y,330,5)))
    return base(x,y)+a+1.8*fbm(x,y,48,9)*S(d/50)
def wood(x,y):
    """Forest mask: above 0 there are trees, the value is the density."""
    return fbm(x,y,120,21)+.35*fbm(x,y,38,33)

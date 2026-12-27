"""F8 yard: the shared numbers. strassennetz.json is the only source for roads, islands and marks. Metres in the yard, x east, y north."""
import json
from math import sin,cos,pi,hypot
from pathlib import Path
here=Path(__file__).resolve().parent; P=here.parents[2]
N=json.loads((P/'docs/plan/f8-hof/strassennetz.json').read_text(encoding='utf8'))
HOF,ASP=N['hof'],N['asphalt']; TOR=HOF['tor']; KW=N['markierung']['bordstein']['breite']
FY0,FY1,FX=HOF['y0']+.4,HOF['y1']-.4,HOF['x1']                       # the fence stands 0.4 m inside, as it did before
ISL={i['name']:i for i in N['inseln']}
PADS={'H1':(-39,-7,-11,15),'H2':(4,36,28,48),'H3':(-39,-7,28,48),'H4':(4,36,-3,17),'Z':(11,37,-27,-14),'K':(-14,2,-36,-24)}  # footprints of the buildings
# Heights. In the game already: dirt .010, tracks .016, hall floors .025, floors of storage and market .040
Z=dict(asphalt=.022,patch=.030,line=.040,kerb=.030,pave=.030,joint=.038,line2=.046,path=.046,hall=.0175,store=.030)
def inrr(x,y,x0,x1,y0,y1,r,e=0):
    """Signed test: inside a rectangle with corner radii r=(SW,SO,NO,NW), grown by e."""
    if not(x0-e<=x<=x1+e and y0-e<=y<=y1+e): return False
    for (cx,sx),(cy,sy),q in(((x0,1),(y0,1),r[0]),((x1,-1),(y0,1),r[1]),((x1,-1),(y1,-1),r[2]),((x0,1),(y1,-1),r[3])):
        a,b=cx+sx*q,cy+sy*q
        if (x-a)*sx<0 and (y-b)*sy<0 and hypot(x-a,y-b)>q+e: return False
    return True
def ring(x0,x1,y0,y1,r,e=0,seg=1.1):
    """Outline, counter-clockwise, grown by e. The corner points stay on the same angles for every e."""
    out=[]
    for a,b,q,t in((x0+r[0],y0+r[0],r[0],pi),(x1-r[1],y0+r[1],r[1],1.5*pi),(x1-r[2],y1-r[2],r[2],0),(x0+r[3],y1-r[3],r[3],.5*pi)):
        n=max(2,round(q*pi/2/seg)) if q>.05 else 0
        if not n: out.append((a+e*(1 if t in(1.5*pi,0) else -1),b+e*(1 if t in(0,.5*pi) else -1))); continue
        for i in range(n+1): w=t+pi/2*i/n; out.append((a+(q+e)*cos(w),b+(q+e)*sin(w)))
    return out
def isle(n): i=ISL[n]; r=i['radius']; return i['x0'],i['x1'],i['y0'],i['y1'],(r['SW'],r['SO'],r['NO'],r['NW'])
OUTER=(ASP['x0'],ASP['x1'],ASP['y0'],ASP['y1'],(ASP['eckradius'],)*4)
def throat(x,y,e=0): return TOR['x0']-e<=x<=TOR['x1']+e and TOR['y']<=y<=ASP['y0']+1
def road(x,y,e=0):
    """Can be driven on: asphalt without the islands. e>0 keeps that distance from every kerb."""
    if not(inrr(x,y,*OUTER,-e) or throat(x,y,-e)): return False
    return not any(inrr(x,y,*isle(n),e) for n in ISL)
def region(x,y):
    for k,(a,b,c,d) in PADS.items():
        if a<x<b and c<y<d: return 'store' if k in'ZK' else 'hall'
    for n in ISL:
        if inrr(x,y,*isle(n)): return 'pave' if inrr(x,y,*isle(n),-KW) else 'kerb'
    if inrr(x,y,*OUTER) or throat(x,y):
        return 'area' if any(f['x0']<x<f['x1'] and f['y0']<y<f['y1'] for f in N['flaechen']) else 'asphalt'
    return 'kerb' if inrr(x,y,*OUTER,KW) or throat(x,y,KW) else 'pave'
# Places the game code uses (docs/plan/F8-hof.md)
STAFF=[(-36.6,-43.2+2.7*i,90) for i in range(5)]; GUEST=[(-12.6,-42.7,0),(-9.9,-42.7,180),(-2,-42.7,0),(.6,-42.7,180)]
BUTTONS=dict(Base=(-24,-12.3),Front=(-26.5,-12.3),FrontGlass=(-33,-12.3),Safety=(-7.9,-12.3),Lines=(-26,-27),Plants=(-38.3,-26.4),Statue=(-34.6,-28),Pickup=(-28.4,-31.5),Van=(-23.9,-31.5),Truck=(-19.4,-30.8),
 H2Base=(20,26.8),H3Base=(-23,26.8),H4Base=(20,-4.2),ZBase=(20,-15),KBase=(-6,-28),WoodRack=(38.85,32.5),TruckBig=(37.9,29.3),Lift=(38.75,34.2),DriverTruck=(46.4,-31.6),Dock1=(17.5,-29.6),Dock2=(30.5,-29.6),
 Yard=(12,-32),Posts=(38,-29),Fence=(-6,-30))
SIGN=(3.0,9.0,-55,-53.2)                                             # the board with the company name, built by code

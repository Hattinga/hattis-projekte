"""Town plan: local metres, north +Y. Streets are sampled as continuous centre lines."""
from shapely import LineString,Point,Polygon,union_all
from math import *
from random import Random
rng=Random(550)
lots=[('West',-181,114,-12),('Heide',-32,205,18),('Hang',144,151,-32),
      ('Au',-291,-171,89),('Muehle',-45,-142,165),('Sued',222,-83,-107),
      ('Market',-335,-55,90),('Dealer',308,156,0)]
def curve(points,k=3):
    for _ in range(k):
        points=[points[0]]+[(x+(u-x)*s,y+(v-y)*s) for (x,y),(u,v) in zip(points,points[1:]) for s in (.25,.75)]+[points[-1]]
    return LineString(points)
roads=[curve([(-275,-55),(-230,-55),(-125,-18),(-45,-21),(35,-4),(110,18),(198,8),(253,37),(332,59),(377,49)])]
def hit(i,x):
    return roads[i].intersection(LineString([(x,-300),(x,300)])).coords[0]
roads.append(curve([hit(0,-255),(-235,32),(-164,32),(-102,43),(-84,122),(-27,146),(68,120),(96,58),(170,58),hit(0,249)]))
roads.append(curve([(-211,-210),(-207,-118),(-161,-79),(-53,-63),(8,-52),(84,-85),(162,-140),(274,-196),(351,-187)]))
roads.extend([curve([hit(2,-203),(-188,-57),hit(0,-182)]),
              curve([hit(0,-110),(-119,12),hit(1,-137)]),
              curve([hit(2,-87),hit(0,-78)]),
              curve([hit(0,-28),(-36,85),hit(1,-77)]),
              curve([hit(2,34),(15,-23),hit(0,14)]),
              curve([hit(1,38),(33,74),(54,50),hit(0,60)]),
              curve([hit(2,136),(160,-56),hit(0,152)]),
              curve([hit(0,290),(282,-40),(321,-90),(347,-93)]),
              curve([hit(1,-231),(-264,58),(-313,62),(-355,99)]),
              curve([hit(1,80),(61,177),(75,224)]),
              curve([hit(2,-142),(-146,-131),(-174,-175)])])
paved=[];ramps=[];gates={};sites=[];safe=[]
def transform(x,y,a,u,v):
    c,s=cos(radians(a)),sin(radians(a))
    return (x+u*c-v*s,y+u*s+v*c)
def parcel(x,y,a,w,d):
    return Polygon([transform(x,y,a,u*w/2,v*d/2) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]])
network=union_all(roads)
for name,x,y,a in lots:
    trade=name in ('Market','Dealer')
    p=parcel(x,y,a,100,90)
    print(name,round(p.distance(network),2))
    assert p.distance(network)>6 and all(not p.intersects(q) for q in paved),name
    paved.append(p)
    g=transform(x,y,a,0 if trade else 24,-45)
    ray=LineString([g,transform(x,y,a,0 if trade else 24,-180)])
    hits=[pp for l in roads for pp in [l.intersection(ray)] if pp.geom_type=='Point' and not pp.is_empty]
    end=min(hits,key=lambda pp:pp.distance(Point(g))).coords[0] if hits else network.interpolate(network.project(Point(g))).coords[0]
    if name=='Market':end=(-275,-55)
    gates[name]=(g,end)
    ramps.append(LineString([g,end]).buffer(6 if trade else 4,cap_style='flat'))
bulbs=[Point(roads[i].coords[j]).buffer(9) for i,j in [(0,-1),(2,0),(2,-1),(10,-1),(11,-1),(12,-1),(13,-1)]]
raw=union_all([l.buffer(3.75 if i<3 else 3.15,quad_segs=6) for i,l in enumerate(roads)]+bulbs)
assert all(not p.intersects(raw) for p in paved)
# Grow blocks from actual street tangents and keep each front path independent.
def add(i,d,s,k,setback):
    l=roads[i];p=l.interpolate(d)
    m,n=l.interpolate(d-2),l.interpolate(d+2)
    a=degrees(atan2(n.y-m.y,n.x-m.x))+(180 if s<0 else 0)
    w,depth=(59,45) if k=='factory' else (23,21)
    x,y=transform(p.x,p.y,a,0,depth/2+setback)
    site=parcel(x,y,a,w,depth)
    if site.distance(raw)<2.8 or site.bounds[1]<-218 or site.bounds[3]>265 or max(abs(site.bounds[0]),abs(site.bounds[2]))>386:return False
    if any(site.distance(q)<1.2 for q in paved+ramps):return False
    link=LineString([transform(x,y,a,0,-depth/2),p]).buffer(3.7 if k=='factory' else 1.65,cap_style='flat')
    if any(link.intersects(q) for q in paved):return False
    sites.append((k,x,y,a));paved.append(site);ramps.append(link);return True
for k,i,d,s in [('church',0,276,1),('tower',1,465,-1)]:
    assert any(add(i,d+j,s,k,10) for j in range(0,145,5))
for i in [11,10,2,1,0,13,9,12]:
    for s in (1,-1):
        if any(add(i,d,s,'factory',12) for d in range(38,int(roads[i].length)-20,9)):break
for i in [0,6,8,7,1,2,3,4,5,9,10,11,12,13]:
    for s in (1,-1):
        d=rng.uniform(13,23)
        while d<roads[i].length-9:
            k='shop' if i in (0,6,7,8) and rng.random()<.54 else 'home'
            d+=rng.uniform(24.4,28.5) if add(i,d,s,k,rng.uniform(8.6,13)) else 3.1
print('buildings',len(sites),'gates',gates)




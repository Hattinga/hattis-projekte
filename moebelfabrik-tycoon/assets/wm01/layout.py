"""WM-01 civil geometry, Python 3.11 + Shapely 2.1 / GEOS 3.13."""
from shapely import box,LineString,Point,union_all,constrained_delaunay_triangles as cdt,orient_polygons
from math import *
import json,random,tempfile
from pathlib import Path
rng=random.Random(301)
from districts import lots,roads,ramps,gates,sites,paved,raw,safe
land=union_all(paved)
aprons=union_all(ramps)
drive=raw.union(aprons).buffer(4,quad_segs=6).buffer(-4,quad_segs=6).difference(land)
walk=drive.buffer(1.95,quad_segs=3).difference(land).difference(drive)
curb=drive.buffer(.21,quad_segs=2).intersection(walk)
outer=box(-560,-408,560,528)
grass=outer.difference(union_all([drive,walk,land]))
river=LineString([(x,-251+9*sin(x/48)+4*cos(x/21)) for x in range(-580,581,8)])
water=river.buffer(6).intersection(outer)
bank=river.buffer(10).intersection(outer).difference(water)
grass=grass.difference(water.union(bank))
from relief import terrain
h=terrain(river,drive)
level=h
def parts(g):
    if g.is_empty:return
    if g.geom_type=='Polygon':
        if g.area>1e-8:yield g
    elif hasattr(g,'geoms'):
        for p in g.geoms:yield from parts(p)
layers=[];area=0
def emit(tag,g,step=16,rise=0):
    global area
    if g.is_empty:return
    count=0;total=0
    x0,y0,x1,y1=g.bounds
    for i in range(floor(x0/step),ceil(x1/step)):
        strip=g.intersection(box(i*step,-600,(i+1)*step,600))
        if strip.is_empty:continue
        for j in range(floor(strip.bounds[1]/step),ceil(strip.bounds[3]/step)):
            cell=strip.intersection(box(i*step,j*step,(i+1)*step,(j+1)*step))
            vs=[];fs=[];index={}
            def vert(x,y):
                pt=(round(x,5),round(y,5))
                if pt not in index:
                    index[pt]=len(vs)
                    vs.append((*pt,round(level(*pt)+rise,5)))
                return index[pt]
            for p in parts(cell):
                total+=p.area
                for tr in cdt(p).geoms:
                    co=list(tr.exterior.coords)[:3]
                    ids=[vert(*xy) for xy in co]
                    if len(set(ids))<3:continue
                    a,b,c=[vs[n] for n in ids]
                    cross=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
                    if abs(cross)>1e-10:fs.append(ids if cross>0 else ids[::-1])
            if fs:
                layers.append((tag,vs,fs));count+=len(fs)
    print(tag,count,round(total,3))
    assert abs(total-g.area)<.01
    area+=total
# Identical grid for adjoining surfaces, including sidewalks and apron cuts.
for tag,g in [('Asphalt',drive),('Curb',curb),('Walk',walk.difference(curb)),('Yard',union_all(paved[:8])),('Paving',union_all(paved[8:])),('Meadow',grass),('Shingle',bank),('Water',water)]:
    emit(tag,g,8)
assert abs(area-outer.area)<.05
for name,(g,end) in gates.items():
    line=LineString([g,end])
    assert line.difference(drive.buffer(.001)).length<.001,name
# No lane dashes over junctions, shop entries or bends in a turn.
marks=[];lights=[]
for i,l in enumerate(roads):
    for j in range(8,int(l.length)-5,7):
        a,b=[l.interpolate(j+t) for t in (-1.45,1.45)]
        p=l.interpolate(j)
        if min(p.distance(o) for o in roads if o!=l)<9 or p.distance(aprons)<2:continue
        if i<3:marks.append((a.coords[0],b.coords[0]))
        if j%35==8:
            safe.append((p.x,p.y,level(p.x,p.y),atan2(b.y-a.y,b.x-a.x)))
    for j in range(14,int(l.length)-4,34):
        a,b=[l.interpolate(j+t) for t in (-1,1)]
        t=atan2(b.y-a.y,b.x-a.x)
        for s in (1,-1):
            p=Point(a.x-s*sin(t)*4.65,a.y+s*cos(t)*4.65)
            if walk.contains(p.buffer(.32)) and p.distance(aprons)>3 and min(p.distance(o) for o in roads if o!=l)>9:
                lights.append((p.x,p.y,level(p.x,p.y),t-s*pi/2));break
trees=[];rocks=[];centers=[]
from shapely import prepare
prepare(grass)
for _ in range(3400):
    x=rng.uniform(-515,515);y=rng.uniform(-375,365)
    if abs(x)<377 and -220<y<225 and rng.random()<.24:continue
    p=Point(x,y)
    if not grass.contains(p.buffer(3,quad_segs=2)):continue
    if any((u-x)**2+(v-y)**2<32 for u,v in centers):continue
    centers.append((x,y));trees.append((x,y,level(x,y),rng.uniform(5,12),int(abs(y)>219 or abs(x)>375 or rng.random()<.25)))
for _ in range(200):
    p=river.interpolate(rng.random()*river.length)
    x,y=p.x,p.y+rng.choice([-1,1])*rng.uniform(5,11)
    rocks.append((x,y,h(x,y),rng.uniform(.4,1.7)))
details=[]
for _ in range(5800):
    x,y=rng.uniform(-394,394),rng.uniform(-284,312)
    if not grass.contains(Point(x,y).buffer(2.2,quad_segs=3)):continue
    details.append((x,y,h(x,y),rng.randrange(10)))
data=dict(lots=lots,sites=sites,gates=gates,roads=[list(l.coords) for l in roads],safe=safe,lights=lights,marks=marks,trees=trees,rocks=rocks,area=area,layers=layers,details=details)
print(len(sites),len(trees),len(lights),len(safe))
Path(tempfile.gettempdir(),'wm01.json').write_text(json.dumps(data))






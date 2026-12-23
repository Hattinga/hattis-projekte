"""Independent checks for the built surfaces, road links and expansion pads."""
from collections import Counter,defaultdict
from math import hypot,dist
import json,tempfile,heapq
from pathlib import Path
from campus import EXPANSION
from shapely import box,LineString,Point
from districts import paved,lots,roads,gates,parcel,transform
d=json.loads(Path(tempfile.gettempdir(),'wm01.json').read_text())
assert len(d['sites'])>=80
area=0;worst=0;heights={}; edges=Counter()
for tag,verts,faces in d['layers']:
    for x,y,z in verts:
        assert heights.setdefault((x,y),z)==z
    for i,j,k in faces:
        a,b,c=verts[i],verts[j],verts[k]
        x,y,z=[v-u for u,v in zip(a,b)]
        l,m,n=[v-u for u,v in zip(a,c)]
        det=x*m-l*y
        assert det>0
        area+=det/2
        for p,q in ((a,b),(b,c),(c,a)):edges[tuple(sorted((tuple(p),tuple(q))))]+=1
        if tag=='Asphalt' and det>.01:
            worst=max(worst,hypot(m*z-y*n,x*n-l*z)/det)
assert abs(area-1120*936)<.1
assert worst<.105
from skyline import skyline
lots_city=[]
def foundation(zone,x,y,z,yaw):
    lots_city.append(parcel(x,y,yaw,29,28))
skyline(foundation,lambda *a:None,lambda *a:None)
assert len(lots_city)==68
from shapely import STRtree,Polygon
city=STRtree(lots_city)
checked=set()
for tag,verts,faces in d['layers']:
    if max(v[1] for v in verts)<345:continue
    for f in faces:
        pts=[verts[i] for i in f]
        touched=city.query(Polygon([p[:2] for p in pts]),predicate='intersects')
        if len(touched):
            assert all(abs(p[2]-10)<.00001 for p in pts),pts
            checked.update(touched)
assert len(checked)==68
seams=[(a,b) for (a,b),v in edges.items() if v==1 and not (a[0]==b[0] and abs(a[0])==560 or a[1]==b[1] and a[1] in (-408,528))]
print('area, interior single edges, longest, asphalt peak',area,len(seams),max([dist(a,b) for a,b in seams] or [0]),worst)
assert not seams
pads=[box(x-w/2,y-h/2,x+w/2,y+h/2) for x,y,w,h in [(-23,2,32,26),*EXPANSION.values()]]
for i,p in enumerate(pads):
    assert box(-50,-45,50,45).contains(p)
    assert all(not q.intersects(p) for q in pads[:i])
    assert not p.intersects(box(22.47,-45,25.53,-30.05))
for idx,(name,x,y,a) in enumerate(lots):
    g,end=gates[name]
    assert dist(g,transform(x,y,a,0 if idx>=6 else 24,-45))<.001
    assert min(l.distance(Point(end)) for l in roads)<.001
    if idx<6:
        assert all(paved[idx].contains(parcel(*transform(x,y,a,px,py),a,w,h)) for px,py,w,h in EXPANSION.values())
# Split at junction projections even where a rounded road ends on another polyline.
graph=defaultdict(dict)
def key(p):return tuple(round(x,4) for x in p)
def link(p,q,cost):
    graph[key(p)][key(q)]=cost;graph[key(q)][key(p)]=cost
nodes=[p for l in roads for p in (l.coords[0],l.coords[-1])]+[end for g,end in gates.values()]
for i,l in enumerate(roads):
    for other in roads[:i]:
        hit=l.intersection(other)
        if not hit.is_empty and hit.geom_type=='Point':nodes.append(hit.coords[0])
    cuts=sorted((l.project(Point(p)),p) for p in nodes if l.distance(Point(p))<.001)
    for (s,p),(t,q) in zip(cuts,cuts[1:]):link(p,q,t-s)
for g,end in gates.values():link(g,end,dist(g,end))
routes={}
for name,x,y,a in lots[:6]:
    queue=[(0,key(gates[name][0]))];seen={}
    while queue:
        cost,n=heapq.heappop(queue)
        if n in seen:continue
        seen[n]=cost
        for q,w in graph[n].items():heapq.heappush(queue,(cost+w,q))
    routes[name]=[round(seen[key(gates[o][0])],1) for o in ('Market','Dealer')]
print(routes)
Path('audit.json').write_text(json.dumps(dict(area=area,unpairedEdges=len(seams),asphaltPeak=worst,buildings=Counter(k for k,*_ in d['sites']),trees=len(d['trees']),details=Counter('shrubs' if k<6 else 'stones' if k<8 else 'grass' for *_,k in d['details']),gateMetres=routes),indent=2))



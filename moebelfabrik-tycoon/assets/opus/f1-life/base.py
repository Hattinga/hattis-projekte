"""Shared base: the trade kit (read only) with a small palette, cells, ground height and draped surfaces."""
import bpy,sys,json,random
from pathlib import Path
from math import *
sys.dont_write_bytecode=True
here=Path(__file__).parent; A=here.parents[1]
sys.path.insert(0,str(A/'opus'/'trade'))
import mesh
from mesh import at,V
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
net=json.loads((A/'wm01/network.json').read_text())
INK,STEEL,ZINC,CREAM='202D38','374853','91A1A7','E6E2D6'
OAK,WOOD,GRAIN,GOLD='DDAA68','C08A52','9A6238','F2B22E'
LEAF,LIME,RED,PETROL,BLUE,STONE,WATER='4F8246','86B04F','D4552F','077E82','3B6EA2','B9B4A6','5FA9C0'
# Every other colour of the trade kit falls onto the palette, so a cell needs few meshes.
SAME={'E36124':RED,'C8553D':RED,'6B4B36':GRAIN,'EBC792':OAK,'4C7F96':WATER,'9CC4D0':WATER,'66757C':ZINC,'D3D8D3':CREAM,'C6CDC9':CREAM,'9FA19B':STONE,'C1B89E':CREAM,'D5D8D3':CREAM}
cur=dict(group='x')
class _G:
    def get(s,g,d=None): return cur['group']
mesh.GROUP=_G()
_put=mesh.put
def put(g,c,vs,fs): _put(g,SAME.get(c,c),vs,fs)
mesh.put=put; _cyl=mesh.cyl; mesh.cyl=lambda g,c,p,q,r,n=8,r2=None,caps=True: _cyl(g,c,p,q,r,min(n,8),r2,caps)   # weak phones: at most eight sides
import parts                       # after the patch: parts copies the names
parts.put=put
from mesh import box,prism,post,cyl,rod,plate,hull,ring,flat
from parts import pallet,forklift,shrub,tree,stool,chair
rnd=random.Random(20)
P='Props'
def lib(f,ok):
    with bpy.data.libraries.load(str(A/f)) as (a,b): b.objects=[n for n in a.objects if ok(n)]
    return [o for o in b.objects if o and o.type=='MESH']
def tris(obs,m=None):
    vs,fs=[],[]
    for o in obs:
        n=len(vs); w=(m@o.matrix_basis) if m else o.matrix_basis; vs+=[w@v.co for v in o.data.vertices]; fs+=[tuple(n+i for i in p.vertices) for p in o.data.polygons]
    return vs,fs
def bvh(obs,m=None): return BVHTree.FromPolygons(*tris(obs,m))
_g=lib('wm01/Werkstueck.blend',lambda n:n.startswith('Ground_') and 'Water' not in n)
kinds=lambda *k:[o for o in _g if o.name.split('_')[3] in k]
ground=bvh(_g); walk=bvh(kinds('Walk')); road=bvh(kinds('Asphalt'))
def gz(x,y):
    for e in(0,.0013,-.0021):
        r=ground.ray_cast(V((x+e,y+e*.7,300)),V((0,0,-1)))
        if r[0]: return r[0].z
    raise ValueError((x,y))
def world(u,v,z=0): return mesh.state['m']@V((u,v,z))
def G(u,v):
    "Ground height at local u,v in the local frame."
    p=world(u,v); return gz(p.x,p.y)-p.z
def on(u,v,a=0,r=.4,sink=.02): return at(u,v,min(G(u+i,v+j) for i,j in((0,0),(r,0),(-r,0),(0,r),(0,-r)))-sink,a)
def inside(p,poly):
    c=False
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if (a[1]>p[1])!=(b[1]>p[1]) and p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0]: c=not c
    return c
def fill(loops,step=0,test=None):
    "Triangulate an outline with holes or inner loops, optional inner points."
    pts=[V(p) for l in loops for p in l]; ed=[]; n=0
    for l in loops: ed+=[(n+i,n+(i+1)%len(l)) for i in range(len(l))]; n+=len(l)
    if step:
        o=loops[0]; xs=[p[0] for p in o]; ys=[p[1] for p in o]; x=min(xs)+step/2
        while x<max(xs):
            y=min(ys)+step/2
            while y<max(ys):
                if inside((x,y),o) and min((V((x,y))-q).length for q in pts[:n])>step*.45: pts.append(V((x+.01*sin(y),y)))
                y+=step
            x+=step
    vs,_,fs,*_=delaunay_2d_cdt(pts,ed,[],0,1e-5); out=[]
    for f in fs:
        a,b,c=[vs[i] for i in f]; k=(b-a).cross(c-a)
        if abs(k)<1e-7: continue
        m=(a+b+c)/3
        if (test or (lambda m:inside(m,loops[0]) and not any(inside(m,h) for h in loops[1:])))(m): out.append(f if k>0 else f[::-1])
    return vs,out
def drape(c,loops,lift=.05,step=1.4,skirt=.16):
    "Surface that follows the ground, with an edge down into it."
    if not isinstance(loops[0][0],(tuple,list)): loops=[loops]
    vs,fs=fill(loops,step); q=[(p.x,p.y,G(p.x,p.y)+lift) for p in vs]
    e={}
    for f in fs:
        for i in range(3): e[f[i],f[(i+1)%3]]=1
    n=len(q); q+=[(x,y,z-skirt) for x,y,z in q]
    put(P,c,q,list(map(tuple,fs))+[(b,a,a+n,b+n) for a,b in e if (b,a) not in e])
def smooth(pts,closed=False,k=4):
    "Catmull-Rom through the points."
    n=len(pts); o=[]
    for i in range(n if closed else n-1):
        q=[pts[(i+j)%n] if closed else pts[max(0,min(n-1,i+j))] for j in(-1,0,1,2)]
        for s in range(k):
            t=s/k; o.append(tuple(.5*(2*q[1][d]+(q[2][d]-q[0][d])*t+(2*q[0][d]-5*q[1][d]+4*q[2][d]-q[3][d])*t*t+(3*q[1][d]-q[0][d]-3*q[2][d]+q[3][d])*t**3) for d in(0,1)))
    return o if closed else o+[tuple(pts[-1])]
def ribbon(pts,w):
    L,R=[],[]
    for i,p in enumerate(pts):
        a,b=pts[max(0,i-1)],pts[min(len(pts)-1,i+1)]; l=hypot(b[0]-a[0],b[1]-a[1]); n=(-(b[1]-a[1])/l*w/2,(b[0]-a[0])/l*w/2)
        L.append((p[0]+n[0],p[1]+n[1])); R.append((p[0]-n[0],p[1]-n[1]))
    return R+L[::-1]
def path(pts,w=1.7,c=STONE,lift=.05): drape(c,ribbon(smooth(pts,k=3),w),lift,1.5)
def to_walk(back=.35):
    "Nearest pavement edge in local coordinates, stopping just short of it."
    m=mesh.state['m']; o=m.translation; q=min((walk.find_nearest(V((o.x,o.y,z)))[0] for z in(o.z-1,o.z,o.z+1)),key=lambda p:(p.xy-o.xy).length)
    d=(q.xy-o.xy); d=d*(1-back/d.length); p=m.inverted()@V((o.x+d.x,o.y+d.y,o.z)); return (p.x,p.y)
def xpr(c,prof,x0,x1):
    "Outline in y,z extruded along x."
    n=len(prof); ar=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(prof,prof[1:]+prof[:1])); p=prof if ar>0 else prof[::-1]
    put(P,c,[(x0,*q) for q in p]+[(x1,*q) for q in p],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])

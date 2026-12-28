"""F1 horizon. Blender 5.2 in the background, deterministic. Reads wm01 and opus/nature, writes here and to ~/RobloxUploads."""
import bpy,json,sys,hashlib,time
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils.geometry import delaunay_2d_cdt
root=Path(__file__).parent; assets=root.parents[1]; sys.path[:0]=[str(root),str(assets/'opus/nature')]
from land import *
from shapes import *
import flora
T0=time.time(); say=lambda *a: print(*a,round(time.time()-T0,1),flush=True)
MEADOW='8BAC56'; WALLTOP=14
# ---------- Old ground: kept as it is, frozen part of the cells that go, and what goes
bpy.ops.wm.open_mainfile(filepath=str(assets/'wm01/Werkstueck.blend'))
def edge_cell(c,r): return c in(0,1,8,9) or r in(0,1,6,7,8)
kv,kf,seam,gone=[],[],[],0; remove=[]; old=[]
for o in bpy.data.objects:
    if o.type!='MESH': continue
    k=o.name.split('_')
    if k[0].startswith('City'): o.data.calc_loop_triangles(); gone+=len(o.data.loop_triangles); remove.append(('NE' if o.location.x>=0 else 'NW',o.name)); continue
    if k[0]!='Ground': continue
    vs=[o.matrix_world@v.co for v in o.data.vertices]; fs=[tuple(p.vertices) for p in o.data.polygons]
    if k[3]=='Meadow' and edge_cell(int(k[1]),int(k[2])):
        remove.append((('N' if o.location.y>0 else 'S')+('W' if o.location.x<0 else 'E'),o.name)); o.data.calc_loop_triangles(); gone+=len(o.data.loop_triangles)
        keep=[f for f in fs if all(frozen(vs[i].x,vs[i].y) for i in f)]; seam+=[[vs[i].copy() for i in f] for f in keep]; fs=keep
    n=len(kv); kv+=vs; kf+=[tuple(i+n for i in f) for f in fs]
kept=BVHTree.FromPolygons(kv,kf)
def down(b,x,y):
    for e in(0,.004,-.007): 
        h=b.ray_cast(V((x+e,y+e*.7,500)),V((0,0,-1)))
        if h[0]: return h
    return None,None,None,None
say('old outside',gone,'seam',len(seam))
# ---------- Constraint edges: border of everything that stays, where the new land starts
key=lambda p:(round(p.x,3),round(p.y,3)); cnt=defaultdict(int); zs={}
for f in kf:
    q=[kv[i] for i in f]
    for a,b in zip(q,q[1:]+q[:1]): zs[key(a)]=a.z; zs[key(b)]=b.z; cnt[tuple(sorted((key(a),key(b))))]+=1
def border(a,b):
    if max(abs(a[0]),abs(b[0]))>FX+.01: return True
    x,y=(a[0]+b[0])/2,(a[1]+b[1])/2; e=.05
    return not(frozen(x+e,y,0) and frozen(x-e,y,0) and frozen(x,y+e,0) and frozen(x,y-e,0))
edges=[e for e,n in cnt.items() if n==1 and border(*e)]
pts={}; 
def pid(p): return pts.setdefault(p,len(pts))
E=[(pid(a),pid(b)) for a,b in edges]; nseam=len(pts); seamp=list(pts)
kd=KDTree(nseam)
for i,p in enumerate(seamp): kd.insert((*p,0),i)
kd.balance(); delta=[zs[p]-height(*p) for p in seamp]
say('seam points',nseam,'largest step between old and new height',round(max(map(abs,delta)),2))
def surface(x,y):
    n=kd.find_n((x,y,0),4); w=[1/(q[2]+.01)**2 for q in n]; return height(x,y)+sum(a*delta[q[1]] for a,q in zip(w,n))/sum(w)*(1-S(n[0][2]/45))
BOX=(-745,745,-640,800); rnd=Random(12)
grid=defaultdict(list)
def put(x,y,gap):
    c=floor(x/16),floor(y/16); m=ceil(gap/16)
    if any(hypot(x-a,y-b)<gap for i in range(-m,m+1) for j in range(-m,m+1) for a,b in grid[c[0]+i,c[1]+j]): return
    grid[c].append((x,y)); pid((round(x,3),round(y,3)))
for p in seamp: grid[floor(p[0]/16),floor(p[1]/16)].append(p)
for i in range(38):
    t=i/38
    for q in((BOX[0]+(BOX[1]-BOX[0])*t,BOX[2]),(BOX[1],BOX[2]+(BOX[3]-BOX[2])*t),(BOX[1]-(BOX[1]-BOX[0])*t,BOX[3]),(BOX[0],BOX[3]-(BOX[3]-BOX[2])*t)): put(*q,5)
# edges of the road beds first, then rings that get coarser
for k in 'ABC':
    s=0; l=ROADS[k]; total=sum(dist(a,b) for a,b in zip(l,l[1:]))
    while s<total:
        x,y,u,v=along(l,s); s+=11
        for t in(-7.5,7.5):
            q=(x+v*t,y-u*t)
            if not frozen(*q) and (down(kept,*q)[0] is None): put(*q,6)
for step,far in((9,26),(15,95),(22,230),(31,1e9)):
    for _ in range(int((BOX[1]-BOX[0])*(BOX[3]-BOX[2])/step**2*2.2)):
        x,y=rnd.uniform(BOX[0]+9,BOX[1]-9),rnd.uniform(BOX[2]+9,BOX[3]-9)
        if frozen(x,y): continue
        d=kd.find((x,y,0))[2]
        if d>far or d<step*.62 or down(kept,x,y)[0]: continue
        put(x,y,step*(1.5 if y>300 and inside(x,y,CITY) else 1))
co=list(pts); vo,_,fo,ov,_,_=delaunay_2d_cdt([V(p) for p in co],E,[],0,1e-4)
say('points',len(co),'after cdt',len(vo),'faces',len(fo))
nv=[]
for p,o in zip(vo,ov):
    q=co[o[0]] if o else None; nv.append(V((*q,zs[q])) if q in zs else V((p.x,p.y,surface(p.x,p.y))))
nf=[]
for f in fo:
    a,b,c=(nv[i] for i in f); m=(a+b+c)/3
    if frozen(m.x,m.y,0) or down(kept,m.x,m.y)[0]: continue
    n=(b-a).cross(c-a)
    if abs(n.z)<1e-3: continue
    nf.append(f if n.z>0 else f[::-1])
gv=kv+nv; gf=kf+[tuple(i+len(kv) for i in f) for f in nf]; ground=BVHTree.FromPolygons(gv,gf)
steep=[degrees(((nv[f[1]]-nv[f[0]]).cross(nv[f[2]]-nv[f[0]])).angle(V((0,0,1)))) for f in nf]; steep.sort()
say('new land',len(nf),'slope median/95%/max',[round(steep[int(len(steep)*q)-1],1) for q in(.5,.95,1)],'highest',round(max(v.z for v in nv),1))
def z_at(x,y): return down(ground,x,y)[0].z
# ---------- Batches: groups N_* go to the near file, F_* to the far file
near,far=Batch(),Batch(); collision=[]
def clip(poly,a,b,c):
    """Keep the part of the polygon with a*x+b*y<=c."""
    out=[]
    for p,q in zip(poly,poly[1:]+poly[:1]):
        s,t=a*p.x+b*p.y-c,a*q.x+b*q.y-c
        if s<=0: out.append(p)
        if s*t<0: out.append(p.lerp(q,s/(s-t)))
    return out
cellf=defaultdict(list)
for f in gf:
    q=[gv[i] for i in f]
    for i in range(floor(min(p.x for p in q)/8),floor(max(p.x for p in q)/8)+1):
        for j in range(floor(min(p.y for p in q)/8),floor(max(p.y for p in q)/8)+1): cellf[i,j].append(f)
def drape(b,c,line,t0,t1,s0,s1,rise,step=6):
    """Strip along a road, cut out of the real ground triangles, so it never dips below or floats."""
    n=max(1,round((s1-s0)/step)); fr=[along(line,s0+(s1-s0)*i/n) for i in range(n+1)]
    E_=[[V((x+v*t,y-u*t)) for t in(t0,t1)] for x,y,u,v in fr]
    for (a,b_),(d,c_) in zip(E_,E_[1:]):
        q=[a,b_,c_,d]; ar=sum(p.x*r.y-r.x*p.y for p,r in zip(q,q[1:]+q[:1])); q=q if ar>0 else q[::-1]; seen=set()
        for i in range(floor(min(p.x for p in q)/8),floor(max(p.x for p in q)/8)+1):
            for j in range(floor(min(p.y for p in q)/8),floor(max(p.y for p in q)/8)+1):
                for f in cellf[i,j]:
                    if f in seen: continue
                    seen.add(f); pl=[gv[k].copy() for k in f]
                    for p,r in zip(q,q[1:]+q[:1]):
                        pl=clip(pl,r.y-p.y,-(r.x-p.x),(r.y-p.y)*p.x-(r.x-p.x)*p.y)
                        if len(pl)<3: break
                    if len(pl)<3 or abs(sum(p.x*r.y-r.x*p.y for p,r in zip(pl,pl[1:]+pl[:1])))<.004: continue
                    b.raw(c,[(p.x,p.y,p.z+rise) for p in pl],[tuple(range(len(pl)))])
CURB,WALK='E2DDC9','ADAFA9'
for k in 'ABC':
    l=ROADS[k]; total=sum(dist(a,b) for a,b in zip(l,l[1:])); s1=SITES[k][4]+L+2; near.at('Site'+k); st=2.5
    drape(near,ASPH,l,-3.75,3.75,8.3,s1,.03,st)
    for q in(-1,1): drape(near,CURB,l,*sorted((q*3.7,q*3.98)),10.8,s1,.06,st); drape(near,WALK,l,*sorted((q*3.98,q*5.7)),10.8,s1,.045,st)
    far.at('Road'+k); drape(far,ASPH,l,-4.2,4.2,s1,total,.14,9)
far.at('RoadA'); drape(far,ASPH,ROADS['D'],-5,5,0,514,.17,12)
say('roads')
# ---------- Construction sites
def box_col(name,c,s,yaw): collision.append(dict(name=name,center=[round(v,3) for v in c],size=[round(v,3) for v in s],yaw=round(degrees(yaw),2)))
gaps=[]
for n,(k,(x,y,u,v,_)) in enumerate(SITES.items()):
    r=Random(60+n); yaw=atan2(v,u)-pi/2; near.at('Site'+k,M.Translation((x,y,0))@M.Rotation(yaw,4,'Z')); h=lambda a,b: z_at(*site_xy(k,b,a)); p=near; H=W/2
    for i in range(6): a=-5.4+2.16*i; barrier(p,a,0,h(a,0)+.03,r.uniform(-.05,.05),i%2==0)
    for i in range(3): a=-4.4+4.4*i; barrier(p,a,L-1,h(a,L-1)+.05,r.uniform(-.1,.1))
    chevrons(p,0,1.1,h(0,1.1)); sign_stop(p,-4.6,1.0,h(-4.6,1)); sign_warn(p,4.6,1.0,h(4.6,1.))
    sign_detour(p,6.3,-9,h(6.3,-9),(-1,-1,1)[n]) if k!='B' else sign_detour(p,5.9,1.2,h(5.9,1.2),-1)
    def run(a,b,m):
        q=[(a[0]+(b[0]-a[0])*i/m,a[1]+(b[1]-a[1])*i/m) for i in range(m+1)]
        for c,d in zip(q,q[1:]): fence(p,c,d,h(*c),h(*d))
    for s in(-1,1): run((s*H,.3),(s*H,L),9); run((s*6.6,.3),(s*H,.3),1)
    run((-H,L),(-5.6,L),1); run((5.6,L),(H,L),1)
    # dug-up road: dark bed, broken slabs on the rim, spoil beside it, a pipe that waits for its trench
    e=[]
    for i in range(16):
        t=tau*i/16; q=r.uniform(.86,1.1); e.append((cos(t)*3.3*q,8.6+sin(t)*4.6*q))
    zz=lambda a,b,d: h(a,b)+d
    near.raw(DIRT,[(0,8.6,zz(0,8.6,.17))]+[(a,b,zz(a,b,.17)) for a,b in e],[(0,i+1,(i+1)%16+1) for i in range(16)])
    near.raw(DEEP,[(0,8.6,zz(0,8.6,.22))]+[(a*.72,8.6+(b-8.6)*.76,zz(a*.72,8.6+(b-8.6)*.76,.22)) for a,b in e],[(0,i+1,(i+1)%16+1) for i in range(16)])
    for i,(a,b) in enumerate(e):
        if i%16 in(4,12): continue
        w=r.uniform(.7,1.25); t=tau*i/16; keep=p.m; p.m=keep@M.Translation((a*1.04,8.6+(b-8.6)*1.03,zz(a*1.04,8.6+(b-8.6)*1.03,.16)))@M.Rotation(t+r.uniform(-.3,.3),4,'Z')@M.Rotation(r.uniform(-.42,-.14),4,'Y')
        p.box(ASPH,0,0,-.03,w*.8,w,.17); p.m=keep
    for a,b,q,g in((-5.3,7,1.75,1.25),(-5.4,10.4,1.5,.95),(5.5,12,1.5,1.1),(-5.2,24.5,1.9,1.45)): p.mound(DIRT,a,b,h(a,b),q,g,r)
    p.mound(CONC,5.4,25.2,h(5.4,25.2),1.6,1.0,r)
    for i,(a,b) in enumerate(((0,0),(.62,0),(1.24,0),(.31,.54),(.93,.54))): p.rod(CONC,(4.7+a,4.0,h(5.3,5.5)+.32+b),(4.7+a,7.4,h(5.3,5.5)+.32+b),.3,10,skip=()); p.rod(DARK,(4.7+a,3.985,h(5.3,5.5)+.32+b),(4.7+a,4.0,h(5.3,5.5)+.32+b),.22,10,skip={'hi'})
    excavator(p,-.3,16.6,h(-.3,16.6)+.06,pi+.12,(.35,-.4,.3)[n])
    a,b=5.2,18.6; g=h(a,b); p.box(WHITE,a,b,g+.12,2.5,5.6,2.45); p.box(BLUE,a,b,g+2.57,2.6,5.7,.16); p.box(DARK,a,b,g-.15,2.2,5.2,.3); p.box(BLUE,a-1.27,b-1.4,g+.15,.06,.95,2.05)
    for q in(.3,1.8): p.box('8FC3D6',a-1.27,b+q,g+1.1,.06,1.1,.95)
    p.box('8FC3D6',a,b-2.82,g+1.1,1.2,.06,.95)
    for a,b in((-2.6,-1.6),(2.6,-1.6),(-5.2,-3.6),(5.2,-3.6),(-3.2,14.4),(3.1,13.8)): cone(p,a,b,h(a,b)+.05)
    # collision: solid front over the whole width, low boxes for the barriers and the detour sign
    c=site_xy(k,-.12,0); box_col('SiteFront'+k,(*c,h(0,0)+5),(W,.7,12),yaw); gaps.append((k,x,y))
    if k!='B': c=site_xy(k,-9,6.3); box_col('SiteSign'+k,(*c,h(6.3,-9)+1),(2,.3,2.2),yaw)
say('sites')
# ---------- Wooden fence on the edge of the district, invisible wall on the same line
def road_gap(x,y):
    for k in SITES:
        a,b,u,v,_=SITES[k]; s=(x-a)*u+(y-b)*v; t=(x-a)*v-(y-b)*u
        if -3<s<L and abs(t)<H+.12: return True
    return abs(y-river(x))<11.5
WOOD='B98A5A'; near.at('')
for a,b in zip(FENCE,FENCE[1:]+FENCE[:1]):
    q=dist(a,b); ya=atan2(b[1]-a[1],b[0]-a[0]); at=lambda s:(a[0]+(b[0]-a[0])*s/q,a[1]+(b[1]-a[1])*s/q); runs=[]; free=None
    for i in range(int(q/.05)+2):
        s=min(q,i*.05); g=road_gap(*at(s))
        if not g and free is None: free=s
        if free is not None and (g or s==q): runs.append((free,s)); free=None
        if s==q: break
    for s0,s1 in runs:
        m=max(1,round((s1-s0)/5.5)); P=[at(s0+(s1-s0)*i/m) for i in range(m+1)]
        for i,(x,y) in enumerate(P):
            z=z_at(x,y); near.g='Fence_'+('N' if y>0 else 'S')+('W' if x<0 else 'E')
            if i<m or s1<q: near.box(WOOD,x,y,z-.2,.17,.17,1.32,ya,{'lo'})
            if i:
                for h_ in(.48,.92): near.beam(WOOD,(*P[i-1],z_at(*P[i-1])+h_),(x,y,z+h_),.06,.15,{'lo','hi'})
    m=ceil(q/70)
    for i in range(m):
        c=[(a[0]+(b[0]-a[0])*(i+t/8)/m,a[1]+(b[1]-a[1])*(i+t/8)/m) for t in range(9)]; zz_=[z_at(*p) for p in c]; lo,hi=min(zz_)-3,max(zz_)+WALLTOP
        box_col('Edge',(c[4][0],c[4][1],(lo+hi)/2),(q/m+.6,.6,hi-lo),ya)
say('fence')
# ---------- City: suburb, midtown, towers, silhouettes
from city import city
blocks=city(far,z_at,[ROADS[k] for k in ROADS],lambda x,y:frozen(x,y) or kd.find((x,y,0))[2]<24,open_dist)
say('city',blocks[0])
# ---------- Distant ridges, two rings of soft crests; only the side towards the town exists
for n,(R,H0,H1,c,w) in enumerate(((830,92,34,'86A98A',150),(1120,158,46,'93B2B0',210))):
    for part in range(12+4*n):
        N=12+4*n; far.at(f'Ridge{n+1}_{part:02}'); m=15; vs=[]
        for i in range(m+1):
            t=tau*(part+i/m)/N; ux,uy=cos(t),sin(t); q=H0+H1*(1.5*fbm(ux*R,uy*R,430,50+n)+.5*fbm(ux*R,uy*R,95,70+n)); q*=1-.55*S((uy-.55)/.35) if n==0 else 1
            for j,(e,f) in enumerate(((1,0),(.62,.32),(.33,.70),(.1,.94),(0,1))):
                rr=R-w*e+26*fbm(ux*R+j*90,uy*R,130,90+n)*(e<1)*(e>0); vs.append((ux*rr,uy*rr+60,-25+(q+25)*f*(1+(.14*fbm(ux*R*1.3,uy*R*1.3+j*77,80,95) if 0<f<1 else 0))))
        far.raw(c,vs,[f for i in range(m) for j in range(4) for a in[i*5+j] for f in((a,a+5,a+6),(a,a+6,a+1))])
# ridge normals must look inward: checked in finish()
# ---------- Plants of the old cells: keep what stands on frozen ground and clear of fence and roads
say('nature'); lay=json.loads((assets/'opus/nature/layout.json').read_text()); plants=[(x,y,k) for x,y,k in lay['stands']]+[(x,y,k) for k,x,y in lay['placed']]
TREE={'fir','pine','round','oval','crown','birch'}
def edge_line(x,y): return min(seg(x,y,a,b) for a,b in zip(FENCE,FENCE[1:]+FENCE[:1]))
def stays(x,y,k):
    if not inside(x,y,FENCE) and not(k in('uferstein','schilf') and abs(x)>FX): return False
    if k in('uferstein','schilf') and abs(x)>FX: return abs(x)<470
    if edge_line(x,y)<(2.3 if k in TREE else 1.9 if k in('bush','fern','stamm_liegend') else 1.4): return False
    for q in 'ABC':
        l=ROADS[q]
        if line_dist(x,y,l)<(7.6 if k in TREE else 6.9) and dist((x,y),l[0])>11: return False
        s,t=((x-SITES[q][0])*SITES[q][2]+(y-SITES[q][1])*SITES[q][3]),((x-SITES[q][0])*SITES[q][3]-(y-SITES[q][1])*SITES[q][2])
        if -11<s<3 and abs(t)<9.5: return False
    return True
state=[stays(*p) for p in plants]; pk=KDTree(len(plants))
for i,p in enumerate(plants): pk.insert((p[0],p[1],0),i)
pk.balance(); touched=set()
for (x,y,k),s in zip(plants,state):
    if not s: touched.add((floor(x/128)+5,floor(y/128)+4))
nat=json.loads((assets/'opus/nature/manifest.json').read_text())['objects']
bpy.ops.wm.open_mainfile(filepath=str(assets/'opus/nature/Nature.blend')); patches={}; natgone=natkeep=0
for o in list(bpy.data.objects):
    if o.type!='MESH': continue
    me=o.data; par=list(range(len(me.vertices)))
    def find(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    # plant parts keep their own vertices; parts split over two strips are welded by place
    seen={}
    for v in me.vertices:
        q=tuple(round(c,4) for c in v.co)
        if q in seen: par[find(v.index)]=find(seen[q])
        else: seen[q]=v.index
    for p in me.polygons:
        a=find(p.vertices[0])
        for i in p.vertices[1:]: par[find(i)]=a
    comp=defaultdict(list); W_=o.matrix_world
    for v in me.vertices: comp[find(v.index)].append(W_@v.co)
    ok={}
    for c,vs in comp.items():
        m=sum(vs,V())/len(vs); near_=pk.find_n((m.x,m.y,0),6); lowz=min(v.z for v in vs); g=down(kept,m.x,m.y)[0]
        # parts high above the ground belong to a tree
        tall=g is None or lowz-g.z>1.0; pick=next((q for q in near_ if plants[q[1]][2] in TREE),near_[0]) if tall else near_[0]; ok[c]=state[pick[1]]
    if o.name.startswith('Nature_') and all(ok.values()): continue
    natgone+=len(me.polygons); remove.append((None,o.name)); vs,fs,ns,ix=[],[],[],{}
    for p in me.polygons:
        if not ok[find(p.vertices[0])]: continue
        f=[]
        for i in p.vertices:
            if i not in ix: ix[i]=len(vs); vs.append(W_@me.vertices[i].co)
            f.append(ix[i])
        fs.append(tuple(f)); ns+=[me.corner_normals[l].vector.copy() for l in p.loop_indices]
    if fs: patches['F1H_Nat'+o.name[6:]]=(o.name[-6:],vs,fs,ns); natkeep+=len(fs)
sect={k:v['file'][9:11] for k,v in nat.items()}
say('nature removed',natgone,'kept again',natkeep,'dropped plants',state.count(False),'trees',sum(1 for p,s in zip(plants,state) if not s and p[2] in TREE))
# ---------- New woods
from woods import woods
forest,stand=woods(z_at,open_dist,ROADS,SITES,site_xy,kd,blocks_at=blocks[-1])
say('woods',len(stand),{k:sum(1 for s in stand if s[3]==k) for k in{s[3] for s in stand}})
# ---------- Write objects
PLANT=dict(Bark='84664E',Fir='43805C',LeafD='629F4A',LeafL='93BC4C',Accent='E5982F',Pale='ECE7DA')
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; objs={}; mats={}
def lin(h): return [((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in(0,2,4)]+[1]
def mat(h,vc=False):
    k=h+('_VC' if vc else '')
    if k not in mats:
        m=mats[k]=bpy.data.materials.new(k); m.use_nodes=True; m.diffuse_color=lin(h); m.use_backface_culling=True; b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        b.inputs['Base Color'].default_value=lin(h); b.inputs['Roughness'].default_value=.85
        if vc:
            a=m.node_tree.nodes.new('ShaderNodeVertexColor'); a.layer_name='Pasture'; x=m.node_tree.nodes.new('ShaderNodeMixRGB'); x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[1].default_value=lin(h)
            m.node_tree.links.new(a.outputs[0],x.inputs[2]); m.node_tree.links.new(x.outputs[0],b.inputs['Base Color'])
    return mats[k]
def pasture(v,wooded):
    w=.5+.19*sin(v.x*.14+cos(v.y*.04))+.15*cos(v.y*.23+v.x*.06)+.16*sin(v.x*.053-v.y*.063); c=[.54+w*.71,.65+w*.54,.64+w*.50]
    if wooded:
        d=kd.find((v.x,v.y,0))[2]; q=S(d/60); m=.85+.22*fbm(v.x,v.y,150,60); f=S(wood(v.x,v.y)/.25+.3)*S(d/90)*.5
        c=[(a*(1-q)+b*m*q)*(1-f)+g*f for a,b,g in zip(c,(.90,.93,.92),(.50,.70,.68))]
    return (*[max(0,min(1,a)) for a in c],1)
def make(name,h,vs,fs,which,ns=None,colour=None,smooth=False,mode='SmoothPlastic'):
    lo=V([min(v[i] for v in vs) for i in range(3)]); hi=V([max(v[i] for v in vs) for i in range(3)]); c=(lo+hi)/2; me=bpy.data.meshes.new(name)
    me.from_pydata([V(v)-c for v in vs],[],fs); me.materials.append(mat(h,colour is not None)); me.update(); assert not me.validate(verbose=True),name
    if colour is not None:
        a=me.color_attributes.new(name='Pasture',type='FLOAT_COLOR',domain='POINT')
        for i,v in enumerate(vs): a.data[i].color=pasture(v,colour)
    if smooth: me.shade_smooth()
    if ns: me.normals_split_custom_set(ns)
    o=bpy.data.objects.new(name,me); o.location=c; sc.collection.objects.link(o); me.calc_loop_triangles(); n=len(me.loop_triangles); assert n<=10000 and max(hi-lo)<573,(name,n,hi-lo)
    objs[name]=dict(center=[round(v,5) for v in c],size=[round(v,5) for v in hi-lo],color=[int(h[i:i+2],16) for i in(0,2,4)],transparency=0,material=mode,triangles=n,file=f'F1_Horizon{which}.glb',vertexColor=colour is not None)
def weld(tris):
    ix,vs,fs={},[],[]
    for t in tris:
        f=[]
        for v in t:
            k=tuple(round(c,4) for c in v)
            if k not in ix: ix[k]=len(vs); vs.append(V(v))
            f.append(ix[k])
        fs.append(tuple(f))
    return vs,fs
parts=defaultdict(list)
for t in seam:
    m=sum(t,V())/len(t); parts[('E' if m.x>384 else 'W' if m.x<-384 else 'N' if m.y>0 else 'S')+('a' if (m.y if abs(m.x)>384 else m.x)<0 else 'b')].append(t)
for k,t in parts.items(): make(f'F1H_Edge_{k}_{MEADOW}',MEADOW,*weld(t),'Near',colour=False)
parts=defaultdict(list)
for f in nf:
    t=[nv[i] for i in f]; m=sum(t,V())/3; parts[floor((m.x+745)/298),floor((m.y+640)/288)].append(t)
for k,t in sorted(parts.items()): make(f'F1H_Land_{k[0]}{k[1]}_{MEADOW}',MEADOW,*weld(t),'Far',colour=True,smooth=True)
def finish(batch,which):
    for (g,c),(vs,fs) in sorted(batch.b.items()):
        smooth=g.startswith('Ridge')
        if smooth: fs=[f if (vs[f[1]]-vs[f[0]]).cross(vs[f[2]]-vs[f[0]]).z>0 else f[::-1] for f in fs]
        n=ceil(sum(len(f)-2 for f in fs)/9500)
        for a in range(n):
            ix,V2,F2={},[],[]
            for f in fs[a*len(fs)//n:(a+1)*len(fs)//n]:
                for i in f:
                    if i not in ix: ix[i]=len(V2); V2.append(vs[i])
                F2.append(tuple(ix[i] for i in f))
            make(f'F1H_{g}{"" if n==1 else "_"+"abcdef"[a]}_{c}',c,V2,F2,which,smooth=smooth,mode='Neon' if c==LAMP else 'SmoothPlastic')
finish(near,'Near'); finish(far,'Far')
for (g,role),(vs,fs,ns) in sorted(forest.items()): make(f'F1H_Wood_{g}_{PLANT[role]}',PLANT[role],vs,fs,'Far',ns)
for n,(h,vs,fs,ns) in sorted(patches.items()): make(n,h,vs,fs,'Near',ns)
bpy.context.view_layer.update(); up=Path.home()/'RobloxUploads'; up.mkdir(exist_ok=True); sha={}
for w in('Near','Far'):
    file=f'F1_Horizon{w}.glb'
    for o in sc.objects: o.select_set(objs[o.name]['file']==file)
    bpy.ops.export_scene.gltf(filepath=str(up/file),use_selection=True,export_format='GLB',export_animations=False,export_cameras=False,export_lights=False); sha[file]=hashlib.sha256((up/file).read_bytes()).hexdigest()
tot={w:(sum(1 for o in objs.values() if w in o['file']),sum(o['triangles'] for o in objs.values() if w in o['file'])) for w in('Near','Far')}
paths=[f'Workspace.WerkstueckWM02.OPNature.{sect[n]}.{n}' if s is None else f'Workspace.WerkstueckWM02.{s}.{n}' for s,n in remove]
trunks=[[round(x,2),round(y,2)] for (x,y,k),s in zip(plants,state) if not s and k in TREE]; logs=[[round(x,2),round(y,2)] for (x,y,k),s in zip(plants,state) if not s and k=='stamm_liegend']
json.dump(dict(asset='F1_Horizon',sha256=sha,frame='world',objects=objs,collision=collision,replaces=sorted(paths),removedTrunks=trunks,removedLogs=logs,fence=FENCE,
    triangles=dict(removed=gone+natgone,removedLandAndCity=gone,removedNature=natgone,added=sum(t for _,t in tot.values()),near=tot['Near'],far=tot['Far']),persistent=['F1_HorizonFar']),open(root/'manifest.json','w'),indent=1)
json.dump(dict(stands=[[round(q,3) if isinstance(q,float) else q for q in s] for s in stand],sites={k:[round(q,3) for q in s] for k,s in SITES.items()},roads=ROADS),open(root/'layout.json','w'))
(root/'remove.luau').write_text((root/'remove.template.luau').read_text().replace('--[[PATHS]]',',\n'.join('"'+p.replace('Workspace.WerkstueckWM02.','')+'"' for p in sorted(paths))).replace('--[[TRUNKS]]',','.join(f'{{{x},{y}}}' for x,y in trunks)).replace('--[[LOGS]]',','.join(f'{{{x},{y}}}' for x,y in logs)).replace('--[[FENCE]]',','.join(f'{{{x},{y}}}' for x,y in FENCE)))
bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=str(root/'Horizon.blend'),compress=True)
say('DONE',tot,'removed',gone+natgone,'gone',len(paths),'trunks',len(trunks),'logs',logs,'walls',len(collision))

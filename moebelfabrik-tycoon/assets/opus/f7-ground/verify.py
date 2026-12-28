"""bash run.sh verify.py : F7_Ground.glb read back and compared with the ground of today. Writes check.json."""
import sys; from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from source import *
from collections import defaultdict,Counter
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils.interpolate import poly_3d_calc
man=json.loads((root/'manifest.json').read_text()); info=man['objects']; res={}
def corners(o):
    me=o.data; n=np.empty(len(me.loops)*3); me.corner_normals.foreach_get('vector',n); n=n.reshape(-1,3)
    l=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('loops',l); return n[l].reshape(-1,3,3)
old={}; oldn={}; gone={r.split('.')[-1] for r in json.loads((HORIZON.parent/'manifest.json').read_text())['replaces']}
for path in(WM01,HORIZON):
    bpy.ops.wm.open_mainfile(filepath=str(path)); bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.name in info and not(path==WM01 and o.name in gone): old[o.name]=arrays(o); oldn[o.name]=corners(o)
assert set(old)==set(info)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(root/'F7_Ground.glb')); bpy.context.view_layer.update()
new={}; newn={}; lean=[]
for o in bpy.data.objects:
    if o.type=='MESH': assert o.data.name==o.name,(o.name,o.data.name); new[o.name]=arrays(o); newn[o.name]=corners(o)
assert set(new)==set(info); worst=0
for n,(v,t,_) in new.items():
    lo,hi=v.min(0),v.max(0); a,b=old[n][0].min(0),old[n][0].max(0); i=info[n]
    worst=max(worst,abs(lo-a).max(),abs(hi-b).max(),abs((lo+hi)/2-i['center']).max(),abs(hi-lo-i['size']).max()); assert len(t)==i['triangles']<=10000,n
    f,ar=face_normals(v[t]); c=np.degrees(np.arccos(np.clip(np.einsum('fd,fkd->fk',f,newn[n]),-1,1))).max(1)
    if kind(n)!='Ridge': lean+=[(round(float(c[i]),1),n,[round(float(q),1) for q in v[t[i]].mean(0)],round(float(ar[i]),2)) for i in range(len(t))]
    assert (np.einsum('fd,fkd->fk',f,newn[n]).min()>.0) or kind(n)=='Ridge',('shading points away from the face',n)
res['lean']=dict(p99=round(float(np.percentile([q[0] for q in lean],99)),1),over30=sum(q[0]>30 for q in lean),worst=sorted(lean,key=lambda q:-q[0])[:6])
res['bounds_mm']=round(worst*1000,3)
# ---------- Height: the same place in the same mesh, straight down
rnd=np.random.default_rng(7); top=0; at=None; count=Counter(); lost=Counter(); same=0
for n in info:
    if kind(n)=='Ridge': # folded over itself in places, a ray may meet another layer: the triangles must be the very same
        a,b=[sorted(tuple(sorted(tuple(np.round(c,2)) for c in f)) for f in q[0][q[1]]) for q in(old[n],new[n])]; assert len(a)==len(b) and np.abs(np.array(a)-np.array(b)).max()<.011,n; same+=len(a); continue
    A,B=[BVHTree.FromPolygons([Vector(p) for p in q[0]],[tuple(map(int,f)) for f in q[1]]) for q in(old[n],new[n])]
    def places():
        for q in(old[n],new[n]):
            p=q[0][q[1]]; ar=face_normals(p)[1]; k=rnd.choice(len(p),150,p=ar/ar.sum()); w=rnd.dirichlet((1,1,1),150); yield 'random',np.einsum('sk,skd->sd',w,p[k])
            yield 'edges',(p*.5+np.roll(p,1,1)*.5).reshape(-1,3)*.999+p.mean(1).repeat(3,0)*.001; yield 'corners',p.reshape(-1,3)*.999+p.mean(1).repeat(3,0)*.001
    for what,ps in places():
        for x,y,z in ps:
            h=[b.ray_cast(Vector((x,y,z+3)),Vector((0,0,-1))) for b in(A,B)]
            if h[0][0] is None or h[1][0] is None: lost['both' if h[0][0] is None and h[1][0] is None else ('only old, new 3 mm beside' if any(B.ray_cast(Vector((x+a,y+b,z+3)),Vector((0,0,-1)))[0] for a in(-.003,.003) for b in(-.003,.003)) else 'HOLE') if h[1][0] is None else 'only new hit']+=1; continue
            count[what]+=1; d=abs(h[0][0].z-h[1][0].z)
            if d>top: top,at=d,(n,round(x,2),round(y,2))
res['height']=dict(points=dict(count),missed=dict(lost),ridgeTrianglesSame=same,worst_mm=round(top*1000,3),at=at)
# ---------- Normals where meshes meet: at common corners and along the common border
ang=lambda a,b: float(np.degrees(np.arccos(np.clip(np.dot(a,b)/np.linalg.norm(a)/np.linalg.norm(b),-1,1))))
steep=lambda g: abs(g[2])<.3
def seams(M,N):
    fam=lambda n: n[:10] if kind(n)=='Ridge' else 'land'; P,F=[],[]
    for n in M:
        p=M[n][0][M[n][1]]; f,_=face_normals(p)
        for t in range(len(p)):
            if steep(f[t]) and fam(n)=='land': continue
            for k in range(3): P.append((n,p[t,k],N[n][t,k]))
    kd=KDTree(len(P))
    for i,q in enumerate(P): kd.insert(q[1],i)
    kd.balance(); a=[]
    for n,p,m in P:
        for _,j,_ in kd.find_range(p,.0015):
            if P[j][0]>n and fam(P[j][0])==fam(n): a.append((ang(m,P[j][2]),n,P[j][0],[round(float(c),1) for c in p]))
    trees={n:BVHTree.FromPolygons([Vector(p) for p in M[n][0]],[tuple(map(int,f)) for f in M[n][1]]) for n in M}; box={n:(M[n][0].min(0)-.01,M[n][0].max(0)+.01) for n in M}; b=[]
    for n in M:
        v,t,_=M[n]; use=defaultdict(list)
        for f,q in enumerate(t):
            for k in range(3): use[tuple(sorted((tuple(np.round(v[q[k]],3)),tuple(np.round(v[q[(k+1)%3]],3)))))].append((f,k))
        for e in use.values():
            if len(e)!=1: continue
            f,k=e[0]; p,q=v[t[f][k]],v[t[f][(k+1)%3]]
            for s in(.25,.5,.75):
                x=p+(q-p)*s; m=N[n][f,k]*(1-s)+N[n][f,(k+1)%3]*s
                for o in M:
                    if o<=n or fam(o)!=fam(n) or (x<box[o][0]).any() or (x>box[o][1]).any(): continue
                    h=trees[o].find_nearest(Vector(x),.004)
                    if h[0] is None: continue
                    g=h[2]; tri=M[o][0][M[o][1][g]]; w=poly_3d_calc([Vector(c) for c in tri],h[0])
                    if steep(h[1]) and fam(n)=='land': continue
                    b.append((ang(m,sum(N[o][g,c]*w[c] for c in range(3))),n,o,[round(float(c),1) for c in x]))
    def show(l): r=np.array([q[0] for q in l]); return dict(pairs=len(l),mean=round(r.mean(),3),p99=round(float(np.percentile(r,99)),3),worst=round(r.max(),3),at=max(l,key=lambda q:q[0])[1:])
    return dict(corners=show(a),along=show(b)),sorted(b,key=lambda q:-q[0])
def folds(M,N):
    """Shading step over the edges inside of a mesh, in degrees."""
    r=[]
    for n in M:
        v,t,_=M[n]; use=defaultdict(list)
        for f,q in enumerate(t):
            for k in range(3):
                a,b=tuple(np.round(v[q[k]],3)),tuple(np.round(v[q[(k+1)%3]],3)); m=N[n][f,k]+N[n][f,(k+1)%3]; use[min(a,b),max(a,b)].append(m)
        r+=[ang(*e) for e in use.values() if len(e)==2]
    r=np.array(r); return dict(edges=len(r),over1deg=int((r>1).sum()),p99=round(float(np.percentile(r,99)),2),worst=round(float(r.max()),2))
for k,M,N in(('before',old,oldn),('after',new,newn)):
    s,l=seams(M,N); res['seams_'+k]=s; res['folds_'+k]=folds(M,N)
    print(k,'worst along',l[:3],'edge to land',[q for q in l if kind(q[1])!=kind(q[2])][:3],'land',[q for q in l if 'Land' in q[1] and 'Land' in q[2] and q[3][2]>12][:8])
res['triangles']=man['triangles']; (root/'check.json').write_text(json.dumps(res,indent=1,default=float)); print(json.dumps(res,default=float))
assert not lost['HOLE'] and res['bounds_mm']<1 and top<.01 and sum(count.values())>5000 and res['seams_after']['corners']['worst']<.5 and man['triangles']['after']<=man['triangles']['before']*1.25
print('PASS')

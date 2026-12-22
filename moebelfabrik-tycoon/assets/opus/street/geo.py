"""Karte, Hoehen, Abstaende und Meshsammler fuer OP_Street. Meter, Z oben."""
import bpy, bmesh, json, numpy as np
from math import *
from pathlib import Path
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree
root=Path(__file__).parent
net=json.loads((root.parent.parent/'wm01'/'network.json').read_text())
G=np.load(root/'work'/'ground.npz')
LAYERS=['Asphalt','Curb','Walk','Paving','Yard','Meadow']
def bvh(t,flat=False):
    t=np.asarray(t,float).copy()
    if flat: t[:,:,2]=0
    return BVHTree.FromPolygons([tuple(p) for p in t.reshape(-1,3)],[(3*i,3*i+1,3*i+2) for i in range(len(t))])
flat={k:bvh(G[k],True) for k in ['Asphalt','Walk','Paving','Yard','Village']}
gt=np.concatenate([G[k] for k in LAYERS]); lay=np.concatenate([[i]*len(G[k]) for i,k in enumerate(LAYERS)])
ground=bvh(gt)
def dist(k,p): 
    r=flat[k].find_nearest((p[0],p[1],0)); return r[3]
def hit(p):
    for e in ((0,0),(.0007,.0004),(-.0006,.0009)):
        r=ground.ray_cast((p[0]+e[0],p[1]+e[1],300),(0,0,-1))
        if r[0]: return r[0].z,LAYERS[lay[r[2]]]
    raise ValueError(p)
def H(p): return hit(p)[0]
roads=[np.array(r) for r in net['roads']]
cum=[np.r_[0,np.cumsum(np.hypot(*np.diff(r,axis=0).T))] for r in roads]
L=[c[-1] for c in cum]
HALF=[3.75]*3+[3.15]*11
def at(i,s):
    f=lambda s:np.array([np.interp(s,cum[i],roads[i][:,k]) for k in(0,1)])
    d=f(min(L[i],s+1))-f(max(0,s-1)); return f(s),d/np.hypot(*d)
def rdist(p,i):
    a,b=roads[i][:-1],roads[i][1:]; d=b-a; t=np.clip(((p-a)*d).sum(1)/(d*d).sum(1),0,1)
    return np.hypot(*(a+d*t[:,None]-p).T).min()
right=lambda d:np.array([d[1],-d[0]])
yaw_of=lambda d:atan2(d[1],d[0])
trees=np.array([t[:4] for t in net['trees']]); det=np.array(net['details']); lamps=np.array(net['lights']); safe=np.array(net['safe'])[:,:2]
marks=np.array(net['marks'])[:,:,:2]
def rect(c,w,d,yaw):
    ca,sa=cos(yaw),sin(yaw)
    return [(c[0]+ca*u-sa*v,c[1]+sa*u+ca*v) for u,v in((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))]
def samples(c,w,d,yaw,st=.4):
    ca,sa=cos(yaw),sin(yaw)
    return [(c[0]+ca*u-sa*v,c[1]+sa*u+ca*v) for u in np.linspace(-w/2,w/2,max(2,ceil(w/st)+1)) for v in np.linspace(-d/2,d/2,max(2,ceil(d/st)+1))]
def rd(pts,c,w,d,yaw):
    "kleinster Abstand von Punkten zu einem gedrehten Rechteck"
    q=np.asarray(pts)-np.asarray(c)[:2]; ca,sa=cos(yaw),sin(yaw)
    u=abs(q[:,0]*ca+q[:,1]*sa)-w/2; v=abs(-q[:,0]*sa+q[:,1]*ca)-d/2
    return np.hypot(np.maximum(u,0),np.maximum(v,0))
used=[]   # (kind,c,w,d,yaw)
def why(c,w,d,yaw,allow=('Walk','Curb','Meadow'),road=1.02,gap=.35,crown=.3,ignore=(),plate=.15,walk=None):
    c=np.asarray(c,float); pts=samples(c,w,d,yaw)
    if min(dist('Asphalt',p) for p in pts)<road: return 'Fahrbahn'
    if any(hit(p)[1] not in allow for p in pts): return 'Belag'
    if 'Paving' not in allow and min(min(dist('Paving',p),dist('Yard',p)) for p in pts)<plate: return 'Platte'
    if min(dist('Village',p) for p in pts)<.5: return 'Haus'
    if walk is not None and min(dist('Walk',p) for p in pts)<walk: return 'Gehweg'
    if (rd(trees[:,:2],c,w,d,yaw)<trees[:,3]*crown+.25).any(): return 'Baum'
    if (rd(det[:,:2],c,w,d,yaw)<np.where(det[:,3]<6,1.65,np.where(det[:,3]<8,1.05,.0))).any(): return 'Strauch'
    if rd(lamps[:,:2],c,w,d,yaw).min()<.55: return 'Laterne'
    if rd(safe,c,w,d,yaw).min()<3.2: return 'Rettung'
    for k,c2,w2,d2,y2 in used:
        if k in ignore: continue
        if hypot(*(c-c2))>(hypot(w,d)+hypot(w2,d2))/2+gap: continue
        if rd(pts,c2,w2,d2,y2).min()<gap or rd(samples(c2,w2,d2,y2),c,w,d,yaw).min()<gap: return k
def book(kind,c,w,d,yaw): used.append((kind,np.asarray(c,float)[:2],w,d,yaw))
# ---- Meshsammler
PAL=dict(Dark='2F3A44',Rubber='22262B',Silver='C9D2D6',White='F5F1E6',Red='D8483B',Blue='2C6FB8',Yellow='F3B53A',Green='3F8F63',
 Leaf='5E8F45',Wood='B97B45',Sett='BFAF92',SettDark='A4957B',Kerb='E2DDC9',Glass='8FC3D6',Neon='FFF2CC',Water='4FB3D3',Stone='C9C4B4',
 Patch='464E57',Iron='383F47',Paint='F8EFCD',Pink='E8728F',Cream='EFE0BD',Teal='3B8F84')
MAT=dict(Glass='Glass',Neon='Neon',Dark='Metal',Silver='Metal',Iron='Metal',Wood='Wood',Sett='Concrete',SettDark='Concrete',Kerb='Concrete',Stone='Concrete',Patch='Concrete')
TR=dict(Glass=.35,Water=.15)
bat={}; st=dict(cell='',m=M.Identity(4))
def cell(p): st['cell']=f'{floor(p[0]/128)+5:02}_{floor(p[1]/128)+4:02}'
class at_:
    def __init__(s,loc=(0,0,0),yaw=0,rot=None,scale=1): s.m=M.Translation(loc)@(rot if rot is not None else M.Rotation(yaw,4,'Z'))@M.Scale(scale,4)
    def __enter__(s): s.o=st['m']; st['m']=s.o@s.m
    def __exit__(s,*a): st['m']=s.o
def put(g,col,vs,fs,world=False):
    b=bat.setdefault((st['cell'],g,col),([],[])); n=len(b[0]); X=st['m']
    b[0].extend(tuple(v) if world else tuple(X@V(v)) for v in vs); b[1].extend(tuple(n+i for i in f) for f in fs)
def putbm(g,col,bm,recalc=True):
    if recalc: bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    bm.verts.index_update(); put(g,col,[v.co.copy() for v in bm.verts],[[v.index for v in f.verts] for f in bm.faces]); bm.free()
def bevel(bm,r,ang=.5,seg=1):
    bm.normal_update()
    bmesh.ops.bevel(bm,geom=[e for e in bm.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>ang],offset=r,segments=seg,profile=.5,affect='EDGES',clamp_overlap=True); return bm
def box(g,col,c,d,r=0):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co=V([v.co[i]*d[i]+c[i] for i in range(3)])
    putbm(g,col,bevel(bm,r) if r else bm)
def prism(g,col,poly,a,b,plane='xy',r=0,caps=(1,1)):
    ax='xyz'; i,j=ax.index(plane[0]),ax.index(plane[1]); o=3-i-j
    def P(p,h): v=[0,0,0]; v[i],v[j],v[o]=p[0],p[1],h; return V(v)
    bm=bmesh.new(); A=[bm.verts.new(P(p,a)) for p in poly]; B=[bm.verts.new(P(p,b)) for p in poly]; n=len(poly)
    bm.faces.new(A); bm.faces.new(B)
    for q in range(n): bm.faces.new((A[q],A[(q+1)%n],B[(q+1)%n],B[q]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    if r: bevel(bm,r)
    elif 0 in caps:
        bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.faces[k] for k in(0,1) if not caps[k]],context='FACES_ONLY')
    putbm(g,col,bm,False)
def lathe(g,col,prof,c=(0,0,0),seg=10,axis=(0,0,1),cap=(1,1),ph=0):
    "prof (Radius, Hoehe) von unten nach oben"
    q=V(axis).normalized().to_track_quat('Z','Y').to_matrix(); c=V(c); vs=[];fs=[];rows=[]
    for r,h in prof:
        k=1 if r<1e-6 else seg; rows.append(list(range(len(vs),len(vs)+k)))
        vs+=[c+q@V((r*cos(ph+tau*i/seg),r*sin(ph+tau*i/seg),h)) for i in range(k)]
    for A,B in zip(rows,rows[1:]):
        for i in range(seg):
            f=list(dict.fromkeys([A[i%len(A)],A[(i+1)%seg%len(A)],B[(i+1)%seg%len(B)],B[i%len(B)]]))
            if len(f)>2: fs.append(f)
    if cap[0] and len(rows[0])>2: fs.append(rows[0][::-1])
    if cap[1] and len(rows[-1])>2: fs.append(rows[-1])
    put(g,col,vs,fs)
def tube(g,col,pts,r,seg=6,radii=None,closed=False,cap=(1,1)):
    pts=[V(p) for p in pts]; N=len(pts); vs=[];fs=[];up=None
    for i,p in enumerate(pts):
        d=(pts[(i+1)%N]-pts[i-1]) if closed else pts[min(i+1,N-1)]-pts[max(i-1,0)]; d.normalize()
        if up is None: up=V((0,0,1)) if abs(d.z)<.9 else V((1,0,0))
        s=d.cross(up).normalized(); up=s.cross(d).normalized(); rr=radii[i] if radii else r
        vs+=[p+rr*(cos(tau*(j+.5)/seg)*s-sin(tau*(j+.5)/seg)*up) for j in range(seg)]
    for i in range(N if closed else N-1):
        A,B=i*seg,(i+1)%N*seg
        for j in range(seg): fs.append((A+j,A+(j+1)%seg,B+(j+1)%seg,B+j))
    if not closed:
        if cap[0]: fs.append(tuple(reversed(range(seg))))
        if cap[1]: fs.append(tuple(range((N-1)*seg,N*seg)))
    # Orientierung pruefen
    a,b,c=[vs[k] for k in fs[0][:3]]; m=(pts[0]+pts[1])/2
    if (b-a).cross(c-a).dot((a+c)/2-m)<0: fs=[f[::-1] for f in fs]
    put(g,col,vs,fs)
# ---- auf echte Flaechen legen
def clip(poly,tri):
    out=[tuple(p) for p in poly]
    for k in range(3):
        a,b=tri[k],tri[(k+1)%3]; ex,ey=b[0]-a[0],b[1]-a[1]; inp=out; out=[]
        if not inp: return []
        f=[ex*(p[1]-a[1])-ey*(p[0]-a[0]) for p in inp]
        for i,p in enumerate(inp):
            q=inp[i-1]; fp,fq=f[i],f[i-1]
            if (fp>=0)!=(fq>=0): t=fq/(fq-fp); out.append((q[0]+t*(p[0]-q[0]),q[1]+t*(p[1]-q[1])))
            if fp>=0: out.append(p)
    return out
def ccw(p): return p if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:]+p[:1]))>0 else p[::-1]
gmin,gmax=gt[:,:,:2].min(1),gt[:,:,:2].max(1)
def drape(g,col,poly,lift,skirt=0,layers=('Asphalt',),need=True):
    "konvexe Kontur auf die Bodendreiecke zuschneiden und um lift anheben"
    poly=ccw([tuple(map(float,p[:2])) for p in poly]); a=np.array(poly); lo,hi=a.min(0),a.max(0); area=0
    idx=np.where((gmin<=hi).all(1)&(gmax>=lo).all(1)&np.isin(lay,[LAYERS.index(k) for k in layers]))[0]
    full=.5*sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(poly,poly[1:]+poly[:1]))
    vs=[];fs=[];ix={}
    def add(x,y,z):
        k=(round(x,4),round(y,4),round(z,4))
        if k not in ix: ix[k]=len(vs); vs.append((x,y,z))
        return ix[k]
    for i in idx:
        t=gt[i]; e=(t[1]-t[0])[:2],(t[2]-t[0])[:2]; D=e[0][0]*e[1][1]-e[0][1]*e[1][0]
        if D<1e-9: continue
        c=clip(poly,t)
        if len(c)<3: continue
        ar=.5*sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(c,c[1:]+c[:1]))
        if ar<2e-6: continue
        area+=ar
        def z(p):
            u=((p[0]-t[0][0])*e[1][1]-(p[1]-t[0][1])*e[1][0])/D; v=(e[0][0]*(p[1]-t[0][1])-e[0][1]*(p[0]-t[0][0]))/D
            return t[0][2]+u*(t[1][2]-t[0][2])+v*(t[2][2]-t[0][2])+lift
        ids=list(dict.fromkeys(add(*p,z(p)) for p in c))
        if len(ids)<3: continue
        fs.append(ids)
        if skirt:
            for p,q in zip(c,c[1:]+c[:1]):
                if hypot(q[0]-p[0],q[1]-p[1])<1e-4: continue
                for u,w in zip(poly,poly[1:]+poly[:1]):
                    ex,ey=w[0]-u[0],w[1]-u[1]; n=hypot(ex,ey)
                    if all(abs(ex*(m[1]-u[1])-ey*(m[0]-u[0]))/n<2e-4 for m in(p,q)):
                        A,B=add(*p,z(p)),add(*q,z(q)); fs.append((A,add(*p,z(p)-skirt),add(*q,z(q)-skirt),B)); break
    if need and abs(area-full)>.002*full+1e-4: raise ValueError(('drape',col,area,full,poly[0]))
    put(g,col,vs,fs,True)
def finish(cname,prefix=''):
    col=bpy.data.collections.new(cname); bpy.context.scene.collection.children.link(col); out={}
    for (ce,g,k),(vs,fs) in sorted(bat.items()):
        if not fs: continue
        nm='_'.join(x for x in(prefix,ce,g,PAL[k]) if x)
        me=bpy.data.meshes.new(nm); bm=bmesh.new(); bv=[bm.verts.new(v) for v in vs]
        for f in fs:
            try: q=bm.faces.new([bv[i] for i in f])
            except ValueError: print('! doppelte Flaeche',nm); continue
            q.smooth=True
        loose=[v for v in bm.verts if not v.link_faces]; bmesh.ops.delete(bm,geom=loose,context='VERTS')
        bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
        bad=[f for f in bm.faces if f.calc_area()<1e-8]; bmesh.ops.delete(bm,geom=bad,context='FACES')
        bm.to_mesh(me); bm.free(); me.materials.append(material(k)); me.set_sharp_from_angle(angle=radians(37))
        o=bpy.data.objects.new(nm,me); col.objects.link(o)
        c=np.array([v.co for v in me.vertices]); lo,hi=c.min(0),c.max(0); ctr=(lo+hi)/2
        me.transform(M.Translation(-V(ctr))); o.location=ctr
        out[nm]=dict(center=[round(x,4) for x in ctr.tolist()],size=[round(x,4) for x in (hi-lo).tolist()],color=[int(PAL[k][i:i+2],16) for i in(0,2,4)],transparency=TR.get(k,0),material=MAT.get(k,'SmoothPlastic'),triangles=len(me.polygons))
    bat.clear(); return col,out
mats={}
def material(k):
    if k in mats: return mats[k]
    m=mats[k]=bpy.data.materials.new(PAL[k]); m.use_nodes=True
    p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); s=[int(PAL[k][i:i+2],16)/255 for i in(0,2,4)]
    c=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in s]+[1]; m.diffuse_color=c
    p.inputs['Base Color'].default_value=c; p.inputs['Roughness'].default_value={'Glass':.08,'Water':.12,'Silver':.35}.get(k,.55)
    if k in TR: p.inputs['Alpha'].default_value=1-TR[k]
    if k=='Neon': p.inputs['Emission Color'].default_value=c; p.inputs['Emission Strength'].default_value=1.2
    return m

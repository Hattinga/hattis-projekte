"""Modelling helpers. Metres, Z up, front -Y. One mesh per part group and material."""
import bpy, bmesh, math, random
from pathlib import Path
from mathutils import Vector as V, Matrix as M
import numpy as np
root=Path(__file__).parent
rnd=random.Random(7)
COL=dict(Oak='e8bf8c',OakDark='c8905b',Steel='263045',Brand='3855fa',Panel='f8fafc',Seal='151c27',
 Nickel='b1bfc5',Glass='83b4cb',Stop='ff3738',Wait='ffbf1b',Run='09cf69',Safety='fcb739',Sand='cdb78e',
 Black='1d2126',Rubber='22252a',Graphite='343a41',Lens='f4f8ff',Copper='c8763c',Screen='1c3a5c',Dust='e6c48f')
METAL=dict(Nickel=.8,Copper=.7,Graphite=.25)
ROUGH=dict(Nickel=.32,Rubber=.85,Black=.5,Sand=.42,Brand=.38,Panel=.45,Steel=.45,Graphite=.42,Seal=.5,Lens=.15,Copper=.35)
mats={}
def oak(tint):
    n=512; v,u=np.mgrid[:n,:n]/n; r=np.random.default_rng(5)
    strip=(v*4).astype(int); w=v*4%1
    shade=np.array([1.0,.93,1.05,.965])[strip]; ph=np.array([0,2.1,4.4,1.2])[strip]
    wob=.05*np.sin(2*np.pi*u+ph)+.025*np.sin(4*np.pi*u+ph*2)
    cathedral=np.sqrt((w-.5+wob)**2*9+(.35*np.sin(np.pi*u+ph))**2+.02)
    rings=.5+.5*np.sin(2*np.pi*(cathedral*6+.12*np.sin(6*np.pi*u+ph)))
    pores=r.normal(0,1,(n,n)); k=np.fft.fft2(pores)
    fx=np.fft.fftfreq(n)[None,:]*n; fy=np.fft.fftfreq(n)[:,None]*n
    pores=np.real(np.fft.ifft2(k*np.exp(-(fx/9)**2-(fy/150)**2))); pores/=pores.std()
    tone=shade*(1-.11*rings**2.2+.028*pores)
    c=np.array([int(tint[i:i+2],16)/255 for i in(0,2,4)])
    rgb=np.clip(tone[...,None]**np.array([.8,1,1.35])*c,0,1)
    im=bpy.data.images.new('Oak'+tint,n,n); im.pixels.foreach_set(np.dstack((rgb,np.ones((n,n)))).astype('f').ravel()); im.pack()
    return im
def material(k):
    if k in mats: return mats[k]
    m=mats[k]=bpy.data.materials.new(k); m.use_nodes=True
    p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    c=[(int(COL[k][i:i+2],16)/255)**2.2 for i in(0,2,4)]+[1]
    m.diffuse_color=c; p.inputs['Base Color'].default_value=c
    p.inputs['Metallic'].default_value=METAL.get(k,0); p.inputs['Roughness'].default_value=ROUGH.get(k,.58)
    if k.startswith('Oak'):
        t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=oak(COL[k]); m.node_tree.links.new(t.outputs[0],p.inputs['Base Color'])
    if k in('Lens','Stop','Wait','Run'):
        p.inputs['Emission Color'].default_value=c; p.inputs['Emission Strength'].default_value=.55 if k=='Lens' else .35
    if k=='Glass': p.inputs['Alpha'].default_value=.16; p.inputs['Roughness'].default_value=.05
    return m
groups={}; piv={}; state={'g':'Body','m':M.Identity(4)}
def group(name,pivot=(0,0,0)): state['g']=name; piv[name]=V(pivot)
class at:
    "Local frame for a sub-assembly"
    def __init__(s,loc=(0,0,0),rot=(0,0,0),mirror=False):
        s.m=M.Translation(loc)@M.Rotation(rot[2],4,'Z')@M.Rotation(rot[1],4,'Y')@M.Rotation(rot[0],4,'X')
        if mirror: s.m=M.Diagonal((-1,1,1,1))@s.m
    def __enter__(s): s.o=state['m']; state['m']=s.o@s.m
    def __exit__(s,*a): state['m']=s.o
def put(k,bm,grain=None):
    """Merge a finished piece. grain: length axis of the piece for wood UVs."""
    dst=groups.setdefault((state['g'],k),bmesh.new()); uv=dst.loops.layers.uv.verify()
    bm.normal_update(); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    X=state['m']; flip=X.determinant()<0
    lo=V([min(v.co[i] for v in bm.verts) for i in range(3)]); hi=V([max(v.co[i] for v in bm.verts) for i in range(3)])
    if grain is None: grain=max(range(3),key=lambda i:hi[i]-lo[i])
    oth=[i for i in range(3) if i!=grain]; mid=(lo+hi)/2; du=rnd.random(); st=rnd.randrange(4)
    vs={v:dst.verts.new(X@v.co) for v in bm.verts}
    for f in bm.faces:
        loops=list(f.loops); 
        if flip: loops.reverse()
        try: nf=dst.faces.new([vs[l.vert] for l in loops])
        except ValueError: continue
        nf.smooth=True
        n=f.normal; a=oth[0] if abs(n[oth[1]])>=abs(n[oth[0]]) else oth[1]
        end=abs(n[grain])>.8
        for l,nl in zip(loops,nf.loops):
            c=l.vert.co-mid
            if end: nl[uv].uv=(du+c[oth[1]]*.25,(st+.5+c[oth[0]]*4*.98)/4)
            else: nl[uv].uv=(du+c[grain],(st+.5+c[a]*4*.98)/4)
    bm.free()
def bev(bm,r,seg=2,ang=.5):
    if r<=0: return bm
    bm.normal_update()
    e=[e for e in bm.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>ang]
    bmesh.ops.bevel(bm,geom=e,offset=r,segments=seg,profile=.5,affect='EDGES',clamp_overlap=True)
    return bm
def box(k,c,d,r=.004,seg=1,grain=None):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co=V([v.co[i]*d[i]+c[i] for i in range(3)])
    put(k,bev(bm,min(r,min(d)*.45),seg),grain)
def frame(d):
    d=V(d).normalized(); return d.to_track_quat('Z','Y').to_matrix()
def cyl(k,a,b,r,seg=20,r2=None,b_=.0,bs=1):
    a,b=V(a),V(b); q=frame(b-a); L=(b-a).length; r2=r if r2 is None else r2
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r2,depth=L)
    for v in bm.verts: v.co=a+q@(v.co+V((0,0,L/2)))
    put(k,bev(bm,b_,bs,.9) if b_ else bm)
def ball(k,c,r,scale=(1,1,1),seg=14):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=seg//2+1,radius=r)
    for v in bm.verts: v.co=V([v.co[i]*scale[i]+c[i] for i in range(3)])
    put(k,bm)
def lathe(k,prof,c,axis,seg=24,closed=False):
    "prof: (radius, distance along axis)"
    q=frame(axis); bm=bmesh.new(); rows=[]
    for r,h in prof:
        rows.append([bm.verts.new(V(c)+q@V((r*math.cos(t),r*math.sin(t),h))) for t in [2*math.pi*i/seg for i in range(seg)]] if r>1e-6 else [bm.verts.new(V(c)+q@V((0,0,h)))])
    pairs=list(zip(rows,rows[1:]+rows[:1])) if closed else list(zip(rows,rows[1:]))
    for A,B in pairs:
        for i in range(seg):
            j=(i+1)%seg
            f=[A[i%len(A)],A[j%len(A)],B[j%len(B)],B[i%len(B)]]
            f=list(dict.fromkeys(f))
            if len(f)>2: bm.faces.new(f)
    if not closed:
        for R in(rows[0],rows[-1]):
            if len(R)>2: bm.faces.new(R)
    put(k,bm)
def fillet(pts,r,n=4):
    pts=[V(p) for p in pts]; out=[pts[0]]
    for a,b,c in zip(pts,pts[1:],pts[2:]):
        u,w=(a-b),(c-b); t=min(r,u.length*.48,w.length*.48); p,q=b+u.normalized()*t,b+w.normalized()*t
        for i in range(n+1):
            s=i/n; out.append((1-s)**2*p+2*s*(1-s)*b+s*s*q)
    return out+[pts[-1]]
def tube(k,pts,r,seg=10,bend=0,n=3,closed=False,radii=None):
    pts=fillet(pts,bend,n) if bend else [V(p) for p in pts]
    bm=bmesh.new(); rows=[]; N=len(pts); up=None
    for i,p in enumerate(pts):
        d=(pts[(i+1)%N]-pts[i-1]) if closed else (pts[min(i+1,N-1)]-pts[max(i-1,0)]); d.normalize()
        if up is None: up=V((0,0,1)) if abs(d.z)<.9 else V((1,0,0))
        s=d.cross(up).normalized(); up=s.cross(d).normalized(); rr=radii[i] if radii else r
        rows.append([bm.verts.new(p+rr*(math.cos(t)*s+math.sin(t)*up)) for t in [2*math.pi*j/seg for j in range(seg)]])
    for A,B in (list(zip(rows,rows[1:]+rows[:1])) if closed else zip(rows,rows[1:])):
        for j in range(seg): bm.faces.new((A[j],A[(j+1)%seg],B[(j+1)%seg],B[j]))
    if not closed: bm.faces.new(rows[0]); bm.faces.new(rows[-1])
    put(k,bm)
def loft(k,rings,cap=True,b_=0,grain=None):
    bm=bmesh.new(); R=[[bm.verts.new(p) for p in r] for r in rings]; n=len(R[0])
    for A,B in zip(R,R[1:]):
        for j in range(n): bm.faces.new((A[j],A[(j+1)%n],B[(j+1)%n],B[j]))
    if cap: bm.faces.new(R[0]); bm.faces.new(R[-1])
    put(k,bev(bm,b_),grain)
def prism(k,poly,a,b,plane='xz',r=.0,seg=2,grain=None):
    "Extruded outline. plane names the two outline axes."
    ax='xyz'; i,j=ax.index(plane[0]),ax.index(plane[1]); o=3-i-j
    def P(p,h): v=[0,0,0]; v[i],v[j],v[o]=p[0],p[1],h; return V(v)
    bm=bmesh.new(); A=[bm.verts.new(P(p,a)) for p in poly]; B=[bm.verts.new(P(p,b)) for p in poly]; n=len(poly)
    bm.faces.new(A); bm.faces.new(B)
    for q in range(n): bm.faces.new((A[q],A[(q+1)%n],B[(q+1)%n],B[q]))
    put(k,bev(bm,r,seg),grain)
def sheet(k,rows,th):
    "Thick smooth shell from a grid of points, thickness towards the inside."
    bm=bmesh.new(); G=[[bm.verts.new(p) for p in r] for r in rows]
    for A,B in zip(G,G[1:]):
        for j in range(len(A)-1): bm.faces.new((A[j],A[j+1],B[j+1],B[j]))
    bm.normal_update(); nr={v:v.normal.copy() for v in bm.verts}
    s=1 if sum(n.z for n in nr.values())>0 else -1
    H=[[bm.verts.new(v.co-s*th*nr[v]) for v in r] for r in G]
    for A,B in zip(H,H[1:]):
        for j in range(len(A)-1): bm.faces.new((A[j+1],A[j],B[j],B[j+1]))
    def side(p,q):
        for a in range(len(p)-1): bm.faces.new((p[a],p[a+1],q[a+1],q[a]))
    side(G[0],H[0]); side(G[-1],H[-1]); side([r[0] for r in G],[r[0] for r in H]); side([r[-1] for r in G],[r[-1] for r in H])
    put(k,bm)
def bolt(p,n,r=.009,k='Nickel',h=.005): p=V(p); cyl(k,p,p+V(n).normalized()*h,r,6)
def finish(name):
    col=bpy.data.collections.new(name); bpy.context.scene.collection.children.link(col); tot={}
    for (g,k),bm in groups.items():
        if not bm.faces: continue
        me=bpy.data.meshes.new(f'{g}_{k}')
        bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
        bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(me.name,me); col.objects.link(o)
        me.transform(M.Translation(-piv[g] if g in piv else V())); o.location=piv.get(g,V())
        me.materials.append(material(k)); me.set_sharp_from_angle(angle=math.radians(38))
        w=o.modifiers.new('W','WEIGHTED_NORMAL'); w.keep_sharp=True
        me.calc_loop_triangles(); tot[me.name]=len(me.loop_triangles)
    groups.clear()
    al=[o.matrix_basis@V(c) for o in col.objects for c in o.bound_box]
    print('#',name,'Meshes',len(tot),'Dreiecke',sum(tot.values()),'max',max(tot.values()),
      [[round(f(v[i] for v in al),3) for i in range(3)] for f in(min,max)])
    print('#',sorted(tot.items(),key=lambda t:-t[1])[:8])
    return col
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True); mats.clear(); groups.clear()
def save(name):
    bpy.ops.export_scene.gltf(filepath=str(root/f'{name}.glb'),export_apply=True); bpy.ops.wm.save_as_mainfile(filepath=str(root/f'{name}.blend'),compress=True)

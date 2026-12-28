"""Shared by build.py: kit import, curved body panels with real openings, wheel, export with manifest."""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
here=Path(__file__).resolve().parent; sys.path.append(str(here.parents[2]/'opus-vergleich'))
import kit, json, hashlib
from kit import *
from mathutils.geometry import delaunay_2d_cdt
MAT=dict(Nickel='Metal',Glass='Glass',Lens='Neon'); GLASS_T=.75
def lerp(tab,t):
    if t<=tab[0][0]: return tab[0][1]
    for (a,p),(b,q) in zip(tab,tab[1:]):
        if t<=b: return p+(q-p)*(t-a)/(b-a)
    return tab[-1][1]
def smooth(t): t=min(max(t,0),1); return t*t*(3-2*t)
def rnd_(poly,r,n=2):
    "Round every corner of an outline"
    out=[]; N=len(poly); P=[V((*p,0)) for p in poly]
    for i in range(N):
        a,b,c=P[i-1],P[i],P[(i+1)%N]; f=fillet([a.lerp(b,.5),b,b.lerp(c,.5)],r,n); out+=[(p.x,p.y) for p in f[1:-1]]
    return out
def arc(cy,cz,r,zmin,n=12):
    "Wheel opening from the front sill over the axle to the rear sill"
    a=math.asin((zmin-cz)/r); return [(cy-r*math.cos(t),cz+r*math.sin(t)) for t in[a+(math.pi-2*a)*i/n for i in range(n+1)]]
def inside(poly,x,y):
    c=False
    for (a,b),(d,e) in zip(poly,poly[1:]+poly[:1]):
        if (b>y)!=(e>y) and x<(d-a)*(y-b)/(e-b)+a: c=not c
    return c
def skin(k,poly,P,th,holes=(),us=(),vs=(),e=.008,back_=True):
    "Closed panel. P(u,v,depth) places it in space; e is the soft edge towards outline and openings."
    pts=[];ed=[]
    for L in (poly,*holes):
        i=len(pts); n=len(L); pts+=[V(p) for p in L]; ed+=[(i+j,i+(j+1)%n) for j in range(n)]
    lo=[min(p[i] for p in poly) for i in(0,1)]; hi=[max(p[i] for p in poly) for i in(0,1)]
    for u in us:
        if lo[0]+.02<u<hi[0]-.02: i=len(pts); pts+=[V((u,lo[1]-1)),V((u,hi[1]+1))]; ed.append((i,i+1))
    for v in vs:
        if lo[1]+.02<v<hi[1]-.02: i=len(pts); pts+=[V((lo[0]-1,v)),V((hi[0]+1,v))]; ed.append((i,i+1))
    co,_,fs,*_=delaunay_2d_cdt(pts,ed,[],0,1e-5)
    keep=[]
    for f in fs:
        x,y=[sum(co[i][j] for i in f)/3 for j in(0,1)]
        if inside(list(poly),x,y) and not any(inside(list(h),x,y) for h in holes): keep.append(f)
    bm=bmesh.new(); vv={i:bm.verts.new((*co[i],0)) for f in keep for i in f}
    for f in keep: bm.faces.new([vv[i] for i in f])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    bmesh.ops.dissolve_limit(bm,angle_limit=.001,verts=[],edges=[x for x in bm.edges if len(x.link_faces)==2 and not any(all(abs(w.co[a]-q)<1e-5 for w in x.verts) for a,Q in((0,us),(1,vs)) for q in Q)])
    flat=bm.copy(); bmesh.ops.triangulate(flat,faces=flat.faces); back=[[tuple(v.co.xy) for v in f.verts] for f in flat.faces]; flat.free()     # cut in the flat outline: bent outlines with a notch would fold
    edge0=[[tuple(v.co.xy) for v in x.verts] for x in bm.edges if x.is_boundary]
    if e>0: bmesh.ops.inset_region(bm,faces=bm.faces[:],thickness=e,use_boundary=True,use_even_offset=True)
    bm.normal_update(); bmesh.ops.triangulate(bm,faces=bm.faces,ngon_method='EAR_CLIP')
    bm.normal_update(); sg=sum(f.normal.z*f.calc_area() for f in bm.faces)
    for f in bm.faces:
        if f.normal.z*sg<0 and f.calc_area()>1e-7: print('FOLD',k,[tuple(round(x,3) for x in q) for q in poly[:3]],[tuple(round(x,3) for x in v.co.xy) for v in f.verts])
    rim={v for v in bm.verts if v.is_boundary}; key={tuple(round(q,5) for q in v.co.xy):v for v in rim}
    uv={v:v.co.xy.copy() for v in bm.verts}
    B={}
    def bv(p):
        q=(round(p[0],5),round(p[1],5))
        if q not in B: B[q]=bm.verts.new(P(p[0],p[1],th))
        return B[q]
    if not back_:             # no reverse, but side walls down to th, so that nothing floats in front of the panel it sits on
        if th>e+.001:
            for a,b in edge0: A,Z=[key[tuple(round(q,5) for q in p)] for p in(a,b)]; bm.faces.new((A,Z,bv(b),bv(a)))
            bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        for v,(x,y) in uv.items(): v.co=P(x,y,e if v in rim else 0)
        fl=[f for f in bm.faces if all(v in uv for v in f.verts)]; c=back[0]; a=sum(p[0] for p in c)/len(c); b=sum(p[1] for p in c)/len(c); n=P(a,b,-1)-P(a,b,0)
        bm.normal_update(); f=max(fl,key=lambda f:f.calc_area())
        if f.normal.dot(n)<0: bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
        return addraw(k,bm)
    for f in back: bm.faces.new([bv(p) for p in f][::-1])
    for a,b in edge0 if k!='Glass' else ():   # glass edges sit inside the frame
        A,Z=[key[tuple(round(q,5) for q in p)] for p in(a,b)]; bm.faces.new((A,Z,bv(b),bv(a)))
    for v,(x,y) in uv.items(): v.co=P(x,y,e if v in rim else 0)
    if k=='Glass':
        for f in bm.faces:
            f.normal_update(); u,v=map(lambda i:sum(p[i] for p in back[0])/len(back[0]),(0,1)); n=P(u,v,-1)-P(u,v,0)
            isb=all(w in B.values() for w in f.verts)
            if (f.normal.dot(n)<0)!=isb: f.normal_flip()
        return addraw(k,bm)
    put(k,bm)
def addraw(k,bm):
    count(bm); dst=groups.setdefault((state['g'],k),bmesh.new()); dst.loops.layers.uv.verify(); X=state['m']; flip=X.determinant()<0; vs={v:dst.verts.new(X@v.co) for v in bm.verts}
    for f in bm.faces: l=[vs[v] for v in f.verts]; dst.faces.new(l[::-1] if flip else l).smooth=True
    bm.free()
tally={}
def count(bm):
    f=sys._getframe()
    while f and not f.f_code.co_filename.endswith('build.py'): f=f.f_back
    if f: k=(f.f_code.co_name,f.f_lineno); tally[k]=tally.get(k,0)+sum(len(q.verts)-2 for q in bm.faces)
_put=kit.put
def put(k,bm,grain=None): count(bm); _put(k,bm,grain)
kit.put=put
def lid(k,rows):
    "Single-sided sheet, visible from above only"
    bm=bmesh.new(); G=[[bm.verts.new(p) for p in r] for r in rows]
    for A,B in zip(G,G[1:]):
        for j in range(len(A)-1): bm.faces.new((A[j],A[j+1],B[j+1],B[j]))
    bm.normal_update()
    if sum(f.normal.z for f in bm.faces)<0: bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
    addraw(k,bm)
def grow(poly,d):
    "Offset an outline outwards (d>0) or inwards"
    n=len(poly); A=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(poly,poly[1:]+poly[:1])); s=1 if A>0 else -1; o=[]
    for i in range(n):
        a,b,c=[V(poly[j%n]) for j in(i-1,i,i+1)]; u,w=(b-a).normalized(),(c-b).normalized(); m=V((u.y,-u.x))*s; q=V((w.y,-w.x))*s; t=(m+q)/(1+m.dot(q)); o.append(tuple(b+t*d))
    return o
def pane(hole,P,seal=.022,depth=.016,us=(),vs=()):
    "Glass sunk into an opening, with a dark seal around it"
    skin('Glass',grow(hole,.004),lambda u,v,d:P(u,v,d+depth),.008,us=us,vs=vs,e=0)
    skin('Black',grow(hole,seal),lambda u,v,d:P(u,v,d-.005),.014,[grow(hole,-.012)],us=us,vs=vs,e=0)
def rim(cy,cz,r,zmin,rr,drop=0,n=12):
    "Points at radius rr on the same rays as arc(cy,cz,r,zmin,n), with both ends drawn down by drop"
    a=math.asin((zmin-cz)/r); p=[(cy-rr*math.cos(t),cz+rr*math.sin(t)) for t in[a+(math.pi-2*a)*i/n for i in range(n+1)]]
    return [(p[0][0],p[0][1]-drop)]+p+[(p[-1][0],p[-1][1]-drop)] if drop else p
def flare(cy,cz,r,zmin,x0,x1):
    E=[(x,rim(cy,cz,r,zmin,r+d,.035)) for x,d in((x0,-.006),(x1,-.006),(x1-.004,.026),(x0+.02,.046))]
    loft('Black',[[V((x,*p[i])) for x,p in E] for i in range(len(E[0][1]))])
def house(cy,cz,r,zmin,xi,xo,drop=.10):
    "Wheel housing: inner wall and arched liner"
    a,b=[rim(cy,cz,r,zmin,r+d,drop) for d in(.010,.016)]
    prism('Black',b,xi-.012,xi,'yz'); loft('Black',[[V((x,*q[i])) for x,q in((xi-.006,a),(xo,a),(xo,b),(xi-.006,b))] for i in range(len(a))])
def wheel(name,c,R,W,seg=20,N=6):
    "Axis X. Tyre and rim are each symmetric about the hub, because the game centres a mesh by its box."
    group(name,c); o=V(c); s=1 if c[0]>0 else -1; h=W/2; ri=R*.62
    half=[(ri,h*.94),(R*.80,h),(R*.94,h*.93),(R,h*.66)]
    ringed('Rubber',[(r,-x) for r,x in half]+[(r,x) for r,x in half[::-1]],o,seg)
    ringed('Nickel',[(ri+.004,s*h*.84),(ri+.004,s*h*1.0),(ri-.022,s*h*1.0),(ri-.034,s*h*.50)],o,seg)
    ringed('Nickel',[(ri+.002,-s*h*1.0),(ri-.02,-s*h*1.0)],o,seg)
    for x in(h*.42,-h*.93): disc('Rubber',o,s*x,ri+.004,seg,s if x>0 else -s)
    for i in range(N):
        with at(o,(i*2*math.pi/N,0,0)):
            loft('Nickel',[[V((s*x,y,z)) for x,y in((h*.38,-w),(h*.38,w),(f,w*.75),(f,-w*.75))] for z,w,f in((.03,.034,h*.86),(ri-.020,.050,h*.74))],cap=False)
    lathe('Nickel',[(.070,h*.38),(.070,h*.84),(.045,h*.98)],o,(s,0,0),8)
def ringed(k,prof,o,seg):
    "Lathe about X without closing the section; faces point away from the section's middle"
    bm=bmesh.new(); mr=sum(p[0] for p in prof)/len(prof); mx=sum(p[1] for p in prof)/len(prof)
    if len(prof)==2: mr,mx=0,0
    elif len(prof)<5: mr=prof[0][0]*.5+prof[-1][0]*.5+.004; mx*=.6
    Q=[[bm.verts.new(o+V((x,r*math.sin(t),r*math.cos(t)))) for t in[2*math.pi*i/seg for i in range(seg)]] for r,x in prof]
    fs=[]
    for j,(A,B) in enumerate(zip(Q,Q[1:])):
        (r0,x0),(r1,x1)=prof[j],prof[j+1]; nr,nx=x1-x0,-(r1-r0); cr,cx=(r0+r1)/2-mr,(x0+x1)/2-mx
        if nr*cr+nx*cx<0: nr,nx=-nr,-nx
        for i in range(seg):
            f=bm.faces.new((A[i],A[(i+1)%seg],B[(i+1)%seg],B[i])); f.normal_update(); t=2*math.pi*(i+.5)/seg
            if f.normal.dot(V((nx,nr*math.sin(t),nr*math.cos(t))))<0: f.normal_flip()
    addraw(k,bm)
def disc(k,o,x,r,seg,sgn):
    bm=bmesh.new(); f=bm.faces.new([bm.verts.new(o+V((x,r*math.sin(t),r*math.cos(t)))) for t in[2*math.pi*i/seg for i in range(seg)]]); f.normal_update()
    if f.normal.x*sgn<0: f.normal_flip()
    addraw(k,bm)
def addopen(k,bm,inside_):
    count(bm)
    for f in bm.faces:
        f.normal_update()
        if f.normal.dot(f.calc_center_median()-inside_)<0: f.normal_flip()
    dst=groups.setdefault((state['g'],k),bmesh.new()); dst.loops.layers.uv.verify(); vs={v:dst.verts.new(v.co) for v in bm.verts}
    for f in bm.faces: dst.faces.new([vs[v] for v in f.verts]).smooth=True
    bm.free()
def deliver(asset,extra):
    objs={}; tot=0; col=bpy.data.collections.new(asset); bpy.context.scene.collection.children.link(col)
    for (g,k),bm in list(groups.items()):
        h=COL[k].upper(); name=f'{g}_{h}'; assert name not in objs,name
        bmesh.ops.dissolve_degenerate(bm,dist=1e-5,edges=bm.edges); bmesh.ops.triangulate(bm,faces=bm.faces); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
        me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        vs=[v.co for v in me.vertices]; lo,hi=[V([f(v[i] for v in vs) for i in range(3)]) for f in(min,max)]; c=(lo+hi)/2
        if piv.get(g,V()).length>0: assert (c-piv[g]).length<2e-5,(name,c,piv[g]); c=piv[g]
        me.transform(M.Translation(-c)); o=bpy.data.objects.new(name,me); col.objects.link(o); o.location=c
        me.materials.append(material(k)); me.set_sharp_from_angle(angle=math.radians(38)); w=o.modifiers.new('W','WEIGHTED_NORMAL'); w.keep_sharp=True
        n=len(me.polygons); tot+=n
        objs[name]=dict(center=[round(x,5) for x in c],size=[round(x,5) for x in hi-lo],color=[int(h[i:i+2],16) for i in(0,2,4)],transparency=GLASS_T if k=='Glass' else 0,material=MAT.get(k,'SmoothPlastic'),triangles=n)
    groups.clear(); bpy.ops.object.select_all(action='SELECT'); bpy.context.view_layer.objects.active=col.objects[0]; bpy.ops.object.convert(target='MESH')
    bpy.context.preferences.filepaths.save_version=0; glb=here/f'{asset}.glb'
    bpy.ops.export_scene.gltf(filepath=str(glb),export_apply=True,export_texcoords=False); bpy.ops.wm.save_as_mainfile(filepath=str(here/f'{asset}.blend'),compress=True)
    lo=[min(o['center'][i]-o['size'][i]/2 for o in objs.values()) for i in range(3)]; hi=[max(o['center'][i]+o['size'][i]/2 for o in objs.values()) for i in range(3)]
    d=dict(asset=asset,sha256=hashlib.sha256(glb.read_bytes()).hexdigest(),frame='local',triangles=tot,forward=[0,-1,0],
        bounds=dict(min=[round(x,4) for x in lo],max=[round(x,4) for x in hi],size=[round(b-a,4) for a,b in zip(lo,hi)]),objects=dict(sorted(objs.items())),**extra)
    (here/'manifest.json').write_text(json.dumps(d,indent=1),encoding='utf8')
    print('#',asset,len(objs),'Meshes',tot,'Dreiecke',d['bounds']); [print('#  ',n,o['triangles']) for n,o in sorted(objs.items())]

def grid(k,rows,see):
    "Single-sided surface facing the point see(face centre)"
    bm=bmesh.new(); G=[[bm.verts.new(p) for p in r] for r in rows]
    for A,B in zip(G,G[1:]):
        for j in range(len(A)-1): bm.faces.new((A[j],A[j+1],B[j+1],B[j]))
    for f in bm.faces:
        f.normal_update(); c=f.calc_center_median()
        if f.normal.dot(V(see(c))-c)<0: f.normal_flip()
    addraw(k,bm)
def along(k,path,sec,mirror=True):
    "Section (outward, z) swept along a plan path; path is the half from the centre outwards"
    P=[V((x,y,0)) for x,y in path]; full=[V((-p.x,p.y,0)) for p in P[:0:-1]]+P if mirror else P; R=[]
    for i,p in enumerate(full):
        a=(p-full[i-1]).normalized() if i else None; b=(full[i+1]-p).normalized() if i<len(full)-1 else None
        a=a or b; b=b or a; n1=V((a.y,-a.x,0)); n2=V((b.y,-b.x,0)); n=(n1+n2)/(1+n1.dot(n2)); R.append([p+n*d+V((0,0,z)) for d,z in sec])
    loft(k,R)

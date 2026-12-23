"""Shared by build.py and trailer.py: kit import, wheel, export with manifest."""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
here=Path(__file__).resolve().parent; sys.path.insert(0,str(here.parent.parent/'opus-vergleich'))
import kit, json, hashlib
from kit import *
COL['Plank']='c8905b'; ROUGH['Plank']=.6
MAT=dict(Nickel='Metal',Graphite='Metal',Lens='Neon',Plank='Wood')
UP=Path.home()/'RobloxUploads'
class scaled(at):
    "Local frame at loc, mirrored for the -X side, then scaled."
    def __init__(s,loc,mirror,sc):
        s.m=M.Translation(loc)@M.Diagonal((-1 if mirror else 1,1,1,1))@M.Diagonal((*sc,1))
def wheel(name,c,sc,seg=32,N=16,lite=False):
    """Axis X, outside +X. Every mesh is symmetric about c in all three axes (bounding box), because
    the game centres each mesh on the hub by its box. N and seg must be multiples of 4."""
    assert N%4==0 and seg%4==0; group(name,c); ax=(1,0,0); o=(0,0,0)
    with scaled(c,c[0]<0,sc):
        half=[(.158,.100),(.208,.1195),(.266,.109),(.287,.074)]
        prof=[(r,-x) for r,x in half]+[(.291,0)]+[(r,x) for r,x in half[::-1]]
        lathe('Rubber',prof,o,ax,seg,closed=True)
        for side in(-1,1):          # directional lugs wrapping over the shoulder, open underneath
            for i in range(N):
                a0=2*math.pi*(i+(.5 if side>0 else 0))/N; bm=bmesh.new(); R=[]
                for x,r,sw,w,h in((-.006,.289,0,.036,.019),(.076,.283,.13,.042,.020),(.111,.255,.175,.040,.0108)):
                    a=a0+sw; n=V((0,math.sin(a),math.cos(a))); t=V((0,math.cos(a),-math.sin(a)))
                    if x>.10: n=(n*.6+V((side*.8,0,0))).normalized()
                    p=V((side*x,r*math.sin(a),r*math.cos(a)))
                    R.append([bm.verts.new(q) for q in(p-t*w/2-n*.006,p-t*w*.36+n*h,p+t*w*.36+n*h,p+t*w/2-n*.006)])
                for A,B in zip(R,R[1:]):
                    for j in range(3): bm.faces.new((A[j],A[j+1],B[j+1],B[j]))
                bm.faces.new(R[0]); bm.faces.new(R[-1]); 
                bm.normal_update(); mid=V((side*.05,.2*math.sin(a0+.1),.2*math.cos(a0+.1)))
                addopen('Rubber',bm,mid)
        lathe('Graphite',[(.160,-.099),(.160,.099),(.148,.099),(.139,.03),(.139,-.099)],o,ax,seg,closed=True)
        for s in(-1,1): # bead rings on both faces keep the box centred
            pr=[(.146,s*.099),(.149,s*.107),(.161,s*.107),(.164,s*.099)] if s>0 else [(.146,-.099),(.155,-.107),(.164,-.099)]
            lathe('Nickel',pr,o,ax,seg,closed=True)
        ro=lambda f:[math.hypot((v.co.y-c[1])/sc[1],(v.co.z-c[2])/sc[2]) for v in f.verts]
        for k,t in(('Rubber',lambda r:all(.1<x<.1585 for x in r)),('Graphite',lambda r:all(x>.1595 for x in r))): # tyre bore and rim seat face each other, never seen
            g=groups[(name,k)]; bmesh.ops.delete(g,geom=[f for f in g.faces if t(ro(f))],context='FACES_ONLY')
        n=5 if lite else 6
        for i in range(n):
            with at(o,(i*2*math.pi/n,0,0)):
                if lite: loft('Graphite',[[V((.03+dx,dy,z)) for dx,dy in((0,-w),(0,w),(.026,w*.7),(.026,-w*.7))] for z,w in((.04,.022),(.142,.017))])
                else:
                    for s in(-1,1): loft('Graphite',[[V((.030+dx,s*y0+dy,z)) for dx,dy in((0,-w),(0,w),(.022,w*.7),(.022,-w*.7))] for z,y0,w in((.045,.012,.010),(.095,.018,.009),(.143,.030,.011))])
        lathe('Graphite',[(.056,-.06),(.056,.035),(.046,.05),(0,.05)],o,ax,16 if lite else 20)
        lathe('Rubber',[(.030,.049),(.027,.068),(0,.072)],o,ax,12 if lite else 16)   # cap
        for i in range(4):
            a=math.pi/4+i*math.pi/2; bolt((.049,.040*math.sin(a),.040*math.cos(a)),ax,.0065,'Nickel',.010)
def addopen(k,bm,inside):
    "Add an open piece whose faces must point away from `inside` (put() would guess)."
    for f in bm.faces:
        if f.normal.dot(f.calc_center_median()-inside)<0: f.normal_flip()
    dst=groups.setdefault((state['g'],k),bmesh.new()); dst.loops.layers.uv.verify()
    X=state['m']; flip=X.determinant()<0; vs={v:dst.verts.new(X@v.co) for v in bm.verts}
    for f in bm.faces:
        l=[vs[v] for v in f.verts]; nf=dst.faces.new(l[::-1] if flip else l); nf.smooth=True
    bm.free()
def deliver(asset,off,frame,extra,glb,blend,man):
    "One mesh and one plain material per object, origin at its box centre, manifest from real vertices."
    objs={}; tot=0
    col=bpy.data.collections.new(asset); bpy.context.scene.collection.children.link(col)
    for (g,k),bm in list(groups.items()):
        h=COL[k].upper(); name=f'{g}_{h}'; assert name not in objs,name
        bmesh.ops.dissolve_degenerate(bm,dist=1e-6,edges=bm.edges)
        bmesh.ops.triangulate(bm,faces=bm.faces)
        me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        vs=[v.co for v in me.vertices]; lo,hi=[V([f(v[i] for v in vs) for i in range(3)]) for f in(min,max)]
        c=(lo+hi)/2
        if piv.get(g,V()).length>0:
            assert (c-piv[g]).length<2e-5,(name,c,piv[g]); c=piv[g]
        me.transform(M.Translation(-c)); o=bpy.data.objects.new(name,me); col.objects.link(o); o.location=c+V(off)
        me.materials.append(material(k)); me.set_sharp_from_angle(angle=math.radians(38))
        w=o.modifiers.new('W','WEIGHTED_NORMAL'); w.keep_sharp=True
        n=len(me.polygons); assert n<=10000; tot+=n
        objs[name]=dict(center=[round(x,5) for x in c+V(off)],size=[round(x,5) for x in hi-lo],color=[int(h[i:i+2],16) for i in(0,2,4)],
            transparency=0,material=MAT.get(k,'SmoothPlastic'),triangles=n)
    groups.clear()
    bpy.ops.object.select_all(action='SELECT'); bpy.context.view_layer.objects.active=col.objects[0]; bpy.ops.object.convert(target='MESH')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.export_scene.gltf(filepath=str(UP/glb),export_apply=True,export_texcoords=False); bpy.ops.wm.save_as_mainfile(filepath=str(here/blend),compress=True)
    d=dict(asset=asset,sha256=hashlib.sha256((UP/glb).read_bytes()).hexdigest(),frame=frame,triangles=tot,objects=dict(sorted(objs.items())),**extra)
    (here/man).write_text(json.dumps(d,indent=1),encoding='utf8')
    print('#',asset,len(objs),'Meshes',tot,'Dreiecke'); [print('#  ',n,o['triangles'],o['center'],o['size']) for n,o in sorted(objs.items())]

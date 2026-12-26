"""Shared by build.py, verify.py and render.py: kit import, wheel, export with manifest. Taken from ../../quad and ../../vehicles."""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
here=Path(__file__).resolve().parent; sys.path.insert(0,str(here.parents[2]/'opus-vergleich'))
import kit, json, hashlib
from kit import *
MAT=dict(Nickel='Metal',Graphite='Metal',Lens='Neon'); FACET=('Sand','Brand','Black')
def raw(k,bm,inside=None):
    "Add an open piece. inside: faces point away from this point."
    bm.normal_update()
    if inside is not None:
        for f in bm.faces:
            if f.normal.dot(f.calc_center_median()-inside)<0: f.normal_flip()
    dst=groups.setdefault((state['g'],k),bmesh.new()); dst.loops.layers.uv.verify(); X=state['m']; flip=X.determinant()<0
    vs={v:dst.verts.new(X@v.co) for v in bm.verts}
    for f in bm.faces: l=[vs[v] for v in f.verts]; dst.faces.new(l[::-1] if flip else l).smooth=True
    bm.free()
def ring(k,prof,seg):
    "Turned strip about X, open section. prof (r,x) runs so that the visible side lies left of the path (from +x to -x: outside)."
    bm=bmesh.new(); Q=[[bm.verts.new((x,r*math.sin(t),r*math.cos(t))) for t in[2*math.pi*i/seg for i in range(seg)]] for r,x in prof]
    for j,(A,B) in enumerate(zip(Q,Q[1:])):
        (r0,x0),(r1,x1)=prof[j],prof[j+1]; nr,nx=x0-x1,r1-r0
        for i in range(seg):
            f=bm.faces.new((A[i],A[(i+1)%seg],B[(i+1)%seg],B[i])); f.normal_update(); t=2*math.pi*(i+.5)/seg
            if f.normal.dot(V((nx,nr*math.sin(t),nr*math.cos(t))))<0: f.normal_flip()
    raw(k,bm)
def wheel(name,c,seg=24,N=12):
    "Axis X, outside +X, radius .30, width .25. Quarter-turn symmetric, so every mesh has its box centre on the hub."
    group(name,c)
    with at(c):
        X=state['m']
        if c[0]<0: state['m']=X@M.Diagonal((-1,1,1,1))
        ring('Rubber',[(.176,.098),(.232,.116),(.268,.098),(.272,0),(.268,-.098),(.232,-.116),(.176,-.098)],seg)
        for side in(-1,1):
            for i in range(N):      # coarse blocks: centre bar, then a claw over the shoulder
                a=2*math.pi*(i+(.5 if side>0 else 0))/N; bm=bmesh.new(); q=lambda x,r,t:bm.verts.new((side*x,r*math.sin(t),r*math.cos(t)))
                A=[(.003,.266,.300,0,.085,.003),(.066,.264,.300,.13,.105,.066),(.104,.250,.291,.19,.105,.112),(.112,.222,.244,.21,.080,.125)]
                lo=[[q(x,r,a+k+d) for d in(-w,w)] for x,r,_,k,w,_ in A]; up=[[q(x,r,a+k+d*.80) for d in(-w,w)] for _,_,r,k,w,x in A]
                for j in range(3):
                    bm.faces.new((up[j][0],up[j][1],up[j+1][1],up[j+1][0]))
                    for e in(0,1): bm.faces.new((lo[j][e],lo[j+1][e],up[j+1][e],up[j][e]))
                for j in(0,3): bm.faces.new((lo[j][0],lo[j][1],up[j][1],up[j][0]))
                raw('Rubber',bm,V((side*.055,.245*math.sin(a+.12),.245*math.cos(a+.12))))
        # rim: outer lip, well, deep open back
        ring('Graphite',[(.146,.030),(.158,.104),(.178,.104)],seg)
        ring('Graphite',[(.178,-.104),(.160,-.104),(.148,.030)],seg)
        ring('Nickel',[(.166,.102),(.170,.110),(.187,.110),(.190,.100)],seg); ring('Nickel',[(.190,-.100),(.187,-.110),(.170,-.110),(.166,-.102)],seg)
        lathe('Graphite',[(0,.026),(.152,.026),(.152,.036),(0,.036)],(0,0,0),(1,0,0),12)
        for i in range(6):          # wedge spokes, wide at the rim
            with at((0,0,0),(i*math.pi/3,0,0)):
                loft('Graphite',[[V((x,y,z)) for x,y in((.032,-w),(.032,w),(f,w*.45),(f,-w*.45))] for z,w,f in((.030,.018,.092),(.152,.044,.078))])
                box('Nickel',(.102,0,.159),(.014,.016,.018),0)
        lathe('Graphite',[(.050,.03),(.050,.090),(.030,.100),(0,.100)],(0,0,0),(1,0,0),6)
        state['m']=X
def deliver(asset,extra):
    objs={}; tot=0; col=bpy.data.collections.new(asset); bpy.context.scene.collection.children.link(col)
    for (g,k),bm in list(groups.items()):
        h=COL[k].upper(); name=f'{g}_{h}'; assert name not in objs,name
        bmesh.ops.dissolve_degenerate(bm,dist=1e-5,edges=bm.edges); bmesh.ops.triangulate(bm,faces=bm.faces); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
        me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        vs=[v.co for v in me.vertices]; lo,hi=[V([f(v[i] for v in vs) for i in range(3)]) for f in(min,max)]; c=(lo+hi)/2
        if piv.get(g,V()).length>0: assert (c-piv[g]).length<2e-5,(name,c,piv[g]); c=piv[g]
        me.transform(M.Translation(-c)); o=bpy.data.objects.new(name,me); col.objects.link(o); o.location=c
        me.materials.append(material(k)); me.set_sharp_from_angle(angle=math.radians(12 if k in('Sand','Brand') else 30)); w=o.modifiers.new('W','WEIGHTED_NORMAL'); w.keep_sharp=True
        n=len(me.polygons); tot+=n
        objs[name]=dict(center=[round(x,5) for x in c],size=[round(x,5) for x in hi-lo],color=[int(h[i:i+2],16) for i in(0,2,4)],transparency=0,material=MAT.get(k,'SmoothPlastic'),triangles=n)
    groups.clear(); bpy.ops.object.select_all(action='SELECT'); bpy.context.view_layer.objects.active=col.objects[0]; bpy.ops.object.convert(target='MESH')
    bpy.context.preferences.filepaths.save_version=0; glb=here/f'{asset}.glb'
    bpy.ops.export_scene.gltf(filepath=str(glb),export_apply=True,export_texcoords=False); bpy.ops.wm.save_as_mainfile(filepath=str(here/f'{asset}.blend'),compress=True)
    lo=[min(o['center'][i]-o['size'][i]/2 for o in objs.values()) for i in range(3)]; hi=[max(o['center'][i]+o['size'][i]/2 for o in objs.values()) for i in range(3)]
    d=dict(asset=f'V2_{asset}',sha256=hashlib.sha256(glb.read_bytes()).hexdigest(),frame='local',triangles=tot,forward=[0,-1,0],
        bounds=dict(min=[round(x,4) for x in lo],max=[round(x,4) for x in hi],size=[round(b-a,4) for a,b in zip(lo,hi)]),objects=dict(sorted(objs.items())),**extra)
    (here/'manifest.json').write_text(json.dumps(d,indent=1),encoding='utf8')
    print('#',asset,len(objs),'Meshes',tot,'Dreiecke',d['bounds']); [print('#  ',n,o['triangles'],o['size']) for n,o in sorted(objs.items())]

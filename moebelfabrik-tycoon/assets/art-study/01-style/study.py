# AS-01 | Blender 5.1 --background --factory-startup --python study.py -- A
import bpy as b, bmesh, sys, json, math
from mathutils import Vector
from mathutils.kdtree import KDTree
from pathlib import Path
import numpy as np

root=Path(__file__).parent
style=sys.argv[sys.argv.index('--')+1]
assert style in ('A','B')
warm=style=='A'
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene
sc.unit_settings.system='METRIC'
sc.render.engine='CYCLES'
sc.cycles.samples=8
sc.cycles.max_bounces=4
sc.cycles.use_denoising=True
sc.render.resolution_x,sc.render.resolution_y=1440,960
sc.render.resolution_percentage=100
sc.world=b.data.worlds.new("Sky")
sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.68,.81,1,1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value=.68
sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=.35

# Grain along U at a fixed 1 metre repeat
v,u=np.mgrid[:512,:512]/512
t=2*np.pi*(v*58+0.38*np.sin(2*np.pi*u+8*np.sin(6.283185*v))+.14*np.sin(12.56637*u))
tone=.77+.09*np.sin(t)+.05*np.sin(t*3)+.06*np.cos(t/2)+np.random.default_rng(42).normal(0,.026,t.shape)
img=b.data.images.new('Grain',512,512)
img.pixels.foreach_set(np.stack([tone]*3+[np.ones_like(tone)],axis=-1).astype('f').ravel())
img.pack()
mats={}
def mat(k,h,metal=0):
    m=mats[k]=b.data.materials.new(k)
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    c=[(x/255)**2.2 for x in bytes.fromhex(h)]+[1]
    m.diffuse_color=c
    p.inputs['Base Color'].default_value=c
    p.inputs['Metallic'].default_value=metal
    p.inputs['Roughness'].default_value=.39 if metal else .6
    if k.startswith('Oak'):
        tx=m.node_tree.nodes.new('ShaderNodeTexImage')
        tx.image=img
        tx.location=(-430,310)
        tint=img.copy()
        tint.name=k
        rgb=np.clip((tone/.79)[:,:,None]*np.array(c[:3])**(1/2.2),0,1)
        tint.pixels.foreach_set(np.dstack((rgb,np.ones_like(tone))).astype('f').ravel())
        tint.pack()
        tx.image=tint
        m.node_tree.links.new(tx.outputs[0],p.inputs['Base Color'])
for k,a,d in [('Oak','dda165','e8bf8c'),('OakDark','b57340','c8905b'),('Steel','19484b','263045'),('Brand','39aaa0','3855fa'),('Panel','ded8c9','f8fafc'),('Stone','b3ada2','b8c2ce'),('Glass','779ba4','738cad'),('Ink','20282f','182132'),('White','fff6e3','ffffff'),('Leather','75432b','43506b')]:
    mat(k,a if warm else d)
mat('Nickel','b1bfc5',.7)
groups={}
def part(g,p):
    groups[g]=(Vector(p),{})
def box(g,k,p,d,r=.004,axis=None):
    origin,batches=groups[g]
    if k not in batches:
        batches[k]=bmesh.new()
    bm=batches[k]
    tmp=bmesh.new()
    if axis is None:
        bmesh.ops.create_cube(tmp,size=1)
    else:
        bmesh.ops.create_cone(tmp,cap_ends=True,segments=24,radius1=.5,radius2=.5,depth=1)
        if axis!=2:
            for a in tmp.verts:
                a.co[axis],a.co.z=a.co.z,-a.co[axis]
    for a in tmp.verts:
        a.co=Vector([x*y for x,y in zip(a.co,d)])+Vector(p)-origin
    bmesh.ops.bevel(tmp,geom=list(tmp.edges),offset=min(r,min(d)*.24),segments=3,affect='EDGES',clamp_overlap=True)
    tmp.normal_update()
    verts={a:bm.verts.new(a.co) for a in tmp.verts}
    uv=bm.loops.layers.uv.verify()
    for f in tmp.faces:
        face=bm.faces.new([verts[a] for a in f.verts])
        axes=sorted(range(3),key=lambda i:abs(f.normal[i]))[:2]
        i,j=sorted(axes,key=lambda i:-d[i])
        for l in face.loops:
            x=l.vert.co
            l[uv].uv=(x[i]+p[2]*.73,x[j]+p[0]*.37)
    tmp.free()

# Wall section with recessed ribbon windows and projecting lintel
part('Hall',(0,1.65,0))
def wall(k,*a): box('Hall',k,a[:3],a[3:])
wall('Stone',0,1.65,.19,5.6,.24,.38)
for i in range(7):
    x=(i-3)*.8
    for z,h in ((.85,.94),(2.65,.5)):
        wall('Panel',x,1.65,z,.8,.18,h)
    wall('Glass',x,1.7075,1.86,.8,.035,1.08)
    wall('Steel',x-.377,1.615,1.86,.046,.15,1.08)
    wall('Steel',x+.023,1.615,2.1,.754,.15,.035)
for z in [1.32,2.4]:
    wall('Steel',0,1.51,z,5.6,.1,.075)
for x in [-2.72,2.72]:
    wall('Steel',x,1.435,1.45,.16,.15,2.9)
wall('Steel',0,1.55,2.96,5.72,.52,.12)
wall('Brand',0,1.275,2.96,5.72,.03,.075)
for z in [.54,2.7]:
    wall('Steel',2.15,1.51,z,.94,.10,.08)
for i in range(11):
    wall('OakDark' if warm else 'Steel',1.72+i*.086,1.4125,1.64,.048,.095,2.52)
for x in [-1,0,1]:
    for y in [-1,0,1]:
        wall('Stone',x*2,y*1.6-.42,-.07,2,1.6,.14)
# Tool rack
for x in [-.76,.52]:
    wall('Steel',x,1.5085,1.06,.08,.103,.31)
wall('Steel',-.12,1.397,1.06,1.54,.12,.43)
for i in range(6):
    x=-.68+.17*i
    wall('Leather',x,1.31,1.14,.043,.054,.14)
    wall('Nickel',x,1.31,1.0,.019,.02,.14)
wall('Brand',.42,1.315,1.08,.29,.044,.19)
# Bench
part('Bench',(0,0,0))
def bench(k,*a,r=.005,axis=None):box('Bench',k,a[:3],a[3:],r,axis)
frame='OakDark' if warm else 'Steel'
for x in [-.76,.76]:
    for y in [-.285,.285]:
        bench('Ink',x,y,.025,.136,.136,.05)
        bench(frame,x,y,.43,.115,.115,.76)
        if y<0:
            for z in [.21,.74]:
                bench('Nickel',x,-.35,z,.028,.015,.028,axis=1)
    bench(frame,x,0,.2,.11,.455,.09)
for y in [-.285,.285]:
    bench(frame,0,y,.74,1.405,.098,.14)
    bench(frame,0,y,.2,1.405,.09,.09)
bench('Oak',0,0,.263,1.4,.65,.036)
for i in range(5):
    bench('Oak',0,(i-2)*.16,.855,1.86,.16,.09,r=.008)
for i in range(3):
    x=.02+i*.22
    bench('OakDark',x,0,.306,.19,.53,.05)
    bench('Oak',x,0,.356,.19,.53,.05)
bench('Steel',.31,0,.565,.72,.68,.21)
for z in [.515,.615]:
    bench('Brand' if not warm else 'Panel',.31,-.353,z,.69,.026,.092)
    bench('Ink',.31,-.383,z,.22,.034,.029)
# vice and handle
bench('Steel',-.55,-.44,.819,.34,.08,.15,r=.014)
bench('Brand',-.55,-.49,.829,.3,.02,.083)
bench('Nickel',-.55,-.54,.815,.068,.08,.068,axis=1)
bench('Leather',-.55,-.597,.737,.034,.034,.282,axis=2)
for z in [.578,.896]:
    bench('Ink',-.55,-.597,z,.055,.055,.036,axis=2)
# carpenter's square and mallet
bench('Nickel',.59,0,.903,.041,.49,.006)
bench('Steel',.74,-.225,.914,.259,.041,.028)
bench('Leather',.18,-.034,.922,.038,.34,.044)
bench('Ink',.18,.182,.932,.198,.092,.064)
for x in [.07,.29]:
    bench('Panel',x,.182,.932,.022,.092,.064)
def bundle(g,x,y,z):
    part(g,(x,y,z))
    for j in range(3):
        for i in range(4):
            box(g,'Oak' if (i+j)%3 else 'OakDark',(x,y+(i-1.5)*.11,z+.028+j*.047),(.6,.11,.047))
    for dx in [-.185,.185]:
        for dy in [-.2225,.2225]:
            box(g,'Ink',(x+dx,y+dy,z+.075),(.038,.005,.141))
        for dz in [.00225,.14775]:
            box(g,'Ink',(x+dx,y,z+dz),(.038,.45,.0045))
    box(g,'White',(x,y-.222,z+.075),(.11,.004,.066))
    for i in [-1,0,1]:
        box(g,'Leather',(x,y-.2245,z+.075+i*.015),(.064,.001,.009))
bundle('Stock',-.4,.03,.9)
part('Shelf',(-1.85,.83,0))
for x in [-2.44,-1.26]:
    for y in [.54,1.12]:
        box('Shelf','Steel',(x,y,1.06),(.065,.065,2.12))
        for i in range(14):
            box('Shelf','Ink',(x,y-.034,.18+i*.143),(.019,.003,.041))
for i,z in enumerate([.16,.74,1.32,1.9]):
    box('Shelf','Oak' if warm else 'Panel',(-1.85,.83,z-.022),(1.115,.64,.044))
    box('Shelf','Brand',(-1.85,.54,z-.079),(1.115,.06,.07))
    if i in (0,2): bundle('Rack'+str(i),-1.85,.83,z)
bundle('RackTop',-1.85,.83,.31)
x,y=.78,-.91
part('Stool',(x,y,0))
box('Stool','Oak',(x,y,.4375),(.4,.4,.025),.006)
for s in [-1,1]:
    for t in [-1,1]:
        box('Stool','OakDark',(x+s*.1625,y+t*.1625,.2125),(.035,.035,.425))
    box('Stool','Oak',(x+s*.1625,y,.33),(.02,.29,.06))
    box('Stool','Oak',(x,y+s*.1625,.33),(.29,.02,.06))
# Scale mannequin
part('Scale',(1.55,.18,0))
def human(k,x,y,z,w,d,h,r=.04,axis=None):
    box('Scale',k,(1.55+x,.18+y,z),(w,d,h),r,axis)
for s in [-1,1]:
    human('Ink',s*.115,-.04,.066,.204,.31,.132)
    human('Steel',s*.115,0,.417,.193,.227,.57)
    human('Panel',s*.3,0,1.055,.15,.222,.414)
    human('White',s*.3,0,.75,.14,.18,.196)
human('Steel',0,0,.758,.44,.255,.112)
human('Panel',0,0,1.054,.44,.278,.48,.06)
human('Brand',0,-.153,1.02,.33,.028,.38)
human('Leather',0,-.176,1.006,.25,.018,.128)
for s in [-1,1]:human('Brand',s*.121,-.153,1.25,.049,.028,.08)
human('Ink',0,0,1.319,.2,.2,.05,axis=2)
human('White',0,0,1.474,.31,.31,.26,.05,2)
human('Steel',0,-.028,1.619,.368,.418,.03,.006,2)
human('Brand',0,0,1.677,.34,.34,.086,.02,2)
for s in [-1,1]:human('Ink',s*.053,-.154,1.486,.019,.019,.048)


def snapshot():
    return {o.name:[o.matrix_world@v.co for v in o.data.vertices] for o in sc.objects if o.type=='MESH'}
for g,(origin,batches) in groups.items():
    for k,bm in batches.items():
        assert all(e.is_contiguous for e in bm.edges),(g,k)
        assert bm.calc_volume(signed=True)>0
        data=b.data.meshes.new(g+'_'+k)
        bm.to_mesh(data)
        bm.free()
        data.materials.append(mats[k])
        obj=b.data.objects.new(data.name,data)
        sc.collection.objects.link(obj)
        obj.location=origin
b.context.view_layer.update()
before=snapshot()
def bounds(points):
    a=np.array(points,dtype=float)
    return (a.max(0)-a.min(0)).round(6).tolist()
sizes={g:bounds([p for k,v in before.items() if k.startswith(g+'_') for p in v]) for g in groups}
assert sizes['Stool']==[.4,.4,.45] and sizes['Stock']==[.6,.45,.15],sizes
def aim(o,p,target):
    o.location=p
    o.rotation_euler=(Vector(target)-Vector(p)).to_track_quat('-Z','Y').to_euler()
for i,(p,w,size) in enumerate([((-3,-4,6),750,4),((4,.5,5),440,3)]):
    b.ops.object.light_add(type='AREA')
    o=b.context.object
    aim(o,p,(0,0,.7))
    o.data.energy=w
    o.data.size=size
    if not i:o.data.color=(1,.87,.7)
views=[('Spiel',(2.38,-5.92,2.78),(0,.2,.96),43),('Detail',(1.48,-2.83,1.53),(.02,-.17,.63),54),('Hof',(3.8,-8,4.7),(0,.2,1.26),46)]
cams={}
for name,p,target,lens in views:
    b.ops.object.camera_add()
    cam=cams[name]=b.context.object
    cam.name=name
    aim(cam,p,target)
    cam.data.lens=lens
sc.camera=cams['Spiel']
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(root/(style+'.blend')))
path=str(root/(style+'.glb'))
b.ops.export_scene.gltf(filepath=path,export_format='GLB',export_cameras=False,export_lights=False)
original=list(sc.objects)
for o in original:o.hide_render=True
b.ops.import_scene.gltf(filepath=path)
imported=[o for o in sc.objects if o not in original]
after={o.name.removesuffix('.001'):[o.matrix_world@v.co for v in o.data.vertices] for o in imported}
assert before.keys()==after.keys(),before.keys()^after.keys()
def dist(a,c):
    tree=KDTree(len(a))
    for i,p in enumerate(a):tree.insert(p,i)
    tree.balance()
    return max(tree.find(p)[2] for p in c)
err=max(max(dist(v,after[k]),dist(after[k],v)) for k,v in before.items())
assert err<.001
report=dict(meters=sizes,origins={g:list(o) for g,(o,_) in groups.items()},meshes=len(before),triangles=sum(len(o.data.polygons) for o in imported),max_mm=err*1000)
(root/(style+'.json')).write_text(json.dumps(report,indent=2))
for o in imported:b.data.objects.remove(o,do_unlink=True)
for o in original:o.hide_render=False
for name,*_ in views:
    sc.camera=cams[name]
    sc.render.filepath=str(root/(style+'-'+name+'.png'))
    b.ops.render.render(write_still=True)

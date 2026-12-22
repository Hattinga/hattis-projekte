# AS-03 | reusable geometry from AS-02
import bpy as b, bmesh, sys, json, math
from mathutils import Vector
from mathutils.kdtree import KDTree
from pathlib import Path
import numpy as np

root=Path(__file__).parent

b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene
sc.unit_settings.system='METRIC'
sc.render.engine='CYCLES'
sc.cycles.samples=5
sc.cycles.max_bounces=4
sc.cycles.use_denoising=True
sc.render.resolution_x,sc.render.resolution_y=1200,1000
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
for k,h in dict(Oak='e8bf8c',OakDark='c8905b',Steel='263045',Brand='3855fa',
                Panel='f8fafc',Concrete='adb8c7',Glass='83b4cb',Seal='151c27',
                Stop='ff3738',Wait='ffbf1b',Run='09cf69',Safety='fcb739').items():
    mat(k,h)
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
        bmesh.ops.create_cone(tmp,cap_ends=True,segments=16,radius1=.5,radius2=.5,depth=1)
        if axis!=2:
            for a in tmp.verts:
                a.co[axis],a.co.z=a.co.z,-a.co[axis]
    for a in tmp.verts:
        a.co=Vector([x*y for x,y in zip(a.co,d)])+Vector(p)-origin
    bmesh.ops.bevel(tmp,geom=list(tmp.edges),offset=min(r,min(d)*.24),segments=2,affect='EDGES',clamp_overlap=True)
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



# Repeating warning tape and fine aggregate, embedded in both file formats.
def texture(key,values):
    image=b.data.images.new(key+'Tile',512,512)
    image.pixels.foreach_set(np.dstack((values,np.ones_like(u))).astype('f').ravel())
    image.pack()
    tree=mats[key].node_tree
    tex=tree.nodes.new('ShaderNodeTexImage')
    tex.image=image
    tex.location=(-420,300)
    tree.links.new(tex.outputs[0],tree.nodes.get('Principled BSDF').inputs['Base Color'])
texture('Safety',np.where((((u-v)*8)%1<.5)[:,:,None],[1,.73,.11],[.075,.09,.13]))
noise=np.random.default_rng(16).normal(0,.044,u.shape)
texture('Concrete',noise[:,:,None]+[.68,.71,.76])
glass=mats['Glass']
glass.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.15
glass.diffuse_color=(.22,.55,.72,.15)
glass.surface_render_method='BLENDED'
for k in ['Run','Wait','Stop']:
    p=mats[k].node_tree.nodes.get('Principled BSDF')
    p.inputs['Emission Color'].default_value=mats[k].diffuse_color
    p.inputs['Emission Strength'].default_value=.33
for m in mats.values():m.asset_mark()

def module(name,x=0,y=0,z=0):
    part(name,(x,y,z))
    def add(k,a,b,c,w,d,h,r=.004,axis=None):
        box(name,k,(a+x,b+y,c+z),(w,d,h),r,axis)
    return add

mat('Carton','b88353')
mat('Tape','efd7ac')
mat('Finish','87452a')
mat('Fabric','537580')
mat('Asphalt','495367')
mat('Leaf','53845d')
mat('Grass','8bac71')
def snapshot():
    return {o.name:[o.matrix_world@v.co for v in o.data.vertices] for o in sc.objects if o.type=='MESH'}
def bounds(points):
    a=np.array(points,dtype=float)
    return (a.max(0)-a.min(0)).round(6).tolist()
def aim(o,p,target):
    o.location=p
    o.rotation_euler=(Vector(target)-Vector(p)).to_track_quat('-Z','Y').to_euler()

def dist(a,c):
    tree=KDTree(len(a))
    for i,p in enumerate(a):tree.insert(p,i)
    tree.balance()
    return max(tree.find(p)[2] for p in c)



def finish(title,views,tests):
    for g,(origin,batches) in groups.items():
        collection=b.data.collections.new('Kit_'+g)
        collection.asset_mark()
        collection.instance_offset=origin
        sc.collection.children.link(collection)
        for k,bm in batches.items():
            assert all(e.is_contiguous for e in bm.edges),(g,k)
            assert bm.calc_volume(signed=True)>0
            data=b.data.meshes.new(g+'_'+k)
            bm.to_mesh(data)
            bm.free()
            data.materials.append(mats[k])
            obj=b.data.objects.new(data.name,data)
            collection.objects.link(obj)
            obj.location=origin
    b.context.view_layer.update()
    if 'grips' in tests:
        for obj in sc.objects:
            if 'Tool_' not in obj.name:continue
            base=obj.name.split('Tool_')[0]
            if base+'Grip0' not in tests['grips']:continue
            origin=obj.location.copy()
            for j in range(3):
                obj.location=origin+Vector(tests['grips'][base+'Grip'+str(j)])-Vector(tests['grips'][base+'Grip1'])
                obj.keyframe_insert(data_path='location',frame=1+j*12)
        sc.frame_start=1
        sc.frame_end=25
        sc.frame_set(13)
        b.context.view_layer.update()
    if 'animate_machines' in globals():animate_machines()
    before=snapshot()
    
    sizes={g:bounds([p for k,v in before.items() if k.startswith(g+'_') for p in v]) for g in groups}
    b.ops.object.light_add(type='SUN')
    sun=b.context.object
    sun.rotation_euler=(.56,-.44,-.36)
    sun.data.energy=2.8
    sun.data.angle=.18
    sc.world.node_tree.nodes['Background'].inputs[1].default_value=.94
    sc.render.resolution_x,sc.render.resolution_y=1440,810
    sc.cycles.use_adaptive_sampling=False
    for name,p,target,width in views:
        b.ops.object.camera_add()
        camera=b.context.object
        camera.name=name
        aim(camera,p,target)
        camera.data.type='ORTHO'
        camera.data.ortho_scale=width
        camera.data.clip_end=2000
        if name=='Quad':camera.data.clip_start=3.12
        if name in tests.get('lenses',{}):
            camera.data.type='PERSP'
            camera.data.lens=tests['lenses'][name]
    sc.camera=b.data.objects[views[0][0]]
    b.context.preferences.filepaths.save_version=0
    b.ops.wm.save_as_mainfile(filepath=str(root/(title+'.blend')))
    path=str(root/(title+'.glb'))
    for ob in sc.objects:ob.select_set(ob.type=='MESH')
    b.ops.export_scene.gltf(filepath=path,export_format='GLB',use_selection=True,export_current_frame=True,export_animations=False,export_cameras=False,export_lights=False)
    original=set(sc.objects)
    b.ops.import_scene.gltf(filepath=path)
    imported=set(sc.objects)-original
    after={o.name.removesuffix('.001'):[o.matrix_world@v.co for v in o.data.vertices] for o in imported}
    assert before.keys()==after.keys(),before.keys()^after.keys()
    err=max(max(dist(v,after[k]),dist(after[k],v)) for k,v in before.items())
    assert err<=.001,err
    stats=dict(max_mm=err*1000,meshes=len(after),triangles=sum(len(o.data.polygons) for o in imported))
    for o in imported:b.data.objects.remove(o,do_unlink=True)
    (root/(title+'.json')).write_text(json.dumps(dict(stats=stats,tests=tests,sizes=sizes,origins={g:list(p) for g,(p,_) in groups.items()}),indent=2))
    for name,*_ in views:
        sc.camera=b.data.objects[name]
        sc.render.filepath=str(root/(name+'.png'))
        b.ops.render.render(write_still=True)

def stool(name,x,y,z,paint=False,chair=False):
    a=module(name,x,y,z)
    k='Finish' if paint else 'OakDark'
    a('Finish' if paint else 'Oak',0,0,.4375,.4,.4,.025)
    for s in [-1,1]:
        for t in [-1,1]:
            a(k,s*.1625,t*.1625,.2125,.035,.035,.425)
        a(k,0,s*.1625,.33,.29,.02,.06)
        a(k,s*.1625,0,.33,.02,.29,.06)
        if chair:a(k,s*.1625,.1625,.66,.035,.035,.42)
    if chair:
        for i in range(3):a(k,0,.1625,.69+.071*i,.29,.023,.06)

def parcel(name,x,y,z,w=.46,d=.46,h=.51):
    a=module(name,x,y,z)
    a('Carton',0,0,h/2,w,d,h,.007)
    a('Tape',0,0,h+.001,.05,d,.002)
    a('Panel',w*.21,-d/2-.001,h*.61,w*.26,.002,h*.24)
    for i in range(5):a('Seal',w*(.14+i*.032),-d/2-.0025,h*.61,.006,.001,h*.13)

def pack(name,x,y,z,big=True):
    a=module(name,x,y,z)
    w=.58 if big else .28
    for i in range(4):
        for j in range(3):
            a('Oak' if (i+j)%3 else 'OakDark',0,(j-1)*.124,.024+i*.04,w,.124,.04)
    for s in [-1,1]:
        for t in [-1,1]:
            a('Steel',s*w*.29,t*.188,.084,.026,.004,.16)
            a('Steel',s*w*.29,0,.084+t*.082,.026,.38,.004)






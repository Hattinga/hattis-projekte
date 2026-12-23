# AS-02 | Blender 5.1 --background --factory-startup --python kit.py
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
sc.cycles.samples=8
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
        bmesh.ops.create_cone(tmp,cap_ends=True,segments=24,radius1=.5,radius2=.5,depth=1)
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

pad=module('Plinth')
for s in [-1,1]:
    pad('Concrete',s*.675,0,.065,1.34,1.9,.13,.009)
pad('Seal',0,0,.059,.01,1.9,.118)
# Structural frame on adjustable feet
body=module('Frame',0,0,.13)
for x in [-.89,.89]:
    for y in [-.43,.43]:
        body('Seal',x,y,.021,.148,.148,.042,.006,2)
        body('Nickel',x,y,.069,.076,.076,.054,.003,2)
        body('Steel',x,y,.468,.12,.12,.744,.009)
        for z in [.176,.787]:
            body('Nickel',x,y-.128/2,z,.028,.008,.028,.002,1)
    body('Steel',x,0,.468,.094,.74,.744)
    for i in range(8):
        body('Seal',x+math.copysign(.05,x),0,.23+.047*i,.006,.42,.02)
for y in [-.43,.43]:
    for z in [.15,.78]:
        body('Steel',0,y,z,1.66,.116,.108)
body('Seal',0,0,.465,1.66,.88,.522)
for x in [-.408,.408]:
    body('Panel',x,-.465,.465,.806,.05,.5,.012)
    body('Steel',x,-.508,.613,.32,.036,.048,.009)
    for dx in [-.35,.35]:
        body('Nickel',x+dx,-.494,.26,.018,.008,.018,.002,1)
# Replaceable door inserts, crown fascia and side caps
brand=module('Livery',0,0,.13)
for x in [-.408,.408]:
    brand('Brand',x,-.497,.32,.794,.014,.134,.005)
brand('Brand',0,-.329,1.86,1.984,.038,.168,.009)
for s in [-1,1]:
    brand('Brand',s*1.013,.11,1.86,.026,.81,.168)
# Laminated bed and replaceable edge strip
bed=module('Bed',0,0,.97)
for i in range(6):
    bed('Oak',0,-.44+i*.176,.046,2.06,.176,.092,.003)
bed('OakDark',0,-.544,.046,2.06,.032,.092,.004)
bed('Nickel',0,-.566,.046,2.06,.012,.038,.003)
# Safety enclosure
hood=module('Cabin',0,.11,1.062)
hood('Steel',0,0,.928,2,.84,.184,.016)
hood('Panel',0,0,1.043,1.94,.796,.046,.01)
hood('Panel',0,.375,.418,1.76,.09,.836)
for s in [-1,1]:
    hood('Steel',s*.94,0,.418,.12,.84,.836,.009)
    hood('Panel',s*1.012,0,.418,.024,.794,.808)
    for i in range(5):
        hood('Seal',s*1.027,0,.6+i*.034,.006,.414,.014)
    hood('Nickel',0,.257,.47+s*.145,1.76,.064,.064,.004,0)
# Tool carrier and spindle sample
head=module('Carrier',-.17,.103,1.062)
head('Steel',0,.116,.47,.39,.232,.428,.015)
head('Panel',0,-.071,.47,.336,.142,.34,.018)
head('Nickel',0,.043,.208,.18,.18,.096,.008,2)
head('Seal',0,.043,.132,.114,.114,.056,.005,2)
head('Nickel',0,.043,.078,.032,.032,.052,.002,2)
for i in range(4):
    head('Steel',0,-.147,.49+i*.031,.182,.01,.012)
guard=module('Shield',0,-.27,1.062)
for s in [-1,1]:
    guard('Seal',s*.852,0,.418,.056,.074,.836)
for z in [.046,.79]:
    guard('Steel',0,0,z,1.648,.074,.092)
guard('Glass',0,0,.418,1.648,.018,.652)
guard('Safety',0,-.04,.046,1.638,.006,.067,.002)
for x in [-.19,.19]:
    guard('Steel',x,-.084,.79,.048,.094,.046)
guard('Nickel',0,-.15,.79,.442,.038,.038,.004,0)
# Fixed position and distinct silhouettes, ordered from bottom to top
panel=module('Beacon',.94,-.31,1.062)
panel('Seal',0,-.024,.46,.14,.048,.488,.011)
for i,key in enumerate(('Run','Wait','Stop')):
    z=.32+.14*i
    panel('Nickel',0,-.054,z,.108,.012,.108,.002,1)
    lamp=module(key,.94,-.37,1.062+z)
    lamp(key,0,-.012,0,.086 if i!=2 else .072,.024,.048 if i==1 else (.086 if i==0 else .072),.005,1 if i==0 else None)

def snapshot():
    return {o.name:[o.matrix_world@v.co for v in o.data.vertices] for o in sc.objects if o.type=='MESH'}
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
before=snapshot()
def bounds(points):
    a=np.array(points,dtype=float)
    return (a.max(0)-a.min(0)).round(6).tolist()
sizes={g:bounds([p for k,v in before.items() if k.startswith(g+'_') for p in v]) for g in groups}

def aim(o,p,target):
    o.location=p
    o.rotation_euler=(Vector(target)-Vector(p)).to_track_quat('-Z','Y').to_euler()

def dist(a,c):
    tree=KDTree(len(a))
    for i,p in enumerate(a):tree.insert(p,i)
    tree.balance()
    return max(tree.find(p)[2] for p in c)



for name,p,power,width in [('Key',(-3,-4,5),610,3.8),('Rim',(3,2,4),460,2.4)]:
    b.ops.object.light_add(type='AREA')
    o=b.context.object
    o.name=name
    aim(o,p,(0,0,1))
    o.data.energy=power
    o.data.size=width
b.ops.object.camera_add()
cam=sc.camera=b.context.object
aim(cam,(3.4,-5.7,3.1),(0,0,1.02))
cam.data.lens=57
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(root/'Kit.blend'))
palette={'Blue':'3855fa','Violet':'913cde','Cyan':'009acc'}
results={}
for name,hexcode in palette.items():
    c=[(x/255)**2.2 for x in bytes.fromhex(hexcode)]+[1]
    mats['Brand'].node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=c
    mats['Brand'].diffuse_color=c
    path=str(root/(name+'.glb'))
    b.ops.export_scene.gltf(filepath=path,export_format='GLB',export_cameras=False,export_lights=False)
    original=set(sc.objects)
    b.ops.import_scene.gltf(filepath=path)
    imported=set(sc.objects)-original
    after={o.name.removesuffix('.001'):[o.matrix_world@v.co for v in o.data.vertices] for o in imported}
    assert before.keys()==after.keys(),before.keys()^after.keys()
    err=max(max(dist(v,after[k]),dist(after[k],v)) for k,v in before.items())
    assert err<=.001
    results[name]=dict(color=hexcode,max_mm=err*1000,meshes=len(after),
                       triangles=sum(len(o.data.polygons) for o in imported))
    for o in imported:b.data.objects.remove(o,do_unlink=True)
    (root/'measurements.json').write_text(json.dumps(dict(sizes=sizes,origins={g:list(p) for g,(p,_) in groups.items()},variants=results),indent=2))
    sc.render.filepath=str(root/(name+'.png'))
    b.ops.render.render(write_still=True)



# Three-quarter closeup of window edge, grip and fixed signal carrier
aim(cam,(1.57,-1.92,1.81),(.52,-.22,1.505))
cam.data.lens=64
sc.render.filepath=str(root/'Detail.png')
b.ops.render.render(write_still=True)

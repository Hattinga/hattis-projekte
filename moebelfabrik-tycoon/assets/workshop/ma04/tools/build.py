"""MA-04 · West01. Run in Blender 5.1 background with factory startup."""
import bpy, bmesh, json, math, sys
from pathlib import Path
from mathutils import Vector
from mathutils.kdtree import KDTree

assert bpy.app.background
root = Path(__file__).resolve().parents[1]
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
export_dir = Path.home() / "RobloxUploads" if "--upload-export" in args else root / "exports"
if "--upload-export" in args:
    export_dir.mkdir(exist_ok=True)
    if (export_dir / "West01.glb").exists():
        raise FileExistsError(export_dir / "West01.glb")
for folder in ('renders','exports'):
    (root/folder).mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.context.preferences.filepaths.save_version = 0
palette = dict(plaster='E8E0D1', sage='788678', steel='34383C', trim='F5F1E5',
               orange='D88B3D', ash='979890', zinc='526764', light='FFE8B4',
               dark='334B48', slate='415453', blue='7E9AAB', oak='BF8750')
parts = {}
solids = []
# Each solid is an X extrusion of a convex YZ section. A separating axis
# test also checks the sloped bearings before chamfers remove material.
def overlap(a,b):
    if min(a[1],b[1])-max(a[0],b[0])<1e-6:
        return False
    for p in (a[2],b[2]):
        for (u,v),(x,y) in zip(p,p[1:]+p[:1]):
            l,r = [[j*(x-u)-i*(y-v) for i,j in q[2]] for q in (a,b)]
            if min(max(l),max(r))-max(min(l),min(r))<1e-8:
                return False
    return True

def section(key,x,X,p,b=.007):
    assert X>x
    s=(x,X,p)
    for old in solids:
        assert not overlap(old,s),(old,s)
    solids.append(s)
    group = {'wood':'Hall_Timber','glass':'Hall_Glass'}.get(key,
        'Roof_Shell' if roof else 'Hall_Core')
    if group not in parts:
        parts[group]=bmesh.new()
    bm=parts[group]
    a,c=[[bm.verts.new((i,j,k)) for j,k in p] for i in (x,X)]
    fs=[bm.faces.new(a),bm.faces.new(c)]
    for i in range(len(p)):
        fs.append(bm.faces.new((a[i-1],c[i-1],c[i],a[i])))
    bmesh.ops.recalc_face_normals(bm,faces=fs)
    idx=list(palette).index(key) if key in palette else 0
    for f in fs:
        f.material_index=idx
    if b:
        edges=list({e for f in fs for e in f.edges})
        bmesh.ops.bevel(bm,geom=a+c+edges,offset=b,segments=1,affect='EDGES',
                        clamp_overlap=True,material=idx)

def box(k,x,X,y,Y,z,Z,b=.007):
    assert y<Y and z<Z
    section(k,x,X,[(y,z),(Y,z),(Y,Z),(y,Z)],b)

roof=False
box('ash',-9,9,-5,5,0,.2)
box('steel',-9.125,9.125,5,5.125,0,.2)
for s in (-1,1):
    box('steel',*sorted((9*s,9.125*s)),-5,5,0,.2)
    box('steel',*sorted((2*s,9.125*s)),-5.125,-5,0,.2)
    for x in (2.18,8.85):
        box('steel',x*s-.18,x*s+.18,-5.36,-5.125,0,.2)
# Front and back window bays. Trim sits within the 250 mm reveal.
def bay(x,X,y,Y):
    box('sage',x,X,y,Y,.2,1.3)
    box('plaster',x,X,y,Y,1.3,1.75)
    box('plaster',x,X,y,Y,3.98,5.7)
    a,c=x+.58,X-.58
    for i,j in ((x,a),(c,X)):
        box('plaster',i,j,y,Y,1.75,3.98)
    box('steel',a,c,y,Y,1.75,1.83)
    box('steel',a,c,y,Y,3.9,3.98)
    mid=(Y+y)/2
    for i in range(5):
        u=a+i*(c-a-.08)/4
        box('steel',u,u+.08,mid-.095,mid+.095,1.83,3.9,0)
        if i<4:
            v=u+(c-a-.08)/4
            box('steel',u+.08,v,mid-.07,mid+.07,3.23,3.29,0)
            for z,Z in ((1.83,3.23),(3.29,3.9)):
                box('glass',u+.08,v,mid-.012,mid+.012,z,Z,0)

for s in (-1,1):
    bay(*sorted((s*2,s*9.125)),-5.125,-4.875)
    x=s*9
    box('sage',x-.125,x+.125,-4.875,4.875,.2,1.3)
    box('plaster',x-.125,x+.125,-4.875,4.875,1.3,5.7)
    # End walls: timber pilasters and exterior ribbed cladding.
    for j in range(-4,5):
        box('wood',*sorted((s*9.125,s*9.205)),j-.065,j+.065,1.3,5.7,0)
    for j in (-4,0,4):
        box('wood',*sorted((s*8.755,s*8.875)),j-.095,j+.095,.2,5.7)
    for x in (2.18,8.85):
        X=x*s
        box('wood',X-.18,X+.18,-5.31,-5.125,.2,5.7)
        box('steel',X-.18,X+.18,-5.36,-5.31,.2,1.32)
        for z in (.48,.85):
            box('orange',X-.18,X+.18,-5.38,-5.36,z,z+.16,.003)
    box('wood',*sorted((s*2.36,s*8.67)),-5.26,-5.125,4.14,4.37)
    for j in range(21):
        X=s*(2.515+j*.30)
        box('sage',X-.144,X+.144,-5.18,-5.125,4.37,5.7,0)
    # Down-facing strip lamps inset beneath the lintel line.
    X=s*5.5
    box('steel',X-1,X+1,-5.48,-5.26,4.19,4.32)
    box('light',X-.94,X+.94,-5.45,-5.29,4.15,4.19)
for j in range(3):
    bay(-9.125+j*18.25/3,-9.125+(j+1)*18.25/3,4.875,5.125)
box('dark',-2,2,-5.125,-4.875,4.2,5.7)
box('steel',-2,2,-5.45,-5.125,4.2,4.52)
box('orange',-1.95,1.95,-5.48,-5.45,4.23,4.31)
# A stack of offset boards identifies the workshop without text.
for j in range(3):
    x=-.68+.19*(j%2)
    box('oak',x,x+1.17,-5.23,-5.125,4.78+j*.18,4.91+j*.18,.015)

roof=True
# All overhead elements, including rafters, disappear together.
def slope(k,x,X,a,c,z,h,b=.004):
    u=7.85-.4*abs(a)+z
    v=7.85-.4*abs(c)+z
    section(k,x,X,[(a,u),(c,v),(c,v+h),(a,u+h)],b)

for s in (-1,1):
    y,Y=sorted((4.875*s,5.125*s))
    box('oak',-9.125,9.125,y,Y,5.7,5.8)
    section('oak',-9.125,9.125,[(y,5.8),(Y,5.8),(s*4.875,5.9)],0)
    x,X=sorted((s*8.875,s*9.125))
    section('sage',x,X,[(-4.875,5.7),(4.875,5.7),(4.875,5.9),(0,7.85),(-4.875,5.9)],.003)
    for j in range(-4,5):
        box('oak',*sorted((s*9.125,s*9.205)),j-.065,j+.065,5.7,7.82-.4*abs(j),0)
    for j in range(-7,8):
        x=j*1.25
        slope('oak',x-.07,x+.07,0,s*5.5,0,.18,0)
    slope('zinc',-9.4,9.4,0,s*5.5,.18,.085,.002)
    for j in range(-15,16):
        x=.6*j
        slope('slate',x-.02,x+.02,s*.12,s*5.5,.265,.043,0)
    slope('steel',-9.4,9.4,0,s*.12,.265,.053,.001)
    for d in (-1,1):
        slope('steel',*sorted((d*9.4,d*9.46)),0,s*5.5,-.025,.333)
    box('steel',-9.46,9.46,*sorted((s*5.5,s*5.57)),5.625,5.958)
    box('trim',-9.43,9.43,*sorted((s*5.57,s*5.59)),5.66,5.71,.003)
for x in (-5,0,5):
    box('steel',x-.065,x+.065,-4.875,4.875,5.7,5.9)
    for y in (-2,2):
        box('light',x-.06,x+.06,y-1.32,y+1.32,5.63,5.7)

gate=(-2,2,[(-6,.2),(0,.2),(0,4.2),(-6,4.2)])
assert not any(overlap(gate,a) for a in solids)
assert overlap(gate,(-1,1,[(-5,.2),(-4,.2),(-4,1),(-5,1)]))



from struct import pack
import zlib
# PNG palette with large constant swatches for mipmap padding.
def chunk(tag,data):
    return pack('>I',len(data))+tag+data+pack('>I',zlib.crc32(tag+data))
path=root/'palette.png'
colors=list(palette.values())+['FFFFFF']*4
rows=b''.join((b'\0'+b''.join(bytes.fromhex(c)*128 for c in colors[i:i+4]))*128 for i in range(0,16,4))
path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',pack('>IIBBBBB',512,512,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(rows))+chunk(b'IEND',b''))

def material(name):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    t=m.node_tree
    bs=t.nodes.get('Principled BSDF')
    if name=='Hall_Glass':
        bs.inputs['Base Color'].default_value=(.24,.47,.59,1)
        bs.inputs['Alpha'].default_value=.46
        bs.inputs['Roughness'].default_value=.14
    else:
        wood=name=='Hall_Timber'
        p=root.parents[1]/'hq/textures/WoodBench_Color.png' if wood else path
        node=t.nodes.new('ShaderNodeTexImage')
        node.image=bpy.data.images.load(str(p),check_existing=True)
        node.location=(-400,200)
        t.links.new(node.outputs[0],bs.inputs['Base Color'])
    return m

def points(o):
    return [o.matrix_world@v.co for v in o.data.vertices]

def bounds(v):
    return [[round(op(p[i]*s for p in v),6) for i,s in ((0,1),(2,1),(1,-1))] for op in (min,max)]

manifest={}
source={}
for name,bm in parts.items():
    assert all(e.is_contiguous for e in bm.edges)
    uv=bm.loops.layers.uv.new()
    for f in bm.faces:
        n=f.material_index
        axes=sorted(range(3),key=lambda i:abs(f.normal[i]))[:2]
        for l in f.loops:
            a,c=[l.vert.co[i] for i in axes]
            l[uv].uv=(a*2,c*2) if name=='Hall_Timber' else (
                (n%4+.5)/4+a*.007,1-(n//4+.5)/4+c*.007)
        f.material_index=0
        f.smooth=True
    mesh=bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(material(name))
    o=bpy.data.objects.new(name,mesh)
    sc.collection.objects.link(o)
    bpy.context.view_layer.objects.active=o
    mod=o.modifiers.new('Weighted','WEIGHTED_NORMAL')
    bpy.ops.object.modifier_apply(modifier=mod.name)
    source[name]=points(o)
    manifest[name]=dict(bounds=bounds(source[name]),triangles=len(mesh.loop_triangles))
print(manifest,flush=True)
total=sum(v['triangles'] for v in manifest.values())
print('Triangles',total,flush=True)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(root/'West01.blend'),compress=True)
glb = str(export_dir / "West01.glb")
bpy.ops.export_scene.gltf(filepath=glb,export_format='GLB',export_yup=True)
other=bpy.data.scenes.new('QA')
bpy.context.window.scene=other
bpy.ops.import_scene.gltf(filepath=glb)
assert len(other.objects)==4
for o in other.objects:
    key=o.name.split('.')[0]
    v=points(o)
    assert len(o.data.loop_triangles)==manifest[key]['triangles']
    def distance(a,c):
        tree=KDTree(len(a))
        for i,p in enumerate(a):
            tree.insert(p,i)
        tree.balance()
        return max(tree.find(p)[2] for p in c)
    err=max(distance(source[key],v),distance(v,source[key]))
    assert err<.001
    manifest[key]['error_m']=err
(root/'manifest.json').write_text(json.dumps(manifest,indent=2))
bpy.context.window.scene=sc


sc.render.engine='CYCLES'
sc.cycles.samples=4
sc.cycles.use_denoising=True
sc.render.resolution_x=1100
sc.render.resolution_y=720
sc.render.resolution_percentage=100
sc.world=bpy.data.worlds.new('Studio')
sc.world.use_nodes=True
sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.62,.69,.78,1)
for x in (-5,0,5):
    bpy.ops.object.light_add(type='AREA',location=(x,0,5.48))
    area=bpy.context.object.data
    area.energy=480
    area.shape='RECTANGLE'
    area.size=2
    area.size_y=6
bpy.ops.object.light_add(type='SUN')
sun=bpy.context.object
sun.rotation_euler=(.6,-.5,-.35)
sun.data.energy=2.3
sun.data.angle=.13
bpy.ops.object.camera_add()
cam=bpy.context.object
sc.camera=cam
def render(title,pos,target,scale):
    cam.location=pos
    cam.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO' if scale else 'PERSP'
    cam.data.ortho_scale=scale or 5
    cam.data.lens=20
    sc.render.filepath=str(root/'renders'/f'{title}.png')
    bpy.ops.render.render(write_still=True)
render('West',(15,-27,14),(0,0,3.55),24)
render('Innen',(-7.8,-4,1.9),(1,1,2.7),0)
render('Giebel',(26,0,4),(0,0,4),14)
render('Traufe',(13,-11,6),(8.83,-5,5.25),3.7)
sc.objects['Roof_Shell'].hide_render=True
render('Einblick',(5,-12,24),(0,0,2),23)
assert total<=11600



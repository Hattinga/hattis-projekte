"""MA-04 · West02. Run in Blender 5.1 background with factory startup."""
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
    if (export_dir / "West02.glb").exists():
        raise FileExistsError(export_dir / "West02.glb")
for folder in ('renders','exports'):
    (root/folder).mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.context.preferences.filepaths.save_version = 0
palette = dict(ivory='FFF0D7', cider='B85825', steel='142C32', trim='FBE5B9',
               flame='FF7E30', stone='D3C3AE', zinc='1B4649', light='FFF3C7',
               dark='10363B', slate='396769', amber='FFCA78', oak='D48A42',
               beam='A85728', gold='FFAD42', pine='F6BC71', moss='648649')
parts = {}
solids = []
# Each solid is an Z extrusion of a convex XY section. A separating axis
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
    group = 'Hall_Glass' if key=='glass' else stage
    if group not in parts:
        parts[group]=bmesh.new()
    bm=parts[group]
    a,c=[[bm.verts.new((j,-i,k)) for j,k in p] for i in (x,X)]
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

def box(k,x,X,y,Y,z,Z,b=.012):
    assert x<X and y<Y
    section(k,z,Z,[(x,y),(X,y),(X,Y),(x,Y)],b)

def span(s,a,b):
    return sorted((s*a,s*b))

stage='Floor_Slab'
box('stone',-9,9,0,.2,-5,5,.005)
stage='Frame_Portal'
for s in (-1,1):
    box('steel',*span(s,2,9.125),0,.2,5,5.125,0)
    box('steel',*span(s,9,9.125),0,.2,-5,5,0)
    box('steel',*span(s,2,2.52),.0575,.2,5.125,5.68,0)
    box('steel',*span(s,3.06,3.38),.0575,.2,5.125,5.35,0)
box('steel',-9.125,9.125,0,.2,-5.125,-5,0)
for s in (-1,1):
    a,c=span(s,8.75,9.125)
    for z in (-5.125,-1.89,1.51,4.745):
        box('steel',a,c,.2,.77,z,z+.38)
        box('oak',a,c,.77,5.38,z,z+.38,.023)
    box('oak',a,c,5.38,5.7,-4.745,4.745)
    box('oak',-9.125,9.125,5.38,5.7,*span(s,4.745,5.125))
    a,c=span(s,2,2.52)
    box('steel',a,c,.2,.88,4.875,5.68)
    box('oak',a,c,.88,5.38,4.875,5.68,.026)
    a,c=span(s,3.06,3.38)
    box('beam',a,c,.2,5.38,-5.125,-4.875)
    box('beam',a,c,5.38,5.7,-4.745,4.745)
    box('beam',a,c,.2,5.38,4.875,5.35)
box('beam',-2,2,4.2,4.63,4.875,5.68)

stage='Hall_Core'
for s in (-1,1):
    # Pier returns and clerestory ribbons along each long side
    a,c=span(s,8.875,9.125)
    for z,Z in ((-4.745,-1.89),(-1.51,1.51),(1.89,4.745)):
        box('dark',a,c,.2,1.02,z,Z,0)
        box('ivory',a,c,1.02,3.32,z,Z,0)
        box('steel',a,c,3.32,3.44,z,Z,0)
        box('steel',a,c,4.95,5.38,z,Z,0)
        m=(z+Z)/2
        for u,v in ((z,m-.04),(m+.04,Z)):
            box('glass',*span(s,8.96,9.04),3.44,4.95,u,v,0)
        box('steel',a,c,3.44,4.95,m-.04,m+.04,0)
        for j in range(9):
            u=z+.09+j*(Z-z)/9
            box('oak',*span(s,9.125,9.235),1.02,3.32,u,u+.105,0)
    box('ivory',*span(s,2.52,3.06),.2,5.38,4.875,5.125)
box('dark',-2,2,4.63,5.38,4.875,5.125)
def lantern(a,c,front):
    z,Z=(4.875,5.125) if front else (-5.125,-4.875)
    h=1.05 if front else 3.24
    box('dark',a,c,.2,h,z,Z)
    box('steel',a,c,h,h+.12,z,Z)
    box('steel',a,c,5.21,5.38,z,Z,0)
    for i in range(6):
        u=a+i*(c-a-.1)/5
        box('steel',u,u+.1,h+.12,5.21,z,Z,0)
        if i<5:
            v=u+(c-a-.1)/5
            box('steel',u+.1,v,4.19,4.29,z,Z,0)
            for l,r in ((h+.12,4.19),(4.29,5.21)):
                box('glass',u+.1,v,l,r,z+.108,Z-.108,0)
    if front:
        box('pine',a,c,h,h+.12,Z,5.43)
        box('light',a,c,5.21,5.28,Z,5.27)
for s in (-1,1):
    lantern(*span(s,3.38,8.75),True)
    lantern(*span(s,3.38,8.75),False)
lantern(-3.06,3.06,False)

# Two independent sloping folded-metal planes. Full-depth northlight.
stage='Roof_Shell'
def wing(a,c,left):
    h=(lambda x:9.33+.30*(x-1.42)) if left else (lambda x:6.14+.24*(x-1.42))
    def run(k,u,v,y,Y,z,Z,b=.006):
        section(k,z,Z,[(u,h(u)+y),(v,h(v)+y),(v,h(v)+Y),(u,h(u)+Y)],b)
    l=max(-9.125,a)
    r=min(9.125,c)
    for s in (-1,1):
        z,Z=span(s,4.875,5.125)
        count=9 if left else 6
        for j in range(count):
            u=l+j*(r-l)/count
            v=l+(j+1)*(r-l)/count
            for key,x,X in (('steel',u,u+.09),('amber',u+.09,v-.09),('steel',v-.09,v)):
                section(key,z,Z,[(x,5.7),(X,5.7),(X,h(X)),(x,h(x))],0)
            if s==1:
                run('oak',u,v,-.13,0,Z,Z+.17,0)
    u,v=(-9.125,-8.875) if left else (8.875,9.125)
    section('ivory',-4.875,4.875,[(u,5.7),(v,5.7),(v,h(v)),(u,h(u))],.005)
    for z in (-5.125,-3.45,-1.76,-.07,1.62,3.31,4.905):
        run('beam',a,c,0,.26,z,z+.22,0)
    run('oak',a,c,.26,.38,-5.99,6.43)
    run('zinc',a,c,.38,.54,-5.99,6.43)
    for j in range(21 if left else 15):
        z=-5.87+j*.6
        run('slate',a,c,.54,.595,z,z+.045,0)
    for z,Z in ((-6.07,-5.99),(6.43,6.51)):
        run('dark',a,c,-.07,.59,z,Z)
        if z>0:
            run('pine',a,c,.015,.11,Z,Z+.03)
    for j in range(6):
        z=5.17+j*.21
        run('pine',a,c,.185,.26,z,z+.105,0)
    return h
high=wing(-10.22,1.42,True)
low=wing(1.42,10.22,False)
for j in range(8):
    z=-4.875+j*9.75/8
    box('steel',1.22,1.42,5.7,high(1.22),z,z+.115,0)
    box('light',1.22,1.42,5.7,high(1.22),z+.115,z+9.75/8,0)
section('steel',-4.875,4.875,[(1.22,high(1.22)),(1.42,high(1.22)),(1.42,high(1.42))],0)
for x,X in [(-10.3,-10.22),(1.42,1.5),(10.22,10.3)]:
    y=high(min(X,1.42)) if x<2 else low(x)
    box('dark',x,X,y-.07,y+.6,-6.07,6.51)

# Recessed plaque on a cross rail. Raised half-sun above staggered boards.
stage='Detail_Badge'
box('steel',-3.05,3.05,4.52,5.96,5.68,5.93,.055)
box('dark',-2.95,2.95,4.6,5.88,5.93,6.02,.024)
box('flame',-3.09,3.09,4.43,4.52,5.68,6.06)
box('light',-2,2,4.32,4.43,5.68,6)
box('trim',-1.45,-1.43,4.8,5.68,6.02,6.05,.003)
cx,cy=-2.21,5.21
section('flame',6.02,6.10,[(cx+.38*math.cos(j*math.pi/16),cy+.38*math.sin(j*math.pi/16)) for j in range(17)],.008)
for j in range(7):
    t=(j+1)*math.pi/8
    section('gold',6.02,6.09,[(cx+r*math.cos(t)-w*math.sin(t),cy+r*math.sin(t)+w*math.cos(t)) for r,w in ((.445,-.029),(.575,-.029),(.575,.029),(.445,.029))],.006)
for j,w in enumerate((.58,.48,.35)):
    y=5.065-.15*j
    section(('pine','gold','flame')[j],6.02,6.10,[(cx-w,y),(cx+w-.08,y),(cx+w,y+.095),(cx-w+.08,y+.095)],.008)
for s in (-1,1):
    for u in (2.12,2.4):
        box('beam',*span(s,u-.024,u+.024),.88,4.36,5.68,5.725,.004)
    for y in (.39,.62):
        box('flame',*span(s,2.02,2.5),y,y+.08,5.68,5.74)
    for j in range(4):
        u=2.544+j*.13
        box('oak',*span(s,u,u+.072),.2,5.38,5.125,5.41,0)
    # Large eave outriggers over glazing with overhanging fins.
    for u in (3.22,8.94):
        a,c=span(s,u-.155,u+.155)
        box('oak',a,c,5.38,5.7,5.125,6.29)
        box('steel',a,c,5.38,5.7,6.29,6.35)
    box('dark',*span(s,3.38,8.75),5.38,5.57,5.125,5.81)
    for j in range(6):
        u=3.43+j*1.054
        box('oak',*span(s,u-.041,u+.041),1.17,5.21,5.125,5.39,0)
    for j in range(5):
        u=3.55+j*1.054
        box('light',*span(s,u,u+.8),5.33,5.38,5.41,5.72,0)
def zone(x,X,y,Y,z,Z):
    return (z,Z,[(x,y),(X,y),(X,Y),(x,Y)])
gate=zone(-2,2,.2,4.2,0,7)
assert overlap(gate,zone(-1,1,1,2,4,5))
for test in (zone(-8.5,8.5,.2,3.10,-4.85,-3.8),
             zone(-7.8,-3.6,0,1.55,5.55,6.28),zone(3.6,7.8,0,1.55,5.55,6.28)):
    assert not any(overlap(test,a) for a in solids)
import runpy
module=root.parent/'west_fittings.py'
if module.exists() and '--shell-only' not in args:
    stage='Detail_Fittings'
    runpy.run_path(str(module))['build'](box,section)
assert not any(overlap(gate,a) for a in solids)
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
        bs.inputs['Base Color'].default_value=(.95,.53,.2,1)
        bs.inputs['Alpha'].default_value=.37
        bs.inputs['Roughness'].default_value=.14
    else:
        p=path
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
            l[uv].uv=(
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
assert total<=17000
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(root/'West02.blend'),compress=True)
glb = str(export_dir / "West02.glb")
bpy.ops.export_scene.gltf(filepath=glb,export_format='GLB',export_yup=True)
other=bpy.data.scenes.new('QA')
bpy.context.window.scene=other
bpy.ops.import_scene.gltf(filepath=glb)
assert len(other.objects)==len(parts)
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
render('Morgenrot',(11,-31,10),(0,0,4.2),24.5)
render('Portal',(0,-16,5.25),(0,-5,5.25),8.5)
render('Innen',(-5.3,-4,1.9),(0,4,2.38),0)
render('Front',(0,-26,5),(0,0,5),23)
render('Nordlicht',(17,-11,19),(0,0,4),25)
for key in ('Detail_Badge','Roof_Shell','Hall_Core','Hall_Glass'):
    sc.objects[key].hide_render=True
render('Rahmen',(13,-26,14),(0,0,2.7),23)


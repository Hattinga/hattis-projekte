"""The driveways on the real ground. bash run.sh views_drives.py -- Heide Sued ..."""
import sys; from pathlib import Path
sys.dont_write_bytecode=True; me_=Path(__file__).resolve().parent; sys.path[:0]=[str(me_),str(me_.parent/'f8-ground')]
import bpy
from world import YARDS,WM01,HEX,np,replaced
from mathutils import Matrix,Vector as V
from math import radians
def app(path,want):
    with bpy.data.libraries.load(str(path)) as (a,b): b.objects=[n for n in a.objects if want(n)]
    for o in b.objects: bpy.context.scene.collection.objects.link(o)
    return list(b.objects)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
g=app(me_.parent/'f8-ground/Ground.blend',lambda n:n.startswith('Ground_')); have={o.name for o in g}|replaced(); g+=app(WM01,lambda n:n.startswith('Ground_') and n not in have)
def mat(h):
    m=bpy.data.materials.get('M'+h)
    if m: return m
    m=bpy.data.materials.new('M'+h); m.use_nodes=True; p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); p.inputs['Base Color'].default_value=[((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in(0,2,4)]+[1]; p.inputs['Roughness'].default_value=.85; return m
for o in g: o.data=o.data.copy(); o.data.materials.clear(); o.data.materials.append(mat(HEX.get(o.name.split('_')[3],'8BAC56')))
dr=app(me_/'Drives.blend',lambda n:n.startswith('Drive')); yd=app(me_/'Yard.blend',lambda n:n.startswith(('Yard_','Lines_','Fence_','Posts_','Plants_')) and '.' not in n)
base={o.name:o.location.copy() for o in dr+yd}
sun=bpy.data.objects.new('Sun',bpy.data.lights.new('Sun','SUN')); sun.data.energy=3.6; sun.rotation_euler=(.75,.15,-.75); sc.collection.objects.link(sun)
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); b.inputs[0].default_value=(.55,.75,1,1); b.inputs[1].default_value=.75
cam=bpy.data.objects.new('Cam',bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=24; cam.data.clip_end=900
sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.cycles.use_denoising=True; sc.cycles.max_bounces=3; sc.view_settings.view_transform='Standard'; sc.render.resolution_x,sc.render.resolution_y=960,600
for a in sys.argv[sys.argv.index('--')+1:]:
    n,kind=a.split(':') if ':' in a else (a,'eye'); y=YARDS[n]; M=Matrix.Translation((y.ox,y.oy,y.z))@Matrix.Rotation(radians(y.yaw),4,'Z')
    for o in dr+yd: o.matrix_world=M@Matrix.Translation(base[o.name]); o.hide_render=o.name.startswith('Drive') and not o.name.startswith('Drive'+n+'_')
    at,to=((4,-76,16),(25,-62,-1)) if kind=='top' else ((25,-90 if n!='Sued' else -68,2.2),(24,-55,1))
    cam.location=M@V(at); cam.rotation_euler=(M.to_3x3()@(V(to)-V(at))).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=str(me_/'views'/f'Drive{n}{"" if kind=="eye" else "Top"}.png'); bpy.ops.render.render(write_still=True)

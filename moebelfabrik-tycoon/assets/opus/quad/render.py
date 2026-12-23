"""blender -b --factory-startup -t 2 -P render.py -- <view> ; same floor, sun and lens for old and new."""
import bpy, math, sys
from pathlib import Path
from mathutils import Vector as V, Matrix as M
here=Path(__file__).resolve().parent; A=here.parent.parent; view=sys.argv[-1]; O=V((-19,-15,0))
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
def app(p,f,X):
    with bpy.data.libraries.load(str(p)) as (a,b): b.objects=[n for n in a.objects if f(n)]
    bpy.context.view_layer.update(); out=[]
    for o in b.objects:
        if o.type=='MESH': s.collection.objects.link(o); out.append(o)
    bpy.context.view_layer.update()
    for o in out: o.matrix_world=X@o.matrix_world
    return out
def mat(n,c,r=.8):
    m=bpy.data.materials.new(n); m.use_nodes=True; p=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=r; return m
def box(c,d,m,rot=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c,rotation=(rot,0,0)); o=bpy.context.object; o.scale=d; o.data.materials.append(m)
    b=o.modifiers.new('b','BEVEL'); b.width=.02
old=view.startswith('old'); v=view.split('-')[-1]; g=0 if old else .07
if old: app(A/'art-study/05-fleet/ATV.blend',lambda n:n.startswith('ATV'),M())
else: app(here/'Quad.blend',lambda n:n.startswith('ATV'),M.Translation(-O))
def cargo(kind,x,y,z):
    r=app(A/'art-study/04-stock/Stock.blend',lambda n:n.startswith(kind),M()); w=[o.matrix_world@q.co for o in r for q in o.data.vertices]
    c=V([(min(p[i] for p in w)+max(p[i] for p in w))/2 for i in range(3)])
    for o in r: o.matrix_world=M.Translation(V((x,y,z))-c)@o.matrix_world
def rider():
    sk,sh,tr=mat('sk',(.75,.5,.33)),mat('sh',(.1,.28,.62)),mat('tr',(.10,.12,.17))
    box((0,.25,1.12),(.52,.26,.54),sh); box((0,.25,1.55),(.30,.30,.30),sk)
    for q in(-1,1):
        box((q*.21,.02,.90),(.17,.52,.17),tr); box((q*.31,-.10,.58),(.17,.17,.52),tr)
        box((q*.35,.02,1.17),(.14,.62,.14),sh,.42); 
if v in('side','ride'): cargo('Large',0,.735,.92); rider()
if v in('trailer','tow'):
    T=app(here/'Trailer.blend',lambda n:n.startswith('Trailer'),M.Translation((0,1.038,0)))
    if v=='trailer':
        H=V((0,1.038+2.284,.494))
        for o in T:
            if o.name.startswith('TrailerGate'): o.matrix_world=M.Translation(H)@M.Rotation(math.radians(-100),4,'X')@M.Translation(-H)@o.matrix_world
    for y in(2.2,2.65): cargo('Large',0,y,.52+.084)
bpy.ops.mesh.primitive_plane_add(size=80,location=(0,0,g)); bpy.context.object.data.materials.append(mat('Floor',(.42,.47,.54)))
w=s.world=bpy.data.worlds.new('W'); w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.72,.82,1,1); bg.inputs[1].default_value=.62
d=bpy.data.lights.new('L','SUN'); d.energy=2.9; d.angle=.12; o=bpy.data.objects.new('L',d); o.rotation_euler=(math.radians(48),0,math.radians(-38 if v not in('rear','trailer') else 150)); s.collection.objects.link(o)
C={'front':((-3.28,-4.06,1.7),(0,0,.58),60),'rear':((3.1,3.7,1.7),(0,0,.58),60),'side':((5.6,-.3,1.35),(0,0,.82),58),'ride':((-2.4,-4.6,1.55),(0,.1,.8),50),
 'trailer':((3.9,5.6,2.1),(0,1.5,.45),50),'tow':((-6.6,.2,1.6),(0,1.05,.5),52),'steer':((-1.9,-3.3,1.0),(0,-.5,.5),60)}[v]
if v=='steer':
    for o in s.objects:
        if 'Front_' in o.name: o.rotation_euler=(0,0,math.radians(32))
cd=bpy.data.cameras.new('C'); cd.lens=C[2]; c=bpy.data.objects.new('C',cd); c.location=C[0]; c.rotation_euler=(V(C[1])-V(C[0])).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(c); s.camera=c
s.render.engine='CYCLES'; s.cycles.samples=20; s.cycles.use_denoising=True; s.cycles.max_bounces=4; s.render.threads_mode='FIXED'; s.render.threads=2
s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.2
s.render.resolution_x,s.render.resolution_y=(900,560); s.render.image_settings.file_format='PNG'
s.render.filepath=str((here/'views' if view in('front','rear','side','trailer') else Path(sys.argv[-2]))/f'{view}.png'); bpy.ops.render.render(write_still=True)

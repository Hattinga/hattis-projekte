"""blender ... -P render.py -- <front rear side player ride game steer old backface icon> [folder]   Views next to a 1.5 m figure."""
import sys; sys.dont_write_bytecode=True
import bpy, math, json
from pathlib import Path
from mathutils import Vector as V, Matrix as M
here=Path(__file__).resolve().parent; arg=sys.argv[sys.argv.index('--')+1:]; v=arg[0]; out=Path(arg[1]) if len(arg)>1 else here/'views'
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
def app(p,f,X):
    with bpy.data.libraries.load(str(p)) as (a,b): b.objects=[n for n in a.objects if f(n)]
    o_=[o for o in b.objects if o.type=='MESH']
    for o in o_: s.collection.objects.link(o)
    bpy.context.view_layer.update()
    for o in o_: o.matrix_world=X@o.matrix_world
    return o_
mats={}
def mat(c,r=.8):
    if c not in mats:
        m=mats[c]=bpy.data.materials.new('m'); m.use_nodes=True; p=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); p.inputs['Base Color'].default_value=(*[(x/255)**2.2 for x in c],1); p.inputs['Roughness'].default_value=r
    return mats[c]
SK,SH,TR=(245,205,48),(235,110,50),(40,52,70)
def cube(c,d,k,X=M.Identity(4),r=0):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.matrix_world=X@M.Translation(c)@M.Rotation(r,4,'X')@M.Diagonal((*d,1)); o.data.materials.append(mat(k))
def person(X,seat=None):
    if not seat:
        L=[((0,0,.84),(.56,.28,.56),SH),((0,0,1.31),(.33,.33,.34),SK)]
        for q in SD: L+=[((q*.14,0,.28),(.27,.27,.56),TR),((q*.42,0,.84),(.27,.27,.56),SK)]
        for c,d,k in L: cube(c,d,k,X)
        return
    x,y,z=seat; X=M.Translation((x,y,z)); cube((0,0,.32),(.52,.26,.54),SH,X); cube((0,0,.77),(.32,.32,.33),SK,X); mate=y<0
    for q in SD:
        if mate: cube((q*.14,-.27,.08),(.22,.54,.16),TR,X); cube((q*.36,-.10,.36),(.18,.24,.44),SK,X)
        else: cube((q*.25,-.19,.07),(.17,.46,.16),TR,X); cube((q*.315,-.26,-.24),(.17,.18,.48),TR,X); cube((q*.36,-.22,.31),(.14,.62,.14),SK,X,.32)
SD=(-1,1)
if v=='old': app(here.parents[1]/'quad/Quad.blend',lambda n:n.startswith('ATV'),M.Translation((19,15,-.06)))
else: Q=app(here/'Quad.blend',lambda n:n.startswith('Quad'),M())
if v in('ride','game','side'): person(None,(0,.25,.77)); cube((0,.735,.87),(.40,.40,.168),(200,144,91))
if v=='ride': person(None,(0,-.705,.786))
if v in('front','rear','side','player','old'): person(M.Translation({'front':(1.35,.3,0),'rear':(-1.35,.2,0),'side':(-1.3,.0,0),'player':(1.3,-.2,0),'old':(1.35,.3,0)}[v]))
if v in('steer','front'):
    for o in Q:
        if 'Front_' in o.name: o.rotation_euler=(0,0,math.radians(30 if v=='steer' else 18))
if v.startswith('back'):
    for m_ in bpy.data.materials:
        if not m_.node_tree: continue
        nt=m_.node_tree; g=nt.nodes.new('ShaderNodeNewGeometry'); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(1,0,1,1); e.inputs[1].default_value=2; x=nt.nodes.new('ShaderNodeMixShader'); u=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'); b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
        nt.links.new(g.outputs['Backfacing'],x.inputs[0]); nt.links.new(b.outputs[0],x.inputs[1]); nt.links.new(e.outputs[0],x.inputs[2]); nt.links.new(x.outputs[0],u.inputs[0])
w=s.world=bpy.data.worlds.new('W'); w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND')
cd=bpy.data.cameras.new('C'); c=bpy.data.objects.new('C',cd); s.collection.objects.link(c); s.camera=c
def sun(r,e,a):
    d=bpy.data.lights.new('L','SUN'); d.energy=e; d.angle=a; o=bpy.data.objects.new('L',d); o.rotation_euler=[math.radians(q) for q in r]; s.collection.objects.link(o)
s.render.engine='CYCLES'; s.cycles.samples=24; s.cycles.use_denoising=True; s.cycles.max_bounces=4; s.render.threads_mode='FIXED'; s.render.threads=4; s.render.image_settings.file_format='PNG'
if v=='icon':    # light and framing of ../../r2vehicles/icons.py
    man=json.loads((here/'manifest.json').read_text())['objects']
    for o in Q: o.data.materials.clear(); o.data.materials.append(mat(tuple(man[o.name]['color']),.6))
    bg.inputs[0].default_value=(.9,.95,1,1); bg.inputs[1].default_value=.75; sun((42,-18,-20),3.4,.3); sun((60,0,120),1,1); y,p=math.radians(40),math.radians(22)
    d=V((math.sin(y)*math.cos(p),-math.cos(y)*math.cos(p),math.sin(p))); q=d.to_track_quat('Z','Y'); r,u=q@V((1,0,0)),q@V((0,1,0)); P=[o.matrix_world@k.co for o in Q for k in o.data.vertices]
    a,b=[[k.dot(n) for k in P] for n in(r,u)]; cd.type='ORTHO'; c.rotation_mode='QUATERNION'; c.rotation_quaternion=q; c.location=r*(max(a)+min(a))/2+u*(max(b)+min(b))/2+d*9; cd.ortho_scale=max(max(a)-min(a),max(b)-min(b))*1.06
    s.render.film_transparent=True; s.view_settings.view_transform='Standard'; s.render.image_settings.color_mode='RGBA'; s.render.resolution_x=s.render.resolution_y=512; s.render.filepath=str(here/'icon.png')
else:
    bpy.ops.mesh.primitive_plane_add(size=80); bpy.context.object.data.materials.append(mat((172,178,186),.9)); bg.inputs[0].default_value=(.68,.80,1,1); bg.inputs[1].default_value=.75
    e,t,cd.lens,z={'front':((-2.7,-4.0,1.45),(.15,0,.62),52,-38),'old':((-2.7,-4.0,1.45),(.15,0,.62),52,-38),'rear':((2.9,3.8,1.6),(-.15,0,.62),52,150),'side':((5.6,-.2,1.2),(0,0,.80),52,40),'player':((-1.5,-3.6,1.4),(.15,0,.55),44,-38),
      'ride':((-2.6,-4.3,1.6),(0,0,.80),50,-38),'game':((.6,6.2,3.0),(0,0,.8),50,150),'steer':((-1.0,-3.0,.75),(0,-.5,.52),58,-30),'backface':((-2.4,-3.4,1.9),(0,0,.55),52,-38),'backrear':((-2.6,3.6,.7),(0,0,.45),52,150)}[v]
    sun((46,0,z),3.0,.1); c.location=e; c.rotation_euler=(V(t)-V(e)).to_track_quat('-Z','Y').to_euler(); s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.25; s.render.resolution_x,s.render.resolution_y=960,600; s.render.filepath=str(out/f'{v}.png')
bpy.ops.render.render(write_still=True)

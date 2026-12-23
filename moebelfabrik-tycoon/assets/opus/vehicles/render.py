"""blender -b --factory-startup -t 2 -P render.py -- <view...>"""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,__file__.replace('\\','/').rsplit('/',1)[0])
from scene import *
import scene
def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True); mats.clear(); cache.clear(); s=bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=120); bpy.context.object.data.materials.append(mat('floor',(172,178,186),r=.9))
    w=s.world=bpy.data.worlds.new('W'); w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.62,.78,1,1); bg.inputs[1].default_value=.7
    return s
def veh(n,X=M.Identity(4),load=None,driver=False,steer=0):
    m=man(n); obs=glb('OP_'+n,X,m['objects'])
    if steer:
        for o in obs:
            if 'Front_' in o.name: o.matrix_world=o.matrix_world@M.Rotation(math.radians(steer),4,'Z')
    if load=='small': [goods('Small',spot(e,X)) for e in m['slots']]
    if load=='large': [goods('Large',spot(e,X)) for e in m['pairs']]
    if load=='mix':
        for i,e in enumerate(m['slots']): goods(('Stool','StoolPaint','Carton','Small')[(i*3+i//4)%4],spot(e,X))
    if driver: person(X,m['seat']['point'])
def shoot(s,name,eye,aim,lens,sun=-38,size=(960,600)):
    d=bpy.data.lights.new('L','SUN'); d.energy=3.0; d.angle=.1; o=bpy.data.objects.new('L',d); o.rotation_euler=(math.radians(46),0,math.radians(sun)); s.collection.objects.link(o)
    cd=bpy.data.cameras.new('C'); cd.lens=lens; c=bpy.data.objects.new('C',cd); c.location=eye; c.rotation_euler=(V(aim)-V(eye)).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(c); s.camera=c
    s.render.engine='CYCLES'; s.cycles.samples=20; s.cycles.use_denoising=True; s.cycles.max_bounces=5; s.cycles.transparent_max_bounces=12; s.render.threads_mode='FIXED'; s.render.threads=2
    s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.25; s.render.resolution_x,s.render.resolution_y=size; s.render.image_settings.file_format='PNG'
    s.render.filepath=str(here/'views'/f'{name}.png'); bpy.ops.render.render(write_still=True)
T=lambda x,y,r=0: M.Translation((x,y,0))@M.Rotation(math.radians(r),4,'Z')
for v in sys.argv[sys.argv.index('--')+1:]:
    s=fresh()
    if v in('pickup','van'):
        n=v.capitalize(); veh(n,T(-1.9,0,-38),None,True,20 if v=='van' else 0); veh(n,T(2.1,.3,150),'large' if v=='van' else 'mix'); shoot(s,v,(0,-10.2,2.9),(0,0,.80),48)
    if v=='alle':
        q=json.loads((here.parent/'quad/manifest.json').read_text()); veh('Pickup',T(-.55,0,152),'small',True); veh('Van',T(2.55,.3,152),'large',True)
        glb('OP_Quad2',T(-3.35,-.3,152)@M.Translation((19,15,0)),q['objects']); person(T(-2.2,-2.3,150)); shoot(s,v,(-.6,-11.6,3.1),(-.35,0,.7),46)
    if v=='hinten':
        veh('Pickup',T(-1.5,0,0),'large',True); veh('Van',T(1.5,0,0),'small',True); person(T(0,2.7,0)); shoot(s,v,(.3,8.6,1.75),(0,0,.95),40,150)
    if v=='kabine': veh('Pickup',T(-1.5,0,0),None,True); veh('Van',T(1.5,0,0),None,True); shoot(s,v,(-1.6,-6.2,1.9),(0,-.4,1.1),50)

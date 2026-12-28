"""bash run.sh render.py <vorn hinten seite augenhoehe offen kabine alt icon>"""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,__file__.replace('\\','/').rsplit('/',1)[0])
from scene import *
T=lambda x,y,r=0: M.Translation((x,y,0))@M.Rotation(math.radians(r),4,'Z')
def shoot(name,eye,aim,lens,sun=-38,ortho=0,size=(960,600)):
    s=bpy.context.scene
    if not ortho: bpy.ops.mesh.primitive_plane_add(size=120); bpy.context.object.data.materials.append(mat((172,178,186),r=.9))
    w=s.world=bpy.data.worlds.new('W'); w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.62,.78,1,1); bg.inputs[1].default_value=.8
    d=bpy.data.lights.new('L','SUN'); d.energy=3.; d.angle=.1; o=bpy.data.objects.new('L',d); o.rotation_euler=(math.radians(46),0,math.radians(sun)); s.collection.objects.link(o)
    cd=bpy.data.cameras.new('C'); cd.lens=lens; c=bpy.data.objects.new('C',cd); c.location=eye; c.rotation_euler=(V(aim)-V(eye)).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(c); s.camera=c
    if ortho: cd.type='ORTHO'; cd.ortho_scale=ortho; s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'; s.view_settings.view_transform='Standard'; bg.inputs[0].default_value=(.9,.95,1,1)
    else: s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.25
    s.render.engine='CYCLES'; s.cycles.samples=24; s.cycles.use_denoising=True; s.cycles.max_bounces=5; s.cycles.transparent_max_bounces=16
    s.render.resolution_x,s.render.resolution_y=size; s.render.image_settings.file_format='PNG'; s.render.filepath=str(here/name); bpy.ops.render.render(write_still=True)
load=lambda X: [carton(spot(e,X)) for e in man['slots']]
crew=lambda X: person(X,man['seat']['point'])
for v in sys.argv[sys.argv.index('--')+1:]:
    fresh(); I=T(0,0); n=f'views/{v}.png'
    if v=='vorn': X=T(0,0,-38); van(X,0,18); crew(X); person(T(2.9,-1.6,-20)); shoot(n,(.3,-11,3.0),(.35,0,1.15),46)
    if v=='hinten': X=T(0,0,145); van(X); person(T(-3.0,-1.6,20)); shoot(n,(-.2,-11,3.0),(-.3,0,1.15),46)
    if v=='seite': van(I); crew(I); person(T(1.7,-3.6,90)); shoot(n,(16,-.4,1.6),(0,-.4,1.25),62,55)
    if v=='rechts': van(I); shoot(n,(-11,4.5,2.6),(0,.2,1.2),52,-125)
    if v=='augenhoehe': X=T(0,0,-28); van(X); crew(X); person(T(2.6,-2.4,-30)); shoot(n,(-1.2,-7.2,1.45),(.3,0,1.25),30)
    if v=='offen': X=T(0,0,162); van(X,110); load(X); person(T(2.5,-3.4,20)); shoot(n,(.3,-9.2,2.2),(.15,-1.5,1.25),42)
    if v=='leer': X=T(0,0,172); van(X,110); shoot(n,(.2,-7.0,1.9),(.1,-2,1.45),38)
    if v=='kabine': van(I); crew(I); person(I,man['mate']['point']); shoot(n,(1.6,-6.2,2.5),(0,-1.2,1.55),50)
    if v=='alt':
        with bpy.data.libraries.load(str(old/'Van.blend')) as(a,b): b.objects=a.objects
        for o in b.objects: bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); o.matrix_world=T(-3,0,-38)@o.matrix_world
        van(T(1.6,0,-38)); shoot(n,(-.4,-13,3.2),(-.5,0,1.0),42)
    if v=='icon':
        van(I); y,p=math.radians(145),math.radians(30); d=V((math.sin(y)*math.cos(p),-math.cos(y)*math.cos(p),math.sin(p))); q=d.to_track_quat('Z','Y').to_matrix(); r,u=q@V((1,0,0)),q@V((0,1,0))
        pts=[o.matrix_world@w.co for o in bpy.data.objects if o.type=='MESH' for w in o.data.vertices]; a=[w.dot(r) for w in pts]; b=[w.dot(u) for w in pts]
        c=r*(max(a)+min(a))/2+u*(max(b)+min(b))/2; shoot('icon.png',c+d*20,c,50,-20,max(max(a)-min(a),max(b)-min(b))*1.06,(512,512))

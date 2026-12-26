"""bash run.sh render.py <vorn heck seite spieler palette vergleich icon | detail names>"""
from pathlib import Path
import sys; sys.path.insert(0,str(Path(__file__).resolve().parent))
from scene2 import *
T=lambda x,y,r=0: M.Translation((x,y,0))@M.Rotation(math.radians(r),4,'Z'); SEAT=MAN['anchors']['seat']['point']
def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True); scene.mats.clear(); s=bpy.context.scene; w=s.world=bpy.data.worlds.new('W'); w.use_nodes=True
    bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.62,.78,1,1); bg.inputs[1].default_value=.8; return s
def shoot(s,name,eye,aim,lens,sun=-38,size=(960,600),icon=False):
    if not icon: bpy.ops.mesh.primitive_plane_add(size=120); bpy.context.object.data.materials.append(mat('floor',(172,178,186),r=.9))
    d=bpy.data.lights.new('L','SUN'); d.energy=3.4; d.angle=.1; o=bpy.data.objects.new('L',d); o.rotation_euler=(math.radians(46),0,math.radians(sun)); s.collection.objects.link(o)
    cd=bpy.data.cameras.new('C'); cd.lens=lens; cd.clip_start=.02; c=bpy.data.objects.new('C',cd); c.location=eye; c.rotation_euler=(V(aim)-V(eye)).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(c); s.camera=c
    s.render.engine='CYCLES'; s.cycles.samples=24; s.cycles.use_denoising=True; s.cycles.max_bounces=4; s.view_settings.view_transform='Standard' if icon else 'AgX'
    if not icon: s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.25
    s.render.film_transparent=icon; s.render.image_settings.color_mode='RGBA' if icon else 'RGB'
    s.render.resolution_x,s.render.resolution_y=size; s.render.image_settings.file_format='PNG'
    s.render.filepath=str(ME/('icon.png' if icon else f'views/{name}.png')); bpy.ops.render.render(write_still=True)
I=M.Identity(4)
for v in sys.argv[sys.argv.index('--')+1:]:
    s=fresh()
    if v=='vorn': lift(I,.12); person(I,SEAT); person(T(1.5,-.3,20)); shoot(s,v,(3.6,-5.6,2.3),(.35,-.45,1.27),40,10)
    if v=='heck': lift(I,.12); person(T(-1.35,.4,160)); shoot(s,v,(2.9,4.9,2.3),(-.25,-.1,1.27),40,130)
    if v=='seite': lift(I,.12); person(I,SEAT); person(T(-1.2,1.6,60)); shoot(s,v,(8.5,-.6,1.5),(0,-.45,1.25),62,60)
    if v=='spieler': lift(T(0,0,25),.12); person(T(0,0,25),SEAT); person(T(-1.6,-.4,10)); shoot(s,v,(-1.6,-4.4,1.45),(-.2,-.2,1.15),30)
    if v=='palette':
        for x,h in((-2.6,.30),(0,1.2),(2.6,2.4)): X=T(x,0,-35); lift(X,h); loaded(X,h); person(X,SEAT)
        shoot(s,v,(-1.5,-11.5,2.6),(-.35,-.5,1.75),42)
    if v=='mast': lift(I,2.4); loaded(I,2.4,False); shoot(s,v,(-2.6,-4.6,2.0),(0,-.7,1.85),34)
    if v=='masthinten': lift(I,1.2); shoot(s,v,(2.3,3.6,2.9),(0,-.5,1.5),34,130)
    if v=='vergleich': lift(T(-1.3,0,-35),.12,True); lift(T(1.3,0,-35),.12); person(T(0,-.6,0)); shoot(s,v,(0,-8.0,2.4),(0,0,1.1),46)
    if v=='vergleichheck': lift(T(-1.3,0,145),.12,True); lift(T(1.3,0,145),.12); person(T(0,.2,0)); shoot(s,v,(0,-7.6,2.4),(0,0,1.1),46)
    if v=='detail': lift(I,.12); shoot(s,v,(2.0,1.6,2.2),(0,-.1,.95),36,110)
    if v=='icon':
        lift(I,.45); y,p=math.radians(-35),math.radians(24); d=V((math.sin(y)*math.cos(p),-math.cos(y)*math.cos(p),math.sin(p)))
        shoot(s,v,V((.03,-.62,1.25))+d*12,(.03,-.62,1.25),134,-20,(512,512),True)

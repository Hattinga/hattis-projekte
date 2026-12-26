"""bash run.sh render.py <vorn hinten seite spieler beladen vergleich icon ...>"""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
ME=Path(__file__).resolve().parent; sys.path.insert(0,str(ME))
from scene import *
m=json.loads((ME/'manifest.json').read_text(encoding='utf8'))
def fresh(floor=True):
    bpy.ops.wm.read_factory_settings(use_empty=True); mats.clear(); s=bpy.context.scene
    if floor: bpy.ops.mesh.primitive_plane_add(size=120); bpy.context.object.data.materials.append(mat('floor',(172,178,186),r=.9))
    w=s.world=bpy.data.worlds.new('W'); w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.62,.78,1,1); bg.inputs[1].default_value=.7
    return s
def carton(X):
    for c,d,k in(((0,0,.2965),(.433,.435,.593),(205,150,95)),((0,0,.38),(.436,.438,.05),(225,90,60)),((0,0,.594),(.07,.438,.004),(235,215,170))):
        bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.matrix_world=X@M.Translation(c)@M.Diagonal((*d,1)); o.data.materials.append(mat('c%d'%k[1],k))
def truck(X,load=False,crew=False,steer=0):
    for o in glb('Truck',X,m['objects'],keep=lambda n:load or not n.startswith('TruckPallet')):
        if steer and 'Front_' in o.name: o.matrix_world=o.matrix_world@M.Rotation(math.radians(steer),4,'Z')
    if load: [carton(spot(e,X)) for e in m['slots']]
    if crew: person(X,m['seat']['point']); person(X,m['mate']['point'])
def old(X):
    with bpy.data.libraries.load(str(ME.parent.parent/'truck/Truck.blend')) as (a,b): b.objects=a.objects
    for o in b.objects:
        if o and o.type=='MESH' and not o.name.startswith('TruckPallet'): bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); o.matrix_world=X@o.matrix_world
def shoot(s,name,eye,aim,lens,sun=-38,ortho=0):
    d=bpy.data.lights.new('L','SUN'); d.energy=3.0; d.angle=.1; o=bpy.data.objects.new('L',d); o.rotation_euler=(math.radians(46),0,math.radians(sun)); s.collection.objects.link(o)
    cd=bpy.data.cameras.new('C'); cd.lens=lens; cd.clip_start=.02; c=bpy.data.objects.new('C',cd); c.location=eye; c.rotation_euler=(V(aim)-V(eye)).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(c); s.camera=c
    if ortho: cd.type='ORTHO'; cd.ortho_scale=ortho
    s.render.engine='CYCLES'; s.cycles.samples=20; s.cycles.use_denoising=True; s.cycles.max_bounces=5; s.cycles.transparent_max_bounces=12; s.render.threads_mode='FIXED'; s.render.threads=4
    s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.25; s.render.resolution_x,s.render.resolution_y=960,600; s.render.image_settings.file_format='PNG'
    s.render.filepath=str(ME/'views'/f'{name}.png')
    if name=='icon': s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'; s.view_settings.view_transform='Standard'; s.view_settings.look='None'; s.view_settings.exposure=0; s.render.resolution_x=s.render.resolution_y=512; s.render.filepath=str(ME/'icon.png')
    bpy.ops.render.render(write_still=True)
T=lambda x,y,r=0: M.Translation((x,y,0))@M.Rotation(math.radians(r),4,'Z')
for v in sys.argv[sys.argv.index('--')+1:]:
    s=fresh(v!='icon'); I=M.Identity(4)
    if v=='vorn': truck(I,crew=True,steer=22); person(T(2.0,-1.0,30)); shoot(s,v,(6.6,-8.6,2.9),(.1,.55,1.15),44)
    if v=='hinten': truck(I); person(T(-1.9,4.6,150)); shoot(s,v,(6.8,9.6,3.3),(-.2,1.2,1.0),37,150)
    if v=='seite': truck(I,crew=True); person(T(1.6,5.0,90)); shoot(s,v,(20,1.15,1.45),(0,1.15,1.45),50,60,ortho=10)
    if v=='spieler': truck(I,crew=True); person(T(1.75,-3.0,20)); shoot(s,v,(3.3,-6.6,1.45),(.0,-1.7,1.35),30)
    if v=='beladen': truck(I,True,True); person(T(-1.9,3.2,-140)); shoot(s,v,(-7.0,8.4,3.9),(0,1.0,1.2),44,-150)
    if v=='vergleich': truck(T(-1.7,.6)); old(T(1.7,.6)); person(T(0,-2.8)); shoot(s,v,(8.2,-10.5,4.2),(0,.6,1.1),42)
    if v=='nah': truck(I,crew=True,steer=35); shoot(s,v,(3.6,-5.0,2.3),(.3,-1.9,1.3),40)
    if v=='heck': truck(I); shoot(s,v,(3.2,7.2,1.6),(.2,3.3,.9),38,150)
    if v=='icon':
        truck(I); y,p=math.radians(145),math.radians(30); d=V((math.sin(y)*math.cos(p),-math.cos(y)*math.cos(p),math.sin(p))); q=d.to_track_quat('Z','Y').to_matrix(); r,u=q@V((1,0,0)),q@V((0,1,0))
        P=[o.matrix_world@w.co for o in bpy.data.objects if o.type=='MESH' for w in o.data.vertices]; a=[w.dot(r) for w in P]; b=[w.dot(u) for w in P]; aim=r*(max(a)+min(a))/2+u*(max(b)+min(b))/2
        shoot(s,v,aim+d*20,aim,50,-20,ortho=max(max(a)-min(a),max(b)-min(b))*1.06)

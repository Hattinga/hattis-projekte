"""bash run.sh render.py <leer beladen hinten kabine unten waren>   Views of truck and goods, floor and light as in ../vehicles/render.py"""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
ME=Path(__file__).resolve().parent; sys.path[:0]=[str(ME.parent/'vehicles')]
from scene import *
import scene
rd=lambda p: json.loads(p.read_text(encoding='utf8'))
OBJ={}
def ware(f,p):
    m=rd(p); OBJ.update(m['objects'])
    for k,c in m['cells'].items(): GOODS.setdefault(k,(f,tuple(c['origin'])))
for f,p in(('OP_Goods3',ME.parent/'line-c/manifest-goods3.json'),('OP_Goods4',ME/'manifest-goods4.json')):
    if p.exists(): ware(f,p)
def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True); mats.clear(); cache.clear(); s=bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=120); bpy.context.object.data.materials.append(mat('floor',(172,178,186),r=.9))
    w=s.world=bpy.data.worlds.new('W'); w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.62,.78,1,1); bg.inputs[1].default_value=.7
    return s
def truck(X,load=None,driver=False,steer=0):
    m=rd(ME/'manifest-truck.json'); obs=glb('OP_Truck',X,m['objects'],keep=lambda n:load or not n.startswith('TruckPallet'))
    for o in obs:
        if steer and 'Front_' in o.name: o.matrix_world=o.matrix_world@M.Rotation(math.radians(steer),4,'Z')
    if load:
        for i,e in enumerate(m['slots']): goods(load[i%len(load)],spot(e,X))
    if driver: person(X,m['seat']['point'])
def shoot(s,name,eye,aim,lens,sun=-38):
    d=bpy.data.lights.new('L','SUN'); d.energy=3.0; d.angle=.1; o=bpy.data.objects.new('L',d); o.rotation_euler=(math.radians(46),0,math.radians(sun)); s.collection.objects.link(o)
    cd=bpy.data.cameras.new('C'); cd.lens=lens; cd.clip_start=.02; c=bpy.data.objects.new('C',cd); c.location=eye; c.rotation_euler=(V(aim)-V(eye)).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(c); s.camera=c
    s.render.engine='CYCLES'; s.cycles.samples=20; s.cycles.use_denoising=True; s.cycles.max_bounces=5; s.cycles.transparent_max_bounces=12; s.render.threads_mode='FIXED'; s.render.threads=2
    s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.25; s.render.resolution_x,s.render.resolution_y=960,600; s.render.image_settings.file_format='PNG'
    s.render.filepath=str(ME/'views'/f'{name}.png'); bpy.ops.render.render(write_still=True)
T=lambda x,y,r=0: M.Translation((x,y,0))@M.Rotation(math.radians(r),4,'Z')
MIX=('TableCarton','TableCarton','Carton','Carton','ChairCarton','ChairCarton') if 'TableCarton' in GOODS else ('ChairCarton',)
for v in sys.argv[sys.argv.index('--')+1:]:
    s=fresh()
    if v=='leer': truck(T(-2.3,0,-42),steer=20); truck(T(2.7,.8,146)); person(T(.3,-2.6,0)); shoot(s,v,(0,-12.5,3.6),(.1,0,1.0),44)
    if v=='beladen': truck(T(-2.3,0,-60),MIX,True); truck(T(2.7,.8,146),MIX); shoot(s,v,(0,-12.5,3.6),(.1,0,1.1),44)
    if v=='hinten': truck(T(0,0,0),MIX,True); person(T(-1.7,3.7,0)); shoot(s,v,(1.9,8.6,1.75),(-.1,1.5,1.15),38,150)
    if v=='pritsche': truck(T(0,0,0)); shoot(s,v,(3.6,4.9,3.5),(0,1.1,1.0),40,60)
    if v=='kabine': truck(T(0,0,0),None,True); shoot(s,v,(2.6,-6.6,2.0),(0,-1.9,1.4),50)
    if v=='waren':
        for k,x,y in(('TableKit',-1.55,0),('TableSanded',-.80,0),('Table',-.15,0),('TablePaint',.42,0),('TableCarton',1.0,0),('Pallet',2.0,-.02),('Chair',-.15,.85),('ChairPaint',.42,.85),('ChairCarton',1.0,.85),('ChairKit',-1.55,.85),('ChairSanded',-.80,.85),('StoolPaint',1.9,1.1)): goods(k,T(x,y))
        shoot(s,v,(.35,-3.7,2.4),(.40,.33,.15),33)

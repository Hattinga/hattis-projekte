"""bash run.sh render.py <front beladen seite heck kabine stapler gabel laden waren>   Views; floor and light as in ../truck/render.py"""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
ME=Path(__file__).resolve().parent; sys.path[:0]=[str(ME.parent/'vehicles')]
from scene import *
rd=lambda p: json.loads(p.read_text(encoding='utf8')); FIT=.29
for f,p in(('OP_Goods3',ME.parent/'line-c/manifest-goods3.json'),('OP_Goods4',ME.parent/'truck/manifest-goods4.json'),('OP_Goods5',ME/'manifest-goods5.json')):
    for k,c in rd(p)['cells'].items(): GOODS.setdefault(k,(f,tuple(c['origin'])))
def width(k):
    for p in(ME.parent/'line-c/manifest-goods3.json',ME.parent/'truck/manifest-goods4.json',ME/'manifest-goods5.json'):
        c=rd(p)['cells'].get(k)
        if c and k!='Pallet': return max(c['size'][:2])
    return .43
def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True); mats.clear(); cache.clear(); s=bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=120); bpy.context.object.data.materials.append(mat('floor',(172,178,186),r=.9))
    w=s.world=bpy.data.worlds.new('W'); w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.62,.78,1,1); bg.inputs[1].default_value=.7
    return s
def big(X,load=(),driver=False,steer=0,out=()):
    m=rd(ME/'manifest-truckbig.json'); show=[p for p in(1,2,3) if load and p not in out]
    for o in glb('OP_TruckBig',X,m['objects'],keep=lambda n:not n.startswith('TruckPallet') or int(n[11]) in show):
        if steer and 'Front_' in o.name: o.matrix_world=o.matrix_world@M.Rotation(math.radians(steer),4,'Z')
    for e in m['pairs']:
        if e['pallet'] in show:
            k=load[(e['pallet']-1)%len(load)]
            for s in e['slots']: goods(k,spot(m['slots'][s-1],X)@M.Scale(min(1,FIT/width(k)),4))
    if driver: person(X,m['seat']['point'])
def lift(X,h=0,load=None,driver=True):
    m=rd(ME/'manifest-lift.json')
    for o in glb('OP_Lift',X,m['objects']):
        if o.name.startswith('LiftFork'): o.matrix_world=X@M.Translation((0,0,h))@X.inverted()@o.matrix_world
    if load:
        q=X@M.Translation((0,m['fork']['load'][1],h+m['fork']['top']-m['fork']['contact']['long']+.0005)); goods('Pallet',q)
        for l in range(3):
            for sx in(-1,1):
                for sy in(-1,1):
                    for d in(-.15,.15): goods(load,q@M.Translation((sx*.30+d,sy*.207,.148+l*.43))@M.Scale(FIT/width(load),4))
    if driver: person(X,m['anchors']['seat']['point'])
def shoot(s,name,eye,aim,lens,sun=-38):
    d=bpy.data.lights.new('L','SUN'); d.energy=3.0; d.angle=.1; o=bpy.data.objects.new('L',d); o.rotation_euler=(math.radians(46),0,math.radians(sun)); s.collection.objects.link(o)
    cd=bpy.data.cameras.new('C'); cd.lens=lens; cd.clip_start=.02; c=bpy.data.objects.new('C',cd); c.location=eye; c.rotation_euler=(V(aim)-V(eye)).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(c); s.camera=c
    s.render.engine='CYCLES'; s.cycles.samples=20; s.cycles.use_denoising=True; s.cycles.max_bounces=5; s.cycles.transparent_max_bounces=12; s.render.threads_mode='FIXED'; s.render.threads=2
    s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.25; s.render.resolution_x,s.render.resolution_y=960,600; s.render.image_settings.file_format='PNG'
    s.render.filepath=str(ME/'views'/f'{name}.png'); bpy.ops.render.render(write_still=True)
T=lambda x,y,r=0: M.Translation((x,y,0))@M.Rotation(math.radians(r),4,'Z'); MIX=('ClosetCarton','TableCarton','ChairCarton')
if __name__=='__main__':
  for v in sys.argv[sys.argv.index('--')+1:]:
    s=fresh()
    if v=='front':
        big(T(1.2,1,-38),MIX,True,20); person(T(-3.6,-3.0,0))
        m=rd(ME.parent/'truck/manifest-truck.json'); glb('OP_Truck',T(-5.2,2.2,-38),m['objects'],keep=lambda n:not n.startswith('TruckPallet')); shoot(s,v,(-1.5,-15.5,3.4),(-1.2,0,1.3),42)
    if v=='seite': big(T(0,0,0),MIX,True); person(T(3.2,-1.2,60)); shoot(s,v,(12.0,-4.6,2.6),(0,.1,1.45),42,40)
    if v=='heck': big(T(0,0,0),MIX); person(T(2.2,5.6,-20)); shoot(s,v,(4.6,11.5,2.4),(0,2.2,1.4),42,140)
    if v=='kabine': big(T(0,0,0),(),True); shoot(s,v,(3.8,-8.6,2.3),(0,-3.0,1.6),50)
    if v=='stapler': lift(T(-1.5,0,-35)); lift(T(1.5,.2,150),1.2); person(T(0,-1.2,10)); shoot(s,v,(0,-8.2,2.3),(0,0,1.15),46)
    if v=='gabel': lift(T(0,0,0),.35,None,False); shoot(s,v,(-2.4,-4.4,1.9),(0,-.7,1.0),40)
    if v=='laden':
        m=rd(ME/'manifest-truckbig.json'); big(T(0,0,0),MIX,False,0,(2,)); lift(T(m['lift']['side']+.04+1.9,1.35,-90),1.25,'TableCarton'); person(T(3.4,-1.0,30)); shoot(s,v,(8.4,-7.0,3.3),(.9,.8,1.35),40,35)
    if v=='waren':
        for k,x,y in(('ClosetKit',-1.55,0),('ClosetSanded',-.80,0),('Closet',-.15,0),('ClosetPaint',.42,0),('ClosetCarton',1.0,0),('TableKit',-1.55,.85),('TableSanded',-.80,.85),('Table',-.15,.85),('TablePaint',.42,.85),('TableCarton',1.0,.85),('ChairPaint',1.7,.85),('StoolPaint',1.7,.1)): goods(k,T(x,y))
        shoot(s,v,(.25,-3.4,1.9),(.10,.33,.22),33)

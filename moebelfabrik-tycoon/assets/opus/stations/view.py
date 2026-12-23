"""Views. blender -b --factory-startup -t 2 -P view.py -- [name ...]   Neutral floor, sun, one 1.5 m figure for scale."""
import sys,os; sys.dont_write_bytecode=True; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
W=(-36,-6,0)
def rel(p,o=W): return tuple(a+b for a,b in zip(p,o))
G=(-2.63,2,1.334); g=(-2.63,2,.804)
SH={ # file list, moved groups, camera, target, lens, figure
'bench-spiel':(['Bench','Goods'],[],rel((-1.5,-4.4,2.5)),rel((.45,0,.62)),34,rel((-1.55,.25,0))),
'bench-ware':(['Bench','Goods'],[('Large',G,(-36,-6,1.01)),('Small',g,(-34.31,-6,.85)),('Small',g,(-33.99,-6,.85))],rel((-1.0,-2.7,2.0)),rel((.70,0,.72)),30,None),
'bench-nah':(['Bench','Goods'],[],rel((-1.05,-2.0,1.65)),rel((-.05,-.1,.72)),36,None),
'waren':(['Goods'],[('Large',G,(-2.75,2,.084)),('Small',g,(-2.75,1.45,.084))],(-2.0,-1.75,2.0),(-.30,2.0,.22),30,(-.75,2.9,0)),
'waren-nah':(['Goods'],[('Large',G,(-2.5,2.05,.084)),('Small',g,(-2.45,1.55,.084))],(-3.15,.75,.95),(-2.0,1.95,.05),32,None),
'saege-spiel':(['Saw'],[],(-2.6,-5.0,2.5),(0,0,1.15),36,(1.45,-.6,0)),
'saege-nah':(['Saw'],[],(.75,-2.35,1.85),(-.06,0,1.28),36,None),
'saege-offen':(['Saw'],['open'],(1.9,-3.6,1.9),(0,0,1.35),36,None),
'bestand-ware':([],[],(-2.63-.7,2-1.5,2.3),(-2.63,2,1.05),40,None)}
def shot(name):
    files,mv,cam,tg,lens,fig=SH[name]; bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
    for f in files:
        with bpy.data.libraries.load(str(HERE/f'{f}.blend')) as (a,b): b.objects=a.objects
        for o in b.objects:
            grp=o.name.rsplit('_',1)[0]; m=[x for x in mv if x[0]==grp]
            if f=='Goods' and files!=['Goods'] and not m: continue
            if m:
                for _,a,t in m: c=o.copy(); c.location=V(t)-V(a); s.collection.objects.link(c)
            else:
                s.collection.objects.link(o)
                if 'open' in mv: o.location.z=.6 if grp=='SawDoor' else .09 if grp in('SawHead','SawBlade') else 0
    if not files:
        bpy.ops.import_scene.gltf(filepath=str(UP/'WerkstueckIN01.glb')); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if not o.name.startswith(('Large_','Small_'))]
    def mat(n,c):
        m=bpy.data.materials.new(n); m.use_nodes=True; p=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=.8; return m
    x,y=tg[:2]; me=bpy.data.meshes.new('F'); me.from_pydata([(x-30,y-30,0),(x+30,y-30,0),(x+30,y+30,0),(x-30,y+30,0)],[],[(0,1,2,3)]); me.materials.append(mat('Floor',(.40,.44,.50))); s.collection.objects.link(bpy.data.objects.new('F',me))
    if fig:
        groups.clear(); state['m']=M.Translation(fig); group('Fig')
        for c,d in(((-.14,0,.28),(.26,.27,.56)),((.14,0,.28),(.26,.27,.56)),((0,0,.84),(.56,.28,.56)),((-.42,0,.84),(.26,.27,.56)),((.42,0,.84),(.26,.27,.56)),((0,0,1.30),(.34,.34,.34))): box('Panel',c,d,.03,2)
        bm=groups.pop(('Fig','Panel')); me=bpy.data.meshes.new('Fig'); bm.to_mesh(me); me.materials.append(mat('Fig',(.62,.64,.66))); s.collection.objects.link(bpy.data.objects.new('Fig',me))
    w=s.world=bpy.data.worlds.new('W'); w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.72,.82,1,1); bg.inputs[1].default_value=.62
    d=bpy.data.lights.new('L','SUN'); d.energy=2.9; d.angle=.08; o=bpy.data.objects.new('L',d); o.rotation_euler=(math.radians(48),0,math.radians(-38)); s.collection.objects.link(o)
    cd=bpy.data.cameras.new('C'); cd.lens=lens; c=bpy.data.objects.new('C',cd); c.location=cam; c.rotation_euler=(V(tg)-V(cam)).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(c); s.camera=c
    s.render.engine='CYCLES'; s.cycles.samples=20; s.cycles.use_denoising=True; s.cycles.max_bounces=4; s.render.threads_mode='FIXED'; s.render.threads=2
    s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.2; s.render.resolution_x,s.render.resolution_y=960,600
    s.render.image_settings.file_format='PNG'; s.render.filepath=str(HERE/'views'/f'{name}.png'); bpy.ops.render.render(write_still=True)
for n in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else SH): shot(n)

"""bash run.sh view.py -- [name ...]   Views inside OP_Plot; Blender only, not the game light."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
L1=('TSaw1','TSand1','TAsm1','TPaint1','TPack1'); HALL=('Base','Right','Back','Left','Interior','RightGlass','BackGlass','Lights','Yard')
SH={ # camera, target, lens, level-2 parts, roof, figures
'linie-halle':((-20,3,1.6),(-23.5,8.8,1.25),15,1,1,[(-26,7.1)]),
'linie-stufe1':((-20,3,1.6),(-18.5,8.8,1.25),15,0,1,[(-12.5,7.1)]),
'linie-links':((-36.8,4.2,2.6),(-28.5,10,.9),20,1,1,[(-30.5,7.1)]),
'paletten':((2.2,3.6,2.3),(-5.6,10.4,.8),24,1,0,[(-2.7,9.6)]),
'anschluss':((-10.2,-7.5,2.6),(-16.6,4,1.8),20,1,1,[(-14,-3)]),
'buero':((-11.6,-.4,1.9),(-7.7,2.1,1.15),26,1,1,[]),
'saege':((-12.3,3.4,1.75),(-12.9,8.8,1.25),26,1,1,[]),
'mitte':((-23.2,3.0,1.75),(-23.2,8.8,1.2),20,1,1,[]),
'packen':((-31.3,3.2,1.75),(-31.4,8.8,1.2),24,1,1,[]),
}
def shot(name):
    cam,tg,lens,up,roof,figs=SH[name]; bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
    for f in('Auto','Plot','Goods','Sand','Asm','Paint','Pack'): bpy.ops.import_scene.gltf(filepath=str(UP/f'OP_{f}.glb'))
    G={}
    for o in list(bpy.data.objects):
        g=o.name.split('.')[0].rsplit('_',1)[0]; G.setdefault(g,[]).append(o); h=o.name.split('.')[0].rsplit('_',1)[1]
        if len(h)==6 and o.data.materials: 
            p=next(x for x in o.data.materials[0].node_tree.nodes if x.type=='BSDF_PRINCIPLED'); p.inputs['Base Color'].default_value=lin(h)+[1]
            if 'Lights_F' in o.name: p.inputs['Emission Color'].default_value=(1,.95,.85,1); p.inputs['Emission Strength'].default_value=5
            if h=='749DAC': p.inputs['Alpha'].default_value=.25
    goods=('Large','Table','Carton','Boards','Kit')
    for g,l in G.items():
        for o in l: o.hide_render=not(g in HALL or roof and g in('Roof','Skylights','Front') or g[0]=='T' and g[1].isupper() and (up or not g.startswith(L1)) or g.startswith(('Sand0','Asm0','Paint0','Pack0')))
    org=json.loads((ST/'manifest-goods.json').read_text(encoding='utf8'))['cells']
    def put_(g,x,y,z):
        o0=V(org[g]['origin'])-(V((0,0,.084)) if g=='Large' else V())
        for o in G[g]: c=o.copy(); c.hide_render=False; c.location=o.location+V((x,y,z))-o0; s.collection.objects.link(c)
    for x in(-4,-4.8,-5.6,-6.4,-9,-10.6): put_('Large',x,Y,.9)
    for x,g in((-12.5,'Large'),(-14.75,'Kit'),(-17,'Kit'),(-19.25,'Boards'),(-21.5,'Table'),(-23.75,'Table'),(-26,'Table'),(-28.25,'Table'),(-30.5,'Carton'),(-33,'Carton')): put_(g,x,Y,.9)
    for x in(-31,-27,-20,-11,-6.4): put_('Carton',x,YR,.9)
    for i in range(4): put_('Large',-5.1+.6*(i%2),6.68+.44*(i//2),.302)
    w=s.world=bpy.data.worlds.new('W'); w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.62,.78,1,1); bg.inputs[1].default_value=.9
    d=bpy.data.lights.new('L','SUN'); d.energy=3.0; d.angle=.05; o=bpy.data.objects.new('L',d); o.rotation_euler=(math.radians(48),0,math.radians(38)); s.collection.objects.link(o)
    if roof:
        for x in(-14,-23,-32):
            d=bpy.data.lights.new('A','AREA'); d.energy=420; d.size=6; o=bpy.data.objects.new('A',d); o.location=(x,3.5,4.7); s.collection.objects.link(o); o.visible_camera=False
    m=bpy.data.materials.new('Fig'); m.use_nodes=True
    for f in figs:
        groups.clear(); state['m']=M.Translation((*f,.025)); group('Fig')
        for c,e in(((-.14,0,.28),(.26,.27,.56)),((.14,0,.28),(.26,.27,.56)),((0,0,.84),(.56,.28,.56)),((-.42,0,.84),(.26,.27,.56)),((.42,0,.84),(.26,.27,.56)),((0,0,1.30),(.34,.34,.34))): box('Panel',c,e,.03,2)
        bm=groups.pop(('Fig','Panel')); me=bpy.data.meshes.new('Fig'); bm.to_mesh(me); me.materials.append(m); s.collection.objects.link(bpy.data.objects.new('Fig',me))
    cd=bpy.data.cameras.new('C'); cd.lens=lens; c=bpy.data.objects.new('C',cd); c.location=cam; c.rotation_euler=(V(tg)-V(cam)).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(c); s.camera=c
    s.render.engine='CYCLES'; s.cycles.samples=20; s.cycles.use_denoising=True; s.cycles.max_bounces=5; s.render.threads_mode='FIXED'; s.render.threads=2
    s.view_settings.view_transform='Standard'; s.render.resolution_x,s.render.resolution_y=960,600
    s.render.image_settings.file_format='PNG'; s.render.filepath=str(ME/'views'/f'{name}.png'); bpy.ops.render.render(write_still=True)
a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for n in a or SH: shot(n)

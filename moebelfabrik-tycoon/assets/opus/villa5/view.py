"""bash run.sh view.py -- [name ...]   OP_Villa5 on sloping ground. Blender only, not the game light."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
V5=G0[:5]
SH={ # camera, target, lens, groups, figures, inner
'gesamt':((-22,-31,15),(0,-1,1),32,V5,[(0,-14.4,-.8),(1,-6,0)],0),'spieler':((3.5,-23,.2),(-.5,0,2.6),20,V5,[(-.6,-10,0)],0),'hinten':((22,25,11),(0,0,1.5),30,V5,[],0),
'sockel':((-19,-30,12),(0,-2,0),30,V5[:1],[(0,-14.4,-.8)],0),'haus':((-15,-20,6),(-1,3,2.4),28,V5[:2],[(0,-4,0)],0),'haus-vorn':((0,-10.5,1.6),(0,3,3),17,V5[:2],[(.8,1.4,0)],0),
'innen':((3.2,3.7,2.5),(-4.5,8.2,.9),14,V5[:2],[(-2.4,6.5,.07)],1),'innen2':((-6.9,9.3,2.3),(2.2,5.6,1.0),14,V5[:2],[(-1,5,.07)],1),
'garten':((1.2,-14.5,5.5),(7,-6.5,.6),24,V5,[(4.7,-6.3,.015)],0),'pool':((-1.5,-13.8,4.6),(-8,-6.2,.4),24,V5,[(-6.2,-4.4,.105)],0),'auto':((5.6,-3.2,2.3),(9.2,5.6,.9),26,V5,[(7.0,1.5,0)],0),'auto-heck':((12.3,9.0,2.2),(9.0,5.6,.6),16,['VBase','VCar'],[],0),
'statue':((37.6,-4.6,2.1),(40,0,1.55),34,['Statue'],[(41.7,-.4,0)],0),'tafel':((47.2,-8.6,1.9),(50,0,2.1),28,['Board'],[(51.4,-1.6,0)],0)}
def shot(name):
    cam,tg,lens,show,figs,inner=SH[name]; bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; bpy.ops.import_scene.gltf(filepath=str(UP/'OP_Villa5.glb'))
    for o in list(bpy.data.objects):
        g,h=o.name.split('.')[0].rsplit('_',1)
        if g not in show: bpy.data.objects.remove(o); continue
        q=next(x for x in o.data.materials[0].node_tree.nodes if x.type=='BSDF_PRINCIPLED'); q.inputs['Base Color'].default_value=lin(h)+[1]
        if h=='FCF6DA': q.inputs['Emission Color'].default_value=(1,.95,.85,1); q.inputs['Emission Strength'].default_value=3
        if h in('749DAC','4CC3E0'): q.inputs['Alpha'].default_value=.28 if h=='749DAC' else .8
    w=s.world=bpy.data.worlds.new('W'); w.use_nodes=True; bg=next(x for x in w.node_tree.nodes if x.type=='BACKGROUND'); bg.inputs[0].default_value=(.62,.78,1,1); bg.inputs[1].default_value=.9
    d=bpy.data.lights.new('L','SUN'); d.energy=3.0; d.angle=.05; o=bpy.data.objects.new('L',d); o.rotation_euler=(math.radians(48),0,math.radians(150 if name=='hinten' else -35)); s.collection.objects.link(o)
    if inner:
        for x in(-5,1): d=bpy.data.lights.new('A','AREA'); d.energy=130; d.size=3; o=bpy.data.objects.new('A',d); o.location=(x,6.8,3.1); s.collection.objects.link(o); o.visible_camera=False
    gm=bpy.data.materials.new('Gr'); gm.use_nodes=True; next(x for x in gm.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=lin('8BAC56')+[1]
    e=lambda y:0 if cam[0]>30 else -1.15+max(-13,min(13,y))*.0769         # slope as on the steepest plot
    me=bpy.data.meshes.new('G'); ys=(-200,-13,13,200); me.from_pydata([(x,y,e(y)) for y in ys for x in(-200,200)],[],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(3)]); me.materials.append(gm); s.collection.objects.link(bpy.data.objects.new('G',me))
    for x,y,z in figs:
        groups.clear(); state['m']=M.Translation((x,y,z)); group('Fig')
        for c,e_ in [((-.14,0,.28),(.26,.27,.56)),((.14,0,.28),(.26,.27,.56)),((0,0,.84),(.56,.28,.56)),((0,0,1.30),(.34,.34,.34)),((-.42,0,.84),(.26,.27,.56)),((.42,0,.84),(.26,.27,.56))]: box('Panel',c,e_,.03,2)
        m=bpy.data.materials.new('Fig'); m.use_nodes=True; next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=lin('E88A3C')+[1]
        bm=groups.pop(('Fig','Panel')); me=bpy.data.meshes.new('Fig'); bm.to_mesh(me); me.materials.append(m); s.collection.objects.link(bpy.data.objects.new('Fig',me))
    cd=bpy.data.cameras.new('C'); cd.lens=lens; cd.clip_end=600; c=bpy.data.objects.new('C',cd); s.collection.objects.link(c); s.camera=c; c.location=cam; c.rotation_euler=(V(tg)-V(cam)).to_track_quat('-Z','Y').to_euler()
    s.render.engine='CYCLES'; s.cycles.samples=12; s.cycles.use_denoising=True; s.cycles.max_bounces=5; s.render.threads_mode='FIXED'; s.render.threads=2
    s.view_settings.view_transform='Standard'; s.render.resolution_x,s.render.resolution_y=960,600; s.render.image_settings.file_format='PNG'; s.render.filepath=str(ME/'views'/f'{name}.png'); bpy.ops.render.render(write_still=True)
a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for n in a or SH: shot(n)

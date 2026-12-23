"""bash run.sh view.py -- [name ...]   Same floor, sun and figure as stations/view.py."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
A,B=(-23.85,-6),(-19.80,-6); Z,T=.929,.769
def at_(c,*d): return (c[0]+d[0],c[1]+d[1],d[2])
S0=[('StoolPaint',at_(A,0,0,Z)),('Stool',at_(A,1.245,0,T)),('StoolPaint',at_(A,1.85,0,T)),('Carton',at_(B,0,0,Z)),('Carton',at_(B,1.85,0,T))]
SH={ # stations, goods, tools at work, camera, target, lens, figures
'line-spiel':(1,S0,0,at_(A,1.4,-7.4,2.9),at_(A,2.75,0,.95),34,[at_(A,-1.35,-.5,0),at_(B,0,-.78,0)]),
'line-15m':(1,S0,0,at_(A,-3.5,-14.2,3.2),at_(A,2.9,0,1.0),50,[at_(A,-1.8,-.4,0)]),
'paint-nah':(1,[('Stool',at_(A,0,0,Z))],0,at_(A,.95,-2.7,2.15),at_(A,.12,0,1.0),30,[]),
'paint-werk':(1,[('StoolPaint',at_(A,0,0,Z))],1,at_(A,-1.0,-2.1,1.9),at_(A,.05,-.1,1.05),34,[]),
'pack-nah':(1,[('StoolPaint',at_(B,0,0,Z))],0,at_(B,-.95,-2.8,2.2),at_(B,.15,0,1.0),30,[]),
'pack-werk':(1,[('Carton',at_(B,0,0,Z))],1,at_(B,1.0,-2.0,1.8),at_(B,.15,-.1,1.05),34,[]),
'waren':(0,[(k,(x,2,0)) for k,x in(('Small',-2.3),('Boards',-1.6),('Sanded',-.95),('Kit',-.35),('Stool',.2),('StoolPaint',.7),('Carton',1.25),('Screws',1.8),('Lacquer',2.25),('Wrap',2.65))],0,(-.5,-1.35,1.9),(.15,2,.12),30,[(.1,2.9,0)]),
'waren-nah':(0,[(k,(x,2,0)) for k,x in(('Sanded',-.55),('Screws',0),('Lacquer',.42),('Wrap',.80))],0,(-.15,.75,.95),(.12,2,.07),38,[])}
def shot(name):
    st,ware,work,cam,tg,lens,figs=SH[name]; bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; got={}
    gm=json.loads((ST/'manifest-goods.json').read_text(encoding='utf8'))['cells']|json.loads((ME/'manifest-goods2.json').read_text(encoding='utf8'))['cells']
    gm['Small']['origin'][2]-=.084
    for d,f in((ME,'Paint'),(ME,'Pack'),(ST,'Goods'),(ME,'Goods2')):
        with bpy.data.libraries.load(str(d/f'{f}.blend')) as (a,b): b.objects=a.objects
        for o in b.objects: got.setdefault(o.name.rsplit('_',1)[0],[]).append(o)
    if st:
        for f in('Paint','Pack'):
            off=json.loads((ME/f'manifest-{f.lower()}.json').read_text(encoding='utf8'))['motion'][f+'0Tool']['workOffset']
            for g in('0','0Supply','0Tool'):
                for o in got[f+g]: s.collection.objects.link(o); o.location=off if work and g=='0Tool' else (0,0,0)
    for g,p in ware:
        for o in got[g]: c=o.copy(); c.location=V(p)-V(gm[g]['origin']); s.collection.objects.link(c)
    def mat(n,c):
        m=bpy.data.materials.new(n); m.use_nodes=True; p=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=.8; return m
    x,y=tg[:2]; me=bpy.data.meshes.new('F'); me.from_pydata([(x-40,y-40,0),(x+40,y-40,0),(x+40,y+40,0),(x-40,y+40,0)],[],[(0,1,2,3)]); me.materials.append(mat('Floor',(.40,.44,.50))); s.collection.objects.link(bpy.data.objects.new('F',me))
    for i,f in enumerate(figs):
        groups.clear(); state['m']=M.Translation(f); group('Fig')
        for c,d in(((-.14,0,.28),(.26,.27,.56)),((.14,0,.28),(.26,.27,.56)),((0,0,.84),(.56,.28,.56)),((-.42,0,.84),(.26,.27,.56)),((.42,0,.84),(.26,.27,.56)),((0,0,1.30),(.34,.34,.34))): box('Panel',c,d,.03,2)
        bm=groups.pop(('Fig','Panel')); me=bpy.data.meshes.new('Fig'); bm.to_mesh(me); me.materials.append(mat('Fig',(.62,.64,.66))); s.collection.objects.link(bpy.data.objects.new('Fig',me))
    w=s.world=bpy.data.worlds.new('W'); w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.72,.82,1,1); bg.inputs[1].default_value=.62
    d=bpy.data.lights.new('L','SUN'); d.energy=2.9; d.angle=.08; o=bpy.data.objects.new('L',d); o.rotation_euler=(math.radians(48),0,math.radians(-38)); s.collection.objects.link(o)
    cd=bpy.data.cameras.new('C'); cd.lens=lens; c=bpy.data.objects.new('C',cd); c.location=cam; c.rotation_euler=(V(tg)-V(cam)).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(c); s.camera=c
    s.render.engine='CYCLES'; s.cycles.samples=20; s.cycles.use_denoising=True; s.cycles.max_bounces=4; s.render.threads_mode='FIXED'; s.render.threads=2
    s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.2; s.render.resolution_x,s.render.resolution_y=960,600
    s.render.image_settings.file_format='PNG'; s.render.filepath=str(ME/'views'/f'{name}.png'); bpy.ops.render.render(write_still=True)
for n in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else SH): shot(n)

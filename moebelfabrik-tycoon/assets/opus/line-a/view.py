"""bash run.sh view.py -- [name ...]"""
import sys,os; sys.dont_write_bytecode=True; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
S,A=-31.95,-27.90
G=dict(Boards=(-1.75,2,0),Kit=(-1.0,2,0),Stool=(-.35,2,0),Large=(-2.63,2,1.25))
W=[('Kit',S,0),('Boards',S,1),('Stool',A,0),('Stool',A,1)]
SH={ # stations, goods, camera, target, lens, figures (x)
'sand-nah':(['Sand'],[],(S-.9,-8.5,2.0),(S+.10,-5.95,.95),34,[]),
'asm-nah':(['Asm'],[],(A-.9,-8.5,2.0),(A+.12,-5.95,1.02),34,[]),
'sand-werkzeug':(['Sand'],[],(S+1.35,-7.0,1.55),(S+.50,-6.0,1.0),36,[]),
'asm-werkzeug':(['Asm'],[],(A+1.35,-7.0,1.6),(A+.45,-6.0,1.08),36,[]),
'ware':(['Sand','Asm'],W,(-29.4,-10.6,2.7),(-29.1,-5.9,.75),28,[S+.14,A+.15]),
'linie-spiel':(['Bench','Sand','Asm'],W[:3],(-38.6,-11.6,2.3),(-32.0,-5.9,.72),27,[S+.14]),
'linie-15m':(['Bench','Sand','Asm'],[],(-38.5,-18.5,5.0),(-31.1,-5.9,.7),46,[S+.14])}
def shot(name):
    st,ware,cam,tg,lens,figs=SH[name]; bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
    def lib_(f,names=None):
        with bpy.data.libraries.load(str(f)) as (a,b): b.objects=[n for n in a.objects if not names or n.rsplit('_',1)[0] in names]
        return b.objects
    for n in st: [s.collection.objects.link(o) for o in lib_((ST if n=='Bench' else MY)/f'{n}.blend')]
    if ware:
        gs=lib_(ST/'Goods.blend',{w[0] for w in ware})
        for k,cx,out in ware:
            for o in gs:
                if o.name.rsplit('_',1)[0]==k: c=o.copy(); c.location=V((cx+OUT*out,-6,.769 if out else .929))-V(G[k]); s.collection.objects.link(c)
    def mat(n,c):
        m=bpy.data.materials.new(n); m.use_nodes=True; p=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=.8; return m
    x,y=tg[:2]; me=bpy.data.meshes.new('F'); me.from_pydata([(x-40,y-40,0),(x+40,y-40,0),(x+40,y+40,0),(x-40,y+40,0)],[],[(0,1,2,3)]); me.materials.append(mat('Floor',(.40,.44,.50))); s.collection.objects.link(bpy.data.objects.new('F',me))
    for fx in figs:
        groups.clear(); state['m']=M.Translation((fx,-6.60 if fx<-30 else -6.72,0)); group('Fig')
        for c,d in(((-.14,0,.28),(.26,.27,.56)),((.14,0,.28),(.26,.27,.56)),((0,0,.84),(.56,.28,.56)),((-.42,.14,.98),(.26,.55,.27)),((.42,.14,.98),(.26,.55,.27)),((0,0,1.30),(.34,.34,.34))): box('Panel',c,d,.03,2)
        bm=groups.pop(('Fig','Panel')); me=bpy.data.meshes.new('Fig'); bm.to_mesh(me); me.materials.append(mat('Fig',(.62,.64,.66))); s.collection.objects.link(bpy.data.objects.new('Fig',me))
    w=s.world=bpy.data.worlds.new('W'); w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.72,.82,1,1); bg.inputs[1].default_value=.62
    d=bpy.data.lights.new('L','SUN'); d.energy=2.9; d.angle=.08; o=bpy.data.objects.new('L',d); o.rotation_euler=(math.radians(48),0,math.radians(-38)); s.collection.objects.link(o)
    cd=bpy.data.cameras.new('C'); cd.lens=lens; c=bpy.data.objects.new('C',cd); c.location=cam; c.rotation_euler=(V(tg)-V(cam)).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(c); s.camera=c
    s.render.engine='CYCLES'; s.cycles.samples=20; s.cycles.use_denoising=True; s.cycles.max_bounces=4; s.render.threads_mode='FIXED'; s.render.threads=2
    s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.2; s.render.resolution_x,s.render.resolution_y=960,600
    s.render.image_settings.file_format='PNG'; s.render.filepath=str(MY/'views'/f'{name}.png'); bpy.ops.render.render(write_still=True)
for n in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else SH): shot(n)

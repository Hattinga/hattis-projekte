"""bash run.sh view.py -- [name ...]   Same floor, sun and figure as stations/view.py."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
A,B,C=-27.90,-23.85,-19.80
def p(cx,k,out=0): return (k,(cx+(1.85+(out-2)*.60 if out else 0),-6,.769 if out else .929))
SH={ # stations, goods, stations with tool at work, camera, target, lens, figures
'waren':([],[(k,(x,2,0)) for k,x in(('Boards',-1.65),('Sanded',-1.65+.72),('Stool',-.33),('StoolPaint',.15),('Carton',.65))]+[(k,(x,1.15,0)) for k,x in(('ChairKit',-1.65),('ChairSanded',-.93),('Chair',-.33),('ChairPaint',.15),('ChairCarton',.65))],[],(-.35,-1.55,1.75),(-.48,1.5,.16),31,[(1.35,1.9,0)]),
'kit':([],[(k,(x,2,0)) for k,x in(('Boards',-.70),('ChairKit',0),('ChairSanded',.70))],[],(-.1,.35,1.15),(0,2,.03),34,[]),
'stationen':(['Asm','Paint'],[p(A,'Chair'),p(A,'ChairKit',1),p(A,'ChairSanded',2),p(A,'Chair',3),p(B,'ChairPaint'),p(B,'Chair',1),p(B,'ChairPaint',2),p(B,'StoolPaint',3)],[],(A+1.0,-10.9,2.6),(A+2.15,-5.9,.95),25,[(B+1.6,-6.9,0)]),
'montage':(['Asm'],[p(A,'Chair'),p(A,'Chair',1)],['Asm'],(A-.7,-7.9,1.9),(A+.12,-5.95,1.12),34,[]),
'lackieren':(['Paint'],[p(B,'ChairPaint'),p(B,'ChairPaint',1)],['Paint'],(B-1.0,-8.1,1.9),(B+.05,-6.1,1.12),34,[]),
'packen':(['Pack'],[p(C,'ChairCarton'),p(C,'ChairCarton',1),p(C,'Carton',2)],['Pack'],(C+1.2,-8.6,1.8),(C+.45,-6.0,1.12),30,[])}
def shot(name):
    st,goods,work,cam,tg,lens,figs=SH[name]; bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; got={}; gm=cells()
    def load(f):
        with bpy.data.libraries.load(str(f)) as (a,b): b.objects=a.objects
        return b.objects
    for f in(ST/'Goods.blend',OP/'line-b/Goods2.blend',ME/'Goods3.blend'):
        for o in load(f): got.setdefault(o.name.rsplit('_',1)[0],[]).append(o)
    for f in st:
        d=OP/('line-a' if f in('Asm','Sand') else 'line-b'); mo=json.loads((d/f'manifest-{f.lower()}.json').read_text(encoding='utf8'))['motion'][f+'0Tool']
        for o in load(d/f'{f}.blend'):
            s.collection.objects.link(o)
            if f in work and o.name.startswith(f+'0Tool'): o.location=mo.get('workOffset',[0,.036,0])
    for g,q in goods:
        for o in got[g]: c=o.copy(); c.location=V(q)-V(gm[g]['origin']); s.collection.objects.link(c)
    def mat(n,c):
        m=bpy.data.materials.new(n); m.use_nodes=True; q=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); q.inputs['Base Color'].default_value=(*c,1); q.inputs['Roughness'].default_value=.8; return m
    x,y=tg[:2]; me=bpy.data.meshes.new('F'); me.from_pydata([(x-40,y-40,0),(x+40,y-40,0),(x+40,y+40,0),(x-40,y+40,0)],[],[(0,1,2,3)]); me.materials.append(mat('Floor',(.40,.44,.50))); s.collection.objects.link(bpy.data.objects.new('F',me))
    for f in figs:
        groups.clear(); state['m']=M.Translation(f); group('Fig')
        for c,d in(((-.14,0,.28),(.26,.27,.56)),((.14,0,.28),(.26,.27,.56)),((0,0,.84),(.56,.28,.56)),((-.42,0,.84),(.26,.27,.56)),((.42,0,.84),(.26,.27,.56)),((0,0,1.30),(.34,.34,.34))): box('Panel',c,d,.03,2)
        bm=groups.pop(('Fig','Panel')); me=bpy.data.meshes.new('Fig'); bm.to_mesh(me); me.materials.append(mat('Fig',(.62,.64,.66))); s.collection.objects.link(bpy.data.objects.new('Fig',me))
    w=s.world=bpy.data.worlds.new('W'); w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.72,.82,1,1); bg.inputs[1].default_value=.62
    d=bpy.data.lights.new('L','SUN'); d.energy=2.9; d.angle=.08; o=bpy.data.objects.new('L',d); o.rotation_euler=(math.radians(48),0,math.radians(-38)); s.collection.objects.link(o)
    cd=bpy.data.cameras.new('C'); cd.lens=lens; c=bpy.data.objects.new('C',cd); c.location=cam; c.rotation_euler=(V(tg)-V(cam)).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(c); s.camera=c
    s.render.engine='CYCLES'; s.cycles.samples=20; s.cycles.use_denoising=True; s.cycles.max_bounces=4; s.render.threads_mode='FIXED'; s.render.threads=2
    s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.2; s.render.resolution_x,s.render.resolution_y=960,600
    s.render.image_settings.file_format='PNG'; s.render.filepath=str(ME/'views'/f'{name}.png'); bpy.ops.render.render(write_still=True)
for n in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else SH): shot(n)

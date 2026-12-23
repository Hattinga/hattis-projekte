"""bash run.sh view.py -- [name ...]   OP_Market4 on the yard with halls, storage, goods and people. Blender only, not the game light."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
MAN=json.loads((ME/'manifest.json').read_text(encoding='utf8')); A=MAN['anchors']; ALL=MAN['buildOrder']+['KPath']; N=lambda *g:[k for k in ALL if k not in g]
ROOM=['KBase','KWalls','KRoof','KLights']; Q=[(*q['point'][:2],0) for q in A['Customer']['tillQueue'][:2]]+[(*q['point'][:2],0) for q in A['Customer']['deskQueue'][:2]]
ST=[(*A['Staff'][k]['point'][:2],1) for k in('cashier','desk')]
SH={ # camera, target, lens, groups, extras (y yard, h halls, z storage, g goods), figures, area lights
'hof':((-24,-66,24),(-1,-26,0),30,ALL,'yhzg',[],0),
'strasse':((2,-56,5),(-5,-34,2.4),24,ALL,'yzg',[(-6.6,-38.5,0),(-5.4,-40,0)],0),
'front':((-10.5,-42.8,1.9),(-5.2,-35,2.4),17,ALL,'yg',[(-6.6,-38,0)],0),
'eingang':((23.6,-44.6,3.4),(8,-41.6,.6),22,ALL,'yzg',[(12,-42.95,0),(3,-42.48,0)],0),
'innen':((-5.2,-35.0,2.5),(-7.6,-26,1.1),13,ALL,'yg',ST+Q+[(-7.9,-32.2,0)],1),
'innen-kasse':((-8.0,-31.2,2.3),(0,-31.7,1.2),14,ALL,'yg',ST+Q,1),
'innen-regal':((-1.6,-27.6,2.2),(-9.5,-26.4,1.0),14,ALL,'yg',[(-3,-26,1)],1),
'innen-links':((-12.9,-25.8,2.6),(-6,-33,1.0),14,ALL,'yg',ST+Q,1),
'hinten':((6.5,-15,3.2),(-3,-25,2),22,ALL,'yhg',[(-1,-22.6,1)],0),
'terminal':((-10.6,1.1,1.75),(-7.6,.3,1.05),24,['KOrder'],'yo',[(-9.0,1.0,0)],1),
'leer':((4,-52,9),(-6,-30,1.5),30,['KBase'],'y',[],0),'rohbau':((4,-52,9),(-6,-30,1.5),30,['KBase','KWalls','KPath'],'y',[],0),
'leerer-raum':((-5.4,-35.0,2.5),(-6.6,-26,1.4),13,ROOM,'y',[],1)}
def shot(name):
    cam,tg,lens,show,ex,figs,inner=SH[name]; bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; R=lambda n:n.split('.')[0].rsplit('_',1)[0]
    def load(f,keep=lambda g:True,X=M.Identity(4)):
        a=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(UP/f'OP_{f}.glb')); L=[]
        for o in set(bpy.data.objects)-a:
            if not keep(R(o.name)): bpy.data.objects.remove(o); continue
            o.matrix_world=X@o.matrix_world; L.append(o)
        return L
    T=lambda x,y,z=0,t=0: M.Translation((x,y,z))@M.Rotation(t,4,'Z'); load('Market4',lambda g:g in show)
    load('Plot',lambda g:g not in('Button','Slat','Interior') if 'h' in ex else g in('Yard','Fence','Lines','Posts','Plants')); load('PlotBase',lambda g:g[:4]!='Site' and g[:6]!='Survey')
    if 'o' in ex: load('Plot',lambda g:g in('Base','Left','Right','Back','Interior')); load('Auto',lambda g:g=='TOffice0'); load('Hall2',lambda g:g=='TOffice1')
    if 'h' in ex or 'z' in ex: load('Hall3',lambda g:g[0]=='Z' or 'h' in ex and g[0]=='H')
    if 'h' in ex:
        load('Hall2',lambda g:g[:2]=='H2' and 'Jack' not in g); load('Hall2',lambda g:g in('H2Base','H2Left','H2Back','H2Roof','H2Gate'),T(DX,0)); load('Van',lambda g:True,T(-24.5,-37.9,.022)); load('Pickup',lambda g:True,T(-30.5,-37.9,.022))
    if 'g' in ex:       # goods: cartons in the shelf, patterns in double size
        def org(l): P=[o.matrix_world@v.co for o in l for v in o.data.vertices]; return V(((min(p.x for p in P)+max(p.x for p in P))/2,(min(p.y for p in P)+max(p.y for p in P))/2,min(p.z for p in P)))
        G={}
        for f,gs in(('Goods5',('ClosetCarton','ClosetPaint','Closet')),('Goods6',('SofaCarton','VitrineCarton','SofaPaint','VitrinePaint'))):
            for o in load(f,lambda g:g in gs): G.setdefault(R(o.name),[]).append(o)
        def put_(k,x,y,z,t=0,e=1):
            c=org(G[k])
            for o in G[k]: n=o.copy(); n.matrix_world=T(x,y,z,t)@M.Scale(e,4)@M.Translation(-c)@o.matrix_world; s.collection.objects.link(n)
        ck=[k for k in('SofaCarton','VitrineCarton','ClosetCarton') if k in G]; pk=[k for k in('SofaPaint','ClosetPaint','VitrinePaint') if k in G]; print('# Waren',list(G))
        if 'KShelf' in show:
            for i,q in enumerate(A['KShelf']['slots']):
                for j,w in enumerate(q['packs']):
                    if (i*2+j)%7!=5: put_(ck[(i//2)%len(ck)],*w)
        for i in range(1,9):
            if f'KShow{i}' in show: put_(pk[(i-1+(i>4))%len(pk)],*A[f'KShow{i}']['top'],math.pi/2,2)
        for l in G.values():
            for o in l: o.hide_render=True
    for o in bpy.data.objects:
        n=o.name.split('.')[0]; h=n.rsplit('_',1)[-1]
        if len(h)==6 and o.type=='MESH' and o.data.materials:
            try: c=lin(h)+[1]
            except ValueError: continue
            q=next(x for x in o.data.materials[0].node_tree.nodes if x.type=='BSDF_PRINCIPLED'); q.inputs['Base Color'].default_value=c
            if h=='FCF6DA': q.inputs['Emission Color'].default_value=(1,.95,.85,1); q.inputs['Emission Strength'].default_value=3
            if h=='749DAC': q.inputs['Alpha'].default_value=.25
    w=s.world=bpy.data.worlds.new('W'); w.use_nodes=True; bg=next(x for x in w.node_tree.nodes if x.type=='BACKGROUND'); bg.inputs[0].default_value=(.62,.78,1,1); bg.inputs[1].default_value=.9
    d=bpy.data.lights.new('L','SUN'); d.energy=3.0; d.angle=.05; o=bpy.data.objects.new('L',d); o.rotation_euler=(math.radians(48),0,math.radians(38 if name!='hinten' else 130)); s.collection.objects.link(o)
    if inner:
        for x,y in((-10,-30),(-2,-30)) if name!='terminal' else ((-12,0),):
            d=bpy.data.lights.new('A','AREA'); d.energy=260; d.size=5; o=bpy.data.objects.new('A',d); o.location=(x,y,4.3); s.collection.objects.link(o); o.visible_camera=False
    gm=bpy.data.materials.new('Gr'); gm.use_nodes=True; next(x for x in gm.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=lin('8BAC56')+[1]
    z=-.06; me=bpy.data.meshes.new('G'); me.from_pydata([(-300,-300,z),(300,-300,z),(300,300,z),(-300,300,z)],[],[(0,1,2,3)]); me.materials.append(gm); s.collection.objects.link(bpy.data.objects.new('G',me))
    for x,y,k in figs:
        groups.clear(); state['m']=M.Translation((x,y,.045)); group('Fig')
        for c,e in [((-.14,0,.28),(.26,.27,.56)),((.14,0,.28),(.26,.27,.56)),((0,0,.84),(.56,.28,.56)),((0,0,1.30),(.34,.34,.34)),((-.42,0,.84),(.26,.27,.56)),((.42,0,.84),(.26,.27,.56))]: box('Panel',c,e,.03,2)
        m=bpy.data.materials.new('Fig'); m.use_nodes=True; next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=lin(('F4F1E4','F3B62F')[k])+[1]
        bm=groups.pop(('Fig','Panel')); me=bpy.data.meshes.new('Fig'); bm.to_mesh(me); me.materials.append(m); s.collection.objects.link(bpy.data.objects.new('Fig',me))
    cd=bpy.data.cameras.new('C'); cd.lens=lens; cd.clip_end=600; c=bpy.data.objects.new('C',cd); s.collection.objects.link(c); s.camera=c; c.location=cam; c.rotation_euler=(V(tg)-V(cam)).to_track_quat('-Z','Y').to_euler()
    s.render.engine='CYCLES'; s.cycles.samples=8 if inner else 16; s.cycles.use_denoising=True; s.cycles.max_bounces=4; s.render.threads_mode='FIXED'; s.render.threads=2
    s.view_settings.view_transform='Standard'; s.render.resolution_x,s.render.resolution_y=960,600; s.render.image_settings.file_format='PNG'; s.render.filepath=str(ME/'views'/f'{name}.png'); bpy.ops.render.render(write_still=True)
a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for n in a or SH: shot(n)

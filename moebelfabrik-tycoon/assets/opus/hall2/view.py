"""bash run.sh view.py -- [name ...]   OP_Hall2 with OP_Plot and the shifted line of OP_Auto. Blender only, not the game light."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
HALL=['H2Base','H2Left','H2Right','H2Front','H2Back','H2Roof','H2Gate','H2Lights']; GEAR=['H2Shelf','H2Rack']; LINE=['TSaw','TSand','TAsm','TPaint','TPack','TIn','TPallet']
OLD=['Base','Left','LeftGlass','Right','RightGlass','Back','BackGlass','Front','FrontGlass','Roof','Skylights','Trim','Fans','Interior','Gate','Safety','Yard','Fence','Lines','Plants','Posts','Lights']
SH={ # camera, target, lens, hall-2 groups, line, plot, figures, area lights
'hof':((26,-10,7),(12,28,2),24,HALL+GEAR,1,1,[(9,15),(30,14)],0),
'tor':((14.5,8.5,1.7),(13,21,3),20,HALL+GEAR,1,1,[(9.8,16)],0),
'hoch':((52,4,19),(18,28,1.5),26,HALL+GEAR,1,1,[(39,20)],0),
'innen':((12.5,20.6,1.8),(26,32,1.5),16,HALL+GEAR,1,1,[(18,27)],1),
'innen-links':((33.5,22,2.6),(10,30,1.5),17,HALL+GEAR,1,1,[(12,26.5)],1),
'regal':((41.5,20.6,1.7),(37.0,24.0,1.4),22,HALL+GEAR,1,1,[(39.6,22.6)],0),
'aussen':((43,27.5,2.6),(36,33,1.5),18,HALL+GEAR,1,1,[(39.2,28.2)],0),
'lager':((9.6,22.8,1.7),(4.8,25,1.1),24,HALL+GEAR,1,1,[],1),
'wagen':((1.7,-1.9,1.5),(.25,.05,.45),30,['H2Jack0','H2Jack1'],0,0,[],0),
'wagen-hinten':((-3.3,-.6,1.5),(0,.45,.65),30,['H2Jack0','H2Jack1'],0,0,['g'],0),
'buero':((-11.9,.2,1.9),(-7.5,2.4,1.35),24,['TOffice1'],0,1,[],1),
}
for i,g in enumerate(HALL): SH['einzeln-'+g]=((40,-2,13) if g not in('H2Roof','H2Lights','H2Left') else (42,2,9),(20,28,2.5),30,['H2Base',g] if g!='H2Base' else [g],0,2,[],0)
def shot(name):
    cam,tg,lens,show,line,plot,figs,inner=SH[name]; bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; R=lambda n:n.split('.')[0].rsplit('_',1)[0]
    def load(f,keep,off=(0,0,0)):
        a=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(UP/f'OP_{f}.glb')); L=[]
        for o in set(bpy.data.objects)-a:
            if not keep(R(o.name)): bpy.data.objects.remove(o); continue
            o.location+=V(off); L.append(o)
        return L
    H=load('Hall2',lambda g:g in show)
    for o in H:
        if o.name.startswith('H2Jack1'): o.location.x+=.55
        if o.name.startswith('H2Jack0'): o.location.x-=.45
    if name.startswith(('innen','lager')):
        for o in load('Hall2',lambda g:g=='H2Jack0',(7.5,28,.025)): pass
    if line: load('Auto',lambda g:g.startswith(tuple(LINE)) and not(name=='x'),(*SHIFT,0))
    if plot: load('Plot',lambda g:g in(OLD if plot==1 else ['Yard']))
    if name=='buero': load('Auto',lambda g:g=='TOffice0')
    if name in('regal','lager','innen','hoch','aussen'):
        m=json.loads((ME/'manifest.json').read_text(encoding='utf8'))['anchors']; large=load('Goods',lambda g:g=='Large',(2.63,-2,-1.334)); pal=load('Goods4',lambda g:g=='Pallet',(-1.75,-2,0))
        def put_(l,x,y,z,t=0):
            for o in l: c=o.copy(); c.matrix_world=M.Translation((x,y,z))@M.Rotation(t,4,'Z')@M.Translation(o.location); s.collection.objects.link(c)
        for x,y,z in m['H2Rack']['pallets'][:2 if name=='regal' else 3]:
            put_(pal,x,y,z); [put_(large,x+.60*(i%2-.5),y+.39*(i//2%2-.5),z+.146+.084+.168*(i//4)) for i in range(24)]
        for x,y,z in m['H2Shelf']['slots'][:11]: put_(large,x,y,z+.083,math.pi/2)
        for o in large+pal: o.hide_render=True
    for o in bpy.data.objects:
        n=o.name.split('.')[0]; h=n.rsplit('_',1)[-1]
        if len(h)==6 and o.type=='MESH' and o.data.materials:
            q=next(x for x in o.data.materials[0].node_tree.nodes if x.type=='BSDF_PRINCIPLED'); 
            try: q.inputs['Base Color'].default_value=lin(h)+[1]
            except ValueError: continue
            if h=='FCF6DA': q.inputs['Emission Color'].default_value=(1,.95,.85,1); q.inputs['Emission Strength'].default_value=3
            if h=='749DAC': q.inputs['Alpha'].default_value=.3
    w=s.world=bpy.data.worlds.new('W'); w.use_nodes=True; bg=next(x for x in w.node_tree.nodes if x.type=='BACKGROUND'); bg.inputs[0].default_value=(.62,.78,1,1); bg.inputs[1].default_value=.9
    d=bpy.data.lights.new('L','SUN'); d.energy=3.0; d.angle=.05; o=bpy.data.objects.new('L',d); o.rotation_euler=(math.radians(48),0,math.radians(38)); s.collection.objects.link(o)
    if inner:
        for x,y in(((-14,3),) if name=='buero' else ((10,26),(20,26),(30,26))):
            d=bpy.data.lights.new('A','AREA'); d.energy=420; d.size=6; o=bpy.data.objects.new('A',d); o.location=(x,y,4.6); s.collection.objects.link(o); o.visible_camera=False
    m=bpy.data.materials.new('Fig'); m.use_nodes=True; g=bpy.data.materials.new('Gr'); g.use_nodes=True; next(x for x in g.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=lin('8BAC56' if plot else 'CBCCC5')+[1]
    me=bpy.data.meshes.new('G'); me.from_pydata([(-300,-300,-.06 if plot else 0),(300,-300,-.06 if plot else 0),(300,300,-.06 if plot else 0),(-300,300,-.06 if plot else 0)],[],[(0,1,2,3)]); me.materials.append(g); s.collection.objects.link(bpy.data.objects.new('G',me))
    if figs==['g']:
        a=json.loads((ME/'manifest.json').read_text(encoding='utf8'))['anchors']; figs=[(-.45,*a['H2Jack0']['driver'][1:],a['H2Jack0']['grips']),(.55,*a['H2Jack1']['driver'][1:],a['H2Jack1']['grips'])]
    for f in figs:
        z=f[2] if len(f)>2 else .025; groups.clear(); state['m']=M.Translation((f[0],f[1],z)); group('Fig')
        for c,e in [((-.14,0,.28),(.26,.27,.56)),((.14,0,.28),(.26,.27,.56)),((0,0,.84),(.56,.28,.56)),((0,0,1.30),(.34,.34,.34))]+([((-.42,0,.84),(.26,.27,.56)),((.42,0,.84),(.26,.27,.56))] if len(f)<3 else []): box('Panel',c,e,.03,2)
        if len(f)>3:
            for (x,y,h),sd in zip(f[3],(-1,1)): kit.cyl('Panel',(sd*.40,0,1.02),(x,y-f[1],h-z),.10,8)
        bm=groups.pop(('Fig','Panel')); me=bpy.data.meshes.new('Fig'); bm.to_mesh(me); me.materials.append(m); s.collection.objects.link(bpy.data.objects.new('Fig',me))
    cd=bpy.data.cameras.new('C'); cd.lens=lens; cd.clip_end=600; c=bpy.data.objects.new('C',cd); c.location=cam; c.rotation_euler=(V(tg)-V(cam)).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(c); s.camera=c
    s.render.engine='CYCLES'; s.cycles.samples=20; s.cycles.use_denoising=True; s.cycles.max_bounces=5; s.render.threads_mode='FIXED'; s.render.threads=2
    s.view_settings.view_transform='Standard'; k=.5 if name.startswith('einzeln') else 1; s.render.resolution_x,s.render.resolution_y=int(960*k),int(600*k)
    s.render.image_settings.file_format='PNG'; s.render.filepath=str((ME/'views' if k==1 else OUT)/f'{name}.png'); bpy.ops.render.render(write_still=True)
OUT=Path(os.environ.get('H2TMP',ME/'views'))
a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if a==['einzeln']:
    a=[n for n in SH if n.startswith('einzeln')]; [shot(n) for n in a]; W=np.zeros((600,1920,4),'f')
    for i,n in enumerate(a): im=bpy.data.images.load(str(OUT/f'{n}.png')); W[300*(1-i//4):300*(2-i//4),480*(i%4):480*(i%4+1)]=np.array(im.pixels[:],'f').reshape(300,480,4)
    im=bpy.data.images.new('S',1920,600); im.pixels=W.ravel(); im.filepath_raw=str(ME/'views'/'einzeln.png'); im.file_format='PNG'; im.save()
else: [shot(n) for n in a or [n for n in SH if not n.startswith('einzeln')]]

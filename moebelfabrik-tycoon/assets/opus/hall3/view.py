"""bash run.sh view.py -- [name ...]   OP_Hall3 with the yard, both moved lines, trucks and forklift. Blender only, not the game light."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
MAN=json.loads((ME/'manifest.json').read_text(encoding='utf8')); A=MAN['anchors']; ALL=list(MAN['groups'])
HALL=[g for g in ALL if g[0]=='H']; PAL=[g for g in ALL if g[0]=='R']; ST=[g for g in ALL if g[0]=='Z']; REUSE=MAN['hall2Reuse']
OLD=['Base','Left','LeftGlass','Right','RightGlass','Back','BackGlass','Front','FrontGlass','Roof','Skylights','Trim','Fans','Gate','Safety','Yard','Fence','Lines','Plants','Posts']
SH={ # camera, target, lens, groups, extras (h hall 2 parts for hall 3, l lines, 1 hall 1, y yard, 2 hall 2, t trucks, p pallets, f forklift), figures, area lights
'hof':((30,-62,40),(4,-2,0),26,ALL,'hl1y2tp',[],0),
'halle3':((-13,3,9),(-26,24,2.5),20,HALL+PAL,'hly',[(-31,17.2),(-26,16)],0),
'tor3':((-26.5,13.2,2.0),(-31,20,3.4),20,HALL,'hly',[(-29.3,17)],0),
'halle3-rechts':((9,14,8),(-9,30,1.5),22,HALL+PAL,'hlyp',[(-1.5,30.5)],0),
'palettierer':((1.6,35.6,2.9),(-5.8,32.9,2.2),19,HALL+PAL,'hlyp',[(-2.2,32.2)],0),
'hochband':((-1.0,24.2,4.2),(-6.4,31,2.1),19,HALL+PAL,'hlyp',[],0),
'innen3':((-35.5,20.8,2.2),(-14,31,1.3),16,HALL+PAL,'hly',[(-32,20.6)],3),
'innen3-rechts':((-15,29.3,2.3),(-7,27,1.6),15,HALL+PAL,'hly',[],3),
'zufahrt':((24,-50,4.2),(24,-27,1.8),20,ST,'y',[(24,-38)],0),
'docks':((24.6,-41.5,5.5),(23,-27,1.6),17,ST,'ytf',[(25.5,-31)],0),
'dock1':((23.2,-34.5,2.2),(18,-27,2.4),18,ST,'yp',[(18.6,-29)],0),
'lager-innen':((35.6,-25.6,2.6),(20,-19,1.6),15,ST,'ypf',[(28,-21)],2),
'lager-hinten':((4,-5,5),(18,-16,1.8),20,ST,'yp',[(13.4,-11)],0),
'regal':((20.2,-21.5,1.9),(24.4,-15,1.6),18,ST,'yp',[(21.6,-17.6)],2)}
for i,g in enumerate(ALL): SH['einzeln-'+g]=(None,None,40,[g],'',[],0)
def shot(name):
    cam,tg,lens,show,ex,figs,inner=SH[name]; bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; R=lambda n:n.split('.')[0].rsplit('_',1)[0]
    def load(f,keep=lambda g:True,X=M.Identity(4)):
        a=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(UP/f'OP_{f}.glb')); L=[]
        for o in set(bpy.data.objects)-a:
            if not keep(R(o.name)): bpy.data.objects.remove(o); continue
            o.matrix_world=X@o.matrix_world; L.append(o)
        return L
    T=lambda x,y,z=0,t=0: M.Translation((x,y,z))@M.Rotation(t,4,'Z'); H=load('Hall3',lambda g:g in show)
    if 'h' in ex: load('Hall2',lambda g:g in REUSE,T(DX,0))
    if '2' in ex: load('Hall2',lambda g:g[:2]=='H2' and 'Jack' not in g)
    if 'l' in ex:
        for q in LINES.values(): load('Auto',lambda g:g not in('TLink0','TOffice0'),T(*q))
    if 'y' in ex: load('Plot',lambda g:g in (OLD if '1' in ex else ['Yard','Fence','Lines','Plants','Posts']))
    if 't' in ex: load('TruckBig',lambda g:True,T(*DOCK[1],.022,-math.pi/2))
    if 'f' in ex: load('Lift',lambda g:True,T(17.5+.5,-34.2+2.07,.022,0) if name=='docks' else T(27.2,-19.6,.04,math.pi/2))
    if 'p' in ex:
        large=load('Goods',lambda g:g=='Large',T(2.63,-2,-1.334)); pal=load('Goods4',lambda g:g=='Pallet',T(-1.75,-2)); 
        def put_(l,x,y,z,t=0):
            for o in l: c=o.copy(); c.matrix_world=T(x,y,z,t)@o.matrix_world; s.collection.objects.link(c)
        def full(x,y,z,t=0,n=24):
            put_(pal,x,y,z,t); [put_(large,*(M.Translation((x,y,0))@M.Rotation(t,4,'Z')@V((.60*(i%2-.5),.39*(i//2%2-.5),z+.146+.084+.168*(i//4)))),t) for i in range(n)]
        for i,q in enumerate(A['ZRack']['pallets']):
            if i not in(4,7,11): full(*q['point'],math.pi/2,(24,12,20)[i%3])
        full(*A['R3Pal']['pallet'],0,10); [put_(large,*q) for q in((-6.39,28.3,2.83),(-6.39,30.2,2.83),(-6.39,34.2,1.0))]
        for o in large+pal: o.hide_render=True
    for o in bpy.data.objects:
        n=o.name.split('.')[0]; h=n.rsplit('_',1)[-1]
        if len(h)==6 and o.type=='MESH' and o.data.materials:
            try: c=lin(h)+[1]
            except ValueError: continue
            q=next(x for x in o.data.materials[0].node_tree.nodes if x.type=='BSDF_PRINCIPLED'); q.inputs['Base Color'].default_value=c
            if h=='FCF6DA': q.inputs['Emission Color'].default_value=(1,.95,.85,1); q.inputs['Emission Strength'].default_value=3
            if h=='749DAC': q.inputs['Alpha'].default_value=.3
    w=s.world=bpy.data.worlds.new('W'); w.use_nodes=True; bg=next(x for x in w.node_tree.nodes if x.type=='BACKGROUND'); bg.inputs[0].default_value=(.62,.78,1,1); bg.inputs[1].default_value=.9
    d=bpy.data.lights.new('L','SUN'); d.energy=3.0; d.angle=.05; o=bpy.data.objects.new('L',d); o.rotation_euler=(math.radians(48),0,math.radians(38 if name not in('halle3-rechts','palettierer','hochband') else 70)); s.collection.objects.link(o)
    if inner:
        for x,y in(((-33,26),(-23,26),(-13,26)) if inner==3 else ((16,-20.5),(24,-20.5),(32,-20.5))):
            d=bpy.data.lights.new('A','AREA'); d.energy=420; d.size=5; o=bpy.data.objects.new('A',d); o.location=(x,y,4.3); s.collection.objects.link(o); o.visible_camera=False
    m=bpy.data.materials.new('Fig'); m.use_nodes=True; g=bpy.data.materials.new('Gr'); g.use_nodes=True; next(x for x in g.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=lin('8BAC56' if ex else 'CBCCC5')+[1]
    z=-.06; me=bpy.data.meshes.new('G'); me.from_pydata([(-300,-300,z),(300,-300,z),(300,300,z),(-300,300,z)],[],[(0,1,2,3)]); me.materials.append(g)
    if ex or cam: s.collection.objects.link(bpy.data.objects.new('G',me))
    for x,y in figs:
        groups.clear(); state['m']=M.Translation((x,y,.03)); group('Fig')
        for c,e in [((-.14,0,.28),(.26,.27,.56)),((.14,0,.28),(.26,.27,.56)),((0,0,.84),(.56,.28,.56)),((0,0,1.30),(.34,.34,.34)),((-.42,0,.84),(.26,.27,.56)),((.42,0,.84),(.26,.27,.56))]: box('Panel',c,e,.03,2)
        bm=groups.pop(('Fig','Panel')); me=bpy.data.meshes.new('Fig'); bm.to_mesh(me); me.materials.append(m); s.collection.objects.link(bpy.data.objects.new('Fig',me))
    cd=bpy.data.cameras.new('C'); cd.lens=lens; cd.clip_end=600; c=bpy.data.objects.new('C',cd); s.collection.objects.link(c); s.camera=c
    if cam is None:
        P_=[o.matrix_world@v.co for o in H for v in o.data.vertices]; lo=V([min(v[i] for v in P_) for i in range(3)]); hi=V([max(v[i] for v in P_) for i in range(3)]); tg=(lo+hi)/2; k=(hi-lo).length
        d=V((.9,-.55,.5)) if name.endswith(('Right','R3Pal','R3Link','Beam','Grip')) else V((-.45,-.9,.55)); cam=tg+d.normalized()*k*1.45
    c.location=cam; c.rotation_euler=(V(tg)-V(cam)).to_track_quat('-Z','Y').to_euler()
    s.render.engine='CYCLES'; s.cycles.samples=16; s.cycles.use_denoising=True; s.cycles.max_bounces=5; s.render.threads_mode='FIXED'; s.render.threads=2
    s.view_settings.view_transform='Standard'; k=1/2 if name.startswith('einzeln') else 1; s.render.resolution_x,s.render.resolution_y=int(960*k),int(600*k)
    s.render.image_settings.file_format='PNG'; s.render.filepath=str((ME/'views' if k==1 else OUT)/f'{name}.png'); bpy.ops.render.render(write_still=True)
OUT=Path(os.environ.get('H3TMP',ME/'views'))
a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if a==['einzeln']:
    a=[n for n in SH if n.startswith('einzeln') and 'Lamp' not in n]; [shot(n) for n in a]; W=np.zeros((1200,1920,4),'f')
    for i,n in enumerate(a): im=bpy.data.images.load(str(OUT/f'{n}.png')); W[300*(3-i//4):300*(4-i//4),480*(i%4):480*(i%4+1)]=np.array(im.pixels[:],'f').reshape(300,480,4)
    im=bpy.data.images.new('S',1920,1200); im.pixels=W.ravel(); im.filepath_raw=str(ME/'views'/'einzeln.png'); im.file_format='PNG'; im.save(); print('# einzeln',a)
else: [shot(n) for n in a or [n for n in SH if not n.startswith('einzeln')]]

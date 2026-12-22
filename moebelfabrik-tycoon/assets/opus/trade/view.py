"""Views with the real terrain around the lots. blender -b --factory-startup -t 2 -P view.py -- [w] [samples] [names]"""
import bpy, sys
from pathlib import Path
from math import *
from mathutils import Matrix, Vector as V
root=Path(__file__).parent; W,N,*names=sys.argv[sys.argv.index('--')+1:]; W,N=int(W),int(N)
VIEWS={ # kind, eye, target, lens in u/y/z
 'Market-Hof':((1,-43,3.2),(6,0,3.4),20),'Market-Fassade':((13.5,-9.5,2.3),(6,9,3.6),17),'Market-Eingang':((21,-13,1.9),(26,4,3.6),19),'Market-Innen':((25.6,4.6,1.7),(23.2,20,2.0),17),'Market-Gang':((17.3,12.2,1.6),(17.6,28,1.9),18),
 'Market-Lager':((-29,-22,2.4),(-42,-5,1.3),22),'Market-Oben':((38,-75,52),(-2,-8,0),30),'Market-Regal':((22.6,12.8,1.6),(19.6,22,1.9),18),'Market-Shop':((33,-24,5),(30,4,3),19),
 'Dealer-Hof':((1,-43,3.2),(6,0,4),20),'Dealer-Fassade':((13.5,-9.5,2.3),(6,9,3.6),17),'Dealer-Eingang':((21,-11,1.9),(26,4,4),18),'Dealer-Innen':((25.5,4.8,1.7),(26.5,20,1.9),17),'Dealer-Bett':((28.8,13.2,1.7),(36,20,1.0),19),'Dealer-Regal':((22,21.6,1.7),(14,27,1.0),19),
 'Dealer-Theke':((25,20.2,1.7),(24.4,30,2.1),19),'Dealer-Oben':((52,-70,46),(4,-6,0),30),'Dealer-Shop':((36,-26,5),(33,2,4),19),'Dealer-Sofa':((28.6,7,1.7),(36,11,1.0),19)}
LOT=dict(Market=(-335,-55,90,2,3),Dealer=(308,156,0,7,5))
if not names: names=[n for n in VIEWS]
for kind in('Market','Dealer'):
    todo=[n for n in names if n.startswith(kind)]
    if not todo: continue
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; s=1 if kind=='Market' else -1
    with bpy.data.libraries.load(str(root/f'OP_{kind}.blend')) as (a,b): b.objects=a.objects
    for o in b.objects: sc.collection.objects.link(o)
    X,Y,A,i,j=LOT[kind]; cells={f'{p:02}_{q:02}' for p in range(i-1,i+2) for q in range(j-1,j+2)}
    M=(Matrix.Translation((X,Y,Y*.028))@Matrix.Rotation(radians(A),4,'Z')).inverted()
    with bpy.data.libraries.load(str(root.parents[1]/'wm01/Werkstueck.blend')) as (a,b):
        b.objects=[n for n in a.objects if (n.split('_')[0] in('Ground','Street','Flora','Understory') and '_'.join(n.split('_')[1:3]) in cells) or n.startswith('Village') or n.startswith('Skyline')]
    for o in b.objects:
        o.matrix_world=M@Matrix.Translation(o.location)
        if o.matrix_world.translation.length<260 or o.name.startswith('Skyline'): sc.collection.objects.link(o)
    w=sc.world=bpy.data.worlds.new('W'); w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.62,.79,1,1); bg.inputs[1].default_value=.8
    d=bpy.data.lights.new('S','SUN'); d.energy=3; d.angle=.05; d.color=(1,.92,.8); o=bpy.data.objects.new('S',d); o.rotation_euler=(radians(42),0,radians(-32)); sc.collection.objects.link(o)
    for y in(8,16,24,32):
        d=bpy.data.lights.new('I','AREA'); d.energy=520 if kind=='Market' else 900; d.size=18; d.size_y=5; d.shape='RECTANGLE'; d.color=(1,.95,.87); o=bpy.data.objects.new('I',d); o.location=(25*s,y,5.4 if kind=='Market' else 7.2); sc.collection.objects.link(o)
    r=sc.render; r.engine='CYCLES'; sc.cycles.samples=N; sc.cycles.use_denoising=True; sc.cycles.max_bounces=5; sc.cycles.transparent_max_bounces=12; r.threads_mode='FIXED'; r.threads=2; r.use_persistent_data=True
    sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; r.resolution_x,r.resolution_y=W,int(W*.625); r.resolution_percentage=100
    cd=bpy.data.cameras.new('C'); cd.clip_end=3000; c=bpy.data.objects.new('C',cd); sc.collection.objects.link(c); sc.camera=c
    for n in todo:
        e,t,l=VIEWS[n]; e,t=V((e[0]*s,e[1],e[2])),V((t[0]*s,t[1],t[2])); cd.lens=l; c.location=e; c.rotation_euler=(t-e).to_track_quat('-Z','Y').to_euler(); r.filepath=str(root/'views'/f'{n}.png'); bpy.ops.render.render(write_still=True)

"""Pictures with placeholder halls. bash run.sh views.py -- Name ... (all without a name)"""
import sys; from pathlib import Path
sys.dont_write_bytecode=True; sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
from net import *
from mathutils import Vector as V
bpy.ops.wm.open_mainfile(filepath=str(here/'Yard.blend')); sc=bpy.context.scene
bpy.data.collections['F8_Props'].hide_render=True
tmp=bpy.data.collections.new('Tmp'); sc.collection.children.link(tmp); mats={}
def lin(h): return [((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in(0,2,4)]+[1]
def mat(h):
    if h not in mats: m=mats[h]=bpy.data.materials.new('T'+h); m.use_nodes=True; p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); p.inputs['Base Color'].default_value=lin(h); p.inputs['Roughness'].default_value=.85
    return mats[h]
def bx(c,x0,x1,y0,y1,z0,z1,grp='x'):
    me=bpy.data.meshes.new('b'); me.from_pydata([(x,y,z) for z in(z0,z1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))],[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]); me.materials.append(mat(c)); o=bpy.data.objects.new('b',me); tmp.objects.link(o); o['g']=grp
bx('8BAC56',-400,400,-400,400,-.4,-.02); bx('505961',20,28,-88,-55.01,-.05,.02); bx('505961',-300,300,-95,-88,-.05,.02)
DOOR=dict(H1=(-12,-11),H2=(12,28),H3=(-31,28),H4=(12,-3),Z=(14,-14),K=(-6,-36))
for k,(a,b,c,d) in PADS.items():
    h=5.2 if k in'ZK' else 6; bx('EBECE4',a+.05,b-.05,c+.05,d-.05,.1,h,k); bx('263745',a-.1,b+.1,c-.1,d+.1,h,h+.35,k); bx('185ACE',a,b,c,d,h-.9,h-.5,k); bx('263745',a,b,c,d,0,.4,k)
    x,y=DOOR[k]; s=1 if k=='Z' else -1; w=1.45 if k=='K' else 2.5; bx('819298',x-w,x+w,y-.03,y+.03,0,2.6 if k=='K' else 4.4,k)
    if k=='Z':
        for x in(17.5,30.5): bx('819298',x-2.4,x+2.4,c-.03,c+.1,0,3.9,k)
def truck(x,y,L,W,H,deg=0,c='3855FA'):
    w,l=(W,L) if deg==0 else (L,W); bx(c,x-w/2,x+w/2,y-l/2,y+l/2,.6,H,'car'); bx('22262B',x-w/2+.1,x+w/2-.1,y-l/2+.1,y+l/2-.1,.05,.6,'car')
truck(-28.4,-36,5,2,1.8); truck(-23.9,-36,5.2,2,2.3); truck(-19.4,-35.5,7.4,2.4,3.2); truck(46.4,30,11.5,2.5,3.6); truck(46.4,-26,7.4,2.4,3.2,0,'F4F1E4'); truck(-19.3,-12.3,1.9,1.2,1.1,90); truck(17.3,-34.2,11.3,2.5,3.6,90,'F4F1E4')
bx('3855FA',3.8,8.2,-53.85,-53.75,2.13,3.45,'sign'); bx('263745',3.83,3.97,-53.87,-53.73,0,3.5,'sign'); bx('263745',8.03,8.17,-53.87,-53.73,0,3.5,'sign')
def man(x,y):
    for w,a,b,c in((.3,0,.75,'2D4F9E'),(.42,.75,1.25,'E0A83A'),(.22,1.25,1.5,'F2C29A')): bx(c,x-w/2,x+w/2,y-w/4,y+w/4,a,b,'man')
for p in((-6,-40),(22,-49),(-26,20),(9,-24),(20,-30)): man(*p)
sun=bpy.data.objects.new('Sun',bpy.data.lights.new('Sun','SUN')); sun.data.energy=3.6; sun.data.angle=.02; sun.rotation_euler=(.75,.15,-.75); tmp.objects.link(sun)
w=sc.world or bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); b.inputs[0].default_value=(.55,.75,1,1); b.inputs[1].default_value=.75
cam=bpy.data.objects.new('Cam',bpy.data.cameras.new('Cam')); tmp.objects.link(cam); sc.camera=cam; cam.data.clip_end=900
sc.render.engine='CYCLES'; sc.cycles.samples=20; sc.cycles.use_denoising=True; sc.cycles.max_bounces=3; sc.view_settings.view_transform='Standard'; sc.render.resolution_x,sc.render.resolution_y=960,600
FULL=set(PADS)
VIEWS=dict(Oblique=((-62,-118,74),(0,-4,0),30,FULL),OverSouth=((40,-86,34),(0,-26,0),30,FULL),Gate=((24,-66,2.6),(21,-40,1.8),24,FULL),GateInside=((25,-40,3),(17,-54,1.6),26,FULL),Cross13=((-46,20.6,3),(-10,20.6,1),24,FULL),Cross42=((44,21.7,3),(5,21.7,1),24,FULL),Cross4Z=((-4,-9.4,3),(35,-9.2,1),24,FULL),
 FrontH1=((-46,-19.5,3),(0,-17.5,1),24,FULL),Docks=((41.5,-46,5),(22,-29,1),26,FULL),Market=((3,-51,3),(-8,-36,1.2),24,FULL),Fleet=((-34,-50,4.5),(-22,-30,1),24,FULL),West=((-43.7,-50,3),(-43.7,10,1),26,FULL),North=((46,54.5,4),(0,51,0),24,FULL),Corner=((36,-44,4),(48,-54,1.5),28,FULL),Start=((-62,-118,74),(0,-4,0),30,{'H1'}),SiteEye=((-3,20,4),(20,38,0),24,{'H1'}))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for n in args or VIEWS:
    at,to,lens,built=VIEWS[n]; cam.location=at; cam.rotation_euler=(V(to)-V(at)).to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens
    for o in bpy.data.objects:
        if o.name.startswith('Site_'): o.hide_render=o.name.split('_')[1] in built
        g=o.get('g')
        if g in PADS: o.hide_render=g not in built
        if g=='car': o.hide_render=n in('Start','SiteEye')
        if o.name.startswith(('KPath','Extras_Guest')): o.hide_render='K' not in built
    sc.render.filepath=str(here/'views'/(n+'.png')); bpy.ops.render.render(write_still=True)

"""Views in the finished town. -P render.py -- [names]. Context comes from the neighbouring packages."""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).parent))
import re
from things import *
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
def app(f,ok,at_=None):
    o=lib(f,ok)
    for x in o:
        S.collection.objects.link(x)
        if at_: x.location=(*at_[:2],at_[1]*.028); x.rotation_euler=(0,0,radians(at_[2]))
    return o
app('wm01/Werkstueck.blend',lambda n:n.startswith('Ground_') or 'Stripe' in n or '_Tower_' in n or 'Skyline' in n)
for f in('houses/Houses','houses/Landmarks','street/OP_Street','nature/Nature'): app(f'opus/{f}.blend',lambda n:1)
app('opus/f1-life/F1_Life.blend',lambda n:1)
base_=app('opus/plot/Plot.blend',lambda n:re.match('Ground_C6C9C3|Grass_5F8A3C|Survey_|Site_',n))+app('opus/f1-life/F1_LifePlot.blend',lambda n:1)
for n,x,y,a in net['lots'][:6]:
    for o in base_:
        d=o.copy(); S.collection.objects.link(d); d.matrix_world=mesh.Matrix.Translation((x,y,y*.028))@mesh.Matrix.Rotation(radians(a),4,'Z')@o.matrix_basis
for o in base_: bpy.data.objects.remove(o)
bpy.context.view_layer.update()
S.render.engine='BLENDER_EEVEE'; S.render.resolution_x,S.render.resolution_y=960,600; S.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('W'); S.world=w; w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.62,.8,1,1); bg.inputs[1].default_value=.75
sun=bpy.data.objects.new('Sun',bpy.data.lights.new('Sun','SUN')); S.collection.objects.link(sun); sun.rotation_euler=(.75,.25,.6); sun.data.energy=3; sun.data.angle=.02
cam=bpy.data.objects.new('Cam',bpy.data.cameras.new('Cam')); S.collection.objects.link(cam); S.camera=cam; cam.data.clip_end=2500; cam.data.lens=24
site=lambda i:net['sites'][i][1:]; lot={l[0]:l[1:] for l in net['lots']}
def loc(f,u,v): x,y,a=f; c,s=cos(radians(a)),sin(radians(a)); return x+u*c-v*s,y+u*s+v*c
tw=(*net['sites'][1][1:3],0); W=lot['West']
VIEWS=dict(  # frame, eye u v height, target u v height, lens
 Factory2=(site(2),-2,-27,3,-17,-4,1.6),Factory2b=(site(2),-33,-4,4.5,-24,12,2),Factory3=(site(3),2,-28,3,-20,-5,1.6),Factory3b=(site(3),-36,-24,6,-20,0,1),Factory4=(site(4),-4,-27,3,-20,-4,1.6),
 Factory4b=(site(4),-36,2,4.5,-22,12,1),Factory5=(site(5),-4,-28,3,-20,-3,1.6),Factory6=(site(6),-2,-28,3,-22,-4,1.6),Factory6b=(site(6),-36,2,5,-20,16,1),Smoke=(site(3),3,-20,2.2,9,-10.5,1.2),
 Tower=(tw,-23,30,6,-2,6,1),Tower2=(tw,-23,7,2.5,-6,18,1),Playground=(tw,-6,27,3,-14,18,1),TowerGate=(tw,18,10,3,4,-1,1.5),
 GiantChair=((-228,-29,0),-12,-12,2.6,0,0,2.4),MiniFactory=((-228,-29,0),-4.2,-5.4,1.4,0,0,.5),Pond=((186,31,0),2,-12,3.2,0,1,.4),PondFrog=((186,31,0),-1,-6,2.2,1.7,.7,.5),
 Allotment=((106,85,0),-2,-12,3,0,2,.6),Gnome=((106,85,0),2.2,2.9,1.5,1.4,6.5,.5),RestStop=((290,87,0),14,-4,3,0,0,1),Orchard=((-102,-87,0),3,8.5,2.6,-1,0,1),Hives=((-102,-87,0),1,1.0,1.8,.4,-4,.8),
 FountainDuck=((-41,-1,0),1.6,-4.2,1.8,.4,-.6,.8),RoofChair=(site(3),3,-24,2.6,1.5,-11,6.3),
 PlotStart=(W,-12,-18,3.2,18,12,0),PlotStart2=(W,-16,-20,4,-43,-31,1),PlotHigh=(W,24,-46,14,-4,6,0),PlotDigger=(W,30,-16,2.8,42,-7,1),PlotTimber=(W,16,20,2.8,25,31,.8),PlotPipes=(W,-22,20,2.8,-30,32,.6))
want=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(VIEWS)
for n in want:
    f,u,v,h,tu,tv,th,*l=VIEWS[n]; x,y=loc(f,u,v); X,Y=loc(f,tu,tv); e=V((x,y,gz(x,y)+h)); t=V((X,Y,(gz(X,Y) if n!='RoofChair' else f[1]*.028)+th))
    cam.location=e; cam.rotation_euler=(t-e).to_track_quat('-Z','Y').to_euler(); cam.data.lens={'RoofChair':40,'FountainDuck':34,'Gnome':34,'MiniFactory':30}.get(n,24)
    S.render.filepath=str(here/'views'/f'{n}.jpg'); S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=88; bpy.ops.render.render(write_still=True)

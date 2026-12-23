"""Views. blender -b Plot.blend -t 2 -P render.py -- name ..."""
import bpy, sys, json
from pathlib import Path
from mathutils import Vector as V
from math import tau
here=Path(__file__).resolve().parent; sc=bpy.context.scene
A={}
for c in bpy.data.collections:
    for o in c.objects: A.setdefault((c.name,o.name.split('_')[0]),[]).append(o)
P=lambda *g:[o for k in g for o in A[('OP_Plot',k)]]
allg=[k for a,k in A if a=='OP_Plot' and k not in('Slat','Button')]
base=[o for (a,k),l in A.items() if a=='OP_PlotBase' for o in l]
nosite=[o for o in base if not o.name.startswith('Site')]
tmp=bpy.data.collections.new('Preview'); sc.collection.children.link(tmp)
def solid(n,c,verts,faces):
    m=bpy.data.materials.new(n); m.use_nodes=True; p=next(q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED'); p.inputs['Base Color'].default_value=[((int(c[i:i+2],16)/255+.055)/1.055)**2.4 for i in(0,2,4)]+[1]; p.inputs['Roughness'].default_value=.9
    me=bpy.data.meshes.new(n); me.from_pydata(verts,[],faces); me.materials.append(m); o=bpy.data.objects.new(n,me); tmp.objects.link(o); return o
Q=lambda x,y,z:[(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
solid('Meadow','8BAC56',Q(400,400,-.03),[(0,1,2,3)]); solid('Plate','BBBDB7',Q(50,45,0),[(0,1,2,3)]); solid('Road','505961',[(-400,-56,-.01),(400,-56,-.01),(400,-45,-.01),(-400,-45,-.01)],[(0,1,2,3)])
import random; R=random.Random(1)
for i in range(60):   # distant trees for scale
    x,y=R.uniform(-90,90),R.uniform(60,140); h=R.uniform(6,11); n=7; from math import cos,sin
    solid('T%d'%i,('4E8A3E','3F7440','6A9A45')[i%3],[(x+h*.3*cos(k*tau/n),y+h*.3*sin(k*tau/n),h*.2) for k in range(n)]+[(x,y,h)],[(k,(k+1)%n,n) for k in range(n)])
def person(x,y,z=0): 
    for w,h0,h1,c in((.30,0,.75,'2D4F9E'),(.42,.75,1.25,'E0A83A'),(.22,1.25,1.5,'F2C29A')): solid('P',c,[(x+a*w/2,y+b*w/4,z+h) for h in(h0,h1) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
for m in bpy.data.materials:
    p=next((q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED'),None) if m.use_nodes else None
    if m.name=='749DAC': p.inputs['Alpha'].default_value=.35; p.inputs['Roughness'].default_value=.1
def slats(alpha):
    from math import pi,sin,cos; import mathutils
    out=[]
    for i in range(8):
        for o in A[('OP_Plot','Slat')]:
            d=(i+.5)*.58+alpha*5.2; t=max(0,min(pi/2,(d-4.36)/.32)); z=min(4.36,d)+.32*sin(t); y=-10.15+.32*(1-cos(t))+max(0,d-4.36-.32*pi/2)
            c=o.copy(); tmp.objects.link(c); c.matrix_world=mathutils.Matrix.Translation((-12,y,z))@mathutils.Matrix.Rotation(-t,4,'X')@mathutils.Matrix.Translation(o.location); out.append(c)
    return out
def buttons(names,col='187AF4'):
    import re; lua=(here.parents[2]/'tools/studio/wm02-game.server.luau').read_text(encoding='utf8'); out=[]
    for n in names:
        m=re.search(r'\b'+n+r'=\{(-?\d+),(-?\d+)[,}]',lua.split('local markers')[1].split('local solids')[0])
        for o in A[('OP_Plot','Button')]: c=o.copy(); tmp.objects.link(c); c.location=o.location+V((float(m[1]),float(m[2]),.01)); out.append(c)
    return out
cam=bpy.data.objects.new('Cam',bpy.data.cameras.new('Cam')); tmp.objects.link(cam); sc.camera=cam; cam.data.clip_end=900
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.42,.62,.86,1); bg.inputs[1].default_value=.75
s=bpy.data.objects.new('Sun',bpy.data.lights.new('Sun','SUN')); tmp.objects.link(s); s.data.energy=3.6; s.data.angle=.01; s.data.color=(1,.95,.86); s.rotation_euler=(.72,.12,.62)
sc.render.engine='CYCLES'; sc.cycles.samples=20; sc.cycles.use_denoising=True; sc.cycles.max_bounces=5; sc.render.resolution_x=960; sc.render.resolution_y=600; sc.render.resolution_percentage=100; sc.view_settings.view_transform='Standard'
person(-20.4,-14.6); person(-26,6,.025)
def look(e,t,l): cam.location=e; cam.rotation_euler=(V(t)-V(e)).to_track_quat('-Z','Y').to_euler(); cam.data.lens=l
full=lambda:P(*[g for g in allg])
V_={
 'EmptyPlot':(lambda:base+buttons(['Base','Fence','Yard']),(33,-62,8),(6,-18,0),24),
 'EmptyEye':(lambda:base+buttons(['Base','Fence']),(-6,-25,2.6),(-26,2,.6),22),
 'FirstWall':(lambda:base+P('Base','Left')+buttons(['Right','Back','Front']),(-13,-21,4.2),(-30,2,1.4),24),
 'FinishedEye':(lambda:nosite+full()+slats(1),(2,-31,3.0),(-21,-8,3.2),24),
 'FinishedHigh':(lambda:nosite+full()+slats(1),(18,-44,20),(-19,0,1),26),
 'Interior':(lambda:nosite+full()+slats(1),(-10,-7.5,2.5),(-31,9,2.0),20),
 'Gate':(lambda:nosite+full()+slats(0),(-12.5,-23,2.2),(-13,-10,3.0),26),
 'Side':(lambda:nosite+full(),(-47,-20,3),(-37,4,3),24),
 'Entrance':(lambda:nosite+full(),(26,-58,3.2),(16,-36,2),26),
 'Walls':(lambda:base+P('Base','Left','Back','Right'),(-3,-22,5),(-25,4,2),24),
 'Corner':(lambda:base,(-34,26,3),(-45,42,.5),24),
 'Button':(lambda:base+buttons(['Base']),(-22.6,-19.2,2.6),(-24,-16,.05),45),
 'Heaps':(lambda:base,(25,26,3),(38,42,.5),24),
}
for n in sys.argv[sys.argv.index('--')+1:]:
    before=set(tmp.objects); f,e,t,l=V_[n]; on=set(f())
    for c in bpy.data.collections:
        for o in c.objects:
            if o.type=='MESH' and (c.name!='Preview' or o in set(tmp.objects)-before): o.hide_render=o not in on
    fill=[]
    if n=='Interior':
        for x,y in((-31,-2),(-16,-2),(-31,8),(-16,8)):
            q=bpy.data.objects.new('F',bpy.data.lights.new('F','AREA')); q.data.size=6; q.data.energy=420; q.location=(x,y,4.7); tmp.objects.link(q); fill.append(q)
    look(e,t,l); sc.render.filepath=str(here/'views'/(n+'.png')); bpy.ops.render.render(write_still=True)
    for o in set(tmp.objects)-before: o.hide_render=True
    for q in fill: bpy.data.objects.remove(q)

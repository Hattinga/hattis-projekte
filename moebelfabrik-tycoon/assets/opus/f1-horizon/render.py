"""Views: old town from wm01 and opus as context, with the new horizon. Haze as a mix by distance, like the place."""
import bpy,sys,json
from math import *
from pathlib import Path
from mathutils import Vector as V
root=Path(__file__).parent; A=root.parents[1]; args=sys.argv[sys.argv.index('--')+1:]; OLD='old' in args; out=Path(next((a[4:] for a in args if a.startswith('out=')),root/'views'))
man=json.loads((root/'manifest.json').read_text()); gone={p.split('.')[-1] for p in man['replaces']}
bpy.ops.wm.open_mainfile(filepath=str(A/'wm01/Werkstueck.blend')); sc=bpy.context.scene
for o in list(bpy.data.objects):
    n=o.name; k=n.split('_')[0]
    if o.type in('CAMERA','LIGHT') or k in('Flora','Understory') or k.startswith('Village') and k!='Village01' or not OLD and n in gone or '_Light_' in n: bpy.data.objects.remove(o)
def add(f,test):
    with bpy.data.libraries.load(str(f),link=False) as(s,d): d.objects=list(s.objects)
    for o in d.objects:
        if o and o.type=='MESH' and test(o.name): sc.collection.objects.link(o)
add(A/'opus/nature/Nature.blend',lambda n:n.startswith('Nature_') and (OLD or n not in gone))
add(A/'opus/houses/Houses.blend',lambda n:'_' in n); add(A/'opus/houses/Landmarks.blend',lambda n:'_' in n); add(A/'opus/street/OP_Street.blend',lambda n:n.startswith('OPS_'))
if not OLD: add(root/'Horizon.blend',lambda n:n.startswith('F1H_'))
sky=(.42,.66,.90,1); hz=(.60,.76,.88,1)
for m in bpy.data.materials:
    if not m.node_tree: continue
    t=m.node_tree; o=next((n for n in t.nodes if n.type=='OUTPUT_MATERIAL'),None)
    if not o or not o.inputs[0].links: continue
    src=o.inputs[0].links[0].from_socket; c=t.nodes.new('ShaderNodeCameraData'); e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=hz; e.inputs[1].default_value=.85
    a=t.nodes.new('ShaderNodeMath'); a.operation='MULTIPLY'; a.inputs[1].default_value=-.00125; b=t.nodes.new('ShaderNodeMath'); b.operation='EXPONENT'; s=t.nodes.new('ShaderNodeMath'); s.operation='SUBTRACT'; s.inputs[0].default_value=1
    x=t.nodes.new('ShaderNodeMixShader'); L=t.links.new; L(c.outputs['View Distance'],a.inputs[0]); L(a.outputs[0],b.inputs[0]); L(b.outputs[0],s.inputs[1]); L(s.outputs[0],x.inputs[0]); L(src,x.inputs[1]); L(e.outputs[0],x.inputs[2]); L(x.outputs[0],o.inputs[0])
w=bpy.data.worlds.new('Day'); sc.world=w; w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=sky; bg.inputs[1].default_value=.9
l=bpy.data.lights.new('Sun','SUN'); l.energy=3.2; l.angle=.03; l.color=(1,.95,.86); o=bpy.data.objects.new('Sun',l); sc.collection.objects.link(o); o.rotation_euler=V((-.68,-.30,.60)).to_track_quat('Z','Y').to_euler()
sc.render.engine='CYCLES'; sc.cycles.samples=12; sc.cycles.use_denoising=True; sc.cycles.max_bounces=3; sc.view_settings.view_transform='Standard'; sc.render.resolution_x,sc.render.resolution_y=960,540; sc.render.resolution_percentage=100
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
P=dict(north=((52,96),(60,400,26),2.2,24),east=((262,44),(600,52,22),2.2,24),west=((-262,-46),(-700,-20,20),2.2,24),south=((-60,-62),(-40,-600,12),2.2,24),
       siteA=((77,243),(77,300,16),2.2,24),siteB=((366,50),(420,48,9),2.2,24),siteC=((-362,103),(-430,125,12),2.2,24),city=((20,262),(80,520,48),2.6,22),
       plan=((0,-900),(0,90,0),760,30),planA=((77,215),(77,300,8),38,28),image6=((60,30),(420,-180,22),2.2,20))
if 'clear' in args:
    for m in bpy.data.materials:
        for n in (m.node_tree.nodes if m.node_tree else ()):
            if n.type=='MATH' and n.operation=='MULTIPLY' and abs(n.inputs[1].default_value+.00125)<1e-6: n.inputs[1].default_value=-.0001
for n in args:
    if n not in P: continue
    (x,y),t,h,lens=P[n]; hit,p,*_=sc.ray_cast(dg,V((x,y,60)),V((0,0,-1))); c=bpy.data.cameras.new(n); c.lens=lens; c.clip_end=6000; c.clip_start=.1; o=bpy.data.objects.new(n,c); sc.collection.objects.link(o); o.location=(x,y,(p.z if hit else 0)+h)
    print(n,'ground',p.z if hit else None)
    o.rotation_euler=(V(t)-o.location).to_track_quat('-Z','Y').to_euler(); sc.camera=o; sc.render.filepath=str(out/(n+('_old' if OLD else '')+'.png')); bpy.ops.render.render(write_still=True)

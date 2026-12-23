"""Same floor, light, camera and render settings for both authors.
blender -b --factory-startup -P render.py -- opus|astra Bench|Saw|Quad view [width]"""
import bpy, math, sys
from pathlib import Path
from mathutils import Vector as V
who,model,view=sys.argv[sys.argv.index('--')+1:][:3]; W=int((sys.argv[sys.argv.index('--')+1:]+['1200'])[3])
root=Path(__file__).parent; art=root.parent/'art-study'
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
src=root/f'{model}.blend' if who=='opus' else art/('05-fleet/ATV.blend' if model=='Quad' else '03-line/Line.blend')
pre={'Bench':('Cut0',),'Saw':('Cut2',),'Quad':('ATV',)}[model]
with bpy.data.libraries.load(str(src)) as (a,b): b.objects=[n for n in a.objects if who=='opus' or n.startswith(pre)]
dy=-4 if who=='astra' and model=='Saw' else 0
for o in b.objects:
    if o.type!='MESH' or (model=='Saw' and any(k in o.name for k in('Supply','Slot'))): continue
    s.collection.objects.link(o)
s.frame_set(13)
if who=='astra' and model=='Saw':
    # leave out the separate output table: it shares meshes with the machine frame
    import bmesh
    for o in s.objects:
        if o.data.shape_keys: continue
        o.data=o.data.copy(); bm=bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.delete(bm,geom=[v for v in bm.verts if (o.matrix_world@v.co).x>.87],context='VERTS'); bm.to_mesh(o.data)
def mat(n,c):
    m=bpy.data.materials.new(n); m.use_nodes=True; p=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=.8; return m
me=bpy.data.meshes.new('F'); me.from_pydata([(-30,-30,0),(30,-30,0),(30,30,0),(-30,30,0)],[],[(0,1,2,3)]); me.materials.append(mat('Floor',(.42,.47,.54))); s.collection.objects.link(bpy.data.objects.new('F',me))
w=s.world=bpy.data.worlds.new('W'); w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.72,.82,1,1); bg.inputs[1].default_value=.62
def light(t,e,rot,size,loc=(0,0,0)):
    d=bpy.data.lights.new('L',t); d.energy=e; o=bpy.data.objects.new('L',d); o.rotation_euler=rot; o.location=loc; s.collection.objects.link(o)
    if t=='SUN': d.angle=size
    else: d.size=size
light('SUN',2.9,(math.radians(48),0,math.radians(-38)),.12)
light('AREA',90,(math.radians(62),0,math.radians(118)),3,(4,2.2-dy,2.8))
C={'Bench':{'main':((-1.75,-4.3,2.45),(.88,-.02,.50),44),'detail':((-1.1,-2.1,1.85),(-.02,-.14,.86),46)},
 'Saw':{'main':((-3.0,-5.2,2.55),(-.08,0,1.32),43),'detail':((.9,-2.5,1.95),(-.08,.0,1.35),44)},
 'Quad':{'main':((-3.28,-4.06,2.01),(0,0,.56),64),'rear':((3.1,3.7,1.7),(0,0,.56),62),'side':((-5.2,-.25,1.0),(0,0,.58),74)}}[model][view]
cd=bpy.data.cameras.new('C'); cd.lens=C[2]; c=bpy.data.objects.new('C',cd); c.location=V(C[0])-V((0,dy,0)); c.rotation_euler=(V(C[1])-V(C[0])).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(c); s.camera=c
s.render.engine='CYCLES'; s.cycles.samples=24; s.cycles.use_denoising=True; s.cycles.max_bounces=5; s.render.threads_mode='FIXED'; s.render.threads=4
s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.2
s.render.resolution_x,s.render.resolution_y=W,int(W*.6)
s.render.image_settings.file_format='PNG'; s.render.filepath=str(root/'views'/f'{model}-{view}-{who}.png'); bpy.ops.render.render(write_still=True)

"""Ansichten. blender -b --factory-startup -t 2 -P render.py -- Name[:alt] ..."""
import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector as V
root=Path(__file__).parent; wm=root.parents[1]/'wm01'; (root/'views').mkdir(exist_ok=True)
CAMS={ # Position, Ziel, Brennweite
 'Fahrer':((-328,76.5,4.0),(-352,97,4.4),22),
 'Strasse':((345,57,3.7),(375,47.5,3.6),22),
 'Fluss':((-139,-262,-4.5),(-172,-243,-9),24),
 'Wiese':((-75,160,7.2),(-91,174,5.6),22),
 'Hang':((-250,20,14),(-420,-20,40),30),
 'Dorf':((74,62,9),(120,60,2),26),
 'Luft':((-60,-60,60),(-20,60,4),28)}
names=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(wm/'Werkstueck.blend')); sc=bpy.context.scene
old=[o for o in bpy.data.objects if o.name.startswith(('Flora_','Understory_'))]
with bpy.data.libraries.load(str(root/'Nature.blend')) as (s,d): d.objects=s.objects
new=[o for o in d.objects if o]
for o in new: sc.collection.objects.link(o)
for m in {o.data.materials[0] for o in new}:   # Rückseiten wie in Roblox ausblenden
    t=m.node_tree; out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL'); b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    g=t.nodes.new('ShaderNodeNewGeometry'); x=t.nodes.new('ShaderNodeMixShader'); tr=t.nodes.new('ShaderNodeBsdfTransparent')
    t.links.new(g.outputs['Backfacing'],x.inputs[0]); t.links.new(b.outputs[0],x.inputs[1]); t.links.new(tr.outputs[0],x.inputs[2]); t.links.new(x.outputs[0],out.inputs[0])
sc.render.resolution_x,sc.render.resolution_y=960,600; sc.cycles.samples=16; sc.cycles.max_bounces=3; sc.cycles.transparent_max_bounces=12; sc.render.use_persistent_data=True
c=bpy.data.cameras.new('N'); co=bpy.data.objects.new('N',c); sc.collection.objects.link(co); sc.camera=co; c.clip_end=3000; c.clip_start=.05
gr=[o for o in bpy.data.objects if o.name.startswith('Ground')]
for n in names:
    n,_,var=n.partition(':'); p,t,f=CAMS[n]; co.location=p; co.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler(); c.lens=f
    for o in old: o.hide_render=var!='alt'
    for o in new: o.hide_render=var=='alt'
    sc.render.filepath=str(root/'views'/(n+('_alt' if var else '')+'.png')); bpy.ops.render.render(write_still=True)

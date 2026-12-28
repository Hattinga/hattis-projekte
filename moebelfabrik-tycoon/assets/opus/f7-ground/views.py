"""bash run.sh views.py -- [new|old] Name ... : the town with the old or the new ground, sun as in wm02-sky.luau. Colour is the Grass tone of F2, without the grass texture."""
import sys; from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from source import *
from math import *
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]
V=dict(Karte1=((-180,0,900),(-180,.1,0),'o',420),Karte2=((180,0,900),(180,.1,0),'o',420),Karte3=((-180,-130,900),(-180,-129.9,0),'o',420),Karte4=((180,-130,900),(180,-129.9,0),'o',420))
V|=dict(Wiese=((-134,50,64),(-80,55,2),40),Huegel=((330,-215,28),(362,-330,4),24),Boeschung=((178,-6,9),(197,-20,-1.5),26),Naht=((-150,100,30),(-128,64,2),24))
gone=[r.split('.')[-1] for r in json.loads((HORIZON.parent/'manifest.json').read_text())['replaces']]
bpy.ops.wm.open_mainfile(filepath=str(WM01)); sc=bpy.context.scene
for m in('houses/manifest.json','houses/landmarks_manifest.json','nature/manifest.json','street/manifest.json'):
    gone+=[r.split('.')[-1] for r in json.loads((assets/'opus'/m).read_text()).get('replaces',[])]
soft={n for n in json.loads((root/'manifest.json').read_text())['objects']}
if 'new' in A: gone+=list(soft)
def add(path,want=lambda n:True):
    with bpy.data.libraries.load(str(path)) as(s,d): d.objects=[n for n in s.objects if want(n)]
    for o in d.objects:
        if o and o.type=='MESH': sc.collection.objects.link(o)
for p in('houses/Houses.blend','houses/Landmarks.blend','nature/Nature.blend','street/OP_Street.blend'): add(assets/'opus'/p)
for n in set(gone):
    if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
add(HORIZON,lambda n:n.startswith('F1H_') and not('new' in A and n in soft))
if 'new' in A: add(root/'Ground.blend')
def lin(c): return ((c/255+.055)/1.055)**2.4 if c>10 else c/255/12.92
g=bpy.data.materials.new('Grass'); g.use_nodes=True; b=next(n for n in g.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(lin(139),lin(172),lin(86),1); b.inputs['Roughness'].default_value=1; b.inputs['Specular IOR Level'].default_value=0
for o in sc.objects:
    if o.type=='MESH' and kind(o.name.split('.')[0]) in('Meadow','Edge','Land'): o.data.materials[0]=g
for o in list(sc.objects):
    if o.type=='LIGHT': bpy.data.objects.remove(o)
# Sun of the place: ClockTime 16.1, latitude 28 (Roblox: x east, z south)
t=(16.1-12)/24*tau; la=radians(28); d=Vector((-sin(t),cos(t)*sin(la),cos(t)*cos(la))) # to the sun: west, height; +y or -y does not matter for the comparison
s=bpy.data.lights.new('Sun','SUN'); s.energy=4; s.angle=.03; s.color=(1,.9,.77); o=bpy.data.objects.new('Sun',s); sc.collection.objects.link(o); o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
sc.world.node_tree.nodes['Background'].inputs[1].default_value=.55
sc.render.engine='CYCLES'; sc.cycles.samples=12; sc.cycles.use_denoising=True; sc.cycles.max_bounces=1; sc.render.threads_mode='FIXED'; sc.render.threads=4
sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'; sc.view_settings.exposure=0
sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=960,600,100
for n in A:
    if n not in V: continue
    p,q,l,*w=V[n]; c=bpy.data.cameras.new(n); c.clip_end=4000; o=bpy.data.objects.new(n,c); sc.collection.objects.link(o); o.location=p; o.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    if l=='o': c.type='ORTHO'; c.ortho_scale=w[0]
    else: c.lens=l
    if w and l!='o': o.rotation_euler=w[0]
    sc.camera=o; sc.render.filepath=str(root/'views'/f"{n}_{'nachher' if 'new' in A else 'vorher'}.png"); bpy.ops.render.render(write_still=True); print('VIEW',n)

"""Before/after renders. blender ... -P view.py -- <view> <before|after>"""
import bpy,sys,json
from math import *
from pathlib import Path
from mathutils import Vector as V, Matrix as M
here=Path(__file__).resolve().parent; OP=here.parent; name,mode=sys.argv[-2:]; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
man=json.loads((here/'manifest.json').read_text())['objects']
VIEWS={ # sources, camera, target, lens, sun azimuth
'zebra':(['trade/OP_Dealer.blend'],(-37,-47,17),(-23,-24,0),30),'market-zebra':(['trade/OP_Market.blend'],(37,-47,17),(23,-24,0),30),
'cart':(['trade/OP_Dealer.blend'],(-12.2,-20.2,1.5),(-16.6,-16.7,.75),30),'cart-close':(['trade/OP_Dealer.blend'],(-13.6,-19.4,.75),(-16.3,-17,.5),38),
'sign':(['houses/Landmarks.blend'],None,None,30),'sign-far':(['houses/Landmarks.blend'],None,None,40),
'track':(['plot/Plot.blend'],(26,-37,5.5),(2,-16,0),24),'track-top':(['plot/Plot.blend'],(5,-24,34),(5,-19,0),28),'track-eye':(['plot/Plot.blend'],(-3,-24.5,2.6),(-11,-13,0),24),
'corner':(['street/OP_Street.blend','../wm01/Werkstueck.blend'],(27,-24,9),(21,-12.5,-.3),28),'bench':(['street/OP_Street.blend','../wm01/Werkstueck.blend'],None,None,30)}
src,cam,tg,lens=VIEWS[name]
if name[:4]=='sign':
    x,y,a=next((x,y,a) for i,(k,x,y,a) in enumerate(json.loads((OP.parent/'wm01/network.json').read_text())['sites']) if i==6)
    T=M.Translation((x,y,y*.028))@M.Rotation(radians(a),4,'Z'); cam,tg=[T@V(p) for p in(((14,-36,1.9),(12.5,-10,5.5)) if name=='sign' else ((34,-52,6),(17,-10,6)))]
if name=='bench':
    p=json.loads((here/'manifest.json').read_text())['planters']['newPlanters'][0]; q=V(p['to']); w=radians(p['yaw']); cam=q+V((sin(w)*6+cos(w)*2,-cos(w)*6+sin(w)*2,2.2)); tg=q+V((0,0,.4))
for f in src:
    with bpy.data.libraries.load(str(OP/f)) as (a,b): b.objects=[n for n in a.objects if (n[:6] in('Ground','Street') and '_Light_' not in n if 'Werk' in f else not n.startswith(('Church','Site','Survey') if 'Plot' not in f else ('zz',)))]
    for o in b.objects:
        if o.type!='MESH' or('Plot' in f and not o.name.startswith(('Ground','Grass','Survey','Site'))): continue
        if mode=='after' and o.name in man: continue
        sc.collection.objects.link(o)
if mode=='after':
    with bpy.data.libraries.load(str(here/'F1_Fixes.blend')) as (a,b): b.objects=[n for n in a.objects if man.get(n,{}).get('file','')[8:-4]=={'O':'','t':{'trade/OP_Dealer.blend':'Dealer','trade/OP_Market.blend':'Market'}.get(src[0]),'h':'World','p':'Plot','s':'World'}[src[0][0]]]
    for o in b.objects:
        if name[:4]!='sign' or o.name[:3]=='Fac': sc.collection.objects.link(o)
if name[:5]=='track' or name[:4]=='sign':
    me=bpy.data.meshes.new('g'); z=(-.01 if name[:5]=='track' else y*.028-.01); me.from_pydata([(-900,-900,z),(900,-900,z),(900,900,z),(-900,900,z)],[],[(0,1,2,3)]); m=bpy.data.materials.new('g'); m.use_nodes=True; next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(.27,.4,.1,1); me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new('g',me))
c=bpy.data.cameras.new('C'); c.lens=lens; c.clip_end=2000; o=bpy.data.objects.new('C',c); o.location=cam; o.rotation_euler=(V(tg)-V(cam)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); sc.camera=o
l=bpy.data.lights.new('S','SUN'); l.energy=3.6; l.angle=.03; s=bpy.data.objects.new('S',l); s.rotation_euler=(radians(48),0,radians(-28)); sc.collection.objects.link(s)
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); b.inputs[0].default_value=(.45,.65,1,1); b.inputs[1].default_value=.75
sc.render.engine='CYCLES'; sc.cycles.samples=20; sc.cycles.use_denoising=True; sc.cycles.max_bounces=4; sc.view_settings.view_transform='Standard'; sc.render.resolution_x,sc.render.resolution_y=960,600; sc.render.image_settings.file_format='PNG'
sc.render.filepath=str(here/'views'/f'{name}-{mode}.png'); bpy.ops.render.render(write_still=True)

import bpy
from math import *
from mathutils import Vector
def stage(sky=True,plane=True):
    sc=bpy.context.scene
    if plane:
        bpy.ops.mesh.primitive_plane_add(size=400); m=bpy.data.materials.new('floor'); m.use_nodes=True
        next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(.32,.35,.36,1); bpy.context.object.data.materials.append(m)
    sc.world=bpy.data.worlds.new('W'); sc.world.use_nodes=True; bg=next(n for n in sc.world.node_tree.nodes if n.type=='BACKGROUND')
    bg.inputs[0].default_value=(.62,.80,1,1); bg.inputs[1].default_value=.85
    s=bpy.data.lights.new('Sonne','SUN'); s.energy=3.4; s.angle=.06; s.color=(1,.93,.82); o=bpy.data.objects.new('Sonne',s); sc.collection.objects.link(o); o.rotation_euler=(radians(42),radians(-22),radians(-28))
    quality()
def quality():
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=20; sc.cycles.use_denoising=True; sc.cycles.max_bounces=4; sc.cycles.transparent_max_bounces=8
    sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.35
    sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=960,600,100; sc.render.threads_mode='FIXED'; sc.render.threads=2
def shot(path,pos,tgt,lens=30,ortho=0):
    import os
    d=bpy.data.cameras.new('K'); o=bpy.data.objects.new('K',d); sc=bpy.context.scene; sc.collection.objects.link(o); d.lens=lens; d.clip_end=4000
    if ortho: d.type='ORTHO'; d.ortho_scale=ortho
    o.location=pos; o.rotation_euler=(Vector(tgt)-Vector(pos)).to_track_quat('-Z','Y').to_euler(); sc.camera=o
    sc.render.filepath=os.path.abspath(path); bpy.ops.render.render(write_still=True)

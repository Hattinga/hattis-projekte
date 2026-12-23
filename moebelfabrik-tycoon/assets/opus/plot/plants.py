"""Only the beds of OP_Plot as their own GLB (R2-01, bay for the big truck). blender -b --factory-startup -P plants.py"""
import bpy, sys, json, random, re
from pathlib import Path
here=Path(__file__).resolve().parent; sys.path.insert(0,str(here)); sys.dont_write_bytecode=True
from lib import *
bpy.ops.wm.read_factory_settings(use_empty=True)
src=(here/'build.py').read_text(encoding='utf8')
CON='B4B8B2'
exec(src[src.index('# ---------- Plants'):src.index('# ---------- Interior')])
col,rep=finish('OP_Plants',Path.home()/'RobloxUploads',here,[],{})
# The big truck at its place (x 43.84-46.36, y 17.6-26.4) must touch nothing.
for o in col.objects:
    if 'CBCCC5' in o.name: continue
    for t in o.data.polygons:
        q=[o.location+o.data.vertices[i].co for i in t.vertices]
        assert not(min(v.x for v in q)<46.5 and max(v.x for v in q)>43 and min(v.y for v in q)<27.5 and max(v.y for v in q)>17.5),(o.name,q)
print('# Bucht frei')
S=bpy.context.scene; S.render.engine='BLENDER_WORKBENCH'; S.display.shading.color_type='MATERIAL'
for o in col.objects:
    h=o.name.split('_')[1]; o.data.materials[0].diffuse_color=[int(h[i:i+2],16)/255 for i in(0,2,4)]+[1]
c=bpy.data.objects.new('C',bpy.data.cameras.new('C')); S.collection.objects.link(c); S.camera=c
from mathutils import Vector
c.location=(34,10,12); c.rotation_euler=(Vector((47,23,0))-c.location).to_track_quat('-Z','Y').to_euler()
S.render.resolution_x=900; S.render.resolution_y=520; S.render.filepath=str(here/'views/ladebucht.png'); bpy.ops.render.render(write_still=True)

"""Blender background QA of the shipped mesh openings."""
import bpy as b
from pathlib import Path
assert b.app.background
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=str(Path.home()/'RobloxUploads'/'WM02_Portal.glb'))
scene=b.context.scene
deps=b.context.evaluated_depsgraph_get()
def ray(origin,axis,expected):
    hit,point,normal,index,obj,matrix=scene.ray_cast(deps,origin,axis,distance=4)
    assert hit and obj.name==expected,(origin,obj)
for i in range(4):
    for sign in (-1,1):
        ray((-30.4+i*4.19+sign*.9,-13,2.46),(0,1,0),'FrontGlass_749DAC')
for x in (-33,-23,-13):
    for y in (-4.2,5.25):
        ray((x,y+.6,7),(0,0,-1),'Skylights_749DAC')
for obj in list(b.data.objects):
    if obj.name.endswith('_749DAC'): b.data.objects.remove(obj,do_unlink=True)
b.context.view_layer.update()
for i in range(4):
    for sign in (-1,1):
        assert not scene.ray_cast(deps,(-30.4+i*4.19+sign*.9,-13,2.46),(0,1,0),distance=4)[0]
for x in (-33,-23,-13):
    for y in (-4.2,5.25):
        assert not scene.ray_cast(deps,(x,y+.6,7),(0,0,-1),distance=1.2)[0]
for x in (-14.46,-12,-9.54):
    for z in (.1,2.3,4.52):
        assert not scene.ray_cast(deps,(x,-13,z),(0,1,0),distance=4)[0]
print('37 ray checks passed')

"""Verify exported world bounds, part names and triangle budgets in a clean background Blender."""
import bpy as b, json, hashlib
from mathutils import Vector
from pathlib import Path
assert b.app.background
b.ops.wm.read_factory_settings(use_empty=True)
root=Path(__file__).parent
source=Path.home()/'RobloxUploads'/'WM02_Buttons.glb'
report=json.loads((root/'manifest.json').read_text())
assert report['sha256']==hashlib.sha256(source.read_bytes()).hexdigest()
b.ops.import_scene.gltf(filepath=str(source))
b.context.view_layer.update()
parts=report['objects']
assert set(parts)==set(b.data.objects.keys())
error=0
for name,expected in parts.items():
    obj=b.data.objects[name]
    obj.data.calc_loop_triangles()
    assert len(obj.data.loop_triangles)==expected['triangles']
    assert obj.data.materials[0].name==name.split('_')[1]
    error=max(error,(obj.location-Vector(expected['center'])).length,
              (obj.dimensions-Vector(expected['size'])).length)
assert error<.0001
print('PASS',len(parts),'bounds error mm',error*1000)



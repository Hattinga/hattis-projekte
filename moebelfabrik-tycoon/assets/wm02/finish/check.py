from pathlib import Path
import bpy as b
from mathutils import Vector
assert b.app.background
root=Path(__file__).parent
b.ops.wm.open_mainfile(filepath=str(root/'Finish.blend'),load_ui=False)
scene=b.context.scene
data=b.data.cameras.new("Check")
cam=b.data.objects.new("Check",data)
scene.collection.objects.link(cam)
scene.camera=cam
scene.render.engine='CYCLES'
scene.cycles.samples=2
scene.world=b.data.worlds.new("Sky")
scene.world.color=(.75,.8,.9)
data.type='ORTHO'
scene.render.resolution_x=720
scene.render.resolution_y=320
scene.render.resolution_percentage=100
for name,center,width in [('Shop',(25,4,3.8),33),('Wall',(-23,2,3),58),('Sign',(17,-44,1),12)]:
    cam.location=Vector(center)+Vector((6,-23,6))
    cam.rotation_euler=(Vector(center)-cam.location).to_track_quat('-Z','Y').to_euler()
    data.ortho_scale=width
    scene.render.filepath=str(root/(name+'.png'))
    b.ops.render.render(write_still=True)


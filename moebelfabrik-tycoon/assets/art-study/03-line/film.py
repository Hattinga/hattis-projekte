"""Run on the generated Line.blend with Blender -b Line.blend -P film.py."""
import bpy as b, sys, json, os
from pathlib import Path
from mathutils import Vector
sc=b.context.scene
root=Path(__file__).parent
tmp=Path(os.environ['TEMP'])/'Werkstueck-AS03-final'
tmp.mkdir(exist_ok=True)
names=['Cut2','Sand2','Join2','Coat2','Wrap2']
checks={}
for name in names:
    ram=next(o for o in sc.objects if o.name.startswith(name+'Ram_Alloy'))
    hoses=[o for o in sc.objects if o.name.startswith(name+'Flex')]
    assert len(hoses)==2
    trace=[]
    for f in range(1,50):
        sc.frame_set(f)
        trace.append(tuple(ram.location))
        for hose in hoses:
            key=hose.data.shape_keys.key_blocks['Travel']
            delta=key.data[-1].co-key.id_data.key_blocks['Basis'].data[-1].co
            error=(delta*key.value-(ram.location-Vector((4.05*names.index(name),4,ram.location.z if name!='Join2' else 1.35)))).length
            assert error<.002,(name,error)
    assert (Vector(trace[0])-Vector(trace[-1])).length<.00001
    span=max(Vector(p).x for p in trace)-min(Vector(p).x for p in trace) if name!='Join2' else max(p[2] for p in trace)-min(p[2] for p in trace)
    assert span>.08
    checks[name]=round(span,5)
(root/'Travel.json').write_text(json.dumps(checks,indent=2))
sc.render.resolution_x=864
sc.render.resolution_y=486
sc.render.resolution_percentage=100
sc.cycles.samples=3
sc.cycles.use_denoising=True
sc.cycles.max_bounces=3
sc.render.use_persistent_data=True
sc.render.image_settings.file_format='PNG'
cam=sc.camera
cam.data.type='ORTHO'
cam.data.ortho_scale=5.86
for i,name in enumerate(names):
    for ob in sc.objects:
        if ob.type=='MESH':ob.hide_render=not ob.name.startswith((name,'Floor_'))
    for j in range(24):
        sc.frame_set(1+j*2)
        center=Vector((i*4.05+.81,4,1.36))
        cam.location=center+Vector((-1.87+j*.036,-7,1.52))
        cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=str(tmp/('%03d.png'%(24*i+j)))
        b.ops.render.render(write_still=True)


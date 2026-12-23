"""WM-02 independent build purchases. Run with Blender 5.1 in background."""
import bpy as b, sys, json, struct, hashlib
from pathlib import Path
from math import sin,cos,tau
from mathutils import Vector
from collections import defaultdict
root=Path(__file__).parent
sys.path.insert(0,str(root.parents[1]/'wm01'))
from campus import campus
assert b.app.background
b.ops.wm.read_factory_settings(use_empty=True)
scene=b.context.scene
scene.unit_settings.system='METRIC'
groups=defaultdict(lambda:[[],[]])
def classify(g,x,y):
    if g.startswith('Reserve'):return None
    if g in ('Base','Roof','Fence'):return g
    if g in ('Plant','Yard','Entry') or y<-40:return 'Yard'
    if abs(y-14.87)<.001:return 'Back'
    if x<=-38.8:return 'Left'
    if x>=-7.2:return 'Right'
    return 'Front'
def prism(g,c,x,y,z,h,points):
    stage=classify(g,x,y)
    if not stage:return
    vs,fs=groups[stage+'_'+c]
    i=len(vs);n=len(points)
    vs.extend((x+u,y+v,z+dz) for dz in (-h/2,h/2) for u,v in points)
    fs.extend([tuple(reversed(range(i,i+n))),tuple(range(i+n,i+2*n))])
    for j in range(n):
        k=(j+1)%n
        fs.append((i+j,i+k,i+n+k,i+n+j))
def box(g,c,x,y,z,w,d,h):
    prism(g,c,x,y,z,h,[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)])
def post(g,c,x,y,z,r,h,n=10):
    prism(g,c,x,y,z,h,[(r*cos(j*tau/n),r*sin(j*tau/n)) for j in range(n)])
campus(box,post)
box('Base','A5AFB4',-23,2,0,32,26,.05)
def color(hexcode):
    return [((int(hexcode[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4)]+[1]
report={}
for key,(v,f) in sorted(groups.items()):
    group,hexcode=key.split('_')
    low,high=([fn(a) for a in zip(*v)] for fn in (min,max))
    assert -50<=low[0]<high[0]<=50 and -45<=low[1]<high[1]<=45
    if group=='Left':assert high[0]<-38
    if group=='Right':assert low[0]>-8
    if group=='Front':assert high[1]<-10
    if group=='Back':assert low[1]>14
    mid=(Vector(low)+Vector(high))*.5
    mesh=b.data.meshes.new(key)
    mesh.from_pydata([Vector(p)-mid for p in v],[],f)
    mesh.update()
    assert not mesh.validate()
    mat=b.data.materials.get(hexcode)
    if mat is None:
        mat=b.data.materials.new(hexcode)
        mat.use_nodes=True
        mat.diffuse_color=color(hexcode)
        mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=mat.diffuse_color
    mesh.materials.append(mat)
    if group not in b.data.collections:
        scene.collection.children.link(b.data.collections.new(group))
    obj=b.data.objects.new(key,mesh)
    obj.location=mid
    b.data.collections[group].objects.link(obj)
    mesh.calc_loop_triangles()
    assert len(mesh.loop_triangles)<20000
    report[key]=dict(center=list(mid),size=list(Vector(high)-Vector(low)),triangles=len(mesh.loop_triangles))
assert set(k.split('_')[0] for k in report)==set('Base Left Right Front Back Roof Fence Yard'.split())
assert len(report)<100
b.context.view_layer.update()
path=Path.home()/'RobloxUploads'/'WM02_Kit.glb'
b.ops.export_scene.gltf(filepath=str(path),export_format='GLB',export_animations=False)
f=path.read_bytes()
g=json.loads(f[20:20+struct.unpack_from('<I',f,12)[0]])
assert len(g['nodes'])==len(report)
for node in g['nodes']:
    mesh=g['meshes'][node['mesh']]
    assert node['name']==mesh['name'] and not any(k in node for k in ('rotation','scale','matrix'))
    r=report[node['name']]
    p,=mesh['primitives']
    assert g['accessors'][p['indices']]['count']==3*r['triangles']
    assert g['materials'][p['material']]['name']==mesh['name'].split('_')[1]
    accessor=g['accessors'][p['attributes']['POSITION']]
    assert all(abs(a+b)<.0001 for a,b in zip(accessor['min'],accessor['max']))
(root/'manifest.json').write_text(json.dumps(dict(sha256=hashlib.sha256(f).hexdigest(),objects=report),indent=2))
print('PASS',len(report),sum(d['triangles'] for d in report.values()),len(f),flush=True)
camera=b.data.cameras.new('View')
cam=b.data.objects.new('View',camera)
scene.collection.objects.link(cam)
scene.camera=cam
camera.type='ORTHO'
cam.location=(42,-107,56)
cam.rotation_euler=(Vector((-23,2,2))-cam.location).to_track_quat('-Z','Y').to_euler()
camera.ortho_scale=51
scene.world=b.data.worlds.new('Studio')
scene.world.color=(.5,.57,.65)
sun=b.data.lights.new('Sun','SUN');sun.energy=3
lamp=b.data.objects.new('Sun',sun)
scene.collection.objects.link(lamp);lamp.rotation_euler=(.65,.43,.2)
scene.render.engine='CYCLES';scene.cycles.samples=3
scene.render.resolution_x=850;scene.render.resolution_y=564
scene.render.resolution_percentage=100
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(root/'Kit.blend'))
scene.render.filepath=str(root/'Front.png')
b.ops.render.render(write_still=True)
cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler()
camera.ortho_scale=146
scene.render.filepath=str(root/'Plot.png')
b.ops.render.render(write_still=True)


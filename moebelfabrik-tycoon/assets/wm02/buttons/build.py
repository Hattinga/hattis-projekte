"""WM-02B independent build purchases. Run with Blender 5.1 in background."""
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
    if g in ('Gate','PadBase','PadColor','PadIcon'):stage=g
    elif g=='Roof':
        if z<5:stage='Lights'
        elif z>=6.35:stage='Fans' if y>11 else 'Skylights'
    elif g=='Plant':stage='Plants'
    elif g=='Yard' and z>1:stage='Posts'
    elif g=='Yard' and z<.03:stage='Lines'
    elif g=='Glass':stage+='Glass'
    elif g=='Hall' and c=='BE8452':stage='Trim'
    elif g=='Hall' and abs(y+12.21)<.001:stage='Safety'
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
# Open sectional gate: jamb tracks sit outside the five metre clear opening.
for side in (-1,1):
    x=-12+side*2.56
    box('Gate','3C515D',x,-10.65,2.38,.11,.18,4.76)
    box('Gate','3C515D',x,-8.32,4.715,.11,4.67,.17)
    box('Gate','819298',x,-6.56,4.965,.11,.12,.33)
    for i in range(8):
        box('Gate','819298',x,-10.37+i*.57,4.70,.22,.11,.08)
for i in range(8):
    y=-10.37+i*.57
    box('Gate','CCD4CE',-12,y,4.70,5.01,.555,.102)
    box('Gate','819298',-12,y+.23,4.636,4.94,.04,.027)
    for off in (-1.6,0,1.6):
        box('Gate','3C515D',-12+off,y+.285,4.625,.084,.173,.04)
box('Gate','185ACE',-12,-10.665,4.69,5.01,.044,.14)
# Closed spun profiles, shared vertices across each facet.
def profile(key,loops,n=48):
    vs,fs=groups[key]
    start=len(vs)
    for r,z in loops:
        vs.extend((r*cos(j*tau/n),r*sin(j*tau/n),z) for j in range(n))
    for j in range(len(loops)):
        a=start+j*n
        b=start+(j+1)%len(loops)*n
        for i in range(n):
            t=(i+1)%n
            fs.append((a+i,a+t,b+t,b+i))
profile('PadBase_1E3041',[(.02,0),(.802,0),(.825,.016),(.825,.049),(.79,.074),(.02,.074)])
profile('PadBase_97ADBC',[(.719,.071),(.788,.071),(.778,.08),(.749,.086),(.719,.086)])
profile('PadColor_52FFAF',[(.647,.074),(.717,.074),(.717,.087),(.708,.096),(.656,.096),(.647,.09)])
post('PadBase','1E3041',0,0,.079,.646,.028,48)
post('PadColor','10B673',0,0,.098,.607,.018,48)
for j in range(8):
    a=tau*(j+.5)/8
    post('PadBase','3A5167',.752*cos(a),.752*sin(a),.086,.017,.007,6)
prism('PadIcon','FFFFFF',0,0,.116,.018,[
    (-.095,-.37),(.095,-.37),(.095,-.095),(.37,-.095),(.37,.095),(.095,.095),
    (.095,.37),(-.095,.37),(-.095,.095),(-.37,.095),(-.37,-.095),(-.095,-.095)])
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
    if hexcode=='52FFAF':
        bs=mat.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Emission Color'].default_value=color(hexcode)
        bs.inputs['Emission Strength'].default_value=1.6
    mesh.materials.append(mat)
    if group not in b.data.collections:
        scene.collection.children.link(b.data.collections.new(group))
    obj=b.data.objects.new(key,mesh)
    obj.location=mid
    b.data.collections[group].objects.link(obj)
    mesh.calc_loop_triangles()
    assert len(mesh.loop_triangles)<20000
    report[key]=dict(center=list(mid),size=list(Vector(high)-Vector(low)),triangles=len(mesh.loop_triangles))
assert set(k.split('_')[0] for k in report)==set('Base Left Right Front Back Roof Fence Yard LeftGlass RightGlass FrontGlass BackGlass Lights Skylights Fans Trim Safety Posts Plants Lines Gate PadBase PadColor PadIcon'.split())
assert len(report)<100
b.context.view_layer.update()
path=Path.home()/'RobloxUploads'/'WM02_Buttons.glb'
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
b.ops.wm.save_as_mainfile(filepath=str(root/'Buttons.blend'))
scene.render.filepath=str(root/'Front.png')
b.ops.render.render(write_still=True)
cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler()
camera.ortho_scale=146
scene.render.filepath=str(root/'Plot.png')
b.ops.render.render(write_still=True)



cam.location=(1.4,-3.6,4.5)
cam.rotation_euler=(Vector((0,0,.05))-cam.location).to_track_quat('-Z','Y').to_euler()
camera.ortho_scale=2.8
scene.render.filepath=str(root/'Button.png')
b.ops.render.render(write_still=True)
cam.location=(-9,-3,1.9)
cam.rotation_euler=(Vector((-12,-9,4.2))-cam.location).to_track_quat('-Z','Y').to_euler()
camera.type='PERSP'
camera.lens=27
fill=b.data.lights.new('Inspection light','POINT')
fill.energy=450
fill.shadow_soft_size=1.6
fixture=b.data.objects.new('Inspection light',fill)
scene.collection.objects.link(fixture)
fixture.location=(-12,-8,2)
scene.render.filepath=str(root/'Gate.png')
b.ops.render.render(write_still=True)


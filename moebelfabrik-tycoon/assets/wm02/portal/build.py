"""WM-02E independent build purchases. Run with Blender 5.1 in background."""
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
    if g in ('Gate','Slat'):stage=g
    elif g=='Roof':
        if z<5:stage='Lights'
        elif z>=6.35:stage='Fans' if y>11 else 'Skylights'
    elif g=='Plant':stage='Plants'
    elif g=='Yard' and z>1:stage='Posts'
    elif g=='Yard' and z<.03:stage='Lines'
    elif g=='Glass':stage+='Glass'
    elif g=='Hall' and c=='BE8452':stage='Trim'
    elif g=='Hall' and abs(y+12.21)<.001:stage='Safety'
    if stage not in ('Gate','Slat','Front','FrontGlass','Roof','Skylights'):return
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
def filter_part(g,c,x,y,z,w,d,h):
    if g=='Roof':
        if w==32.65 or w==3.4:return
    if classify(g,x,y)=='Front':
        if g=='Hall' and (z==2.98 or w==3.82):return
        if g=='Hall' and z==4.91:
            d=2.28
            y=-11.615
        if g=='Paint' and w==.4:
            # Front of upright is set into its boot, leaving a clear reveal.
            w=.386
            d=.86
            y=-11.37
            h=4.62
            z=2.31
        if g=='Glass':y=-10.955
    box(g,c,x,y,z,w,d,h)
campus(filter_part,post)
steel='263745'
panel='EBECE4'
def front(a,b,z0,z1):
    box('Hall',panel,(a+b)/2,-10.87,(z0+z1)/2,b-a,.26,z1-z0)
front(-9.5,-7.24,0,5.96)
front(-38.76,-14.5,0,1.3)
front(-38.76,-14.5,3.62,5.96)
edge=-38.76
for i in range(4):
    x=-30.4+4.19*i
    front(edge,x-1.82,1.3,3.62)
    edge=x+1.82
    for side in (-1,1):
        box('Hall',steel,x+side*1.825,-10.928,2.46,.142,.402,2.46)
        box('Hall',steel,x,-10.928,2.46+side*1.16,3.508,.402,.14)
    box('Hall',steel,x,-10.92,2.46,.092,.368,2.18)
front(edge,-14.5,1.3,3.62)
# Actual apertures through the roof membrane and steel curb.
def roof(l,r,b,t):
    box('Roof','819298',(l+r)/2,(b+t)/2,6.08,r-l,t-b,.24)
lo=-11.36
for y in (-4.2,5.25):
    roof(-39.325,-6.675,lo,y-3.68)
    lo=y+3.68
    left=-39.325
    for x in (-33,-23,-13):
        roof(left,x-1.52,y-3.68,y+3.68)
        left=x+1.52
        for sign in (-1,1):
            box('Roof',steel,x+sign*1.61,y,6.36,.18,7.72,.32)
            box('Roof',steel,x,y+sign*3.77,6.36,3.04,.18,.32)
    roof(left,-6.675,y-3.68,y+3.68)
roof(-39.325,-6.675,lo,15.36)
# Tracks bend through a quarter circle with 320 mm centreline radius.
for side in (-1,1):
    x=-12+side*2.559
    box('Gate','3C515D',x,-10.15,2.18,.118,.145,4.36)
    box('Gate','3C515D',x,-7.245,4.68,.118,5.17,.145)
    for i in range(9):
        t=i*tau/32
        box('Gate','3C515D',x,-9.83-.32*cos(t),4.36+.32*sin(t),.116,.143,.143)
    for z in (.5,2.1,3.9):
        box('Gate','819298',x,-10.48,z,.116,.525,.097)
    for y in (-9.4,-5.22):
        box('Gate','819298',x,y,5.34,.087,.13,1.19)
# Origin is the centre of one upright 580 mm pitch panel.
box('Slat','CCD4CE',0,0,0,4.984,.068,.554)
box('Slat','819298',0,0,.273,4.974,.035,.034)
box('Slat','819298',0,-.038,-.18,4.94,.014,.026)
for x in (-1.6,0,1.6):
    box('Slat','3C515D',x,.04,0,.084,.026,.26)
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
assert set(k.split('_')[0] for k in report)==set('Front FrontGlass Roof Skylights Gate Slat'.split())
assert len(report)<100
b.context.view_layer.update()
path=Path.home()/'RobloxUploads'/'WM02_Portal.glb'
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
# Camera-only assembly preview. Preserve the exported reference origin.
for obj in list(b.data.collections['Slat'].objects):
    for i in range(1,8):
        copy=obj.copy()
        b.data.collections['Slat'].objects.link(copy)
        copy.location+=Vector((-12,-10.15,.29+i*.58))
    obj.location+=Vector((-12,-10.15,.29))
glass=b.data.materials['749DAC'].node_tree.nodes.get('Principled BSDF')
glass.inputs['Alpha'].default_value=.28
camera=b.data.cameras.new('View')
cam=b.data.objects.new('View',camera)
scene.collection.objects.link(cam)
scene.camera=cam
camera.type='ORTHO'
cam.location=(-1,-72,34)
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
b.ops.wm.save_as_mainfile(filepath=str(root/'Portal.blend'))
scene.render.filepath=str(root/'Front.png')
b.ops.render.render(write_still=True)

cam.location=(-16,-29,3.4)
cam.rotation_euler=(Vector((-16,-10,2.4))-cam.location).to_track_quat('-Z','Y').to_euler()
camera.ortho_scale=18
scene.render.filepath=str(root/'Portal.png')
b.ops.render.render(write_still=True)
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=str(path))
assert len(b.data.objects)==len(report)
for o in b.data.objects:
    r=report[o.name]
    assert (o.location-Vector(r['center'])).length<.0002
    assert (o.dimensions-Vector(r['size'])).length<.0002
print('Roundtrip PASSED')

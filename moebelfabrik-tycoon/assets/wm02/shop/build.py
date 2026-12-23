"""WM-02D timber shop. Run with Blender 5.1 in background."""
import bpy as b, sys, json, struct, hashlib
from pathlib import Path
from math import sin,cos,tau
from mathutils import Vector
from collections import defaultdict
root=Path(__file__).parent
assert b.app.background
b.ops.wm.read_factory_settings(use_empty=True)
scene=b.context.scene
scene.unit_settings.system='METRIC'
groups=defaultdict(lambda:[[],[]])
def prism(g,c,x,y,z,h,points):
    stage=g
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
hulls=[]
def collider(x,y,w,d,h,bottom=0):
    hulls.append([x,y,w,d,h,bottom])
def solid(g,c,x,y,z,w,d,h):
    box(g,c,x,y,z,w,d,h)
    collider(x,y,w,d,h,z-h/2)
steel='374853'; dark='202D38'; zinc='91A1A7'; ivory='F8F3DE'; wall='DAE1DD'
oak='E3B372'; grain='AB6F41'; orange='E36124'; gold='FFC132'; light='FFF6CC'
def logo(x,y,z,k):
    for j in (-1,0,1):
        box('Brand',ivory,x,y,z+j*.62*k,2.8*k,.08,.44*k)
    for j in (-1,1):
        box('Brand',dark,x+j*.82*k,y-.06,z,.16*k,.055,1.8*k)
# Reuse the WM01 ground slab and leave the entrance threshold flush.
for sign in (-1,1):
    x=25+sign*14.35
    solid('Walls',wall,x,20,3.7,.3,32,7.4)
    for y in range(5,36,5):
        box('Walls',steel,x,y,3.7,.54,.24,7.4)
    for z,col in ((.33,steel),(4.5,orange)):
        box('Walls',col,x,20,z,.36,32,.46)
    middle=25+sign*8.75
    solid('Glass','56849A',middle,4,3.1,11.5,.18,6.2)
    for i in range(6):
        box('Frame',dark,25+sign*(3.08+2.25*i),4,3.1,.16,.4,6.2)
    for z in (.22,2.95,5.93):
        box('Frame',zinc,middle,4,z,11.5,.46,.18)
    post('Frame',steel,25+sign*3.4,.15,1.73,.14,3.46)
    collider(25+sign*3.4,.15,.28,.28,3.46)
solid('Walls',wall,25,35.85,3.7,28.4,.3,7.4)
for i in range(11):
    box('Frame',grain,31+i*.8,3.25,2.97,.32,.94,5.94)
collider(35,3.25,8.35,.94,5.94)
solid('Frame',orange,25,3.9,6.7,29,1,1.4)
solid('Frame',orange,25,1.9,3.58,8.4,4.68,.4)
solid('Brand',orange,25,2.25,6.38,7.2,.62,5.2)
logo(25,1.88,6.38,1.88)
solid('Roof',ivory,25,19,7.61,29.3,35,.42)
box('Roof',dark,25,20,7.86,28.9,32,.08)
for x in (23,27):
    box('Lights',light,x,1.9,3.34,1.6,.38,.09)
for y in (7,13,19,25,31):
    box('Roof',steel,25,y,7.14,28.5,.22,.52)
    for x in (14,19.5,25,30.5,36):
        for dx in (-1.35,1.35):
            box('Lights',steel,x+dx,y,6.42,.054,.054,.95)
        box('Lights',steel,x,y,5.94,3.55,.55,.16)
        box('Lights',light,x,y,5.82,3.38,.47,.09)
# Two register lanes and a suspended beacon.
solid('Till',orange,25,10,.54,5,1.1,1.08)
box('Till',dark,25,10,1.035,5.12,1.19,.1)
box('Till',steel,25,10,.109,5.05,1.14,.18)
logo(25,9.403,.59,.36)
for side in (-1,1):
    x=25+side*1.52
    box('Till',steel,x,10,1.29,.12,.17,.42)
    box('Till',dark,x,10,1.53,.81,.16,.53)
    box('Till','61D5D0',x,9.91,1.53,.725,.026,.434)
    box('Till',ivory,x+.55,9.7,1.19,.21,.33,.23)
    box('Till',dark,x+.55,9.7,1.31,.16,.25,.027)
    box('Till',dark,25+side*1.1,10,5.53,.05,.05,3.75)
box('Till',orange,25,10,3.31,3.4,.28,1.22)
logo(25,9.82,3.31,.52)
for x in (21.5,28.5):
    box('Path',orange,x,10,.009,.12,12,.018)
# Each gondola has two independent runs with a cross-aisle at y=23.
for i,x in enumerate((14.5,20,30,35.5)):
    for y in (18,28):
        collider(x,y,1.7,6.16,3.72)
        for side in (-1,1):
            for j in (-3,0,3):
                box('Rack',steel,x+side*.78,y+j,1.85,.13,.14,3.7)
            box('Rack',gold,x+side*.78,y-3,.35,.15,.16,.7)
        for k in range(4):
            z=.18+k*1.02
            box('Rack',orange,x,y,z,1.65,6,.16)
            box('Rack',grain,x,y,z+.099,1.51,5.95,.04)
            for s in (-1,1):
                for flank in (-1,1):
                    box('Rack',ivory,x+flank*.83,y+s*1.5,z,.025,.5,.113)
                if k==3:continue
                yy=y+s*1.5
                count=3+(i+k+(s>0))%3
                for m in range(count):
                    box('Wood',[oak,'D09A58','EBC792'][(i+m+k)%3],x,yy,z+.20+.138*m,1.35,2.68,.126)
                for shift in (-.81,.81):
                    box('Strap',dark,x,yy+shift,z+.135+.069*count,1.38,.067,.138*count)
        box('Rack',steel,x,y-3.04,3.72,1.66,.15,.95)
        logo(x,y-3.17,3.72,.39)
box('Brand',orange,25,35.58,3.53,28.3,.24,2.9)
logo(25,35.37,3.53,1.23)
for x in (16,20,30,34):
    solid('Display',steel,x,34.96,.28,3,1.2,.56)
    for i in range(9):
        box('Display',[grain,oak,'C59460'][i%3],x+(i-4)*.31,34.9,2.29,.285,.46,3.46)
# Verify continuous walking routes while ignoring overhead geometry.
for x in (25,17,26,32.75):
    for j in range(336):
        y=j/10
        if x==25 and y>8.5:break
        if x!=25 and y<13:continue
        for X,Y,W,D,H,Z in hulls:
            assert Z>=2.4 or abs(x-X)>W/2+.5 or abs(y-Y)>D/2+.5
(root/'collisions.json').write_text(json.dumps(hulls,indent=2))
def color(hexcode):
    return [((int(hexcode[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4)]+[1]
report={}
for key,(v,f) in sorted(groups.items()):
    group,hexcode=key.split('_')
    low,high=([fn(a) for a in zip(*v)] for fn in (min,max))
    assert -50<=low[0]<high[0]<=50 and -45<=low[1]<high[1]<=45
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
    if hexcode==light:
        bs=mat.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Emission Color'].default_value=color(hexcode)
        bs.inputs['Emission Strength'].default_value=5
    mesh.materials.append(mat)
    if group not in b.data.collections:
        scene.collection.children.link(b.data.collections.new(group))
    obj=b.data.objects.new(key,mesh)
    obj.location=mid
    b.data.collections[group].objects.link(obj)
    mesh.calc_loop_triangles()
    assert len(mesh.loop_triangles)<20000
    report[key]=dict(center=list(mid),size=list(Vector(high)-Vector(low)),triangles=len(mesh.loop_triangles))
assert len(report)<100
b.context.view_layer.update()
path=Path.home()/'RobloxUploads'/'WM02_Shop.glb'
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
cam.location=(42,-43,12)
cam.rotation_euler=(Vector((25,6,3))-cam.location).to_track_quat('-Z','Y').to_euler()
camera.ortho_scale=43
scene.world=b.data.worlds.new('Studio')
scene.world.color=(.5,.57,.65)
sun=b.data.lights.new('Sun','SUN');sun.energy=3
lamp=b.data.objects.new('Sun',sun)
scene.collection.objects.link(lamp);lamp.rotation_euler=(.65,.43,.2)
scene.render.engine='CYCLES';scene.cycles.samples=3
scene.render.resolution_x=850;scene.render.resolution_y=564
scene.render.resolution_percentage=100
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(root/'Shop.blend'))
scene.render.filepath=str(root/'Front.png')
b.ops.render.render(write_still=True)

camera.type='PERSP'
camera.lens=23
for i,y in enumerate((9,17,25,32)):
    fill=b.data.lights.new('Fill','AREA')
    fill.energy=950
    fill.size=12
    fixture=b.data.objects.new('Fill',fill)
    scene.collection.objects.link(fixture)
    fixture.location=(25,y,5.3)
for key,eye,aim in [('Till',(25,4.3,1.75),(25,12,1.98)),('Aisle',(17,12,1.74),(17,26,2.25))]:
    cam.location=eye
    cam.rotation_euler=(Vector(aim)-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(root/(key+'.png'))
    b.ops.render.render(write_still=True)


"""Blender 5.1 background build. Run layout.py first."""
import bpy as b, sys, tempfile, json, random, os
from math import *
from mathutils import Vector
from pathlib import Path
from collections import defaultdict
root=Path(__file__).parent
sys.path.insert(0,str(root))
from campus import campus,EXPANSION
from trade import trade
from town import town
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene
sc.unit_settings.system='METRIC'
data=json.loads(Path(tempfile.gettempdir(),'wm01.json').read_text())
rng=random.Random(44)
from skyline import skyline
def level(y):return y*.028
def linear(h):
    return [((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4)]+[1]
def material(h):
    if h in b.data.materials:return b.data.materials[h]
    m=b.data.materials.new(h);m.diffuse_color=linear(h);m.use_nodes=True
    shader=m.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=m.diffuse_color
    shader.inputs['Roughness'].default_value=.84 if h!='429DA9' else .23
    return m
def collection(name):
    if name not in b.data.collections:
        c=b.data.collections.new(name);sc.collection.children.link(c)
    return b.data.collections[name]
batches={}
def frame(label,x=0,y=0,z=0,a=0):
    global prefix,ox,oy,oz,C,S
    prefix,ox,oy,oz,C,S=label,x,y,z,cos(radians(a)),sin(radians(a))
def world(x,y,z=0):return (ox+C*x-S*y,oy+S*x+C*y,oz+z)
def poly(group,col,verts,faces):
    key=(prefix,group,col)
    if key not in batches:batches[key]=[[],[]]
    vs,fs=batches[key];idx=len(vs)
    vs.extend(world(*p) for p in verts)
    fs.extend(tuple(idx+j for j in f) for f in faces)
def prism(g,c,lo,hi):
    n=len(lo)
    poly(g,c,lo+hi,[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
def box(g,c,x,y,z,w,d,h,angle=0):
    ca,sa=cos(angle),sin(angle)
    pts=[(x+ca*u-sa*v,y+sa*u+ca*v) for u,v in [(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]]
    prism(g,c,*[[(u,v,z+s*h/2) for u,v in pts] for s in (-1,1)])
def post(g,c,x,y,z,r,h,n=10):
    prism(g,c,*[[(x+r*cos(tau*i/n),y+r*sin(tau*i/n),z+s*h/2) for i in range(n)] for s in (-1,1)])
def tile(layer,x,y):return f'{layer}_{floor(x/128)+5:02}_{floor(y/128)+4:02}'
colors=dict(Asphalt='505961',Curb='E2DDC9',Walk='ADAFA9',Yard='BBBDB7',Paving='B3A58F',Meadow='8BAC56',Shingle='B1A37E',Water='429DA9')
for g,vs,fs in data.pop('layers'):
    x,y,z=vs[0]
    frame(tile('Ground',x,y))
    poly(g,colors[g],vs,fs)
# Flat, continuous sidewalk crossings. Paint follows the grade.
for (x,y,za),(u,v,zb) in data['marks']:
    frame(tile('Street',x,y))
    a=atan2(v-y,u-x)
    poly('Stripe','F8EFCD',[(p-s*.065*sin(a),q+s*.065*cos(a),z+.025) for p,q,z,s in [(x,y,za,-1),(u,v,zb,-1),(u,v,zb,1),(x,y,za,1)]],[(0,1,2,3)])
for x,y,z,a in data['lights']:
    frame(tile('Street',x,y),x,y,z,degrees(a))
    post('Light','324655',0,0,3.52,.092,7.26,8)
    post('Light','536474',0,0,.39,.19,.91,8)
    box('Light','324655',.61,0,7.08,1.34,.14,.15)
    box('Light','536474',1.31,0,7.05,.95,.43,.18)
    box('Light','FFF4CA',1.31,0,6.94,.83,.37,.07)
for i,(k,x,y,a) in enumerate(data['sites']):
    frame(f'Village{i:02}',x,y,level(y),a)
    town(box,post,poly,k,i+9)
data['expansion']=EXPANSION
data['sockets']={}
for name,x,y,a in data['lots']:
    frame(name,x,y,level(y),a)
    if name in ('Dealer','Market'):
        bays=trade(box,post,name)
        data['sockets'][name]=dict(bays=[world(*p) for p in bays])
    else:
        campus(box,post)
        data['sockets'][name]=dict(gate=world(24,-45),door=world(-12,-11),quad=world(-19,-15),saw=world(-36,-6),dock=world(24,-30),spawn=world(-12,-16))
def tuft(g,c,x,y,z,r,h,n=7,top=.12):
    a=rng.random()*tau
    prism(g,c,*[[(x+r*k*cos(a+tau*i/n),y+r*k*sin(a+tau*i/n),z+dz) for i in range(n)] for k,dz in [(1,0),(top,h)]])
for x,y,z,size,pine in data['trees']:
    frame(tile('Flora',x,y),x,y,z)
    post('Bark','654E3D',0,0,size*.19-1,size*.035,size*.5+2,6)
    if pine:
        for i,col in enumerate(('284F46','366853','477E59')):
            tuft('Fir',col,0,0,size*(.21+.215*i),size*(.247-.055*i),size*.366,7,.035)
    else:
        col=rng.choice([('538346','7AA242'),('6C933E','A4BA4E'),('41704A','61934A'),('AD672D','DB9B36')])
        for i in range(3):
            u,v=size*(i-1)*.153,size*(i%2-.5)*.165
            w=size*(.35+.13*(i%2));r=size*.21
            tuft('Leaf',col[0],u,v,w,r,.26*size,7,.89)
            tuft('Leaf',col[1],u,v,w+.26*size,r*.9,.14*size,7,.39)
for x,y,z,r in data['rocks']:
    frame(tile('Flora',x,y),x,y,z)
    tuft('Stone','847E72',0,0,-r*.55,r,1.03*r,6,.58)
for x,y,z,k in data['details']:
    frame(tile('Understory',x,y),x,y,z,rng.uniform(0,360))
    if k<6:
        shade=rng.choice([('477640','6B963F'),('527940','8AAD48'),('446E4A','628B4A'),('749237','A9B84C')])
        for i in range(3):
            r=rng.uniform(.36,.79) if i!=1 else rng.uniform(.72,1.04)
            tuft('Scrub',shade[i%2],.70*(i-1),rng.uniform(-.26,.26),-.27,r,r*1.35,6,.46)
    elif k<8:
        for i in range(3):
            r=rng.uniform(.17,.43) if i else rng.uniform(.45,.87)
            tuft('Boulder',rng.choice(['969486','979991','AEAC99']),i*.54-.4,rng.uniform(-.4,.4),-.22,r,r*.99,6,.57)
    else:
        for j in range(13):
            u,v=rng.uniform(-1.2,1.2),rng.uniform(-.64,.64)
            poly('Grass',rng.choice(['AFBF51','648734','C4C773']),[(u-.09,v,-.09),(u+.09,v,-.09),(u+.14,v+.07,rng.uniform(.2,.52))],[(0,1,2)])
skyline(frame,box,post)
# Recenter each material tile to retain local precision on import.
for (zone,g,col),(verts,faces) in batches.items():
    center=tuple((min(v)+max(v))/2 for v in zip(*verts))
    mesh=b.data.meshes.new(g)
    mesh.from_pydata([(x-center[0],y-center[1],z-center[2]) for x,y,z in verts],[],faces)
    mesh.update()
    assert not mesh.validate(),(zone,g,col)
    mesh.materials.append(material(col))
    if g=='Meadow':
        attrib=mesh.color_attributes.new(name='Pasture',type='FLOAT_COLOR',domain='POINT')
        for i,(x,y,z) in enumerate(verts):
            wave=.5+.19*sin(x*.14+cos(y*.04))+.15*cos(y*.23+x*.06)+.16*sin(x*.053-y*.063)
            attrib.data[i].color=(.54+wave*.71,.65+wave*.54,.64+wave*.50,1)
        mat=mesh.materials[0]
        nodes=mat.node_tree.nodes
        if not nodes.get('Grass tone'):
            vc=nodes.new('ShaderNodeVertexColor');vc.layer_name='Pasture';vc.name='Grass tone'
            mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY'
            mix.inputs[0].default_value=1;mix.inputs[1].default_value=mat.diffuse_color
            mat.node_tree.links.new(vc.outputs[0],mix.inputs[2])
            mat.node_tree.links.new(mix.outputs[0],nodes.get('Principled BSDF').inputs['Base Color'])
    o=b.data.objects.new(f'{zone}_{g}_{col}',mesh);collection(zone).objects.link(o);o.location=center
batches.clear()
# Use the approved production assets with their original material slots and packed maps.
for path,key,dx,dy in [('05-fleet/ATV.blend','ATV',-19,-15),('03-line/Line.blend','Cut0',-36,-6)]:
    with b.data.libraries.load(str(root.parent/'art-study'/path),link=False) as (src,dst):
        dst.objects=[n for n in src.objects if n.startswith(key)]
    for obj in dst.objects:
        if obj.type!='MESH':continue
        from mathutils import Matrix
        for name,x,y,a in data['lots'][:6]:
            cp=obj.copy();cp.animation_data_clear()
            cp.name=name+'_'+obj.name
            collection(name+'_'+key).objects.link(cp)
            cp.matrix_world=Matrix.Translation((x,y,level(y))) @ Matrix.Rotation(radians(a),4,'Z') @ Matrix.Translation((dx,dy,0)) @ obj.matrix_world
sc.frame_set(13)
b.context.view_layer.update()
for o in sc.objects:
    if o.type=='MESH':
        o.data.calc_loop_triangles()
        assert 0<len(o.data.loop_triangles)<=20000,(o.name,len(o.data.loop_triangles))
        assert max(o.dimensions)<225,(o.name,list(o.dimensions))
print('Geometry',len(sc.objects),sum(len(o.data.loop_triangles) for o in sc.objects))
(root/'network.json').write_text(json.dumps(data,indent=2))
sc.world=b.data.worlds.new('Alpine sky');sc.world.use_nodes=True
bg=sc.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.69,.83,1,1);bg.inputs[1].default_value=.74
sun=b.data.lights.new('September','SUN');sun.energy=3.0;sun.angle=.11;sun.color=(1,.899,.765)
light=b.data.objects.new('Sun',sun);sc.collection.objects.link(light)
light.rotation_euler=(radians(27),radians(-31),radians(-18))
sc.render.engine='CYCLES';sc.cycles.samples=4;sc.cycles.use_denoising=True;sc.cycles.max_bounces=2
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.render.resolution_percentage=100
def cam(name,pos,target,width=0,lens=34):
    d=b.data.cameras.new(name);o=b.data.objects.new(name,d);collection('Views').objects.link(o)
    d.clip_end=4000;d.clip_start=.05;d.lens=lens
    if width:d.type='ORTHO';d.ortho_scale=width
    o.location=pos;o.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    return o
sc.camera=cam('Valley',(38,-853,1140),(0,14,0),895)
cam('Plan',(0,50,1350),(0,50,0),1410)
cam('Skyline',(-110,-316,86),(46,251,40),0,32)
cam('West',(-142,-2,99),(-181,106,3),168)
cam('Street',(-169,57,3.55),(-175,28,2.1),0,26)
cam('Ride',(-175,29,5.25),(-166,70,6),0,29)
cam('Workshop',(-185,85,7.8),(-202,111,6.6),0,25)
cam('Center',(-48,-24,8),(10,-10,5),0,29)
cam('Commerce',(-219,-111,48),(-335,-55,-1),158)
cam('Showroom',(362,36,55),(308,156,4),158)
for screen in b.data.screens:
    for ar in screen.areas:
        if ar.type=='VIEW_3D':
            v=ar.spaces.active;v.clip_end=4500;v.clip_start=.08
            v.shading.color_type='MATERIAL';v.overlay.show_overlays=False
            v.region_3d.view_distance=805;v.region_3d.view_location=(0,0,0)
            v.region_3d.view_rotation=sc.camera.rotation_euler.to_quaternion()
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(root/'Werkstueck.blend'),compress=True)



"""Test scenes and views. bash run.sh render.py <closed bend load player side rear cab open icon>"""
import sys, bpy, json, math; sys.dont_write_bytecode=True
from pathlib import Path
from mathutils import Vector as V, Matrix as M
ME=Path(__file__).resolve().parent; OP=ME.parents[1]; rd=lambda p: json.loads(Path(p).read_text(encoding='utf8'))
MT,ML=rd(ME/'manifest-tractor.json'),rd(ME/'manifest-trailer.json'); I=M.Identity(4)
lin=lambda c:[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in[q/255 for q in c]]
mats={}; cache={}
def mat(n,c,t=0,kind='',r=.55):
    if n in mats: return mats[n]
    m=mats[n]=bpy.data.materials.new(n); m.use_nodes=True; p=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=(*lin(c),1); p.inputs['Roughness'].default_value=.1 if t else r; p.inputs['Alpha'].default_value=1-t; p.inputs['Metallic'].default_value=.5 if kind=='Metal' else 0
    if t:                      # the game hides back faces, so a pane counts once
        g=m.node_tree.nodes.new('ShaderNodeNewGeometry'); q=m.node_tree.nodes.new('ShaderNodeMath'); q.operation='MULTIPLY_ADD'; q.inputs[1].default_value=t-1; q.inputs[2].default_value=1-t
        m.node_tree.links.new(g.outputs['Backfacing'],q.inputs[0]); m.node_tree.links.new(q.outputs[0],p.inputs['Alpha']); p.inputs['Specular IOR Level'].default_value=.2
    if kind=='Neon': p.inputs['Emission Color'].default_value=(*lin(c),1); p.inputs['Emission Strength'].default_value=.5
    return m
def unit(f,m,X=I,keep=lambda n:True):
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(ME/f'{f}.glb')); bpy.context.view_layer.update(); out={}
    for o in set(bpy.data.objects)-before:
        n=o.name.split('.')[0]
        if o.type!='MESH' or not keep(n): bpy.data.objects.remove(o); continue
        e=m['objects'][n]; o.data.materials.clear(); o.data.materials.append(mat(n.split('_')[-1]+('G' if e['transparency'] else ''),e['color'],e['transparency'],e['material'])); o.matrix_world=X@o.matrix_world; out[n]=o
    return out
T=lambda x,y,r=0,z=0: M.Translation((x,y,z))@M.Rotation(math.radians(r),4,'Z')
def coupled(a,X=I):
    "Matrix of the trailer behind a tractor at X, bent by a degrees"
    return X@M.Translation(MT['kingpin']['point'])@M.Rotation(math.radians(a),4,'Z')@M.Translation(-V(ML['kingpin']['point']))
def wing(e,deg): p=M.Translation(e['point']); return p@M.Rotation(math.radians(deg),4,V(e['axis']))@p.inverted()
def library(path,test):
    "Read-only copies of meshes from an older .blend"
    with bpy.data.libraries.load(str(path)) as (a,b): b.objects=[n for n in a.objects if test(n)]
    return [o for o in b.objects if o and o.type=='MESH']
SRC=[(OP/'truck/Goods4.blend',OP/'truck/manifest-goods4.json'),(OP/'line-c/Goods3.blend',OP/'line-c/manifest-goods3.json'),(OP/'r2vehicles/Goods5.blend',OP/'r2vehicles/manifest-goods5.json')]
def goods(kind,X):
    if kind not in cache:
        f,c=next((f,rd(m)['cells'][kind]) for f,m in SRC if kind in rd(m)['cells']); off=V(c['origin']); cache[kind]=(library(f,lambda n:n.rsplit('_',1)[0]==kind),off,max(c['size'][:2]))
    obs,off,w=cache[kind]; r=[]
    for q in obs:
        n=q.copy(); bpy.context.scene.collection.objects.link(n); h=q.name.split('_')[-1][:6]; n.matrix_world=X@M.Scale(min(1,.29/w),4)@M.Translation(-off)@M.LocRotScale(q.location,q.rotation_euler,q.scale); r.append(n)
        n.data=q.data.copy(); n.data.materials.clear(); n.data.materials.append(mat(h,[int(h[i:i+2],16) for i in(0,2,4)]))
    return r
spot=lambda e,X=I: X@M.Translation(e['point'])@M.Rotation(math.radians(e['yaw']),4,'Z')
def boxes(seat=None):
    if seat:
        x,y,z=seat; o=[((0,0,.33),(.56,.27,.56),'sh'),((0,0,.785),(.32,.32,.33),'sk')]
        for s in(-1,1): o+=[((s*.14,-.20,.085),(.26,.50,.17),'tr'),((s*.14,-.40,-.09),(.24,.17,.30),'tr'),((s*.42,-.12,.45),(.27,.30,.27),'sh'),((s*.36,-.34,.40),(.20,.30,.18),'sk')]
        return [(V(c)+V((x,y,z)),d,k) for c,d,k in o]
    o=[((0,0,.84),(.56,.28,.56),'sh'),((0,0,1.31),(.33,.33,.34),'sk')]
    for s in(-1,1): o+=[((s*.14,0,.28),(.27,.27,.56),'tr'),((s*.42,0,.84),(.27,.27,.56),'sk')]
    return [(V(c),d,k) for c,d,k in o]
COLS=dict(sk=(245,205,48),sh=(235,110,50),tr=(40,52,70),s2=(60,170,110))
def person(X,seat=None,shirt='sh'):
    for c,d,k in boxes(seat):
        bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.matrix_world=X@M.Translation(c)@M.Diagonal((*d,1)); k=shirt if k=='sh' else k; o.data.materials.append(mat(k,COLS[k]))
def lift(X,h=0,load=None):
    m=rd(OP/'r2vehicles/manifest-lift.json')
    for o in library(OP/'r2vehicles/Lift.blend',lambda n:n.startswith('Lift')):
        n=o.name.split('.')[0]; e=m['objects'][n]; bpy.context.scene.collection.objects.link(o); o.matrix_world=X@M.Translation((0,0,h if n.startswith('LiftFork') else 0))@M.Translation(o.location); o.data.materials.clear(); o.data.materials.append(mat(n.split('_')[-1],e['color'],0,e['material']))
    if load:
        q=X@M.Translation((0,m['fork']['load'][1],h+m['fork']['top']-m['fork']['contact']['long']+.0005)); goods('Pallet',q)
        for l in range(3):
            for sx in(-1,1):
                for sy in(-1,1):
                    for d in(-.15,.15): goods(load,q@M.Translation((sx*.30+d,sy*.207,.148+l*.43)))
    person(X,m['anchors']['seat']['point'])
def rig(X=I,bend=0,steer=0,load=(),out=(),wings=None,people=True):
    for n,o in unit('tractor',MT,X).items():
        if 'Front_' in n: o.matrix_world=o.matrix_world@M.Rotation(math.radians(steer),4,'Z')
    if people: person(X,MT['seat']['point']); person(X,MT['mate']['point'],'s2')
    Y=coupled(bend,X); ob=unit('trailer',ML,Y,lambda n:not n.startswith('TrailerPallet') or load and int(n[13]) not in out)
    for e in ML['moving']:
        o=ob[e['mesh']]; k=e['mesh'][11]
        if wings and k in wings:
            if wings[k] is None: bpy.data.objects.remove(o)
            else: o.matrix_world=Y@wing(e,wings[k]*(-1 if k=='L' else 1))@Y.inverted()@o.matrix_world
    for e in ML['pairs'] if load else ():
        if e['pallet'] not in out:
            for s in e['slots']: goods(load[(e['pallet']-1)%len(load)],spot(ML['slots'][s-1],Y))
    return Y
def fresh(icon=False):
    bpy.ops.wm.read_factory_settings(use_empty=True); mats.clear(); cache.clear(); s=bpy.context.scene
    if not icon: bpy.ops.mesh.primitive_plane_add(size=160); bpy.context.object.data.materials.append(mat('floor',(172,178,186),r=.9))
    w=s.world=bpy.data.worlds.new('W'); w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.62,.78,1,1); bg.inputs[1].default_value=.7
    s.render.engine='CYCLES'; s.cycles.use_denoising=True; s.cycles.max_bounces=5; s.cycles.transparent_max_bounces=12; s.render.threads_mode='FIXED'; s.render.threads=4; s.render.image_settings.file_format='PNG'; return s
def shoot(s,name,eye,aim,lens,sun=-38,el=46):
    d=bpy.data.lights.new('L','SUN'); d.energy=3.0; d.angle=.1; o=bpy.data.objects.new('L',d); o.rotation_euler=(math.radians(el),0,math.radians(sun)); s.collection.objects.link(o)
    cd=bpy.data.cameras.new('C'); cd.lens=lens; cd.clip_start=.02; c=bpy.data.objects.new('C',cd); c.location=eye; c.rotation_euler=(V(aim)-V(eye)).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(c); s.camera=c
    s.cycles.samples=20; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.25; s.render.resolution_x,s.render.resolution_y=960,600
    s.render.filepath=str(ME/'views'/f'{name}.png'); bpy.ops.render.render(write_still=True)
def icon(s):
    rig(people=False); w=s.world; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.9,.95,1,1); bg.inputs[1].default_value=.75
    for rot,e,a in(((42,-18,-20),3.4,.3),((60,0,120),1.0,1)): l=bpy.data.lights.new('S','SUN'); l.energy=e; l.angle=a; o=bpy.data.objects.new('S',l); o.rotation_euler=[math.radians(q) for q in rot]; s.collection.objects.link(o)
    y,p=math.radians(40),math.radians(24); d=V((math.sin(y)*math.cos(p),-math.cos(y)*math.cos(p),math.sin(p))); q=d.to_track_quat('Z','Y'); R=q.to_matrix(); r,u=R@V((1,0,0)),R@V((0,1,0)); bpy.context.view_layer.update()
    pts=[o.matrix_world@v.co for o in bpy.data.objects if o.type=='MESH' for v in o.data.vertices]; a=[v.dot(r) for v in pts]; b=[v.dot(u) for v in pts]; dd=max(v.dot(d) for v in pts)
    cam=bpy.data.objects.new('Cam',bpy.data.cameras.new('Cam')); s.collection.objects.link(cam); s.camera=cam; cam.data.type='ORTHO'; cam.data.clip_end=1000; cam.rotation_mode='QUATERNION'; cam.rotation_quaternion=q
    cam.location=r*((max(a)+min(a))/2)+u*((max(b)+min(b))/2)+d*(dd+5); cam.data.ortho_scale=max(max(a)-min(a),max(b)-min(b))*1.06
    s.cycles.samples=24; s.render.film_transparent=True; s.render.resolution_x=s.render.resolution_y=512; s.view_settings.view_transform='Standard'; s.render.image_settings.color_mode='RGBA'; s.render.filepath=str(ME/'icon.png'); bpy.ops.render.render(write_still=True)
MIX=('ClosetCarton','TableCarton','ChairCarton')
if __name__=='__main__':
  for v in sys.argv[sys.argv.index('--')+1:]:
    s=fresh(v=='icon')
    if v=='icon': icon(s)
    if v=='closed': rig(T(0,0,-38),0,0); person(T(-3.4,-3.6)); shoot(s,v,(1.5,-13.2,2.5),(1.9,1.0,1.45),38)
    if v=='rear': rig(T(0,0,0)); person(T(2.4,9.0,-160)); shoot(s,v,(6.6,17.0,2.8),(0,5.2,1.5),40,140)
    if v=='side': rig(T(0,0,90)); person(T(3.35,-.6)); shoot(s,v,(-2.75,-19,2.0),(-2.75,0,1.55),46,-20)
    if v=='bend': rig(T(0,0,0),-45,-28); person(T(3.4,-2.6,40)); shoot(s,v,(10.5,-10.5,5.0),(2.2,2.4,1.2),36,35)
    if v=='load': rig(T(0,0,0),0,0,MIX,(2,),dict(L=95)); lift(T(ML['lift']['side']+.04+1.9,coupled(0).translation.y,-90),1.25,'TableCarton'); person(T(4.6,1.2,40)); shoot(s,v,(10.2,-3.0,3.2),(.6,4.0,1.5),32,40)
    if v=='open': rig(T(0,0,0),0,0,(),(),dict(L=None,R=None)); shoot(s,v,(7.5,-1.0,3.0),(0,4.6,1.7),36,40)
    if v=='player': rig(T(0,0,-20)); person(T(2.6,-4.2,20)); shoot(s,v,(4.4,-6.6,1.75),(0,0,1.75),24,-10)
    if v=='cab': rig(T(0,0,0)); shoot(s,v,(3.9,-7.2,2.3),(0,-1.4,1.7),40)
    if v=='front': rig(T(0,0,0)); shoot(s,v,(0,-10,1.9),(0,0,1.7),50,-25)
    if v=='coupling': rig(T(0,0,0),70); shoot(s,v,(4.2,3.4,3.4),(0,.6,1.2),32,120)

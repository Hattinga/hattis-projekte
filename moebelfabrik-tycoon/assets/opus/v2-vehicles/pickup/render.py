"""blender ... -P render.py -- <vorn hinten seite spieler kabine icon>"""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,__file__.replace('\\','/').rsplit('/',1)[0])
import bpy, json, math
from pathlib import Path
from mathutils import Vector as V, Matrix as M
here=Path(__file__).resolve().parent; man=json.loads((here/'manifest.json').read_text(encoding='utf8')); mats={}
lin=lambda c:[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in [q/255 for q in c]]
def mat(n,c,t=0,kind=''):
    if n in mats: return mats[n]
    m=mats[n]=bpy.data.materials.new(n); m.use_nodes=True; p=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=(*lin(c),1); p.inputs['Roughness'].default_value=.1 if t else .55; p.inputs['Metallic'].default_value=.4 if kind=='Metal' else 0
    if t:   # panes count once, as in the game
        g=m.node_tree.nodes.new('ShaderNodeNewGeometry'); q=m.node_tree.nodes.new('ShaderNodeMath'); q.operation='MULTIPLY_ADD'; q.inputs[1].default_value=t-1; q.inputs[2].default_value=1-t
        m.node_tree.links.new(g.outputs['Backfacing'],q.inputs[0]); m.node_tree.links.new(q.outputs[0],p.inputs['Alpha']); p.inputs['Specular IOR Level'].default_value=.2
    if kind=='Neon': p.inputs['Emission Color'].default_value=(*lin(c),1); p.inputs['Emission Strength'].default_value=.6
    return m
def cube(X,c,d,k,col):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.matrix_world=X@M.Translation(c)@M.Diagonal((*d,1)); o.data.materials.append(mat(k,col))
SH,SK,TR=('sh',(235,110,50)),('sk',(245,205,48)),('tr',(40,52,70))
def figure(X,seat=None):
    if seat:
        X=X@M.Translation(seat); L=[((0,0,.33),(.56,.27,.56),SH),((0,0,.785),(.32,.32,.33),SK)]
        for s in(-1,1): L+=[((s*.14,-.20,.085),(.26,.50,.17),TR),((s*.14,-.40,-.09),(.24,.17,.30),TR),((s*.42,-.12,.45),(.27,.30,.27),SH),((s*.36,-.34,.40),(.20,.30,.18),SK)]
    else:
        L=[((0,0,.84),(.56,.28,.56),SH),((0,0,1.31),(.33,.33,.34),SK)]
        for s in(-1,1): L+=[((s*.14,0,.28),(.27,.27,.56),TR),((s*.42,0,.84),(.27,.27,.56),SK)]
    for c,d,k in L: cube(X,V(c),d,*k)
def car(X=M.Identity(4),paint=None,people=True,load=True,steer=0,gate=0):
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(here/'Pickup.glb')); bpy.context.view_layer.update()
    for o in set(bpy.data.objects)-before:
        n=o.name.split('.')[0]; e=man['objects'][n]; Y=o.matrix_world.copy()
        if 'Front_' in n: Y=Y@M.Rotation(math.radians(steer),4,'Z')
        if n.startswith('PickupGate') and gate: g=man['moving']['PickupGate']; p=V(g['pivot']); Y=M.Translation(p)@M.Rotation(math.radians(gate),4,V(g['axis']))@M.Translation(-p)@Y
        o.matrix_world=X@Y; o.data.materials.clear(); o.data.materials.append(mat(n.split('_')[1],paint if paint and n.endswith('_3855FA') else e['color'],e['transparency'],e['material']))
    if people: figure(X,man['seat']['point']); figure(X,man['mate']['point'])
    if load:
        for i,s in enumerate(man['slots']): cube(X,V(s['point'])+V((0,0,.18)),(.36,.36,.36),*(('c1',(222,170,110)) if i%3 else ('c2',(220,60,50))))
T=lambda x,y,r=0: M.Translation((x,y,0))@M.Rotation(math.radians(r),4,'Z')
def scene(world=.7):
    bpy.ops.wm.read_factory_settings(use_empty=True); mats.clear(); s=bpy.context.scene
    w=s.world=bpy.data.worlds.new('W'); w.use_nodes=True; b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); b.inputs[0].default_value=(.62,.78,1,1); b.inputs[1].default_value=world
    s.render.engine='CYCLES'; s.cycles.samples=20; s.cycles.use_denoising=True; s.cycles.max_bounces=5; s.cycles.transparent_max_bounces=12; s.render.threads_mode='FIXED'; s.render.threads=4
    s.render.image_settings.file_format='PNG'; return s
def sun(rot,e,a):
    l=bpy.data.lights.new('L','SUN'); l.energy=e; l.angle=a; o=bpy.data.objects.new('L',l); o.rotation_euler=[math.radians(x) for x in rot]; bpy.context.scene.collection.objects.link(o)
def shoot(s,name,eye,aim,lens,az=-38):
    bpy.ops.mesh.primitive_plane_add(size=120); bpy.context.object.data.materials.append(mat('floor',(172,178,186)))
    sun((46,0,az),3,.1); cd=bpy.data.cameras.new('C'); cd.lens=lens; c=bpy.data.objects.new('C',cd); c.location=eye; c.rotation_euler=(V(aim)-V(eye)).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(c); s.camera=c
    s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.25; s.render.resolution_x,s.render.resolution_y=(960,640) if name=='rot' else (960,600)
    s.render.filepath=str(here/'views'/f'{name}.png'); bpy.ops.render.render(write_still=True)
for v in sys.argv[sys.argv.index('--')+1:]:
    s=scene()
    if v=='vorn': car(T(0,0,40),steer=-18,load=False); figure(T(-2.9,-.6,10)); shoot(s,v,(0,-10,2.2),(-.15,0,.95),50)
    if v=='hinten': car(T(0,0,145),gate=90); figure(T(-3.2,.2,-20)); shoot(s,v,(0,-10,3.4),(-.1,0,.85),48)
    if v=='seite': car(T(0,0,90)); figure(T(-3.55,-.4,0)); shoot(s,v,(-.2,-13,1.5),(-.2,0,1.0),62)
    if v=='spieler': car(T(0,0,28),load=False); figure(T(-2.75,-.2,0)); shoot(s,v,(-.4,-6.9,1.45),(-.25,0,1.1),30)
    if v=='kabine': car(T(0,0,0),load=False); shoot(s,v,(1.6,-5.2,2.6),(0,-.6,1.35),55)
    if v=='icon':
        s=scene(.75); car(people=False,load=False); s.render.film_transparent=True; s.view_settings.view_transform='Standard'; s.render.image_settings.color_mode='RGBA'
        m=mats['83B4CB'].node_tree; [m.links.remove(l) for l in list(m.links) if l.to_socket.name=='Alpha']; next(n for n in m.nodes if n.type=='BSDF_PRINCIPLED').inputs['Alpha'].default_value=.45
        sun((42,-18,-20),3.4,.3); sun((60,0,120),1.0,1)
        s.render.resolution_x=s.render.resolution_y=512; y,p=math.radians(145),math.radians(30); d=V((math.sin(y)*math.cos(p),-math.cos(y)*math.cos(p),math.sin(p))); q=d.to_track_quat('Z','Y'); r,u=q@V((1,0,0)),q@V((0,1,0))
        bpy.context.view_layer.update(); pts=[o.matrix_world@k.co for o in s.objects if o.type=='MESH' for k in o.data.vertices]; a=[k.dot(r) for k in pts]; b=[k.dot(u) for k in pts]
        cd=bpy.data.cameras.new('C'); cd.type='ORTHO'; cd.ortho_scale=max(max(a)-min(a),max(b)-min(b))*1.06; c=bpy.data.objects.new('C',cd); c.rotation_mode='QUATERNION'; c.rotation_quaternion=q; c.location=r*(max(a)+min(a))/2+u*(max(b)+min(b))/2+d*20; s.collection.objects.link(c); s.camera=c
        s.render.filepath=str(here/'icon.png'); bpy.ops.render.render(write_still=True)
    if v=='heck': car(T(0,0,158),load=False,people=False); shoot(s,v,(0,-9,1.9),(0,0,1.05),45)
    if v=='front': car(T(0,0,12),load=False,people=False); shoot(s,v,(0,-8,1.7),(0,0,1.1),52)
    if v=='rot':
        import numpy as np
        man_pts=[((1.10,-1.8,.5),(356,312)),((1.10,1.8,.5),(576,303)),((1.0,-1.8,0),(352,372)),((1.0,1.8,0),(566,349)),((-.965,-1.8,0),(155,361)),((.95,2.6,1.52),(603,195)),((.80,.93,2.17),(497,133)),((.93,-2.55,1.38),(303,199)),((1.1,-1.8,1.0),(347,253)),((1.0,1.8,1.0),(563,256)),((.6,-2.85,.93),(243,262))]
        def proj(q):
            e=V(q[:3]); a=V(q[3:6]); Q=(a-e).to_track_quat('-Z','Y').to_matrix().transposed(); r=[]
            for p,(u,w) in man_pts: c=Q@(V(p)-e); r+=[339+q[6]*1000*c.x/-c.z-u,226-q[6]*1000*c.y/-c.z-w]
            return np.array(r+[(q[6]-1.25)*400])
        q=np.array([4.5,-8.,1.3,.2,-.3,1.,1.]); lam=1.
        for _ in range(200):
            r=proj(q); J=np.array([(proj(q+np.eye(7)[i]*1e-4)-r)/1e-4 for i in range(7)]).T; n=q-np.linalg.solve(J.T@J+lam*np.eye(7),J.T@r)
            if (proj(n)**2).sum()<(r**2).sum(): q=n; lam*=.5
            else: lam*=4
        print('camera',q.round(2),'rms px',round(float(np.sqrt((proj(q)**2).mean())),1))
        car(paint=(178,20,34),people=False,load=False,steer=-20); shoot(s,v,tuple(q[:3]),tuple(q[3:6]),float(q[6])*1000*36/678,20)

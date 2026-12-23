"""Icons in icons/. Light, camera and framing copied from ../r2vehicles/icons.py.  bash run.sh icons.py"""
import bpy, sys, os, math, json
from mathutils import Vector, Matrix
HERE=os.path.dirname(os.path.abspath(__file__)); UP=os.path.expanduser('~/RobloxUploads/')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; groups={}; HOT=GHOST=None
rd=lambda *p: json.load(open(os.path.join(HERE,*p),encoding='utf8'))
def add(f,M,name,keep):
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=UP+f+'.glb')
    for o in set(bpy.data.objects)-before:
        n=o.name.split('.')[0]; g=n.rsplit('_',1)[0]; o.hide_render=True
        if o.type!='MESH' or not keep(g): continue
        e=M[n]; groups.setdefault(name(g),[]).append(o); m=bpy.data.materials.new(n); m.use_nodes=True; b=next(q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED')
        lin=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in(q/255 for q in e['color'])]; b.inputs['Base Color'].default_value=(*lin,1); b.inputs['Roughness'].default_value=.6
        if e['transparency']: b.inputs['Alpha'].default_value=.45   # panes stay readable at 64 px
        o.data.materials.clear(); o.data.materials.append(m)
G6,G4=rd('manifest-goods6.json'),rd('../truck/manifest-goods4.json')
add('OP_Goods6',G6['objects'],lambda g:g,lambda g:True); add('OP_Goods4',G4['objects'],lambda g:g,lambda g:g=='Pallet')
bpy.context.view_layer.update(); W=groups['MixedPallet']=[]; pal=Vector(G4['cells']['Pallet']['origin'])
def put(g,org,d,s=1):
    for o in groups[g]: n=o.copy(); sc.collection.objects.link(n); n.matrix_world=Matrix.Translation(d)@Matrix.Scale(s,4)@Matrix.Translation(-Vector(org))@o.matrix_world; W.append(n)
put('Pallet',pal,Vector())                                                          # 24 units, places as onPallet in wm02-quad.luau, layers resting on each other
for n in range(12):
    g=('SofaCarton','VitrineCarton')[(n+n//4)%2]; c=G6['cells'][g]; f=.29/c['size'][0]
    for d in(-.16,.16): put(g,c['origin'],Vector(((n%2-.5)*.61+d,(n//2%2-.5)*.4,.1457+n//4*(c['size'][2]*f+.0005))),f)
def flat(name,rgb):
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*rgb,1); b.inputs['Roughness'].default_value=.8
    return m
cam=bpy.data.objects.new('Cam',bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'; cam.data.clip_end=1000; cam.data.clip_start=-500
def sun(rot,e,ang):
    l=bpy.data.lights.new('S','SUN'); l.energy=e; l.angle=ang; o=bpy.data.objects.new('S',l); o.rotation_euler=rot; sc.collection.objects.link(o)
sun((math.radians(42),math.radians(-18),math.radians(-20)),3.4,.3); sun((math.radians(60),0,math.radians(120)),1.0,1)
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True
bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.9,.95,1,1); bg.inputs[1].default_value=.75
sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True; sc.cycles.max_bounces=4
sc.render.threads_mode='FIXED'; sc.render.threads=2; sc.render.film_transparent=True; sc.render.resolution_x=sc.render.resolution_y=256
sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
def shot(name,show,yaw=-35,pitch=30,ghost=(),box=None,hot=False,zoom=1.0):
    objs=[o for g in show for o in groups.get(g,[])]
    if not objs: print('SKIP',name); return
    ghosts=[o for g in ghost for o in groups.get(g,[])]
    tmp=[]
    def inst(o,mat):
        d=o.data.copy(); n=bpy.data.objects.new('t',d); n.matrix_world=o.matrix_world.copy(); sc.collection.objects.link(n); tmp.append(n)
        if mat: d.materials.clear(); d.materials.append(mat)
        if box:
            import bmesh
            b=bmesh.new(); b.from_mesh(d); mw=n.matrix_world; lo,hi=box
            inv=mw.inverted()
            for i in range(3):
                for val,s in((lo[i],-1),(hi[i],1)):
                    co=Vector((0,0,0)); co[i]=val; no=Vector((0,0,0)); no[i]=s
                    bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=inv@co,plane_no=(mw.to_3x3().transposed()@no).normalized(),clear_outer=True)
            b.to_mesh(d); b.free()
        return n
    main=[inst(o,HOT if hot else None) for o in objs]; back=[inst(o,GHOST) for o in ghosts]
    bpy.context.view_layer.update()
    y,p=math.radians(yaw),math.radians(pitch)
    d=Vector((math.sin(y)*math.cos(p),-math.cos(y)*math.cos(p),math.sin(p)))
    q=d.to_track_quat('Z','Y'); R=q.to_matrix(); r,u=R@Vector((1,0,0)),R@Vector((0,1,0))
    pts=[n.matrix_world@v.co for n in main+back for v in n.data.vertices]
    if not pts: print('EMPTY',name); return
    a=[v.dot(r) for v in pts]; b=[v.dot(u) for v in pts]; dd=[v.dot(d) for v in pts]
    s=max(max(a)-min(a),max(b)-min(b))
    cam.rotation_mode='QUATERNION'; cam.rotation_quaternion=q
    cam.location=r*((max(a)+min(a))/2)+u*((max(b)+min(b))/2)+d*(max(dd)+5)
    cam.data.clip_start=.01; cam.data.ortho_scale=s*1.06/zoom
    sc.render.filepath=os.path.join(HERE,'icons',name+'.png'); bpy.ops.render.render(write_still=True)
    for n in tmp:
        m=n.data; bpy.data.objects.remove(n); bpy.data.meshes.remove(m)

for n in[*G6['cells'],'MixedPallet']: shot(n,(n,))

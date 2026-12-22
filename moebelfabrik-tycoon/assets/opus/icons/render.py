"""UI icons from the game models. blender -b --factory-startup -t 4 -P render.py -- [names]"""
import bpy, sys, os, math
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__)); UP=os.path.expanduser('~/RobloxUploads/')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
groups={}
want=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for f in ('OP_Plot',) if want and not set(want)&set(('Wood','Boards','Kit','Stool','Carton','Sanded','StoolPaint','Screws','Lacquer','Wrap','Starter','Sand','Assemble','Paint','Pack','Quad')) else ('OP_Goods','OP_Goods2','OP_Plot','OP_Bench','OP_Quad2','OP_Sand','OP_Asm','OP_Paint','OP_Pack'):
    if not os.path.exists(UP+f+'.glb'): print('missing',f); continue
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=UP+f+'.glb')
    for o in set(bpy.data.objects)-before:
        if o.type!='MESH': continue
        o.hide_render=True
        name=o.name.split('.')[0]; g=name.rsplit('_',1)[0]
        groups.setdefault(g,[]).append(o)
        hexa=name.rsplit('_',1)[-1]
        if len(hexa)==6:
            try: c=[int(hexa[i:i+2],16)/255 for i in(0,2,4)]
            except ValueError: continue
            m=bpy.data.materials.new(name); m.use_nodes=True
            b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            lin=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c]
            b.inputs['Base Color'].default_value=(*lin,1); b.inputs['Roughness'].default_value=.6
            o.data.materials.clear(); o.data.materials.append(m)
if not want or 'Shelf' in want:
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(HERE,'../../art-study/04-stock/Stock.glb'))
    for o in set(bpy.data.objects)-before:
        if o.type=='MESH':
            o.hide_render=True
            if o.name.startswith('Shelf2_') or o.name.startswith('ShelfPack2'): groups.setdefault('Shelf',[]).append(o)
def flat(name,rgb):
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*rgb,1); b.inputs['Roughness'].default_value=.8
    return m
GHOST=flat('Ghost',(.55,.64,.75)); HOT=flat('Hot',(.95,.42,.04))
cam=bpy.data.objects.new('Cam',bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'; cam.data.clip_end=1000; cam.data.clip_start=-500
def sun(rot,e,ang):
    l=bpy.data.lights.new('S','SUN'); l.energy=e; l.angle=ang; o=bpy.data.objects.new('S',l); o.rotation_euler=rot; sc.collection.objects.link(o)
sun((math.radians(42),math.radians(-18),math.radians(-20)),3.4,.3); sun((math.radians(60),0,math.radians(120)),1.0,1)
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True
bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.9,.95,1,1); bg.inputs[1].default_value=.75
sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True; sc.cycles.max_bounces=4
sc.render.film_transparent=True; sc.render.resolution_x=sc.render.resolution_y=256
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
    sc.render.filepath=os.path.join(HERE,'out',name+'.png'); bpy.ops.render.render(write_still=True)
    for n in tmp:
        m=n.data; bpy.data.objects.remove(n); bpy.data.meshes.remove(m)
shell=('Base','Left','Right','Back','Front')
J={
 'Wood':(('Large',),),'Boards':(('Boards',),),'Kit':(('Kit',),),'Stool':(('Stool',),),'Carton':(('Carton',),),
 'Sanded':(('Sanded',),),'StoolPaint':(('StoolPaint',),),'Screws':(('Screws',),),'Lacquer':(('Lacquer',),),'Wrap':(('Wrap',),),
 'Starter':(('Cut0','Cut0Tool','Cut0Supply'),),
 'Sand':(('Sand0','Sand0Tool','Sand0Supply'),),'Assemble':(('Asm0','Asm0Tool','Asm0Supply'),),'Paint':(('Paint0','Paint0Tool','Paint0Supply'),),'Pack':(('Pack0','Pack0Tool','Pack0Supply'),),
}
K={k:dict(show=v[0]) for k,v in J.items()}
K['Starter']['box']=((-36.9,-6.6,0),(-35.1,-5,2))
for i,k in enumerate(('Sand','Assemble','Paint','Pack')): x=-31.95+4.05*i; K[k]['box']=((x-1,-6.6,0),(x+.97,-5.3,3))
K['Quad']=dict(show=[g for g in groups if g.startswith('ATV')],yaw=145)
for k in shell: K[k]=dict(show=(k,),ghost=[g for g in shell if g!=k],hot=True)
K['Right']['yaw']=35; K['Back']['yaw']=145; K['Back']['pitch']=38
K['Roof']=dict(show=('Roof',),ghost=shell,hot=True)
for k in('Skylights','Fans'): K[k]=dict(show=(k,),ghost=shell+('Roof',),hot=True)
K['Lights']=dict(show=('Lights',),ghost=('Base','Left','Back'),hot=True)
K['LeftGlass']=dict(show=('LeftGlass',),ghost=shell+('Roof',),hot=True)
K['RightGlass']=dict(show=('RightGlass',),ghost=shell+('Roof',),hot=True,yaw=35)
K['FrontGlass']=dict(show=('FrontGlass',),ghost=shell+('Roof',),hot=True,yaw=-15,pitch=12)
K['BackGlass']=dict(show=('BackGlass',),ghost=shell+('Roof',),hot=True,yaw=145)
K['Trim']=dict(show=('Trim',),yaw=-25)
K['Safety']=dict(show=('Safety',),box=((-15.2,-12.5,0),(-14,-11.6,2)))
K['Fence']=dict(show=('Fence',),box=((-49.8,-44.8,0),(-45,-44.5,2.2)),yaw=-25,pitch=15)
K['Posts']=dict(show=('Posts',),box=((-47.2,-35,0),(-44,-33,9)),yaw=20,pitch=12)
K['Plants']=dict(show=('Plants',),box=((-49.5,-41.9,.15),(-47,-38,2)),yaw=40)
K['Yard']=dict(show=('Yard',),box=((9,-45,0),(31,-36,4)),yaw=-20,pitch=28)
K['Lines']=dict(show=('Lines',),yaw=-35,pitch=55,box=((-38.2,-45,0),(-29,-37,1)),hot=True)
K['Gate']=dict(show=('Slat',),yaw=-25,pitch=14)
K['Shelf']=dict(show=('Shelf',),yaw=-30,pitch=18)
for i in range(4 if groups.get('Slat') else 0):
    o=groups['Slat'][0]; n=o.copy(); n.location.z+=.6*(i+1); sc.collection.objects.link(n); groups['Slat'].append(n)
want=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for k,a in K.items():
    if not want or k in want: shot(k,**a)

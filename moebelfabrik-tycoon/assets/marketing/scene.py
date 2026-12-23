"""Icon and thumbnail, rendered from the game models inside the real town.
blender -b --factory-startup -P scene.py -- thumb|icon [scale%] [samples] [out.png]"""
import bpy,sys,math,json,random,os,tempfile
from pathlib import Path
from mathutils import Vector as V,Matrix as M
here=Path(__file__).resolve().parent;assets=here.parent;op=assets/'opus'
a=sys.argv[sys.argv.index('--')+1:];kind=a[0];pct=int(a[1]) if len(a)>1 else 40;spp=int(a[2]) if len(a)>2 else 24
out=a[3] if len(a)>3 else str(here/f'raw-{kind}.png')
rnd=random.Random(4)
# ---------- town
TOWN=os.path.join(tempfile.gettempdir(),'mf-marketing-town.blend');ready=os.path.exists(TOWN)   # delete it after changing town models
bpy.ops.wm.open_mainfile(filepath=TOWN if ready else str(assets/'wm01/Werkstueck.blend'));sc=bpy.context.scene
def append(f,keep=lambda n:True):
    with bpy.data.libraries.load(str(f)) as(s,d):d.objects=[n for n in s.objects if keep(n)]
    r=[o for o in d.objects if o and o.type=='MESH']
    for o in r:sc.collection.objects.link(o)
    bpy.context.view_layer.update();return r
if not ready:
    for o in list(bpy.data.objects):
        if o.name.startswith(('Flora_','Understory_')) or o.type in('CAMERA','LIGHT'):bpy.data.objects.remove(o)
    for m,b in(('manifest.json','Houses.blend'),('landmarks_manifest.json','Landmarks.blend')):
        for n in json.loads((op/'houses'/m).read_text())['replaces']:
            if n in bpy.data.objects:bpy.data.objects.remove(bpy.data.objects[n])
        append(op/'houses'/b)
    append(op/'nature/Nature.blend')
    bpy.context.view_layer.update()
    EYE=V((-169,57,0))
    for o in list(bpy.data.objects):      # nothing behind the camera or far to the side is needed
        if o.type!='MESH':continue
        P=[o.matrix_world@V(c) for c in o.bound_box]
        if min(p.y for p in P)>EYE.y+25 or min(p.x for p in P)>EYE.x+260 or max(p.x for p in P)<EYE.x-260:bpy.data.objects.remove(o)
    bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.ops.wm.save_as_mainfile(filepath=TOWN,copy=True)
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
def ground(x,y):
    z=60
    while True:
        h,p,n,i,o,_=sc.ray_cast(dg,V((x,y,z)),V((0,0,-1)))
        if not h:return y*.028
        if n.z>.8 and p.z<y*.028+2.5:return p.z
        z=p.z-.01
# ---------- helpers
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in(0,2,4)];return[x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c]
mats={}
def mat(h,r=.5,metal=0,name=None):
    k=name or f'{h}_{r}_{metal}'
    if k in mats:return mats[k]
    m=mats[k]=bpy.data.materials.new('Hero_'+k);m.use_nodes=True;p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=(*lin(h),1);p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=metal;return m
rig=bpy.data.objects.new('Rig',None);sc.collection.objects.link(rig)
def put(o,X=M.Identity(4),par=None):
    o.parent=par or rig;o.matrix_parent_inverse=M.Identity(4);o.matrix_basis=X;return o
def smooth(o,bevel,seg=4):
    if bevel:
        b=o.modifiers.new('b','BEVEL');b.width=bevel;b.segments=seg;b.limit_method='ANGLE';b.angle_limit=.6
    for p in o.data.polygons:p.use_smooth=True
    w=o.modifiers.new('n','WEIGHTED_NORMAL');w.keep_sharp=False
def box(c,size,h,bevel=.03,R=M.Identity(4),par=None,r=.5,metal=0,taper=1):
    bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object
    for v in o.data.vertices:
        s=taper if v.co.z<0 else 1
        v.co=V((v.co.x*size[0]*s,v.co.y*size[1]*s,v.co.z*size[2]))
    o.data.materials.append(mat(h,r,metal));smooth(o,bevel);return put(o,M.Translation(c)@R,par)
def tube(c,rad,depth,h,bevel=.02,R=M.Identity(4),par=None,n=48,r=.5,metal=0,top=None):
    bpy.ops.mesh.primitive_cone_add(vertices=n,radius1=rad,radius2=rad if top is None else top,depth=depth);o=bpy.context.object
    o.data.materials.append(mat(h,r,metal));smooth(o,bevel);return put(o,M.Translation(c)@R,par)
def dust():
    if 'dust' in mats:return mats['dust']
    m=mat('EADFCB',1,name='dust');t=m.node_tree;p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED');w=t.nodes.new('ShaderNodeLayerWeight');w.inputs[0].default_value=.5
    k=t.nodes.new('ShaderNodeMapRange');k.inputs[1].default_value=0;k.inputs[2].default_value=.8;k.inputs[3].default_value=.16;k.inputs[4].default_value=0
    t.links.new(w.outputs['Facing'],k.inputs[0]);t.links.new(k.outputs[0],p.inputs['Alpha']);return m
def ball(c,s,h,par=None,sub=3,R=M.Identity(4),r=.5):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1);o=bpy.context.object
    for v in o.data.vertices:v.co=V((v.co.x*s[0],v.co.y*s[1],v.co.z*s[2]))
    o.data.materials.append(dust() if h=='DUST' else mat(h,r))
    for p in o.data.polygons:p.use_smooth=sub>2
    return put(o,M.Translation(c)@R,par)
def aim(d,up=V((0,-1,0))):
    "Rotation with local Z along d and local -Y towards up."
    z=d.normalized();y=-(up-z*up.dot(z)).normalized();x=y.cross(z);return M((x,y,z)).transposed().to_4x4()
def limb(p,q,w,h,par=None,taper=1,over=.06,up=V((0,-1,0))):
    p,q=V(p),V(q);d=q-p;return box((p+q)/2,(w,w,d.length+over*2),h,w*.24,aim(-d,up),par,taper=taper)
cache={}
def goods(f,name,X,s=1.25,tint=None):
    if name not in cache:
        r=append(op/f,lambda n:n.split('.')[0].rsplit('_',1)[0]==name);bpy.context.view_layer.update()
        P=[o.matrix_world@v.co for o in r for v in o.data.vertices]
        c=V(((min(p.x for p in P)+max(p.x for p in P))/2,(min(p.y for p in P)+max(p.y for p in P))/2,min(p.z for p in P)))
        for o in r:o.data=o.data.copy();o.data.transform(M.Translation(-c)@o.matrix_world)
        cache[name]=[o.data for o in r]
        for o in r:bpy.data.objects.remove(o)
    for d in cache[name]:
        o=bpy.data.objects.new('Load_'+name,d);sc.collection.objects.link(o);put(o,X@M.Scale(s,4))
        if tint:
            o.material_slots[0].link='OBJECT';o.material_slots[0].material=mat(tint,.6)
Rx,Ry,Rz=[lambda d,ax=ax:M.Rotation(math.radians(d),4,ax) for ax in 'XYZ'];T=lambda *p:M.Translation(V(p))
sys.path.insert(0,str(here));import hero
# ---------- shots
def look(c,p,t,roll=0):
    q=(V(t)-V(p)).to_track_quat('-Z','Y').to_matrix().to_4x4();c.matrix_world=M.Translation(p)@q@Rz(roll)
cd=bpy.data.cameras.new('Cam');cam=bpy.data.objects.new('Cam',cd);sc.collection.objects.link(cam);sc.camera=cam;cd.clip_end=3000;cd.clip_start=.05;cd.dof.use_dof=True
if kind=='thumb':
    ax,ay=-170.0,51.6;g=ground(ax,ay);rig.matrix_world=T(ax,ay,g)@Rz(180-44)@Rx(-5)
    for o in append(op/'quad/Quad.blend'):
        X=o.matrix_world.copy();put(o,T(19,15,-.06)@X)
        if o.name.startswith('ATVBar'):o.matrix_basis=T(0,-.33,0)@Rz(12)@T(0,.33,0)@o.matrix_basis
    hero.pose(put,mat,(0,.14,.98),Rx(15)@Rz(-4),Rz(18)@Rx(-6)@Ry(-7),dict(Left=((.40,-.27,1.05),(.8,.3,-.2),0),Right=((-.86,-.22,1.80),(-.5,.2,-.9),0)),
        {q:((k*.75,-.9,-.18),(k*.12,.1,-1),Rz(k*14)) for q,k in(('Left',1),('Right',-1))})
    G='line-c/Goods3.blend'
    goods('stations/Goods.blend','Carton',T(-.30,.98,.80)@Rz(4));goods('stations/Goods.blend','Carton',T(.31,.99,.80)@Rz(-5))
    goods(G,'ChairCarton',T(-.30,1.0,1.40)@Ry(-4)@Rz(8));goods('r3goods/Goods6.blend','SofaPaint',T(.24,1.0,2.19)@Ry(10)@Rz(12),1.75)
    goods(G,'ChairPaint',T(.36,.96,1.40)@Rz(-18)@Ry(5));goods('line-b/Goods2.blend','StoolPaint',T(1.22,.75,1.87)@Ry(38)@Rx(24),1.35)
    goods(G,'ChairPaint',T(1.75,1.9,1.25)@Ry(-52)@Rx(-20)@Rz(30),1.35,'F2B632')
    for q in range(90):                                                  # tyre dust, soft at the rim
        s=rnd.choice((-1,1));d=rnd.random();r0=.10+.26*d
        ball((s*(.5+.55*d*rnd.random()),.95+2.0*d,.06+.38*d*rnd.random()),(r0,r0,r0*.9),'DUST',sub=4)
    look(cam,(-169.35,54.60,g+1.0),(-170.42,51.0,g+1.46),-5);cd.lens=26;focus=rig.matrix_world@V((0,-.1,1.7));cd.dof.aperture_fstop=1.6
    sc.render.resolution_x,sc.render.resolution_y=1920,1080
else:
    ax,ay=-170.4,52.0;g=ground(ax,ay);rig.matrix_world=T(ax,ay,g)@Rz(180-14)
    rig.matrix_world=T(ax,ay,g)@Rz(180-24)
    hero.pose(put,mat,(0,0,.60),Rz(-6)@Rx(2)@Ry(-3),Rz(-2)@Rx(-7)@Ry(7),dict(Left=((.70,-.17,1.08),(.2,.1,-1),0),Right=((-.42,-.36,1.02),(-.8,.2,-.8),0)),
        {q:((k*.05,0,-1),(0,0,-1),Rz(0)) for q,k in(('Left',1),('Right',-1))})
    goods('line-c/Goods3.blend','ChairPaint',T(.665,.08,1.07)@Ry(7)@Rz(-24),1.2,'E5383B')
    look(cam,(-169.42,54.35,g+1.20),(-170.665,52.0,g+1.355),0);cd.lens=68;focus=rig.matrix_world@V((0,-.2,1.4));cd.dof.aperture_fstop=1.8
    sc.render.resolution_x=sc.render.resolution_y=1024
cd.dof.focus_distance=(focus-cam.matrix_world.translation).length
# ---------- light: warm key from camera left, cool rim from behind
def sun(d,e,c,ang):
    l=bpy.data.lights.new('Sun','SUN');l.energy=e;l.color=c;l.angle=math.radians(ang);o=bpy.data.objects.new('Sun',l);sc.collection.objects.link(o);o.rotation_euler=V(d).to_track_quat('-Z','Y').to_euler()
def area(p,t,e,c,s):
    l=bpy.data.lights.new('Area','AREA');l.energy=e;l.color=c;l.size=s;o=bpy.data.objects.new('Area',l);sc.collection.objects.link(o);o.location=p;o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler()
sun((-.62,-.55,-.62),4.2,(1,.86,.64),2.5)
area(focus+V((2.4,-2.6,1.6)),focus,170 if kind=='icon' else 70,(.62,.80,1),1.2);area(focus+V((-2.6,-2.0,1.3)),focus,110 if kind=='icon' else 45,(1,.72,.38),1.0)
area(cam.matrix_world.translation+V((.9,.3,.9)),focus,70,(1,.95,.88),1.4)      # soft front fill for the face
w=sc.world or bpy.data.worlds.new('W');sc.world=w;w.use_nodes=True;t=w.node_tree;t.nodes.clear()
N=t.nodes.new;L=t.links.new;tc=N('ShaderNodeTexCoord');sp=N('ShaderNodeSeparateXYZ');cr=N('ShaderNodeValToRGB');bg=N('ShaderNodeBackground');ow=N('ShaderNodeOutputWorld')
E=cr.color_ramp.elements;E[0].position=0;E[0].color=(*lin('D9F1FF'),1);E[1].position=.55;E[1].color=(*lin('2E8FE8'),1);e=E.new(.16);e.color=(*lin('8ED0FB'),1)
L(tc.outputs['Generated'],sp.inputs[0]);L(sp.outputs[2],cr.inputs[0]);L(cr.outputs[0],bg.inputs[0]);L(bg.outputs[0],ow.inputs[0]);bg.inputs[1].default_value=.85
sc.render.engine='CYCLES';cy=sc.cycles;cy.device='CPU';cy.samples=spp;cy.use_denoising=True;cy.max_bounces=4;cy.transparent_max_bounces=32;cy.use_adaptive_sampling=True
sc.render.threads_mode='FIXED';sc.render.threads=14;sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=-.25
sc.render.resolution_percentage=pct;sc.render.image_settings.file_format='PNG';sc.render.filepath=out;bpy.ops.render.render(write_still=True)

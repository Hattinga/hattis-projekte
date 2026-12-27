"""Draft thumbnail 2 "hof": the full company yard in the real town, with the hero in front.
blender -b --factory-startup -P scene_yard.py -- hof [scale%] [samples] [out.png]
Also holds what scene_truck.py shares: world, light, render, grade. Reuses the helpers of scene.py without running it."""
import bpy,bmesh,sys,math,json,random,os,tempfile
import numpy as np
from pathlib import Path
from mathutils import Vector as V,Matrix as M
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent;assets=here.parent;op=assets/'opus';rnd=random.Random(4)
WORLD=os.path.join(tempfile.gettempdir(),'mf-entwurf-hof-world.blend')      # delete it after changing models or build()
YARD='West'
sys.path[:0]=[str(here),str(op/'f8-ground')]
RAD=math.radians
def append(f,keep=lambda n:True):
    with bpy.data.libraries.load(str(f)) as(s,d):d.objects=[n for n in s.objects if keep(n)]
    r=[o for o in d.objects if o and o.type=='MESH']
    for o in r:bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update();return r
group=lambda n:n.split('.')[0].rsplit('_',1)[0]
bsdf=lambda m:next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None) if m and m.node_tree else None
def place(objs,X):
    for o in objs:o.matrix_world=X@o.matrix_world
    return objs
def build():
    "Town, horizon and new ground as in f8-ground/views.py, then one finished yard. Everything as the game places it."
    from world import YARDS,WM01,HORIZON,F7,replaced
    gone=replaced()
    for m in('houses/manifest.json','houses/landmarks_manifest.json','nature/manifest.json','street/manifest.json'):gone|={r.split('.')[-1] for r in json.loads((op/m).read_text()).get('replaces',[])}
    new=set(json.loads((op/'f8-ground/ground.json').read_text())['objects'])|set(json.loads((op/'f8-ground/objects.json').read_text())['objects'])
    soft=set(json.loads((op/'f7-ground/manifest.json').read_text())['objects']);ok=lambda n:n not in gone and n not in new
    bpy.ops.wm.open_mainfile(filepath=str(WM01));sc=bpy.context.scene
    for o in list(sc.objects):
        if o.type in('LIGHT','CAMERA') or not ok(o.name) or o.name in soft or o.name.startswith(tuple(YARDS)):bpy.data.objects.remove(o)
    for p in('houses/Houses.blend','houses/Landmarks.blend','nature/Nature.blend','street/OP_Street.blend','f1-life/F1_Life.blend'):append(op/p,ok)
    append(HORIZON,lambda n:n.startswith('F1H_') and ok(n) and n not in soft);append(F7,ok)
    for p in('Ground','Objects'):append(op/f'f8-ground/{p}.blend')
    lc=lambda c:((c/255+.055)/1.055)**2.4
    def flat(n,c):
        m=bpy.data.materials.new(n);m.use_nodes=True;p=bsdf(m);p.inputs['Base Color'].default_value=(*map(lc,c),1);p.inputs['Roughness'].default_value=1;p.inputs['Specular IOR Level'].default_value=0;return m
    g=flat('Grass',(139,172,86));s=flat('Sand',(214,194,167))
    for o in sc.objects:
        n=o.name.split('.')[0]
        if o.type!='MESH':continue
        if '_Meadow_' in n or n.startswith(('F1H_Edge','F1H_Land')):o.data.materials[0]=g
        if '_Yard_' in n:o.data.materials[0]=s
    # ---- the yard, local metres as in f8-yard/net.py
    y=YARDS[YARD];X=M.Translation((y.ox,y.oy,y.z))@M.Rotation(RAD(y.yaw),4,'Z');T=lambda *p:X@M.Translation(p)
    append(op/'f8-yard/Drives.blend',lambda n:n.startswith('Drive'+YARD+'_'))
    place(append(op/'f8-yard/Yard.blend',lambda n:not n.startswith(('Site_','Prop')) and '.' not in n),X)
    H1='Base Left LeftGlass Right RightGlass Back BackGlass Front FrontGlass Roof Skylights Trim Fans Interior Gate Safety Lights'.split()
    place(append(op/'plot/Plot.blend',lambda n:group(n) in H1),X)
    shell=['H2Base','H2Left','H2Back','H2Roof','H2Gate','H2Lights','H2Shelf']
    place(append(op/'hall2/Hall2.blend',lambda n:group(n) in shell+['H2Front','H2Right','H2Rack']),T(0,9,0))
    place(append(op/'hall2/Hall2.blend',lambda n:group(n) in shell),T(-43,9,0));place(append(op/'hall3/Hall3.blend',lambda n:group(n) in('H3Front','H3Right')),T(0,9,0))
    place(append(op/'hall2/Hall2.blend',lambda n:group(n) in shell),T(0,-22,0));place(append(op/'hall4/Hall4.blend',lambda n:group(n) in('H4Front','H4Right')),T(0,5,0))
    place(append(op/'hall3/Hall3.blend',lambda n:n.startswith('Z')),X)
    place(append(op/'market4/Market4.blend',lambda n:n.startswith('K') and group(n) not in('KPath','KOrder')),X)
    for m in bpy.data.materials:
        p=bsdf(m)
        if not p:continue
        n=m.name.split('.')[0]
        if n.endswith('749DAC'):p.inputs['Alpha'].default_value=.45;p.inputs['Roughness'].default_value=.12
        if n.endswith('FCF6DA'):p.inputs['Emission Color'].default_value=(1,.93,.75,1);p.inputs['Emission Strength'].default_value=1
    sc['yard']=[v for r in X for v in r]
    bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.ops.wm.save_as_mainfile(filepath=WORLD,copy=True)
def world():
    "Opens the world and returns the matrix yard -> world."
    if not os.path.exists(WORLD):build()
    bpy.ops.wm.open_mainfile(filepath=WORLD);q=list(bpy.context.scene['yard']);bpy.context.view_layer.update();return M([q[i:i+4] for i in(0,4,8,12)])
def soft_edge(X,x=-47.9):
    "Hedge and fence along the west edge throw no shadow: on the pale kerb it reads as a blue strip."
    I=X.inverted()
    for o in list(bpy.context.scene.objects):
        if o.type!='MESH' or not o.name.startswith(('Plants_','Fence_','Posts_')):continue
        Q=I@o.matrix_world;side=lambda p:(Q@p.center).x<x
        if not any(map(side,o.data.polygons)):continue
        c=o.copy();c.data=o.data.copy();bpy.context.scene.collection.objects.link(c);c.visible_shadow=False
        for k,keep in((c,True),(o,False)):
            b=bmesh.new();b.from_mesh(k.data);bmesh.ops.delete(b,geom=[f for f in b.faces if ((Q@f.calc_center_median()).x<x)!=keep],context='FACES');b.to_mesh(k.data);b.free()
def haze(k=.0009,col=(.56,.78,.95,1)):
    "Distance haze as in f1-horizon/render.py. Call it before the hero is loaded."
    for m in bpy.data.materials:
        o=next((n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL'),None) if m.node_tree else None
        if not o or not o.inputs[0].links:continue
        t=m.node_tree;L=t.links.new;src=o.inputs[0].links[0].from_socket;N=lambda n,op=None:(lambda x:(setattr(x,'operation',op) if op else None,x)[1])(t.nodes.new('ShaderNode'+n))
        c=N('CameraData');e=N('Emission');e.inputs[0].default_value=col;e.inputs[1].default_value=.9;a=N('Math','MULTIPLY');a.inputs[1].default_value=-k;b=N('Math','EXPONENT');s=N('Math','SUBTRACT');s.inputs[0].default_value=1;x=N('MixShader')
        L(c.outputs['View Distance'],a.inputs[0]);L(a.outputs[0],b.inputs[0]);L(b.outputs[0],s.inputs[1]);L(s.outputs[0],x.inputs[0]);L(src,x.inputs[1]);L(e.outputs[0],x.inputs[2]);L(x.outputs[0],o.inputs[0])
def helpers():
    "The helper block of scene.py (put, mat, goods, ...) and hero.py at thumbnail size."
    s=(here/'scene.py').read_text(encoding='utf8');s=s[s.index('# ---------- helpers'):s.index('# ---------- shots')]
    sys.argv.append('thumb')
    g=dict(bpy=bpy,sys=sys,math=math,V=V,M=M,here=here,op=op,sc=bpy.context.scene,append=append,rnd=rnd);exec(compile(s,'scene.py helpers','exec'),g);return g
def vehicle(f,X,keep=lambda n:True):
    r=place(append(op/f'v2-vehicles/{f}.blend',keep),X)
    for o in r:
        p=bsdf(o.data.materials[0])
        if p and o.name.split('.')[0].endswith('3855FA'):p.inputs['Roughness'].default_value=.32
    return r
def camera(p,t,lens,roll=0,focus=None,fstop=8):
    sc=bpy.context.scene;cd=bpy.data.cameras.new('Cam');c=bpy.data.objects.new('Cam',cd);sc.collection.objects.link(c);sc.camera=c;cd.clip_start=.05;cd.clip_end=5000;cd.lens=lens
    c.matrix_world=M.Translation(p)@(V(t)-V(p)).to_track_quat('-Z','Y').to_matrix().to_4x4()@M.Rotation(RAD(roll),4,'Z')
    if focus:cd.dof.use_dof=True;cd.dof.aperture_fstop=fstop;cd.dof.focus_distance=(V(focus)-V(p)).length
    return c
def light(cam,focus,sun_yaw=0,fill=1):
    "Light of scene.py, turned with the camera. sun_yaw turns only the sun."
    sc=bpy.context.scene;d=cam.matrix_world.to_3x3()@V((0,0,-1));turn=math.atan2(d.y,d.x)-math.atan2(-3.6,-1.07);R=M.Rotation(turn,3,'Z')
    def add(kind,e,c,**k):
        l=bpy.data.lights.new(kind,kind);l.energy=e;l.color=c
        for a,b in k.items():setattr(l,a,b)
        o=bpy.data.objects.new(kind,l);sc.collection.objects.link(o);return o
    def area(p,e,c,s):o=add('AREA',e,c,size=s);o.matrix_world=M.Translation(p)@(V(focus)-p).to_track_quat('-Z','Y').to_matrix().to_4x4()
    o=add('SUN',4.2,(1,.88,.68),angle=RAD(1.2));o.rotation_euler=(M.Rotation(RAD(sun_yaw),3,'Z')@R@V((-.62,-.55,-.62))).to_track_quat('-Z','Y').to_euler()
    f=V(focus);area(f+R@V((2.4,-2.6,1.6)),70*fill,(.62,.80,1),1.2);area(f+R@V((-2.6,-2.0,1.3)),45*fill,(1,.72,.38),1.0);area(cam.matrix_world.translation+R@V((.9,.3,.9)),70*fill,(1,.95,.88),1.4)
    lin=lambda h:[((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in(0,2,4)]
    w=bpy.data.worlds.new('Sky');sc.world=w;w.use_nodes=True;t=w.node_tree;t.nodes.clear();N=t.nodes.new;L=t.links.new
    tc,sp,cr,bg,ow=[N('ShaderNode'+n) for n in('TexCoord','SeparateXYZ','ValToRGB','Background','OutputWorld')];E=cr.color_ramp.elements
    E[0].position=0;E[0].color=(*lin('D9F1FF'),1);E[1].position=.55;E[1].color=(*lin('2E8FE8'),1);e=E.new(.16);e.color=(*lin('8ED0FB'),1)
    L(tc.outputs['Generated'],sp.inputs[0]);L(sp.outputs[2],cr.inputs[0]);L(cr.outputs[0],bg.inputs[0]);L(bg.outputs[0],ow.inputs[0]);bg.inputs[1].default_value=.85
def blur(a,s):
    r=int(s*3)+1;k=np.exp(-(np.arange(-r,r+1)/s)**2/2);k/=k.sum();p=np.pad(a,((r,r),(r,r),(0,0)),'edge')
    p=sum(w*p[i:i+a.shape[0]] for i,w in enumerate(k));return sum(w*p[:,i:i+a.shape[1]] for i,w in enumerate(k))
def grade(raw,out):
    "finish.py in numpy, because Blender's Python has no PIL."
    im=bpy.data.images.load(str(raw));im.colorspace_settings.name='Non-Color';w,h=im.size;a=np.empty(w*h*4,'f');im.pixels.foreach_get(a);a=a.reshape(h,w,4)[...,:3]
    grey=lambda x:(x@np.array((.299,.587,.114),'f'))[...,None]
    a=np.clip((a-.02)*1.05,0,1)**.93;a=np.clip(grey(a)+(a-grey(a))*1.16,0,1);m=grey(a).mean();a=np.clip(m+(a-m)*1.05,0,1)
    g=blur(np.clip((a-215/255)*3,0,1),w/90);a=1-(1-a)*(1-g*.16);a=np.clip(a+(a-blur(a,1.4*w/1920))*.55,0,1)
    o=bpy.data.images.new('graded',w,h,alpha=False);o.colorspace_settings.name='Non-Color';o.pixels.foreach_set(np.concatenate([a,np.ones((h,w,1))],2).astype('f').ravel())
    s=bpy.data.scenes.new('Save');s.view_settings.view_transform='Raw';f=s.render.image_settings;f.file_format='PNG';f.color_mode='RGB';f.color_depth='8';f.compression=100;o.save_render(str(out),scene=s)
    print('SAVED',out,w,h,os.path.getsize(out))
def render(out,pct,spp,threads=12):
    sc=bpy.context.scene;r=sc.render;r.engine='CYCLES';cy=sc.cycles;cy.device='CPU';cy.samples=spp;cy.use_denoising=True;cy.max_bounces=4;cy.transparent_max_bounces=32;cy.use_adaptive_sampling=True
    r.threads_mode='FIXED';r.threads=threads;v=sc.view_settings;v.view_transform='Standard';v.look='None';v.exposure=-.25
    r.resolution_x,r.resolution_y,r.resolution_percentage=1920,1080,pct;f=r.image_settings;f.file_format='PNG';f.color_mode='RGB';f.compression=15
    raw=os.path.join(tempfile.gettempdir(),'mf-entwurf-raw-'+Path(out).name);r.filepath=raw;bpy.ops.render.render(write_still=True);grade(raw,out)
def options(default):
    a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];a=a+[None]*4;return a[0],int(a[1] or 33),int(a[2] or 12),a[3] or str(here/default)
def semi(X,turn=0,wings=0,keep=lambda n:True):
    "Tractor and trailer, coupled at the kingpin. X is the trailer."
    P=X@V((0,-3.1,1.04));vehicle('semi/tractor',M.Translation(P)@(X.to_3x3().to_4x4()@M.Rotation(RAD(turn),4,'Z'))@M.Translation((0,-1.2,-1.04)))
    r=vehicle('semi/trailer',X,keep)
    for o in r:
        s={'TrailerSideL':1,'TrailerSideR':-1}.get(group(o.name),0)
        if s and wings:h=X@M.Translation((1.2*s,0,3.02));o.matrix_world=h@M.Rotation(RAD(-wings*s),4,'Y')@h.inverted()@o.matrix_world
    return r
def stand(rig,cam,right,up,dist,turn=0,lean=0):
    "Hero in front of the camera: his origin (feet) in camera metres, face to the lens."
    rig.matrix_world=cam.matrix_world@M.Translation((right,up,-dist))@M.Rotation(RAD(-90+lean),4,'X')@M.Rotation(RAD(turn),4,'Z')
if __name__=='__main__':
    kind,pct,spp,out=options('entwurf-2-hof.png');X=world();soft_edge(X);haze(.0006);Y=lambda x,y,d=0,z=.022:X@M.Translation((x,y,z))@M.Rotation(RAD(d),4,'Z')
    vehicle('pickup/Pickup',Y(-28.4,-36,180));vehicle('van/Van',Y(-23.9,-36,180));vehicle('truck/Truck',Y(-19.4,-35.5,180))
    semi(Y(-24,-20.4,-90))
    cam=camera(X@V((-45,-82,27)),X@V((9,0,9)),26);h=helpers();T,Rx,Ry,Rz=[h[k] for k in('T','Rx','Ry','Rz')]
    stand(h["rig"],cam,.80,-1.66,2.32,turn=-16,lean=4)
    h['hero'].pose(h['put'],h['mat'],(0,0,1.0),Rz(0)@Ry(3),Rz(4)@Ry(-6),dict(Right=((-.78,-.18,1.77),(-.6,.2,-1),0),Left=((.45,-.20,1.04),(1,.35,-.1),0)),
        {q:((k*.08,0,-1),(k*.02,0,-1),Rz(k*10)) for q,k in(('Left',1),('Right',-1))})
    bpy.context.view_layer.update();f=h['rig'].matrix_world@V((0,-.1,1.7));light(cam,f)
    import grip;grip.test({'hero':h['rig']});render(out,pct,spp)
    if os.environ.get('ZOOM'):
        W=h['rig'].matrix_world;c=cam.matrix_world.translation;grip.zooms(os.environ['ZOOM'],{n:(W@V(p),c.lerp(W@V(p),.2)) for n,p in dict(right=(-.75,-.2,1.75),left=(.45,-.2,1.04),hat=(-.3,0,1.95)).items()})

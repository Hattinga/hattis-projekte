"""Draft thumbnail 4: the automatic line in hall 1. Also holds what scene_store.py shares with it (helpers come from scene.py).
blender -b --factory-startup -P scene_line.py -- [scale%] [samples] [out.png]"""
import bpy,sys,math,json,random,os,tempfile
import numpy as np
from pathlib import Path
from mathutils import Vector as V,Matrix as M
here=Path(__file__).resolve().parent;assets=here.parent;op=assets/'opus'
a=sys.argv[sys.argv.index('--')+1:];pct=int(a[0]) if a else 33;spp=int(a[1]) if len(a)>1 else 12
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def append(f,keep=lambda n:True):
    with bpy.data.libraries.load(str(f)) as(s,d):d.objects=[n for n in s.objects if keep(n)]
    r=[o for o in d.objects if o and o.type=='MESH']
    for o in r:sc.collection.objects.link(o)
    bpy.context.view_layer.update();return r
group=lambda n:n.split('.')[0].rsplit('_',1)[0]
code=(here/'scene.py').read_text(encoding='utf8');exec(code[code.index('# ---------- helpers'):code.index('# ---------- shots')],globals())   # mat, put, box, goods, hero ...
import grip
def new_rig(X=M.Identity(4)):
    global rig
    rig=bpy.data.objects.new('Rig',None);sc.collection.objects.link(rig);rig.matrix_world=X;return rig
def model(f,keep=lambda g:True,X=None):
    r=append(op/f,lambda n:keep(group(n)))
    for o in r:
        if X:o.matrix_world=X@o.matrix_world
        for s in o.material_slots:
            m=s.material;p=m and m.use_nodes and next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
            if not p:continue
            if '749DAC' in m.name.upper():p.inputs['Alpha'].default_value=.12
            if '83B4CB' in m.name.upper():p.inputs['Alpha'].default_value=.10
            if 'FCF6DA' in m.name.upper():p.inputs['Emission Color'].default_value=(1,.96,.88,1);p.inputs['Emission Strength'].default_value=2.2
    return r
def no_shadow(objs):
    for o in objs:o.visible_shadow=False;o.visible_diffuse=False
def stand(x,y,z,turn,*pose):
    "Hero or customer with both feet on height z; turn 0 looks to -Y."
    r=new_rig(T(x,y,z)@Rz(turn));before=set(bpy.data.objects);hero.pose(put,mat,*pose);bpy.context.view_layer.update()
    low=min((o.matrix_world@v.co).z for o in set(bpy.data.objects)-before if 'Foot' in o.name for v in o.data.vertices)
    r.matrix_world=T(x,y,2*z-low+.001)@Rz(turn);bpy.context.view_layer.update();return r
def camera(p,t,lens,focus,stop=2.8,roll=0):
    cd=bpy.data.cameras.new('Cam');c=bpy.data.objects.new('Cam',cd);sc.collection.objects.link(c);sc.camera=c;cd.lens=lens;cd.clip_start=.05;cd.clip_end=3000
    c.matrix_world=M.Translation(p)@(V(t)-V(p)).to_track_quat('-Z','Y').to_matrix().to_4x4()@Rz(roll)
    cd.dof.use_dof=True;cd.dof.aperture_fstop=stop;cd.dof.focus_distance=(V(focus)-V(p)).length;return c
def sun(d,e,c,ang):
    l=bpy.data.lights.new('Sun','SUN');l.energy=e;l.color=c;l.angle=math.radians(ang);o=bpy.data.objects.new('Sun',l);sc.collection.objects.link(o);o.rotation_euler=V(d).to_track_quat('-Z','Y').to_euler()
def area(p,t,e,c,s):
    l=bpy.data.lights.new('Area','AREA');l.energy=e;l.color=c;l.size=s;o=bpy.data.objects.new('Area',l);sc.collection.objects.link(o);o.location=p;o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;o.visible_glossy=False
def shoot(out,sky=.9):
    w=bpy.data.worlds.new('W');sc.world=w;w.use_nodes=True;t=w.node_tree;t.nodes.clear();N=t.nodes.new;L=t.links.new
    tc,sp,cr,bg,ow=[N('ShaderNode'+n) for n in('TexCoord','SeparateXYZ','ValToRGB','Background','OutputWorld')]
    E=cr.color_ramp.elements;E[0].position=0;E[0].color=(*lin('D9F1FF'),1);E[1].position=.55;E[1].color=(*lin('2E8FE8'),1);e=E.new(.16);e.color=(*lin('8ED0FB'),1)
    L(tc.outputs['Generated'],sp.inputs[0]);L(sp.outputs[2],cr.inputs[0]);L(cr.outputs[0],bg.inputs[0]);L(bg.outputs[0],ow.inputs[0]);bg.inputs[1].default_value=sky
    sc.render.engine='CYCLES';cy=sc.cycles;cy.device='CPU';cy.samples=spp;cy.use_denoising=True;cy.max_bounces=4;cy.transparent_max_bounces=16;cy.use_adaptive_sampling=True
    r=sc.render;r.threads_mode='FIXED';r.threads=10;sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=-.25
    r.resolution_x,r.resolution_y=1920,1080;r.resolution_percentage=pct;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.compression=100
    raw=os.path.join(tempfile.gettempdir(),'mf-draft-'+Path(out).stem+'.png');r.filepath=raw;bpy.ops.render.render(write_still=True);grade(raw,out)
def grade(raw,out):
    "Same look as finish.py, without PIL: lift, colour, contrast, sharpen."
    im=bpy.data.images.load(raw);w,h=im.size;p=np.empty(w*h*4,np.float32);im.pixels.foreach_get(p);p=p.reshape(h,w,4);c=p[...,:3]
    c=np.clip((c-.02)*1.05,0,1)**.93;g=c@np.array([.299,.587,.114],np.float32);c=g[...,None]+(c-g[...,None])*1.16;c=np.clip(c.mean()+(c-c.mean())*1.05,0,1)
    b=sum(np.roll(c,(y,x),(0,1)) for y in(-1,0,1) for x in(-1,0,1))/9;d=c-b;c=np.clip(c+np.where(abs(d)>2/255,d*.55,0),0,1)
    p[...,:3]=c;im.pixels.foreach_set(p.ravel());im.filepath_raw=str(out);im.file_format='PNG';im.save()
FEET={q:((k*.10,0,-1),(k*.04,0,-1),Rz(k*12)) for q,k in(('Left',1),('Right',-1))}

if __name__=='__main__':
    out=a[2] if len(a)>2 else str(here/'entwurf-4-fliessband.png')
    HALL=('Base','Back','Left','Right','Interior','BackGlass','LeftGlass','RightGlass','Lights','Roof','Skylights')
    hall=model('plot/Plot.blend',lambda g:g in HALL);no_shadow([o for o in hall if group(o.name) in('Roof','Skylights','Lights','Left','LeftGlass','Right','RightGlass')])
    line=model('auto/Auto.blend',lambda g:g not in('TOffice0','TLink0','TPaint1','TPaint1SpinA','TPaint1SpinB'))
    lawn=box((-23,60,-.2),(200,80,.1),'8BC34A',0);hill=[ball((x,75,-6),(26,14,s),c) for x,s,c in((-62,20,'6DB33F'),(-30,25,'7CC04A'),(4,19,'6DB33F'))]
    # ---------- goods on the belt, raw (right) to painted (left)
    new_rig();Y,Z=8.8,.9
    G3,G5,G6,G7='line-c/Goods3.blend','r2vehicles/Goods5.blend','r3goods/Goods6.blend','r4goods/Goods7.blend'
    for f,n,x,s,t,c in((G3,'ChairKit',-14.6,1.2,0,None),(G3,'ChairSanded',-18.6,1.2,0,None),(G3,'Chair',-20.4,1.2,20,None),(G6,'Sofa',-21.4,1.5,0,None),
            (G3,'Chair',-22.75,1.95,-35,None),(G6,'Sofa',-23.68,2.05,-20,None),(G3,'ChairPaint',-25.15,1.35,-30,None),('line-b/Goods2.blend','StoolPaint',-26.05,1.6,-30,None),
            (G6,'SofaPaint',-27.2,1.9,-22,None),(G7,'BedPaint',-28.2,1.9,-22,None)):
        grip.fit(lambda u,e:goods(f,n,T(u,Y,Z)@Rz(t),e,c),x,s,[[o] for o in line])
    # ---------- hero with a finished chair
    hx,hy=-27.36,5.10
    r=stand(hx,hy,.025,-67,(0,0,.6),Rz(4)@Rx(2),Rz(-6)@Rx(-4)@Ry(5),dict(Left=((.53,-.24,1.2),(.8,.2,-.6),0),Right=((-.47,-.20,.66),(-.9,.1,.1),0)),FEET)
    # The hand holds the front leg of the chair. Leg line in the chair's own space, front leg between foot and seat.
    SC=.97;foot,top=V((.164,-.164,0))*SC,V((.128,-.128,.37))*SC;at=foot.lerp(top,.42);hold=V((.545,-.35,1.22));up=V((-.10,0,1)).normalized();out_=V((.62,-.78,.06))
    grip.grip(hero,r,'Left',hold,up,out_,(.5,.5,-.8),float(os.environ.get('DEEP','0')))
    C=grip.basis(up,out_)@grip.basis(top-foot,(0,1,0)).transposed();goods(G3,'ChairPaint',M.Translation(hold-C@at)@C.to_4x4(),SC,'E5383B')
    grip.test({'hero':r},goods=True)
    focus=V((hx,hy,1.3))
    cam=camera((-29.2,3.9,1.86),(-26.47,6.69,1.20),22.5,focus)
    sun((-.45,.62,-.62),3.6,(1,.88,.68),3)
    area(focus+V((-2.4,1.8,1.6)),focus,60,(.62,.80,1),1.2);area(cam.location+V((-.9,-.3,1.2)),focus,60,(1,.95,.88),1.4)
    area((-26,5.5,4.6),(-26,8.8,1),220,(1,.95,.88),5)
    for x in(-25.7,-21.2):area((x,8.1,2.0),(x,8.9,1),16,(1,.95,.88),.9)      # inside the machines
    if os.environ.get('ZOOM'):
        sc.render.engine='CYCLES'
    shoot(out,.75)
    if os.environ.get('ZOOM'):
        h=r.matrix_world@hold;grip.zooms(os.environ['ZOOM'],dict(cam=(h,cam.location.lerp(h,.35)),top=(h,h+V((-.5,-.2,.9))),out=(h,h+V((-.2,-1.0,-.1))),hat=(r.matrix_world@V((.42,-.1,1.3)),cam.location.lerp(h,.2))))

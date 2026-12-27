"""Thumbnail 1 "quad": the picture of scene.py with today's quad and with hands, boots and load that fit together.
blender -b --factory-startup -P scene_quad.py -- [scale%] [samples] [out.png]. Town, helpers and light are run from scene.py, nothing of it is written."""
import sys,os,tempfile
from pathlib import Path
sys.dont_write_bytecode=True;here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];final=A[2] if len(A)>2 else str(here/'entwurf-1-quad.png')
raw=os.path.join(tempfile.gettempdir(),'mf-quad-raw.png');sys.argv=['blender','--','thumb',A[0] if A else '33',A[1] if len(A)>1 else '12',raw]
src=(here/'scene.py').read_text(encoding='utf8');cut=src.index('# ---------- shots');end=src.index("cd=bpy.data.cameras.new('Cam')");light=src.index("cd.dof.focus_distance=")
exec(compile(src[:cut],'scene.py','exec'));exec(compile(src[cut:end],'scene.py','exec'))
import bmesh,grip,numpy as np
from mathutils.bvhtree import BVHTree
K=hero.K
cd=bpy.data.cameras.new('Cam');cam=bpy.data.objects.new('Cam',cd);sc.collection.objects.link(cam);sc.camera=cam;cd.clip_end=3000;cd.clip_start=.05;cd.dof.use_dof=True
ax,ay=-170.0,51.6;g=ground(ax,ay);PITCH=-5;STEER=12
# ---------- quad: back wheels on the road, front a little up, as before
quad=append(op/'v2-vehicles/quad/Quad.blend');piv,axis=V((0,-.42,.69)),V((0,.39392,.91915))
S=T(*piv)@M.Rotation(math.radians(STEER),4,axis)@T(*-piv)
for o in quad:
    X=o.matrix_world.copy();n=o.name
    if n.startswith('QuadBar'):X=S@X
    c=V((.44 if 'LFront' in n else -.44,-.62,.3))
    if 'Front' in n:X=T(*c)@M.Rotation(math.radians(STEER),4,axis)@T(*-c)@X
    put(o,X)
low=min((Rx(PITCH)@o.matrix_basis@v.co).z for o in quad if 'Back' in o.name for v in o.data.vertices)
rig.matrix_world=T(ax,ay,g-low+.002)@Rz(180-44)@Rx(PITCH);bpy.context.view_layer.update()
# ---------- hero
HIP,HY,LEAN,YAW,ROLL,HX=[float(x) for x in os.environ.get('SIT','1.0 .14 24 -4 0 -.05').split()]
hero.pose(put,mat,(HX,HY,HIP),Rx(LEAN)@Ry(ROLL)@Rz(YAW),Rz(18)@Rx(-6)@Ry(-7),dict(Left=((.40,-.27,1.05),(.8,.3,-.2),0),Right=((-.86,-.16,1.80),(-.5,.2,-.9),0)),
    {q:((k*.75,-.9,-.18),(k*.12,.1,-1),Rz(k*14)) for q,k in(('Left',1),('Right',-1))})
P=grip.parts(rig)
def cut_mesh(o,z,above):
    "Flat, closed cut at height z of the part's own space."
    b=bmesh.new();b.from_mesh(o.data);bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5);r=bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=(0,0,z),plane_no=(0,0,1),clear_outer=not above,clear_inner=above)
    bmesh.ops.holes_fill(b,edges=[e for e in b.edges if e.is_boundary]);b.to_mesh(o.data);b.free();o.data.set_sharp_from_angle(angle=.6)
J_=hero.J
def boots():
    "The round ankle caps of boot and trousers cut through each other. A plain shaft with a rim, the leg stands in it."
    for q in('Left','Right'):
        f,l=P[q+'Foot'],P[q+'LowerLeg'];zf=min(v.co.z for v in f.data.vertices);cut_mesh(f,zf+.42*K,False);zl=(.30*K+zf)-(J_[q+'Knee']-J_[q+'Ankle']).z;cut_mesh(l,zl,True)
        v=np.array([p.co for p in l.data.vertices])+np.array(J_[q+'Knee']-J_[q+'Ankle']);lo,hi=v.min(0)-.035*K,v.max(0)+.035*K;lo[2],hi[2]=zf+.26*K,zf+.52*K      # straight rim over the seam
        b=bmesh.new();b.from_mesh(f.data);r=bmesh.ops.create_cube(b,size=1)['verts']
        for p in r:p.co=V((lo+hi)/2+(hi-lo)*np.array(p.co))
        bmesh.ops.bevel(b,geom=list({e for p in r for e in p.link_edges}),offset=.05*K,segments=2,profile=.5,affect='EDGES');b.to_mesh(f.data);b.free()
boots()
Q=grip.bvh(grip.surface(quad))
hits=lambda names,*trees:sum(len(grip.bvh(grip.surface([P[n]])).overlap(t)) for n in names for t in trees)
def legs():
    "Lowest free place for both legs beside the engine: thigh, shin and boot cross neither quad nor body, the boot goes towards the footrest."
    B=P['UpperTorso'].matrix_basis;rot=lambda a,b:a.rotation_difference(b).to_matrix().to_4x4();J=hero.J
    arm=grip.bvh(grip.surface([P['LeftHand'],P['LeftLowerArm']]))
    for q,k in(('Left',1),('Right',-1)):
        body=grip.bvh(grip.surface([P[n] for n in('LowerTorso','LeftHand','LeftLowerArm')]+([P['LeftUpperLeg'],P['LeftLowerLeg'],P['LeftFoot']] if k<0 else [])));h=B@(J[q+'Hip']-J['Root']);u=J[q+'Knee']-J[q+'Hip'];f=J[q+'Ankle']-J[q+'Knee'];best=None
        
        why={}
        for out in(.3,.6,.9,1.3,2):
            for fw in(.4,.15,-.1,-.4,-.8,-1.3):
                for dn in(.1,-.15,-.4,-.7,-1):
                    td=V((k*out,fw,dn)).normalized()
                    for so in(-.1,.1,.3):
                        for sf in(-.2,.1,.4):
                            for yaw in(0,):
                                sd=V((k*so,sf,-1)).normalized();kn=h+td*u.length;an=kn+sd*f.length
                                P[q+'UpperLeg'].matrix_basis=M.Translation(h)@rot(u,td);P[q+'LowerLeg'].matrix_basis=M.Translation(kn)@rot(f,sd);P[q+'Foot'].matrix_basis=M.Translation(an)@rot(f,sd)@Rz(k*yaw);state=[P[q+n].matrix_basis.copy() for n in('UpperLeg','LowerLeg','Foot')]
                                e=(an-V((k*.33,-.02,.42))).length+.12*max(0,abs(so))+.1*(td-sd).length
                                if best and e>=best[0]:continue
                                bpy.context.view_layer.update()
                                r='thigh' if hits((q+'UpperLeg',),Q) else 'shin' if hits((q+'LowerLeg',q+'Foot'),Q) else 'body' if hits((q+'LowerLeg',q+'Foot'),body) else 'arm' if hits((q+'UpperLeg',),arm) else ''
                                if r:why[r]=why.get(r,0)+1;continue
                                best=(e,state,an)
        if not best:print('GRIP legs failed',q,why);continue
        for n,X in zip(('UpperLeg','LowerLeg','Foot'),best[1]):P[q+n].matrix_basis=X
        bpy.context.view_layer.update();print('GRIP leg',q,'ankle',[round(c,2) for c in best[2]],round(best[0],2))
# ---------- left hand around the rubber grip of the bar (the part with 50 corners)
def handle():
    b=bmesh.new();o=next(o for o in quad if o.name.startswith('QuadBar_1D2126'));b.from_mesh(o.data);left=set(b.verts)
    while left:
        st=[left.pop()];c=list(st)
        while st:
            for e in st.pop().link_edges:
                for w in e.verts:
                    if w in left:left.discard(w);st.append(w);c.append(w)
        p=np.array([o.matrix_basis@v.co for v in c])
        if len(c)==50 and p[:,0].min()>.2:m=p.mean(0);a=V(np.linalg.svd(p-m)[2][0]);return V(m),a if a.x>0 else -a
import numpy as np,io,contextlib
def hold_bar():
    c,a=handle();body=grip.bvh(grip.surface([P[n] for n in('UpperTorso','LowerTorso')]));e=a.orthogonal().normalized();best=None;why=dict(far=0,bend=0,hand=0,arm=0,torso=0,free=0)
    for flip in(1,-1):
        for ang in range(0,360,6):
            o=M.Rotation(math.radians(ang),3,a)@e
            if o.y>.3:continue
            for sh in(-.03,-.015,0,.015,.03,.045):
                for pole in((1,.3,-.2),(1,.2,.6),(.6,.8,0),(1,-.4,.6)):
                    def go(deep,sh=sh,flip=flip,o=o,pole=pole):
                        with contextlib.redirect_stdout(io.StringIO()) as t:grip.grip(hero,rig,'Left',c+a*sh,a*flip,o,pole,deep)
                        return t.getvalue().strip()
                    t=go(-.005)
                    why['far' if 'FAR' in t else 'bend' if int(t.split('bend')[1])>105 else 'hand' if hits(('LeftHand',),Q) else 'arm' if hits(('LeftLowerArm','LeftUpperArm'),Q) else 'torso' if hits(('LeftHand','LeftLowerArm'),body) else 'free']+=1
                    if 'FAR' in t or int(t.split('bend')[1])>105 or hits(('LeftHand','LeftLowerArm'),Q,body) or hits(('LeftUpperArm',),Q):continue
                    b=int(t.split('bend')[1])
                    if not best or b<best[0]:best=(b,go,t,sh,ang)
    if not best:print('GRIP bar failed',why);return c
    go=best[1];d=-.005
    while d<.04 and not hits(('LeftHand','LeftLowerArm'),Q,body) :d+=.001;go(d)
    d-=.001;print(go(d),'deep',round(d,3),'shift',best[3]);return c
hold=hold_bar();legs()
if os.environ.get('TRY'):sys.exit()
# ---------- load: every piece is lowered until it touches what is under it
def drop(f,n,x,y,yaw,s,z=3,tint=None):
    old=set(bpy.data.objects);X=T(x,y,z)@Rz(yaw);goods(f,n,X,s,tint);new=[o for o in bpy.data.objects if o not in old and o.name.startswith('Load_')];bpy.context.view_layer.update()
    U=rig.matrix_world.to_3x3()@V((0,0,1));I=rig.matrix_world.inverted();A=grip.surface(new);under=grip.surface([o for o in rig.children if o not in new and o.type=='MESH']);TA,TB=grip.bvh(A),grip.bvh(under);m=9;at=[]
    for S_,Tr,sg in((A,TB,-1),(under,TA,1)):
        for p in grip.samples(S_):
            r=Tr.ray_cast(V(p),U*sg,4)
            if r[0] is not None:at.append((r[3],I@(V(p) if sg<0 else r[0])))
    m=min(a[0] for a in at);on=[a[1] for a in at if a[0]<m+.004]
    for o in new:o.matrix_basis=T(0,0,-(m-.0006))@o.matrix_basis
    bpy.context.view_layer.update();print('GRIP load',n,'z',round(z-m,3),'rests x',round(min(p.x for p in on),2),round(max(p.x for p in on),2),'y',round(min(p.y for p in on),2),round(max(p.y for p in on),2));return z-m
G='line-c/Goods3.blend';CB='stations/Goods.blend'
drop(CB,'Carton',-.285,.90,2,1.25);drop(CB,'Carton',.275,.90,-2,1.25)
drop(G,'ChairCarton',-.30,.92,5,1.25);drop(G,'ChairPaint',.275,.90,0,1.283);drop('r3goods/Goods6.blend','SofaPaint',.12,.905,0,1.75)
goods('line-b/Goods2.blend','StoolPaint',T(1.22,.75,1.87)@Ry(38)@Rx(24),1.35);goods(G,'ChairPaint',T(1.75,1.9,1.25)@Ry(-52)@Rx(-20)@Rz(30),1.35,'F2B632')
crossings=grip.test({'hero':rig},goods=True)
for q in range(90):                                                  # tyre dust as before
    s=rnd.choice((-1,1));d=rnd.random();r0=.10+.26*d;ball((s*(.5+.55*d*rnd.random()),.95+2.0*d,.06+.38*d*rnd.random()),(r0,r0,r0*.9),'DUST',sub=4)
look(cam,(-169.35,54.60,g+1.0),(-170.42,51.0,g+1.46),-5);cd.lens=26;focus=rig.matrix_world@V((0,-.1,1.7));cd.dof.aperture_fstop=1.6
sc.render.resolution_x,sc.render.resolution_y=1920,1080;exec(compile(src[light:],'scene.py','exec'))
from scene_yard import grade
grade(raw,final)
if os.environ.get('ZOOM'):
    W=rig.matrix_world;e=cam.matrix_world.translation;sc.view_settings.view_transform='Standard'
    grip.zooms(os.environ['ZOOM'],{n:(W@V(p),e.lerp(W@V(p),k)) for n,p,k in(('bar',hold,.35),('boot',(.35,-.1,.55),.2),('load',(.1,.9,1.9),.1),('hat',(.3,.3,2.1),.2))}|{'bootside':(W@V((.4,0,.5)),W@V((2,-.7,.9))),'barside':(W@hold,W@(hold+V((.9,-.3,.25))))})

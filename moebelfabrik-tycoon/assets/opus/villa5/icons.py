"""bash run.sh icons.py -- [names]   Camera, light and shot() come unchanged from ../icons/render.py, as in ../market4/icons.py."""
import sys,os,json; ME=os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode=True
want_=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
s=open(os.path.join(ME,'../icons/render.py'),encoding='utf8').read().split("\nshell=")[0]
a=s.index("for f in ('OP_Plot',)"); b=s.index('\n',a); s=s[:a]+"for f in ('OP_Villa5',):"+s[b:]
for x,y in(("if not want or 'Shelf' in want:","if False:"),("os.path.join(HERE,'out',name+'.png')","os.path.join(HERE,'icons',name+'.png')"),("sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []","[]")): assert x in s,x; s=s.replace(x,y)
exec(compile(s,'render.py','exec'))
from mathutils import Matrix as M
sc.render.threads_mode='FIXED'; sc.render.threads=2; bpy.context.view_layer.update(); sys.path.insert(0,ME); import common as K
B,C=K.B,K.C; tau=math.tau
def made(new,f):
    "Parts that exist only for the icons, built with the helpers of the package"
    K.groups.clear(); K.state['m']=M.Identity(4); K.group(new); f()
    for (g,k),bm in list(K.groups.items()):
        me=bpy.data.meshes.new(g+k); bm.to_mesh(me); me.set_sharp_from_angle(angle=math.radians(38)); h=K.COL[k]; me.materials.append(flat(g+k,K.lin(h))); o=bpy.data.objects.new(g+k,me); o.hide_render=True; sc.collection.objects.link(o); groups.setdefault(new,[]).append(o)
    K.groups.clear()
def trophy():
    B('Steel',-.36,.36,-.36,.36,0,.16,.03); B('Brand',-.29,.29,-.29,.29,.155,.40,.03); B('Gold',-.17,.17,-.31,-.28,.21,.34,.01)
    K.kit.lathe('Gold',[(.001,.39),(.22,.39),(.22,.45),(.10,.50),(.065,.60),(.065,.70),(.12,.76),(.25,.84),(.36,1.00),(.41,1.20),(.42,1.42),(.45,1.44),(.45,1.50),(.39,1.50),(.37,1.42),(.35,1.20),(.28,1.02),(.001,.92)],(0,0,0),(0,0,1),28)
    for s in(-1,1): K.kit.tube('Gold',[(s*.38,0,1.38),(s*.66,0,1.40),(s*.68,0,1.10),(s*.50,0,.98),(s*.30,0,.95)],.045,10,.13,5)
    # star on the cup
    K.prism('White',[(r*math.sin(i*tau/10),1.21+r*math.cos(i*tau/10)) for i in range(10) for r in[(.17,.075)[i%2]]],-.45,-.33,'xz')
def target():
    for i,(k,r) in enumerate((('Red',.80),('White',.63),('Red',.46),('White',.29),('Red',.13))): K.kit.cyl(k,(0,.10,1.05),(0,-.02-.022*i,1.05),r,40)
    for s in(-1,1): K.taper('Wood',(s*.62,.22,0),(s*.20,.12,1.10),.09,.09)
    K.taper('Wood',(0,.75,0),(0,.13,1.45),.09,.09); B('Wood',-.52,.52,.13,.20,.30,.39)
    tip,d=K.V((0,-.10,1.05)),K.V((.50,-.80,.36)).normalized(); e=tip+d*1.15; K.kit.cyl('Brand',tip,e,.032,12)
    u=d.cross(K.V((0,0,1))).normalized(); w=u.cross(d)
    for q in(u,w,-u,-w):
        K.kit.loft('Amber',[[p+n for p in(e-d*.30+q*.02,e-d*.20+q*.17,e+d*.06+q*.17,e-d*.02+q*.02)] for n in(q.cross(d)*.012,q.cross(d)*-.012)])
def calendar():
    B('White',-.62,.62,-.06,.06,.02,1.16,.03); B('Brand',-.64,.64,-.08,.08,.90,1.24,.03)
    for x in(-.34,.34): C('Steel',(x,-.092,1.08),(x,-.07,1.08),.085,16); K.kit.tube('Nickel',[(x,-.10,1.08),(x,-.13,1.36),(x,.10,1.36),(x,.10,1.10)],.032,10,.08,4)
    for j in range(3):
        for i in range(4): x,z=-.42+.28*i,.72-.25*j; k='Gold' if (i,j)==(2,1) else 'Nickel'; B(k,x-.095,x+.095,-.085,-.05,z-.08,z+.08,.012)
    K.prism('Brand',[(.06,.47),(.12,.41),(.25,.55),(.21,.60),(.125,.50),(.10,.52)],-.105,-.08,'xz')
made('Pokal',trophy); made('Ziel',target); made('Blatt',calendar)
J={'Villa':dict(show=('VHouse',),yaw=-32,pitch=18),
 'VGarden':dict(show=('VGarden','VBase'),yaw=-30,pitch=30,box=((2.05,-12.42,-.35),(12.42,-1.75,6))),
 'VPool':dict(show=('VPool',),yaw=-30,pitch=30),'VCar':dict(show=('VCar',),yaw=-32,pitch=14),'Statue':dict(show=('Statue',),yaw=-28,pitch=14),
 'Trophy':dict(show=('Pokal',),yaw=-18,pitch=14),'Target':dict(show=('Ziel',),yaw=-26,pitch=10),'Calendar':dict(show=('Blatt',),yaw=-22,pitch=12)}
for k,a in J.items():
    if not want_ or k in want_: shot(k,**a)
import numpy as np
W=np.zeros((512,1024,4),'f'); W[...]=(.80,.86,.93,1)
for i,k in enumerate(J):
    f=os.path.join(ME,'icons',k+'.png')
    if not os.path.exists(f): continue
    im=bpy.data.images.load(f); assert tuple(im.size)==(256,256); q_=np.array(im.pixels[:],'f').reshape(256,256,4); assert q_[...,3].min()==0
    q=W[256*(1-i//4):256*(2-i//4),i%4*256:i%4*256+256]; q[...,:3]=q[...,:3]*(1-q_[...,3:])+q_[...,:3]*q_[...,3:]
im=bpy.data.images.new('S',1024,512); im.pixels=W.ravel(); im.filepath_raw=os.path.join(ME,'views','icons.png'); im.file_format='PNG'; im.save(); print('# Icons',len(J))

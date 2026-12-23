"""bash run.sh icons.py -- [names]   Camera, light and shot() come unchanged from ../icons/render.py, as in ../hall3/icons.py."""
import sys,os,json; ME=os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode=True
want_=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
s=open(os.path.join(ME,'../icons/render.py'),encoding='utf8').read().split("\nshell=")[0]
a=s.index("for f in ('OP_Plot',)"); b=s.index('\n',a); s=s[:a]+"for f in ('OP_Market4','OP_Goods','OP_Goods4','OP_Goods5','OP_Goods6','OP_Van','OP_TruckBig'):"+s[b:]
for x,y in(("if not want or 'Shelf' in want:","if False:"),("os.path.join(HERE,'out',name+'.png')","os.path.join(HERE,'icons',name+'.png')"),("sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []","[]")): assert x in s,x; s=s.replace(x,y)
exec(compile(s,'render.py','exec'))
from mathutils import Matrix as M
sc.render.threads_mode='FIXED'; sc.render.threads=2; bpy.context.view_layer.update()
sys.path.insert(0,ME); import common as K
MAN=json.load(open(os.path.join(ME,'manifest.json'),encoding='utf8')); A=MAN['anchors']; Q=math.pi/2; T=lambda x,y,z=0,t=0: M.Translation((x,y,z))@M.Rotation(t,4,'Z')
def org(k): P=[o.matrix_world@v.co for o in groups[k] for v in o.data.vertices]; return Vector([(min(p[i] for p in P)+max(p[i] for p in P))/2 for i in(0,1)]+[min(p.z for p in P)])
def put(new,src,X):
    c=org(src)
    for o in groups[src][:]: n=o.copy(); n.matrix_world=X@M.Translation(-c)@o.matrix_world; sc.collection.objects.link(n); n.hide_render=True; groups.setdefault(new,[]).append(n)
def made(new,X,f):
    "Small parts that exist only for the icons, built with the helpers of the package"
    K.groups.clear(); K.state['m']=X; K.group(new); f()
    for (g,k),bm in list(K.groups.items()):
        me=bpy.data.meshes.new(g+k); bm.to_mesh(me); me.set_sharp_from_angle(angle=math.radians(38)); h=K.COL[k]; me.materials.append(flat(g+k,[c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in(int(h[i:i+2],16)/255 for i in(0,2,4))])); o=bpy.data.objects.new(g+k,me); o.hide_render=True; sc.collection.objects.link(o); groups.setdefault(new,[]).append(o)
    K.groups.clear(); K.state['m']=M.Identity(4)
B,C=K.B,K.C; K.COL.update(Skin='f0c34a',Shirt='10b673')
def person(shirt,legs,hair,carry=False,apron=False,cap=False):
    "Front -y, 1.5 m"
    for s in(-1,1):
        B(legs,s*.145-.125,s*.145+.125,-.13,.13,.04,.56,.02); B('Panel',s*.145-.128,s*.145+.128,-.17,.135,0,.08,.02)
        if carry: B(shirt,s*.40-.11,s*.40+.11,-.13,.13,.74,1.12,.03); B('Skin',s*.40-.10,s*.40+.10,-.52,.10,.74,.94,.03)
        else: B(shirt,s*.40-.11,s*.40+.11,-.13,.13,.80,1.12,.03); B('Skin',s*.40-.10,s*.40+.10,-.12,.12,.56,.81,.03)
    B(shirt,-.28,.28,-.14,.14,.55,1.12,.03); B('Skin',-.18,.18,-.17,.17,1.13,1.46,.05)
    for s in(-1,1): B('Black',s*.075-.022,s*.075+.022,-.178,-.165,1.30,1.36)
    B('Black',-.06,.06,-.178,-.165,1.21,1.235)
    if cap: B('Brand',-.19,.19,-.18,.18,1.39,1.53,.03); B('Brand',-.17,.17,-.32,-.16,1.39,1.42,.01)
    else: B(hair,-.195,.195,-.15,.195,1.38,1.54,.04); B(hair,-.195,.195,.10,.195,1.18,1.42,.03)
    if apron: B('Brand',-.22,.22,-.16,-.13,.50,.98,.01); B('Panel',-.09,.09,-.168,-.155,.80,.92)
made('Man',T(0,0),lambda:person('Shirt','Steel','WoodD',carry=True)); put('Man','SofaCarton',T(0,-.40,.64))
tx,ty=A['KTill']['staff']['point'][:2]; made('Clerk',T(tx-.12,ty-.47,.04,-Q),lambda:person('Panel','Steel','Black',apron=True))
def wheel():
    n=20; R=.80; K.state['m']=K.state['m']@M.Scale(1.7,4)
    K.kit.lathe('Black',[(R+.10*math.cos(a*math.tau/8),.10*math.sin(a*math.tau/8)) for a in range(8)],(0,0,0),(0,0,1),28,True)
    C('Steel',(0,0,-.07),(0,0,.09),.24,16); C('Brand',(0,0,.08),(0,0,.12),.15,16)
    for t in(math.pi/2*3,math.pi/6,math.pi/6*5): 
        with K.at((0,0,0),(0,0,t)): B('Steel',.15,R,-.075,.075,-.03,.04,.01)
X_=M.Translation((-2.6,-3.6,1.2))@M.Rotation(math.radians(-38),4,'Z')@M.Rotation(math.radians(72),4,'X'); made('Wheel',X_,wheel)
LK=[]; VN=[]
for f,l in(('OP_TruckBig',LK),('OP_Van',VN)):
    m_=json.load(open(os.path.join(ME,'..','r2vehicles/manifest-truckbig.json' if l is LK else 'vehicles/manifest-van.json'),encoding='utf8'))['objects']
    for k in {n.rsplit('_',1)[0] for n in m_}: l.append(k)
assert not set(LK)&set(VN); groups['Lkw']=[o for k in LK for o in groups[k]]; groups['Lieferwagen']=[o for k in VN for o in groups[k]]
P=[o.matrix_world@v.co for o in groups['Lieferwagen'] for v in o.data.vertices]; lo=[min(p[i] for p in P) for i in range(3)]; hi=[max(p[i] for p in P) for i in range(3)]; print('# Van',lo,hi)
px,py=hi[0]+1.15,lo[1]+.9; put('Fracht','Pallet',T(px,py,0,0))
for i in range(12): put('Fracht','Large',T(px+.6*(i%2-.5),py+.39*(i//2%2-.5),.146+.168*(i//4)))
for i,q in enumerate(A['KShelf']['slots']):
    for j,w in enumerate(q['packs']):
        if (i*2+j)%7!=5: put('Regalware',('SofaCarton','VitrineCarton','ClosetCarton')[(i//2)%3],T(*w))
x,y,z=A['KShow1']['top']; put('Muster','SofaPaint',T(x,y,z,Q)@M.Scale(2,4))
J={'Store4':dict(show=('KBase','KWalls','KRoof','KLights'),yaw=-28,pitch=22),
 'MarketShelf':dict(show=('KShelf','Regalware'),yaw=-24,pitch=16,box=((-9.85,-26,-1),(-3.5,-24,4))),
 'Till':dict(show=('KTill',),yaw=-52,pitch=22,box=((-.6,-36,.055),(.6,-32,4))),'Desk':dict(show=('KDesk',),yaw=-52,pitch=22,box=((-.6,-31.3,.055),(.6,-28,4))),
 'Show':dict(show=('KShow1','Muster'),yaw=55,pitch=24),'Customer':dict(show=('Man',),yaw=-28,pitch=14),
 'Cashier':dict(show=('KTill','Clerk'),yaw=-62,pitch=16,box=((-.6,-36,.055),(1.28,-32,4))),
 'Delivery':dict(show=('Lieferwagen','Fracht'),yaw=40,pitch=22),'Driver':dict(show=('Lkw','Wheel'),yaw=-38,pitch=18),'OrderDesk':dict(show=('KOrder',),yaw=-58,pitch=20)}
for k,a in J.items():
    if not want_ or k in want_: shot(k,**a)
import numpy as np
W=np.zeros((512,1280,4),'f'); W[...]=(.80,.86,.93,1)
for i,k in enumerate(J):
    f=os.path.join(ME,'icons',k+'.png')
    if not os.path.exists(f): continue
    im=bpy.data.images.load(f); assert tuple(im.size)==(256,256); q_=np.array(im.pixels[:],'f').reshape(256,256,4); assert q_[...,3].min()==0
    q=W[256*(1-i//5):256*(2-i//5),i%5*256:i%5*256+256]; q[...,:3]=q[...,:3]*(1-q_[...,3:])+q_[...,:3]*q_[...,3:]
im=bpy.data.images.new('S',1280,512); im.pixels=W.ravel(); im.filepath_raw=os.path.join(ME,'views','icons.png'); im.file_format='PNG'; im.save(); print('# Icons',len(J))

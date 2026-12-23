"""bash run.sh icons.py -- [names]   Camera, light and shot() come unchanged from ../icons/render.py, as in ../auto/icons.py."""
import sys,os,json; ME=os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode=True
want_=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
s=open(os.path.join(ME,'../icons/render.py'),encoding='utf8').read().split("\nshell=")[0]
a=s.index("for f in ('OP_Plot',)"); b=s.index('\n',a); s=s[:a]+"for f in ('OP_Hall2','OP_Goods','OP_Goods4','OP_Auto'):"+s[b:]
for x,y in(("if not want or 'Shelf' in want:","if False:"),("os.path.join(HERE,'out',name+'.png')","os.path.join(HERE,'icons',name+'.png')"),("sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []","[]")): assert x in s,x; s=s.replace(x,y)
exec(compile(s,'render.py','exec'))
from mathutils import Matrix as M
sc.render.threads_mode='FIXED'; sc.render.threads=2; bpy.context.view_layer.update()
A=json.load(open(os.path.join(ME,'manifest.json'),encoding='utf8'))['anchors']
def put(new,src,org,x,y,z,t=0):
    for o in groups[src]:
        n=o.copy(); n.matrix_world=M.Translation((x,y,z))@M.Rotation(t,4,'Z')@M.Translation(-Vector(org))@o.matrix_world; sc.collection.objects.link(n); groups.setdefault(new,[]).append(n)
L=(-2.63,2,1.25); Q=math.pi/2
for x,y,z in [A['H2Shelf']['slots'][i] for i in(0,1,2,3,5,8,9,10,12,13)]: put('ShelfLoad','Large',L,x,y,z,Q)
for x,y,z in A['H2Rack']['pallets']:
    put('RackLoad','Pallet',(1.75,2,0),x,y,z)
    for i in range(24): put('RackLoad','Large',L,x+.6*(i%2-.5),y+.39*(i//2%2-.5),z+.146+.168*(i//4))
HALL=('H2Base','H2Left','H2Right','H2Front','H2Back','H2Roof','H2Gate','H2Lights')
J={'Hall2':dict(show=HALL,yaw=-32,pitch=24),'HallShelf':dict(show=('H2Shelf','ShelfLoad'),yaw=62,pitch=18),'PalletRack':dict(show=('H2Rack','RackLoad'),yaw=58,pitch=16),
 'Jack':dict(show=('H2Jack0',),yaw=-52,pitch=24),'JackE':dict(show=('H2Jack1',),yaw=-52,pitch=24),'Office2':dict(show=('TOffice1','TOffice0'),yaw=-62,pitch=20)}
groups['TOffice0']=[o for o in groups['TOffice0'] if max((o.matrix_world@v.co).z for v in o.data.vertices)<9]
for k,a in J.items():
    if not want_ or k in want_: shot(k,**a)
import numpy as np
W=np.zeros((512,768,4),'f'); W[...]=(.80,.86,.93,1)
for i,k in enumerate(J):
    im=bpy.data.images.load(os.path.join(ME,'icons',k+'.png')); assert tuple(im.size)==(256,256); q_=np.array(im.pixels[:],'f').reshape(256,256,4); assert q_[...,3].min()==0; y,x=1-i//3,i%3
    q=W[y*256:y*256+256,x*256:x*256+256]; q[...,:3]=q[...,:3]*(1-q_[...,3:])+q_[...,:3]*q_[...,3:]
im=bpy.data.images.new('S',768,512); im.pixels=W.ravel(); im.filepath_raw=os.path.join(ME,'views','icons.png'); im.file_format='PNG'; im.save(); print('# Icons',len(J))

"""Draft thumbnail 5: the player's own furniture store with customers.
blender -b --factory-startup -P scene_store.py -- [scale%] [samples] [out.png]"""
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent));sys.dont_write_bytecode=True
import bmesh,scene_line as S
from scene_line import *
out=a[2] if len(a)>2 else str(here/'entwurf-5-markt.png')
G3,G5,G6,G7='line-c/Goods3.blend','r2vehicles/Goods5.blend','r3goods/Goods6.blend','r4goods/Goods7.blend';G2='line-b/Goods2.blend'
# ---------- store
shop=model('market4/Market4.blend',lambda g:g not in('KOrder','KPath','KTill') and not g.startswith('KShow'))
no_shadow([o for o in shop if group(o.name) in('KRoof','KWalls','KLights')])
model('market4/Market4.blend',lambda g:g=='KTill',T(-1.7,.7,0))      # till moved closer to the picture
no_shadow(model('plot/Plot.blend',lambda g:g in('Yard','Fence','Plants')))
box((0,-90,-.2),(300,260,.1),'8BC34A',0)
for x,s,c in((-60,24,'6DB33F'),(-12,17,'7CC04A'),(34,26,'6DB33F')):ball((x,-130,-6),(34,16,s),c)
PRICE=(391,150,112,518,420,265)      # sofa, chair, stool, bed, dresser, closet: carton value x 115 % (wm02-economy, wm02-market)
def price(X,n):
    "Dark digits on the sign, like the game's tag (142B47, heavy font)."
    c=bpy.data.curves.new('Price','FONT');f='C:/Windows/Fonts/ariblk.ttf'
    if os.path.exists(f):c.font=bpy.data.fonts.load(f,check_existing=True)
    else:c.offset=.02
    c.body=f'$ {n}';c.align_x='CENTER';c.align_y='CENTER';o=bpy.data.objects.new('Price',c);sc.collection.objects.link(o);bpy.context.view_layer.update()
    k=min(.295/o.dimensions.x,.19/o.dimensions.y);c.materials.append(mat('142B47',.8));o.visible_shadow=False;o.matrix_world=X@T(.487,.46,.76)@Rz(90)@Rx(90)@M.Scale(k,4)
def show(i,x,y,turn,f,n,s,t=0,tint=None):
    "Stand i with a sample on it, moved to x,y and turned; with its price."
    cx,cy=(-9.1,-12.85)[(i+1)%2],(-34.2,-32.25,-29.35,-27.4)[(i-1)//2]
    X=T(x,y,0)@Rz(turn);model('market4/Market4.blend',lambda g:g==f'KShow{i}',X@T(-cx,-cy,0))
    price(X,PRICE[i-1]);new_rig();goods(f,n,X@T(0,0,.24)@Rz(90+t),s,tint)
show(1,-6.75,-30.95,125,G6,'SofaPaint',1.95)
show(2,-8.35,-32.25,115,G3,'ChairPaint',1.8)
show(3,-6.75,-33.0,105,G2,'StoolPaint',1.9)
show(4,-8.15,-34.2,100,G7,'BedPaint',2.1)
show(5,-9.75,-33.7,110,G7,'DresserPaint',2.1)
show(6,-11.4,-34.6,110,G5,'ClosetPaint',2.0)
new_rig()
for i in range(16):
    for d,n in((-.235,(G6,'SofaCarton')),(.235,(G7,'BedCarton'))):goods(*n,T(-11.26+.98*(i%8)+d,-24.7,(.32,1.16)[i//8]),1)
# ---------- customers: same body as the hero, looks from wm02-visitors.luau
LOOKS=(('F2C9A5','E2574C','3B4A5A'),('8D5A3B','4CAF7A','2E3640'),('D7A47C','F0B93A','4A5D78'),('C68B62','8A63C9','32404E'),('F0D0B4','3FA3C8','5B4636'))
def face(skin):
    "Classic smile on skin colour, painted from the front."
    n=256;y,x=np.mgrid[0:n,0:n]/n-.5;x=abs(x);k=np.ones((n,n,4),np.float32);k[...,:3]=[int(skin[i:i+2],16)/255 for i in(0,2,4)]
    r=np.hypot(x,(y-.12)*1.0);dark=(np.hypot((x-.15)/.045,(y-.12)/.085)<1)|((abs(r-.27)<.018)&(y<-.02)&(x<.22));k[dark,:3]=.07
    im=bpy.data.images.new('Face',n,n);im.pixels.foreach_set(k.ravel());f=os.path.join(tempfile.gettempdir(),f'mf-draft-face-{skin}.png');im.filepath_raw=f;im.file_format='PNG';im.save();return f
guests={}
def guest(x,y,turn,look,arms,feet=None,carton=None):
    skin,shirt,legs=LOOKS[look];own=hero.cloth
    def cloth(n,mat):
        if n=='Head':return hero.picture(face(skin),.5,(1.2*hero.K,1.2*hero.K,.6*hero.K))
        return mat(shirt if n=='UpperTorso' or 'UpperArm' in n else legs if 'Leg' in n or n=='LowerTorso' else '2B2B30' if 'Foot' in n else skin,.55)
    hero.cloth=cloth;before=set(bpy.data.objects);r=stand(x,y,.0515,turn,(0,0,.6),Rz(0),Rz(0),arms,feet or FEET);hero.cloth=own
    for o in set(bpy.data.objects)-before:
        if 'Handle' in o.name:bpy.data.objects.remove(o);continue
        if o.name.startswith('Hero_Head'):                               # the face only on the front
            c=np.array([v.co for v in o.data.vertices]);lo,hi=c.min(0),c.max(0);b=bmesh.new()    # plain rounded head of the same size: the avatar's own eye and mouth relief showed through
            bmesh.ops.create_cube(b,size=1);[setattr(v,'co',V((lo+hi)/2+(hi-lo)*np.array(v.co))) for v in b.verts]
            bmesh.ops.bevel(b,geom=b.edges[:],offset=.30*hero.K,segments=10,profile=.5,affect='EDGES');b.normal_update();b.to_mesh(o.data);b.free()
            o.data.materials.append(mat(skin,.5))
            for p in o.data.polygons:p.material_index=int(p.normal.y>-.3);p.use_smooth=True
    if carton:goods(*carton,T(0,-.42,.76),1);grip.carry(hero,r,.21,.76,(-.32,-.30,-.28,-.26,-.24,-.22))
    guests[f'guest{len(guests)}']=r;return r
REST=dict(Left=((.46,-.10,.62),(.8,.3,0),0),Right=((-.46,-.10,.62),(-.8,.3,0),0))
HOLD=dict(Left=((.25,-.42,.78),(.8,.2,-.5),0),Right=((-.25,-.42,.78),(-.8,.2,-.5),0))
WAVE=dict(Left=((.46,-.10,.62),(.8,.3,0),0),Right=((-.56,-.15,1.38),(-.8,.2,-.4),0))
guest(-2.6,-33.3,146,0,REST);guest(-4.05,-33.6,140,3,REST)
guest(-5.35,-33.0,172,1,HOLD,carton=('stations/Goods.blend','Carton'))
guest(-6.45,-35.3,176,4,WAVE)
# ---------- hero welcomes
hx,hy=-4.55,-29.75
r=stand(hx,hy,.045,180,(0,0,.6),Rz(3)@Rx(2),Rz(-4)@Rx(-4)@Ry(5),dict(Left=((.66,-.24,1.16),(.5,.2,-.8),0),Right=((-.54,-.16,1.40),(-.7,.2,-.6),0)),FEET)
focus=V((hx,hy,1.3))
cam=camera((-5.15,-27.6,1.80),(-5.15,-33,1.02),22.5,focus)
sun((.45,-.62,-.62),3.4,(1,.88,.68),3)
area(focus+V((2.4,-1.8,1.6)),focus,60,(.62,.80,1),1.2);area(cam.location+V((.9,.3,1.2)),focus,60,(1,.95,.88),1.4)
area((-7,-30,4.3),(-7,-33,.5),200,(1,.94,.86),4)
grip.test({'hero':r,**guests},goods=True)
if not os.environ.get('DRY'):shoot(out,.8)
if os.environ.get('ZOOM'):
    g=guests['guest2'].matrix_world;h=g@V((0,-.3,.9));W=r.matrix_world
    grip.zooms(os.environ['ZOOM'],dict(faces=(V((-4.6,-33.4,1.35)),V((-4.9,-30.2,1.5))),signs=(V((-7.2,-31.8,.8)),V((-6.0,-28.9,1.4))),carton=(h,h.lerp(cam.location,.3)),side=(h,g@V((1.1,-.7,.9))),hat=(W@V((0,0,1.5)),cam.location.lerp(W@V((0,0,1.5)),-.2)),left=(W@V((.6,-.2,1.2)),cam.location.lerp(W@V((.6,-.2,1.2)),.2)),right=(W@V((-.54,-.2,1.4)),cam.location.lerp(W@V((-.54,-.2,1.4)),.2))))

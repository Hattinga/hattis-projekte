"""Draft thumbnail 3 "lkw": the blue semi with open side wings on the yard, cartons going in, the hero carries one.
blender -b --factory-startup -P scene_truck.py -- lkw [scale%] [samples] [out.png]. World, light and grade come from scene_yard.py."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent))
from scene_yard import *
import bpy,json,grip
kind,pct,spp,out=options('entwurf-3-lkw.png');X=world();haze(.0006);Y=lambda x,y,d=0,z=.022:X@M.Translation((x,y,z))@M.Rotation(RAD(d),4,'Z')
S=Y(42.5,52.4,-90);semi(S,wings=150)                                    # trailer, front to the west, its left side to the south
h=helpers();T,Rx,Ry,Rz,goods,rig,put,mat=[h[k] for k in('T','Rx','Ry','Rz','goods','rig','put','mat')]
G3,G4,G5,G6='line-c/Goods3.blend','truck/Goods4.blend','r2vehicles/Goods5.blend','r3goods/Goods6.blend'
KIND=[(G3,'ChairCarton'),(G4,'TableCarton'),(G5,'ClosetCarton'),(G6,'SofaCarton')]
def load(f,n,X_,s=1):                                                     # goods() hangs things on the rig; these stay in the world
    old=set(bpy.data.objects);goods(f,n,X_,s)
    for o in set(bpy.data.objects)-old:
        if o.name.startswith('Load_'):o.parent=None;o.matrix_world=X_@M.Scale(s,4)
Z0=1.1405+.145
for p,y in enumerate((-1.85,0,1.85)):                                     # three pallets, the last one half full
    for l in range(3):
        for i in range(6):
            if p==1 and l==2 and i>2 or p==2 and (l==2 or l==1 and i%2==0):continue
            f,n=KIND[(p+l)%3];load(f,n,S@M.Translation(((i%2-.5)*.40,y+(i//2-1)*.40,Z0+l*.545))@M.Rotation(RAD(90),4,"Z"),.90)
GP=S@M.Translation((3.1,-1.75,0))@M.Rotation(RAD(82),4,"Z");load(G4,"Pallet",GP)                # next load, waiting on the ground
for i,(a,b,l) in enumerate(((-.4,-.2,0),(0,-.2,0),(.4,-.2,0),(-.4,.2,0),(0,.2,0),(.4,.2,0),(-.4,-.2,1),(0,.2,1))):load(*KIND[i%3],GP@M.Translation((a,b,.146+l*.545)),.90)
cam=camera(S@V((9.4,-3.9,1.6)),S@V((0,-1.75,2.35)),25.5)
if __name__=='__main__':
    P=lambda x,y,d=0,z=0:S@M.Translation((x,y,z))@M.Rotation(RAD(d),4,'Z')
    bpy.context.view_layer.update()
    stand(rig,cam,1.03,-1.62,2.5,turn=-18,lean=5)
    h['hero'].pose(put,mat,(0,0,1.0),Rz(0),Rz(10),dict(Right=((-.285,-.42,1.18),(-1,.2,-.4),0),Left=((.285,-.42,1.18),(1,.2,-.4),0)),
        {q:((k*.08,0,-1),(k*.02,0,-1),Rz(k*10)) for q,k in(('Left',1),('Right',-1))})
    goods('stations/Goods.blend','Carton',T(0,-.53,1.135),1.12);bpy.context.view_layer.update();grip.carry(h['hero'],rig,.2352,1.135,(-.42,-.40,-.38,-.36,-.34,-.32,-.30,-.28,-.26))
    bpy.context.view_layer.update();grip.test({'hero':rig},goods=True)
    light(cam,rig.matrix_world@V((0,-.1,1.7)),sun_yaw=68);render(out,pct,spp)
    if os.environ.get('ZOOM'):
        W=rig.matrix_world;c=cam.matrix_world.translation;grip.zooms(os.environ['ZOOM'],dict(carton=(W@V((0,-.3,1.3)),c.lerp(W@V((0,-.3,1.3)),.35)),side=(W@V((0,-.3,1.25)),W@V((1.3,-1,1.2))),hat=(W@V((0,0,2)),W@V((-.6,-2.2,2.2)))))

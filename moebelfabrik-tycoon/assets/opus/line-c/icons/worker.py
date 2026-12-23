"""Bust with hard hat for the Worker icon. Neutral grey head, no face, blue work vest. Same palette as the stations."""
import sys; from pathlib import Path
sys.dont_write_bytecode=True; sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from common import *
COL.update(Skin='aeb7c2',Shirt='7d8a9c')
def build():
    groups.clear(); state['m']=M.Identity(4); group('Worker')
    def ring(z,a,b,r,y=0,n=4): return [V((sx*(a-r)+r*math.cos(q),y+sy*(b-r)+r*math.sin(q),z)) for sx,sy,q0 in((1,1,0),(-1,1,.5),(-1,-1,1),(1,-1,1.5)) for q in[math.pi*(q0+.5*j/n) for j in range(n+1)]]
    loft('Shirt',[ring(0,.33,.165,.07),ring(.20,.35,.175,.08),ring(.29,.315,.160,.09),ring(.335,.20,.125,.08),ring(.35,.11,.10,.06)])            # shoulders
    loft('Brand',[ring(-.004,.235,.182,.05),ring(.20,.235,.192,.05),ring(.300,.215,.176,.05),ring(.345,.165,.140,.05)])                            # vest
    for s in(-1,1): prism('Safety',[(s*.155,.0),(s*.105,.0),(s*.105,.205),(s*.155,.205)],-.2005,-.176,'xz')
    prism('Safety',[(-.236,.070),(.236,.070),(.236,.120),(-.236,.120)],-.2015,-.170,'xz')
    prism('Panel',[(-.075,.352),(.075,.352),(0,.225)],-.205,-.10,'xz')                                                                              # collar
    kit.cyl('Skin',(0,0,.33),(0,0,.42),.085,20)
    loft('Skin',[ring(.385,.115,.115,.07),ring(.405,.150,.150,.08),ring(.45,.165,.165,.08),ring(.70,.165,.165,.08)])                               # head
    E_=lambda z,a,b,y=0,n=28: [V((a*math.cos(math.tau*i/n),y+b*math.sin(math.tau*i/n),z)) for i in range(n)]
    loft('Safety',[E_(.610,.232,.262,-.032),E_(.628,.236,.268,-.034),E_(.640,.215,.235,-.020)])                                                     # brim
    loft('Safety',[E_(.632,.208,.218)]+[E_(.70+.175*math.sin(t),.206*math.cos(t),.216*math.cos(t)) for t in[math.pi/2*i/7 for i in range(7)]])
    for x,w in((0,.034),(-.085,.022),(.085,.022)):                                                                                                 # ribs
        h=lambda t: (.224*math.cos(t),.70+.189*math.sin(t)-(.017 if x else 0)); k=.90 if x else 1; A=[(k*h(t)[0],h(t)[1]) for t in[math.pi*(i/16) for i in range(17)]]
        prism('Safety',A+[(k*.15*math.cos(t),.68+.10*math.sin(t)) for t in[math.pi*(i/16) for i in range(16,-1,-1)]],x-w/2,x+w/2,'yz')
    out=[]
    for (g,k),bm in list(groups.items()):
        bm.normal_update(); bmesh.ops.triangulate(bm,faces=bm.faces); me=bpy.data.meshes.new(f'{g}_{COL[k].upper()}'); bm.to_mesh(me); bm.free(); me.set_sharp_from_angle(angle=math.radians(38)); me.materials.append(material(k)); out.append(bpy.data.objects.new(me.name,me))
    groups.clear(); return out

"""OP_Goods2: sanded parts, lacquered stool and three consumable packs, local frame, side by side along x at y=2."""
from common import *
import op_goods
def slab(k,c,d,r,t=.006,n=3):
    "Plate with round corners and soft edges; the visible difference to raw boards"
    x,y,z=c; a,b,h=d[0]/2,d[1]/2,d[2]
    def rr(i): return [V((x+sx*(a-r)+(r-i)*math.cos(q),y+sy*(b-r)+(r-i)*math.sin(q),0)) for sx,sy,q0 in((1,1,0),(-1,1,.5),(-1,-1,1),(1,-1,1.5)) for q in[math.pi*(q0+.5*j/n) for j in range(n+1)]]
    loft(k,[[p+V((0,0,z+q)) for p in rr(i)] for q,i in((0,t),(t,0),(h-t,0),(h,t))] if t else [[p+V((0,0,z+q)) for p in rr(0)] for q in(0,h)])
def build():
    reset(); P=dict(Sanded=(-1.6,2,0),StoolPaint=(-.9,2,0),Screws=(-.3,2,0),Lacquer=(.25,2,0),Wrap=(.8,2,0))
    # Sanded: round legs at the bottom, two layers of rounded seat halves on white sheets
    x,y,z=P['Sanded']; group('Sanded')
    slab('Brand',(x,y,z),(.46,.42,.014),.05,.0,2)
    for v in(-.12,.12): box('Panel',(x,y+v,z+.019),(.400,.026,.011),0)
    for j in range(8): q=x-.1645+j*.047; kit.lathe('OakLight' if j%2 else 'Oak',[(.010,0),(.0175,.009),(.0205,.371),(.012,.38)],(q,y-.19,z+.0445),(0,1,0),8)
    zz=z+.0655
    for i in range(2):
        slab('Panel',(x,y,zz),(.415,.385,.007),.055,.0,2); zz+=.0075
        for s in(-1,1): slab('OakLight' if (s>0)==(i>0) else 'Oak',(x+s*.0925,y,zz),(.178,.36,.034),.052,.007,4)
        zz+=.0345
    # Same stool as OP_Goods in one lacquer colour
    group('StoolPaint'); old={k:COL[k] for k in(op_goods.O,op_goods.L,op_goods.K)}; pl,lg=op_goods.plank,op_goods.leg
    op_goods.plank=lambda k,c,d,r=.003,g=None: kit.box('Lack',c,d,r,1,g)
    def leg1(k,a,b,w0,w1,r=.003): kit.loft('Lack',[[V((p[0]+sx*w/2,p[1]+sy*w/2,p[2])) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))] for p,w in((a,w0),(b,w1))],True,r,2)
    op_goods.leg=leg1; op_goods.stool(P['StoolPaint']); op_goods.plank,op_goods.leg=pl,lg
    # Screws: open blue bin, large screw symbol on a white plate, loose screws on top
    x,y,z=P['Screws']; group('Screws'); a,b,h=.26,.20,.115
    def pan(e,f,q): return [V((x-e,y-f,z+q)),V((x+e,y-f,z+q)),V((x+e,y+f,z+q)),V((x-e,y+f,z+q))]
    loft('Brand',[pan(a/2-.014,b/2-.012,0),pan(a/2,b/2,h),pan(a/2-.008,b/2-.008,h),pan(a/2-.020,b/2-.018,.070)],True,0)
    for s in(-1,1): box('Brand',(x,y+s*(b/2-.001),z+h-.006),(a+.012,.012,.014),.003); box('Brand',(x+s*(a/2-.001),y,z+h-.006),(.012,b+.006,.0115),.003)
    def screw(c,rot,L=.075,r=.0065,k='Nickel'):
        with at(c,rot): kit.lathe(k,[(r*2.1,0),(r*2.1,.004),(r,.011),(r,L*.8),(.0008,L)],(0,0,0),(1,0,0),8); box('Seal',(-.0006,0,0),(.0032,r*2.6,.0032),0); box('Seal',(-.0006,0,0),(.0018,.0032,r*2.6),0)
    box('Steel',(x,y,z+.082),(a-.034,b-.030,.014),0)
    for i in range(9):
        q=1.1*i+.4; u=-.064+(i%3)*.064-.036*math.cos(q); v=-.046+(i//3)*.046-.036*math.sin(q); screw((x+u,y+v,z+.101+.006*(i%2)),(0,.10*(-1)**i,q))
    for r in(0,math.pi):
        with at((x,y,z),(0,0,r)), at((0,-b/2+.0045,.055),(-.105,0,0)):
            box('Panel',(0,-.002,0),(.170,.006,.068),.002); f=-.0068
            prism('Steel',[(-.066,-.024),(-.052,-.024),(-.040,-.010),(.040,-.010),(.066,0),(.040,.010),(-.040,.010),(-.052,.024),(-.066,.024)],f,f+.004,'xz')
            for i in range(5): prism('Steel',[(-.028+i*.016,-.017),(-.021+i*.016,-.017),(-.015+i*.016,.017),(-.022+i*.016,.017)],f-.0013,f+.003,'xz')
    # Lacquer: two cans in a carton tray, drop symbol
    x,y,z=P['Lacquer']; group('Lacquer'); a,b=.32,.17
    box('Carton',(x,y,z+.0050),(a-.004,b-.004,.009),0)
    for s in(-1,1): box('Carton',(x,y+s*(b/2-.003),z+.028),(a-.003,.006,.056),0); box('Carton',(x+s*(a/2-.003),y,z+.0275),(.006,b-.0125,.053),0)
    for s in(-1,1):
        u=x+s*.077; kit.cyl('Nickel',(u,y,z+.0105),(u,y,z+.154),.070,20); kit.cyl('Lack',(u,y,z+.030),(u,y,z+.134),.0722,20)
        ring('Nickel',(u,y,z+.150),.058,.0735,.011,seg=20); kit.cyl('Nickel',(u,y,z+.151),(u,y,z+.1575),.055,18); kit.cyl('Lack',(u,y,z+.1565),(u,y,z+.1605),.030,14)
        for q in(-1,1):
            f=y+q*.0715; drop=[(u,.126)]+[(u+.021*math.cos(t),.088+.021*math.sin(t)) for t in[math.radians(d) for d in range(28,-209,-26)]]
            prism('Panel',[(p,z+w) for p,w in drop],min(f,f+q*.004),max(f,f+q*.004),'xz')
    # Wrap: foam roll with two blue bands
    x,y,z=P['Wrap']; group('Wrap'); r,L=.082,.36; prof=[(.020,0),(r-.004,0)]; n=5
    for i in range(n): d=L/n; u=d*i; prof+=[(r-.002,u+.14*d),(r-.002,u+.86*d),(r-.006,u+d)]
    kit.lathe('Panel',prof+[(.020,L)],(x,y-L/2,z+r),(0,1,0),16,True)
    for s in(-1,1):
        ring('Brand',(x,y+s*.100-.014,z+r),r-.010,r,.028,(0,1,0),16)
        for q in(.040,.062): ring('Nickel',(x,y+s*(L/2+.0004)-.001,z+r),q-.0025,q+.0025,.002,(0,1,0),14)
        ring('Carton',(x,y+s*(L/2-.012)-.014,z+r),.013,.0215,.028,(0,1,0),8)
    finish('Goods2','local',7500,dict(collision=[],cells={k:dict(origin=list(v),note='Unterkante Mitte') for k,v in P.items()},
        goods=dict(note='Ware mit origin auf goods.Station oder goods.Output der Stationen setzen'),replaces=[]))
    m=json.loads((ME/'manifest-goods2.json').read_text(encoding='utf8')); assert max(m['groups'].values())<=1500,m['groups']

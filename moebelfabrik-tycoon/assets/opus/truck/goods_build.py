"""OP_Goods4: side table as third product and the empty pallet, local frame, side by side along x at y=2. Front is -Y.  bash run.sh goods_build.py"""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
ME=Path(__file__).resolve().parent; sys.path[:0]=[str(ME),str(ME.parent/'line-c')]
from common import *
from op_goods3 import slab,strap            # both paint in 'Teal', which is the table colour here
from pallet import pallet
ME=Path(__file__).resolve().parent; lib.HERE=ME; COL.update(Teal='e5673b',Pale='f0cfa0',Cream='f8e3c4')
O,L,K='Oak','OakLight','OakDark'; HT=.54; TOP=.026
def table(c,paint=False):
    x,y,z=c
    def pl(k,p,d,r,g): (kit.box('Teal',p,d,r,1,g) if paint else plank(k,p,d,r,g))
    def lg(k,a,b,w0,w1):
        if paint: kit.loft('Teal',[[V((p[0]+sx*w/2,p[1]+sy*w/2,p[2])) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))] for p,w in((a,w0),(b,w1))],True,.003,2)
        else: leg(k,a,b,w0,w1)
    zt=z+HT-TOP/2
    for j,t in enumerate((L,O,L)): pl(t,(x,y-.1355+j*.1355,zt),(.362,.134,TOP),.005,0)
    for s in(-1,1): pl(K,(x+s*.1965,y,zt),(.029,.420,TOP+.004),.005,1)                  # end cleats
    for sx in(-1,1):
        for sy in(-1,1): lg(O if sx*sy>0 else L,(x+sx*.172,y+sy*.172,z),(x+sx*.165,y+sy*.165,z+HT-TOP+.003),.022,.036)
    for s in(-1,1): pl(K,(x,y+s*.168,z+HT-TOP-.030),(.300,.018,.060),.003,0); pl(K,(x+s*.168,y,z+HT-TOP-.030),(.018,.300,.060),.003,1)
    for s in(-1,1): pl(K,(x+s*.1705,y,z+.145),(.018,.318,.026),.003,1)                       # shelf bearers
    for j in range(4): pl((L,O,L,O)[j],(x,y-.114+j*.076,z+.165),(.366,.066,.016),.003,0)
def build():
    reset(); P=dict(TableKit=(-1.75,2,0),TableSanded=(-1.0,2,0),Table=(-.35,2,0),TablePaint=(.20,2,0),TableCarton=(.75,2,0),Pallet=(1.75,2,0))
    # Kit: top boards below, legs and shelf slats above, aprons and cleats on top, two bands
    x,y,z=P['TableKit']; group('TableKit')
    for j,t in enumerate((L,O,L)): plank(t,(x,y-.1355+j*.1355,z+.0147),(.362,.134,TOP),.004,0)
    for j,t in enumerate((O,L,O)): plank(t,(x,y-.1355+j*.1355,z+.036),(.350,.120,.0175),.003,0)      # shelf slats, two abreast
    zz=z+.0465
    for j,v in enumerate((-.176,-.130,.130,.176)): rod((O,L,O,L)[j],x,y+v,zz+.018,(-1)**j)
    for j in range(4): plank((K,O,K,O)[j],(x+(-.012,.010)[j%2],y-.078+j*.052,zz+.018),(.420,.048,.036),.004,0)
    zz+=.0375
    for j in range(4): plank((K,L,K,L)[j],(x+(.008,-.010)[j%2],y-.114+j*.076,zz+.009),(.300,.066,.018),.003,0)
    for s in(-1,1): plank(L if s<0 else K,(x,y+s*.050,zz+.0325),(.400,.034,.028),.003,0)
    for u in(-.115,.115): strap(x+u,y,z,[(-.2055,0),(.2055,0),(.2055,.0835),(.150,.1035),(.070,.1325),(-.070,.1325),(-.150,.1035),(-.2055,.0835)]); box('Steel',(x+u,y,z+.1345),(.036,.034,.006),0)
    # Sanded: tray, legs and aprons below, white sheet, rounded top boards, cleats beside them
    x,y,z=P['TableSanded']; group('TableSanded'); a,b='Pale','Cream'
    slab('Teal',(x,y,z),(.57,.41,.014),.05,0,2)
    for u in(-.19,.19): box('Panel',(x+u,y,z+.019),(.026,.370,.011),0)
    zz=z+.0245
    for j,v in enumerate((-.166,-.122,.122,.166)): rod((a,b)[j%2],x,y+v,zz+.018,(-1)**j,'round')
    for j in range(4): kit.box((b,a)[j%2],(x,y-.072+j*.048,zz+.016),(.340,.042,.032),.007,1,0)
    zz+=.0365; slab('Panel',(x,y,zz),(.50,.350,.006),.045,0,2); zz+=.0065
    for j in range(3): slab((b,a,b)[j],(x-.055,y-.112+j*.112,zz),(.362,.106,.026),.020,.006,3)
    for j in range(2): slab((a,b)[j],(x+.160+j*.044,y,zz),(.036,.330,.026),.014,.006,3)
    group('Table'); table(P['Table']); group('TablePaint'); table(P['TablePaint'],True)
    # Carton: same build as chair and stool carton, table symbol from the front
    x,y,z=P['TableCarton']; group('TableCarton'); a,hh=.43,.592
    box('Carton',(x,y,z+hh/2),(a,a,hh),.006); box('Seal',(x,y,z+hh+.0001),(a-.03,.0035,.002),0)
    box('Tape',(x,y,z+hh+.0002),(a-.008,.052,.0042),0); box('Teal',(x,y,z+.042),(a+.0026,a+.0026,.036),0)
    for s in(-1,1): box('Tape',(x+s*(a/2+.0002),y,z+hh-.048),(.0022,.052,.088),0); box('Seal',(x+s*(a/2+.0004),y,z+.39),(.002,.10,.032),0)
    for r in(0,math.pi):
        with at((x,y,z),(0,0,r)):
            f=-a/2-.0006; g=(f-.0013,f+.0013); m=-.030
            box('Steel',(m,f,.437),(.260,.0026,.030),0); box('Steel',(m,f,.398),(.190,.0038,.024),0)
            for s in(-1,1): prism('Steel',[(m+s*.105-.013,.4215),(m+s*.105+.013,.4215),(m+s*.111+.009,.160),(m+s*.111-.009,.160)],*g,'xz')
            box('Steel',(m,f,.235),(.194,.0038,.018),0)
            for u in(.130,.175): prism('Teal',[(u-.006,.110),(u+.006,.110),(u+.006,.150),(u+.018,.150),(u,.177),(u-.018,.150),(u-.006,.150)],*g,'xz')
            box('Teal',(.1525,f,.095),(.075,.003,.009),0)
    group('Pallet'); pallet(P['Pallet'],O,L,K,.003,False,'Nickel')
    finish('Goods4','local',7500,dict(collision=[],cells={k:dict(origin=list(v),note='Unterkante Mitte') for k,v in P.items()},
        goods=dict(note='Ware mit origin auf Station (0,929 m) oder Ablage (0,769 m) setzen, Vorderseite des Tischs ist -Y'),replaces=[]))
    p=ME/'manifest-goods4.json'; m=json.loads(p.read_text(encoding='utf8')); LIM=dict(TableKit=(.58,.42,.15),TableSanded=(.58,.42,.15),Table=(.44,.44,.6),TablePaint=(.44,.44,.6),TableCarton=(.44,.44,.6),Pallet=(1.2005,.8005,.146))
    for g,c in m['cells'].items():
        e=[o for n,o in m['objects'].items() if n.rsplit('_',1)[0]==g]; lo=np.min([np.subtract(o['center'],np.divide(o['size'],2)) for o in e],0); hi=np.max([np.add(o['center'],np.divide(o['size'],2)) for o in e],0)
        c['size']=[round(float(v),4) for v in hi-lo]; print('#',g,'Mass',c['size'],'Versatz',np.round((lo+hi)[:2]/2-c['origin'][:2],4),'z0',round(float(lo[2]),4)); assert abs(lo[2])<2e-4 and all(q<=l+1e-4 for q,l in zip(c['size'],LIM[g])),g
    p.write_text(json.dumps(m,indent=1),encoding='utf8')
def rod(k,x,y,z,s,kind=''):
    "Table leg lying along x, thick end at s"
    if kind: return kit.tube(k,[(x-s*.257,y,z),(x-s*.250,y,z),(x+s*.250,y,z),(x+s*.257,y,z)],.018,8,radii=[.008,.0125,.018,.012])
    ends['on']=True; loft(k,[[V((x+a,y+u*w/2,z-.018+(v+1)*w/2)) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))] for a,w in((-s*.257,.022),(s*.257,.036))],True,.003,0); ends['on']=False
build()

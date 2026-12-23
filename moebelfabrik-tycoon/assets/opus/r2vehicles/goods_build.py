"""OP_Goods5: wardrobe with two doors as fourth product, local frame, side by side along x at y=2. Front is -Y.  bash run.sh goods_build.py"""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
ME=Path(__file__).resolve().parent; sys.path[:0]=[str(ME.parent/'line-c')]; sys.path.append(str(ME.parent/'truck'))
from common import *
from op_goods3 import slab,strap            # both paint in 'Teal', which is the wardrobe colour here
import pallet                               # repairs the bevel of kit.loft
ME=Path(__file__).resolve().parent; lib.HERE=ME; COL.update(Teal='a83db2',Lilac='d391dc',Pale='f0cfa0',Cream='f8e3c4')
O,L,K='Oak','OakLight','OakDark'; HT=.590; WD,DP=.390,.262      # body width and depth; cornice and plinth are wider
def closet(c,paint=False):
    x,y,z=c
    def pl(k,p,d,r=.003,g=2,v='Teal'): p=(x+p[0],y+p[1],z+p[2]); (kit.box(v,p,d,r,1,g) if paint else plank(k,p,d,r,g))
    f=-DP/2
    for sx in(-1,1):
        for sy in(-1,1): pl(K,(sx*.176,sy*.108,.016),(.040,.040,.032),.004)
    pl(K,(0,0,.050),(.408,.280,.036),.004,0)                                              # plinth
    for s in(-1,1): pl(O,(s*(WD/2-.008),0,.306),(.016,DP,.478),.002)                       # sides
    pl(O,(0,DP/2-.006,.306),(WD-.034,.012,.476),0); pl(L,(0,0,.074),(WD-.034,DP-.028,.012),0,0)
    pl(O,(0,0,.551),(.404,.276,.016),.003,0); pl(K,(0,0,.5745),(.424,.296,.031),.007,0)      # cornice in two steps
    box('Seal',(x,y+f+.012,z+.306),(WD-.036,.006,.474),0)                                  # dark joint behind the doors
    w,h,cz=.1825,.462,.306
    for s in(-1,1):
        u=s*(w/2+.0035); st=.034; a=f-.004                                                # door frame, panel set back
        for q in(-1,1): pl(L,(u+q*(w-st)/2,a,cz),(st,.020,h),.003)
        for zz,t in((cz+h/2-st/2,st),(cz-h/2+st/2,st),(cz-.055,.030)): pl(L,(u,a,zz),(w-2*st+.002,.0185,t),.002,0)
        pl(K,(u,a+.005,cz),(w-2*st+.004,.006,h-2*st+.004),0,v='Lilac')
        n=(x+s*.0165,y+a-.010,z+.318); box('Steel' if not paint else 'Pale',(n[0],n[1]-.010,n[2]),(.011,.010,.090),.003)
        for q in(-.034,.034): box('Steel' if not paint else 'Pale',(n[0],n[1]-.003,n[2]+q),(.009,.010,.010),0)
def doors(c,z,soft=False):
    "Two doors lying side by side, handles towards the middle; this is what makes the packages readable from above"
    x,y=c; a,b=('Cream','Pale') if soft else (L,K); lx,wy,t=.500,.180,.020; st=.034; pl=(lambda k,p,d,r,g:kit.box(k,p,d,r,2 if soft else 1,g)) if soft else plank
    for s in(-1,1):
        v=y+s*(wy/2+.006)
        for q in(-1,1): pl(a,(x,v+q*(wy-st)/2,z+t/2),(lx,st,t),.005 if soft else .003,0)
        for q in(-lx/2+st/2,.055,lx/2-st/2): pl(a,(x+q,v,z+t/2),(st-.002,wy-2*st+.002,t-.0012),.003,1)
        pl(b,(x,v,z+.006),(lx-2*st+.004,wy-2*st+.004,.008),0,0)
def build():
    reset(); P=dict(ClosetKit=(-1.75,2,0),ClosetSanded=(-1.0,2,0),Closet=(-.35,2,0),ClosetPaint=(.20,2,0),ClosetCarton=(.75,2,0))
    # Kit: back boards, the two sides, plinth and cornice strips, doors on top, two bands
    x,y,z=P['ClosetKit']; group('ClosetKit'); BW=.398
    for j,t in enumerate((L,O,L)): plank(t,(x,y-.1330+j*.1330,z+.0127),(.530,.1315,.022),.003,0)
    for j,t in enumerate((O,K,O)): plank(t,(x+(-.012,.012,-.006)[j],y-.1330+j*.1330,z+.0352),(.545,.1290,.022),.003,0)
    zz=z+.0467
    for j,(t,w,l) in enumerate(((K,.034,.424),(L,.082,.470),(O,.115,.440),(L,.082,.470),(K,.034,.424))): plank(t,(x+(.010,-.012)[j%2],y+(-.177,-.115,0,.115,.177)[j],zz+.012),(l,w,.024),.003,0)
    doors((x,y),zz+.0245)
    top=.0712+.020+.0004
    for u in(-.135,.135): strap(x+u,y,z,[(-.2015,0),(.2015,0),(.2015,.050),(.1905,top+.0025),(-.1905,top+.0025),(-.2015,.050)]); box('Steel',(x+u,y+.10,z+top+.004),(.036,.034,.006),0)
    # Sanded: tray, rounded boards, white sheet, the two doors and the cornice
    x,y,z=P['ClosetSanded']; group('ClosetSanded'); a,b='Pale','Cream'
    slab('Teal',(x,y,z),(.57,.41,.014),.05,0,2)
    for u in(-.19,.19): box('Panel',(x+u,y,z+.019),(.026,.370,.011),0)
    zz=z+.0245
    for j in range(3): slab((b,a,b)[j],(x,y-.122+j*.122,zz),(.530,.116,.022),.016,.005,2)
    zz+=.0225; slab('Panel',(x,y,zz),(.545,.385,.006),.045,0,2); zz+=.0065
    doors((x-.012,y),zz,True); slab(a,(x+.2600,y,zz),(.028,.360,.022),.010,.005,2)
    group('Closet'); closet(P['Closet']); group('ClosetPaint'); closet(P['ClosetPaint'],True)
    # Carton: same build as the other cartons, wardrobe symbol on both long sides
    x,y,z=P['ClosetCarton']; group('ClosetCarton'); a,hh=.43,.594
    box('Carton',(x,y,z+hh/2),(a,a,hh),.006); box('Seal',(x,y,z+hh+.0001),(a-.03,.0035,.002),0)
    box('Tape',(x,y,z+hh+.0002),(a-.008,.052,.0042),0); box('Teal',(x,y,z+.042),(a+.0026,a+.0026,.036),0)
    for s in(-1,1): box('Tape',(x+s*(a/2+.0002),y,z+hh-.048),(.0022,.052,.088),0); box('Seal',(x+s*(a/2+.0004),y,z+.39),(.002,.10,.032),0)
    for r in(0,math.pi):
        with at((x,y,z),(0,0,r)):
            f=-a/2-.0006; m=-.040; q=lambda k,u0,u1,v0,v1,t=.0026: box(k,(m+(u0+u1)/2,f,(v0+v1)/2),(u1-u0,t,v1-v0),0)
            q('Steel',-.112,.112,.474,.498); q('Steel',-.100,-.084,.156,.474); q('Steel',.084,.100,.156,.474); q('Steel',-.084,.084,.168,.186,.0038); q('Steel',-.0055,.0055,.186,.474,.0038)
            for s in(-1,1): q('Steel',*sorted((s*.100,s*.076)),.128,.156,.0032); q('Steel',*sorted((s*.018,s*.028)),.292,.360,.0032)
            for u in(.130,.175): prism('Teal',[(u-.006,.110),(u+.006,.110),(u+.006,.150),(u+.018,.150),(u,.177),(u-.018,.150),(u-.006,.150)],f-.0013,f+.0013,'xz')
            box('Teal',(.1525,f,.095),(.075,.003,.009),0)
    finish('Goods5','local',7500,dict(collision=[],cells={k:dict(origin=list(v),note='Unterkante Mitte') for k,v in P.items()},
        goods=dict(note='Ware mit origin auf Station (0,929 m) oder Ablage (0,769 m) setzen, Vorderseite des Schranks ist -Y'),replaces=[]))
    p=ME/'manifest-goods5.json'; m=json.loads(p.read_text(encoding='utf8')); LIM=dict(ClosetKit=(.58,.42,.15),ClosetSanded=(.58,.42,.15),Closet=(.44,.44,.6),ClosetPaint=(.44,.44,.6),ClosetCarton=(.44,.44,.6))
    for g,c in m['cells'].items():
        e=[o for n,o in m['objects'].items() if n.rsplit('_',1)[0]==g]; lo=np.min([np.subtract(o['center'],np.divide(o['size'],2)) for o in e],0); hi=np.max([np.add(o['center'],np.divide(o['size'],2)) for o in e],0)
        c['size']=[round(float(v),4) for v in hi-lo]; print('#',g,'Mass',c['size'],'Versatz',np.round((lo+hi)[:2]/2-c['origin'][:2],4),'z0',round(float(lo[2]),4)); assert abs(lo[2])<2e-4 and all(q<=l+1e-4 for q,l in zip(c['size'],LIM[g])),g
    p.write_text(json.dumps(m,indent=1),encoding='utf8')
build()

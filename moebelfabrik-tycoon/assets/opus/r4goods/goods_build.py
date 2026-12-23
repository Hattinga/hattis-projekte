"""OP_Goods7: single bed and chest of drawers as seventh and eighth product, local frame, side by side along x at y=2. Front is -Y, headboard at +X.  bash run.sh goods_build.py"""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
ME=Path(__file__).resolve().parent; sys.path[:0]=[str(ME.parent/'line-c')]; sys.path.append(str(ME.parent/'truck'))
from common import *
from op_goods3 import slab,strap,crown      # paint in 'Teal', which is the main colour of each product here
import pallet                               # repairs the bevel of kit.loft
ME=Path(__file__).resolve().parent; lib.HERE=ME
# Teal/Lilac = main and second tone of the bed; the groups of the chest are moved to Sun/Butter at the end
COL.update(Teal='4caf3c',Lilac='bfe59a',Sun='f7c21c',Butter='ffeaa0',Pale='f0cfa0',Cream='f8e3c4',Rough='be8452',Rough2='9a6238')
END.update(Rough='Oak',Rough2='Oak')        # rough sawn timber: dark faces, light ends
O,L,K,R,D='Oak','OakLight','OakDark','Rough','Rough2'; BEV=.003
def flat(k,c,d,g=None): plank(k,c,d,0,g)    # 12 triangles, end grain in the second wood tone
def raw(k,c,d,g=None,r=BEV): plank(k,c,d,r,g)
def dome(a,b,z0,z1,r,n=4):
    "Outline with rounded top between a and b"
    return [(a,z0),(b,z0)]+[((b-r if i<=n else a+r)+r*math.cos(t),z1-r+r*math.sin(t)) for i,t in [(i+(j*(n+1)),math.pi/2*(i/n+j)) for j in(0,1) for i in range(n+1)]]
def rim(k,x0,x1,y,z,w,h,up,on,n=6):
    "Arched cap on a head or foot board"
    ends['on']=on; prism(k,[(y+a,z+b) for a,b in crown(w,h,up,n)],x0,x1,'yz',grain=1); ends['on']=False
def bed(c,soft=False):
    x,y,z=c; f=(lambda k,q,d,r=0,g=2:kit.box('Teal',(x+q[0],y+q[1],z+q[2]),d,r,1,g)) if soft else (lambda k,q,d,r=0,g=2:plank(k,(x+q[0],y+q[1],z+q[2]),d,r,g))
    for u,h in((.195,.262),(-.195,.158)):
        for s in(-1,1): f(O,(u,s*.119,h/2),(.030,.032,h),BEV)
        rim('Teal' if soft else K,x+u-.017,x+u+.017,y,z+h-.001,.270,.016,.034 if u>0 else .014,not soft)
    for s in(-1,1): f(O,(0,s*.121,.083),(.362,.018,.046),0 if soft else BEV,0)
    if soft:
        kit.box('Lilac',(x+.195,y,z+.166),(.016,.208,.194),0); kit.box('Lilac',(x-.195,y,z+.108),(.016,.208,.102),0)
        kit.box('Panel',(x+.0015,y,z+.143),(.352,.240,.056),.014,1)                                          # mattress
        kit.box('Lilac',(x-.058,y,z+.139),(.242,.270,.092),.017,2)                                            # duvet hangs over the rails
        kit.box('Panel',(x+.063,y,z+.1405),(.046,.2715,.097),.017,1)                                          # turned back edge
        for u in(-.125,-.060): prism('Teal',[(y+a,z+b) for a,b in dome(-.1362,.1362,.105,.1863,.0175,2)],x+u-.012,x+u+.012,'yz')                     # stripes
        kit.box('Panel',(x+.133,y,z+.186),(.074,.196,.044),.019,2); return
    for v in(-.084,-.042,0,.042,.084): f(L,(.195,v,.166),(.014,.036,.194))
    for v in(-.084,-.042,0,.042,.084): f(L,(-.195,v,.108),(.014,.036,.102))
    for i in range(6): f(L,((i-2.5)*.060,0,.1115),(.034,.258,.011),0,1)
    kit.box('Panel',(x+.0015,y,z+.145),(.352,.236,.056),.014,2)
    for v in(-.066,0,.066): box('OakLight',(x+.0015,y+v,z+.1697),(.322,.016,.009),0)
def dresser(c,paint=False):
    x,y,z=c; y+=.0035; f=(lambda k,q,d,r=0,g=0,v='Teal':kit.box(v,(x+q[0],y+q[1],z+q[2]),d,r,1,g)) if paint else (lambda k,q,d,r=0,g=0,v='':plank(k,(x+q[0],y+q[1],z+q[2]),d,r,g))
    leg=lambda a,b,w0,w1: loft('Teal' if paint else O,[[V((x+p[0]+i*w/2,y+p[1]+j*w/2,z+p[2])) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))] for p,w in((a,w0),(b,w1))])
    for s in(-1,1):
        for v in(-1,1): leg((s*.188,v*.104,0),(s*.166,v*.090,.072),.020,.036)
        f(O,(s*.188,0,.202),(.024,.236,.268),BEV,2); f(L,(s*.1995,0,.202),(.006,.170,.200),0,2,'Lilac')
    f(K,(0,0,.202),(.354,.206,.262),0,0,'Seal' if paint else ''); f(O,(0,-.106,.076),(.360,.020,.016)); f(L,(0,.106,.202),(.330,.008,.225),0,0,'Lilac')
    f(O,(0,0,.346),(.424,.260,.022),.004)
    ends['on']=not paint; prism('Teal' if paint else K,[(x+a,z+.356+b) for a,b in crown(.380,.010,.026,8)],y+.104,y+.122,'xz',grain=0); ends['on']=False
    for u,w,h,q in((-.0885,.169,.066,.297),(.0885,.169,.066,.297),(0,.346,.078,.219),(0,.346,.084,.132)):
        f(L,(u,-.113,q),(w,.020,h),.004,0,'Lilac')
        for e in((0,) if w<.2 else(-.0885,.0885)): kit.cyl('Seal' if paint else K,(x+u+e,y-.121,z+q),(x+u+e,y-.137,z+q),.0125,8)
def base(x,y,z,A,B):
    "Two layers of rough boards under every kit, bottom rests on the straps, ends staggered"
    for j,t in enumerate(A): raw(t,(x+(.004,-.006,.002)[j],y-.1330+j*.1330,z+.0127),(.530,.1315,.022),0)
    for j,t in enumerate(B): flat(t,(x+(-.012,.012,-.006)[j],y-.1330+j*.1330,z+.0352),(.545,.1290,.022),0)
    return z+.0464
def tray(x,y,z):
    "Coloured tray, runners, a layer of boards and a sheet in the product colour; returns the top of the sheet"
    slab('Teal',(x,y,z),(.57,.41,.014),.05,0,2)
    for u in(-.19,.19): box('Panel',(x+u,y,z+.0185),(.026,.370,.011),0)
    for j in range(3): kit.box('Cream',(x,y-.122+j*.122,z+.0345),(.530,.116,.022),0)
    slab('Teal',(x,y,z+.0453),(.556,.396,.006),.045,0,2); return z+.0513
def bands(x,y,z,top):
    for u in(-.140,.140): strap(x+u,y,z,[(-.2015,0),(.2015,0),(.2015,.050),(.1985,top+.0028),(-.1985,top+.0028),(-.2015,.050)])
def carton(g,c,bands,icon,panel=None,ink='Teal'):
    "Same build as the other cartons; bands: (height, width) of the coloured stripes, panel: coloured field behind the symbol, ink: colour of the arrows"
    x,y,z=c; group(g); a,hh=.43,.594
    box('Carton',(x,y,z+hh/2),(a,a,hh),.006); box('Seal',(x,y,z+hh+.0001),(a-.03,.0035,.002),0); box('Tape',(x,y,z+hh+.0002),(a-.008,.052,.0042),0)
    for h,w in bands: box('Teal',(x,y,z+h),(a+.0044,a+.0044,w),0)
    for s in(-1,1): box('Tape',(x+s*(a/2+.0002),y,z+hh-.048),(.0022,.052,.088),0); box('Seal',(x+s*(a/2+.0004),y,z+.39),(.002,.10,.032),0)
    for r in(0,math.pi):
        with at((x,y,z),(0,0,r)):
            f=-a/2-.0006
            if panel: box('Teal',((panel[0]+panel[1])/2,f+.0012,(panel[2]+panel[3])/2),(panel[1]-panel[0],.0036,panel[3]-panel[2]),0); f-=.0005
            icon(lambda k,u0,u1,v0,v1,t=.0026: box(k,((u0+u1)/2,f,(v0+v1)/2),(u1-u0,t,v1-v0),0),lambda k,P: prism(k,P,f-.0013,f+.0013,'xz'))
            f=-a/2-.0006
            for u in(.130,.175): prism(ink,[(u-.006,.110),(u+.006,.110),(u+.006,.150),(u+.018,.150),(u,.177),(u-.018,.150),(u-.006,.150)],f-.0013,f+.0013,'xz')
            box(ink,(.1525,f,.095),(.075,.003,.009),0)
def bed_icon(q,pr):
    "Side view: tall head post, low foot post, rail, pillow and duvet"
    pr('Steel',dome(.146,.178,.205,.490,.014,2)); pr('Steel',dome(-.178,-.146,.205,.385,.014,2)); q('Steel',-.146,.146,.242,.288)
    pr('Steel',dome(-.136,.044,.299,.392,.036,3)); pr('Steel',dome(.055,.136,.299,.362,.024,3))
def dresser_icon(q,pr):
    "Front view: top board, four drawers with knobs in the field colour, legs"
    m=-.030; q('Steel',m-.128,m+.128,.432,.450)
    for u0,u1,v0,v1 in((-.118,-.004,.372,.424),(.004,.118,.372,.424),(-.118,.118,.304,.364),(-.118,.118,.232,.296)):
        q('Steel',m+u0,m+u1,v0,v1)
        for k in([(u0+u1)/2] if u1-u0<.15 else[-.061,.061]): q('Teal',m+k-.010,m+k+.010,(v0+v1)/2-.010,(v0+v1)/2+.010,.0052)
    for s in(-1,1): pr('Steel',[(m+s*.112,.224),(m+s*.086,.224),(m+s*.104,.190),(m+s*.118,.190)])
def deep(f): state['m']=M.Translation((0,2,0))@M.Diagonal((1,f,1,1))@M.Translation((0,-2,0))    # flat goods stay below the 0.40 m pitch of a pallet
def build():
    reset(); X=(-1.75,-1.0,-.35,.20,.75); S=('Kit','Sanded','','Paint','Carton'); P={g+s:(round(x+dx,3),2,0) for g,dx in(('Bed',0),('Dresser',3.25)) for s,x in zip(S,X)}
    # Bed kit: rough boards, two side rails, head board lying on the right, double layer of slats on the left
    x,y,z=P['BedKit']; group('BedKit'); deep(.98); zz=base(x,y,z,(R,D,R),(D,R,D)); h=.052
    for s in(-1,1): raw(R,(x+s*.004,y+s*.1800,zz+h/2),(.555,.034,h),0)
    for i in range(5):
        for j in(0,1): flat((K,R)[(i+j)%2],(x-.236+i*.048,y+(.006,-.005)[(i+j)%2],zz+.013+j*.026),(.042,.314,.0255),1)
    for s in(-1,1): flat(R,(x+.105,y+s*.139,zz+.020),(.216,.036,.040),0)
    for v in(-.090,-.030,.030,.090): flat(D,(x+.106,y+v,zz+.016),(.200,.052,.032),0)
    ends['on']=True; prism(R,[(x+.214+b,y-a) for a,b in crown(.316,.022,.034,6)],zz,zz+h-.0002,'xy',grain=1); ends['on']=False
    flat(K,(x+.140,y,zz+.0455),(.046,.300,.013),1); bands(x,y,z,zz+h-z)
    # Bed sanded: the same parts spread out like a bed seen from above
    x,y,z=P['BedSanded']; group('BedSanded'); deep(.966); zz=tray(x,y,z)
    for s in(-1,1): kit.box('Cream',(x-.066,y+s*.166,zz+.012),(.380,.030,.024),.005,1,0)
    for i in range(5): kit.box('Cream',(x-.224+i*.062,y,zz+.007),(.036,.284,.014),0)
    for s in(-1,1): kit.box('Cream',(x+.182,y+s*.128,zz+.012),(.080,.028,.024),.005,1,0)
    for v in(-.078,-.026,.026,.078): kit.box('Cream',(x+.182,y+v,zz+.009),(.084,.040,.018),0)
    prism('Cream',[(x+.220+b,y-a) for a,b in crown(.340,.020,.030,6)],zz,zz+.026,'xy',.004,1)
    deep(1); group('Bed'); bed(P['Bed']); group('BedPaint'); bed(P['BedPaint'],True); carton('BedCarton',P['BedCarton'],((.040,.044),(.530,.044)),bed_icon)
    # Chest kit: rough boards, four open drawer boxes on top, turned legs in two of them
    x,y,z=P['DresserKit']; group('DresserKit'); deep(.98); zz=base(x,y,z,(D,R,D),(R,D,R)); h=.060
    for sx in(-1,1):
        for sy in(-1,1):
            a,b,t=.262,.188,.016; X_,Y_=x+sx*.1345,y+sy*.0965; k,q=(R,K) if sx*sy>0 else(K,R)
            for s in(-1,1): flat(k,(X_,Y_+s*(b-t)/2,zz+h/2),(a,t,h),0); flat(q,(X_+s*(a-t)/2,Y_,zz+h/2-.0015),(t,b-2*t,h-.003),1)
            flat(D,(X_,Y_,zz+.005),(a-2*t,b-2*t,.010),0)
        for s in(-1,1): kit.cyl(O,(x+sx*.1345-.085,y-sx*.0965+s*.030,zz+.0295),(x+sx*.1345+.085,y-sx*.0965+s*.030,zz+.0295),.022,7,.014)
    bands(x,y,z,zz+h-z)
    # Chest sanded: four drawer fronts laid out like the finished front, legs on the right
    x,y,z=P['DresserSanded']; group('DresserSanded'); deep(.966); zz=tray(x,y,z)
    for u,v,w,b in((-.165,.128,.182,.092),(.027,.128,.182,.092),(-.069,.017,.374,.110),(-.069,-.112,.374,.128)):
        kit.box('Cream',(x+u,y+v,zz+.012),(w,b,.024),.006,1,0)
        for e in((0,) if w<.2 else(-.096,.096)): kit.cyl(K,(x+u+e,y+v,zz+.020),(x+u+e,y+v,zz+.0255),.010,6)
    for v in(-.138,-.046,.046,.138): kit.cyl('Cream',(x+.138,y+v,zz+.0135),(x+.262,y+v,zz+.0135),.0145,8,.0085)
    deep(1); group('Dresser'); dresser(P['Dresser']); group('DresserPaint'); dresser(P['DresserPaint'],True); carton('DresserCarton',P['DresserCarton'],((.040,.044),),dresser_icon,(-.180,.120,.172,.468),'Steel')
    for g,k in list(groups):
        if g.startswith('Dresser') and k in('Teal','Lilac'): groups[g,dict(Teal='Sun',Lilac='Butter')[k]]=groups.pop((g,k))
    finish('Goods7','local',7000,dict(collision=[],cells={k:dict(origin=list(v),note='Unterkante Mitte') for k,v in P.items()},
        goods=dict(note='Ware mit origin auf Station (0,929 m) oder Ablage (0,769 m) setzen, Vorderseite von Bett und Kommode ist -Y, Kopfteil des Betts bei +X'),replaces=[]))
    p=ME/'manifest-goods7.json'; m=json.loads(p.read_text(encoding='utf8')); assert max(m['groups'].values())<=700,m['groups']
    for g,c in m['cells'].items():
        e=[o for n,o in m['objects'].items() if n.rsplit('_',1)[0]==g]; lo=np.min([np.subtract(o['center'],np.divide(o['size'],2)) for o in e],0); hi=np.max([np.add(o['center'],np.divide(o['size'],2)) for o in e],0)
        c['size']=[round(float(v),4) for v in hi-lo]; print('#',g,'Meshes',len(e),'Mass',c['size'],'Versatz',np.round((lo+hi)[:2]/2-c['origin'][:2],4),'z0',round(float(lo[2]),4))
        lim=(.57,.42,.15) if g.endswith(('Kit','Sanded')) else (.44,.44,.6); assert abs(lo[2])<2e-4 and all(q<=l+1e-4 for q,l in zip(c['size'],lim)),g
    p.write_text(json.dumps(m,indent=1),encoding='utf8')
build()

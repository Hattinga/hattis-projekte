"""OP_Goods6: sofa and display cabinet as fifth and sixth product, local frame, side by side along x at y=2. Front is -Y.  bash run.sh goods_build.py"""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
ME=Path(__file__).resolve().parent; sys.path[:0]=[str(ME.parent/'line-c')]; sys.path.append(str(ME.parent/'truck'))
from common import *
from op_goods3 import slab,strap,crown      # paint in 'Teal', which is the purple of the wardrobe here
import pallet                               # repairs the bevel of kit.loft
ME=Path(__file__).resolve().parent; lib.HERE=ME; COL.update(Teal='a83db2',Lilac='d391dc',Pale='f0cfa0',Cream='f8e3c4')
O,L,K='Oak','OakLight','OakDark'; BEV=.003
def flat(k,c,d,g=None): plank(k,c,d,0,g)    # 12 triangles, end grain in the second wood tone
def raw(k,c,d,g=None,r=BEV): plank(k,c,d,r,g)
def sofa(c):
    "Bare frame: posts, arm rests, slatted seat and back"
    x,y,z=c; p=lambda f,k,q,d,g: f(k,(x+q[0],y+q[1],z+q[2]),d,g)
    for s in(-1,1):
        p(raw,O,(s*.195,-.133,.1125),(.030,.030,.225),2); p(raw,O,(s*.195,.133,.170),(.030,.030,.340),2)
        p(raw,L,(s*.192,-.0155,.236),(.040,.269,.022),1); p(flat,K,(s*.195,0,.105),(.020,.240,.040),1)
        for v in(-.045,.040): p(flat,L,(s*.199,v,.175),(.010,.030,.101),2)
    p(raw,K,(0,-.133,.100),(.362,.022,.050),0); p(flat,K,(0,.133,.100),(.362,.022,.050),0); p(raw,K,(0,.133,.308),(.362,.024,.050),0)
    for v in(-.096,-.046,.004,.054,.104): p(flat,L,(0,v,.1305),(.374,.038,.012),0)
    for u in(-.140,-.070,0,.070,.140): p(flat,L,(u,.133,.204),(.034,.012,.160),2)
def dome(a,b,z0,z1,r,n=4):
    "Outline with rounded top between a and b"
    return [(a,z0),(b,z0)]+[((b-r if i<=n else a+r)+r*math.cos(t),z1-r+r*math.sin(t)) for i,t in [(i+(j*(n+1)),math.pi/2*(i/n+j)) for j in(0,1) for i in range(n+1)]]
def sofa_soft(c):
    "Upholstered: same outer size, body in purple, cushions in lilac"
    x,y,z=c
    for s in(-1,1):
        prism('Teal',[(x+s*.176+a,z+b) for a,b in dome(-.036,.036,.034,.246,.034)],y-.150,y+.150,'xz')
        kit.box('Lilac',(x+s*.0705,y-.034,z+.151),(.137,.226,.058),.017,2); kit.box('Lilac',(x+s*.0705,y+.060,z+.238),(.133,.056,.132),.018,2)
        for v in(-.125,.125): loft(K,[[V((x+s*.178+a*w,y+v+b*w,z+h)) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))] for w,h in((.011,0),(.017,.036))])
    prism('Teal',[(y+a,z+b) for a,b in dome(.078,.147,.040,.340,.030)],x-.196,x+.196,'yz')
    box('Teal',(x,y-.028,z+.0805),(.282,.222,.085),0)
def vitrine(c,paint=False):
    x,y,z=c
    def p(k,q,d,r=0,g=2,v='Teal'):
        q=(x+q[0],y+q[1],z+q[2]); (kit.box(v,q,d,r,1,g) if paint else plank(k,q,d,r,g))
    knob='Pale' if paint else K
    for s in(-1,1):
        for v in(-1,1): p(O,(s*.180,v*.118,.268),(.028,.028,.536),BEV)
        p(L,(s*.180,0,.137),(.012,.210,.134)); p(L,(s*.0842,-.126,.140),(.1650,.018,.112),BEV,0,'Lilac'); box(knob,(x+s*.0842,y-.139,z+.150),(.034,.010,.010),0)
        u=s*.0842; w,st,h,cz=.165,.024,.312,.3745
        for q in(-1,1): p(O,(u+q*(w-st)/2,-.126,cz),(st,.018,h)); p(K,(u,-.126,cz+q*(h-st)/2),(w-2*st+.002,.0165,st-.002),0,0)
        box(knob,(x+s*.0135,y-.139,z+.365),(.008,.010,.064),0)
        if paint: box('Glass',(x+u,y-.126,z+cz),(w-2*st+.004,.004,h-2*st+.004),0); box('Glass',(x+s*.180,y,z+cz),(.004,.212,.322),0)
    p(K,(0,.122,.304),(.336,.010,.468),0,2,'Lilac'); p(K,(0,-.002,.076),(.336,.232,.012),0,0)
    p(K,(0,0,.207),(.400,.276,.016),BEV,0); [p(L,(0,.006,h),(.344,.226,.010),0,0) for h in(.315,.420)]
    p(K,(0,0,.544),(.424,.284,.018),BEV,0)                                              # cornice, arched roof on top
    ends['on']=not paint; prism('Teal' if paint else O,[(x+a,z+.5525+b) for a,b in crown(.388,.007,.0305,8)],y-.128,y+.128,'xz',grain=1); ends['on']=False
def rack(a,b,c,lx,wy,st,t,rails,soft=False):
    "Open frame lying flat, long side along x. rails: x positions of the cross pieces"
    x,y,z=c; f=(lambda k,q,d,g,r:kit.box(k,q,d,r,1,g)) if soft else (lambda k,q,d,g,r:plank(k,q,d,r,g))
    for s in(-1,1): f(a,(x,y+s*(wy-st)/2,z+t/2),(lx,st,t),0,.004 if soft else BEV)
    for u,w in rails: f(b,(x+u,y,z+t/2),(w,wy-2*st+.002,t-.003),1,0)
def base(x,y,z,A,B):
    "Two layers of boards under every kit, bottom rests on the straps"
    for j,t in enumerate(A): raw(t,(x,y-.1330+j*.1330,z+.0127),(.530,.1315,.022),0)
    for j,t in enumerate(B): flat(t,(x+(-.012,.012,-.006)[j],y-.1330+j*.1330,z+.0352),(.545,.1290,.022),0)
    return z+.0464
def tray(x,y,z):
    "Purple tray, runners, a layer of boards and a white sheet; returns the top of the sheet"
    slab('Teal',(x,y,z),(.57,.41,.014),.05,0,2)
    for u in(-.19,.19): box('Panel',(x+u,y,z+.0185),(.026,.370,.011),0)
    for j in range(3): kit.box(('Cream','Pale','Cream')[j],(x,y-.122+j*.122,z+.0345),(.530,.116,.022),0)
    slab('Panel',(x,y,z+.0453),(.545,.385,.006),.045,0,2); return z+.0513
def carton(g,c,bands,icon):
    "Same build as the other cartons; bands: (height, width) of the purple stripes"
    x,y,z=c; group(g); a,hh=.43,.594
    box('Carton',(x,y,z+hh/2),(a,a,hh),.006); box('Seal',(x,y,z+hh+.0001),(a-.03,.0035,.002),0); box('Tape',(x,y,z+hh+.0002),(a-.008,.052,.0042),0)
    for h,w in bands: box('Teal',(x,y,z+h),(a+.0026,a+.0026,w),0)
    for s in(-1,1): box('Tape',(x+s*(a/2+.0002),y,z+hh-.048),(.0022,.052,.088),0); box('Seal',(x+s*(a/2+.0004),y,z+.39),(.002,.10,.032),0)
    for r in(0,math.pi):
        with at((x,y,z),(0,0,r)):
            f=-a/2-.0006; icon(lambda k,u0,u1,v0,v1,t=.0026: box(k,((u0+u1)/2,f,(v0+v1)/2),(u1-u0,t,v1-v0),0),lambda k,P: prism(k,P,f-.0013,f+.0013,'xz'))
            for u in(.130,.175): prism('Teal',[(u-.006,.110),(u+.006,.110),(u+.006,.150),(u+.018,.150),(u,.177),(u-.018,.150),(u-.006,.150)],f-.0013,f+.0013,'xz')
            box('Teal',(.1525,f,.095),(.075,.003,.009),0)
def sofa_icon(q,pr):
    "Solid silhouette: arms, base, two seat cushions and back, separated by gaps"
    for s in(-1,1):
        pr('Steel',[(s*.140+a,b) for a,b in dome(-.029,.029,.222,.392,.027,3)]); q('Steel',*sorted((s*.128,s*.152)),.198,.222); q('Steel',*sorted((s*.0045,s*.102)),.291,.341)
    q('Steel',-.102,.102,.234,.282); pr('Steel',dome(-.102,.102,.350,.460,.034,3))
def vitrine_icon(q,pr):
    "Outline with arch, shelves, drawers and two strokes for the glass"
    m=-.040; pr('Steel',[(m+a,.476+b) for a,b in crown(.216,.012,.030,6)])
    for s in(-1,1): q('Steel',*sorted((m+s*.100,m+s*.084)),.128,.476)
    q('Steel',m-.084,m+.084,.235,.251); q('Steel',m-.084,m+.084,.160,.176); q('Steel',m-.0055,m+.0055,.176,.235); q('Steel',m-.084,m+.084,.352,.362)
    for u,v,h in((-.052,.385,.060),(.026,.275,.050),(.044,.275,.050)): pr('Steel',[(m+u,v),(m+u+.010,v),(m+u+.010+h*.5,v+h),(m+u+h*.5,v+h)])
def deep(f): state['m']=M.Translation((0,2,0))@M.Diagonal((1,f,1,1))@M.Translation((0,-2,0))    # flat goods stay below the 0.40 m pitch of a pallet
def build():
    reset(); X=(-1.75,-1.0,-.35,.20,.75); S=('Kit','Sanded','','Paint','Carton'); P={g+s:(round(x+dx,3),2,0) for g,dx in(('Sofa',0),('Vitrine',3.25)) for s,x in zip(S,X)}
    # Sofa kit: boards, back frame in front, two arm frames behind, roll of fabric in the gap between them
    x,y,z=P['SofaKit']; group('SofaKit'); deep(.98); zz=base(x,y,z,(L,O,L),(O,K,O)); t=.0245
    rack(O,L,(x,y-.107,zz),.470,.154,.028,t,[(u,.030) for u in(-.215,-.075,.075,.215)])
    for s in(-1,1): rack(O,L,(x+s*.133,y+.107,zz),.250,.154,.028,t,[(u,.030) for u in(-.105,.105)])
    r=.034; h=zz+t+(r*r-.030**2)**.5-.0058; kit.cyl('Lilac',(x-.240,y,h),(x+.240,y,h),r,12)
    top=h-z+r
    for u in(-.140,.140): strap(x+u,y,z,[(-.2015,0),(.2015,0),(.2015,.050),(.1875,.0745),(.017,top+.0028),(-.017,top+.0028),(-.1875,.0745),(-.2015,.050)])
    # Sofa sanded: parts laid out like a sofa: arms left and right, back above, slatted seat below
    x,y,z=P['SofaSanded']; group('SofaSanded'); deep(.966); zz=tray(x,y,z)
    for s in(-1,1): slab('Pale',(x+s*.222,y-.012,zz),(.072,.300,.024),.030,.006,2)
    rack('Pale','Pale',(x,y+.092,zz),.345,.150,.028,.024,[(u,.028) for u in(-.155,-.052,.052,.155)],True)
    for u in(-.150,.150): kit.box('Pale',(x+u,y-.092,zz+.007),(.026,.170,.014),0)
    for j in range(4): kit.box('Cream',(x,y-.092+(j-1.5)*.045,zz+.0195),(.345,.034,.012),.003 if j<1 else 0,1)
    deep(1); group('Sofa'); sofa(P['Sofa']); group('SofaPaint'); sofa_soft(P['SofaPaint']); carton('SofaCarton',P['SofaCarton'],((.054,.060),),sofa_icon)
    # Cabinet kit: boards, two open door frames, posts beside them, arched roof piece on top
    x,y,z=P['VitrineKit']; group('VitrineKit'); deep(.98); zz=base(x,y,z,(L,O,L),(K,K,K)); t=.0245
    for s in(-1,1): rack(L,O,(x,y+s*.0885,zz),.500,.168,.030,t,[(u,.030) for u in(-.235,.090,.235)]); flat(O,(x+s*.008,y+s*.1845,zz+.012),(.530,.019,.024),0)
    ends['on']=True; prism(O,[(x+a,y-.045+b) for a,b in crown(.390,.050,.040,6)],zz+t,zz+t+.020,'xy',grain=0); ends['on']=False; top=zz+t+.020-z
    for u in(-.140,.140): strap(x+u,y,z,[(-.2015,0),(.2015,0),(.2015,.056),(.1970,.0745),(.047,top+.0024),(-.047,top+.0024),(-.1970,.0745),(-.2015,.056)])
    # Cabinet sanded: two open doors, beside them the arched piece and the two drawer fronts
    x,y,z=P['VitrineSanded']; group('VitrineSanded'); deep(.966); zz=tray(x,y,z)
    for s in(-1,1): rack('Pale','Pale',(x-.073,y+s*.090,zz),.375,.168,.028,.024,[(u,.028) for u in(-.1735,.1735)],True)
    prism('Pale',[(x+.128+b,y+a) for a,b in crown(.340,.028,.030,6)],zz,zz+.024,'xy',.004,1)
    for s in(-1,1): kit.box('Cream',(x+.229,y+s*.0825,zz+.011),(.058,.157,.022),.005,1)
    deep(1); group('Vitrine'); vitrine(P['Vitrine']); group('VitrinePaint'); vitrine(P['VitrinePaint'],True); carton('VitrineCarton',P['VitrineCarton'],((.034,.020),(.070,.020)),vitrine_icon)
    finish('Goods6','local',7000,dict(collision=[],cells={k:dict(origin=list(v),note='Unterkante Mitte') for k,v in P.items()},
        goods=dict(note='Ware mit origin auf Station (0,929 m) oder Ablage (0,769 m) setzen, Vorderseite von Sofa und Vitrine ist -Y'),replaces=[]))
    p=ME/'manifest-goods6.json'; m=json.loads(p.read_text(encoding='utf8')); assert max(m['groups'].values())<=700,m['groups']
    for g,c in m['cells'].items():
        e=[o for n,o in m['objects'].items() if n.rsplit('_',1)[0]==g]; lo=np.min([np.subtract(o['center'],np.divide(o['size'],2)) for o in e],0); hi=np.max([np.add(o['center'],np.divide(o['size'],2)) for o in e],0)
        c['size']=[round(float(v),4) for v in hi-lo]; print('#',g,'Meshes',len(e),'Mass',c['size'],'Versatz',np.round((lo+hi)[:2]/2-c['origin'][:2],4),'z0',round(float(lo[2]),4))
        lim=(.57,.42,.15) if g.endswith(('Kit','Sanded')) else (.44,.44,.6); assert abs(lo[2])<2e-4 and all(q<=l+1e-4 for q,l in zip(c['size'],lim)),g
    p.write_text(json.dumps(m,indent=1),encoding='utf8')
build()

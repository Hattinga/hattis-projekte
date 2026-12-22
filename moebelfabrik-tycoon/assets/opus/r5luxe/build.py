"""OP_Luxe8: six luxury pieces, their black and gold cartons, finishing portal for the packing machine and badge for level 3.
Local frame, side by side along x at y=2, front is -Y.  bash run.sh build.py"""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
ME=Path(__file__).resolve().parent; OP=ME.parent; sys.path[:0]=[str(OP/'line-c')]; sys.path.append(str(OP/'truck'))
from common import *
from op_goods3 import crown
import pallet                               # repairs the bevel of kit.loft
def source(p):
    "Functions of an older package without running its build()"
    s=(OP/p).read_text(encoding='utf8').rstrip(); assert s.endswith('\nbuild()'); n=dict(__file__=str(OP/p),__name__='source'); exec(compile(s[:-7],p,'exec'),n); return n
G6,G7=source('r3goods/goods_build.py'),source('r4goods/goods_build.py'); dome=G7['dome']
ME=Path(__file__).resolve().parent; lib.HERE=ME
COL.update(Walnut='5a3422',Burl='85502f',Gold='dca42a',Shine='f6d06a',Velvet='14564f',Velvet2='1f7d70',Linen='f6ecd8',Anth='2a2d34',Ink='121419',Glow='ffd65c',Glass='83b4cb',Nickel='b1bfc5')
MAT.update(Glow='Neon',Velvet='Fabric',Velvet2='Fabric')
W,B_,G,A='Walnut','Burl','Gold','Anth'
def bx(c):
    x,y,z=c; return lambda k,q,d,r=0: kit.box(k,(x+q[0],y+q[1],z+q[2]),d,r,1)
def post(k,c,a,b,w0,w1,r=0):
    loft(k,[[V((c[0]+p[0]+i*w/2,c[1]+p[1]+j*w/2,c[2]+p[2])) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))] for p,w in((a,w0),(b,w1))],True,r)
def table(c):
    f=bx(c)
    f(W,(0,0,.525),(.400,.398,.026),0)                                                              # top, gold rim, inlay in two steps
    for s in(-1,1): f(G,(s*.2045,0,.526),(.013,.420,.032),.003); f(G,(0,s*.2035,.526),(.398,.013,.0305),.003)
    f(G,(0,0,.5335),(.296,.294,.012)); f(B_,(0,0,.535),(.276,.274,.012))
    for sx in(-1,1):
        for sy in(-1,1):
            P=lambda h:(sx*(.172-.007*h/.517),sy*(.172-.007*h/.517),h); post(W,c,P(.055),P(.513),.0245,.036,.003); post(G,c,P(0),P(.062),.022,.030)
    for s in(-1,1):
        f(W,(0,s*.166,.481),(.304,.018,.060)); f(W,(s*.166,0,.481),(.018,.304,.060)); f(G,(0,s*.166,.4475),(.310,.022,.009)); f(G,(s*.166,0,.4475),(.022,.310,.009))
        f(G,(0,s*.1690,.158),(.312,.014,.022),.002); f(G,(s*.1690,0,.158),(.014,.312,.022),.002)
    f(B_,(0,0,.161),(.326,.326,.014))
def closet(c):
    f=bx(c); y=-.135
    for sx in(-1,1):
        for sy in(-1,1): post(G,c,(sx*.176,sy*.110,0),(sx*.176,sy*.108,.034),.028,.042)
    f(W,(0,0,.048),(.408,.280,.032),.004); f(G,(0,0,.0675),(.398,.270,.008))
    f(W,(0,.002,.306),(.390,.258,.472)); f(G,(0,0,.5485),(.408,.280,.014),.002); f(W,(0,0,.5725),(.424,.296,.035),.008)
    for s in(-1,1):
        u=s*.09475; f(W,(u,y,.306),(.1825,.018,.462),.003)
        for z,h in((.4085,.200),(.186,.180)): f(G,(u,y-.004,z),(.132,.0136,h)); f(B_,(u,y-.0055,z),(.114,.0136,h-.018),.002)
        f(G,(s*.0165,-.155,.306),(.011,.010,.150),.003); [f(G,(s*.0165,-.1475,.306+q),(.009,.010,.010)) for q in(-.055,.055)]
def sofa(c):
    x,y,z=c; f=bx(c)
    for s in(-1,1):
        P=lambda i,h0,h1:[(x+s*.176+a,z+b) for a,b in dome(-.036+i,.036-i,h0,h1,.034-i)]
        prism('Velvet',P(0,.040,.246),y-.146,y+.150,'xz'); prism(G,P(.004,.044,.242),y-.1485,y-.140,'xz'); prism('Velvet2',P(.011,.051,.235),y-.150,y-.139,'xz')
        kit.box('Velvet2',(x+s*.0705,y-.034,z+.151),(.137,.226,.058),.017,2); kit.box('Velvet2',(x+s*.0705,y+.058,z+.238),(.133,.056,.132),.018,2)
        for v in(-.125,.125): post(G,c,(s*.178,v,0),(s*.178,v,.042),.018,.034)
        with at((x+s*.108,y+.004,z+.222),(-.30,s*.62,0)): kit.box(G,(0,0,0),(.088,.030,.088),.011,1)                    # throw pillows
        for q in(.250,.283): kit.cyl(G,(x+s*.045,y+.031,z+q),(x+s*.045,y+.026,z+q),.0065,6)                             # buttons
    f(G,(0,.001,.041),(.350,.262,.012))
    prism('Velvet',[(y+a,z+b) for a,b in dome(.078,.147,.044,.336,.030)],x-.196,x+.196,'yz'); prism(G,[(y+a,z+b) for a,b in dome(.099,.126,.300,.340,.010,2)],x-.170,x+.170,'yz')
    f('Velvet',(0,-.028,.084),(.282,.222,.078)); f(G,(0,-.1395,.084),(.279,.004,.014))
def vitrine(c):
    x,y,z=c; f=bx(c)
    for s in(-1,1):
        for v in(-1,1): f(W,(s*.180,v*.118,.290),(.028,.028,.492),.003); post(G,c,(s*.180,v*.118,0),(s*.180,v*.118,.052),.020,.034)
        f(W,(s*.180,0,.137),(.012,.210,.134)); u=s*.0842; w,st,h,cz=.165,.022,.312,.3745
        f(G,(u,-.1255,.140),(.165,.017,.112)); f(B_,(u,-.127,.140),(.149,.018,.096),.003); f(G,(u,-.139,.150),(.050,.010,.010))
        for q in(-1,1): f(W,(u+q*(w-st)/2,-.126,cz),(st,.018,h)); f(W,(u,-.126,cz+q*(h-st)/2),(w-2*st,.0165,st))
        for q in(-1,1): f(G,(u+q*(w/2-st-.003),-.126,cz),(.006,.021,h-2*st)); f(G,(u,-.126,cz+q*(h/2-st-.003)),(w-2*st-.012,.021,.006))
        f(G,(s*.0125,-.1395,.365),(.008,.009,.090)); f('Glass',(u,-.126,cz),(w-2*st-.010,.004,h-2*st-.010)); f('Glass',(s*.180,0,cz),(.004,.212,.322))
        for h_,r in((.2155,.022),(.325,.018),(.425,.022)): kit.cyl(G,(x+u,y+.02,z+h_-.003),(x+u,y+.02,z+h_+.050),.008,8,r)       # cups on the shelves
    f('Linen',(0,.122,.304),(.336,.010,.468)); f(W,(0,-.002,.076),(.336,.232,.012)); f(G,(0,0,.207),(.400,.276,.016),.003)
    for h in(.319,.419): f(W,(0,.006,h),(.344,.226,.010))
    f(G,(0,0,.5405),(.410,.272,.011)); f(W,(0,0,.5495),(.424,.284,.011),.003)
    prism(W,[(x+a,z+.553+b) for a,b in crown(.388,.004,.0275,8)],y-.124,y+.128,'xz'); prism(G,[(x+a,z+.5542+b) for a,b in crown(.396,.0088,.027,8)],y-.128,y-.116,'xz')
def bed(c):
    x,y,z=c; f=bx(c)
    for u,h,o in((.195,.262,1),(-.195,.158,-1)):
        up=.034 if u>0 else .014
        for s in(-1,1): f(W,(u,s*.119,h/2+.016),(.030,.032,h-.032),.003); post(G,c,(u,s*.119,0),(u,s*.119,.040),.022,.034)
        prism(W,[(y+a,z+h-.001+b) for a,b in crown(.262,.009,up,6)],x+u-.015,x+u+.015,'yz'); prism(G,[(y+a,z+h+.006+b) for a,b in crown(.270,.009,up,6)],x+u-.017,x+u+.017,'yz')
        f(G,(u,0,(.069+h)/2),(.020,.207,h-.069)); f('Velvet2',(u,0,(.069+h)/2),(.026,.187,h-.089),.004)
        if u>0: [kit.cyl(G,(x+u-.0125,y+v,z+q),(x+u-.0175,y+v,z+q),.0065,6) for v,q in((-.055,.232),(0,.232),(.055,.232))]
    for s in(-1,1): f(W,(0,s*.121,.080),(.362,.018,.040)); f(G,(0,s*.121,.0555),(.362,.021,.009))
    kit.box('Linen',(x+.0015,y,z+.143),(.352,.240,.056),.014,1); kit.box('Velvet',(x-.058,y,z+.139),(.242,.270,.092),.017,2); kit.box('Linen',(x+.063,y,z+.1405),(.046,.2715,.097),.017,1)
    for u,w in((-.150,.007),(.026,.007)): prism(G,[(y+a,z+b) for a,b in dome(-.1362,.1362,.0950,.1868,.0175,2)],x+u-w,x+u+w,'yz')
    kit.box('Linen',(x+.133,y,z+.186),(.074,.196,.044),.019,2)
    with at((x+.088,y,z+.207),(0,-.75,0)): kit.box(G,(0,0,0),(.022,.100,.058),.009,1)
def dresser(c):
    x,y,z=c; y+=.0035; c=(x,y,z); f=bx(c)
    for s in(-1,1):
        for v in(-1,1): post(G,c,(s*.188,v*.104,0),(s*.166,v*.090,.072),.018,.036)
        f(W,(s*.188,0,.202),(.024,.236,.268),.003); f(B_,(s*.1995,0,.202),(.006,.170,.200))
    f(W,(0,.0015,.202),(.354,.206,.262)); f(G,(0,-.106,.0745),(.352,.020,.013)); f(G,(0,0,.3375),(.412,.248,.008)); f(W,(0,0,.349),(.424,.260,.016),.004)
    prism(W,[(x+a,z+.356+b) for a,b in crown(.372,.006,.024,8)],y+.106,y+.122,'xz'); prism(G,[(x+a,z+.362+b) for a,b in crown(.380,.006,.024,8)],y+.104,y+.1235,'xz')
    for u,w,h,q in((-.0885,.169,.066,.297),(.0885,.169,.066,.297),(0,.346,.078,.219),(0,.346,.084,.132)):
        f(G,(u,-.111,q),(w,.018,h)); f(B_,(u,-.113,q),(w-.014,.020,h-.014),.003)
        for e in((0,) if w<.2 else(-.0885,.0885)):
            f(G,(u+e,-.1335,q),(.056,.007,.010),.002); [f(G,(u+e+t,-.126,q),(.008,.010,.007)) for t in(-.019,.019)]
def table_icon(q,pr):
    m=-.030; q('Steel',m-.130,m+.130,.422,.452); q('Steel',m-.095,m+.095,.386,.410,.0038)
    for s in(-1,1): pr('Steel',[(m+s*.105-.013,.4215),(m+s*.105+.013,.4215),(m+s*.111+.009,.160),(m+s*.111-.009,.160)])
    q('Steel',m-.097,m+.097,.226,.244,.0038)
def closet_icon(q,pr):
    m=-.040; q('Steel',m-.112,m+.112,.474,.498); q('Steel',m-.100,m-.084,.156,.474); q('Steel',m+.084,m+.100,.156,.474); q('Steel',m-.084,m+.084,.168,.186,.0038); q('Steel',m-.0055,m+.0055,.186,.474,.0038)
    for s in(-1,1): q('Steel',*sorted((m+s*.100,m+s*.076)),.128,.156,.0032); q('Steel',*sorted((m+s*.018,m+s*.028)),.292,.360,.0032)
INK=dict(Steel=G,Teal=A)                    # symbols of the series cartons: ink becomes gold, knobs dark
def carton(c,bands,icon,hh=.594,t=.0026,df=0.):
    "Series carton in anthracite. Same band heights and symbol, gold ribbon over the top and down all four sides"
    x,y,z=c; a=.43; low=max(h+w/2 for h,w in bands if h<.3)
    box(A,(x,y,z+hh/2),(a,a,hh),.006); box(G,(x,y,z+hh+.0002),(a-.008,.052,.0042),0)
    for s in(-1,1):
        box(G,(x,y+s*.1185,z+hh+.0002),(.052,.185,.0042),0); box(G,(x,y+s*(a/2+.0002),z+hh-.034),(.052,.0022,.060),0)
        for z0,z1 in((low,.368),(.412,hh-.004)): box(G,(x+s*(a/2+.0002),y,z+(z0+z1)/2),(.0022,.052,z1-z0),0)
        box('Ink',(x+s*(a/2+.0004),y,z+.39),(.002,.10,.032),0)
    for h,w in bands: box(G,(x,y,z+h),(a+t,a+t,w),0)
    for r in(0,math.pi):
        with at((x,y,z),(0,0,r)):
            f=-a/2-.0006-df
            icon(lambda k,u0,u1,v0,v1,t=.0026: box(INK[k],((u0+u1)/2,f,(v0+v1)/2),(u1-u0,t,v1-v0),0),lambda k,P: prism(INK[k],P,f-.0013,f+.0013,'xz')); f=-a/2-.0006
            for u in(.130,.175): prism(G,[(u-.006,.110),(u+.006,.110),(u+.006,.150),(u+.018,.150),(u,.177),(u-.018,.150),(u-.006,.150)],f-.0013,f+.0013,'xz')
            box(G,(.1525,f,.095),(.075,.003,.009),0)
def star(k,x,z,r,y0,y1,y2):
    "Five points, edge from y0 to y1, faceted up to the tip y2"
    P=[(x+q*math.sin(i*math.pi/5),z+q*math.cos(i*math.pi/5)) for i in range(10) for q in((r,r*.45)[i%2],)]
    bm=bmesh.new(); R=[[bm.verts.new((a,h,b)) for a,b in P] for h in(y0,y1)]; t=bm.verts.new((x,y2,z)); bm.faces.new(R[0])
    for i in range(10): j=(i+1)%10; bm.faces.new((R[0][i],R[0][j],R[1][j],R[1][i])); bm.faces.new((R[1][i],R[1][j],t))
    kit.put(k,bm)
CX=-2.48                                    # portal over the belt left of the machine and of its level 2 ring (ends at -1.91)
def module(c):
    "Machine frame: middle of the housing on the floor, front -Y. Belt half width 0.45, goods up to z 1.50"
    x,y,z=c
    def b(k,x0,x1,y0,y1,z0,z1,r=0): kit.box(k,(x+CX+(x0+x1)/2,y+(y0+y1)/2,z+(z0+z1)/2),(x1-x0,y1-y0,z1-z0),r,1)
    def cy(k,p,q,r,n=16,r2=None): kit.cyl(k,(x+CX+p[0],y+p[1],z+p[2]),(x+CX+q[0],y+q[1],z+q[2]),r,n,r2)
    b(A,-.37,.37,-.75,-.485,.020,.075); b(A,-.37,.37,.485,.75,.020,.075)
    b(G,-.34,.34,-.72,-.51,.070,.86,.012); b(A,-.27,.27,-.732,-.70,.15,.66,.006); b(A,-.345,.345,-.725,-.505,.775,.815)      # front cabinet, below the opening
    pr=lambda k,P,h0,h1: prism(k,[(x+CX+u,z+w) for u,w in P],y+h0,y+h1,'xz')
    pr('Shine',[(-.12,.44),(-.07,.51),(.07,.51),(.12,.44),(0,.28)],-.742,-.728); pr(A,[(-.052,.438),(.052,.438),(0,.335)],-.7455,-.738)   # cut gem
    b(G,-.34,.34,.51,.72,.070,1.86,.012); b(A,-.25,.25,.498,.52,.95,1.55)
    for u in(-.295,.295): b(G,u-.04,u+.04,-.70,-.60,.85,1.86,.008); b('Shine',u-.018,u+.018,-.706,-.69,.90,1.80)
    b(G,-.38,.38,-.76,.76,1.85,2.06,.014); b(A,-.384,.384,-.764,.764,1.885,1.925)                                               # head
    pr(G,[(u,2.055+w) for u,w in crown(.76,.012,.085,10)],-.76,-.70); pr('Shine',[(u,2.052+w) for u,w in crown(.60,.012,.050,10)],-.768,-.75)
    for u in(-.21,0,.21): star('Shine',x+CX+u,z+1.992,.052,y-.755,y-.768,y-.782)
    # embossing press: cylinder, ram, two guides, die above the goods
    cy(A,(0,0,2.045),(0,0,2.22),.13,16); cy(G,(0,0,2.215),(0,0,2.265),.145,16,.10); cy(G,(0,0,2.050),(0,0,2.085),.155,16)
    cy('Nickel',(0,0,1.70),(0,0,1.86),.055,12)
    for v in(-.24,.24): cy('Nickel',(0,v,1.70),(0,v,1.86),.026,10); cy(G,(0,v,1.825),(0,v,1.855),.045,10)
    b(A,-.21,.21,-.33,.33,1.665,1.715,.008); b(G,-.17,.17,-.28,.28,1.625,1.67,.006)
    # ribbon reel at the back
    for u in(-.12,.12): b(A,u-.015,u+.015,.40,.52,2.05,2.19); cy(G,(u*.86-.008,.46,2.175),(u*.86+.008,.46,2.175),.112,16)
    cy('Shine',(-.094,.46,2.175),(.094,.46,2.175),.088,16)
    for s in(-1,1): b('Glow',*sorted((s*.386,s*.376)),-.55,.55,1.965,1.995)
def badge(c):
    "Origin: middle of the mounting face, everything lies in front of it (-y)"
    x,y,z=c; pr=lambda k,w,h,q,h0,h1: prism(k,[(x+a,z+b) for a,b in((-w+q,-h),(w-q,-h),(w,-h+q),(w,h-q),(w-q,h),(-w+q,h),(-w,h-q),(-w,-h+q))],y+h0,y+h1,'xz')
    pr(G,.235,.105,.030,-.030,0); pr(A,.215,.085,.022,-.034,-.02)
    for i,r in((-1,.056),(0,.066),(1,.056)): star('Shine',x+i*.133,z-.004,r,y-.030,y-.041,y-.056)
    kit.cyl(G,(x,y-.034,z+.100),(x,y-.034,z+.122),.034,12); kit.lathe('Glow',[(.026,.0),(.026,.030),(.017,.044),(0,.049)],(x,y-.034,z+.121),(0,0,1),12)
SERIES=dict(Table='truck/manifest-goods4.json',Closet='r2vehicles/manifest-goods5.json',Sofa='r3goods/manifest-goods6.json',Vitrine='r3goods/manifest-goods6.json',Bed='r4goods/manifest-goods7.json',Dresser='r4goods/manifest-goods7.json')
MOUNT={'TSaw0':-12.5,'TSand0':-17.0,'TAsm0':-21.5,'TPaint0':-26.0,'TPack0':-30.5}; AT=(-.80,-.986,1.955)
def build():
    reset(); F=dict(Table=table,Closet=closet,Sofa=sofa,Vitrine=vitrine,Bed=bed,Dresser=dresser)
    C=dict(Table=(((.042,.036),),table_icon,.592),Closet=(((.042,.036),),closet_icon),Sofa=(((.054,.060),),G6['sofa_icon']),Vitrine=(((.034,.020),(.070,.020)),G6['vitrine_icon']),
        Bed=(((.040,.044),(.530,.044)),G7['bed_icon'],.594,.0044),Dresser=(((.040,.044),),G7['dresser_icon'],.594,.0044,.0005))
    P={k+'Lux':(round(-3.3+.55*i,3),2,0) for i,k in enumerate(F)}|{k+'LuxCarton':(round(.55*i,3),2,0) for i,k in enumerate(F)}|dict(LuxModule=(6.5,2,0),MaxBadge=(5.2,2,1))
    for k,fn in F.items(): group(k+'Lux'); fn(P[k+'Lux']); group(k+'LuxCarton'); carton(P[k+'LuxCarton'],*C[k])
    group('LuxModule'); module(P['LuxModule']); group('MaxBadge'); badge(P['MaxBadge'])
    cells={k:dict(origin=list(v),note='Unterkante Mitte',series=k.replace('Lux','') if k.endswith('Carton') else k[:-3]+'Paint') for k,v in P.items() if k not in('LuxModule','MaxBadge')}
    cells['LuxModule']=dict(origin=list(P['LuxModule']),note='origin ist die Gehaeusemitte von TPack0 auf Hallenboden z=0, nicht die Mitte des Portals. origin auf machineCenter (plus lineShift der Linie) legen, keine Drehung',machine='TPack0',machineCenter=[-30.5,8.8,0],machineFrame='plot',goodsClear=[.9,1.6])
    cells['MaxBadge']=dict(origin=list(P['MaxBadge']),note='origin ist die Mitte der Befestigungsflaeche, Schild zeigt nach -Y. local gilt ab Gehaeusemitte, plot im Rahmen von OP_Auto',look=[0,-1,0],
        mounts={k:dict(local=list(AT),plot=[round(x+AT[0],3),round(8.8+AT[1],3),AT[2]],machineCenter=[x,8.8,0],look=[0,-1,0]) for k,x in MOUNT.items()})
    finish('Luxe8','local',11000,dict(collision=[],cells=cells,goods=dict(note='Moebel und Kartons wie OP_Goods4 bis OP_Goods7 setzen, Vorderseite -Y'),replaces=[]))
    p=ME/'manifest-luxe8.json'; m=json.loads(p.read_text(encoding='utf8')); assert len(m['objects'])<=80
    for g,c in m['cells'].items():
        e=[o for n,o in m['objects'].items() if n.rsplit('_',1)[0]==g]; lo=np.min([np.subtract(o['center'],np.divide(o['size'],2)) for o in e],0); hi=np.max([np.add(o['center'],np.divide(o['size'],2)) for o in e],0)
        c['size']=[round(float(v),4) for v in hi-lo]; c['center']=[round(float(v),4) for v in (lo+hi)/2-c['origin']]; t=''
        if g[:-3] in SERIES or g.endswith('Carton'):
            q=json.loads((OP/SERIES[g.split('Lux')[0]]).read_text(encoding='utf8'))['cells'][c['series']]['size']; t='Serie '+str(q)+(' ABWEICHUNG' if max(abs(a-b) for a,b in zip(q,c['size']))>5e-4 else '')
        print('#',g,'Meshes',len(e),'Dreiecke',m['groups'][g],c['size'],c['center'],t)
    if 'collision' in m:
        x,y,z=P['LuxModule']; m['collision']=[dict(name='LuxModule',center=[round(x+CX,3),y+s*.62,.95],size=[.74,.27,1.9],yaw=0) for s in(-1,1)]
    p.write_text(json.dumps(m,indent=1),encoding='utf8'); print('# Meshes',len(m['objects']),'Dreiecke',m['triangles'])
build()

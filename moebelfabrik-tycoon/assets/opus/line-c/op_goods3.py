"""OP_Goods3: chair with low back as second product, local frame, side by side along x at y=2. Front is -Y."""
from common import *
O,L,K='Oak','OakLight','OakDark'
SEAT,TOP=.405,.592                      # seat top hits the clamp pads of OP_Asm, back stays below the foam sheet of OP_Pack
KINK=((0,.164),(.375,.126),(TOP,.163))  # rear post: height, y of its axis
def slab(k,c,d,r,t=.006,n=3):
    "Plate with round corners and soft edges, as in OP_Goods2"
    x,y,z=c; a,b,h=d[0]/2,d[1]/2,d[2]
    def rr(i): return [V((x+sx*(a-r)+(r-i)*math.cos(q),y+sy*(b-r)+(r-i)*math.sin(q),0)) for sx,sy,q0 in((1,1,0),(-1,1,.5),(-1,-1,1),(1,-1,1.5)) for q in[math.pi*(q0+.5*j/n) for j in range(n+1)]]
    loft(k,[[p+V((0,0,z+q)) for p in rr(i)] for q,i in((0,t),(t,0),(h-t,0),(h,t))] if t else [[p+V((0,0,z+q)) for p in rr(0)] for q in(0,h)])
def crown(w,h,up,n=6): return [(-w/2,0),(w/2,0)]+[(w/2-w*i/n,h+up*(1-(1-2*i/n)**2)) for i in range(n+1)]
def chair(c,paint=False):
    x,y,z=c; col=(lambda k:'Teal') if paint else (lambda k:k)
    def pl(k,c,d,r,g): (kit.box(col(k),c,d,r,1,g) if paint else plank(k,c,d,r,g))
    def post(k,rows,r=.004):   # rows: (x, y, z, wx, wy)
        ends['on']=not paint; loft(col(k),[[V((x+px+sx*wx/2,y+py+sy*wy/2,z+pz)) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))] for px,py,pz,wx,wy in rows],True,r,2); ends['on']=False
    for j,t in enumerate((L,O,L)): pl(t,(x,y-.132+j*.0965,z+SEAT-.018),(.36,.094,.036),.007,0)
    for s in(-1,1):
        post(O,[(s*.164,-.164,0,.030,.030),(s*.128,-.128,SEAT-.034,.044,.044)])
        q=lambda h: next(a+(b-a)*(h-u)/(v-u) for (u,a),(v,b) in zip(KINK,KINK[1:]) if h<=v)
        post(O,[(s*.164,q(0),0,.030,.030),(s*.147,q(.375),.375,.040,.040),(s*.147,q(SEAT),SEAT,.040,.040),(s*.147,q(TOP),TOP,.034,.030)])
        pl(K,(x+s*.133,y-.002,z+SEAT-.054),(.024,.23,.042),.003,1)                       # side aprons
        pl(L,(x+s*.156,y,z+.15),(.020,.285,.030),.003,1)                                # side stretchers
    pl(K,(x,y-.124,z+SEAT-.054),(.23,.024,.042),.003,0); pl(K,(x,y+.124,z+SEAT-.050),(.27,.024,.046),.003,0)
    pl(L,(x,y,z+.15),(.30,.024,.020),.003,0)
    def rail(k,w,z0,h,up,d=.020,sag=.012,n=6):   # back rail, bowed to the rear and crowned
        ends['on']=not paint; R=[]
        for i in range(n+1):
            u=2*i/n-1; b=sag*(1-u*u); lo=z+z0; hi=z+z0+h+up*(1-u*u); f=lambda h_: q(h_-z)-.026+b
            R.append([V((x+u*w/2,y+f(lo)-d/2,lo)),V((x+u*w/2,y+f(lo)+d/2,lo)),V((x+u*w/2,y+f(hi)+d/2,hi)),V((x+u*w/2,y+f(hi)-d/2,hi))])
        loft(col(k),R,True,.004,0); ends['on']=False
    rail(L,.352,.508,.068,.013); rail(O,.300,.447,.030,0,.016)
def strap(x,y,z,poly,t=.0025,w=.026):
    "Closed band: outer outline minus the same outline moved in by t"
    n=len(poly); c=V((sum(p[0] for p in poly)/n,sum(p[1] for p in poly)/n)); inn=[]
    for i in range(n):
        a,b,d=(V(poly[(i+j)%n]) for j in(-1,0,1)); n1=V((-(b-a).y,(b-a).x)).normalized(); n2=V((-(d-b).y,(d-b).x)).normalized(); m=(n1+n2).normalized(); inn.append(b+m*t/m.dot(n1))
    bm=bmesh.new(); R=[[bm.verts.new((x+s*w/2,y+p[0],z+p[1])) for p in q] for q,s in((poly,-1),(poly,1),(inn,1),(inn,-1))]
    for A,B in zip(R,R[1:]+R[:1]):
        for i in range(n): bm.faces.new((A[i],A[(i+1)%n],B[(i+1)%n],B[i]))
    kit.put('Teal',bm)
def build():
    reset(); P=dict(ChairKit=(-1.5,2,0),ChairSanded=(-.75,2,0),Chair=(-.1,2,0),ChairPaint=(.45,2,0),ChairCarton=(1.0,2,0))
    # Kit: seat boards, on top the two long kinked posts with splayed ends, legs between them, back rails on top
    x,y,z=P['ChairKit']; group('ChairKit'); X0=-.285; LEN=.570
    for j,t in enumerate((L,O,L)): plank(t,(x,y-.0965+j*.0965,z+.0200),(.36,.094,.039),.004,0)
    for j,t in enumerate((K,O,K)): plank(t,(x,y-.0965+j*.0965,z+.0585),(.33,.090,.036),.004,0)
    zz=z+.0775
    for s in(-1,1):
        ends['on']=True; pts=[(X0,.158),(X0+LEN*.62,.122),(X0+LEN,.158)]
        loft(O if s<0 else L,[[V((x+a,y+s*b+u*.0185,zz+v)) for u,v in((-1,0),(1,0),(1,.040),(-1,.040))] for a,b in pts],True,.004,0); ends['on']=False
    for j,t in enumerate((K,L,L,K)): plank(t,(x+(-.01,.012)[j%2],y-.072+j*.048,zz+.0195),(.375 if t==K else .30,.042,.039),.004,0)
    zz+=.041
    prism(L,[(x+p,y-.088+q) for p,q in crown(.352,.066,.016)],zz,zz+.022,'xy',.003,1,0); prism(O,[(x+p,y+.004+q) for p,q in crown(.300,.032,.010)],zz,zz+.022,'xy',.003,1,0)
    plank(K,(x,y+.072,zz+.011),(.27,.032,.022),.003,0)
    for u in(-.105,.105): strap(x+u,y,z,[(-.1475,0),(.1475,0),(.1475,.120),(.096,.1435),(-.096,.1435),(-.1475,.120)]); box('Steel',(x+u,y-.045,z+.1445),(.036,.034,.006),.0015)
    # Sanded: tray, round posts and legs below, white sheet, rounded seat and back rails laid out like a chair
    x,y,z=P['ChairSanded']; group('ChairSanded')
    slab('Teal',(x,y,z),(.57,.41,.014),.05,0,2)
    for u in(-.19,.19): box('Panel',(x+u,y,z+.019),(.026,.370,.011),0)
    for s in(-1,1):
        kit.tube(O if s<0 else L,[(x-.268,y+s*.176,z+.0445),(x-.258,y+s*.175,z+.0445),(x+.06,y+s*.148,z+.0445),(x+.255,y+s*.175,z+.0445),(x+.268,y+s*.176,z+.0445)],.02,8,radii=[.011,.019,.020,.018,.011])
        kit.lathe(L if s<0 else O,[(.010,0),(.0165,.009),(.0205,.350),(.012,.36)],(x-.19,y+s*.085,z+.0445),(1,0,0),8)
    for s,t in((-1,O),(0,L),(1,O)): kit.lathe(t,[(.008,0),(.013,.007),(.013,.313),(.008,.32)],(x-.16,y+s*.036,z+.0375),(1,0,0),6)
    zz=z+.0655; slab('Panel',(x,y,zz),(.47,.330,.007),.055,0,2); zz+=.0075
    for s in(-1,1): slab(L if s>0 else O,(x-.070,y+s*.0725,zz),(.300,.142,.034),.050,.007,4)
    def bow(k,x0,w,h,b,t):   # back rail, long axis y, bowed towards +x
        n=6; f=lambda v,e: x0+b*(1-(2*v/w)**2)+e; V_=[-w/2+w*i/n for i in range(n+1)]
        prism(k,[(f(v,h/2),y+v) for v in V_]+[(f(v,-h/2),y+v) for v in reversed(V_)],zz,zz+t,'xy',.006,2,1)
    bow(L,.112+x,.290,.036,.018,.030); bow(O,.176+x,.310,.062,.018,.030)
    group('Chair'); chair(P['Chair']); group('ChairPaint'); chair(P['ChairPaint'],True)
    # Upright carton: same build as the stool carton, chair symbol seen from the side, teal band
    x,y,z=P['ChairCarton']; group('ChairCarton'); a,hh=.42,.606
    box('Carton',(x,y,z+hh/2),(a,a,hh),.006); box('Seal',(x,y,z+hh-.0006),(a-.03,.0035,.002),0)
    box('Tape',(x,y,z+hh+.0002),(a-.008,.052,.0022),0); box('Teal',(x,y,z+.042),(a+.0026,a+.0026,.036),0)
    for s in(-1,1): box('Tape',(x+s*(a/2+.0002),y,z+hh-.048),(.0022,.052,.088),0); box('Seal',(x+s*(a/2+.0004),y,z+.40),(.002,.10,.032),.0009)
    for r in(0,math.pi):
        with at((x,y,z),(0,0,r)):
            f=-a/2-.0006; g=(f-.0013,f+.0013); w=.0125
            pts=[(-.125,.135),(-.100,.315),(-.128,.500)]; prism('Steel',[(p-w,q) for p,q in pts]+[(p+w,q) for p,q in reversed(pts)],*g,'xz')
            prism('Steel',[(-.0874,.300),(.075,.300),(.075,.330),(-.0874,.330)],*g,'xz')
            prism('Steel',[(.042,.2995),(.067,.2995),(.081,.135),(.056,.135)],*g,'xz')
            box('Steel',(-.026,f+.0006,.205),(.155,.0022,.016),0)
            for u in(.125,.170): prism('Teal',[(u-.006,.110),(u+.006,.110),(u+.006,.150),(u+.018,.150),(u,.177),(u-.018,.150),(u-.006,.150)],*g,'xz')
            box('Teal',(.1475,f,.095),(.075,.003,.009),0)
    finish('Goods3','local',6500,dict(collision=[],cells={k:dict(origin=list(v),note='Unterkante Mitte') for k,v in P.items()},
        goods=dict(note='Ware mit origin auf Station (0,929 m) oder Ablage (0,769 m) setzen, Vorderseite des Stuhls ist -Y'),replaces=[]))
    p=ME/'manifest-goods3.json'; m=json.loads(p.read_text(encoding='utf8')); assert max(m['groups'].values())<=1500,m['groups']
    for g,c in m['cells'].items():   # real size of every item, width first
        lo=np.min([np.subtract(o['center'],np.divide(o['size'],2)) for n,o in m['objects'].items() if n.rsplit('_',1)[0]==g],0); hi=np.max([np.add(o['center'],np.divide(o['size'],2)) for n,o in m['objects'].items() if n.rsplit('_',1)[0]==g],0)
        c['size']=[round(float(v),4) for v in hi-lo]; print('#',g,'Mass',c['size'],'Versatz',np.round((lo+hi)[:2]/2-c['origin'][:2],4),'z0',round(float(lo[2]),4)); assert abs(lo[2])<2e-4
    p.write_text(json.dumps(m,indent=1),encoding='utf8')

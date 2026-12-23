"""Vier Fahrzeugtypen. Front nach -Y, Raeder auf z=0, Ursprung in der Mitte am Boden."""
from geo import *
def smooth(t): t=max(0,min(1,t)); return t*t*(3-2*t)
SPEC=dict(
 Hatch=dict(L=3.75,W=1.72,R=.31,ax=(-1.16,1.17),
  top=[(-1.875,.36),(-1.89,.55),(-1.80,.74),(-1.55,.84),(-.92,.95),(1.62,.98),(1.83,.92),(1.875,.62),(1.84,.34)]),
 Wagon=dict(L=4.6,W=1.78,R=.33,ax=(-1.42,1.36),
  top=[(-2.3,.36),(-2.31,.55),(-2.22,.73),(-1.95,.84),(-1.0,.97),(2.08,1.0),(2.26,.94),(2.3,.62),(2.26,.34)]),
 Van=dict(L=5.0,W=1.95,R=.35,ax=(-1.62,1.5),
  top=[(-2.5,.4),(-2.51,.62),(-2.42,.88),(-2.1,1.06),(-1.72,1.16),(-.62,1.16),(-.62,2.28),(-.3,2.36),(2.3,2.36),(2.46,2.28),(2.5,1.4),(2.48,.4)]),
 Pickup=dict(L=5.0,W=1.86,R=.39,ax=(-1.55,1.55),
  top=[(-2.5,.45),(-2.51,.68),(-2.44,.93),(-2.15,1.04),(-1.12,1.12),(.78,1.13),(.8,.91),(2.44,.91),(2.46,.45)]))
def wheel(g,g2,s,x,y,R,side):
    w=.21; ax=(side,0,0)
    lathe(g,'Rubber',[(R*.97,-w/2),(R,w*.22),(R*.9,w/2),(R*.62,w/2)],(x,y,R),12,ax,(1,0))
    lathe(g2,'Silver',[(R*.62,w/2),(R*.5,w/2-.045),(0,w/2-.008)],(x,y,R),12,ax,(0,0))
def body(g,paint,s,name):
    L,W,R,ax=s['L'],s['W'],s['R'],s['ax']; zb=.24 if name!='Pickup' else .34; Ra=R+.075
    a0=asin((zb-R)/Ra); arc=lambda yc:[(yc-Ra*cos(t),R+Ra*sin(t)) for t in np.linspace(a0,pi-a0,6)]
    top=s['top']; poly=[(top[0][0]+.06,zb)]+top+[(top[-1][0]-.06,zb)]+arc(ax[1])[::-1]+arc(ax[0])[::-1]
    bm=bmesh.new(); A=[bm.verts.new((-W/2,*p)) for p in poly]; B=[bm.verts.new((W/2,*p)) for p in poly]; n=len(poly)
    bm.faces.new(A);bm.faces.new(B[::-1])
    for q in range(n): bm.faces.new((A[q],B[q],B[(q+1)%n],A[(q+1)%n]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    bm.normal_update(); ed=[e for e in bm.edges if len(e.link_faces)==2 and abs(e.verts[0].co.x-e.verts[1].co.x)<.01]
    bmesh.ops.bevel(bm,geom=ed,offset=.075,segments=1,profile=.5,affect='EDGES',clamp_overlap=True)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
    for v in bm.verts: v.co.x=warp(v.co,L)
    putbm(g,paint,bm)
def warp(c,L):
    t=smooth((abs(c[1])-(L/2-.75))/.75); k=1-.09*t if c[1]<0 else 1-.05*t
    return c[0]*k*(1-.045*smooth((.55-c[2])/.35))
def frame(g,paint,p,fr):
    "Fensterrahmen mit Tiefe und eigener Scheibe. p: unten links, unten rechts, oben rechts, oben links von aussen"
    p=[V(q) for q in p]; b,r,t,l=fr
    def bi(u,v): return p[0]*(1-u)*(1-v)+p[1]*u*(1-v)+p[2]*u*v+p[3]*(1-u)*v
    wb,wt,h=(p[1]-p[0]).length,(p[2]-p[3]).length,((p[3]-p[0]).length+(p[2]-p[1]).length)/2
    q=[bi(l/wb,b/h),bi(1-r/wb,b/h),bi(1-r/max(wt,.2),1-t/h),bi(l/max(wt,.2),1-t/h)]
    n=(p[1]-p[0]).cross(p[3]-p[0]).normalized(); o=n*-.035; vs=p+q+[x+o for x in p]+[x+o for x in q]; fs=[]
    for i in range(4):
        j=(i+1)%4; fs+=[(i,j,4+j,4+i),(4+i,4+j,12+j,12+i),(9+i if i<3 else 8,8+i,12+i,12+j)]
    put(g,paint,vs,fs); m=n*-.014
    put(g,'Glass',[x+m for x in q],[(0,1,2,3)])
def cabin(g,paint,segs,zr,cap=True,seats=(),back=False):
    "segs: rechte Seite von vorn nach hinten als (x,y unten,z unten,x,y oben, Art der Flaeche danach)"
    n=len(segs); bot=[V(s[:3]) for s in segs]; top=[V((s[3],s[4],zr+(s[6] if len(s)>6 else 0))) for s in segs]; mir=lambda v:V((-v.x,v.y,v.z))
    # Umlauf gegen den Uhrzeiger: rechts vorn -> rechts hinten -> links hinten -> links vorn
    ob=bot+[mir(v) for v in bot[::-1]]; ot=top+[mir(v) for v in top[::-1]]
    kinds=[s[5] for s in segs[:-1]]; kinds=kinds+[segs[-1][5]]+kinds[::-1]+['F']; N=len(ob)
    for i,k in enumerate(kinds):
        j=(i+1)%N; quad=[ob[i],ob[j],ot[j],ot[i]]
        if k=='s': put(g,paint,quad,[(0,1,2,3)])
        elif k in'gFR': frame(g,paint,quad,dict(g=(.035,.045,.05,.045),F=(.03,.05,.07,.05),R=(.05,.07,.07,.07))[k])
    c=sum((v for v in ot),V())/N
    ring=lambda k,dz:[V((c.x+(v.x-c.x)*k,c.y+(v.y-c.y)*(1-(1-k)*.55),v.z+dz)) for v in ot]
    R=[ot,ring(.94,.045),ring(.78,.075)]; vs=[v for r in R for v in r]
    fs=[(a*N+i,a*N+(i+1)%N,(a+1)*N+(i+1)%N,(a+1)*N+i) for a in(0,1) for i in range(N)]+[tuple(range(2*N,3*N))]
    put(g,paint,vs,fs)
    inn=lambda r,k,dz:[V((v.x*k,c.y+(v.y-c.y)*k,v.z+dz)) for v in r]
    put(g,'Rubber',inn(ot,.97,-.03),[tuple(reversed(range(N)))]); put(g,'Rubber',inn(ob,.96,.016),[tuple(range(N))])
    for x,y in seats: box(g,'Rubber',(x,y,bot[0].z+.17),(.44,.13,.36))
def disc(g,col,x,y,z,r,sg,seg=8,sx=1,t=.05): prism(g,col,[(x+sx*r*cos(tau*(i+.5)/seg),z+r*sin(tau*(i+.5)/seg)) for i in range(seg)],y,y+sg*t,'xz')
def car(name,paint,g='Set',wheels=None):
    s=SPEC[name]; L,W,R=s['L'],s['W'],s['R']; h=W/2; body(g,paint,s,name)
    for i,(y,fn) in enumerate(zip(s['ax'],'FR')):
        for sd,sn in((-1,'L'),(1,'R')):
            a,b=(f'{wheels}_Wheel{fn}{sn}',f'{wheels}_Rim{fn}{sn}') if wheels else (g,g)
            wheel(a,b,s,sd*(h-.115),y,R,sd)
    if name=='Hatch':
        cabin(g,paint,[(.60,-1.0,.945,.50,-.36,'s'),(.74,-.86,.95,.60,-.26,'g'),(.78,.22,.96,.64,.30,'g'),(.75,1.36,.975,.62,1.12,'s'),(.60,1.60,.98,.50,1.30,'R')],1.42,seats=[(-.33,.1),(.33,.1),(-.33,.95),(.33,.95)])
        nose,tail,zl,zt,zg=-1.875,1.86,.66,.74,.5
    if name=='Wagon':
        cabin(g,paint,[(.62,-1.08,.962,.51,-.36,'s'),(.77,-.93,.965,.62,-.25,'g'),(.81,.18,.98,.66,.24,'g'),(.81,1.12,.99,.66,1.1,'g'),(.77,2.0,1.0,.63,1.80,'s'),(.63,2.16,1.0,.53,1.95,'R')],1.44,seats=[(-.35,.05),(.35,.05),(0,1.0)])
        for x in(-.58,.58):
            tube(g,'Dark',[(x,-.1,1.47),(x,.05,1.56),(x,1.55,1.56),(x,1.7,1.47)],.024,3,cap=(0,0))
        nose,tail,zl,zt,zg=-2.3,2.285,.65,.76,.5
    if name=='Van':
        cabin(g,paint,[(.72,-1.92,1.12,.66,-1.28,'s'),(.87,-1.72,1.16,.76,-1.1,'g'),(.90,-.60,1.17,.86,-.60,'x')],2.12,seats=[(-.4,-.82),(.4,-.82)])
        nose,tail,zl,zt,zg=-2.5,2.5,.78,1.05,.58
        for x in(-.4,.4):
            box(g,'Rubber',(x,2.462,1.82),(.6,.06,.46)); box(g,'Glass',(x,2.483,1.82),(.52,.06,.38))
        box(g,'Dark',(0,2.475,1.3),(.03,.05,1.3))
        for sd in(-1,1):
            box(g,'Dark',(sd*.976,.35,1.5),(.03,1.7,.05)); box(g,'Dark',(sd*.976,.35,.62),(.03,1.7,.07))
    if name=='Pickup':
        cabin(g,paint,[(.68,-1.18,1.108,.56,-.55,'s'),(.81,-1.03,1.11,.68,-.44,'g'),(.84,-.02,1.12,.71,.02,'g'),(.82,.60,1.13,.70,.55,'s'),(.68,.74,1.13,.60,.68,'R')],1.68,seats=[(-.38,-.1),(.38,-.1),(0,.45)])
        nose,tail,zl,zt,zg=-2.5,2.47,.82,.86,.62
        for sd in(-1,1): box(g,paint,(sd*(h-.10),1.61,1.0),(.12,1.62,.28))
        box(g,paint,(0,2.375,1.0),(W-.33,.1,.28)); box(g,'Rubber',(0,1.56,.918),(W-.34,1.5,.03))
        box(g,'Wood',(-.25,1.5,1.03),(.8,1.1,.2)); box(g,'Wood',(.45,1.72,1.0),(.42,.9,.14))
        box(g,'Dark',(0,2.43,1.02),(.34,.03,.06))
    # Stossfaenger, Leuchten, Kennzeichenfeld, Spiegel, Griffe
    pl=lambda y,sg,w,d:[(-w,y+sg*.14),(-w*.86,y-sg*d),(w*.86,y-sg*d),(w,y+sg*.14)]
    zb=.36 if name in('Hatch','Wagon') else .46
    prism(g,'Dark',pl(nose,1,h*.86,.05),zb-.09,zb+.09); prism(g,'Dark',pl(tail,-1,h*.92,.05),zb-.09,zb+.09)
    for sd in(-1,1):
        disc(g,'White',sd*h*.62,nose+.06,zl,.105,-1,8,1.25,.085)
        box(g,'Red',(sd*h*.80,tail-.02,zt),(.13,.09,.24 if name!='Hatch' else .2))
        x=sd*(h+.03); ym,zm=dict(Hatch=(-.72,1.03),Wagon=(-.78,1.05),Van=(-1.5,1.3),Pickup=(-.88,1.2))[name]
        box(g,'Dark',(x,ym,zm),(.2,.1,.15))
        for yd in dict(Hatch=(.02,),Wagon=(0,),Van=(-.8,),Pickup=(-.2,))[name]: box(g,'Dark',(sd*(h+.0),yd,.84 if name in('Hatch','Wagon') else .98),(.03,.17,.035))
    box(g,'Rubber',(0,nose+.03,zg+.06),(h*.8,.09,.12))
    for y,q in((nose-.062,1),(tail+.062,-1)): put(g,'White',[(-.21*q,y,zb-.055),(.21*q,y,zb-.055),(.21*q,y,zb+.055),(-.21*q,y,zb+.055)],[(0,1,2,3)])

"""Pflanzenformen. Jede Form liefert Teile (Rolle, Punkte, Dreiecke, Normalen je Ecke), lokal, Meter, +Z oben."""
from math import *
from random import Random
from mathutils import Vector as V, Matrix as M

PHI=(1+5**.5)/2
def _ico():
    v=[V(p).normalized() for p in [(-1,PHI,0),(1,PHI,0),(-1,-PHI,0),(1,-PHI,0),(0,-1,PHI),(0,1,PHI),(0,-1,-PHI),(0,1,-PHI),(PHI,0,-1),(PHI,0,1),(-PHI,0,-1),(-PHI,0,1)]]
    f=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
    return v,f
def _ring():
    v=[V((0,0,1))]
    for z,r,o in((.56,.80,0),(-.05,1,.5),(-.66,.72,0)):
        v+=[V((r*cos(tau*(i+o)/6),r*sin(tau*(i+o)/6),z)) for i in range(6)]
    v.append(V((0,0,-.86))); f=[]
    for i in range(6):
        j=(i+1)%6
        f+=[(0,1+i,1+j),(1+i,7+i,1+j),(1+j,7+i,7+j),(7+i,13+j,7+j),(7+i,13+i,13+j),(19,13+j,13+i)]
    return v,f
SHAPES={20:_ico(),36:_ring()}

class Plant:
    def __init__(s,seed): s.r=Random(seed); s.parts=[]
    def add(s,role,vs,fs,ref,soft=0,center=None):
        """ref: Punkt im Innern (oder einer je Dreieck). Dreiecke zeigen immer davon weg."""
        out=[];ns=[]
        for n,f in enumerate(fs):
            q=ref[n] if isinstance(ref,list) else ref
            a,b,c=(vs[i] for i in f); m=(b-a).cross(c-a)
            if m.length<1e-9: continue
            m.normalize()
            if m.dot((a+b+c)/3-q)<0: f=(f[0],f[2],f[1]); m=-m
            out.append(f)
            for i in f: ns.append((m*(1-soft)+(vs[i]-(center or q)).normalized()*soft).normalized() if soft else m.copy())
        s.parts.append([role,vs,out,ns])
    def blob(s,role,c,rx,ry,rz,n=36,jit=.12,soft=.68,flat=None,cut=None,yaw=None):
        r=s.r; vs0,fs=SHAPES[n]; c=V(c)
        q=M.Rotation(r.random()*tau if yaw is None else yaw,3,'Z')
        if n==20: q=q@M.Rotation(r.uniform(.2,1.2),3,'X')
        w=M.Rotation(r.random()*tau,3,'Z'); wi=w.transposed(); vs=[]
        for p in vs0:
            p=q@p*(1+r.uniform(-jit,jit)); z=p.z
            if flat is not None: z=min(z,flat+(z-flat)*.18)
            p=w@V((p.x*rx,p.y*ry,0)); vs.append(c+V((p.x,p.y,z*rz)))
        if cut is not None: fs=[f for f in fs if max(vs[i].z for i in f)>cut]
        s.add(role,vs,fs,c,soft,c)
    def limb(s,role,rows,n=5,cap=False,twist=0):
        """rows: (Mitte, Radius). Radius 0 am Ende gibt eine Spitze."""
        vs=[];fs=[];ref=[]; k=len(rows)
        d=(V(rows[-1][0])-V(rows[0][0])).normalized(); u=d.orthogonal().normalized(); w=d.cross(u)
        idx=[]
        for c,rad in rows:
            c=V(c)
            if rad==0: idx.append([len(vs)]*n); vs.append(c); continue
            idx.append(list(range(len(vs),len(vs)+n)))
            vs+=[c+(u*cos(tau*i/n+twist)+w*sin(tau*i/n+twist))*rad for i in range(n)]
        for a in range(k-1):
            m=(V(rows[a][0])*.6+V(rows[a+1][0])*.4)
            for i in range(n):
                j=(i+1)%n; A,B=idx[a],idx[a+1]
                fs.append((A[i],A[j],B[i])); ref.append(m)
                if rows[a+1][1]: fs.append((A[j],B[j],B[i])); ref.append(m)
        if cap:
            for i in range(1,n-1): fs.append((idx[-1][0],idx[-1][i],idx[-1][i+1])); ref.append(V(rows[0][0]))
        s.add(role,vs,fs,ref)
    def spike(s,role,a,tip,w,mid=None,bow=.5):
        """Dreikantiger Halm, von allen Seiten sichtbar. Mit mid geknickt."""
        if mid: s.limb(role,[(a,w*.45),(mid,w),(tip,0)],3,twist=s.r.random()*tau)
        else: s.limb(role,[(a,w),(tip,0)],3,twist=s.r.random()*tau)
    def tris(s): return sum(len(p[2]) for p in s.parts)
    def points(s): return [v for p in s.parts for v in p[1]]
    def xform(s,m):
        r=m.to_3x3()
        for p in s.parts: p[1]=[m@v for v in p[1]]; p[3]=[(r@n).normalized() for n in p[3]]
    def shear(s,nx,ny):
        for p in s.parts:
            for v in p[1]: v.z+=nx*v.x+ny*v.y

# ---------- Bäume. S = Größe aus network.json, w = Kronenbreite 0..1, lift = Kronenansatz zusätzlich
def leaves(p,tone):
    return {'light':('LeafL','LeafL'),'dark':('LeafD','LeafD'),'mix':('LeafD','LeafL'),'gold':('Accent','Accent'),'turn':('LeafL','Accent')}[tone]
def trunk(p,S,top,role='Bark',n=5,rad=.034,bend=.02):
    r=p.r; k=V((r.uniform(-1,1),r.uniform(-1,1),0))*S*bend
    p.limb(role,[((0,0,-.10),S*rad*1.45),(k*.4+V((0,0,S*.11)),S*rad*.9),(k+V((0,0,top)),S*rad*.5)],n)
    return k
def round_tree(p,S,near,w,lift,tone):
    lo,hi=leaves(p,tone); r=p.r; g=lift*S
    if not near:
        p.limb('Bark',[((0,0,-.10),S*.036),((0,0,S*.45),S*.022)],3)
        a=r.random()*tau
        p.blob(lo,(cos(a)*S*.09*w,sin(a)*S*.09*w,S*.50+g*.5),S*.33*w,S*.29*w,S*.23,20,.10)
        p.blob(hi,(-cos(a)*S*.10*w,-sin(a)*S*.10*w,S*.69+g*.5),S*.23*w,S*.22*w,S*.19,20,.10); return
    k=trunk(p,S,S*.52+g); a=r.random()*tau
    p.blob(lo,(0,0,S*.56+g),S*.265*w,S*.25*w,S*.235)
    for i,(rad,z,q,n) in enumerate(((.21,.46,.20,36),(.215,.56,.19,20),(.10,.74,.215,36))):
        b=a+i*2.2+r.uniform(-.25,.25); c=V((cos(b)*S*rad*w,sin(b)*S*rad*w,S*z+g))
        p.blob((lo,lo if tone!='mix' or r.random()<.5 else hi,hi)[i],c,S*q*w,S*q*w*.95,S*q*.82,n)
        if i<2: p.limb('Bark',[(k*.5+V((0,0,S*.22+g*.8)),S*.017),(c*.8+V((0,0,-S*.03)),0)],3)
def oval_tree(p,S,near,w,lift,tone):
    lo,hi=leaves(p,tone); r=p.r; g=lift*S
    if not near:
        p.limb('Bark',[((0,0,-.10),S*.033),((0,0,S*.4),S*.02)],3)
        p.blob(lo,(0,0,S*.45+g*.5),S*.25*w,S*.24*w,S*.24,20,.09)
        p.blob(hi,(S*.02,0,S*.74+g*.5),S*.19*w,S*.18*w,S*.24,20,.09); return
    k=trunk(p,S,S*.5+g); a=r.random()*tau
    for i,(rad,z,q,h,n) in enumerate(((.06,.42,.245,.19,36),(.065,.57,.24,.19,36),(.035,.75,.19,.19,36),(.15,.50,.155,.14,20))):
        b=a+i*2.5; c=V((cos(b)*S*rad*w,sin(b)*S*rad*w,S*z+g))
        p.blob(lo if i in(0,3) else hi,c,S*q*w,S*q*w*.94,S*h,n)
    for i in(0,3): 
        b=a+i*2.5+.6; p.limb('Bark',[(k*.4+V((0,0,S*.16+g*.8)),S*.015),(V((cos(b)*S*.15*w,sin(b)*S*.15*w,S*.33+g)),0)],3)
def crown_tree(p,S,near,w,lift,tone):
    """Breite, offene Krone aus getrennten Ballen auf sichtbaren Ästen."""
    if not near: return round_tree(p,S,near,w,lift,tone)
    lo,hi=leaves(p,tone); r=p.r; g=lift*S; k=trunk(p,S,S*.44+g,rad=.036); a=r.random()*tau
    top=k+V((0,0,S*.40+g))
    for i,(rad,z,q,n) in enumerate(((.175,.53,.22,36),(.185,.60,.205,36),(.175,.51,.20,20),(.02,.74,.24,36))):
        b=a+i*2.09+r.uniform(-.2,.2); c=V((cos(b)*S*rad*w,sin(b)*S*rad*w,S*z+g))
        p.blob(hi if i in(1,3) else lo,c,S*q*w,S*q*w*.92,S*q*.76,n)
        if i<3: p.limb('Bark',[(top-V((0,0,S*(.16-.03*i))),S*.019),(c-V((0,0,S*.02)),S*.006)],3)
def birch(p,S,near,w,lift,tone='light'):
    r=p.r; g=lift*S; lo,hi=('LeafL','LeafL') if r.random()<.6 else ('LeafD','LeafL')
    if not near:
        p.limb('Pale',[((0,0,-.10),S*.026),((0,0,S*.55),S*.014)],3)
        p.blob(lo,(S*.03,0,S*.50+g),S*.2*w,S*.19*w,S*.21,20,.1); p.blob(hi,(-S*.02,0,S*.77+g),S*.15*w,S*.15*w,S*.21,20,.1); return
    k=trunk(p,S,S*.80+g*.6,'Pale',5,.026,.03); a=r.random()*tau
    for i,(rad,z,q,h,n) in enumerate(((.075,.44,.155,.14,20),(.07,.56,.175,.16,36),(.05,.72,.15,.16,36),(.015,.87,.105,.14,20))):
        b=a+i*2.3; c=V((cos(b)*S*rad*w,sin(b)*S*rad*w,S*z+g)); p.blob((lo,lo,hi,hi)[i],c,S*q*w,S*q*w,S*h,n)
        if i<2: p.limb('Bark',[(V((k.x*.6,k.y*.6,S*(.24+.13*i)+g*.6)),S*.010),(c,0)],3)
    # dunkle Rindenstriche als flache Keile, die aus dem Stamm stehen
    for i in range(5):
        z=S*(.05+.065*i); t=r.random()*tau; f=z/(S*.11); rr=S*.026*(1.45-.55*f if f<1 else .9-.2*(f-1)*.3)*.83
        c=k*(.4*min(1,f)); d=V((cos(t),sin(t),0)); u=V((-sin(t),cos(t),0)); o=c+d*rr+V((0,0,z)); L=S*.017
        vs=[o-u*L-d*.03,o+u*L-d*.03,o+d*S*.007+V((0,0,.035)),o+d*S*.007-V((0,0,.035))]
        p.add('Bark',vs,[(0,2,3),(1,2,3)],o-d*.05+V((0,0,0)))
def fir(p,S,near,w,lift,tone='fir'):
    r=p.r; g=lift*S
    if near: p.limb('Bark',[((0,0,-.10),S*.043),((0,0,S*.26+g),S*.028)],5); T=5; N=14
    else: p.limb('Bark',[((0,0,-.10),S*.036),((0,0,S*.22),S*.03)],3); T=3; N=8 if near is False else 6
    a=r.random()*tau; slim=r.uniform(.86,1.08)
    for t in range(T):
        f=t/(T-1); R=S*(.245-.165*f**.9)*w*slim; z=S*(.15+(.56 if near else .47)*f)+g; h=S*((.30-.03*f) if near else .37+.0*f); h=min(h,S*1.0+g*.3-z) if t<T-1 else S*1.0+g*.3-z
        vs=[V((0,0,z+h)),V((0,0,z+h*.22))]; a+=.9
        for i in range(N):
            tip=i%2==0; q=R*(r.uniform(.88,1.14) if tip else r.uniform(.60,.74)); zz=z+(-S*r.uniform(.012,.035) if tip else S*.022)
            vs.append(V((q*cos(a+tau*i/N),q*sin(a+tau*i/N),zz)))
        fs=[(0,2+i,2+(i+1)%N) for i in range(N)]
        # Unterseite: Kerben als Vieleck, je Zacken ein Dreieck
        k=[2+i for i in range(1,N,2)]; fs+=[(k[0],k[i],k[i+1]) for i in range(1,len(k)-1)]+[(2+(i-1)%N,2+i,2+i+1) for i in range(0,N,2)]
        vs.pop(1); fs=[tuple(j-1 if j>1 else j for j in f) for f in fs]
        ref=V((0,0,z+h*.5)); p.add('LeafD' if f>.7 or tone=='bright' and f>.4 else 'Fir',vs,fs,ref,.22,V((0,0,z-h*.2)))
def pine(p,S,near,w,lift,tone='fir'):
    r=p.r; g=lift*S; a=r.random()*tau
    lo,hi=('Fir','LeafD')
    if not near:
        p.limb('Bark',[((0,0,-.10),S*.03),((0,0,S*.75),S*.016)],3)
        p.blob(lo,(cos(a)*S*.07,sin(a)*S*.07,S*.63),S*.24*w,S*.21*w,S*.13,20,.1); p.blob(hi,(-cos(a)*S*.03,0,S*.84),S*.19*w,S*.17*w,S*.135,20,.1); return
    k=V((cos(a+1),sin(a+1),0))*S*.05
    p.limb('Bark',[((0,0,-.10),S*.045),(k+V((0,0,S*.33)),S*.026),(k*.4+V((0,0,S*.86+g*.5)),S*.012)],5)
    for i,(rad,z,q,n) in enumerate(((.15,.56,.165,36),(.15,.64,.165,36),(.07,.76,.19,36),(.02,.90,.14,20))):
        b=a+i*2.4; c=V((cos(b)*S*rad*w,sin(b)*S*rad*w,S*z+g*.6)); p.blob((lo,lo,hi,hi)[i],c,S*q*w,S*q*w*.88,S*(.105 if i<3 else .095),n,.12,.45)
        if i<3: p.limb('Bark',[(k*.8+V((0,0,S*(z-.13)+g*.6)),S*.013),(c,0)],3)
TREES=dict(round=round_tree,oval=oval_tree,crown=crown_tree,birch=birch,fir=fir,pine=pine)

# ---------- Unterwuchs. near steuert die Dichte
def bush(p,near,s=1):
    r=p.r; h=r.uniform(.75,1.15)*s; D,L=r.choice([('LeafD','LeafL'),('LeafD','LeafD'),('LeafD','LeafL'),('Fir','LeafD'),('LeafL','LeafL')])
    p.blob(D,(0,0,h*.34),h*.82,h*.70,h*.66,36 if near else 20,.14,.65,cut=-.02)
    if near or r.random()<.5:
        a=r.random()*tau; p.blob(L,(cos(a)*h*.62,sin(a)*h*.62,h*.24),h*.50,h*.46,h*.48,20,.13,.65,cut=-.02)
    if near: p.blob(D,(cos(a+2.6)*h*.60,sin(a+2.6)*h*.60,h*.17),h*.42,h*.40,h*.36,20,.13,.65,cut=-.02)
def tuft(p,near,s=1,role='LeafL',n=None):
    r=p.r; n=n or(8 if near else 5); a=r.random()*tau
    for i in range(n):
        t=a+i*tau/n*1.62; h=r.uniform(.42,.85)*s; o=r.uniform(.03,.16)*s; l=r.uniform(.12,.34)*s
        p.spike(role,(cos(t)*o,sin(t)*o,-.08),(cos(t)*(o+l),sin(t)*(o+l),h),.042*s)
def fern(p,near,s=1):
    r=p.r; n=6 if near else 5; a=r.random()*tau; role='LeafD' if r.random()<.75 else 'Fir'
    for i in range(n):
        t=a+tau*i/n+r.uniform(-.2,.2); l=r.uniform(.55,.8)*s; d=V((cos(t),sin(t),0)); u=V((-sin(t),cos(t),0)); w=.13*s
        A=V((0,0,-.05))+d*.03; B=d*l*.48+V((0,0,l*.62)); T=d*l*1.12+V((0,0,l*.42))
        vs=[A,B-u*w,B+u*w,B-V((0,0,.05*s))+d*.0,T]; vs[3].z-=.02
        p.add(role,vs,[(0,1,2),(1,2,4),(0,1,3),(0,3,2),(1,3,4),(3,2,4)],(B*3+vs[3])/4-V((0,0,.004)))
def flowers(p,near,role,alt=None,s=1):
    r=p.r
    for i in range(5 if near else 3):
        t=r.random()*tau; q=sqrt(r.random())*.55; x,y=cos(t)*q,sin(t)*q; h=r.uniform(.30,.56); R=r.uniform(.12,.18)
        p.spike('LeafD',(x,y,-.06),(x,y,h+.02),.018); o=r.random()*tau; c=V((x,y,h))
        vs=[c+V((0,0,R*.55))]+[c+V((R*cos(o+tau*j/5),R*sin(o+tau*j/5),-R*.18+(R*.22 if j%2 else 0))) for j in range(5)]
        p.add(alt if alt and r.random()<.35 else role,vs,[(0,1+j,1+(j+1)%5) for j in range(5)],c-V((0,0,R)))
    tuft(p,near,.75,'LeafD',3)
def boulder(p,near,s,role='Pale'):
    r=p.r; e=r.uniform(.68,.92)
    p.blob(role,(0,0,s*.13),s*1.05,s*e,s*r.uniform(.52,.66),36 if near else 20,.12,0,flat=.52,cut=-.03)
def reed(p,s=1):
    r=p.r
    for i in range(8):
        t=r.random()*tau; q=r.uniform(.03,.30); h=r.uniform(1.0,1.75)*s; x,y=cos(t)*q,sin(t)*q
        p.spike('LeafL' if i%3 else 'LeafD',(x,y,-.10),(x+cos(t)*.22,y+sin(t)*.22,h),.036)
    e=r.random()*tau
    for i in range(2):
        t=e+i*2.6; x,y=cos(t)*.13,sin(t)*.13; h=r.uniform(1.35,1.75)*s
        p.limb('Bark',[((x,y,h-.30),0.0001),((x,y,h-.26),.045),((x,y,h),0)],4); p.spike('LeafD',(x,y,-.10),(x,y,h-.2),.02)
def stump(p,face):
    r=p.r; R=r.uniform(.24,.36); h=r.uniform(.32,.55); n=7
    p.limb('Bark',[((0,0,-.10),R*1.45),((0,0,h*.4),R*1.04),((0,0,h),R)],n)
    c=V((0,0,h+.012)); vs=[c+V((0,0,.02))]+[V((R*cos(tau*i/n),R*sin(tau*i/n),h)) for i in range(n)]
    d=V((0,0,1)).orthogonal()
    # gleiche Ringlage wie limb
    u=V((0,0,1)).orthogonal().normalized(); w=V((0,0,1)).cross(u)
    vs=[c]+[V((0,0,h))+(u*cos(tau*i/n)+w*sin(tau*i/n))*R for i in range(n)]
    p.add(face,vs,[(0,1+i,1+(i+1)%n) for i in range(n)],V((0,0,0)))
def log(p,face,L):
    r=p.r; R=r.uniform(.21,.30); n=7; a,b=V((-L/2,0,R*.62)),V((L/2,0,R*.55))
    p.limb('Bark',[(a,R),(b,R*.86)],n)
    d=(b-a).normalized(); u=d.orthogonal().normalized(); w=d.cross(u)
    for c,q,s in((a,R,-1),(b,R*.86,1)):
        vs=[c+d*.02*s]+[c+(u*cos(tau*i/n)+w*sin(tau*i/n))*q for i in range(n)]
        p.add(face,vs,[(0,1+i,1+(i+1)%n) for i in range(n)],c-d*s)
    p.limb('Bark',[((L*.12,0,R),R*.34),((L*.2,.12,R*2.6),R*.2)],4,cap=True)
    p.limb('Bark',[((-L*.2,0,R),R*.3),((-L*.24,-R*2.1,R*1.7),0)],4)
def box(p,role,x0,x1,y0,y1,z0,z1):
    vs=[V((x,y,z)) for z in(z0,z1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
    p.add(role,vs,[(0,1,2),(0,2,3),(4,5,6),(4,6,7)]+[t for i in range(4) for t in((i,(i+1)%4,4+i),((i+1)%4,4+(i+1)%4,4+i))],V(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)))

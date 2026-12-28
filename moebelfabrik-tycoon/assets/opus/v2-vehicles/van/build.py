"""Van, second version: tall parcel van with two hinged rear doors. Front -Y, driver side L = +X, origin on the ground between the axles.
bash run.sh build.py"""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,__file__.replace('\\','/').rsplit('/',1)[0])
from common import *
r4=lambda c:[round(float(x),4) for x in c]
A=1.75; R,W,TX=.36,.235,.812; AR=.443; CZ=.402; SILL=.40; FL=.81          # half wheelbase, wheel, track, arch, sill, load floor
YB=2.945; YR=3.060; HX,HY=.815,3.069; ZD0,ZD1=.605,2.440          # body end, door face, hinge, door bottom and top
WB=(-1.70,1.42); SL=.735                                          # windscreen base (y,z) and run per rise
TAB=[(.30,.915),(.55,.945),(.95,.957),(1.50,.950),(2.10,.912),(2.52,.868)]
fx=lambda y,z: lerp(TAB,z)-.055*smooth((-1.9-y)/.36)
P=lambda y,z,d: V((fx(y,z)-d,y,z)); VS=(.95,1.5,2.1)
hz=lambda y: lerp([(-2.27,1.130),(-2.235,1.175),(-2.12,1.225),(-1.93,1.315),(-1.80,1.385),(-1.66,1.445)],y)
al=lambda z,o=0: -1.630+.723*(z-WB[1])+o                          # front edge of the screen pillar, 14 mm proud of the screen
zl=lambda y,o=0: WB[1]+(y-o+1.630)/.723                           # its inverse
yf=lambda x,z=.74: -2.615+.31*abs(x/.895)**3+.05*smooth((z-.74)/.40)
def roof(rows,cols):
    G=[]
    for i,(y,z,b,q) in enumerate(rows):
        h=[]
        for f,dr in cols:
            zz=z-dr*q-((0,.022,.018,.024)[i] if i<4 and f==cols[-1][0] else 0);      # side edge runs straight into the front corner
            h.append((f*fx(0,zz),y+b*.07*abs(f)**3,zz))
        G.append([V((-x,yy,zz)) for x,yy,zz in h[:0:-1]]+[V(p) for p in h])
    sheet('Brand',G,.03)
def bonnet(rows,cols):
    G=[]
    for i,(y,z,b) in enumerate(rows):
        C=cols[:-1]+((cols[-1][0],(.068,.126,.124,.110)[i] if i<4 else cols[-1][1]),)          # the skirt runs out towards the nose corner
        h=[(f*fx(y+b*.31*abs(f)**3,z-dr),y+b*.31*abs(f)**3,z-dr) for f,dr in C]
        G.append([V((-x,yy,zz)) for x,yy,zz in h[:0:-1]]+[V(p) for p in h])
    sheet('Brand',G,.016)
def seat(x,y,z,off=0,w=.50):
    box('Graphite',(x,y,z-.085),(.50,.48,.17),.025)
    with at((x+off,y+.245,z+.28),(-.11,0,0)): box('Graphite',(0,0,0),(w,.09,.72),.025)
    box('Black',(x,y+.02,z-.27),(.36,.40,.22),0); box('Graphite',(x,y+.300,z+.745),(.26,.08,.18),.02); box('Black',(x,y+.290,z+.645),(.12,.03,.05),0)
def steering(c,tilt,r,base):
    n=V((0,math.cos(tilt),math.sin(tilt))); c=V(c); cyl('Black',c-n*.035,V(base),.024,6)
    g0=state['g']; group('VanBar'); q=frame(n)
    tube('Black',[c+q@V((r*math.cos(t),r*math.sin(t),0)) for t in[2*math.pi*i/16 for i in range(16)]],.016,5,closed=True)
    lathe('Black',[(0,-.03),(.045,-.03),(.05,0),(.036,.014),(0,.014)],c,n,8)
    up=q.inverted()@V((0,0,1)); a0=math.atan2(up.y,up.x)
    for a in(math.pi/2,-math.pi/2,math.pi): tube('Black',[c-n*.008,c+q@V((r*math.cos(a0+a),r*math.sin(a0+a),0))],.013,4)
    group(g0); return dict(pivot=r4(c),axis=[round(x,5) for x in n],radius=r,range=[-110,110],note='Achse zeigt zum Fahrer')

reset(); hub=dict(VanLFront=(TX,-A,R),VanRFront=(-TX,-A,R),VanLBack=(TX,A,R),VanRBack=(-TX,A,R))
for n,c in hub.items(): wheel(n,c,R,W)
group('Van')
# ---- sides, identical left and right
FY=lambda z: yf(.905,z)+.004                                      # fender front edge follows the nose panel
fend=[(-1.29,.57),(-1.29,1.42),(-1.616,1.42),(-1.640,1.386)]+[(y,z-.068) for y,z in((-1.802,1.385),(-1.939,1.315),(-2.109,1.225),(-2.215,1.175))]+[(FY(z),z) for z in(1.045,.95,.84,.74)]+[(FY(.74),.52)]+arc(-A,CZ,AR,SILL)[1:-1]      # both tips of the wing end behind the arch trim
door=[(-1.275,SILL),(-.225,SILL),(-.225,2.29),(al(2.29,.08),2.29),(-1.275,zl(-1.275,.08))]
dh=rnd_([(-1.185,1.36),(-.315,1.36),(-.315,2.17),(al(2.17,.175),2.17),(-1.185,zl(-1.185,.175))],.05)
back=lambda poly,vs=VS: skin('Black',poly,lambda u,v,d:P(u,v,d+.018),.030,vs=vs,e=0)     # closed strip behind a seam, reaches through the panel
for m in(False,True):
    with at(mirror=m):
        skin('Brand',fend,P,.04,us=(-1.93,),vs=VS)
        skin('Brand',door,P,.042,[dh],vs=VS); pane(dh,P,vs=(1.5,2.1))
        skin('Brand',[(al(1.352),1.352),(al(1.352,.07),1.352),(al(2.362,.07),2.362),(al(2.335),2.335)],lambda u,v,d:P(u,v,d-.006),.048,vs=VS)      # 6 mm proud, its foot lies on the wing
        skin('Black',[(al(1.43,.076),1.43),(-1.285,1.43),(-1.285,zl(-1.285,.076))],P,.02,e=.004,vs=VS)
        skin('Brand',[(al(2.302,.08),2.302),(-.212,2.302),(-.212,2.485),(-.35,2.478),(-.664,2.435),(-.835,2.386),(al(2.372,.08),2.374)],P,.042)
        back([(al(1.40,.03),1.34),(-1.245,1.34),(-1.245,zl(-1.245,.11)),(al(2.34,.11),2.34),(al(2.34,.03),2.34)]); skin('Black',[(-1.293,.42),(-1.2425,.42),(-1.2425,1.41),(-1.3225,1.41),(-1.3225,.53),(-1.293,.50)],lambda u,v,d:V((lerp([(SILL,fx(0,SILL)),(.95,fx(0,.95)),(1.5,fx(0,1.5))],v)-d-.018,u,v)),.030,vs=(.95,),e=0)      # follows the flat wing panel, stays clear of the arch
        back([(-.2525,.42),(-.1725,.42),(-.1725,2.47),(-.2525,2.47)]); back([(al(2.26,.10),2.26),(-.24,2.26),(-.24,2.34),(al(2.34,.10),2.34)],())
        for cy in(-A,A): flare(cy,CZ,AR,SILL,.840 if cy<0 else .885,.975)
        house(-A,CZ,AR,SILL,.468,.886,.05); house(A,CZ,AR,SILL,.684,.915,.05)
        for q in([(-1.262,.66),(-.236,.66),(-.236,.80),(-1.262,.80)],[(2.195,.66),(2.935,.66),(2.935,.80),(2.075,.80)]): skin('Black',q,lambda u,v,d:P(u,v,d-.022),.03,e=.012,back_=False)
        box('Black',(fx(0,1.24)+.012,-.36,1.24),(.030,.17,.036),.008)
        box('Black',(.86,0,.37),(.10,2.56,.09),.015)
        # mirror
        tube('Black',[(.925,-1.40,1.50),(1.03,-1.42,1.52)],.022,5); xm=1.040
        loft('Black',[[V((xm+u*k,y,1.67+w*k)) for u,w in rnd_([(-.055,-.18),(.055,-.18),(.055,.18),(-.055,.18)],.03,1)] for y,k in((-1.50,.70),(-1.46,1),(-1.39,1))])
        box('Nickel',(xm,-1.388,1.67),(.085,.008,.30),0)
# left side: one closed wall; right side: sliding door, seam and rail
wall=lambda a:[(a,SILL)]+arc(A,CZ,AR,SILL)+[(YB,SILL),(YB,2.49),(a,2.49)]
emb=lambda a,b,z0,z1,s=False: skin('Brand',rnd_([(a,z0),(b,z0),(b,z1),(a,z1)],.07,2),lambda u,v,d:P(u,v,d-.013),.013,vs=VS,e=.013,back_=False)
skin('Brand',wall(-.200),P,.04,vs=VS); emb(-.05,1.36,1.02,2.22); emb(1.50,2.80,1.02,2.22)
skin('Black',[(-.19,.66),(1.305,.66),(1.425,.80),(-.19,.80)],lambda u,v,d:P(u,v,d-.022),.03,e=.012,back_=False)
with at(mirror=True):
    skin('Brand',[(-.200,SILL),(1.120,SILL),(1.120,2.49),(-.200,2.49)],P,.04,vs=VS); skin('Brand',wall(1.140),P,.04,vs=VS)
    back([(1.09,.42),(1.17,.42),(1.17,2.47),(1.09,2.47)])
    emb(-.06,.98,1.44,2.22); emb(-.06,.98,.94,1.32); emb(1.28,2.80,1.50,2.22)
    skin('Black',[(-.19,.66),(1.110,.66),(1.110,.80),(-.19,.80)],lambda u,v,d:P(u,v,d-.022),.03,e=.012,back_=False); skin('Black',[(1.150,.66),(1.305,.66),(1.425,.80),(1.150,.80)],lambda u,v,d:P(u,v,d-.022),.03,e=.012,back_=False)
    skin('Black',[(1.16,1.340),(2.62,1.340),(2.62,1.425),(1.16,1.425)],lambda u,v,d:P(u,v,d-.008),.02,e=.003,back_=False)
    box('Nickel',(fx(0,1.38)+.014,1.89,1.383),(.022,1.42,.026),0); box('Black',(fx(0,1.38)+.022,1.135,1.383),(.036,.13,.060),.008)
    box('Black',(fx(0,1.38)+.012,.03-.13,1.383),(.030,.17,.036),.008)
# ---- bonnet, screen, roof
bonnet([(-2.602,1.108,1),(-2.568,1.170,1),(-2.40,1.225,.9),(-2.10,1.315,.5),(-1.86,1.385,.18),(-1.650,1.448,.1)],((0,0),(.50,.004),(.78,.014),(.92,.034),(.985,.052),(1.014,.066),(1.016,.100)))
d_=V((0,SL,1.0)); sl=d_.normalized(); nr=V((0,-sl.z,sl.y)); base=V((0,*WB)); Lw=d_.length*1.00
S_=lambda u,v,d: base+V((u,.07*(u/.87)**2,0))+sl*v-nr*d
xs=lambda v: fx(0,WB[1]+v*sl.z)-.005
RZ=[(-1.032,2.385,1,.30),(-1.012,2.455,1,.5),(-.915,2.545,.9,.85),(-.70,2.622,.5,1),(-.35,2.665,0,1),(.20,2.682,0,1),(1.9,2.682,0,1),(2.85,2.672,0,1),(3.03,2.655,0,.92),(3.080,2.615,0,.735)]
RC=((0,0),(.45,.006),(.72,.022),(.86,.050),(.95,.098),(1.0,.158),(1.012,.215))
vt=lambda x:(2.392-.34*lerp(RC,x/.885)-WB[1])/sl.z; ve=vt(.885); US_=(-.72,-.36,0,.36,.72)
half=[(0,0),(.72,-.020),(xs(-.074),-.074),(xs(Lw*.6),Lw*.6),(xs(ve),ve)]+[(x,vt(x)) for x in(.84,.76,.64,.40,0)]     # lower corners dive under the bonnet, the top ends inside the roof shell
skin('Brand',half+[(-x,v) for x,v in half[-2:0:-1]],S_,.04,[wh:=rnd_([(-.855,.06),(.855,.06),(.795,Lw-.125),(-.795,Lw-.125)],.07)],us=US_); pane(wh,S_,seal=.02,us=US_)
for x0,x1 in((-.10,.42),(-.66,-.16)): tube('Black',[S_(x0,.045,-.012),S_(x1,.17,-.016)],.010,4)
roof(RZ,RC)
rz=lambda y:lerp([r[:2] for r in RZ],y)
for x in(-.50,-.25,0,.25,.50):
    dr=lerp([(0,0),(.40,.006),(.64,.022)],abs(x)); loft('Brand',[[V((x+u,y,rz(y)-dr+w)) for u,w in((-.045,-.012),(-.030,h),(.030,h),(.045,-.012))] for y,h in((-.12,-.008),(-.02,.016),(.60,.018),(1.9,.018),(2.72,.018),(2.82,-.008))],cap=False)
# ---- nose: plain dark slot, big lamps, bumper
F=lambda u,v,d: V((u,yf(u,v)+d,v)); US=(-.80,-.62,-.40,.40,.62,.80)
skin('Brand',[(-.905,.72),(.905,.72),(.905,1.065),(.80,1.102),(.5,1.135),(-.5,1.135),(-.80,1.102),(-.905,1.065)],F,.05,us=US,vs=(.84,.95),back_=False)
skin('Black',rnd_([(-.44,.80),(.44,.80),(.50,1.035),(-.50,1.035)],.04,2),lambda u,v,d:F(u,v,d-.012),.02,us=(-.40,.40),vs=(.84,.95),e=.006,back_=False)
for z in(.880,.955): loft('Graphite',[[V((x,yf(x,z)-.012-q,z+w)) for q,w in((0,-.016),(.014,-.012),(.014,.012),(0,.016))] for x in(-.43,-.22,.22,.43)])
for s in(-1,1):
    skin('Black',rnd_([(s*.505,.805),(s*.880,.805),(s*.886,1.052),(s*.572,1.082)],.035,2),lambda u,v,d:F(u,v,d-.010),.02,us=US,vs=(.865,.95),e=.005,back_=False)
    skin('Lens',rnd_([(s*.535,.832),(s*.800,.832),(s*.800,1.036),(s*.594,1.056)],.035,2),lambda u,v,d:F(u,v,d-.020),.016,us=US,vs=(.84,.95),e=.007,back_=False)
    skin('Safety',rnd_([(s*.818,.832),(s*.866,.832),(s*.870,1.030),(s*.818,1.034)],.015,1),lambda u,v,d:F(u,v,d-.018),.014,vs=(.84,.95),e=.005,back_=False)
along('Black',[(0,-2.625),(.40,-2.60),(.62,-2.525),(.79,-2.42),(.90,-2.31),(.938,-2.215)],[(-.10,.30),(.0,.30),(.040,.36),(.052,.52),(.045,.70),(.015,.775),(-.10,.775)])
for z in(.415,.480): along('Graphite',[(0,-2.625),(.40,-2.60),(.52,-2.560)],[(.030,z-.018),(.062,z-.014),(.062,z+.014),(.030,z+.018)])
box('Nickel',(0,-2.681,.62),(.44,.014,.10),0)
# ---- cab
side_=lambda z:fx(-1.3,z)-.022                                     # cab parts end inside the door skin
box('Black',(0,-.585,.57),(2*side_(.57),1.41,.06),0); zs=(.56,.95,1.14); prism('Black',[(-side_(z),z) for z in zs]+[(side_(z),z) for z in zs[::-1]],-1.305,-1.265,'xz')
DX=[(-1,0)]+[(x,x) for x in(-.72,-.36,0,.36,.72)]+[(1,0)]; R_=[]
for k,x in DX:
    e=abs(k)==1; X=lambda z:k*side_(z) if e else x; q=X(1.4); zt=1.402-.034*smooth((abs(q)-.5)/.43); y0=WB[0]+.07*(q/.87)**2+SL*(zt-WB[1])+.022
    R_.append([V((X(z),y,z)) for y,z in((y0,1.10),(-1.27,1.10),(-1.20,1.16),(-1.20,1.31),(-1.24,1.355),(-1.34,zt),(y0,zt))])
loft('Black',R_)
box('Lens',(0,-1.202,1.255),(.20,.014,.09),0)
S=(.34,-.58,.98); T=(-.36,-.33,.98); seat(*S,.035,.42); seat(*T); st=steering((S[0],-1.075,1.335),.62,.165,(S[0],-1.24,1.22))
# ---- load space: light liner, warm floor, partition
half=lin_=[(0,2.505),(.50,2.500),(.72,2.455),(.795,2.36),(fx(0,2.1)-.060,2.10),(fx(0,1.5)-.060,1.50),(.880,FL)]
prof=[(-x,z) for x,z in half[:0:-1]]+half; PY=.150
WY=(A-.30,A+.30)                                                   # inner wheel boxes; floor, slab and lining are left out below them
low=[(-x,z) for x,z in half[:0:-1]]+half; hi_=half[:-1]+[(.880+(.862-FL)/(1.5-FL)*(half[-2][0]-.880),.862)]; hi_=[(-x,z) for x,z in hi_[:0:-1]]+hi_
for a,b,pr in((PY,WY[0]+.040,low),(WY[0]+.040,WY[1]-.040,hi_),(WY[1]-.040,YB+.004,low)): grid('Panel',[[V((x,y,z)) for x,z in pr] for y in(a,b)],lambda c:(0,c.y,1.6))
wall_=[(f*fx(0,2.655-dr),2.655-dr) for f,dr in RC[:5]]+[(fx(0,z)-.030,z) for z in(2.46,2.1,1.5,.95,.56)]; prism('Panel',[(-x,z) for x,z in wall_[:0:-1]]+wall_,PY-.035,PY,'xz')
for x0,x1,a,b in((-.662,.662,PY,YB),(.662,.88,PY,WY[0]),(.662,.88,WY[1],YB),(-.88,-.662,PY,WY[0]),(-.88,-.662,WY[1],YB)):
    box('Black',((x0+x1)/2,(a+b)/2,FL-.018),(x1-x0,b-a,.014),0); e=.02 if b==YB else 0; grid('Sand',[[V((x,y,FL)) for x in(x0,x1)] for y in(a,b+e)],lambda c:(c.x,c.y,2))
for s in(-1,1):                                                    # open boxes: lid, two slopes and the inner cheek, nothing underneath that a rising tyre could reach
    bx=[(WY[0]-.004,FL-.004),(WY[0]+.045,.878),(WY[1]-.045,.878),(WY[1]+.004,FL-.004)]
    grid('Panel',[[V((s*x,y,z)) for y,z in bx] for x in(.662,.905)],lambda c:(c.x,A+(c.y-A)*9,2)); grid('Panel',[[V((s*.662,y,z)) for y,z in(bx[0],bx[3])],[V((s*.662,y,z)) for y,z in bx[1:3]]],lambda c:(0,c.y,c.z))
for m in(False,True):
    with at(mirror=m):
        for z in(1.18,1.72): box('Nickel',(lerp([(1.18,.884),(1.72,fx(0,1.72)-.062)],z),(PY+YB)/2+.05,z),(.020,YB-PY-.30,.045),0)
box('Lens',(0,1.55,2.497),(.16,1.5,.022),0)
# ---- rear frame: straight door edge, the corner posts take up the taper
for m in(False,True):
    with at(mirror=m):
        J=.8215; ring=lambda z,zi:[V(p) for p in((fx(0,z),YB+.002,z),(fx(0,z),3.005,z),(fx(0,z)-.014,3.042,z),(fx(0,z)-.036,YR,z),(J+.0085,YR,zi),(J+.0085,3.084,zi),(J,3.084,zi),(J,2.992,zi),(.79,2.992,zi),(.79,YB+.002,zi))]
        loft('Brand',[ring(z,z) for z in(.50,.95,1.5,2.1)]+[ring(2.462,2.485)])
        box('Black',(.873,3.062,1.24),(.080,.022,.62),.006); box('Stop',(.873,3.070,1.40),(.058,.020,.24),.004); box('Safety',(.873,3.070,1.20),(.058,.020,.10),0); box('Lens',(.873,3.070,1.06),(.058,.020,.12),0)
        for z in(.98,1.58,2.18): box('Black',(.8303,3.0755,z),(.0085,.027,.12),0)      # fixed half of the hinge, its pin turns beside it
        for a,b in((.605,.918),(1.042,1.518),(1.642,2.118),(2.242,2.440)): box('Black',(.8165,3.0675,(a+b)/2),(.012,.025,b-a),0)      # rubber lip, closes the gap beside the open door
hd=[(f*fx(0,2.6-dr),2.600-dr*.78) for f,dr in RC[:5]]+[(.8235,2.50),(.8235,2.445)]; prism('Brand',[(-x,z) for x,z in hd[:0:-1]]+hd,YB+.004,YR,'xz'); box('Stop',(0,3.066,2.515),(.40,.014,.035),0)
box('Black',(0,2.966,2.434),(1.580,.040,.022),0)
box('Black',(0,2.966,.685),(1.582,.040,.235),0); box('Nickel',(0,2.968,FL-.002),(1.568,.048,.012),0)
RB=[(.945,2.240),(.945,2.94),(.925,3.045),(.80,3.075)]; along('Black',RB+[(-x,y) for x,y in RB[::-1]],[(-.10,.33),(.0,.33),(.035,.37),(.035,.572),(.024,.585),(-.10,.585)],False)      # one piece round both corners, flat ledge under the posts
box('Graphite',(0,3.040,.590),(1.20,.085,.014),0)
# underside
box('Black',(0,.10,.44),(.88,5.0,.20),0)
for y in(-A,A): cyl('Black',(-.70 if y>0 else -.46,y,R),(.70 if y>0 else .46,y,R),.045,6)
# ---- rear doors, closed; hinge on the outer edge
D=lambda u,v,d: V((u,YR-d,v))
for s,g in((1,'VanDoorL'),(-1,'VanDoorR')):
    group(g); a,b=s*.004,s*.808
    skin('Brand',[(a,ZD0),(b,ZD0),(b,ZD1),(a,ZD1)],D,.040,e=.008)
    skin('Brand',rnd_([(s*.09,1.50),(s*.725,1.50),(s*.725,2.30),(s*.09,2.30)],.06,2),lambda u,v,d:D(u,v,d-.012),.012,e=.012,back_=False)
    skin('Brand',rnd_([(s*.09,.90),(s*.725,.90),(s*.725,1.38),(s*.09,1.38)],.06,2),lambda u,v,d:D(u,v,d-.012),.012,e=.012,back_=False)
    skin('Panel',[(s*.030,.845),(s*.770,.845),(s*.770,2.40),(s*.030,2.40)],lambda u,v,d:V((u,3.010+d,v)),.012,e=.006,back_=False)
    skin('Black',[(s*.022,ZD0+.055),(s*.780,ZD0+.055),(s*.780,.80),(s*.022,.80)],lambda u,v,d:D(u,v,d-.014),.018,e=.010,back_=False)
    for z in(.98,1.58,2.18): cyl('Black',(s*HX,HY,z-.06),(s*HX,HY,z+.06),.006,6); box('Black',(s*.776,YR+.0035,z),(.066,.011,.12),0)
    box('Black',(s*.0053,3.0575,(ZD0+ZD1)/2),(.0100,.004,ZD1-ZD0-.004),0)      # rubber lip, closes the centre gap
    if s>0: box('Black',(.055,YR+.016,1.44),(.040,.034,.22),.008)
    else: box('Nickel',(-.41,YR+.018,1.14),(.42,.014,.11),0)
# ---- data
Z=FL+.002; ry=[2.735-.435*i for i in(3,2,1,0)]; slots=[]; pairs=[]
for a in(0,2):
    for x in(-.44,0,.44): pairs.append(dict(point=r4((x,(ry[a]+ry[a+1])/2,Z)),yaw=90,slots=[len(slots)+1,len(slots)+2])); slots+=[[x,ry[a],Z],[x,ry[a+1],Z]]
q=lambda lo,hi:[round((a+b)/2,3) for a,b in zip(lo,hi)]+[round(b-a,3) for a,b in zip(lo,hi)]
sp=lambda p,t:dict(point=r4(p),forward=[0,-1,0],note=t)
hinge=lambda s,n:dict(parts=[f'{n}_{h}' for h in('3855FA','F8FAFC','1D2126')+(('B1BFC5',) if s<0 else ())],hinge=dict(point=[s*HX,HY,round((ZD0+ZD1)/2,4)],axis=[0,0,1]),closed=0,open=-110*s,note='Grad um +Z in Blender-Achsen, rechte Hand')
deliver('Van',dict(radius=R,width=W,track=TX,axle=A,axles=[-A,A],
  wheels={n:dict(center=r4(c),axis=[1,0,0],radius=R,width=W) for n,c in hub.items()},recolor=['Van_3855FA','VanDoorL_3855FA','VanDoorR_3855FA'],
  seat=sp(S,'Fahrer, Oberkante Sitz unter der Hüfte'),mate=sp(T,'Beifahrer'),steering=st,door=[1.55,-.62,0],rear=[0,3.75,0],
  doors=dict(L=hinge(1,'VanDoorL'),R=hinge(-1,'VanDoorR')),cargo=dict(min=[-.79,PY,FL],max=[.79,2.99,2.42]),slots=[dict(point=r4(p),yaw=90) for p in slots],pairs=pairs,
  hulls=[q((-.66,-2.62,.28),(.66,3.08,.81)),q((-.90,-2.60,.80),(.90,-1.32,1.40)),q((-.95,-1.32,.50),(.95,.15,2.62)),q((.86,.15,.80),(.95,3.05,2.52)),q((-.95,.15,.80),(-.86,3.05,2.52)),q((-.95,.15,2.52),(.95,3.05,2.68))]))
for k,n in sorted(tally.items(),key=lambda t:-t[1])[:22]: print('  ',k,n)

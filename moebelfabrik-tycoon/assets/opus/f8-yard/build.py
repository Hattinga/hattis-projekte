"""F8 yard: roads, marks, fence, lamps, plants, footpath of the market, building sites, props. bash run.sh build.py
Writes F8_Yard.glb (everything at its place in the yard), F8_Props.glb (single props around their own origin), Yard.blend, manifest.json."""
import sys,random
from pathlib import Path
sys.dont_write_bytecode=True; sys.path.insert(0,str(Path(__file__).resolve().parent))
from lib import *
from net import *
import lib
from mathutils.geometry import delaunay_2d_cdt
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.preferences.filepaths.save_version=0
ASPH,AREA,PATCH,IRON,PAVE,KERB,JOINT='505961','5A636B','464E57','383F47','CBCCC5','E9E6DA','AEB1AB'
WHI,AMB,STE,CON,PAN,BLU,RED,GLA='F4F1E4','F3B62F','263745','B4B8B2','EBECE4','185ACE','D43A2F','7FA6B8'
WOO,WOD,SOI,H1,H2='BE8452','9A6238','7A5B3E','4B7A42','6A9A45'
ORA,NAV,SIL,DARK,CRE='D8622B','3B6E94','C9D2D6','22262B','F5F1E6'
R=random.Random(8); solids={}
def solid(g,x,y,w,d,h,bottom=0,yaw=0): solids.setdefault(g,[]).append([round(v,3) for v in(x,y,w,d,h,bottom,yaw)])
# ================= Yard: one conforming net over the whole place, so no hair cracks between the surfaces
vs=[];es=[]
def loop(q,close=True):
    n=len(vs); vs.extend(Vector(p) for p in q); m=len(q); es.extend((n+i,n+(i+1)%m) for i in range(m if close else m-1))
box=lambda a,b,c,d:[(a,c),(b,c),(b,d),(a,d)]
loop(box(HOF['x0'],HOF['x1'],HOF['y0'],HOF['y1'])); loop(ring(*OUTER)); loop(ring(*OUTER,e=KW))
for e in(0,KW):
    for x in(TOR['x0']-e,TOR['x1']+e): loop([(x,HOF['y0']),(x,ASP['y0']-(KW if e else 0))],False)
for n in ISL: loop(ring(*isle(n))); loop(ring(*isle(n),e=-KW))
for a,b,c,d in PADS.values(): loop(box(a,b,c,d))
for f in N['flaechen']: loop(box(f['x0'],f['x1'],f['y0'],f['y1']))
V2,_,F2,_,_,_=delaunay_2d_cdt(vs,es,[],0,1e-5)
LOOK=dict(asphalt=(Z['asphalt'],ASPH),area=(Z['asphalt'],AREA),kerb=(Z['kerb'],KERB),pave=(Z['pave'],PAVE),hall=(Z['hall'],PAVE),store=(Z['store'],PAVE))
edge={}
out=defaultdict(lambda:([],[]))
for f in F2:
    p=[V2[i] for i in f]; ar=(p[1]-p[0]).cross(p[2]-p[0])
    if abs(ar)<1e-7: continue
    if ar<0: f=f[::-1]
    c=sum(p,Vector((0,0)))/3; k=region(c.x,c.y); z,col=LOOK[k]
    out[col][1].append([(*V2[i],z) for i in f])
    for i in range(3): edge[f[i],f[(i+1)%3]]=(z,col)
for (a,b),(z,col) in edge.items():
    o=edge.get((b,a)); low=o[0] if o else -.25
    if low<z-1e-6: p,q=V2[a],V2[b]; out[col][1].append([(*q,z),(*p,z),(*p,low),(*q,low)])
for col,(_,fs) in out.items():
    ix={}; vv=[]; ff=[]
    for f in fs:
        t=[]
        for p in f:
            k=tuple(round(c,5) for c in p)
            if k not in ix: ix[k]=len(vv); vv.append(k)
            t.append(ix[k])
        ff.append(tuple(t))
    add('Yard',col,vv,ff,False)
# ================= Lines
taken=[]                                                                            # boxes on the ground that are used: x0,x1,y0,y1
def quad(g,c,pts,z,mark=True):
    flat(g,c,[pts],z)
    if mark: x=[p[0] for p in pts]; y=[p[1] for p in pts]; taken.append((min(x),max(x),min(y),max(y)))
def rect(g,c,x0,x1,y0,y1,z,mark=True): quad(g,c,box(*sorted((x0,x1)),*sorted((y0,y1))),z,mark)
def stripe(g,c,p,q,w,z,mark=True):
    L=hypot(q[0]-p[0],q[1]-p[1]); a,b=-(q[1]-p[1])/L*w/2,(q[0]-p[0])/L*w/2; quad(g,c,[(p[0]-a,p[1]-b),(q[0]-a,q[1]-b),(q[0]+a,q[1]+b),(p[0]+a,p[1]+b)],z,mark)
ZL=Z['line']; M=N['markierung']
for x,y,d in N['mittelstriche']: a=M['mittelstrich'][0]/2; w=M['mittelstrich'][2]; stripe('Lines',WHI,*(((x,y-a),(x,y+a)) if d=='N' else ((x-a,y),(x+a,y))),w,ZL)
TURN=dict(N=0,W=pi/2,S=pi,O=-pi/2)
def arrow(x,y,d,c=WHI,z=ZL):
    t=TURN[d]; q=lambda a,b:(x+a*cos(t)-b*sin(t),y+a*sin(t)+b*cos(t))
    quad('Lines',c,[q(-.13,-1.2),q(.13,-1.2),q(.13,.3),q(-.13,.3)],z); quad('Lines',c,[q(-.48,.3),q(.48,.3),q(0,1.25)],z)
for a in N['pfeile']: arrow(*a)
for h in N['haltelinien']:
    b=h['breite']/2
    if h.get('achse')=='x': rect('Lines',WHI,h['x']-.2,h['x']+.2,h['y']-b,h['y']+b,ZL)
    else: rect('Lines',WHI,h['x']-b,h['x']+b,h['y']-.2,h['y']+.2,ZL)
for z in N['zebra']:
    L=z['y1']-z['y0']-.5; n=round((L+.5)/1.0); s=(L-.5)/(n-1)
    for i in range(n): y=z['y0']+.25+i*s; rect('Lines',WHI,z['x']-z['breite']/2,z['x']+z['breite']/2,y,y+.5,ZL)
nocross=[(z['x']-z['breite']/2-.25,z['x']+z['breite']/2+.25,z['y0']-.1,z['y1']+.1) for z in N['zebra']]+[(14,34,-29.5,-27.9)]+[(h['x']-.35,h['x']+.35,h['y']-h['breite']/2-.1,h['y']+h['breite']/2+.1) if h.get('achse')=='x' else (h['x']-h['breite']/2-.1,h['x']+h['breite']/2+.1,h['y']-.35,h['y']+.35) for h in N['haltelinien']]   # edge lines stop here
def edgeline(q,close=True):
    """A closed line of two-triangle pieces. Pieces inside a gap are left out, long ones are cut there."""
    w=M['randlinie']/2; m=len(q); P2=[Vector(p) for p in q]; off=[]
    for i in range(m):
        d0=(P2[i]-P2[i-1]).normalized(); d1=(P2[(i+1)%m]-P2[i]).normalized(); t=(d0+d1).normalized(); n=Vector((-t.y,t.x)); off.append(n*(w/max(.3,n.dot(Vector((-d1.y,d1.x))))))
    for i in range(m):
        a,b=P2[i],P2[(i+1)%m]; na,nb=off[i],off[(i+1)%m]; cut=[0,1]
        for g in nocross:
            for k,(lo,hi) in enumerate((g[:2],g[2:])):
                for v in(lo,hi):
                    if abs(b[k]-a[k])>1e-6:
                        t=(v-a[k])/(b[k]-a[k])
                        if 0<t<1: cut.append(t)
        cut.sort()
        keep=[]
        for s,e in zip(cut,cut[1:]):
            c=a.lerp(b,(s+e)/2)
            if any(g[0]<c.x<g[1] and g[2]<c.y<g[3] for g in nocross): continue
            if keep and keep[-1][1]==s: keep[-1][1]=e
            else: keep.append([s,e])
        for s,e in keep:
            if (b-a).length*(e-s)<.02: continue
            p0,p1=a.lerp(b,s),a.lerp(b,e); n0,n1=na.lerp(nb,s),na.lerp(nb,e); flat('Lines',WHI,[[tuple(p0-n0),tuple(p1-n1),tuple(p1+n1),tuple(p0+n0)]],ZL)
EO=.42
for n in ISL:
    if n!='Pfoertner': edgeline(ring(*isle(n),e=EO))
nocross.append((ISL['Pfoertner']['x0']-.6,TOR['x1']+.3,-53.3,-50)); edgeline(ring(*OUTER,e=-EO))
# parking strip in the east, the fleet, the quad, staff and customers
for a,b in((23.4,37.4),(-31,-21.4)):
    for y in(a,b): rect('Lines',WHI,45,47.3,y-.06,y+.06,ZL)
    rect('Lines',WHI,44.94,45.06,a+.06,b-.06,ZL)
for x in(-30.65,-26.15,-21.65): rect('Lines',WHI,x-.06,x+.06,-39.6,-32.6,ZL)
L2=Z['line2']
for y in(-13.13,-11.47): rect('Lines',WHI,-20.9,-17.7,y-.05,y+.05,L2)
rect('Lines',WHI,-20.95,-20.85,-13.08,-11.52,L2)
for i in range(6): rect('Lines',WHI,-38.9,-34.2,-44.6+2.7*i-.05,-44.5+2.7*i+.0,L2)
for x in(-13.95,-11.25,-8.55,-3.35,-.7,1.95): rect('Lines',WHI,x-.05,x+.05,-44.85,-40.6,L2)
# the docks bring their own marks (Dock1, Dock2)
# ================= Yard: patches, joints of the asphalt, manholes, gullies, joints of the slabs
free=lambda a,b,c,d,m=.12: not any(a-m<t[1] and b+m>t[0] and c-m<t[3] and d+m>t[2] for t in taken)
def onroad(a,b,c,d,e=.55): return all(road(a+(b-a)*i/8,c+(d-c)*j/4,e) for i in range(9) for j in range(5))
for a,b,c,d in((-46.9,-43.95,-21.5,-19.6),(-43.4,-40.6,-9,-6.9),(-43.4,-41.6,20.8,24.6),(-30,-26.2,16.4,18),(-14,-11.2,19.2,20.1),(.4,2.6,-1.5,.6),(-2.9,-.4,24.5,27.6),(8,11.2,-49,-46.8),(-19,-15.6,-52.6,-50.4),
    (5.9,8.7,52.8,54.9),(-33,-30.6,49.6,51.9),(28.2,31.4,18.5,20.8),(41,43.8,11,14),(40.5,43.5,-14.5,-11.8),(32,35.4,-43.6,-41),(12.5,15.2,-42.4,-40.6),(-28.6,-26,-43.6,-41.8),(37,39.5,49.8,51.8),(29.4,31.2,-8.6,-6.4),(-34,-32.4,-17.6,-15.4)):
    if free(a,b,c,d,.08) and onroad(a,b,c,d,.5): rect('Yard',PATCH,a,b,c,d,Z['patch'])
    else: print('patch left out',a,c,free(a,b,c,d,.08),onroad(a,b,c,d,.5))
def seam(x0,x1,y0,y1):
    if free(x0,x1,y0,y1,.03) and onroad(x0,x1,y0,y1,.5): rect('Yard',PATCH,x0,x1,y0,y1,Z['patch'])
    else: print('seam left out',x0,y0)
for y in(-37,-14.6,8,31.6,46.5): seam(-47.2,-40.2,y-.04,y+.04)
for y in(-7,11,30.6,42.4): seam(-2.7,2.8,y-.04,y+.04)
for x in(-18,-6.4,10,33.2): seam(x-.04,x+.04,-52.6,-46)
for x in(-22.2,-6.7,12.9,32.4): seam(x-.04,x+.04,49.35,55.4)
for x in(-18.4,-2.9): seam(x-.04,x+.04,16.3,25)
for x in(17.6,29.3): seam(x-.04,x+.04,18.4,25)
for y in(-19.5,6.5,41): seam(40.3,44.7,y-.04,y+.04)
seam(20,28,-54.96,-54.88)
seam(10.7,39.6,-39.2,-39.12); seam(25.55,25.63,-45.2,-39.3)
def manhole(x,y):
    if not(free(x-.4,x+.4,y-.4,y+.4) and onroad(x-.4,x+.4,y-.4,y+.4,.5)): print('manhole left out',x,y); return
    flat('Yard',IRON,[[(x+.36*cos((i+.5)*tau/8),y+.36*sin((i+.5)*tau/8)) for i in range(8)]],Z['patch']); taken.append((x-.36,x+.36,y-.36,y+.36))
for p in((-44.7,-34),(-42.5,16.6),(-44.8,43),(-1.2,-15.6),(1.1,18.8),(-1.1,45.6),(-30,-48),(1.5,-50.6),(30,-49.6),(-8,53.4),(26.5,53.4),(42.4,27),(41.7,-22),(33,-38.2),(-15,-22),(20.6,-7.9),(12,19.3),(-20.6,-42)): manhole(*p)
for x,y in((-40.02,-3),(-40.02,34),(-2.9,-2),(3.0,35),(-24,-53.0),(8,-53.0),(38,-53.0),(-20,55.9),(20,55.9),(40.1,38),(40.1,0),(-26,15.83),(-15,25.47),(28,17.93),(22,25.47),(23,-5.53),(30,-12.87),(47.6,10),(47.6,-10),(-47.6,-20),(-47.6,25)):
    w,d=(.22,.55) if any(abs(x-v)<.01 for v in(-40.02,-2.9,3.0,40.1,47.6,-47.6)) else (.55,.22)
    a,b,c,d_=x-w/2,x+w/2,y-d/2,y+d/2
    if onroad(a,b,c,d_,0) and free(a,b,c,d_,.02): rect('Yard',IRON,a,b,c,d_,Z['patch'])
    else: print('gully left out',x,y)
def inside(x,y,e=.12): return region(x,y)=='pave' and all(region(x+a,y+b)=='pave' for a,b in((e,0),(-e,0),(0,e),(0,-e)))
PATH=(-7.7,-4.3,-44.95,-36.02)
def joint(p,q,w=.05):
    n=max(2,int(hypot(q[0]-p[0],q[1]-p[1])/.1)); at=lambda i:(p[0]+(q[0]-p[0])*i/n,p[1]+(q[1]-p[1])*i/n); s=None
    ok=lambda x,y: inside(x,y) and not(PATH[0]-.1<x<PATH[1]+.1 and y<PATH[3])
    for i in range(n+2):
        o=i<=n and ok(*at(i))
        if o and s is None: s=i
        if not o and s is not None:
            if i-1-s>6: stripe('Yard',JOINT,at(s),at(i-1),w,Z['joint'],False)
            s=None
for n in ISL:
    if n=='Pfoertner': continue
    a,b,c,d,_=isle(n)
    for i in range(1,int((b-a)/3)): x=a+(b-a)*i/int((b-a)/3); joint((x,c),(x,d))
    for i in range(1,int((d-c)/3)): y=c+(d-c)*i/int((d-c)/3); joint((a,y),(b,y))
# ================= Fence, gate, gatehouse
def run(p0,p1,n):
    (x0,y0),(x1,y1)=p0,p1; Ln=hypot(x1-x0,y1-y0); ux,uy=(x1-x0)/Ln,(y1-y0)/Ln
    with frame(lambda u,w,z:(x0+ux*u-uy*w,y0+uy*u+ux*w,z)):
        ext('Fence',CON,[(-.09,-.05),(.09,-.05),(.09,.17),(.05,.21),(-.05,.21),(-.09,.17)],-.09,Ln+.09,'x')
        for z in(.36,1.56): bx('Fence',STE,0,Ln,-.022,.022,z-.03,z+.03)
        w=(Ln-.14)/n
        for i in range(n+1): u=.07+w*i; bx('Fence',STE,u-.05,u+.05,-.05,.05,.1,1.82)
        for i in range(n):
            for k in(1,2,3): rod('Fence',STE,(.07+w*(i+k/4),0,.18),(.07+w*(i+k/4),0,1.55),.026,3)
    solid('Fence',(x0+x1)/2,(y0+y1)/2,max(.12,abs(x1-x0)),max(.12,abs(y1-y0)),1.82)
G0,G1=TOR['x0']-.85,TOR['x1']+.85
run((-FX,FY1),(FX,FY1),34); run((-FX,FY0),(-FX,FY1),38); run((FX,FY0),(FX,FY1),38); run((-FX,FY0),(G0,FY0),24); run((G1,FY0),(FX,FY0),7)
gy=FY0+.24
for x in(TOR['x0']-.48,TOR['x1']+.48):
    fr('Fence',STE,x-.45,x+.45,gy-.62,gy+.62,-.05,.36,.04,'z1'); cb('Fence',PAN,x-.39,x+.39,gy-.56,gy+.56,.34,2.36,.04,'z')
    cb('Fence',BLU,x-.42,x+.42,gy-.59,gy+.59,2.34,2.72,.04,'z'); fr('Fence',STE,x-.45,x+.45,gy-.625,gy+.625,2.7,2.92,.1,'z1')
    fr('Fence','FCF6DA',x-.26,x+.26,gy-.595,gy-.55,1.95,2.13,.02,'y0'); solid('Fence',x,gy,.9,1.25,2.96)
def chair(g,c,x,z,s,y0,y1):
    q=lambda a,b,e,f: ext(g,c,[(x+a*s,z+e*s),(x+b*s,z+e*s),(x+b*s,z+f*s),(x+a*s,z+f*s)],y0,y1,'y')
    q(-.44,.44,.47,.62); q(.29,.45,.62,1.4); q(-.40,-.26,0,.47); q(.29,.43,0,.47)
W0,W1=11.5,18.1; wy=gy-.08                                                       # wall with the chair, as before
fr('Fence',STE,W0,W1,wy-.26,wy+.26,0,.5,.05,'z1'); bx('Fence',STE,W0+.15,W1-.15,wy-.16,wy+.16,.45,2.9); fr('Fence',PAN,W0+.3,W1-.3,wy-.28,wy-.15,.68,2.76,.03,'y0')
fr('Fence',BLU,W0+.34,W0+2.24,wy-.31,wy-.27,.72,2.72,.02,'y0'); chair('Fence',PAN,W0+1.28,1.02,1.02,wy-.35,wy-.30); fr('Fence',STE,W0,W1,wy-.28,wy+.28,2.88,2.96,.03,'z1'); solid('Fence',(W0+W1)/2,wy,6.6,.56,2.96)
# sliding gate, open: it rests behind the fence
a,b,y=TOR['x1']+1.2,TOR['x1']+9.3,FY0+.42
for z in(.2,1.0,1.75): bx('Fence',STE,a,b,y-.045,y+.045,z-.06,z+.06)
for i in range(2): x=(a+.05,b-.05)[i]; bx('Fence',STE,x-.05,x+.05,y-.045,y+.045,.08,1.86)
for i in range(1,16): x=a+(b-a)*i/16; rod('Fence',STE,(x,y,.2),(x,y,1.75),.035,3)
bx('Fence',AMB,a+3.2,a+4.9,y-.07,y+.07,1.2,1.55); solid('Fence',(a+b)/2,y,b-a,.14,1.86)
# gatehouse
X0,X1,Y0,Y1=13.95,17.25,-53.32,-51.42; hx,hy=(X0+X1)/2,(Y0+Y1)/2
fr('Fence',STE,X0-.06,X1+.06,Y0-.04,Y1+.06,0,.2,.03,'z1'); cb('Fence',PAN,X0,X1,Y0,Y1,.19,1.05,.04,'z'); bx('Fence',GLA,X0+.06,X1-.06,Y0+.06,Y1-.06,1.04,2.22)
for x in(X0,hx-.06,X1-.12): 
    for yy in(Y0,Y1-.12): bx('Fence',PAN,x,x+.12,yy,yy+.12,1.04,2.22)
fr('Fence',PAN,X0,X1,Y0,Y1,2.2,2.42,.02,'z1'); cb('Fence',BLU,X0-.2,X1+.24,Y0-.02,Y1+.3,2.42,2.66,.05,'z'); fr('Fence',STE,X0-.1,X1+.14,Y0+.08,Y1+.2,2.65,2.74,.03,'z1')
bx('Fence',STE,X0+.35,X0+1.15,Y1-.02,Y1+.05,.2,2.1); bx('Fence',GLA,X0+.47,X0+1.03,Y1+.04,Y1+.062,1.15,1.95); bx('Fence','FCF6DA',X1-1.2,X1-.4,Y1+.08,Y1+.24,2.395,2.43)
bx('Fence',STE,X1-.02,X1+.22,hy-.6,hy+.6,1.0,1.06); solid('Fence',hx+.02,hy+.1,3.75,2.2,2.74)
# barrier, open
x,y=19.3,-53.45
fr('Fence',STE,x-.24,x+.24,y-.2,y+.2,0,.12,.03,'z1'); cb('Fence',AMB,x-.17,x+.17,y-.15,y+.15,.12,1.1,.03,'z'); fr('Fence',STE,x-.19,x+.19,y-.17,y+.17,1.1,1.17,.03,'z1')
t=.10; ax=lambda s,w:(x+.02+s*sin(t)*-1+w*cos(t),.95+s*cos(t)+w*sin(t))
for i in range(9): s0,s1=.0+i*.62,.0+(i+1)*.62; ext('Fence',RED if i%2==0 else PAN,[ax(s0,-.055),ax(s0,.055),ax(s1,.055),ax(s1,-.055)],y-.24,y-.17,'y')
cb('Fence',STE,x-.16,x+.16,y-.27,y-.15,.78,1.02,.03,'y'); solid('Fence',x,y-.03,.46,.42,1.2)
# ================= Lamps
LAMPS=[(s*48.55,-46.2+18.9*i) for s in(-1,1) for i in range(6)]
for x,y in LAMPS:
    s=1 if x>0 else -1; lathe('Posts',STE,x,y,[(.24,0),(.21,.32)],6,.5); lathe('Posts',STE,x,y,[(.115,.3),(.065,7.1)],6,.5)
    for (a,z),(b,w) in(((0,7.0),(.3,7.5)),((.3,7.5),(1.1,7.7))): rod('Posts',STE,(x-s*a,y,z),(x-s*b,y,w),.055,4)
    ext('Posts',STE,[(x-s*.9,7.62),(x-s*2.1,7.64),(x-s*2.1,7.70),(x-s*1.5,7.80),(x-s*.9,7.78)],y-.19,y+.19,'y')
    bx('Posts','FCF6DA',*sorted((x-s*1.15,x-s*2.0)),y-.14,y+.14,7.59,7.64); solid('Posts',x,y,.3,.3,7.8)
# ================= Plants
def bed(x0,x1,y0,y1): fr('Plants',SOI,x0,x1,y0,y1,0,.15,.05,'z1')
def hedge(x0,x1,y0,y1,h):
    """Clipped hedge along its longer side, slightly uneven top."""
    along=y1-y0>x1-x0; lo,hi=(y0,y1) if along else (x0,x1); a,b=(x0,x1) if along else (y0,y1); m=(a+b)/2; w=(b-a)/2; n=max(1,round((hi-lo)/4.5)); rr=[]
    for i in range(n+1):
        v=lo+(hi-lo)*i/n; e=.08 if i in(0,n) else 0; q=h-e+R.uniform(-.06,.05); k=w-e-R.uniform(0,.04); r=[(m-k,.1),(m-k,q-.16),(m-k*.6,q),(m+k*.6,q),(m+k,q-.16),(m+k,.1)]
        rr.append([(u,v,z) if along else (v,u,z) for u,z in r])
    loft('Plants',H1,rr)
def bush(x,y,r,c=H2): lathe('Plants',c,x,y,[(r*.75,.1),(r,.15+r*.4),(r*.8,.15+r*.9),(r*.3,.15+r*1.25)],6,R.random())
def tree(x,y,h,r):
    rod('Plants',SOI,(x,y,0),(x,y,h*.55),.13,5,.09)
    for k,(dx,dy,z,q) in enumerate(((0,0,h*.62,1),(r*.45,-r*.3,h*.5,.62),(-r*.4,r*.35,h*.78,.66))):
        q*=r; lathe('Plants',(H2,H1,H2)[k],x+dx,y+dy,[(q*.55,z-q*.7),(q,z-q*.05),(q*.8,z+q*.55),(q*.25,z+q*.9)],7,R.random())
    solid('Plants',x,y,.3,.3,h*.5)
ys=[-46.2+18.9*i for i in range(6)]
for s in(-1,1):
    for a,b in zip(ys,ys[1:]):
        lo,hi=a+.75,b-.75; X=sorted((s*48.2,s*49.4)); bed(*X,lo,hi); H=sorted((s*48.4,s*49.25)); mid=(lo+hi)/2
        for p,q in((lo+.3,mid-1.0),(mid+1.0,hi-.3)): hedge(*H,p,q,1.2); solid('Plants',s*48.82,(p+q)/2,.85,q-p,1.2)
        for dy in(-.45,.5): bush(s*48.8+R.uniform(-.1,.1),mid+dy,R.uniform(.34,.42))
for a,b in((-41.5,-24),(-23,-6.6),(38.2,41.5)): bed(a,b,-54.38,-53.58); hedge(a+.2,b-.2,-54.28,-53.68,.95); solid('Plants',(a+b)/2,-53.98,b-a-.4,.6,.95)
for x,y in((-48.0,-53.0),(48.0,-53.0),(-48.0,55.0),(48.0,55.0)):
    s,t=(1 if x>0 else -1),(1 if y>0 else -1); lathe('Plants',SOI,x,y,[(1.15,0),(1.1,.15)],10); tree(x,y,4.6,1.35); bush(x-s*.55,y+t*.45,.38); bush(x+s*.55,y-t*.5,.42)
# ================= KPath: from the customers' cars over the island to the door of the market. No crossing of a road.
x0,x1,y0,y1=PATH; SUB,SA='7E888C','CDBF9F'; zp=Z['path']
nx,ny=3,8
for a,b in((x0,x0+.12),(x1-.12,x1)): bx('KPath',SUB,a,b,y0,y1,.03,zp+.008)
bx('KPath',SUB,x0+.12,x1-.12,y0,y1,.03,zp-.007)
for i in range(nx):
    for j in range(ny):
        w,d=(x1-x0-.24)/nx,(y1-y0)/ny; a,c=x0+.12+w*i,y0+d*j; flat('KPath',SA,[box(a+.03,a+w-.03,c+.03,c+d-.03)],zp)
for y in(-43.3,-40.9,-38.5):
    flat('KPath','3855FA',[[(-6+u,y+v) for u,v in q] for q in([(0,.32),(-.34,0),(-.34,-.24),(0,.08)],[(0,.32),(0,.08),(.34,-.24),(.34,0)])],zp+.009)
for x in(-8.35,-3.65):
    cb('KPath',STE,x-.42,x+.42,-37.35,-36.75,.03,.56,.04,'z')
    for dx,h,r in((-.17,.60,.24),(.16,.74,.26)): lathe('KPath',H2,x+dx,-37.05,[(r*.75,.5),(r,.56+h*.35),(r*.8,.56+h*.7),(r*.25,.56+h)],7)
    solid('KPath',x,-37.05,.84,.6,1.2)
x,y=-8.2,-39.6; fr('KPath',STE,x-.36,x+.36,y-.18,y+.18,.03,.2,.03,'z1'); cb('KPath','3855FA',x-.3,x+.3,y-.07,y+.07,.18,1.9,.03,'z'); fr('KPath',STE,x-.33,x+.33,y-.1,y+.1,1.89,1.97,.02,'z1')  # marker: chair and arrow
for s in(-1,1): q=sorted((y+s*.065,y+s*.09)); chair('KPath',PAN,x,1.2,.36,*q); ext('KPath',PAN,[(x-.12,.5),(x+.12,.5),(x+.12,.75),(x+.24,.75),(x,1.0),(x-.24,.75),(x-.12,.75)],*q,'y')
solid('KPath',x,y,.72,.36,1.97)
# ================= Props, drawn around their own origin
def car(g,c):
    """Small parked car, front to -y, 3.9 m."""
    lo=[(-1.93,.34),(-1.95,.62),(-1.8,.76),(-.95,.90),(1.55,.95),(1.88,.86),(1.93,.6),(1.9,.34)]
    loft(g,c,[[(x,y*(1-.02*e),.34+(z-.34)*(1-.07*e)) for y,z in lo] for x,e in((-.87,1),(-.80,0),(.80,0),(.87,1))])
    cab=[(-.98,.88),(-.30,1.38),(1.08,1.40),(1.66,.92)]
    loft(g,DARK,[[(s*(.76-(z-.88)*.30),y,z) for y,z in cab] for s in(-1,1)])
    loft(g,c,[[(sx*(.625-k),y,z) for sx,y in((-1,-.36+k),(1,-.36+k),(1,1.14-k),(-1,1.14-k))] for z,k in((1.375,0),(1.45,.07))])
    for s in(-1,1):
        for q0,q1 in(((-1.02,.88),(-.36,1.385)),((1.70,.92),(1.12,1.39))):
            a=lambda z:s*(.775-(z-.88)*.30); loft(g,c,[[(a(z)-s*.05,y-.05,z),(a(z)+s*.012,y-.05,z),(a(z)+s*.012,y+.05,z),(a(z)-s*.05,y+.05,z)] for y,z in(q0,q1)])
    for sx in(-1,1):
        for y in(-1.22,1.2): rod(g,DARK,(sx*.66,y,.32),(sx*.895,y,.32),.32,8); flat_side(g,CRE,sx*.905,y,.32,.17,sx)
        bx(g,CRE,*sorted((sx*.42,sx*.74)),-1.955,-1.85,.60,.74); bx(g,DARK,*sorted((sx*.52,sx*.76)),1.85,1.94,.62,.78)
    bx(g,DARK,-.76,.76,-1.965,-1.88,.36,.50); bx(g,DARK,-.76,.76,1.85,1.945,.36,.50)
def flat_side(g,c,x,y,z,r,s):
    p=[(x,y+r*cos(i*tau/6),z+r*sin(i*tau/6)) for i in range(6)]; add(g,c,p,[tuple(range(6)) if s>0 else tuple(range(5,-1,-1))],False)
def silo(g):
    for i in range(4): a=(i+.5)*tau/4; x,y=.78*cos(a),.78*sin(a); bx(g,STE,x-.07,x+.07,y-.07,y+.07,0,3.2)
    lathe(g,SIL,0,0,[(.22,1.35),(.98,2.75),(.98,7.0),(.30,7.75)],14); lathe(g,'3855FA',0,0,[(1.0,5.6),(1.0,6.25)],14); lathe(g,STE,0,0,[(1.0,2.7),(1.0,2.9)],14); lathe(g,STE,0,0,[(.18,.9),(.24,1.4)],8); lathe(g,STE,0,0,[(.32,7.72),(.26,7.92)],8)
    for s in(-.2,.2): bx(g,STE,s-.025,s+.025,-1.1,-1.05,.3,7.1)
    for i in range(12): bx(g,STE,-.18,.18,-1.09,-1.06,.6+i*.55,.64+i*.55)
def filt(g):
    for x in(-.8,.8):
        for y in(-1.5,1.5): bx(g,STE,x-.07,x+.07,y-.07,y+.07,0,1.6)
    for y in(-.85,.85): loft(g,SIL,[[(u*a,y+v*b,z) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))] for a,b,z in((.2,.2,.75),(.9,.8,1.65))]); bx(g,STE,-.32,.32,y-.32,y+.32,.35,.8)
    fr(g,SIL,-.95,.95,-1.7,1.7,1.6,3.7,.06,'z1')
    for y in(-1.15,-.38,.38,1.15): 
        for s in(-1,1): fr(g,STE,*sorted((s*.94,s*.985)),y-.05,y+.05,1.75,3.55,.015,'x1' if s>0 else 'x0')
    rod(g,NAV,(0,0,3.68),(0,0,4.7),.30,8); rod(g,NAV,(0,0,4.55),(0,2.5,4.55),.28,8); rod(g,NAV,(0,2.35,4.7),(0,2.35,.5),.28,8); bx(g,STE,-.5,.5,1.9,2.75,0,.75)
def container(g,c,z=0,doors=True):
    L,W,H=2.95,1.15,2.45; bx(g,c,-W+.05,W-.05,-L+.05,L-.05,z+.1,z+H-.05)
    for s in(-1,1):
        for y0,y1 in((-L,-L+.16),(L-.16,L)): bx(g,c,*sorted((s*(W-.16),s*W)),y0,y1,z,z+H)
        for a,b in((0,.18),(H-.14,H)): bx(g,c,*sorted((s*(W-.12),s*W)),-L+.16,L-.16,z+a,z+b)
        for i in range(6): y=-2.35+i*.94; ext(g,c,[(s*(W-.06),y-.17),(s*(W-.01),y-.08),(s*(W-.01),y+.08),(s*(W-.06),y+.17)],z+.18,z+H-.14,'z')
        bx(g,c,-W+.16,W-.16,*sorted((s*(L-.12),s*L)),z,z+.18); bx(g,c,-W+.16,W-.16,*sorted((s*(L-.12),s*L)),z+H-.14,z+H)
    if doors:
        for x in(-.62,-.28,.28,.62): bx(g,STE,x-.025,x+.025,-L-.01,-L+.06,z+.2,z+H-.16)
def flag(g,c,k=0):
    lathe(g,CON,0,0,[(.3,0),(.26,.22)],6); rod(g,SIL,(0,0,.2),(0,0,7.4),.055,6,.035); lathe(g,SIL,0,0,[(.07,7.38),(.03,7.5)],6)
    loft(g,c,[[(x,y-.012,7.2+d),(x,y+.012,7.2+d),(x,y+.012,6.15+d),(x,y-.012,6.15+d)] for x,y,d in((.05,0,0),(.6,.12,-.04),(1.15,-.06,-.02),(1.7,.08,-.10))])
def wood(g,n=3):
    """Stacks of boards on beams, 3.2 m long."""
    for y in(-1.1,1.1): bx(g,WOD,-.55,.55,y-.06,y+.06,0,.12)
    z=.12
    for i in range(n):
        e=R.uniform(-.05,.05); fr(g,WOO,-.52+e,.52+e,-1.6+e,1.6+e,z,z+.32,.02,'z1'); z+=.32
        if i<n-1:
            for y in(-1.1,1.1): bx(g,WOD,-.44,.44,y-.04,y+.04,z-.01,z+.08)
            z+=.07
    return z
def heap(g,c,r,h): lathe(g,c,0,0,[(r,0),(r*.72,h*.5),(r*.25,h*.93),(.05,h)],9,.3)
def office(g):
    """Site hut, 6 x 2.5 m, door to -y."""
    for x in(-2.6,2.6): bx(g,CON,x-.2,x+.2,-1.05,1.05,0,.22)
    fr(g,PAN,-3,3,-1.22,1.22,.2,2.65,.05,'z1'); bx(g,ORA,-3.03,3.03,-1.25,1.25,.23,.42); bx(g,ORA,-3.03,3.03,-1.25,1.25,2.36,2.62); fr(g,STE,-3.1,3.1,-1.32,1.32,2.62,2.76,.04,'z1')
    bx(g,STE,-.45,.45,-1.27,-1.2,.42,2.3); bx(g,CON,-.6,.6,-1.85,-1.26,0,.2)
    for x in(-1.85,1.85): bx(g,ORA,x-.72,x+.72,-1.27,-1.2,.98,2.06); bx(g,STE,x-.64,x+.64,-1.285,-1.2,1.06,1.98)
def fencebit(g,L=3.0):
    for x in(-L/2+.1,L/2-.1): bx(g,CON,x-.14,x+.14,-.3,.3,0,.14); bx(g,STE,x-.03,x+.03,-.03,.03,.1,1.9)
    for z in(.35,1.1,1.8): bx(g,STE,-L/2+.1,L/2-.1,-.02,.02,z-.025,z+.025)
def barrier(g):
    for x in(-.9,.9): bx(g,STE,x-.04,x+.04,-.25,.25,0,.07); bx(g,STE,x-.03,x+.03,-.03,.03,.05,1.0)
    for i in range(5): a=-1+.4*i; bx(g,ORA if i%2==0 else PAN,a,a+.4,-.05,-.03,.62,.95); 
    for i in range(5): a=-1+.4*i; bx(g,ORA if i%2==0 else PAN,a,a+.4,.03,.05,.62,.95)
def put(f,x,y,deg=0,z=0):
    c,s=cos(radians(deg)),sin(radians(deg)); return frame(lambda a,b,h:(x+a*c-b*s,y+a*s+b*c,z+h)) 
from math import radians
PLACES=[]
def place(g,prop,box_,x,y,deg,f,*a):
    """box_: width x, depth y, height (and centre offset) of the collision."""
    with put(None,x,y,deg,Z['pave'] if g.startswith('Extras_') and g!='Extras_Flags' else 0): f(g,*a)
    w,d,h=box_[:3]; ox,oy=box_[3:5] if len(box_)>3 else (0,0); c,s=cos(radians(deg)),sin(radians(deg)); solid(g.split('_')[0] if not g.startswith('Site_') else g,x+ox*c-oy*s,y+ox*s+oy*c,w,d,h,0,deg); PLACES.append(dict(group=g,prop=prop,x=x,y=y,yaw=deg))
# ================= Extras
for (x,y,d),c in zip(STAFF,('E3A92C','B7C0C4','B5483A','E3A92C','B7C0C4')): place('Extras_Staff','Car',(1.8,3.95,1.45),x,y,d,car,c)
for (x,y,d),c in zip(GUEST,('4F8C86','B7C0C4','B5483A','4F8C86')): place('Extras_Guest','Car',(1.8,3.95,1.45),x,y,d,car,c)
place('Extras_Works','Silo',(1.9,1.9,7.9),-15.68,-28,0,silo); place('Extras_Works','Filter',(1.95,3.5,4.0),-15.6,-32.5,0,filt)
def two(g): container(g,ORA); container(g,NAV,2.46)
place('Extras_Works','Container',(2.3,5.9,5.0),-15.72,-38.4,0,two)
for x,c in((-5.2,'3855FA'),(-3.2,AMB),(-1.2,WHI)): place('Extras_Flags','Flag',(.3,.3,7.4),x,-54.0,0,flag,c)
# ================= Building sites: on the empty place of each building, gone when it is bought
def site(k,items):
    g='Site_'+k; a,b,c,d=PADS[k]
    for f,box_,name,x,y,deg,*r in items: place(g,name,box_,x,y,deg,f,*r)
WD,HP,CO,OF,FB,BA=(1.1,3.25,1.25),(2.2,2.2,.9),(2.3,5.9,2.5),(6.2,2.7,2.76),(3,.3,1.9),(2.05,.5,1.0)
def grav(g,r=1.7,h=1.1): heap(g,'A9A392',r,h)
def pipes(g):
    for x,z in((-.62,.31),(0,.31),(.62,.31),(-.31,.84),(.31,.84)): rod(g,CON,(x,-1.5,z),(x,1.5,z),.31,8); rod(g,STE,(x,-1.51,z),(x,-1.5,z),.24,8); rod(g,STE,(x,1.5,z),(x,1.51,z),.24,8)
    for s in(-1,1): bx(g,WOD,*sorted((s*.95,s*1.1)),-1,1,0,.14)
PI,EA=(1.9,3.05,1.2),(3.6,3.6,1.5)
def earth(g,r=2.4,h=1.5): heap(g,'94754F',r,h)
site('H2',[(earth,EA,'Earth',9,43.5,0),(pipes,PI,'Pipes',30.5,34.5,20),(fencebit,FB,'Panel',33.6,36.2,90),(fencebit,FB,'Panel',33.6,39.4,90),(wood,WD,'Wood',9,33,0,3),(wood,WD,'Wood',10.6,33.2,3,2),(container,CO,'Container',30,41,90,NAV),(grav,HP,'Heap',22,42,0),(wood,WD,'Wood',16,43,90,3),(barrier,BA,'Barrier',12,29.2,0),(barrier,BA,'Barrier',28,29.2,0),(fencebit,FB,'Panel',33.6,33,90)])
site('H3',[(earth,EA,'Earth',-34,43.6,0),(pipes,PI,'Pipes',-12.5,34.5,-15),(fencebit,FB,'Panel',-36.6,37.8,90),(fencebit,FB,'Panel',-10,38,90),(wood,WD,'Wood',-34,33,0,3),(wood,WD,'Wood',-32.4,32.8,-4,3),(container,CO,'Container',-13,42,90,ORA),(grav,HP,'Heap',-24,41,0),(wood,WD,'Wood',-19,32.5,90,2),(barrier,BA,'Barrier',-31,29.2,0),(barrier,BA,'Barrier',-15,29.2,0),(fencebit,FB,'Panel',-36.6,41,90)])
site('H4',[(earth,EA,'Earth',12,12.5,0),(pipes,PI,'Pipes',22,3,75),(fencebit,FB,'Panel',8,8.8,90),(fencebit,FB,'Panel',33.6,4,90),(wood,WD,'Wood',10,3,0,3),(wood,WD,'Wood',11.6,3.2,4,3),(container,CO,'Container',31,11.5,90,ORA),(grav,HP,'Heap',22.5,10.5,0),(wood,WD,'Wood',28.5,3,90,2),(barrier,BA,'Barrier',12,-1.8,0),(barrier,BA,'Barrier',28,-1.8,0),(fencebit,FB,'Panel',8,12,90)])
site('Z',[(pipes,PI,'Pipes',28,-22.6,80),(wood,WD,'Wood',24.7,-16,90,3),(container,CO,'Container',32,-18.2,90,NAV),(wood,WD,'Wood',14,-19,0,3),(wood,WD,'Wood',15.6,-19.2,-3,2),(grav,HP,'Heap',22.5,-21,0),(barrier,BA,'Barrier',17.5,-25.6,0),(barrier,BA,'Barrier',30.5,-25.6,0)])
site('K',[(office,OF,'Office',-7,-32.6,0),(wood,WD,'Wood',-.8,-31,0,2),(grav,(1.6,1.6,.8),'Heap',-11.8,-27,0,1.2,.8),(barrier,BA,'Barrier',-9.5,-35,0),(barrier,BA,'Barrier',-1.5,-35,0)])
# ================= Writing
MATERIAL={('Yard',ASPH):'Asphalt',('Yard',AREA):'Asphalt',('Yard',PATCH):'Asphalt',('Yard',PAVE):'Concrete',('Yard',KERB):'Concrete',('Yard',JOINT):'Concrete',('KPath',SUB):'Concrete',('KPath',SA):'Concrete'}
def write(asset):
    """Objects, GLB, read back. Returns the entries of the manifest."""
    gs={s[0] for s in solidsof}; cull({g:[g] for g in gs})                          # hidden faces go
    col=bpy.data.collections.new(asset); bpy.context.scene.collection.children.link(col); rep={}
    for k,(v,fs) in sorted(groups.items()):
        used=sorted({i for f in fs for i in f}); m={i:j for j,i in enumerate(used)}; v=[V(v[i]) for i in used]; fs=[tuple(m[i] for i in f) for f in fs]
        lo=V([min(p[i] for p in v) for i in range(3)]); hi=V([max(p[i] for p in v) for i in range(3)]); mid=(lo+hi)/2
        me=bpy.data.meshes.new(k); me.from_pydata([p-mid for p in v],[],fs); me.update(); assert not me.validate(),k
        h=k.split('_')[-1]; me.materials.append(material(h)); o=bpy.data.objects.new(k,me); o.location=mid; col.objects.link(o); me.calc_loop_triangles(); n=len(me.loop_triangles); assert n<=10000,(k,n)
        rep[k]=dict(center=[round(c,5) for c in mid],size=[round(c,5) for c in hi-lo],color=[round(c*255) for c in rgb(h)],transparency=0,material='Neon' if h==LAMP else MATERIAL.get((k.split('_')[0],h),'SmoothPlastic'),triangles=n)
    groups.clear(); bpy.context.view_layer.update(); path=here/(asset+'.glb'); bpy.ops.object.select_all(action='DESELECT')
    for o in col.objects: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',export_animations=False,use_selection=True); f=path.read_bytes(); G=json.loads(f[20:20+struct.unpack_from('<I',f,12)[0]]); assert len(G['nodes'])==len(rep)
    return rep,hashlib.sha256(f).hexdigest()
pass
rep,sha=write('F8_Yard')
order=['Yard','Lines','Fence','Posts','Plants','KPath','Site_H2','Site_H3','Site_H4','Site_Z','Site_K','Extras']; gof=lambda k:next(g for g in order if k.startswith(g+'_'))
man=dict(asset='F8_Yard',sha256=sha,frame='yard',unit='metres in the yard, x east, y north, z=0 is the height of the yard (old origin)',solidsFormat='x,y,width,depth,height,bottom,yaw in degrees, as solids in wm02-game.server.luau',groups={})
for g in order: ob={k:v for k,v in rep.items() if gof(k)==g}; man['groups'][g]=dict(meshes=len(ob),triangles=sum(v['triangles'] for v in ob.values()),objects=ob,solids=solids.get(g,[]))
for s in('Staff','Guest','Works','Flags'): man['groups']['Extras'].setdefault('parts',{})[s]=dict(prefix='Extras_'+s+'_',places=[{k:v for k,v in p.items() if k!='group'} for p in PLACES if p['group']=='Extras_'+s])
for n,f,a in(('Car',car,('B5483A',)),('Silo',silo,()),('Filter',filt,()),('Container',container,(ORA,)),('Flag',flag,('3855FA',)),('Wood',wood,(3,)),('Office',office,()),('Heap',grav,()),('Barrier',barrier,()),('Panel',fencebit,())): f('Prop'+n,*a)
rp,sp=write('F8_Props'); man['props']=dict(asset='F8_Props',sha256=sp,frame='local, ground at z=0',objects=rp)
(here/'manifest.json').write_text(json.dumps(man,indent=1)); bpy.ops.wm.save_as_mainfile(filepath=str(here/'Yard.blend'))
for g,v in man['groups'].items(): print('#',g,v['meshes'],v['triangles'])
for n in sorted({k.split('_')[0] for k in rp}): print('# prop',n,sum(v['triangles'] for k,v in rp.items() if k.startswith(n+'_')))

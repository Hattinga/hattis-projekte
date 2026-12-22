"""OP_Plot + OP_PlotBase. blender -b --factory-startup -t 2 --python-exit-code 1 -P build.py"""
import bpy, sys, re, json, random
from math import sin, cos, tau, hypot, atan2, pi
from pathlib import Path
from mathutils import Vector as V, noise
here=Path(__file__).resolve().parent; sys.path.insert(0,str(here)); sys.dont_write_bytecode=True
from lib import *
import lib
OUT=Path.home()/'RobloxUploads'; P=here.parents[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
PAN,STE,ZIN,BLU,AMB,WOO,WOD='EBECE4','263745','819298','185ACE','F3B62F','BE8452','9A6238'
WHI='F4F1E4'; RED='D43A2F'
# ---------- Game tables: collision and button positions come from the real script ----------
src=(P/'tools/studio/wm02-game.server.luau').read_text(encoding='utf8')
eco=(P/'tools/studio/wm02-economy.luau').read_text(encoding='utf8')
def lua(t): return eval(re.sub(r'(\w+)=',r"'\1':",t).replace('{','[').replace('}',']').replace("['",'{\'',1)[:-1]+'}')
def table(text,name):
    t=text[text.index(name+'={')+len(name)+1:]; d=0
    for i,ch in enumerate(t):
        d+=(ch=='{')-(ch=='}')
        if d==0: return t[:i+1]
def rows(text,name):
    body=table(text,name)[1:-1]; out={}; i=0
    for m in re.finditer(r'(\w+)=\{',body):
        if m.start()<i: continue
        d=0
        for j in range(m.end()-1,len(body)):
            d+=(body[j]=='{')-(body[j]=='}')
            if d==0: break
        i=j; out[m[1]]=json.loads(re.sub(r'(?<![\d])\.(\d)',r'0.\1',body[m.end()-1:j+1].replace('{','[').replace('}',']')).replace('-.','-0.'))
    return out
markers=rows(src,'local markers'); solids=rows(src,'local solids'); needs=rows(eco,'local needs')
for x in(-46.55,46.55):
    for y in range(-34,35,17): solids['Posts'].append([x,y,.23,.23,7.6])
for i in range(6): solids['Yard'].append([-36.5+i*3,-40.54,1.82,.21,.16])
assert len(markers)==22 and len(needs)==21,(len(markers),len(needs))
# ---------- Shared pieces ----------
def thin(g,c,x0,x1,y0,y1,z0,z1,b,face):
    "Panel whose sides slope over the whole depth: 12 triangles."
    ys=(y0,y1) if face=='y1' else (y1,y0)
    loft(g,c,[[(x0+e,y,z0+e),(x1-e,y,z0+e),(x1-e,y,z1-e),(x0+e,y,z1-e)] for y,e in zip(ys,(0,b))])
def chair(g,c,x,z,s,y0,y1):
    "Side view of a chair, front faces -y."
    q=lambda a,b,e,f: ext(g,c,[(x+a*s,z+e*s),(x+b*s,z+e*s),(x+b*s,z+f*s),(x+a*s,z+f*s)],y0,y1,'y')
    ext(g,c,[(x-.44*s,z+.47*s),(x+.40*s,z+.47*s),(x+.44*s,z+.62*s),(x-.44*s,z+.62*s)],y0,y1,'y')
    ext(g,c,[(x+.29*s,z+.62*s),(x+.42*s,z+.62*s),(x+.50*s,z+1.4*s),(x+.36*s,z+1.4*s)],y0,y1,'y')
    ext(g,c,[(x-.40*s,z),(x-.28*s,z),(x-.26*s,z+.47*s),(x-.40*s,z+.47*s)],y0,y1,'y')
    ext(g,c,[(x+.33*s,z),(x+.45*s,z),(x+.40*s,z+.47*s),(x+.26*s,z+.47*s)],y0,y1,'y')
def pane(g,c,u0,u1,w0,w1,z0,z1,b=.03): thin(g,c,u0,u1,min(w0,w1),max(w0,w1),z0,z1,b,'y1' if w1>0 else 'y0')
def wall(g,cols,lo,hi,brace,ends):
    """Clerestory wall in local axes: u along the wall, w outward (y), core at w=0."""
    bx(g,ZIN,lo+.01,hi-.01,-.08,.08,.36,3.12); bx(g,ZIN,lo+.01,hi-.01,-.08,.08,5.02,5.96)
    ext(g,STE,[(-.155,0),(.165,0),(.165,.34),(.13,.42),(-.13,.42),(-.155,.38)],lo,hi,'x')
    for i,u in enumerate(cols):
        if i in ends: cb(g,STE,u-.17,u+.17,-.21,.21,0,5.985,.03,'z')
        else:
            bx(g,STE,u-.13,u+.13,.13,.2,0,5.975); bx(g,STE,u-.04,u+.04,-.16,.13,0,5.975); bx(g,STE,u-.13,u+.13,-.22,-.16,0,5.94)
            fr(g,STE,u-.19,u+.19,-.29,-.0,.02,.075,.02,'z1')
    for i,(a,b) in enumerate(zip(cols,cols[1:])):
        a+=.17 if i in ends else .13; b-=.17 if i+1 in ends else .13
        for z0,z1 in((.45,1.31),(1.35,2.21),(2.25,3.07)): pane(g,PAN,a+.02,b-.02,.07,.13,z0,z1)
        pane(g,PAN,a+.02,b-.02,.07,.13,5.44,5.92); pane(g,PAN if g=='Back' else BLU,a+.02,b-.02,.07,.15,5.07,5.40)
        m=(a+b)/2
        pane(g,PAN,a+.02,b-.02,-.07,-.12,.45,3.07)
        pane(g,PAN,a+.02,b-.02,-.07,-.12,5.07,5.92)
        # opening: sill with drip nose, head, reveal and post
        ext(g,STE,[(-.17,3.08),(.17,3.08),(.25,3.12),(.25,3.17),(-.17,3.24)],a,b,'x')
        bx(g,STE,a,b,-.16,.18,4.94,5.03); bx(g,STE,m-.05,m+.05,-.1,.13,3.2,4.95)
        for s in(a,b-.07): bx(g,STE,s,s+.07,-.13,.16,3.2,4.95)
        if i in brace:
            for z0,z1 in((.5,5.7),(5.7,.5)): rod(g,STE,(a-.03,-.17,z0),(b+.03,-.17,z1),.028,4)
def wallglass(g,cols,ends):
    for i,(a,b) in enumerate(zip(cols,cols[1:])):
        a+=.24 if i in ends else .20; b-=.24 if i+1 in ends else .20; m=(a+b)/2
        for q in((a,b,3.215,3.29),(a,b,4.87,4.945)): bx(g,PAN,q[0],q[1],-.045,.05,q[2],q[3])
        for l,r in((a,m-.05),(m+.05,b)):
            bx(g,GLASS,l+.05,r-.05,-.012,.012,3.29,4.89)
            for q in(l,r-.06): bx(g,PAN,q,q+.06,-.04,.045,3.28,4.88)
        # fixed sun blades
        for s in(a+.35,b-.35): ext(g,PAN,[(.12,4.70),(.62,4.93),(.62,4.99),(.12,4.99)],s-.025,s+.025,'x')
        for k in range(2): ext(g,PAN,[(.2+.22*k,4.955),(.37+.22*k,5.015),(.37+.22*k,5.05),(.2+.22*k,4.99)],a+.12,b-.12,'x')
# ---------- Base ----------
def grid(x0,x1,y0,y1,nx,ny,g,z,tones,gap,joint,hole=None,pick=None):
    xs=[x0+(x1-x0)*i/nx for i in range(nx+1)] if isinstance(nx,int) else nx
    ys=[y0+(y1-y0)*i/ny for i in range(ny+1)] if isinstance(ny,int) else ny
    T={c:[] for c in tones}; J=[]; h=gap/2; skip=lambda a,b,c,d: hole and hole((a+b)/2,(c+d)/2)
    for a,b in zip(xs,xs[1:]):
        for c,d in zip(ys,ys[1:]):
            if not skip(a,b,c,d): T[pick(a,c) if pick else tones[0]].append([(a+h,c+h),(b-h,c+h),(b-h,d-h),(a+h,d-h)])
    def runs(us,vs,sw):
        for i,u in enumerate(us):
            L=[]
            for c,d in zip(vs,vs[1:]):
                f=lambda a,b: skip(c,d,a,b) if sw else skip(a,b,c,d)
                lo=u-h if i>0 and not f(us[i-1],u) else u; hi=u+h if i<len(us)-1 and not f(u,us[i+1]) else u
                if hi-lo<1e-6: continue
                if L and L[-1][3]==c and L[-1][:2]==[lo,hi]: L[-1][3]=d
                else: L.append([lo,hi,c,d])
            for lo,hi,c,d in L: yield lo,hi,c,d
    V_=list(runs(xs,ys,False)); J+=[[(a,c),(b,c),(b,d),(a,d)] for a,b,c,d in V_]
    for i,u in enumerate(ys):
        for a,b in zip(xs,xs[1:]):
            lo=u-h if i>0 and not skip(a,b,ys[i-1],u) else u; hi=u+h if i<len(ys)-1 and not skip(a,b,u,ys[i+1]) else u
            if hi-lo>1e-6: J.append([(a+h,lo),(b-h,lo),(b-h,hi),(a+h,hi)])
    for c,p in T.items():
        if p: flat(g,c,p,z)
    flat(g,joint,J,z)
FLO='B9C0C2'; JOI='7E888C'; SUB=JOI
grid(-38.7,-7.3,-10.7,14.7,7,6,'Base',.025,[FLO],.05,JOI)
fr('Base',SUB,-39,-7,-11,-10.7,-.025,.025,.012,'z1')
fr('Base',SUB,-39,-7,14.7,15,-.025,.025,.012,'z1')
for a,b in((-39,-38.7),(-7.3,-7)): bx('Base',SUB,a,b,-10.7,14.7,-.025,.025)
def kerb(a,b,c,d): fr('Base',SUB,a,b,c,d,.02,.15,.02,'z1')
kerb(-38.99,-38.77,-10.98,14.98); kerb(-7.23,-7.01,-10.98,14.98); kerb(-38.75,-7.25,14.76,14.98)
kerb(-38.75,-14.6,-10.98,-10.76); kerb(-9.4,-7.25,-10.98,-10.76)
SX=[-10.84+4.28*i for i in range(7)]; BX=[-38.64+3.91*i for i in range(9)]
def plate(x,y):
    fr('Base',STE,x-.21,x+.21,y-.21,y+.21,.02,.17,.012,'z1')
    for i in(-1,1):
        for j in(i,): rod('Base',STE,(x+.13*i,y+.13*j,.16),(x+.13*i,y+.13*j,.27),.018,4)
for y in SX[1:-1]: plate(-38.88,y); plate(-7.12,y)
for x in BX[1:-1]: plate(x,14.87)
L=.035
def line(g,c,x0,x1,y0,y1,z=L): bx(g,c,x0,x1,y0,y1,z-.012,z)
# walkway around the machine field, amber safety line, hatched door zone
for x in(-34.2,-9.0): line('Base',AMB,x-.05,x+.05,-5.0,12.4)
line('Base',AMB,-34.15,-9.05,12.3,12.4); line('Base',AMB,-34.15,-15.35,-5.0,-4.9)
for x in(-15.4,-8.95): line('Base',WHI,x-.05,x+.05,-10.2,-5.15)
for i in range(6):
    x=-15.2+i*1.05; ext('Base',AMB,[(x,-10.15),(x+.4,-10.15),(x+.95,-9.35),(x+.55,-9.35)],.023,L,'z')
for x in(-15.95,-33.3):
    for i in range(3): ext('Base',WHI,[(x-.22,-3.9+i*.62),(x,-3.62+i*.62),(x+.22,-3.9+i*.62),(x+.22,-3.72+i*.62),(x,-3.44+i*.62),(x-.22,-3.72+i*.62)],.023,L,'z')
for x in(-29,-23,-17):
    for y in(.2,8.2):
        for s in(-1,1):
            for t in(-1,1):
                ext('Base',WHI,[(x+s*a,y+t*b) for a,b in((2.2,2.5),(1.5,2.5),(1.5,2.42),(2.12,2.42),(2.12,1.8),(2.2,1.8))],.023,L,'z')
# ---------- Left / Right / Back ----------
def side():
    with frame(lambda u,w,z:(-38.88-w,u,z)):
        wall('Left',SX,-11,15,(0,5),(0,6)); wallglass('LeftGlass',SX,(0,6))
    for y in(-10.36,14.36):
        rod('Left',ZIN,(-39.2,y,.2),(-39.2,y,5.45),.078,8); fr('Left',ZIN,-39.55,-39.06,y-.2,y+.2,5.45,5.84,.05,'z0')
        rod('Left',ZIN,(-39.2,y,.24),(-39.42,y,.05),.078,6)
        for z in(.75,2.65,5.1): bx('Left',STE,-39.3,-39.0,y-.11,y+.11,z-.035,z+.035)
side()
with frame(lambda x,y,z:(-46-x,y,z),lambda g:g.replace('Left','Right')): side()
with frame(lambda u,w,z:(u,14.87+w,z)):
    wall('Back',BX,-38.76,-7.24,(1,6),()); wallglass('BackGlass',BX,())
    for u in(-32.75,-13.25):  # ventilation louvres
        bx('Back',STE,u-.75,u+.75,.12,.2,1.15,2.45)
        for k in range(5): ext('Back',ZIN,[(.18,1.27+k*.23),(.27,1.22+k*.23),(.27,1.27+k*.23),(.18,1.44+k*.23)],u-.66,u+.66,'x')
# ---------- Front ----------
WX=[-30.4+4.19*i for i in range(4)]
F=lambda c,*a: bx('Front',c,*a)
def fcore(a,b,z0,z1): F(ZIN,a,b,-10.95,-10.79,z0,z1)
fcore(-38.75,-14.51,.3,1.32); fcore(-38.75,-14.51,3.6,5.96); fcore(-9.49,-7.25,.3,5.96)
edges=[-38.75]+[v for x in WX for v in(x-1.82,x+1.82)]+[-14.51]
for a,b in zip(edges[::2],edges[1::2]): fcore(a,b,1.32,3.6)
for a,b in((-38.76,-14.5),(-9.5,-7.24)): ext('Front',STE,[(-11.05,0),(-10.7,0),(-10.7,.38),(-10.74,.42),(-11.0,.42),(-11.05,.34)],a,b,'x')
def fp(a,b,z0,z1,o=1,i=1):
    if o: thin('Front',PAN,a,b,-11.0,-10.94,z0,z1,.03,'y0')
    if i: thin('Front',PAN,a,b,-10.8,-10.75,z0,z1,.03,'y1')
for a,b in((-38.72,-35.5),(-35.46,-32.26),(-9.46,-8.4),(-8.36,-7.28)):
    for z0,z1 in((.45,1.66),(1.7,2.9),(2.94,4.12),(4.16,5.34),(5.38,5.92)): fp(a,b,z0,z1,1,0)
    fp(a,b,.45,5.42,0,1)
for a,b in zip([-32.22]+[x+1.84+.27 for x in WX[:3]]+[-15.96],[x+1.84+.23 for x in WX[:3]]+[-15.99,-14.54]):
    if b<-15: fp(a,b,.45,1.22)
    for z0,z1 in((3.76,4.76),(4.8,5.92)): fp(a,b,z0,z1,1,0)
    fp(a,b,3.76,5.42,0,1)
for a,b in zip(edges[2::2],edges[3::2]): fp(a+.06,b-.06,1.26,3.72)
fp(-15.96,-14.54,.45,1.22)
for x in WX:                      # deep steel reveal, sloping sill, centre post
    for s in(-1,1): cb('Front',STE,*sorted((x+s*1.92,x+s*1.78)),-11.24,-10.7,1.24,3.72,.02,'z'); 
    F(STE,x-1.8,x+1.8,-11.24,-10.7,3.58,3.72); F(STE,x-1.8,x+1.8,-11.1,-10.7,1.26,1.36)
    ext('Front',ZIN,[(-11.36,1.2),(-11.06,1.24),(-11.06,1.38),(-11.36,1.27)],x-1.98,x+1.98,'x'); F(STE,x-.05,x+.05,-11.0,-10.8,1.3,3.6)
# blue fascia, blank name board on brackets with lamps
for a,b in((-39.1,-15.12),(-8.88,-6.9)): ext('Front',BLU,[(-10.98,5.08),(-11.16,5.08),(-11.24,5.16),(-11.24,5.74),(-11.16,5.82),(-10.98,5.82)],a,b,'x')
fr('Front',STE,-29.1,-19.7,-11.38,-11.2,4.5,5.86,.03,'y0'); fr('Front',PAN,-28.98,-19.82,-11.44,-11.37,4.62,5.74,.03,'y0')
for x in(-27.6,-24.4,-21.2):
    rod('Front',STE,(x,-11.3,5.84),(x,-11.95,6.12),.03,5); rod('Front',STE,(x,-12.02,6.16),(x,-11.86,5.96),.05,8,.15); rod('Front',LAMP,(x,-11.862,5.963),(x,-11.846,5.943),.11,8)
# portal: piers, tower, canopy
for s in(-1,1):
    x=-12+s*2.52; o=-12+s*2.98
    cb('Front',BLU,*sorted((x,o)),-11.76,-10.69,.7,4.7,.03,'z')
    fr('Front',STE,*sorted((-12+s*2.5,-12+s*3.03)),-11.82,-10.64,0,.92,.03,'z1')
    fr('Front',LAMP,*sorted((-12+s*2.7,-12+s*2.8)),-11.785,-11.75,1.3,4.3,.01,'y0')
cb('Front',STE,-15.12,-8.88,-11.7,-10.66,4.66,7.04,.03,'z')
for a,b in((-15.06,-14.0),(-13.96,-10.04),(-10.0,-8.94)): fr('Front',BLU,a,b,-11.8,-11.69,4.9,7.0,.03,'y0'); fr('Front',BLU,a,b,-10.67,-10.6,6.75,7.0,.02,'y1')
for x,f in((-15.12,'x0'),(-8.88,'x1')): fr('Front',BLU,x-.05,x+.05,-11.62,-10.74,5.86,7.0,.02,f)
fr('Front',ZIN,-15.24,-8.76,-11.9,-10.52,7.0,7.12,.03,'z1')
chair('Front',PAN,-12.04,5.5,1.0,-11.87,-11.78)
ext('Front',STE,[(-11.7,4.66),(-13.42,4.70),(-13.42,4.88),(-11.7,4.98)],-15.4,-8.6,'x')
ext('Front',BLU,[(-13.41,4.66),(-13.54,4.70),(-13.54,4.93),(-13.41,4.95)],-15.44,-8.56,'x')
for x in(-14.6,-9.4): rod('Front',ZIN,(x,-13.2,4.86),(x,-11.76,6.2),.035,6); F(STE,x-.09,x+.09,-11.86,-11.78,6.1,6.32)
for x in(-13.4,-10.6): fr('Front',LAMP,x-.8,x+.8,-12.75,-12.55,4.635,4.70,.015,'z0')
# front windows: sashes, glass, striped awnings
for x in WX:
    for s in(-1,1):
        a,b=sorted((x+s*.05,x+s*1.78)); bx('FrontGlass',GLASS,a+.06,b-.06,-10.95,-10.926,1.42,3.52)
        for z in(1.36,3.51): bx('FrontGlass',PAN,a,b,-10.99,-10.88,z,z+.07)
        for q in(a,b-.07): bx('FrontGlass',PAN,q,q+.07,-10.985,-10.885,1.42,3.52)
    for k in range(6):
        a=x-1.92+.64*k; c=(BLU,PAN)[k%2]
        ext('FrontGlass',c,[(-11.0,4.02),(-11.0,3.97),(-11.98,3.50),(-11.98,3.30),(-12.02,3.30),(-12.02,3.54)],a,a+.64,'x')
# ---------- Trim: timber screen, two depths ----------
for z in(.62,2.7,4.78): bx('Trim',WOD,-38.7,-32.36,-11.08,-10.98,z-.06,z+.06)
for i in range(21):
    x=-38.56+i*.302; d=.075 if i%3==1 else 0
    ext('Trim',WOD if i%3==1 else WOO,[(x-.115,-11.07),(x-.09,-11.2-d),(x+.09,-11.2-d),(x+.115,-11.07)],.5,4.98,'z')
# ---------- Safety ----------
for x in(-14.7,-9.3):
    lathe('Safety',STE,x,-12.21,[(.145,0),(.145,.05),(.12,.08)],8); lathe('Safety',AMB,x,-12.21,[(.105,.06),(.105,1.06),(.085,1.13),(.04,1.16)],8)
    for z in(.55,.85): lathe('Safety',STE,x,-12.21,[(.112,z),(.112,z+.13)],8)
for s in(-1,1):   # corner guards at the portal
    for z in(.06,.34,.62): ext('Safety',(AMB),[(-12+s*2.51,-11.86),(-12+s*3.05,-11.86),(-12+s*3.05,-11.815),(-12+s*2.51,-11.815)],z,z+.2,'z')
    ext('Safety',STE,[(-12+s*2.52,-11.85),(-12+s*3.035,-11.85),(-12+s*3.035,-11.812),(-12+s*2.52,-11.812)],.04,.86,'z')
# ---------- Gate: tracks as in the portal kit, seals, motor, control ----------
G1=G2='3C515D'
for s in(-1,1):
    x=-12+s*2.559
    bx('Gate',G1,x-.059,x+.059,-10.2225,-10.0775,0,4.36); bx('Gate',G1,x-.059,x+.059,-9.83,-4.66,4.6075,4.7525)
    for i in range(8):
        t0,t1=i*tau/32,(i+1)*tau/32
        ring_=lambda t:[(x+e,-9.83-r*cos(t),4.36+r*sin(t)) for e,r in((-.058,.2475),(.058,.2475),(.058,.3925),(-.058,.3925))]
        loft('Gate',G1,[ring_(t0),ring_(t1)])
    bx('Gate',G1,*sorted((-12+s*2.505,-12+s*2.64)),-10.72,-10.21,.02,4.69)
    for z in(.5,1.7,2.9,4.1): bx('Gate',G2,*sorted((-12+s*2.6,-12+s*2.68)),-10.6,-10.05,z-.05,z+.05)
    for y in(-6.56,): bx('Gate',G2,x-.04,x+.04,y-.05,y+.05,4.74,5.1)
    bx('Gate',G2,x-.04,x+.04,-9.75,-9.65,4.7,5.98)
    cb('Gate',G2,x-.13,x+.13,-10.62,-10.3,4.78,5.1,.03,'x')
bx('Gate',G1,-14.64,-9.36,-10.655,-10.33,4.655,4.79)
bx('Gate',G1,-14.51,-9.49,-10.65,-10.37,4.48,4.66)
rod('Gate',G2,(-14.5,-10.46,4.94),(-9.5,-10.46,4.94),.055,8)
for x in(-13.7,-10.3): rod('Gate',G1,(x-.12,-10.46,4.94),(x+.12,-10.46,4.94),.11,10)
cb('Gate',AMB,-9.42,-8.98,-10.64,-10.28,4.81,5.13,.03,'x')
fr('Gate',G1,-9.44,-9.16,-11.86,-11.755,1.12,1.58,.02,'y0'); fr('Gate',AMB,-9.36,-9.24,-11.885,-11.85,1.38,1.5,.01,'y0'); fr('Gate',G2,-9.36,-9.24,-11.885,-11.85,1.2,1.32,.01,'y0')
# one door panel, origin in its centre, as the script expects
ext('Slat','CCD4CE',[(-.034,-.277),(.034,-.277),(.034,.277),(-.034,.277),(-.034,.20),(-.018,.18),(-.018,.10),(-.034,.08),(-.034,-.08),(-.018,-.10),(-.018,-.18),(-.034,-.20)],-2.492,2.492,'x')
bx('Slat','CCD4CE',-2.487,2.487,-.0175,.0175,.256,.29)
for x in(-1.6,0,1.6): bx('Slat','CCD4CE',x-.045,x+.045,.03,.053,-.13,.13)
# ---------- Roof ----------
MEM='9AA8AE'
tiles=[]; lo=-11.36
def rt(l,r,b,t): tiles.append((l,r,b,t))
N0,N1=-15.12,-8.88
rt(-39.325,N0,-11.36,-10.7); rt(N1,-6.675,-11.36,-10.7); lo=-10.7
for y in(-4.2,5.25):
    rt(-39.325,-6.675,lo,y-3.68); lo=y+3.68; l=-39.325
    for x in(-33,-23,-13): rt(l,x-1.52,y-3.68,y+3.68); l=x+1.52
    rt(l,-6.675,y-3.68,y+3.68)
rt(-39.325,-6.675,lo,15.36)
for l,r,b,t in tiles:
    bx('Roof',MEM,l,r,b,t,5.96,6.2)
    if b<-11: continue
    il,ir,ib,it=max(l,-38.7),min(r,-7.3),max(b,-10.58),min(t,14.66)
    bx('Roof',PAN,il,ir,ib,it,5.925,5.96)
    x=-38.2
    while x<ir-.1:       # trapezoidal deck
        if x>il+.1: ext('Roof',PAN,[(x-.16,5.93),(x-.09,5.86),(x+.09,5.86),(x+.16,5.93)],ib,it,'y')
        x+=1.6
    x=-37.2
    while x<r-.2:        # membrane seams
        if x>l+.2: ext('Roof',ZIN,[(x-.06,6.19),(x-.03,6.225),(x+.03,6.225),(x+.06,6.19)],max(b,-11.2)+.01,min(t,15.2)-.01,'y')
        x+=2.8
def curb(x,y):
    for s in(-1,1):
        bx('Roof',STE,*sorted((x+s*1.5,x+s*1.7)),y-3.86,y+3.86,5.94,6.42); bx('Roof',STE,x-1.5,x+1.5,*sorted((y+s*3.66,y+s*3.86)),5.94,6.42)
for x in(-33,-23,-13):
    for y in(-4.2,5.25): curb(x,y)
def para(a,b,axis,at):
    q=[(at-.11,5.88),(at+.11,5.88),(at+.11,6.62),(at-.11,6.62)]; k=[(at-.19,6.6),(at+.19,6.6),(at+.19,6.66),(at+.1,6.71),(at-.1,6.71),(at-.19,6.66)]
    ext('Roof',STE,q,a,b,axis); ext('Roof',ZIN,k,a-(.08 if axis=='x' else 0),b+(.08 if axis=='x' else 0),axis)
para(-39.45,N0-.12,'x',-11.34); para(N1+.12,-6.55,'x',-11.34); para(-39.45,-6.55,'x',15.34)
para(-11.25,15.25,'y',-39.34); para(-11.25,15.25,'y',-6.66)
for s in(-1,1):          # gutters with outlets into the hoppers of the side walls
    X=lambda v:-23+s*(16.34+v)
    ext('Roof',ZIN,[(X(.1),5.92),(X(.13),5.84),(X(.37),5.84),(X(.42),6.02),(X(.37),6.02),(X(.33),5.89),(X(.17),5.89),(X(.15),6.02),(X(.1),6.02)],-11.4,15.4,'y')
    for y in(-11.41,15.36): ext('Roof',ZIN,[(X(.1),5.92),(X(.13),5.83),(X(.37),5.83),(X(.43),6.03),(X(.1),6.03)],y,y+.05,'y')
    for y in(-10.36,14.36): rod('Roof',ZIN,(X(.24),y,5.86),(X(.2),y,5.76),.07,6)
for y in SX[1:-1]:       # Warren trusses on the wall columns
    for z in(5.14,5.82): bx('Roof',STE,-38.68,-7.32,y-.1,y+.1,z-.08,z+.08)
    n=14; d=31.36/n
    for i in range(n):
        x=-38.68+i*d; a,b=(5.8,5.16) if i%2==0 else (5.16,5.8)
        rod('Roof',STE,(x+.04,y,a),(x+d-.04,y,b),.062,4)
bx('Roof',STE,-38.7,-7.3,-10.60,-10.42,5.5,5.92); bx('Roof',STE,-38.7,-7.3,14.45,14.6,5.5,5.92)
# ---------- Skylights: glazed ridge lanterns ----------
for x in(-33,-23,-13):
    for y in(-4.2,5.25):
        a,b,e,r=y-3.84,y+3.84,6.52,7.38
        for s in(-1,1):
            bx('Skylights',PAN,*sorted((x+s*1.47,x+s*1.74)),a-.04,b+.04,6.41,6.52); bx('Skylights',PAN,x-1.48,x+1.48,*sorted((y+s*3.63,y+s*3.88)),6.41,6.52)
            ext('Skylights',GLASS,[(x+s*1.62,e+.02),(x+s*.05,r),(x+s*.05,r+.03),(x+s*1.62,e+.05)],a+.05,b-.05,'y')
            for k in range(3):
                t=a+.03+k*(7.68-.06-.07)/2; ext('Skylights',PAN,[(x+s*1.66,e-.02),(x+s*.04,r-.04),(x+s*.04,r+.07),(x+s*1.66,e+.09)],t,t+.07,'y')
            t=y+s*3.72; ext('Skylights',GLASS,[(x-1.5,6.51),(x+1.5,6.51),(x,r-.03)],t-.012,t+.012,'y'); bx('Skylights',PAN,x-.035,x+.035,t-.035,t+.035,6.5,r)
        ext('Skylights',PAN,[(x-.16,r),(x,r-.05),(x+.16,r),(x+.16,r+.05),(x,r+.13),(x-.16,r+.05)],a-.02,b+.02,'y')
# ---------- Fans ----------
for x in(-33,-23,-13):
    fr('Fans',ZIN,x-2.1,x+2.1,11.05,12.95,6.19,6.42,.05,'z1')
    for dx in(-1.12,1.12):
        c=x+dx; lathe('Fans',STE,c,12,[(.86,6.4),(.76,6.62),(.9,7.2)],8); 
        with shift(c,12): ring('Fans',ZIN,[(.76,7.19),(.93,7.19),(.93,7.31),(.80,7.31)],8)
        for k in range(3):   # blades under the guard
            t=k*tau/3+.4; u,w=cos(t),sin(t); q=lambda r,o,z:(c+r*u-o*w,12+r*w+o*u,z)
            loft('Fans',ZIN,[[q(.12,-.1,7.2),q(.12,.1,7.24),q(.12,.1,7.255),q(.12,-.1,7.215)],[q(.72,-.17,7.2),q(.72,.17,7.27),q(.72,.17,7.285),q(.72,-.17,7.215)]])
        lathe('Fans',STE,c,12,[(.17,7.18),(.17,7.3),(.08,7.355)],6)
        for dx2,dy in((1,0),(0,1)): bc('Fans',ZIN,c,12,7.325,.05+1.62*dx2,.05+1.62*dy,.03)
for x in(-28,-18):       # exhaust stacks and a cooling unit
    lathe('Fans',ZIN,x,12.6,[(.34,6.19),(.3,6.32),(.2,6.36),(.2,7.55)],6); lathe('Fans',STE,x,12.6,[(.2,7.62),(.38,7.62),(.05,7.84)],6)
    for k in range(3): t=k*tau/3+.5; rod('Fans',STE,(x+.18*cos(t),12.6+.18*sin(t),7.5),(x+.18*cos(t),12.6+.18*sin(t),7.66),.02,3)
    fr('Fans',ZIN,x-.8,x+.8,10.9,11.8,6.3,7.15,.04,'z1'); 
    for s in(-1,1): bx('Fans',STE,x+s*.6-.08,x+s*.6+.08,10.95,11.75,6.19,6.31)
    for k in range(3): bx('Fans',STE,x-.68,x+.68,10.875,10.91,6.44+k*.16,6.52+k*.16)
# ---------- Lights ----------
for y in(-6.56,2,10.56):
    for x in(-34,-27,-20,-13):
        ext('Lights',STE,[(y-.25,4.90),(y+.25,4.90),(y+.13,5.0),(y-.13,5.0)],x-1.5,x+1.5,'x')
        for s in(-.12,.12): bx('Lights',LAMP,x-1.4,x+1.4,y+s-.05,y+s+.05,4.835,4.91)
        for e in(-1.1,1.1): rod('Lights',STE,(x+e,y,4.98),(x+e,y,5.09),.02,3)
# ---------- Fence ----------
CON='B4B8B2'
def run(p0,p1,n):
    (x0,y0),(x1,y1)=p0,p1; Ln=hypot(x1-x0,y1-y0); ux,uy=(x1-x0)/Ln,(y1-y0)/Ln
    with frame(lambda u,w,z:(x0+ux*u-uy*w,y0+uy*u+ux*w,z)):
        ext('Fence',CON,[(-.09,0),(.09,0),(.09,.16),(.05,.2),(-.05,.2),(-.09,.16)],0,Ln,'x')
        for z in(.34,1.52): bx('Fence',STE,0,Ln,-.022,.022,z-.03,z+.03)
        for i in range(n+1):
            u=.08+(Ln-.16)*i/n; loft('Fence',STE,[[(u-e,-e,z),(u+e,-e,z),(u+e,e,z),(u-e,e,z)] for e,z in((.06,.1),(.06,1.8))])
            if i<n:
                w=(Ln-.16)/n; m=4
                for k in range(1,m+1): rod('Fence',STE,(u+w*k/(m+1),0,.15),(u+w*k/(m+1),0,1.52),.0215,3)
E=(-49.6,49.6); 
run((-49.6,44.6),(49.6,44.6),22); run((-49.6,-44.6),(-49.6,44.6),20); run((49.6,-44.6),(49.6,44.6),20)
run((-49.6,-44.6),(19.85,-44.6),16); run((28.15,-44.6),(49.6,-44.6),5)
# ---------- Yard: paving, entrance pillars, sign wall, wheel stops ----------
S1,S2,SJ='CBCCC5','BBBFBB','93989A'
xs=[-45.4+3.2*i for i in range(3)]+[-39+32*i/6 for i in range(1,7)]+[-7+52.4*i/10 for i in range(1,11)]
ys=[-42+31*i/6 for i in range(7)]+[-11+26*i/5 for i in range(1,6)]+[15+27*i/5 for i in range(1,6)]
R=random.Random(4)
grid(0,0,0,0,xs,ys,'Yard',.022,[S1],.1,SJ,lambda x,y:-39<x<-7 and -11<y<15)
grid(19.1,28.9,-44.9,-42,[19.1,22.37,25.63,28.9],[-44.9,-43.45,-42],'Yard',.022,[S1],.09,SJ)
for a,b,c,d in((-45.4,19.1,-42.16,-42),(28.9,45.4,-42.16,-42),(-45.4,45.4,42,42.16)): bx('Yard',SJ,a,b,c,d,0,.1)
for s in(-1,1): bx('Yard',SJ,*sorted((s*45.4,s*45.52)),-42.16,42.16,0,.1)
for x in(19.55,28.45):
    y=-44.36; fr('Yard',STE,x-.45,x+.45,y-.62,y+.62,0,.36,.04,'z1'); cb('Yard',PAN,x-.39,x+.39,y-.56,y+.56,.34,2.36,.04,'z')
    cb('Yard',BLU,x-.42,x+.42,y-.59,y+.59,2.34,2.72,.04,'z'); fr('Yard',STE,x-.45,x+.45,y-.625,y+.625,2.7,2.92,.1,'z1')
    fr('Yard',LAMP,x-.26,x+.26,y-.595,y-.55,1.95,2.13,.02,'y0')
fr('Yard',STE,11.5,18.1,-44.7,-44.18,0,.5,.05,'z1'); bx('Yard',STE,11.65,17.95,-44.6,-44.28,.45,2.9)
fr('Yard',PAN,11.8,17.8,-44.72,-44.59,.68,2.76,.03,'y0'); fr('Yard',BLU,11.84,13.74,-44.75,-44.71,.72,2.72,.02,'y0'); chair('Yard',PAN,12.78,1.02,1.02,-44.79,-44.74)
fr('Yard',STE,11.5,18.1,-44.72,-44.16,2.88,2.96,.03,'z1')
for i in range(6):
    x=-36.5+i*3; ext('Yard',AMB,[(-40.65,0),(-40.43,0),(-40.46,.13),(-40.49,.16),(-40.59,.16),(-40.62,.13)],x-.91,x+.91,'x')
    for e in(-.07,): ext('Yard',STE,[(-40.656,.02),(-40.424,.02),(-40.454,.135),(-40.486,.167),(-40.594,.167),(-40.626,.135)],x+e,x+e+.14,'x')
# ---------- Lines ----------
Y=.034
def ln(c,x0,x1,y0,y1): bx('Lines',c,x0,x1,y0,y1,.02,Y)
for i in range(7): ln(WHI,-38.05+i*3,-37.95+i*3,-41,-35)
ln(WHI,-37.95,-20.05,-41.05,-40.93)
for x in(20.93,26.93): ln(WHI,x,x+.14,-44.8,-29)
def arrow(x,y,t):
    c,s=cos(t),sin(t); q=lambda a,b:(x+a*c-b*s,y+a*s+b*c)
    ext('Lines',AMB,[q(-.16,-1.3),q(.16,-1.3),q(.16,.2),q(-.16,.2)],.02,Y,'z'); ext('Lines',AMB,[q(-.55,.2),q(.55,.2),q(0,1.3)],.02,Y,'z')
arrow(22.5,-37,0); arrow(25.5,-37,pi)
path=[(24,-28.5),(23.2,-25),(20,-22.6),(15,-21.3),(9,-20.6),(3,-20.2),(-3,-19.8),(-8,-18.9),(-11,-17.6)]
for (a,b),(c,d) in zip(path,path[1:]):
    n=max(1,round(hypot(c-a,d-b)/3))
    for k in range(n):
        p=(a+(c-a)*(k+.2)/n,b+(d-b)*(k+.2)/n); q=(a+(c-a)*(k+.75)/n,b+(d-b)*(k+.75)/n); L2=hypot(q[0]-p[0],q[1]-p[1]); nx,ny=-(q[1]-p[1])/L2*.07,(q[0]-p[0])/L2*.07
        ext('Lines',WHI,[(p[0]+nx,p[1]+ny),(p[0]-nx,p[1]-ny),(q[0]-nx,q[1]-ny),(q[0]+nx,q[1]+ny)],.02,Y,'z')
for a,b,c,d in((-15.6,-8.4,-14.92,-14.8),(-15.6,-8.4,-12.7,-12.58),(-15.6,-15.48,-14.8,-12.7),(-8.52,-8.4,-14.8,-12.7)): ln(AMB,a,b,c,d)
for i in range(6): x=-15.2+i*1.08; ext('Lines',AMB,[(x,-14.7),(x+.32,-14.7),(x+1.2,-12.8),(x+.88,-12.8)],.02,Y,'z')
for s in(-1,1):           # quad bay
    ln(WHI,*sorted((-19+s*1.5,-19+s*1.6)),-16.9,-13.1)
ln(WHI,-20.5,-17.5,-13.2,-13.1)
for i in range(7): ln(WHI,-5.2,-2.6,-15.9+i*.9,-15.45+i*.9) if i<5 else None
# ---------- Posts ----------
for s in(-1,1):
    for j in range(5):
        y=-34+17*j; x=s*46.55
        lathe('Posts',STE,x,y,[(.24,0),(.21,.32)],6,.5)
        lathe('Posts',STE,x,y,[(.115,.3),(.115,1.3),(.065,7.1)],6,.5)
        for (a,z),(b,w) in zip([(0,7.0),(.24,7.5)],[(.24,7.5),(.78,7.68)]): rod('Posts',STE,(x-s*a,y,z),(x-s*b,y,w),.055,5)
        ext('Posts',STE,[(x-s*.6,7.6),(x-s*1.5,7.62),(x-s*1.5,7.68),(x-s*1.0,7.78),(x-s*.6,7.76)],y-.17,y+.17,'y')
        bx('Posts',LAMP,*sorted((x-s*.8,x-s*1.44)),y-.13,y+.13,7.57,7.62)
# ---------- Plants ----------
H1,H2,SOI,FL='4B7A42','6A9A45','7A5B3E','F0C34A'
R=random.Random(9)
for s in(-1,1):
    for j in range(5):
        y=-34+17*j; X=lambda v:s*v
        def bed(u,lo,hi):
            for a,b,c,d in((u,u+.15,lo,hi),(49.25,49.4,lo,hi),(u+.15,49.25,lo,lo+.15),(u+.15,49.25,hi-.15,hi)): bx('Plants',CON,*sorted((X(a),X(b))),c,d,0,.26)
            bx('Plants',SOI,*sorted((X(u+.14),X(49.26))),lo+.14,hi-.14,0,.18)
        # On the right side y 17.45 to 28 is a bay: the big truck stands there beside the pallet rack (R2-01).
        lo,hi=y-8,y+8
        if s==1 and j==3: bx('Plants','CBCCC5',45.52,47,17.45,28,0,.024)   # paving, the yard ends at the kerb
        if s==1 and j==3: hi=17.45; bed(47,hi,y+8)
        if s==1 and j==4: lo=28; bed(47,y-8,lo)
        bed(45.6,lo,hi)
        n=6; rr=[]
        for i in range(n+1):
            v=y-7.7+15.4*i/n; e=.10 if i in(0,n) else 0; w=.66-e+R.uniform(-.05,.03); h=1.2-e+R.uniform(-.09,.05)
            rr.append([(X(48.5-w*.9),v,.15),(X(48.5-w*.9),v,h-.18),(X(48.5-w*.5),v,h),(X(48.5+w*.5),v,h),(X(48.5+w*.9),v,h-.18),(X(48.5+w*.9),v,.15)])
        loft('Plants',H1,rr)
        for v in(-6.4,-3.2,3.0,6.3):   # low shrubs in front, clear of the lamp post
            v+=R.uniform(-.35,.35); r=R.uniform(.32,.5); u=46.75+R.uniform(-.1,.15); q=R.random()
            if lo+.3<y+v<hi-.3: lathe('Plants',H2,X(u),y+v,[(r*.75,.12),(r,.18+r*.35),(r*.82,.18+r*.8),(r*.3,.18+r*1.15)],5,q)
        for v in(-4.8,4.6):
            u=46.25+R.uniform(-.1,.2)
            for k in range(3): a,b=u+R.uniform(-.25,.25),y+v+R.uniform(-.6,.6); lo+.2<b<hi-.2 and lathe('Plants',FL,X(a),b,[(.15,.15),(.06,.33)],5)
# ---------- Interior ----------
I=lambda c,*a: bx('Interior',c,*a)
OAK='E8BF8C'; PEG=OAK
def pegboard(L):   # local: x along the wall, wall at y=0, room at -y
    fr('Interior',PEG,-L/2,L/2,-.06,-.0,1.3,2.75,.02,'y0'); 
    for z in(1.27,2.75): I(STE,-L/2-.03,L/2+.03,-.08,-.01,z,z+.05)
    def saw(x,z): ext('Interior',ZIN,[(x-.3,z-.05),(x+.2,z-.1),(x+.2,z+.1),(x-.3,z+.03)],-.085,-.065,'y'); I(WOO,x+.2,x+.36,-.1,-.06,z-.12,z+.12)
    def hammer(x,z): I(WOO,x-.022,x+.022,-.1,-.06,z-.24,z+.12); I(STE,x-.13,x+.1,-.115,-.055,z+.1,z+.18)
    def key(x,z,s): I(ZIN,x-.022*s,x+.022*s,-.085,-.06,z-.15*s,z+.12*s); rod('Interior',ZIN,(x,-.092,z+.15*s),(x,-.06,z+.15*s),.055*s,5)
    def driver(x,z,c): rod('Interior',c,(x,-.09,z),(x,-.09,z+.14),.028,4); rod('Interior',ZIN,(x,-.09,z),(x,-.09,z-.18),.012,3)
    n=round(L/2.2)
    for k in range(n):
        c=-L/2+(k+.5)*L/n; saw(c-.25,2.45); hammer(c+.5,2.4)
        for i in range(2): key(c-.5+i*.2,1.98,.9+.15*i)
        for i in range(3): driver(c+.22+.12*i,1.95,(RED,BLU,AMB,RED)[i])
        I(WOO,c-.6,c+.6,-.25,-.06,1.44,1.48)
        for i in(0,1,3): bx('Interior',(BLU,AMB,RED,BLU)[i],c-.55+i*.28,c-.33+i*.28,-.24,-.07,1.475,1.62)
def bench(L):
    fr('Interior',OAK,-L/2,L/2,-.78,-.1,.84,.92,.015,'z1')
    for x in(-L/2+.08,L/2-.08):
        for y in(-.7,-.18): I(STE,x-.04,x+.04,y-.04,y+.04,.02,.85)
    I(STE,-L/2+.08,L/2-.08,-.68,-.16,.26,.31)
    for k in range(3): bx('Interior',(BLU,ZIN,BLU)[k],-L/2+.2+k*.55,-L/2+.65+k*.55,-.64,-.22,.3,.58)
    fr('Interior',BLU,L/2-.95,L/2-.2,-.74,-.2,.42,.85,.02,'y0')
    for z in(.5,.63,.76): I(ZIN,L/2-.75,L/2-.4,-.765,-.735,z,z+.03)
def rack(n):
    for i in range(n+1):
        x=-n*.9+i*1.8
        for y in(-.78,-.14): I(BLU,x-.04,x+.04,y-.04,y+.04,.02,2.95)
        for z in(1.3,2.9): I(BLU,x-.025,x+.025,-.78,-.14,z,z+.05)
    R=random.Random(3)
    for i in range(n):
        x=-n*.9+i*1.8+.9
        for z in(.42,1.32,2.22):
            for y in(-.78,): I(AMB,x-.87,x+.87,y-.025,y+.025,z-.1,z)
            m=0;y0=-.8
            for k,(h,ys_) in enumerate((((.24,(-.8,-.46)),(.18,(-.72,))) if (z+i)%2<1.3 else ((.3,(-.8,-.46)),))):
                for q,y0 in enumerate(ys_):
                    e=R.uniform(-.06,.06); I((OAK,WOO)[(k+q+i)%2],x-.8+e,x+.78+e,y0,y0+.31,z+.25*k,z+.25*k+h)
def cupboard(x):
    fr('Interior',ZIN,x-.55,x+.55,-.52,-.02,.02,2.12,.02,'z1')
    for s in(-1,1): fr('Interior',BLU,*sorted((x+s*.015,x+s*.52)),-.56,-.51,.14,2.04,.025,'y0'); I(ZIN,*sorted((x+s*.06,x+s*.1)),-.585,-.555,.95,1.2); 
    for s in(-1,1):
        for k in range(1): I(STE,*sorted((x+s*.17,x+s*.39)),-.568,-.555,1.7+k*.07,1.73+k*.07)
def extinguisher(x):
    fr('Interior',RED,x-.24,x+.24,-.045,0,1.62,2.08,.02,'y0'); I(ZIN,x-.13,x+.13,-.055,-.04,1.72,1.78); ext('Interior',ZIN,[(x-.1,1.78),(x+.1,1.78),(x,2.0)],-.055,-.04,'y')
    lathe('Interior',RED,x,-.17,[(.06,.62),(.105,.66),(.105,1.12),(.05,1.22)],8); lathe('Interior',STE,x,-.17,[(.04,1.2),(.04,1.29)],6); I(STE,x-.03,x+.13,-.2,-.14,1.27,1.31); I(STE,x-.12,x+.12,-.06,0,.78,.86)
    rod('Interior',STE,(x+.06,-.17,1.25),(x+.14,-.17,.86),.018,4)
def pendant(x,y,top,z=2.75):
    rod('Interior',STE,(x,y,z+.3),(x,y,top),.014,3); lathe('Interior',BLU,x,y,[(.36,z),(.33,z+.05),(.12,z+.26),(.07,z+.34)],8); lathe('Interior',LAMP,x,y,[(.1,z-.045),(.15,z-.02),(.15,z+.01)],6)
back=shift(0,14.648)
with shift(-32.4,14.648): pegboard(4.5); bench(4.6)
with shift(-25.5,14.648): rack(3)
with back:
    cupboard(-21.6); cupboard(-20.4); extinguisher(-18.6)
with shift(-15.6,14.648): rack(2)
with shift(-38.658,-6,turn=1): pegboard(4.5)       # behind the starter saw bench
with shift(-38.658,3.6,turn=1): bench(3.2); pegboard(3.0)
with shift(-38.658,9.4,turn=1): cupboard(-.6); cupboard(.6)
with shift(-7.342,6.0,turn=3): rack(2)
with shift(-7.342,-1.2,turn=3): cupboard(0); extinguisher(1.35)
for x in(-34,-31): pendant(x,13.95,4.4); 
I(STE,-35,-30,13.92,13.98,4.38,4.44); 
for x in(-34.9,-30.1): I(STE,x-.03,x+.03,13.9,14.8,4.38,4.44)
for x in(-36.6,-35.0): pendant(x,-6.56,5.08)
pendant(-37.9,2,5.08)
# extraction: filter unit in the back left corner, main duct below the trusses, two drops
X0=-38.05
fr('Interior',BLU,X0-.45,X0+.45,12.6,13.6,.7,2.3,.05,'z1'); 
for a in(-.38,.38):
    for b in(12.68,13.52): I(STE,X0+a-.04,X0+a+.04,b-.04,b+.04,.02,.72)
lathe('Interior',ZIN,X0,13.1,[(.24,.14),(.36,.2),(.36,.7)],10); I(AMB,X0+.445,X0+.47,12.9,13.3,1.5,1.9)
D=.17; DZ=4.72
rod('Interior',ZIN,(X0,13.1,2.28),(X0,13.1,DZ),D,8); rod('Interior',ZIN,(X0,13.27,DZ),(X0,-6.0,DZ),D,8)
for y in(8.2,.4): rod('Interior',STE,(X0,y-.04,DZ),(X0,y+.04,DZ),D+.03,8)
for y in(-2.28,2,6.28,10.56): rod('Interior',STE,(X0+.02,y,DZ+.15),(X0+.02,y,5.09),.022,4)
for y in(-5.8,3.6): rod('Interior',ZIN,(X0,y,DZ),(X0,y,2.2),.11,8); rod('Interior',STE,(X0,y,2.24),(X0,y,1.98),.12,8,.3)
# ---------- Button: identical size and colour surfaces ----------
B=lambda c,l: ring('Button',c,l,20)
B('1E3041',[(.02,0),(.802,0),(.825,.016),(.825,.049),(.79,.074),(.02,.074)])
B('97ADBC',[(.719,.071),(.788,.071),(.778,.08),(.749,.086),(.719,.086)])
B('52FFAF',[(.647,.074),(.717,.074),(.717,.087),(.708,.096),(.656,.096),(.647,.09)])
lathe('Button','1E3041',0,0,[(.646,.065),(.646,.093)],20); lathe('Button','10B673',0,0,[(.607,.089),(.607,.1),(.59,.107)],20)
for j in range(8): a=tau*(j+.5)/8; lathe('Button','3A5167',.752*cos(a),.752*sin(a),[(.017,.0825),(.017,.0895)],6)
plus=lambda o,i:[(-i,-o),(i,-o),(i,-i),(o,-i),(o,i),(i,i),(i,o),(-i,o),(-i,i),(-o,i),(-o,-i),(-i,-i)]
loft('Button','FFFFFF',[[(x,y,z) for x,y in plus(o,i)] for o,i,z in((.37,.095,.107),(.37,.095,.117),(.357,.082,.125))])
col=[dict(name=k,center=[x,y,round((q[0] if q else 0)+h/2,4)],size=[w,d,h],yaw=0) for k,rs in solids.items() if k!='Starter' for x,y,w,d,h,*q in rs]
def ic(n,x,y,z,w,d,h): col.append(dict(name=n,center=[x,y,z],size=[w,d,h],yaw=0))
ic('Interior',-32.4,14.3,.46,4.6,.7,.92); ic('Interior',-25.5,14.28,1.5,5.5,.75,3); ic('Interior',-21,14.45,1.06,2.3,.55,2.12); ic('Interior',-15.6,14.28,1.5,3.7,.75,3)
ic('Interior',-38.32,3.6,.46,.7,3.2,.92); ic('Interior',-38.5,9.4,1.06,.55,2.3,2.12); ic('Interior',-7.7,6,1.5,.75,3.7,3); ic('Interior',-7.5,-1.2,1.06,.55,1.1,2.12); ic('Interior',X0,13.1,1.15,.9,1.0,2.3)
# ---------- support check: every solid must reach the ground through its allowed predecessors ----------
def closure(g):
    out=set(); st=[g]
    while st:
        k=st.pop()
        if k not in out: out.add(k); st+=needs.get(k,[])
    return out
for g in list(needs)+['Interior']:
    pre=closure(g) if g in needs else set(needs)
    items=[(k,c,a,b) for k in pre for c,a,b in parts[k]]
    alive=[i for i,t in enumerate(items) if t[2][2]<=.04]; seen=set(alive)
    while alive:
        _,_,a,b=items[alive.pop()]
        for i,(k,c,p,q) in enumerate(items):
            if i not in seen and all(p[d]<=b[d]+.004 and q[d]>=a[d]-.004 for d in range(3)): seen.add(i); alive.append(i)
    bad=[(k,c,[round(v,2) for v in a],[round(v,2) for v in b]) for i,(k,c,a,b) in enumerate(items) if i not in seen]
    print('# schwebt' if bad else '# gestuetzt',g,bad[:4])
J=lambda k:json.loads((P/'assets/wm02'/k/'manifest.json').read_text())['objects']
replaces=[f'WM02_{a}/{n}' for a,k in(('Buttons','buttons'),('Finish','finish'),('Portal','portal')) for n in J(k) if not n.startswith('Shop')]
need={g:closure(g) for g in needs}; need.update(Interior=set(needs)|{'Interior'},Slat={'Slat'},Button={'Button'}); cull(need)
cp,rep=finish('OP_Plot',OUT,here,col,dict(replaces=replaces))
assert {k.split('_')[0] for k in rep}==set(needs)|{'Slat','Button','Interior'}
exec((here/'base.py').read_text(encoding='utf8'))
bpy.ops.wm.save_as_mainfile(filepath=str(here/'Plot.blend'),compress=True)

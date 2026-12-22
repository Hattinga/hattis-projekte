"""Shared parts of OP_Auto. ../stations/lib.py unchanged, output goes to this folder."""
import sys; from pathlib import Path
sys.dont_write_bytecode=True
ME=Path(__file__).resolve().parent; ST=ME.parent/'stations'; sys.path.append(str(ST))
import lib; from lib import *
lib.HERE=ME
COL.update(Steel='263745',Orange='ff9a1f',Red='d43a2f',LampG='10b673',LampY='ffbf50',LampR='e5484d',Screen='1c3a5c',Foil='dbe6ea')
MAT.update(LampG='Neon',LampY='Neon',LampR='Neon')
Y=8.8; YR=12.2; CX=dict(Saw=-12.5,Sand=-17.0,Asm=-21.5,Paint=-26.0,Pack=-30.5); HEADS=list(CX)
FL=.020; YARD=.016      # feet sink 5 mm into floor (0.025) and yard (0.022), as in OP_Plot Interior
WIN,WOUT=-7.246,-6.984  # inner and outer face of the right wall, with 6 mm of air
COLL={}
def solid(g,x,y,w,d,h,b=0): COLL.setdefault(g,[]).append([round(v,3) for v in(x,y,w,d,h,b)])
def B(k,x0,x1,y0,y1,z0,z1,r=0): box(k,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(abs(x1-x0),abs(y1-y0),abs(z1-z0)),r)
def C(k,a,b,r,seg=12,r2=None): kit.cyl(k,a,b,r,seg,r2)
def star(k,n,r0,r1,a,b,plane,c=(0,0),w=.5):
    "Toothed or ribbed roller: n teeth between r0 and r1. n divisible by 4 keeps the box centre on the axis."
    pts=[]
    for i in range(n):
        for s,r in((-w/2,r1),(w/2,r1),(.5+(.5-w)/2,r0),(1-w/2-(.5-w)/2,r0)) if w!=0 else ((0,r1),(.5,r0)):
            t=2*math.pi*(i+s)/n; pts.append((c[0]+r*math.cos(t),c[1]+r*math.sin(t)))
    prism(k,pts,a,b,plane)
def legs(xs,y=0,fl=FL,top=.79):
    for x in xs:
        for s in(-1,1): B('Steel',x-.03,x+.03,y+s*.37-.03,y+s*.37+.03,fl+.01,top); B('Seal',x-.05,x+.05,y+s*.37-.05,y+s*.37+.05,fl,fl+.022)
        B('Steel',x-.02,x+.02,y-.35,y+.35,.24,.28)
def rails(x0,x1,sides=(-1,1),y=0):
    for s in sides:
        B('Steel',x0,x1,y+s*.402,y+s*.448,.775,.935); B('Brand',x0+.02,x1-.02,y+s*.44,y+s*.453,.82,.895)
def belt(x0,x1,y=0,flow=-1,step=1.5,arrows=None):
    "Flat belt along x, top at 0.900"
    if x0>x1: x0,x1=x1,x0
    rails(x0,x1,y=y); B('Steel',x0+.01,x1-.01,y-.403,y+.403,.79,.86); B('Seal',x0,x1,y-.400,y+.400,.855,.897)
    n=max(1,int((x1-x0)/step))
    for x in arrows if arrows is not None else [x0+(x1-x0)*(i+.5)/n for i in range(n)]:
        prism('Orange',[(x+flow*a,y+b) for a,b in((.11,0),(.0,.17),(-.07,.17),(.04,0),(-.07,-.17),(.0,-.17))],.89,.9,'xy')
def rollers(x0,x1,y=0,step=.15):
    rails(x0,x1,y=y); B('Steel',x0+.01,x1-.01,y-.403,y+.403,.78,.815); n=int((x1-x0-.06)/step)
    for i in range(n+1): x=x0+.05+(x1-x0-.1)*i/n; C('Nickel',(x,y-.400,.868),(x,y+.400,.868),.032,8)
def strips(x,y,z0,z1,n=6,half=.44):
    w=2*half/n
    for i in range(n): B('Seal',x-.006,x+.006,y-half+w*i+.006,y-half+w*(i+1)-.006,z0+.015*(i%2),z1)
def hatch(y):
    "Framed dark panel with rubber strips on both faces of the wall. The wall itself stays closed."
    for f,s in((WIN,-1),(WOUT,1)):
        X=lambda a,b:(min(f+s*a,f+s*b),max(f+s*a,f+s*b))
        B('Seal',*X(0,.012),y-.49,y+.49,.70,1.66)
        for t in(-1,1): B('Steel',*X(.002,.11),y+t*.468,y+t*.54,.68,1.70,.006)
        B('Steel',*X(.002,.11),y-.47,y+.47,1.62,1.70); B('Steel',*X(.002,.10),y-.47,y+.47,.68,.755)
        B('Orange',*X(.10,.118),y-.50,y+.50,1.635,1.685)
        strips(f+s*.065,y,.925,1.63)
def lamps(g,x,y,z=2.03):
    "Three separate lamp meshes with 1 mm of air to the steel discs"
    C('Steel',(x,y,z-.03),(x,y,z+.012),.062,12); h=.068; z+=.013
    for i,k in enumerate(('LampG','LampY','LampR')):
        o=state['g']; state['g']=g+k; C(k,(x,y,z),(x,y,z+h),.054,12); state['g']=o; z+=h+.001
        C('Steel',(x,y,z),(x,y,z+(.006 if i<2 else .012)),.058,12); z+=.007
def shell(g,cx,spare=None,glass=None,bar=True,cheeks=True):
    "Common body. spare: half width of a gap in roof and header."
    B('Steel',-1.13,1.13,-.88,.88,FL,.13); B('Steel',-1.18,1.18,-.93,.93,.12,.755,.012)
    for i in(-1,0,1):
        x=i*.77; B('Panel',x-.37,x+.37,-.952,-.92,.17,.565,.008); B('Nickel',x-.09,x+.09,-.972,-.95,.505,.525)
    B('Brand',-1.15,1.15,-.957,-.92,.60,.715,.006); B('Panel',-1.12,1.12,.92,.95,.17,.70)
    for s in(-1,1): B('Panel',s*1.195-.02,s*1.195+.005,-.80,-.03,.17,.70); B('Panel',s*1.195-.02,s*1.195+.005,.03,.80,.17,.70)
    B('Steel',-1.2,1.2,-.97,.97,.752,.775)
    for sx in(-1,1):
        for sy in(-1,1): B('Steel',sx*1.14-.045,sx*1.14+.045,sy*.89-.045,sy*.89+.045,.77,1.96)
        if cheeks: B('Panel',sx*1.14-.03,sx*1.14+.03,.475,.85,.772,1.948)
        B('Panel',sx*1.14-.035,sx*1.14+.035,-.85,.48,1.66,1.95); B('Orange',sx*1.14-.04,sx*1.14+.04,-.84,.47,1.61,1.665)
    B('Panel',-1.10,1.10,.87,.91,.771,1.949)
    spans=[(-1.2,1.2)] if not spare else [(-1.2,-spare),(spare,1.2)]
    for a,b in spans: B('Panel',a,b,-.95,.95,1.94,2.02,.012); B('Brand',a+(.006 if a>0 else -.002),b+(.002 if b>0 else -.006),-.985,-.945,1.885,2.028,.008)
    # Operator console on the front deck
    prism('Steel',[(-.95,.77),(-.70,.77),(-.70,1.22),(-.78,1.24),(-.95,1.05)],.72,1.06,'yz')
    with at((.89,-.872,1.151),(math.atan2(.19,.17),0,0)): box('Screen',(-.04,0,0),(.20,.17,.012),0); box('Orange',(.115,.03,.004),(.06,.06,.03),0); box('Panel',(.115,-.055,.002),(.05,.05,.02),0)
    if bar: B('Orange',-1.10,.70,-.915,-.875,.955,.995)
    if glass: 
        B('Glass',-1.095,.62,glass-.006,glass+.006,.99,1.595); B('Steel',.62,.66,glass-.03,glass+.03,.77,1.95); B('Steel',-1.10,.63,glass-.02,glass+.02,.955,.995); B('Steel',-1.10,.63,glass-.018,glass+.018,1.59,1.62)
    lamps(g,1.03,-.80)
    solid(g,cx,Y,2.4,1.94,2.02)
def portal(k,cap,x0=-1.76,x1=-1.32,y=.56,w=.12,z=1.66,top=2.12):
    "Gate over the belt behind the machine: add-on frame of level 2"
    for s in(-1,1):
        if s>0: B(k,x0,x1,y-w/2,y+w/2,.03,top,.012)
        else:   # open front: low cabinet and two slim posts, so the tool stays visible
            B(k,x0,x1,-y-w/2,-y+w/2,.03,.86,.012); B('Panel',x0+.05,x1-.05,-y-w/2-.012,-y-w/2+.01,.20,.62); B('Orange',x0+.05,x1-.05,-y-w/2-.012,-y-w/2+.01,.68,.75)
            for x in(x0+.04,x1-.04): B(k,x-.038,x+.038,-y-w/2+.004,-y+w/2-.004,.85,top)
            B(k,x0+.004,x1-.004,-y-w/2+.006,-y+w/2-.006,1.99,top-.003)
        B('Steel',x0-.03,x1+.03,s*y-w/2-.03,s*y+w/2+.03,FL,.06)
    B(cap,x0-.02,x1+.02,-y-w/2-.02,y+w/2+.02,top-.005,top+.07,.012)
class own:
    "Temporarily switch the mesh group"
    def __init__(s,g): s.g=g
    def __enter__(s): s.o=state['g']; state['g']=s.g
    def __exit__(s,*a): state['g']=s.o

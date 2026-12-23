"""OP_Goods: bundles and later products, local frame, laid out side by side along x at y=2."""
from lib import *
import lib
O,L,K='Oak','OakLight','OakDark'
def straps(c,wy,hz,xs,k='Steel'):
    "Bands around the YZ section. Outer size wy x hz, buckle plate on top."
    x,y,z=c; t=.004; th=.0016
    for u in xs:
        box(k,(x+u,y,z+hz/2-t/2-th),(.026,wy-2*t,t),0); box(k,(x+u,y,z-hz/2+t/2),(.026,wy-2*t,t),0)
        for s in(-1,1): box(k,(x+u,y+s*(wy/2-t/2),z-.0008),(.026,t,hz-.0016),0)
        box(k,(x+u,y-.09,z+hz/2-.002),(.034,.034,.004),.0012)
def bundle(c,kind):
    x,y,z=c; W=.372; Ht=.16
    if kind=='Large':
        # four layers of three boards, laths in the middle
        lx,h,st=.58,.037,.012; nz,ny=4,3; T=[[O,K,O],[L,O,K],[K,L,O],[O,K,O]]
    else: lx,h,st=.28,.040,0; nz,ny=4,4; T=[[O,L,K,O],[L,O,L,K],[K,O,L,O],[O,K,L,O]]
    w=W/ny
    for i in range(nz):
        zz=z-Ht/2+h*(i+.5)+(st if i>=2 else 0)
        for j in range(ny):
            corner=i in(0,nz-1) and j in(0,ny-1); a,b=(0,0) if corner else (kit.rnd.uniform(0,.011),kit.rnd.uniform(0,.011))
            lo=y-W/2+j*w+(0 if j==0 else .0015); hi=y-W/2+(j+1)*w-(0 if j==ny-1 else .0015)
            low=zz-h/2+(0 if i==0 else .001); top=zz+h/2-(0 if i==nz-1 else .001)
            plank(T[i][j],(x+(a-b)/2,(lo+hi)/2,(low+top)/2),(lx-a-b,hi-lo,top-low),.0035,0)
    if st:
        for u in(-.23,0,.23): plank(K,(x+u,y,z),(.03,W-.016,st),0,1)
    straps(c,.38,.168,(-.164,.164) if kind=='Large' else (-.077,.077))
def stool(c,k=O):
    x,y,z=c; h=.44
    for j,t in enumerate((O,L,O,L)): plank(t,(x,y-.135+j*.09,z+h-.017),(.36,.0875,.034),.007,0)
    for s in(-1,1): plank(K,(x+s*.115,y,z+h-.045),(.035,.30,.024),.003,1)
    for sx in(-1,1):
        for sy in(-1,1): leg(O,(x+sx*.165,y+sy*.165,z),(x+sx*.118,y+sy*.118,z+h-.032),.030,.042)
    q=lambda t:.165-.047*t/.408
    for s in(-1,1): plank(L,(x+s*q(.15),y,z+.15),(.020,2*q(.15)-.03,.032),.003,1); plank(L,(x,y+s*q(.21),z+.21),(2*q(.21)-.03,.020,.032),.003,0)
def build():
    P=dict(Large=(-2.63,2,1.334),Small=(-2.63,2,.804),Boards=(-1.75,2,0),Kit=(-1.0,2,0),Stool=(-.35,2,0),Table=(.45,2,0),Carton=(1.25,2,0),Pallet=(2.05,2,0))
    group('Large'); bundle(P['Large'],'Large')
    group('Small'); bundle(P['Small'],'Small')
    # Cut boards in an open carrier with blue hoop handles
    x,y,z=P['Boards']; group('Boards')
    for s in(-1,1): box('Steel',(x+s*.18,y,z+.012),(.05,.36,.024),.003); box('Steel',(x,y+s*.172,z+.030),(.572,.014,.030),.003); box('Steel',(x,y+s*.172,z+.115),(.572,.014,.030),.003)
    for sx in(-1,1):
        for sy in(-1,1): box('Steel',(x+sx*.276,y+sy*.170,z+.085),(.026,.022,.150),.003)
        box('Steel',(x+sx*.278,y,z+.045),(.016,.33,.060),.003)
        tube('Brand',[(x+sx*.278,y-.09,z+.06),(x+sx*.278,y-.09,z+.235),(x+sx*.278,y+.09,z+.235),(x+sx*.278,y+.09,z+.06)],.010,8,.035,3)
    box('Seal',(x,y,z+.0265),(.54,.33,.006),0)
    for i in range(9):   # boards on edge, sorted by height
        hh=(.125,.125,.125,.16,.16,.16,.19,.19,.19)[i]; plank((O,L,K)[i*2%3 if i%2 else i%3],(x+kit.rnd.uniform(-.004,.004),y-.146+i*.0365,z+.0295+hh/2),(.46+.02*(i//3),.030,hh),.0035,0)
    # Stool kit: two seat halves, legs, rails and a small hardware box, banded
    x,y,z=P['Kit']; group('Kit')
    for j,t in enumerate((O,L,O,L)): plank(t,(x,y-.135+j*.09,z+.019),(.36,.0875,.034),.004,0)
    for j in range(4): plank((K,O,K,O)[j],(x-.005,y-.135+j*.050,z+.058),(.39,.043,.043),.004,0)
    for j in range(4): plank((L,O,L,O)[j],(x,y+.052+j*.033,z+.054),(.30,.027,.034),.003,0)
    box('Carton',(x+.005,y+.10,z+.0945),(.12,.10,.046),.003); box('Tape',(x+.005,y+.10,z+.0945),(.026,.1012,.0472),0); 
    for u in(-.125,.125):
        prism('Brand',[(y+p,z+q) for p,q in((-.1835,0),(-.1805,0),(-.1805,.0805),(.0625,.0805),(.0625,.0715),(.1805,.0715),(.1805,0),(.1835,0),(.1835,.0745),(.0655,.0745),(.0655,.0835),(-.1835,.0835))],x+u-.013,x+u+.013,'yz')
        box('Steel',(x+u,y-.10,z+.0830),(.034,.032,.004),.001)
    group('Stool'); stool(P['Stool'])
    # Small table
    x,y,z=P['Table']; group('Table'); h=.46
    for j,t in enumerate((O,L,O,L,O)): plank(t,(x,y-.20+j*.10,z+h-.0175),(.70,.0972,.035),.006,0)
    for s in(-1,1): plank(K,(x,y+s*.185,z+h-.068),(.54,.022,.066),.003,0); plank(K,(x+s*.275,y,z+h-.068),(.022,.34,.066),.003,1)
    for sx in(-1,1):
        for sy in(-1,1): leg(L if sx*sy>0 else O,(x+sx*.290,y+sy*.200,z),(x+sx*.275,y+sy*.185,z+h-.033),.034,.050)
    plank(O,(x,y,z+.13),(.52,.24,.018),.003,0)
    for s in(-1,1): plank(K,(x+s*.285,y,z+.112),(.024,.37,.024),.003,1)
    # Stool carton: flaps, tape, hand holes, stool and arrow symbols
    x,y,z=P['Carton']; group('Carton'); a,hh=.42,.48
    box('Carton',(x,y,z+hh/2),(a,a,hh),.006); box('Seal',(x,y,z+hh-.0006),(a-.03,.0035,.002),0)
    box('Tape',(x,y,z+hh+.0002),(a-.008,.052,.0022),0)
    for s in(-1,1): box('Tape',(x+s*(a/2+.0002),y,z+hh-.048),(.0022,.052,.088),0); box('Seal',(x+s*(a/2+.0004),y,z+.30),(.002,.10,.032),.0009)
    for r in(0,math.pi):
        with at((x,y,z),(0,0,r)):
            f=-a/2-.0006
            box('Steel',(-.03,f,.255),(.20,.003,.026),.0008)
            for s in(-1,1): prism('Steel',[(-.03+s*.062-.011,.2425),(-.03+s*.062+.011,.2425),(-.03+s*.082+.011,.115),(-.03+s*.082-.011,.115)],f-.0013,f+.0013,'xz')
            box('Steel',(-.03,f+.0006,.165),(.13,.0022,.016),0)
            for u in(.125,.170): prism('Brand',[(u-.006,.075),(u+.006,.075),(u+.006,.115),(u+.018,.115),(u,.142),(u-.018,.115),(u-.006,.115)],f-.0013,f+.0013,'xz')
            box('Brand',(.1475,f,.060),(.075,.003,.009),0)
    # Pallet .80 x .60
    x,y,z=P['Pallet']; group('Pallet')
    for j in range(5): plank((O,L,O,L,O)[j],(x,y-.247+j*.1235,z+.133),(.80,.106,.022),.003,0)
    for u in(-.345,0,.345): plank(K,(x+u,y,z+.111),(.105,.60,.022),.003,1)
    for v in(-.25,0,.25):
        plank(L,(x,y+v,z+.011),(.80,.095,.022),.003,0)
        for u in(-.345,0,.345): plank(O if v else K,(x+u,y+v,z+.061),(.10,.092,.078),.003,1)
        if v:
            for u in(-.345,0,.345):
                for q in(-.025,.025): cyl('Nickel',(x+u+q,y+v*.988,z+.1425),(x+u+q,y+v*.988,z+.1452),.006,6)
    finish('Goods','local',14000,dict(collision=[],cells={k:dict(origin=list(v),note='Mittelpunkt wie WerkstueckIN01' if k in('Large','Small') else 'Unterkante Mitte') for k,v in P.items()},
      names='Large_ und Small_ tragen die alten Holznamen, HEX steht im Feld hex',replaces=['Large_Oak','Large_OakDark','Large_Steel','Small_Oak','Small_OakDark','Small_Steel']),('Large','Small'))

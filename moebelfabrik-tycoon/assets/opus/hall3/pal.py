"""R3Link, R3Pal, R3PalBeam, R3PalGrip. Hoists and overhead belt follow TLink0 in ../auto/op_auto.py."""
from common import *
WX=-6.39; YA=26.6; YB=32.86; PY=33.5; PX=-4.7; UP_=.13     # belt axis, hoists, pallet. Overhead belt: top 2.73, lower edge 2.605
# PY is 33.5 instead of 33.0: the wood infeed of the sofa line (TSaw0) lies outside the wall at y 31.55 to 32.45, x to -3.40
def hoist(g,y,sy,sx=.36,low=False):
    X=WX; e=-.07 if low else 0      # low: the rails of the portal pass over it
    for a in(-1,1):
        for b in(-1,1):
            x_,y_=X+a*sx,y+b*sy; B('Steel',x_-.03,x_+.03,y_-.03,y_+.03,.03,3.52+e); B('Seal',x_-.055,x_+.055,y_-.055,y_+.055,YARD,.045); solid(g,x_,y_,.06,.06,3.45); B('Orange',x_-.034,x_+.034,y_-.034,y_+.034,1.10,1.20)
        B('Steel',X+a*sx-.028,X+a*sx+.028,y-sy+.02,y+sy-.02,3.45+e,3.51+e)
    for b in(-1,1): B('Steel',X-sx+.02,X+sx-.02,y+b*sy-.028,y+b*sy+.028,3.455+e,3.505+e)
    B('Steel',X-sx+.02,X+sx-.02,y-.06,y+.06,3.44+e,3.50+e); B('Orange',X-.15,X+.15,y-.13,y+.13,3.495+e,3.68+2*e-.02*low,.012)
    d=min(.26,sy-.04); B('Brand',X-.27,X+.27,y-d,y+d,2.66,2.695); B('Seal',X-.25,X+.25,y-d+.01,y+d-.01,2.69,2.727)
    for a in(-1,1): B('Nickel',X+a*.29-.012,X+a*.29+.012,y-.02,y+.02,2.66,3.45+e); B('Brand',X+a*.29-.025,X+a*.29+.025,y-d-.005,y+d+.005,2.655,2.79)
def link():
    g='R3Link'; group(g); hoist(g,YA,.54); hoist(g,YB,.30,low=True)
    a,b=YA+.275,YB-.275
    with at((WX,0,UP_),(0,0,math.pi/2)):
        B('Steel',a+.01,b-.01,-.263,.263,2.50,2.565); B('Seal',a,b,-.26,.26,2.56,2.597)
        for s in(-1,1): B('Steel',a,b,s*.262,s*.298,2.475,2.66); B('Brand',a+.02,b-.02,s*.29,s*.303,2.525,2.60)
        for x in(27.6,28.55,29.5,30.6,31.7): prism('Orange',[(x+p_,q) for p_,q in((.09,0),(0,.13),(-.06,.13),(.03,0),(-.06,-.13),(0,-.13))],2.59,2.6,'xy')
    # hanger on the wall column at y 29.0: no post between magazine and wood pallet
    y=29.0; B('Steel',-6.925,-6.895,y-.12,y+.12,3.28,4.10); B('Steel',-6.90,WX+.36,y-.04,y+.04,3.44,3.52); C('Steel',(-6.90,y,4.0),(WX+.25,y,3.49),.028,6); B('Orange',WX+.34,WX+.365,y-.045,y+.045,3.435,3.525)
    for s in(-1,1): B('Steel',WX+s*.325-.022,WX+s*.325+.022,y-.03,y+.03,2.62,3.45)
    ANCH[g]=dict(belt=[[WX,YA,.9],[WX,YA,2.73],[WX,YB,2.73],[WX,YB,.9],[WX,PY,.9]],top=2.73,lowerEdge=2.605,maxCarton=.50,note='Weg der Vitrinenkartons. Letztes Stueck laeuft auf dem Rollengang von R3Pal')
def pal():
    g='R3Pal'; group(g); X=WX
    # roller deck: from hoist B (flows +y) and from the sofa belt (flows -y) to the pick place at y 33
    a,b=32.50,34.935
    for s in(-1,1): B('Steel',X+s*.302-.018,X+s*.302+.018,a,b,.775,.925); B('Brand',*sorted((X+s*.318,X+s*.326)),a+.02,b-.02,.82,.885)
    B('Steel',X-.285,X+.285,a+.01,b-.01,.78,.815); n=15
    for i in range(n): y=a+.06+(b-a-.12)*i/(n-1); C('Nickel',(X-.285,y,.870),(X+.285,y,.870),.030,6)
    for y in(a+.10,33.65,b-.20):
        for s in(-1,1): B('Steel',X+s*.25-.03,X+s*.25+.03,y-.03,y+.03,YARD+.01,.78); B('Seal',X+s*.25-.05,X+s*.25+.05,y-.05,y+.05,YARD,.038)
        B('Steel',X-.22,X+.22,y-.02,y+.02,.24,.28)
    for y,f in((33.10,1),(34.45,-1)): prism('Orange',[(X+v,y+f*u) for u,v in((.11,0),(0,.15),(-.07,.15),(.04,0),(-.07,-.15),(0,-.15))],.896,.902,'xy')
    solid(g,X,(a+b)/2,.66,b-a,.93)
    # portal: four posts, two rails along x, front beam with display
    R=.95; F=-4.00; K=-5.62; Q=3.46
    for s in(-1,1):
        y=PY+s*R
        for x in(F,K): B('Brand' if x==F else 'Steel',x-.055,x+.055,y-.055,y+.055,YARD+.01,Q+.01,.01); B('Steel',x-.10,x+.10 if x==K else x+.075,y-.074,y+.074,YARD,.045); solid(g,x,y,.12,.12,Q)
        B('Steel',-6.76,F+.06,y-.05,y+.05,Q,Q+.11); B('Nickel',-6.74,F-.08,y-.02,y+.02,Q+.105,Q+.135); 
        for x in(-6.75,F-.075): B('Orange',x-.025,x+.025,y-.045,y+.045,Q+.095,Q+.21)
        C('Steel',(K-.04,y,Q-.40),(K-.32,y,Q+.01),.028,6); C('Steel',(K+.04,y,Q-.40),(K+.36,y,Q+.01),.028,6); C('Steel',(F-.04,y,Q-.40),(F-.36,y,Q+.01),.028,6)
        # side guard: panel below, clear pane above
        B('Panel',K+.05,F-.05,y-.012,y+.012,.14,.86); B('Steel',K+.05,F-.05,y-.02,y+.02,.86,.91); B('Glass',K+.055,F-.055,y-.006,y+.006,.91,1.76); B('Steel',K+.05,F-.05,y-.02,y+.02,1.76,1.81); B('Orange',F-.06,F+.06,y-.06,y+.06,.55,.70)
        solid(g,(F+K)/2,y,1.5,.06,1.81)
        # guide rails of the pallet place, open towards +x
        B('Steel',PX-.62,PX+.60,PY+s*.47-.03,PY+s*.47+.03,YARD,.085); B('Orange',PX+.36,PX+.606,PY+s*.47-.034,PY+s*.47+.034,YARD+.004,.089)
    B('Steel',PX-.68,PX-.62,PY-.50,PY+.50,YARD,.12); B('Orange',PX-.684,PX-.616,PY-.18,PY+.18,YARD+.004,.124)
    B('Steel',F-.05,F+.05,PY-R+.05,PY+R-.05,Q+.002,Q+.108); B('Steel',K-.04,K+.04,PY-R+.05,PY+R-.05,.26,.34)
    for s in(-1,1): B('Steel',F-.02,F+.02,PY+s*.45-.03,PY+s*.45+.03,3.36,Q+.01)
    B('Steel',F-.04,F+.065,PY-.70,PY+.70,2.70,3.40,.01); B('Screen',F+.06,F+.075,PY-.64,PY+.64,2.76,3.34); B('Brand',F-.045,F+.07,PY-.71,PY+.71,3.395,3.45,.006)
    # control box beside the rear post
    B('Panel',F-.10,F+.06,PY+R+.05,PY+R+.25,.95,1.55,.008); B('Screen',F+.058,F+.066,PY+R+.07,PY+R+.23,1.32,1.48); B('Orange',F+.058,F+.075,PY+R+.12,PY+R+.18,1.10,1.16)
    ANCH[g]=dict(pallet=[PX,PY,.022],palletSize=[1.2,.8,.144],insert='-x',liftAt=[round(PX+2.07,2),PY],magazines=[[-4.7,28.8],[-4.7,37.6]],pick=[X,PY,.902],sofaBelt=[[X,35.4,.9],[X,PY,.902]],display=[round(F+.077,3),PY,3.05],displaySize=[1.28,.58],displayFacing='+x',maxLoad=1.40,note='Kartons auf Rollengang hoechstens 0,50 m breit')
    group('R3PalBeam'); q=Q+.135
    for s in(-1,1): B('Steel',PX+s*.13-.04,PX+s*.13+.04,PY-R-.06,PY+R+.06,q+.015,q+.175,.006); B('Brand',*sorted((PX+s*.168,PX+s*.178)),PY-.70,PY+.70,q+.05,q+.14)
    for s in(-1,1): B('Nickel',*sorted((PX+s*.056,PX+s*.092)),PY-.30,PY+.30,q+.06,q+.13)   # guide for the mast
    for s in(-1,1): B('Orange',PX-.21,PX+.21,PY+s*R-.075,PY+s*R+.075,q+.002,q+.20,.01)
    group('R3PalGrip'); Z=1.85; t=q+.175+1.32
    B('Panel',PX-.055,PX+.055,PY-.055,PY+.055,2.02,t,.008)
    for k in range(19): B('Steel',PX-.02,PX+.02,PY-.060,PY-.052,2.15+k*.155,2.22+k*.155)
    B('Orange',PX-.06,PX+.06,PY-.06,PY+.06,t-.03,t+.04,.006); B('Brand',PX-.16,PX+.16,PY-.13,PY+.13,1.93,2.06,.01); B('Steel',PX-.27,PX+.27,PY-.18,PY+.18,1.89,1.935)
    for i in(-1,0,1):
        for s in(-1,1): C('Seal',(PX+i*.20,PY+s*.12,Z),(PX+i*.20,PY+s*.12,1.895),.055,8,.03)
    for s in(-1,1): B('Orange',PX+s*.272-.004,PX+s*.272+.004,PY-.16,PY+.16,1.895,1.93)
    ANCH['R3PalGrip']=dict(rest=[PX,PY,Z],contact='Unterkante der Sauger = Oberkante Karton')
    return dict(R3PalBeam=dict(axes=['x'],travel=dict(x=[round(WX-PX,2),.30])),R3PalGrip=dict(axes=['x','y','z'],travel=dict(x=[round(WX-PX,2),.30],y=[-.20,.20],z=[-1.28,0]),note='Schieben, nicht drehen. y nur ueber der Palette (x ab -0,35), am Hubgeruest y = 0. x laeuft gemeinsam mit R3PalBeam. Zum Fahren in x Karton-Unterkante ueber der Ladung halten'))
def build(): link(); return pal()

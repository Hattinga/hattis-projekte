"""Shared parts of OP_Paint and OP_Pack. Uses ../stations/lib.py unchanged, output goes to this folder."""
import sys; from pathlib import Path
sys.dont_write_bytecode=True
ME=Path(__file__).resolve().parent; ST=ME.parent/'stations'; sys.path.append(str(ST))
import lib; from lib import *
lib.HERE=ME                       # finish() and verify() write here
COL['Lack']=COL['Stop']           # same red as the palette, but as a plain lacquer instead of Neon
REST=((-.275,.036),(-.165,.052),(0,.044),(.165,.052),(.275,.036))   # rubber strips; stool feet stand on +-.165
def strips(cx,z0,z1,only=REST):
    for x,w in only: box('Seal',(cx+x,0,(z0+z1)/2),(w,.37,z1-z0),0)
def output():
    "Same output table as Cut0, with three free places for stool or carton"
    OX=1.81
    for sx in(OX-.80,OX+.80):
        for sy in(-.235,.235): box('Steel',(sx,sy,.347),(.06,.06,.665),.005); box('Seal',(sx,sy,.012),(.078,.078,.024),0)
        box('Steel',(sx,0,.165),(.035,.44,.045),.004)
    for sy in(-.235,.235): box('Steel',(OX,sy,.65),(1.56,.04,.06),.004)
    box('Steel',(OX,0,.163),(1.60,.035,.04),.004)
    box('Panel',(OX,0,.7085),(1.86,.57,.063),.010,2)
    for c in(-.605,0,.605): box('Brand',(1.85+c,-.2855,.7085),(.53 if c else .62,.009,.032),.003)
    for c,wx in((-.605,.54),(0,.634),(.605,.54)):
        x=1.85+c; wy=.436; h=.024
        for s in(-1,1): box('Steel',(x+s*(wx/2-.006),0,.7407+h/2),(.012,wy,h),0); box('Steel',(x,s*(wy/2-.006),.7407+h/2-.001),(wx-.02,.012,h-.002),0)
        strips(x,.739,.7688,REST if not c else REST[1:4])
def base(H,y0,y1,t=.05):
    "Steel legs, rails, white shelf. Returns nothing; the top lies at H."
    F,B=y0+.085,y1-.085; zt=H-t
    for sx in(-1,1):
        for y,s in((F,-1),(B,1)):
            x=sx*.72; box('Steel',(x,y,(zt+.02)/2),(.09,.09,zt-.024),.007); box('Seal',(x,y,.014),(.112,.108,.028),0)
            for z in(zt-.08,): bolt((x,y+s*.044,z),(0,s,0),.011)
        box('Steel',(sx*.72,(F+B)/2,zt-.045),(.05,B-F-.08,.075),.005); box('Steel',(sx*.72,(F+B)/2,.165),(.04,B-F-.08,.06),.005)
    for y in(F,B): box('Steel',(0,y,.163),(1.36,.04,.06),.005)
    box('Steel',(0,B,zt-.045),(1.36,.05,.075),.005)
    n=6; w=(B-F-.03)/n
    for i in range(n): box('Panel',(0,F+.015+w*(i+.5),.2012),(1.34,w-.006,.022),0)
def ring(k,c,r0,r1,h,axis=(0,0,1),seg=24): kit.lathe(k,[(r0,0),(r1,0),(r1,h),(r0,h)],c,axis,seg,True)
def rb(v): return [round(v[0],5),round(v[2],5),round(-v[1],5)]
def world(o,p): return [round(a+b,4) for a,b in zip(o,p)]
def motion(O,G,grip,offset,direction,amp,left,note,**more):
    g=V(G)+V(grip)
    return dict(type='stroke',space='plot',rest='Modelllage = Werkzeug in der Halterung',restPoint=world(O,G),
        workOffset=list(offset),workOffsetRoblox=rb(offset),lift=[0,0,offset[2]],direction=list(direction),directionRoblox=rb(direction),amplitude=amp,stroke=round(2*amp,4),
        rightHandRest=world(O,g),rightHandWork=world(O,g+V(offset)),leftHand=world(O,left),stand=world(O,(0,-.70,0)),standFacing=[0,1,0],note=note,**more)
def goods(O):
    return dict(anchor='Unterkante Mitte der Ware',Station=dict(center=world(O,(0,0,.929)),clear=[.42,.42,.50]),Output=dict(center=world(O,(1.85,0,.769)),clear=[.42,.42,.50]),
        OutputExtra=[world(O,(1.245,0,.769)),world(O,(2.455,0,.769))])

"""Shared parts of both stations. Reuses stations/lib.py unchanged, only its output folder is redirected."""
import sys, os
from pathlib import Path
sys.dont_write_bytecode=True
MY=Path(__file__).resolve().parent; ST=MY.parent/'stations'
sys.path[:0]=[str(MY),str(ST)]
import lib; lib.HERE=MY
from lib import *
# Budget: small parts (radius up to 3 mm) stay sharp, only visible main edges get a bevel
_box,_plank=box,plank
def box(k,c,d,r=0,seg=1,grain=None): _box(k,c,d,r if r>.003 else 0,seg,grain)
def plank(k,c,d,r=0,grain=None): _plank(k,c,d,r if r>.003 else 0,grain)
def dot(k,c,n,r,seg=6,ry=None):
    "Single flat facet lying on a surface, r x ry"
    n=V(n); q=kit.frame(n); bm=groups.setdefault((state['g'],k),bmesh.new()); ry=ry or r; a0=math.pi/4 if seg==4 else 0; e=math.sqrt(2) if seg==4 else 1
    f=bm.faces.new([bm.verts.new(state['m']@(V(c)+q@V((r*e*math.cos(a0+i*math.tau/seg),ry*e*math.sin(a0+i*math.tau/seg),0)))) for i in range(seg)])
    f.normal_update()
    if f.normal.dot(state['m'].to_3x3()@n)<0: f.normal_flip()
    f.smooth=True
H=.90; RX=(-.163,0,.163); OUT=1.85   # RX: strips carry carrier feet, stool legs, kit bands and bundle alike
def rest(cx,z0,z1):
    for x in RX: box('Seal',(cx+x,0,(z0+z1)/2),(.106 if x else .050,.375,z1-z0),.003,1,1)
def top(x0,x1,F=-.40,B=.43,n=6):
    "Oak top as on the saw bench: dark core, staves with shadow joints, end caps"
    z=H-.045; w=(B-F)/n; a,b=x0+.06,x1-.06; c=(a+b)/2
    box('OakDark',(c,(F+B)/2,H-.054),(b-a-.01,B-F-.02,.07),0)
    for i in range(n): plank(('OakLight','Oak','Oak','OakLight','Oak','Oak')[i],(c,F+w*(i+.5),z),(b-a,w-.005,.09),.004,0)
    for x in(x0+.03,x1-.03): plank('OakDark',(x,(F+B)/2,z),(.0595,B-F+.008,.094),.006,1)
def beam(k,a,b,wx,wy,r=.005):
    "Slanted steel leg with horizontal ends"
    kit.loft(k,[[V((p[0]+sx*wx/2,p[1]+sy*wy/2,p[2])) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))] for p in(a,b)],True,r,2)
def output():
    "Same table as next to the saw, 6 cm shorter, three free places"
    c=1.84
    for sx in(c-.78,c+.78):
        for sy in(-.235,.235): box('Steel',(sx,sy,.347),(.06,.06,.665),.005); box('Seal',(sx,sy,.012),(.078,.078,.024),0)
        box('Steel',(sx,0,.165),(.035,.44,.045),.004)
    for sy in(-.235,.235): box('Steel',(c,sy,.65),(1.52,.04,.06),.004)
    box('Steel',(c,0,.163),(1.56,.035,.04),.004)
    box('Panel',(c,0,.7085),(1.80,.57,.063),.010)
    for i in(-1,0,1):
        x=OUT+i*.595; wx=.634 if i==0 else .54; wy=.436; h=.024
        box('Brand',(x,-.2855,.7085),(.60 if i==0 else .52,.009,.032),.003)
        for s in(-1,1): box('Steel',(x+s*(wx/2-.006),0,.7407+h/2),(.012,wy,h),.002); box('Steel',(x,s*(wy/2-.006),.7407+h/2-.001),(wx-.02,.012,h-.002),.002)
        rest(x,.739,.7688)
def shelf(x0,x1,z=.2012,y0=-.33,y1=.33,n=5):
    w=(y1-y0)/n
    for i in range(n): box('Panel',((x0+x1)/2,y0+w*(i+.5),z),(x1-x0,w-.006,.022),0)
def goods(cx):
    pt=lambda x,z: [round(cx+x,3),-6.0,z]
    a=dict(clear=[.60,.38,.44],accepts=['Boards','Kit','Stool','Large','Small'])
    return dict(note='Punkt = Unterkante Mitte der Ware, Hofkoordinaten. Large und Small haben ihren Ursprung in der Mitte, dort 0,084 m addieren.',
      Station=dict(point=pt(0,.929),**a),Output=dict(point=pt(OUT,.769),**a),
      OutputLeft=dict(point=pt(OUT-.595,.769),clear=[.50,.40,.44],accepts=['Kit','Stool','Small']),OutputRight=dict(point=pt(OUT+.595,.769),clear=[.50,.40,.44],accepts=['Kit','Stool','Small']))
def P(cx,p): return [round(cx+p[0],4),round(-6+p[1],4),round(p[2],4)]
def rbx(d): return [d[0],d[2],-d[1]]

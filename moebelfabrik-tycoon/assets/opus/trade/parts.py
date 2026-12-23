"""Props, furniture, icons and shelf stock shared by both trade sites. Front of every item faces -y."""
from mesh import *
import random
rnd=random.Random(11)
STEEL,SEAL,ZINC='374853','202D38','91A1A7'
CREAM,WALL,PANEL='E6E2D6','C6CDC9','D3D8D3'
OAK,GRAIN,PINE,GOLD='DDAA68','9A6238','EBC792','F2B22E'
LEAF,LIME,SOIL='4F8246','86B04F','6B4B36'
ORANGE,PETROL='E36124','077E82'
CORAL,GREY,NEON,WINDOW,GLASS='C8553D','66757C','C1B89E','4C7F96','9CC4D0'
# ---------------------------------------------------------------- icons
def bar(g,c,p,q,w,y,t):
    d=V((q[0]-p[0],q[1]-p[1])).normalized()*w/2; plate(g,c,[(p[0]-d.y,p[1]+d.x),(p[0]+d.y,p[1]-d.x),(q[0]+d.y,q[1]-d.x),(q[0]-d.y,q[1]+d.x)],y,t)
def icon(g,name,x,y,z,k,t=.05,c=CREAM,dark=SEAL):
    with at(x,y,z,0,0,k):
        t/=k
        B=lambda col,a,b,w,h,e=0:box(g,col,a,-(t/2 if not e else t*.65+e),b,w,t if not e else t*.7+e*2,h)
        if name=='wood':
            for i,dz in enumerate((-.62,0,.62)): B(c,(-.12,.1,-.04)[i],dz,2.7,.46)
            for dx in(-.8,.8): B(dark,dx,0,.17,1.86,t*.6)
        elif name=='seat':
            for s in(-1,1):
                box(g,c,s*1.18,-t*1.3,-.12,.42,t*2.6,1.02,.1); box(g,dark,s*.86,-t*.7,-.86,.17,t,.34)
            box(g,c,0,-t/2,.5,1.94,t,1.1,.1); box(g,c,0,-t,-.38,1.92,t*2,.5,.08)
        elif name=='paint':
            plate(g,c,[(-.62,.42),(-.5,-.85),(.5,-.85),(.62,.42)],0,t); B(dark,0,.5,1.4,.2,t*.3)
            for s in(-1,1): bar(g,c,(s*.6,.6),(s*.34,1.05),.1,0,t)
            B(c,0,1.06,.74,.1); plate(g,dark,[(-.2,-.2),(0,-.52),(.2,-.2),(0,.16)],-t,t*.5)
        elif name=='tool':
            bar(g,c,(-.62,-.9),(.3,.4),.26,0,t); bar(g,dark,(-.18,.86),(.8,.1),.46,-t*.3,t*1.1)
        elif name=='screw':
            B(c,0,.8,1.0,.3); plate(g,c,[(-.2,.65),(-.2,-.5),(0,-1),(.2,-.5),(.2,.65)],0,t)
            for i in range(4): bar(g,dark,(-.32,.24-i*.27),(.32,.38-i*.27),.09,-t,t*.5)
        elif name=='panel':
            for i in range(3): plate(g,(c,dark,c)[i],[(-.95+i*.3,-.8+i*.2),(.35+i*.3,-.8+i*.2),(.35+i*.3,.4+i*.2),(-.95+i*.3,.4+i*.2)],-t*(2-i)*1.12,t)
        elif name=='leaf':
            bar(g,c,(0,-1),(0,.2),.12,0,t)
            for s in(-1,1): plate(g,c,[(0,-.42),(s*.55,-.2),(s*.95,.42),(s*.35,.3)],-t*(1.05 if s>0 else 0),t)
            plate(g,c,[(0,.05),(.3,.5),(0,1.1),(-.3,.5)],-t*2.1,t)
        elif name=='box':
            B(c,0,-.2,1.6,1.1); B(dark,0,-.2,.28,1.1,t*.4); B(c,0,.56,1.75,.28)
def dots(g,c,n,x,y,z,r,gap):
    for i in range(n): plate(g,c,ring(x+(i-(n-1)/2)*gap,z,r,10),y,.04)
# ---------------------------------------------------------------- plants
def shrub(g,x,y,z,r,h,c=LEAF,c2=LIME,n=5):
    a=rnd.random()*3; post(g,c,x,y,z,z+h*.55,r,n,1.12,False,a,False); post(g,c2 if rnd.random()<.5 else c,x,y,z+h*.55,z+h,r*1.12,n,.45,False,a)
def tree(x,y,h,z=.15):
    post('Flora',SOIL,x,y,z,z+h*.52,h*.04,6,.7)
    for i,(dx,dy,dz,r,c) in enumerate(((-.12,.07,.42,.2,LEAF),(.13,-.05,.5,.2,LEAF),(.0,.02,.68,.185,LIME))):
        X,Y,Z=x+dx*h,y+dy*h,z+dz*h; a=rnd.random()
        post('Flora',c,X,Y,Z-.1*h,Z+.04*h,r*h*.74,7,1/.74,True,a,False); post('Flora',c,X,Y,Z+.04*h,Z+.2*h,r*h,7,.5,False,a)
    hull('Trunk',x,y,.4,.4,2.4,z)
def tub(x,y,g='Props',r=.42,h=.62,tall=0):
    box(g,STEEL,x,y,h/2,2*r,2*r,h,.05); box(g,SOIL,x,y,h+.005,2*r-.12,2*r-.12,.03)
    if tall:
        post('Flora' if g=='Props' else g,SOIL,x,y,h,h+tall*.5,.05,6); shrub('Flora' if g=='Props' else g,x,y,h+tall*.4,r*.95,tall*.75)
    else: shrub('Flora' if g=='Props' else g,x,y,h,r*.9,.75)
    hull('Tub',x,y,2*r,2*r,h+(.6 if not tall else tall))
def octa(x0,x1,y0,y1,c=.8): return [(x0+c,y0),(x1-c,y0),(x1,y0+c),(x1,y1-c),(x1-c,y1),(x0+c,y1),(x0,y1-c),(x0,y0+c)]
def island(x0,x1,y0,y1,c=.8):
    o=octa(x0,x1,y0,y1,c); prism('Yard','9FA19B',o,0,.16,1,False)
    prism('Flora',LEAF,octa(x0+.22,x1-.22,y0+.22,y1-.22,c*.8),.1,.22,1,False); hull('Island',(x0+x1)/2,(y0+y1)/2,x1-x0,y1-y0,.2); return o
def lamp(x,y,z=.2,a=0):
    with at(x,y,0,a):
        box('Props',ZINC,0,0,z+.2,.42,.42,.4,.04); post('Props',STEEL,0,0,z+.4,8.2,.1,8,.7); box('Props',STEEL,0,0,8.24,3.4,.12,.12)
        for s in(-1,1): box('Props',STEEL,s*1.45,0,8.16,.95,.42,.14,.03); box('Props',NEON,s*1.45,0,8.075,.72,.3,.04)
        hull('Lamp',0,0,.42,.42,8,0)
def flagpole(x,y,c):
    box('Props',ZINC,x,y,.32,.4,.4,.24,.03); post('Props','D5D8D3',x,y,.44,8.6,.07,8,.7); post('Props',GOLD,x,y,8.6,8.78,.1,6,.5)
    P=[(0,0),(.55,.13),(1.1,0),(1.65,-.13),(2.2,.02)]; q=[(a,b+.03) for a,b in P]+[(a,b-.03) for a,b in reversed(P)]
    with at(x+.09,y): prism('Props',c,q,5.2,8.3); prism('Props',CREAM,[(a*.985+.015,b*1.02+(.045 if b_ else -.045)) for b_,L in((1,P),(0,P[::-1])) for a,b in L],6.45,7.05)
    hull('Flagpole',x,y,.35,.35,8)
# ---------------------------------------------------------------- yard kit
def pallet(g,x,y,z,a=0,c=GRAIN,low=False):
    with at(x,y,z,a):
        if low:
            for i in(-1,1): box(g,c,i*.54,0,.05,.12,.8,.1)
            box(g,'C08A52',0,0,.122,1.2,.81,.044); return
        for i in(-1,0,1): box(g,c,i*.54,0,.05,.12,.8,.1)
        for i in range(5): box(g,'C08A52',0,(i-2)*.17,.122,1.2,.13,.044)
def pallets(x,y,n,a=0):
    for i in range(n): pallet('Props',x,y,i*.15,a+rnd.uniform(-3,3),low=i<n-1)
    with at(x,y,0,a): hull('Pallets',0,0,1.25,.85,n*.15)
def cage(x,y,z,c,a=0,solid=True):
    "Mesh box, 1.2 x 0.8 m"
    with at(x,y,z,a):
        g='Props'
        for sx in(-1,1):
            for sy in(-1,1): box(g,STEEL,sx*.58,sy*.38,.48,.06,.06,.96)
        for sy in(-1,1):
            for z_ in(.14,.92): box(g,STEEL,0,sy*.385,z_,1.1,.045,.06)
            for i in range(5): rod(g,ZINC,((i-2)*.2,sy*.385,.17),((i-2)*.2,sy*.385,.9))
            rod(g,ZINC,(-.55,sy*.4,.53),(.55,sy*.4,.53))
        for sx in(-1,1):
            for z_ in(.14,.92): box(g,STEEL,sx*.585,0,z_,.045,.7,.06)
            for i in range(4): rod(g,ZINC,(sx*.585,(i-1.5)*.17,.17),(sx*.585,(i-1.5)*.17,.9))
        box(g,GRAIN,0,0,.15,1.08,.7,.05)
        for i in range(3): box(g,c,(i-1)*.34,(-.05,.06,0)[i],.38+.05*i,.31,.55,.4+.1*i,.02)
        if solid: hull('Cage',0,0,1.24,.84,.96)
def forklift(x,y,a):
    g='Props'
    with at(x,y,0,a):
        box(g,GOLD,0,.25,.62,1.1,1.5,.62,.08); box(g,SEAL,0,1.15,.66,1.14,.5,.86,.12); box(g,GOLD,0,.98,1.02,1.0,.5,.3,.07)
        box(g,SEAL,0,.45,1.05,.56,.55,.16,.05); box(g,SEAL,0,.74,1.34,.54,.14,.6,.05)
        cyl(g,SEAL,(0,-.38,.9),(0,-.12,1.25),.03,6); cyl(g,SEAL,(0,-.13,1.23),(0,-.09,1.29),.2,10)
        for sx in(-1,1):
            for yy,r in((-.35,.32),(.95,.27)):
                cyl(g,SEAL,(sx*.42,yy,r),(sx*.64,yy,r),r,12); cyl(g,ZINC,(sx*.62,yy,r),(sx*.655,yy,r),r*.52,8)
            box(g,STEEL,sx*.47,-.4,1.5,.07,.07,1.25); box(g,STEEL,sx*.47,.9,1.62,.07,.07,.95)
            box(g,STEEL,sx*.3,-.72,1.35,.1,.14,2.5); box(g,ZINC,sx*.2,-.76,1.2,.07,.08,2.1)
            box(g,ZINC,sx*.28,-1.38,.1,.13,1.1,.05); box(g,ZINC,sx*.28,-.86,.4,.13,.06,.6)
            box(g,CREAM,sx*.36,-.55,.98,.16,.08,.12)
        box(g,STEEL,0,.25,2.12,1.02,1.4,.05)
        for i in range(5): box(g,STEEL,0,-.3+i*.27,2.17,.9,.07,.05)
        for z_ in(.35,2.5): box(g,STEEL,0,-.72,z_,.7,.12,.1)
        for z_ in(.3,.62): box(g,STEEL,0,-.84,z_,.9,.06,.1)
        post(g,GOLD,.3,.8,2.2,2.34,.07,6); hull('Forklift',0,.35,1.2,2.1,2.15); hull('ForkliftForks',0,-1.3,.7,1.25,.6)
def trolley(x,y,a=0,z=0,simple=False,g='Props'):
    with at(x,y,z,a):
        for sx in(-1,1):
            rod(g,ZINC,(sx*.27,-.42,.3),(sx*.27,.42,.34),.024); rod(g,ZINC,(sx*.29,-.42,.96),(sx*.29,.52,1),.022); rod(g,ZINC,(sx*.27,.42,.34),(sx*.29,.5,1),.022)
            for yy in(-.36,.38): cyl(g,SEAL,(sx*.27-.02,yy,.08),(sx*.27+.02,yy,.08),.08,5)
            for i in range(3): rod(g,ZINC,(sx*.28,-.3+i*.24,.55),(sx*.28,-.3+i*.24,.97))
        box(g,ZINC,0,-.4,.76,.55,.02,.42); box(g,ZINC,0,.03,.55,.54,.84,.02); box(g,ORANGE if state['s']>0 else PETROL,0,.52,1.0,.6,.05,.05)
def trolley_bay(x,y,a,accent):
    g='Props'
    with at(x,y,0,a):
        for sx in(-1,1):
            for yy in(-1.9,1.9): box(g,STEEL,sx*1.5,yy,1.2,.08,.08,2.4)
            for z_ in(.35,.85): box(g,STEEL,sx*1.5,0,z_,.05,3.8,.06)
            box('Glass',GLASS,sx*1.5,0,1.55,.03,3.6,1.1); hull('TrolleyBay',sx*1.5,0,.12,3.9,2.4)
        box(g,STEEL,0,1.9,.6,2.9,.05,.06); box(g,accent,0,-1.945,2.5,3.3,.14,.3,.03); box(g,accent,0,1.945,2.5,3.3,.14,.3,.03)
        box('Glass',GLASS,0,0,2.6,3.2,3.75,.05); box(g,STEEL,0,0,.3,.05,3.6,.06); hull('TrolleyRow',0,.55,2.6,2.6,1.05); hull('TrolleyRoof',0,0,3.3,4,.3,2.35)
        for sx in(-.75,.75):
            for i in range(3): trolley(sx,-.2+i*.45,0,0)
def bench(x,y,a=0):
    with at(x,y,0,a):
        for sx in(-1,1): box('Props',STEEL,sx*.7,0,.22,.08,.42,.44)
        for i in range(3): box('Props',OAK,0,(i-1)*.16,.465,1.8,.13,.05,.012)
        hull('Bench',0,0,1.8,.5,.5)
def bikes(x,y,n):
    for i in range(n):
        for s in(-1,1): box('Props',ZINC,x+i*.8,y+s*.3,.36,.05,.05,.72)
        box('Props',ZINC,x+i*.8,y,.74,.05,.65,.05)
    hull('BikeRack',x+(n-1)*.4,y,(n-1)*.8+.1,.7,.75)
# ---------------------------------------------------------------- furniture
def leg4(g,c,w,d,h,t=.06,splay=0):
    for sx in(-1,1):
        for sy in(-1,1): cyl(g,c,(sx*(w/2+splay),sy*(d/2+splay),0),(sx*w/2,sy*d/2,h),t*.4,6,t*.62,False)
def stool(g,x,y,z,c,a=0,h=.46):
    with at(x,y,z,a): leg4(g,OAK,.26,.26,h-.05,.055,.06); post(g,c,0,0,h-.05,h+.02,.22,12,.95,True); box(g,OAK,0,0,.2,.34,.03,.03); box(g,OAK,0,0,.232,.03,.34,.03)
def chair(g,x,y,z,c,a=0,w=OAK):
    with at(x,y,z,a):
        leg4(g,w,.38,.36,.43,.055,.03); box(g,c,0,0,.46,.47,.45,.07,.025)
        for s in(-1,1): box(g,w,s*.2,.21,.68,.045,.045,.42)
        box(g,c,0,.2,.82,.46,.05,.24,.022)
def table(g,x,y,z,w,d,a=0,h=.75,c=OAK,leg=GRAIN):
    with at(x,y,z,a): box(g,c,0,0,h-.03,w,d,.06,.02); box(g,leg,0,0,h-.1,w-.34,d-.3,.07); leg4(g,leg,w-.32,d-.28,h-.07,.085,.05); hull('Table',0,0,w,d,h)
def shelf(g,x,y,z,a=0,w=1.5,h=2,c=OAK,back=GRAIN,n=5):
    with at(x,y,z,a):
        for s in(-1,1): box(g,c,s*(w/2-.02),0,h/2,.04,.34,h)
        box(g,back,0,.155,h/2,w-.08,.02,h-.05); cols=[CORAL,PETROL,CREAM,GOLD,GREY]
        for i in range(n):
            zz=.06+i*(h-.08)/(n-1); box(g,c,0,-.005,zz,w-.08,.31,.035)
            if i<n-1:
                X=-w/2+.12
                for j in range(5):
                    bw=rnd.choice((.05,.07,.09)); bh=rnd.uniform(.2,.3); box(g,cols[(i+j)%5],X+bw/2,-.01,zz+.02+bh/2,bw,.2,bh); X+=bw+.006
                if i%2: post(g,cols[i%5],w/2-.28,0,zz+.02,zz+.24,.08,7,.6)
                else: box(g,cols[(i+3)%5],w/2-.3,0,zz+.1,.28,.22,.16,.015)
        hull('Shelf',0,0,w,.36,h)
def bed(g,x,y,z,a=0,c=PETROL):
    with at(x,y,z,a):
        box(g,OAK,0,0,.24,1.72,2.1,.2,.03); leg4(g,GRAIN,1.5,1.85,.15,.09); box(g,OAK,0,1.08,.62,1.86,.09,.98,.03)
        box(g,CREAM,0,-.01,.42,1.62,2.0,.18,.05); box(g,c,0,-.36,.49,1.7,1.34,.16,.05); box(g,CREAM,0,.32,.555,1.68,.22,.05,.02)
        for s in(-1,1): box(g,CREAM,s*.4,.72,.58,.64,.42,.15,.06)
        box(g,GOLD,0,.52,.63,.42,.16,.28,.06); hull('Bed',0,.05,1.86,2.2,.65)
def nightstand(g,x,y,z):
    box(g,OAK,x,y,z+.28,.46,.4,.36,.02); box(g,GRAIN,x,y-.2,z+.28,.38,.02,.26); box(g,SEAL,x,y-.22,z+.3,.12,.02,.03); [box(g,GRAIN,x+s*.17,y+t*.14,z+.05,.04,.04,.1) for s in(-1,1) for t in(-1,1)]
    lampshade(g,x,y,z+.46,.34); hull('Nightstand',x,y,.46,.4,.5,z)
def lampshade(g,x,y,z,h,c=GOLD):
    post(g,SEAL,x,y,z,z+.03,h*.28,8); post(g,SEAL,x,y,z+.03,z+h*.6,.018,6); post(g,c,x,y,z+h*.55,z+h,h*.42,10,.65,True)
def sofa(g,x,y,z,w,c,a=0,cush=GOLD):
    with at(x,y,z,a):
        n=max(1,round((w-.4)/.75)); box(g,c,0,.02,.27,w-.1,.84,.24,.04); box(g,c,0,.38,.62,w-.1,.2,.62,.07)
        for s in(-1,1):
            box(g,c,s*(w/2-.1),-.02,.42,.2,.9,.54,.07)
            for t in(-1,1): post(g,GRAIN,s*(w/2-.2),t*.32,0,.16,.03,6)
        u=(w-.42)/n
        for i in range(n):
            X=-(w-.42)/2+u*(i+.5); box(g,c,X,-.08,.45,u-.02,.7,.16,.05); box(g,c,X,.24,.7,u-.03,.18,.42,.06)
        box(g,cush,-w/2+.42,.05,.66,.38,.14,.36,.05,20); hull('Sofa',0,.02,w,.95,.85)
def wardrobe(g,x,y,z,w,n,c,a=0):
    with at(x,y,z,a):
        box(g,GRAIN,0,.04,1.12,w,.56,2.12,.02); box(g,SEAL,0,.04,.03,w-.1,.5,.06); u=(w-.06)/n
        for i in range(n):
            X=-(w-.06)/2+u*(i+.5); col=c if i%2==0 else CREAM; box(g,col,X,-.255,1.13,u-.02,.035,2.04,.012); box(g,SEAL,X+(.5-i%2)*2*(u/2-.07),-.29,1.1,.025,.035,.36)
        hull('Wardrobe',0,.02,w,.62,2.2)
def floorlamp(g,x,y,z,h,c,style=0):
    post(g,SEAL,x,y,z,z+.035,.17,10); post(g,SEAL,x,y,z+.035,z+h-.2,.02,6)
    if style==0: post(g,c,x,y,z+h-.34,z+h,.25,12,.68,True)
    elif style==1: post(g,c,x,y,z+h-.2,z+h+.02,.12,10,1.7,True); post(g,c,x,y,z+h+.02,z+h+.2,.204,10,.55,False)
    else:
        cyl(g,SEAL,(x,y,z+h-.22),(x-.5,y,z+h),.018,6); post(g,c,x-.55,y,z+h-.2,z+h+.03,.2,10,.4,True)
    hull('FloorLamp',x,y,.34,.34,h,z)
def pendant(g,x,y,z,top,c,r=.32):
    box(g,SEAL,x,y,(z+top)/2+.12,.02,.02,top-z-.24); post(g,c,x,y,z,z+.26,r,12,.35,False); post(g,NEON,x,y,z+.02,z+.05,r*.5,8,1,True)
# ---------------------------------------------------------------- shelf stock (rack runs along y, two sides)
def stock(kind,k,z,i):
    g='Stock'; top=k==3
    for s in(-1,1):
        X=s*.4
        if kind=='wood':
            if top: 
                for m in range(2): box(g,PINE,X,0,z+.08+m*.13,.62,5.4-m*.4,.12)
                continue
            for q in(-1,1):
                n=(3,4,2)[(k+i+(q>0))%3]
                for m in range(n):
                    for j in((-1,1) if m==n-1 else (0,)): box(g,(OAK,PINE,'C08A52')[(i+m+k+(j>0))%3],X+j*.175,q*1.48,z+.085+m*.15,.335 if j else .685,2.72-.12*(m%2),.135)
                for d in(-.8,.8): box(g,SEAL,X,q*1.48+d,z+.012+n*.075,.715,.06,.15*n+.016)
        elif kind=='panel':
            for q in(-1,1):
                n=(7,5,8,3)[(k+(q>0)+i)%4]
                for m in range(n): box(g,(OAK,CREAM,GRAIN,PINE)[(m//2+k+(q>0))%4],X+rnd.uniform(-.02,.02),q*1.48+rnd.uniform(-.03,.03),z+.045+m*.078,.7,2.6,.066)
        elif kind=='paint':
            cols=[ORANGE,PETROL,GOLD,LEAF,CREAM,CORAL]
            for m in range(7):
                yy=-2.52+m*.84; c=cols[(m//2+k*2+(s>0))%6]; r=.21 if k<2 else .17; h=.42 if k<2 else .3
                post(g,CREAM if c!=CREAM else GREY,X+s*.1,yy,z,z+h,r*.92,7,1.06,a=pi/7+(pi if s<0 else 0),top=False); post(g,c,X+s*.1,yy,z+h,z+h+.05,r*1.06,7,a=pi/7+(pi if s<0 else 0))
                tag(g,c,X+s*(.1+r*.9),yy,z+h*.48,s,r*.8,h*.5)
                if k==0 and m%2==0: post(g,CREAM,X+s*.1,yy+.1,z+h+.05,z+h+.35,.15,7); post(g,c,X+s*.1,yy+.1,z+h+.35,z+h+.39,.165,7)
        elif kind=='tool':
            for m in range(5):
                yy=-2.36+m*1.18; c=(ORANGE,PETROL,GOLD)[(m+k)%3]
                if (m+k)%3==2 and not top:
                    box(g,'C08A52',X,yy,z+.28,.6,.62,.56,.015); tag(g,c,X+s*.312,yy,z+.3,s,.4,.26); continue
                box(g,c,X+s*.06,yy,z+.17,.42,.74,.32,.035); box(g,SEAL,X+s*.06,yy,z+.37,.44,.76,.1,.03); box(g,SEAL,X+s*.06,yy,z+.46,.05,.36,.08)
                for d in(-.24,.24): tag(g,CREAM,X+s*.295,yy+d,z+.3,s,.09,.12)
        elif kind=='screw':
            if top:
                for m in range(5): box(g,'C08A52',X,-2.3+m*1.15,z+.25,.6,.9,.5,.015)
                continue
            for r in range(2):
                for m in range(8):
                    yy=-2.6+m*.743; c=(PETROL,GOLD,CORAL,GREY)[(m//3+r+k)%4]; zz=z+.02+r*.42
                    prism_y(g,c,[(X-s*.25,zz),(X+s*.4,zz),(X+s*.4,zz+.16),(X+s*.2,zz+.3),(X-s*.25,zz+.3)],yy-.34,yy+.34)
                    tag(g,CREAM,X+s*.412,yy,zz+.08,s,.26,.09)
            box(g,STEEL,X,0,z+.42,.74,5.9,.03)
        elif kind=='plant':
            for m in range(6):
                yy=-2.45+m*.98; c=(CORAL,GREY,GOLD,PETROL)[(m+k)%4]
                if (m+k)%4==3: box(g,LEAF if k%2 else GRAIN,X,yy,z+.12,.55,.66,.22,.05); box(g,GOLD,X+s*.05,yy+.02,z+.31,.5,.6,.16,.05); continue
                post(g,c,X+s*.08,yy,z,z+.24,.14,6,1.3); shrub(g,X+s*.08,yy,z+.24,.21,.42+.12*((m+k)%2),n=5)
        elif kind=='mix':
            for m in range(5):
                yy=-2.35+m*1.18; q=(m+k+(s>0))%4
                if q==0:
                    for d in(-.26,.26): cyl(g,GRAIN,(X+d-.02,yy,z+.34),(X+d+.02,yy,z+.34),.33,8)
                    cyl(g,(ORANGE,PETROL)[m%2],(X-.24,yy,z+.34),(X+.24,yy,z+.34),.23,8,None,False)
                elif q==1: box(g,'C08A52',X,yy,z+.24,.62,.8,.48,.015); tag(g,PETROL,X+s*.322,yy,z+.24,s,.5,.24)
                elif q==2:
                    for n in range(3): cyl(g,ZINC,(X-.22+.22*n,yy-.5,z+.11),(X-.22+.22*n,yy+.5,z+.11),.1,6); 
                    for n in range(2): cyl(g,ZINC,(X-.11+.22*n,yy-.5,z+.3),(X-.11+.22*n,yy+.5,z+.3),.1,6)
                else: box(g,CORAL,X,yy-.2,z+.15,.5,.36,.3,.04); box(g,GREY,X,yy+.22,z+.2,.5,.36,.4,.04)
def prism_y(g,c,poly,y0,y1):
    "Outline in x/z, extruded along y."
    with at(0,y1,0,0,90): prism(g,c,poly,0,y1-y0)
def rack(x,y,kind,i):
    with at(x,y):
        hull('Rack',0,0,1.7,6.16,3.72)
        for s in(-1,1):
            for j in(-3,0,3): box('Rack',STEEL,s*.78,j,1.85,.12,.12,3.7)
            box('Rack',GOLD,s*.812,-3.03,.36,.17,.15,.7)
        for j in(-3,3):
            for z in(.7,2.7): rod('Rack',STEEL,(-.75,j,z),(.75,j,z+.5),.04)
        for k in range(4):
            z=.18+k*1.02; box('Rack','C4561F',0,0,z,1.66,5.86,.14); flat('Rack',GREY,R(-.75,.75,-2.92,2.92),z+.085)
            for s in(-1,1):
                for q in(-2.1,-.7,.7,2.1): tag('Rack','CFC8B6',s*.842,q,z,s,.34,.085)
            stock(kind,k,z+.1,i)
        box('Rack',ORANGE,0,-3.13,4.42,1.62,.1,1.24,.03)
        for s in(-1,1): box('Rack',STEEL,s*.6,-3.06,3.75,.07,.05,.7)
        icon('Rack',dict(mix='box',plant='leaf').get(kind,kind),0,-3.18,4.42,.44,.03)

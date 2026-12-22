"""KBase, KWalls, KRoof, KLights, KPath."""
from common import *
sys.path.append(str(ME.parent/'hall3'))
from hall import *
from store import zwall
X0,X1,Y0,Y1=MX0,MX1,MY0,MY1; DC=(DOOR[0]+DOOR[1])/2
def sofa(g,c,x,z,s,y0,y1):
    "The sofa symbol of hall 3, seen from -y"
    S=lambda a,b,l,h: bx(g,c,x+a*s,x+b*s,y0,y1,z+l*s,z+h*s)
    S(-.76,.76,.10,.64); S(-.76,-.03,-.30,.04); S(.03,.76,-.30,.04); S(-.76,.76,-.52,-.36)
    for e in(-1,1): S(*sorted((e*.82,e*1.10)),-.52,.30); S(*sorted((e*.88,e*1.02)),-.68,-.52)
def base():
    g='KBase'; SUB='7E888C'; Z=FZ; xs=-4.6
    grid(X0+.3,xs,Y0+.3,Y1-.3,2,18,g,Z,'E8BF8C',.025,'C8905B'); grid(xs,X1-.3,Y0+.3,Y1-.3,3,6,g,Z,'B9C0C2',.05,SUB)
    fr(g,SUB,X0,X1,Y0,Y0+.3,-.025,Z,.012,'z1'); fr(g,SUB,X0,X1,Y1-.3,Y1,-.025,Z,.012,'z1')
    for a,b in((X0,X0+.3),(X1-.3,X1)): bx(g,SUB,a,b,Y0+.3,Y1-.3,-.025,Z)
    ln=lambda c,x0,x1,y0,y1,z=.010: bx(g,c,x0,x1,y0,y1,Z-.002,Z+z)
    ln(STE,DOOR[0]+.12,DOOR[1]-.12,Y0+.42,Y0+1.62,.012)                       # door mat
    for x in(GATE[0]+.02,GATE[1]-.12): ln(AMB,x,x+.1,-27.2,-24.7)             # delivery zone, keep free
    for i in range(3): x=GATE[0]+.35+i*.85; ext(g,AMB,[(x,-25.5),(x+.3,-25.5),(x+.75,-24.8),(x+.45,-24.8)],Z-.002,Z+.010,'z')
    solid(g,(X0+X1)/2,(Y0+Y1)/2,X1-X0,Y1-Y0,.025+Z,-.025)
def shop(g,l,r,tl,tr):
    "Shop window from the plinth to the awning"
    a,b=l+tl,r-tr; m=(a+b)/2; z0,z1=.44,3.42
    rim(g,STE,a-.01,b+.01,z0-.04,z1,.085,-.13,.15); bx(g,STE,m-.04,m+.04,-.09,.11,z0+.045,z1-.085); bx(g,GLA,a+.07,b-.07,-.012,.012,z0+.04,z1-.08)
    bx(g,ZIN,l,r,-.08,.08,z1,H); pane(g,PAN,a+.02,b-.02,.07,.13,z1+.04,H-.06); pane(g,PAN,a+.02,b-.02,-.07,-.12,z1+.04,H-.06)
def awning(g,a,b):
    n=round((b-a)/.49)//2*2+1; d=(b-a)/n
    for i in range(n): ext(g,(BLU,PAN)[i%2],[(.12,3.98),(1.02,3.58),(1.02,3.36),(.98,3.36),(.98,3.54),(.12,3.92)],a+i*d,a+(i+1)*d,'x')
    for x in(a+.12,b-.12): rod(g,STE,(x,.13,3.52),(x,.95,3.52),.022,4)
def walls():
    g='KWalls'; S=[Y0+.18,-32.05,-28.0,Y1-.18]
    with p.frame(lambda u,w,z:(X0+.12-w,u,z)): zwall(g,S,Y0-.012,Y1+.012,('slat','win','solid'),(0,3))
    with p.frame(lambda u,w,z:(X1-.12+w,u,z)): zwall(g,S,Y0-.012,Y1+.012,('slat','win','solid'),(0,3))
    L=[X0+.33,-10.73,DOOR[0]-.59]; R=[DOOR[1]+.59,-1.27,X1-.33]
    with p.frame(lambda u,w,z:(u,Y0+.13-w,z)):
        zwall(g,L,X0+.2,DOOR[0]-.42,(None,None),(2,),(0,)); zwall(g,R,DOOR[1]+.42,X1-.2,(None,None),(0,),(2,))
        shop(g,L[0],L[1],0,.13); shop(g,L[1],L[2],.13,.17); shop(g,R[0],R[1],.17,.13); shop(g,R[1],R[2],.13,0)
        awning(g,X0+.1,DOOR[0]-.60); awning(g,DOOR[1]+.60,X1-.1)
        # portal: blue piers with a light line, timber above
        for s in(-1,1):
            q=lambda a,b:sorted((DC+s*a,DC+s*b)); fr(g,BLU,*q(1.21,1.64),-.20,.40,.9,DOOR[2]+.02,.03,'y1'); fr(g,STE,*q(1.2,1.66),-.21,.43,0,.93,.03,'y1'); fr(g,LAM,*q(1.38,1.46),.38,.415,1.2,2.85,.01,'y1')
            # open sliding door, parked inside behind the window
            rim(g,STE,*q(1.30,2.50),.07,3.07,.07,-.36,-.29); bx(g,GLA,*q(1.36,2.44),-.33,-.32,.13,3.01)
        a,b=DOOR[0]-.44,DOOR[1]+.44
        cb(g,STE,a-.03,b+.03,-.24,.46,DOOR[2],DOOR[2]+.28,.03,'x'); bx(g,STE,DC-2.6,DC+2.6,-.40,-.24,3.06,3.18)
        bx(g,ZIN,a,b,-.08,.08,DOOR[2]+.26,H); pane(g,PAN,a+.02,b-.02,-.07,-.12,DOOR[2]+.32,H-.06); fr(g,WOO,a+.02,b-.02,.07,.17,DOOR[2]+.3,H-.02,.02,'y1')
        for i in range(8): x=a+(b-a)*(i+1)/9; bx(g,WOD,x-.03,x+.03,.165,.19,DOOR[2]+.33,H-.04)
    a,b,t=GATE
    with p.frame(lambda u,w,z:(u,Y1-.13+w,z)):
        zwall(g,[X0+.33,-9.95,-6.3,a-.17],X0+.2,a-.01,('win','solid','win'),(3,),(0,)); zwall(g,[b+.17,X1-.33],b+.01,X1-.2,('solid',),(0,),(1,))
        bx(g,ZIN,a,b,-.08,.08,t+.1,H); bx(g,STE,a,b,-.16,.17,t,t+.14)
        for o in((.07,.13),(-.07,-.12)): pane(g,PAN,a+.02,b-.02,*o,t+.18,H-.06)
        for q in((a-.36,a-.02),(b+.02,b+.36)): fr(g,BLU,*q,.20,.30,.95,t+.02,.02,'y1'); fr(g,STE,q[0]-.01,q[1]+.01,.19,.33,0,.95,.02,'y1')
        fr(g,BLU,a-.36,b+.36,.17,.30,t+.04,t+.46,.02,'y1')
        cb(g,'3C515D',a+.02,b-.02,-.50,-.15,t+.02,t+.42,.05,'x'); bx(g,'CCD4CE',a+.06,b-.06,-.25,-.20,t-.12,t+.06); bx(g,STE,a+.06,b-.06,-.26,-.19,t-.18,t-.12)
    for x in(X0+.12,X1-.12): solid(g,x,(Y0+Y1)/2,.42,Y1-Y0,H)
    m,n=Y0+.13,Y1-.13; dl,dr=DOOR[0]-.02,DOOR[1]+.02
    for l,r,y,z in((X0,dl,m,H),(dr,X1,m,H),(X0,a,n,H),(b,X1,n,H)): solid(g,(l+r)/2,y,r-l,.42,z)
    solid(g,DC,m,dr-dl,.5,H-DOOR[2],DOOR[2]); solid(g,(a+b)/2,n,b-a,.6,H-t+.18,t-.18)
    ANCH[g]=dict(door=[DC,Y0+.13,FZ,round(DOOR[1]-DOOR[0],2),DOOR[2]],gate=[(a+b)/2,Y1-.13,FZ,b-a,round(t-.18,2)],gateFormat='[x,y,Boden,Breite,lichte Hoehe]')
def roof():
    g='KRoof'; a0,a1,b0,b1=X0-.4,X1+.4,Y0-.4,Y1+.4; h0,h1,k0,k1=-11,-1,-31.5,-28.5; Z=H
    for l,r,b,t in((a0,a1,b0,k0),(a0,a1,k1,b1),(a0,h0,k0,k1),(h1,a1,k0,k1)):
        bx(g,MEM,l,r,b,t,Z,Z+.22); bx(g,PAN,max(l,X0+.3),min(r,X1-.3),max(b,Y0+.42),min(t,Y1-.42),Z-.035,Z)
    for s,y in((-1,k0),(1,k1)): bx(g,STE,h0-.12,h1+.12,*sorted((y-s*.02,y+s*.12)),Z-.08,Z+.42)
    for s,x in((-1,h0),(1,h1)): bx(g,STE,*sorted((x-s*.02,x+s*.12)),k0,k1,Z-.08,Z+.42)
    ym,zr=(k0+k1)/2,Z+1.05
    for s in(-1,1):
        ext(g,GLA,[(ym+s*1.58,Z+.44),(ym+s*.05,zr-.03),(ym+s*.05,zr),(ym+s*1.58,Z+.47)],h0,h1,'x')
        for i in range(5): x=h0+.03+i*(h1-h0-.06)/4; ext(g,PAN,[(ym+s*1.64,Z+.42),(ym+s*.03,zr-.05),(ym+s*.03,zr+.05),(ym+s*1.64,Z+.52)],x-.04,x+.04,'x')
    for x in(h0+.03,h1-.03): ext(g,PAN,[(ym-1.6,Z+.42),(ym+1.6,Z+.42),(ym,zr-.03)],x-.02,x+.02,'x')
    ext(g,ZIN,[(ym-.18,zr-.03),(ym+.18,zr-.03),(ym+.18,zr+.03),(ym,zr+.12),(ym-.18,zr+.03)],h0-.14,h1+.14,'x')
    def para(a,b,ax,at):
        ext(g,STE,[(at-.10,Z-.10),(at+.10,Z-.10),(at+.10,Z+.60),(at-.10,Z+.60)],a,b,ax); e=.08 if ax=='x' else -.02
        ext(g,ZIN,[(at-.17,Z+.58),(at+.17,Z+.58),(at+.17,Z+.64),(at+.09,Z+.69),(at-.09,Z+.69),(at-.17,Z+.64)],a-e,b+e,ax)
    para(a0-.1,a1+.1,'x',b0); para(a0-.1,a1+.1,'x',b1); para(b0+.1,b1-.1,'y',a0); para(b0+.1,b1-.1,'y',a1)
    for y,s in((b0,-1),(b1,1)): ext(g,BLU,[(y+s*.10,Z+.06),(y+s*.16,Z+.10),(y+s*.16,Z+.46),(y+s*.10,Z+.50)],a0-.02,a1+.02,'x')
    for x in(-11.6,-6,-.4):
        for z in(4.70,5.10): bx(g,STE,x-.08,x+.08,Y0+.25,Y1-.25,z-.06,z+.06)
        n=8; d=11.4/n
        for i in range(n): y=Y0+.3+i*d; a,b=(5.08,4.72) if i%2==0 else (4.72,5.08); rod(g,STE,(x,y+.03,a),(x,y+d-.03,b),.05,4)
    lathe_(g,ZIN,.4,-26.4,[(.40,Z+.2),(.30,Z+.38),(.30,Z+.85)],8); lathe_(g,STE,.4,-26.4,[(.48,Z+.84),(.48,Z+.95),(.12,Z+1.15)],8)
    # sign: symbol on the left, empty field for the name
    y=b0-.16; l,r,z0,z1=DC-3.5,DC+3.5,4.62,6.42
    fr(g,STE,l-.08,r+.08,y-.24,y+.02,z0-.08,z1+.08,.04,'y0'); fr(g,BLU,l,l+1.86,y-.31,y-.23,z0,z1,.03,'y0'); fr(g,PAN,l+1.94,r,y-.31,y-.23,z0,z1,.03,'y0')
    sofa(g,PAN,l+.93,(z0+z1)/2+.02,.70,y-.35,y-.30)
    for x in(l+1.0,r-1.0):
        bx(g,STE,x-.05,x+.05,y+.02,b0+.6,z1-.32,z1-.22); rod(g,STE,(x,b0+.58,z1-.27),(x,b0+.58,Z+.2),.04,4)
    solid(g,(X0+X1)/2,(Y0+Y1)/2,X1-X0+1,Y1-Y0+1,.6,H)
    ANCH[g]=dict(sign=dict(center=[round((l+1.94+r)/2,3),round(y-.31,3),round((z0+z1)/2,3)],size=[round(r-l-2.06,2),round(z1-z0-.12,2)],normal=[0,-1,0]))
def lights():
    g='KLights'
    for x,y in((-11,-33.6),(-11,-27.6),(-7.3,-30.6),(-3.2,-33.6),(-3.2,-27.6),(.2,-31.9)):
        ext(g,STE,[(y-.25,4.42),(y+.25,4.42),(y+.13,4.52),(y-.13,4.52)],x-1.3,x+1.3,'x')
        for s in(-.12,.12): bx(g,LAM,x-1.2,x+1.2,y+s-.05,y+s+.05,4.355,4.43)
        top=H+.02 if -31.5<y<-28.5 and -11<x<-1 else H-.03
        for e in(-1,1): rod(g,STE,(x+e,y,4.5),(x+e,y,top),.02,4)
        if top>H: 
            for e in(-1,1): bx(g,STE,x+e-.03,x+e+.03,-31.5,-28.5,H,H+.06)
    for x,y,s,z,b in((DC-2.4,Y0-.8,-1,6.44,.0),(DC,Y0-.8,-1,6.44,.0),(DC+2.4,Y0-.8,-1,6.44,.0),(-4.1,Y1,1,4.71,.0),(1.2,Y1,1,4.71,.0)):   # sign lamps, wall lamps at the gate
        if s<0:
            rod(g,STE,(x,y+.1,z+.02),(x,y+.02,z+.42),.03,5); rod(g,STE,(x,y+.02,z+.42),(x,y-.55,z+.42),.03,5); rod(g,STE,(x,y-.50,z+.47),(x,y-.60,z+.30),.05,8,.17); rod(g,LAM,(x,y-.598,z+.302),(x,y-.606,z+.288),.12,8)
        else:
            bx(g,STE,x-.09,x+.09,y-.02,y+.15,z-.09,z+.09); rod(g,STE,(x,y+.13,z),(x,y+.72,z),.03,5); rod(g,STE,(x,y+.72,z+.05),(x,y+.72,z-.15),.05,8,.20); rod(g,LAM,(x,y+.72,z-.148),(x,y+.72,z-.165),.15,8)
def path():
    """Footpath inside the fence: from the entrance (x 20) along the grass strip, over the kerb of the paving, to the door.
    The fence stays closed."""
    g='KPath'; SUB='7E888C'; SA='CDBF9F'; Z=.065; a,b=-7.7,-4.3; s0,s1=-43.26,-42.17
    grid(a,19.1,s0+.1,s1,22,1,g,Z,SA,.05,SUB); bx(g,SUB,a-.1,19.1,s0,s0+.1,0,Z+.012); bx(g,SUB,a-.1,a,s0+.1,s1,0,Z+.012)
    ext(g,SUB,[(19.1,.012),(20.15,.012),(20.15,.032),(19.1,Z)],s0,s1,'y')
    # over the kerb (paving edge, 0.10 high)
    ext(g,SUB,[(-42.62,Z-.02),(-42.62,Z+.004),(-42.22,.118),(-41.93,.118),(-41.45,.05),(-41.45,.018)],a,b,'x')
    grid(a+.1,b-.1,-41.45,-36.5,2,3,g,.046,SA,.05,SUB)
    for x in(a,b-.1): bx(g,SUB,x,x+.1,-41.45,-36.5,.016,.058)
    bx(g,SUB,DOOR[0]+.02,DOOR[1]-.02,-36.5,-36.0,.016,.046)
    def chev(x,y,t,z):
        c,s=math.cos(t),math.sin(t); ext(g,BLU,[(x+u*c-v*s,y+u*s+v*c) for u,v in((.22,0),(-.06,.30),(-.26,.30),(.02,0),(-.26,-.30),(-.06,-.30))],z-.002,z+.010,'z')
    for x in(17.6,12.8,8.0,3.2,-1.6): chev(x,-42.70,math.pi,Z)
    for y in(-40.4,-38.0): chev(DC,y,math.pi/2,.046)
    # marker beside the entrance, readable over the fence: symbol and arrow
    x,y=10.0,-44.02; fr(g,STE,x-.62,x+.62,y-.2,y+.2,0,.22,.03,'z1'); cb(g,BLU,x-.55,x+.55,y-.09,y+.09,.2,2.75,.03,'z'); fr(g,STE,x-.58,x+.58,y-.12,y+.12,2.74,2.83,.02,'z1')
    for s in(-1,1):
        q=sorted((y+s*.085,y+s*.12)); sofa(g,PAN,x,2.27,.40,*q); ext(g,PAN,[(x-.36,1.45),(x-.08,1.72),(x-.08,1.55),(x+.34,1.55),(x+.34,1.35),(x-.08,1.35),(x-.08,1.18)],*q,'y')
    solid(g,x,y,1.16,.3,2.83)
    for x in(-8.35,-3.65):      # planters beside the door
        cb(g,STE,x-.42,x+.42,-37.35,-36.75,.016,.56,.04,'z'); bx(g,'7A5B3E',x-.36,x+.36,-37.29,-36.81,.55,.575)
        for dx,h,r in((-.17,.60,.24),(.16,.74,.26)): lathe_(g,'6A9A45' if dx<0 else '4B7A42',x+dx,-37.05,[(r*.55,.56),(r,.56+h*.35),(r*.8,.56+h*.7),(r*.25,.56+h)],7)
        solid(g,x,-37.05,.84,.6,1.2)
    for r in((( a+19.1)/2,(s0+s1)/2,19.1-a+.1,s1-s0,Z),(DC,-41.98,b-a,.7,.118),(DC,-39,b-a,4.95,.046)): solid(g,*r)
def build():
    for f in(base,walls,roof,lights,path): f()

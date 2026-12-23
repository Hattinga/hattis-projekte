"""H2Shelf, H2Rack, H2Jack0, H2Jack1, TOffice1."""
from common import *
import random
LEVELS=(1,2,0,3)     # filling order of the levels as in tools/studio/wm02-quad.luau
def shelf():
    "Two modules with the frame of Shelf0 in assets/art-study/04-stock/build.py: decks 0.19 + 0.53 n, slots +-0.38, module pitch 1.8 (V.SHELF2)"
    g='H2Shelf'; group(g); o=[]
    for y in(24.1,25.9):
        with at((4.75,y,0),(0,0,math.pi/2)):
            for s in(-1,1):
                for t in(-1,1):
                    B('Steel',s*.8-.04,s*.8+.04,t*.301-.04,t*.301+.04,FL+.01,2.12); B('Seal',s*.8-.055,s*.8+.055,t*.301-.04,t*.301+.04,FL,FL+.02); B('Orange',s*.8-.042,s*.8+.042,t*.301-.042,t*.301+.042,2.06,2.125)
                B('Steel',s*.8-.015,s*.8+.015,-.27,.27,.44,.48); B('Steel',s*.8-.015,s*.8+.015,-.27,.27,1.50,1.54)
                for k in range(5): B('Nickel',s*.8-.012,s*.8+.012,-.3455,-.34,.36+k*.36,.39+k*.36)
                with at((0,.325,1.06),(0,s*.88,0)): B('Steel',-1.02,1.02,-.006+.007*s,.006+.007*s,-.022,.022)
            for j in range(4):
                h=.19+.53*j; B('Panel',-.76,.76,-.334,.312,h-.05,h); B('Brand',-.758,.758,-.352,-.334,h-.062,h+.004,.004)
                B('Steel',-.76,.76,.30,.313,h+.0,h+.05)
                for s in(-1,1): B('Panel',s*.38-.10,s*.38+.10,-.357,-.351,h-.048,h-.010); B('Orange',s*.38-.09,s*.38-.06,-.3585,-.3565,h-.043,h-.015)
            m=state['m'].copy()
            for n in range(8): o.append([*P3(m,((n%2-.5)*.76,0,.19+.53*LEVELS[n//2]))])
    solid(g,4.75,25,.7,3.5,2.15)
    ANCH[g]=dict(slots=o,slotSize=[.68,.76,.46],slotPitch=.76,levelPitch=.53,modulePitch=1.8,rack=[4.75,24.1,.03,90],note='slots in der Reihenfolge der Plaetze 1 bis 16 aus wm02-quad.luau, Punkt = Auflage Mitte')
def rack():
    "Standard bay for three pallets side by side. Local: x along the wall, front -y."
    g='H2Rack'; group(g); T=.60; Z=YARD
    with at((37.2,23.5,0),(0,0,math.pi/2)):
        for s in(-1,1):
            X=s*1.43
            for y in(-.50,.50):
                B('Brand',X-.045,X+.045,y-.045,y+.045,Z+.01,2.52+(-.0 if y<0 else -.16)); B('Steel',X-.09,X+.09,y-.09,y+.09,Z,Z+.025)
                for k in range(6): B('Seal',X-.012,X+.012,y-.0475,y-.044,.78+k*.26,.83+k*.26) if y<0 else None
            for z0,z1 in((.18,.18),(.18,.95),(.95,1.72),(1.72,1.72)): C('Steel',(X,-.46,z0 if (z0!=.95) else 1.72),(X,.46,z1 if z0!=.95 else .95),.022,6)
            C('Steel',(X,-.46,2.25),(X,.46,2.25),.022,6)
            # impact guard at the drive side
            B('Orange',X-.075,X+.075,-.66,-.60,Z+.003,.46,.012); B('Seal',X-.077,X+.077,-.663,-.62,.14,.20); B('Seal',X-.077,X+.077,-.663,-.62,.30,.36); B('Orange',X-.05,X+.05,-.61,-.53,Z+.003,.09)
        for y in(-.50,.50):
            B('Orange',-1.39,1.39,y-.028,y+.028,T-.13,T-.012,.006)
            for s in(-1,1): B('Steel',s*1.392-.012,s*1.392+.012,y-.05,y+.05,T-.17,T+.02)
        for i in(-1,0,1):
            for e in(-.27,.27): B('Nickel',i*.9+e-.045,i*.9+e+.045,-.53,.53,T-.03,T)
            for k in range(i+2): u=i*.9+(k-(i+1)/2)*.075; B('Panel',u-.024,u+.024,-.5335,-.527,T-.095,T-.047)
            for e in(-.43,.43): B('Steel',i*.9+e-.012,i*.9+e+.012,.622,.645,T-.05,1.78)
        for z in(T+.05,1.20,1.76): B('Steel',-1.40,1.40,.606,.636,z-.02,z+.02)
        for s in(-1,1): B('Steel',s*1.43-.03,s*1.43+.03,.50,.64,1.17,1.23); B('Steel',s*1.43-.03,s*1.43+.03,.50,.64,.62,.68); B('Steel',s*1.43-.03,s*1.43+.03,.50,.64,1.73,1.79)
        # low cross brace behind the empty floor zone
        for s in(-1,1):
            with at((0,.52,.31),(0,s*.145,0)): B('Steel',-1.40,1.40,-.008+.010*s,.008+.010*s,-.02,.02)
        # weather roof, falls towards the wall
        fz=lambda y:2.42-.16*y
        prism('Brand',[(-.68,fz(-.68)+.10),(.74,fz(.74)+.10),(.74,fz(.74)+.16),(-.68,fz(-.68)+.16)],-1.60,1.60,'yz')
        for i in range(9): x=-1.52+i*.38; prism('Panel',[(-.66,fz(-.66)+.155),(.72,fz(.72)+.155),(.72,fz(.72)+.185),(-.66,fz(-.66)+.185)],x-.05,x+.05,'yz')
        for y in(-.50,.50): B('Steel',-1.56,1.56,y-.035,y+.035,fz(y)+.0,fz(y)+.10)
        B('Steel',-1.62,1.62,-.71,-.67,fz(-.68)+.05,fz(-.68)+.20); B('Orange',-1.45,1.45,-.716,-.708,fz(-.68)+.09,fz(-.68)+.15)
        ANCH[g]=dict(pallets=[P3(state['m'],(i*.9,0,T)) for i in(-1,0,1)],palletSize=[1.2,.8,.144],loadHeight=1.0,clearHeight=1.62,insert='-x',note='Mitte der Palettenunterseite, lange Seite entlang x')
    solid(g,37.2,23.5,1.15,3.0,.60); solid(g,37.2,23.5,1.42,3.24,.40,2.38)
    for y in(22.07,24.93): solid(g,37.2,y,1.15,.12,2.4)
    solid(g,36.58,23.5,.05,2.8,1.2,.6)
def forks(k,y0,y1,top,w=.17,gap=.105,tip=True):
    for s in(-1,1):
        x=s*(gap+w/2)
        prism(k,[(y0,top-.012),(y0,top-.035),(y0+.16,top-.055),(y1,top-.06),(y1,top),(y0+.05,top)],x-w/2,x+w/2,'yz')
        for a in(-.035,.035): pass
        C('Seal',(x-.05,y0+.20,.034),(x+.05,y0+.20,.034),.034,10); B('Orange',x-w/2+.02,x+w/2-.02,y0+.10,y0+.16,top-.001,top+.0015)
def hand():
    g='H2Jack0'; group(g); FRAME[g]='local'; top=.095
    forks('Brand',-.88,.34,top)
    # frame head, pump, wheels
    prism('Brand',[(.26,.06),(.46,.06),(.46,.30),(.40,.42),(.33,.42),(.26,.16)],-.283,.283,'yz'); B('Steel',-.20,.20,.455,.47,.12,.27); B('Orange',-.13,.13,.468,.474,.17,.22)
    C('Steel',(0,.55,.10),(0,.55,.36),.075,12); C('Nickel',(0,.55,.36),(0,.55,.50),.032,10); B('Steel',-.05,.05,.40,.56,.36,.42); B('Steel',-.05,.05,.44,.54,.12,.18)
    for s in(-1,1): C('Seal',(s*.05,.57,.09),(s*.12,.57,.09),.09,16); C('Nickel',(s*.118,.57,.09),(s*.126,.57,.09),.045,10)
    C('Steel',(-.05,.57,.09),(.05,.57,.09),.028,8)
    a,b=V((0,.58,.40)),V((0,.80,.86)); C('Steel',a,b,.026,10); C('Steel',(-.07,.58,.41),(.07,.58,.41),.042,10); C('Brand',a.lerp(b,.42),a.lerp(b,.86),.034,10)
    up=(b-a).normalized(); q=lambda x,h: V((x,b.y+up.y*h,b.z+up.z*h))
    tube('Steel',[q(0,-.02),q(-.19,.07),q(-.225,.13),q(-.19,.20),q(.19,.20),q(.225,.13),q(.19,.07),q(0,-.02)],.017,8,.03,2)
    for s in(-1,1): C('Seal',q(s*.075,.20),q(s*.185,.20),.026,10)
    box('Orange',q(0,.20),(.09,.05,.045),.008); tube('Nickel',[q(.03,.20),q(.05,.12),q(.05,.07)],.007,6)
    G=[q(s*.13,.20) for s in(-1,1)]
    solid(g,0,-.12,.56,1.60,.45); 
    ANCH[g]=dict(grips=[[round(v,4) for v in c] for c in G],driver=[0,1.42,0],load=[0,-.42,top],loadArea=[.55,1.0],note='Fahrer schaut nach -y, geht hinter der Deichsel')
def electric():
    g='H2Jack1'; group(g); FRAME[g]='local'; top=.10
    forks('Steel',-1.12,-.02,top,.18,.10)
    # load guard, body with sloping hood, bumper
    B('Steel',-.33,.33,-.05,.0,.05,.62,.008)
    for x in(-.24,-.08,.08,.24): B('Steel',x-.015,x+.015,-.045,-.015,.60,1.03)
    B('Steel',-.33,.33,-.05,-.01,1.02,1.065,.006)
    prism('Brand',[(0,.10),(.46,.10),(.46,.74),(.38,.84),(.05,.84),(0,.78)],-.36,.36,'yz',.018,1); B('Seal',-.375,.375,.01,.47,.045,.14,.008)
    B('Panel',-.362,.362,.09,.36,.36,.62,.004); 
    for s in(-1,1): 
        for k in range(3): B('Steel',s*.366-.004,s*.366+.002,.13,.32,.42+k*.055,.445+k*.055)
        C('Seal',(s*.20,.25,.075),(s*.30,.25,.075),.075,14); C('Seal',(s*.33,.86,.055),(s*.27,.86,.055),.055,12)
    B('Orange',-.30,.30,.455,.468,.62,.68)
    # console and tiller with two grips
    prism('Steel',[(.12,.83),(.34,.83),(.40,1.06),(.34,1.10),(.22,1.08)],-.21,.21,'yz',.008,1)
    with at((0,.338,.985),(math.radians(-15),0,0)): pass
    with at((0,.285,1.095),(math.radians(-13),0,0)): box('Screen',(-.05,0,.004),(.20,.085,.012),0); box('Orange',(.115,0,.012),(.06,.06,.024),0)
    C('Steel',(0,.36,1.04),(0,.475,1.10),.026,10)
    tube('Steel',[(-.27,.50,1.02),(-.27,.49,1.12),(.27,.49,1.12),(.27,.50,1.02)],.017,8,.05,2); B('Steel',-.05,.05,.455,.52,1.08,1.145,.008)
    for s in(-1,1): C('Seal',(s*.10,.49,1.12),(s*.215,.49,1.12),.026,10); B('Orange',*sorted((s*.055,s*.085)),.48,.525,1.13,1.155)
    # rider platform with side guards
    B('Steel',-.34,.34,.46,1.04,.095,.135,.006); B('Seal',-.30,.30,.50,1.01,.13,.147,.003); B('Orange',-.33,.33,1.03,1.05,.07,.14,.004)
    for s in(-1,1): tube('Brand',[(s*.335,.44,.70),(s*.345,.92,.70),(s*.345,.98,.62),(s*.345,.98,.12)],.022,8,.08,2); B('Panel',s*.345-.008,s*.345+.008,.62,.90,.36,.56,.004); B('Brand',s*.345-.012,s*.345+.012,.47,.97,.44,.48)
    # beacon
    C('Steel',(-.27,.12,.835),(-.27,.12,.87),.045,12); C('LampY',(-.27,.12,.871),(-.27,.12,.945),.036,12,.028); C('Steel',(-.27,.12,.946),(-.27,.12,.956),.033,12)
    for s in(-1,1): B('Panel',*sorted((s*.22,s*.32)),-.056,-.049,.42,.50)
    solid(g,0,-.55,.60,1.14,.12); solid(g,0,.22,.76,.52,1.10); solid(g,0,.75,.72,.62,.145)
    ANCH[g]=dict(grips=[[s*.155,.49,1.12] for s in(-1,1)],driver=[0,.80,.147],load=[0,-.55,top],loadArea=[.56,1.0],note='Fahrer steht auf der Plattform und schaut nach -y')
def office():
    g='TOffice1'; group(g); y=1.9; R=random.Random(2)
    # second monitor, turned towards the chair
    with at((-7.755,2.60,0),(0,0,math.radians(-20))):
        B('Steel',.01,.17,-.13,.10,.7755,.79); B('Steel',.055,.10,-.03,.03,.785,1.0); B('Steel',.02,.07,-.31,.31,.90,1.32); B('Screen',.013,.024,-.285,.285,.925,1.295)
        for i,c in enumerate(('Brand','Brand','Orange','Panel')): B(c,.007,.016,.05,.05+(.20,.12,.17,.08)[i],1.20-i*.075,1.235-i*.075); pass
        for i,h in enumerate((.09,.14,.11,.20,.24)): B('Orange' if i==4 else 'Panel',.007,.016,-.03-i*.05,-.002-i*.05,.965,.965+h)
    # two filing cabinets beside the desk
    for k,y0 in enumerate((2.98,3.50)):
        a,b=y0,y0+.50; B('Steel',-7.88,-7.32,a+.02,b-.02,FL,.08); B('Panel',-7.90,-7.31,a,b,.07,1.20)
        for i in range(4): B('Brand' if (i+k)%4!=3 else 'Orange',-7.925,-7.895,a+.02,b-.02,.095+i*.275,.350+i*.275); B('Steel',-7.945,-7.92,a+.17,b-.17,.255+i*.275,.28+i*.275)
    u=3.03
    for i in range(5): w=(.07,.055,.08,.06,.07,.055,.075)[i]; h=(.24,.21,.24,.22,.24,.20,.23)[i]; B(('Brand','Orange','Panel','Brand','Steel','Orange','Brand')[i],-7.74,-7.50,u,u+w,1.199,1.199+h); B('Panel' if i not in(2,) else 'Steel',-7.744,-7.738,u+.015,u+w-.015,1.30,1.36); u+=w+.004
    B('Steel',-7.75,-7.49,u+.002,u+.014,1.199,1.36)
    C('Panel',(-7.6,3.80,1.199),(-7.6,3.80,1.31),.055,10,.075); C('Seal',(-7.6,3.80,1.305),(-7.6,3.80,1.313),.066,10)
    COL['Leaf']='4b7a42'
    for i in range(5): t=i*math.tau/5; r=.13 if i%2 else .08; C('Leaf',(-7.6+.02*math.cos(t),3.80+.02*math.sin(t),1.31),(-7.6+r*math.cos(t),3.80+r*math.sin(t),1.50 if i%2 else 1.56),.024,4,.004)
    # large board on stand-offs in front of the small one
    x=-7.415; a,b,z0,z1=.10,3.70,1.46,2.98
    for yy in(.45,3.30):
        for z in(1.62,2.78): B('Steel',x-.02,-7.243,yy-.04,yy+.04,z-.04,z+.04)
    B('Steel',x-.045,x,a,b,z0,z1,.008); B('Panel',x-.053,x-.040,a+.05,b-.05,z0+.05,z1-.05); f0,f1=x-.060,x-.050
    def f(c,p0,p1,q0,q1,d=0):
        bm=bmesh.new(); vs=[bm.verts.new(v) for v in((f1,b-p1,z0+q0),(f1,b-p0,z0+q0),(f1,b-p0,z0+q1),(f1,b-p1,z0+q1),(f0-d,b-p1,z0+q0),(f0-d,b-p0,z0+q0),(f0-d,b-p0,z0+q1),(f0-d,b-p1,z0+q1))]
        for q in((4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)): bm.faces.new([vs[i] for i in q])
        put(c,bm)
    def dot(c,p,q,r):
        bm=bmesh.new(); R=[[bm.verts.new((X,b-p+r*math.cos(t),z0+q+r*math.sin(t))) for t in [math.pi*(i+.5)/4 for i in range(8)]] for X in(f1,f0-.004)]; bm.faces.new(R[1]); [bm.faces.new((R[0][i],R[0][(i+1)%8],R[1][(i+1)%8],R[1][i])) for i in range(8)]; put(c,bm)
   # p from the left edge as seen, q up
    # goods with revenue bars: stool, chair, table, cabinet
    def icon(k,cx,cz):
        I=lambda c,p0,p1,q0,q1,d=0: f(c,cx+p0,cx+p1,cz+q0,cz+q1,d)
        if k==0: I('Steel',-.10,.10,.12,.15); I('Steel',-.085,-.06,0,.12); I('Steel',.06,.085,0,.12)
        if k==1: I('Steel',-.09,.09,.11,.14); I('Steel',-.09,-.065,0,.11); I('Steel',.065,.09,0,.11); I('Steel',.065,.09,.14,.27)
        if k==2: I('Steel',-.13,.13,.15,.185); I('Steel',-.11,-.085,0,.15); I('Steel',.085,.11,0,.15)
        if k==3: I('Steel',-.10,-.008,.02,.27); I('Steel',.008,.10,.02,.27); I('Panel',-.035,-.022,.12,.18,.002); I('Panel',.022,.035,.12,.18,.002)
    for i,h in enumerate((.42,.60,.78,.98)): cx=.32+i*.40; icon(i,cx,.13); f('Orange' if i==3 else 'Brand',cx-.12,cx+.12,.46,.46+h*.88)
    f('Steel',.14,1.72,.43,.455); f('Steel',1.86,1.875,.14,1.38)
    # state of both lines: five machines each, crew below
    for r,q in enumerate((1.16,.86)):
        f('Brand',2.02,2.18,q-.03,q+.13); [f('Panel',2.05+.07*k,2.08+.07*k,q+.01,q+.09,.002) for k in range(r+1)]
        f('Steel',2.24,3.40,q+.04,q+.06,-.003)
        for k in range(5): c='LampY' if (r,k)==(1,3) else 'LampG'; dot(c,2.36+k*.235,q+.05,.052)
    for k in range(4):
        cx=2.14+k*.36; dot('Brand' if k<3 else 'Orange',cx,.50,.045); f('Brand' if k<3 else 'Orange',cx-.07,cx+.07,.32,.44); f('Steel',cx-.12,cx+.12,.21,.24); f('LampG' if k!=2 else 'LampY',cx-.123,cx+(.10,.04,-.03,.07)[k],.205,.245,.002)
    solid(g,-7.62,3.49,.62,1.02,1.44)
    ANCH[g]=dict(board=[round(x-.062,3),round((a+b)/2,3),round((z0+z1)/2,3)],boardSize=[round(b-a-.1,3),round(z1-z0-.1,3)],boardFacing='-x',note='Tafel haengt vor der Tafel von TOffice0 und verdeckt sie')
def build():
    for f in(shelf,rack,hand,electric,office): f()

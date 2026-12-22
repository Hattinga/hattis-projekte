"""H3Front and H3Right. front() is the code of ../hall2/hall.py with another symbol, moved to hall 3."""
from common import *
src=(ME.parent/'hall2'/'hall.py').read_text(encoding='utf8')
a=src.index("        S(PAN,-.66,.66,6.62,6.74)"); b=src.index("        ext(g,STE,[(-11.7,4.66)",a)
SOFA='''        S(PAN,-.76,.76,5.90,6.44); S(PAN,-.76,-.03,5.50,5.84); S(PAN,.03,.76,5.50,5.84); S(PAN,-.76,.76,5.28,5.44)
        for s in(-1,1): S(PAN,*sorted((s*.82,s*1.10)),5.28,6.10); S(PAN,*sorted((s*.88,s*1.02)),5.12,5.28)
'''
h2={'__name__':'h2hall'}; exec(compile(src[:a]+SOFA+src[b:],'hall2/hall.py','exec'),h2)
wall,SY,rim,windows,grid,pane,thin,bx,ext,fr,cb,rod,loft_,lathe_=[h2[k] for k in 'wall SY rim windows grid pane thin bx ext fr cb rod loft_ lathe_'.split()]
HATCH=sorted(y+s for y in(8.8,12.2) for _,s in LINES.values())
def build():
    with ren('H2Front','H3Front',DX): h2['front']()
    COLL['H3Front']=[[round(r[0]+DX,3),*r[1:]] for r in COLL.pop('H2Front')]
    g='H3Right'
    with p.frame(lambda u,w,z:(35.88+DX+w,u,z)):
        wall(g,SY,19,39,('win',)*4,(0,4))
        for y in(19.64,38.36):
            rod(g,ZIN,(y,.32,.2),(y,.32,5.45),.078,8); fr(g,ZIN,y-.2,y+.2,.18,.67,5.45,5.84,.05,'z0'); rod(g,ZIN,(y,.32,.24),(y,.54,.05),.078,6)
            for h in(.75,2.65,5.1): bx(g,STE,y-.11,y+.11,.12,.42,h-.035,h+.035)
        # brace starts above the hatches (H2Right: 0.5, that crosses the hatch at y 23.2)
        for z0,z1 in((1.98,5.7),(5.7,1.98)): rod(g,STE,(SY[0]+.14,-.17,z0),(SY[1]-.1,-.17,z1),.028,4)
        # collar around each hatch. The hatch itself comes with the line, the wall behind stays closed as in H2Right
        for y in HATCH:
            for w0,w1 in((.10,.155),(-.145,-.09)): rim(g,STE,y-.61,y+.61,.61,1.77,.055,w0,w1)
    solid(g,35.88+DX,29,.29,20,5.96)
    ANCH['H3Front']=dict(opening=[12+DX,19.4,.025,5.0,4.48]); ANCH[g]=dict(hatches=[[35.88+DX,y,.9] for y in HATCH],hatchSize=[.8,.70],lines=['Vitrine ein','Vitrine aus','Sofa ein','Sofa aus'],note='Luke = Rahmen in der Wand, Flaeche bleibt geschlossen. Blende und Streifen gehoeren zu TSaw0 und TPack0')

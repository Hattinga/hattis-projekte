"""H4Front and H4Right: code of ../hall3/hall.py with a bed on the sign, built at hall 2 and moved to hall 4."""
from common import *
import common
src=(ME.parent/'hall3'/'hall.py').read_text(encoding='utf8')
BED='''        S(PAN,-1.08,-.90,5.26,6.68); S(PAN,.90,1.08,5.26,6.18); S(PAN,-.87,.87,5.46,5.74)
        S(PAN,-.80,-.42,5.81,6.03); S(PAN,-.30,.87,5.81,6.17)
'''
a=src.index("SOFA='''")+8; b=src.index("'''",a); src=src[:a]+BED+src[b:]
h3={'__name__':'h3hall','__file__':str(ME.parent/'hall3'/'hall.py')}
common.DX=0; common.LINES={'Bett':(0,23.2),'Kommode':(0,14.4)}   # hall3/hall.py takes both from common: here in the place of hall 2
exec(compile(src,'hall3/hall.py','exec'),h3); common.LINES=LINES
def build():
    dx,dy=SHIFT
    with p.frame(lambda x,y,z:(x+dx,y+dy,z),lambda g:g.replace('H3','H4')): h3['build']()
    for g in('H4Front','H4Right'):
        COLL[g]=[[round(r[0]+dx,3),round(r[1]+dy,3),*r[2:]] for r in COLL.pop(g.replace('4','3'))]; ANCH[g]=ANCH.pop(g.replace('4','3'))
    f=ANCH['H4Front']['opening']; f[1]=round(f[1]+dy,3)
    h=ANCH['H4Right']; h['hatches']=[[x+dx,round(y+dy,3),z] for x,y,z in h['hatches']]; h['lines']=['Kommode ein','Kommode aus','Bett ein','Bett aus']

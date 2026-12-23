"""bash run.sh view.py -- [name ...]   Hall 4 with yard, halls 1 and 2, storage, both moved lines, trucks and forklift. shot() is the code of ../hall3/view.py."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
src=(ME.parent/'hall3'/'view.py').read_text(encoding='utf8')
MAN=json.loads((ME/'manifest.json').read_text(encoding='utf8')); A=MAN['anchors']; ALL=list(MAN['groups']); R_=A['route']
i=src.index('OLD=['); exec(src[i:src.index('\n',i)])
SH={ # camera, target, lens, groups, extras (h hall 2 parts for hall 4, l lines, 1 hall 1, y yard, 2 hall 2, z storage, t truck, p pallets, f forklift, w way), figures, area lights
'hof':((56,-52,34),(20,0,0),26,ALL,'hly12ztpfw',[],0),
'halle4':((1,-26,9),(17,-4,3),20,ALL,'hly2',[(9,-13)],0),
'tor4':((16.5,-15.8,2.0),(12,-8,3.4),20,ALL,'hly',[(13.7,-11)],0),
'halle4-rechts':((52,-13,7.5),(36,4,1.4),22,ALL,'hly2pft',[(41,1)],0),
'gasse':((43.5,-14.5,3.2),(22,-10,1.2),20,ALL,'hlyzfw',[(30,-10.4)],0),
'ladestrasse':((44.6,-12.5,2.6),(38.6,3,1.4),20,ALL,'hly2ptw',[(40.8,-1.6)],0),
'innen4':((7.5,-6.2,2.2),(29,4,1.3),16,ALL,'hly',[(11,-6.4)],3)}
s=src[src.index('def shot(name):'):src.index("OUT=Path(")]
for a,b in((s[s.index("H=load('Hall3'"):s.index("    if 'y' in ex:")],"""H=load('Hall4',lambda g:g in show)
    if 'h' in ex: load('Hall2',lambda g:g in REUSE,T(*SHIFT))
    if '2' in ex: load('Hall2',lambda g:g[:2]=='H2' and 'Jack' not in g); load('Auto',lambda g:g not in('TLink0','TOffice0'),T(43,23.2))
    if 'z' in ex: load('Hall3',lambda g:g[0]=='Z')
    if 'l' in ex:
        for q in LINES.values(): load('Auto',lambda g:g not in('TLink0','TOffice0'),T(*q))
"""),
 (s[s.index("    if 't' in ex:"):s.index("    if 'p' in ex:")],"""    if 't' in ex: load('TruckBig',lambda g:True,T(45.1,22,.022))
    if 'f' in ex:
        for q in((25,ALLEY,.022,-math.pi/2),) if name=='gasse' else ((*R_['stops']['Bett Einlauf']['lift'],.022,math.pi/2),): load('Lift',lambda g:True,T(*q))
    if 'w' in ex:       # way of the forklift as a thin strip, only in the pictures
        m_=bpy.data.materials.new('Way'); m_.use_nodes=True; next(x for x in m_.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(.9,.02,.02,1)
        W_=[*R_['points'],[LANE,10.6]]; Q_=[(W_[i],W_[i+1]) for i in range(len(W_)-1)]+[([LANE,q['lift'][1]],q['lift']) for q in R_['stops'].values()]; vs=[]; fs=[]
        for a_,b_ in Q_: d_=(V(b_)-V(a_)).normalized()*.07; n_=len(vs); vs+=[(q[0]+k*d_[1],q[1]-k*d_[0],.06) for q in(a_,b_) for k in(-1,1)]; fs.append((n_,n_+1,n_+3,n_+2))
        me=bpy.data.meshes.new('Way'); me.from_pydata(vs,[],fs); me.materials.append(m_); s.collection.objects.link(bpy.data.objects.new('Way',me))
"""),
 (s[s.index("        for i,q in enumerate(A['ZRack']"):s.index("        for o in large+pal: o.hide_render=True")],"""        for n_,q in R_['stops'].items():
            x,y,z=q['pallet']
            if 'Fertig' in n_: full(x,y,z,0,16 if 'Bett' in n_ else 10)
"""),
 ("((-33,26),(-23,26),(-13,26)) if inner==3 else ((16,-20.5),(24,-20.5),(32,-20.5))","((10,-1),(20,-1),(30,-1))"),
 ("('halle3-rechts','palettierer','hochband')","('halle4-rechts','ladestrasse')")):
    assert a in s,a[:50]; s=s.replace(a,b)
exec(compile(s,'hall3/view.py','exec')); OUT=ME/'views'
a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
[shot(n) for n in a or SH]

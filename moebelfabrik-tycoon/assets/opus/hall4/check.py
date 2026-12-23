"""bash run.sh check.py -- <halle|fahrt|lkw>   parts, can run side by side.   -- fertig   joins them into check.json.
Loader, overlap, forklift pose and truck search are the code of ../hall3/check.py."""
import sys,os,textwrap; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import tempfile,heapq
src=(ME.parent/'hall3'/'check.py').read_text(encoding='utf8')
def part_of(a,b): i=src.index(a); return src[i:src.index(b,i)]
part=sys.argv[sys.argv.index('--')+1]; TMP=Path(tempfile.gettempdir()); res=[]; info={}
m=json.loads((ME/'manifest.json').read_text(encoding='utf8')); A=m['anchors']; assert hashlib.sha256((UP/'OP_Hall4.glb').read_bytes()).hexdigest()==m['sha256']
if part=='fertig':
    out={}
    for k in('halle','fahrt','lkw'):
        d=json.loads((TMP/f'hall4-{k}.json').read_text(encoding='utf8')); assert d['sha256']==m['sha256'],k+' ist veraltet'; res+=d['results']; out.update(d['info'])
    bad=[r for r in res if r['hits']]; (ME/'check.json').write_text(json.dumps(dict(sha256=m['sha256'],errors=len(bad),checks=len(res),info=out,results=res),indent=0,ensure_ascii=False),encoding='utf8'); print('# Pruefungen',len(res),'Fehler',len(bad),bad[:20]); sys.exit()
exec(part_of('bpy.ops.wm.read_factory_settings',"load('','Hall3')"))
load('','Hall4'); MY=list(G); PI=math.pi; SK=lambda g:g not in('TLink0','TOffice0'); DY=SHIFT[1]
exec(part_of('def plot():','HI=1.55'))
plot(); [bpy.data.objects.remove(o) for o in G.pop('Plot Plants')]; cars();      # OP_Plants replaces these beds in the game
load('H2','Hall2',keep=lambda g:g[:2]=='H2' and 'Jack' not in g); load('H4','Hall2',T(*SHIFT),lambda g:g in REUSE); load('Lager','Hall3',keep=lambda g:g[0]=='Z')
for n,q in LINES.items(): load(n,'Auto',T(*q),SK)
load('Schrank','Auto',T(43,23.2),SK)      # line of hall 2
line=[k for k in G if k.split()[0] in LINES]; reuse=[k for k in G if k[:3]=='H4 ']; old=[k for k in G if k not in MY+line+reuse]
if part=='halle':
    load('Alt','Hall2',T(*SHIFT),lambda g:g in('H2Front','H2Right')); twin=dict(H4Front='Alt H2Front',H4Right='Alt H2Right'); load('Jack','Hall2',T(7.5,1,.025),lambda g:g=='H2Jack0')
    # new parts, reused parts and lines against each other and everything that is there
    for a in MY:
        for b in old+line+reuse:
            if b=='H4 H2Base': continue
            cut(a,b,base=len(tr(twin[a]).overlap(tr(b))) if b in reuse else 0)
    cut(*MY,base=len(tr('Alt H2Front').overlap(tr('Alt H2Right'))))
    for a in reuse+line:
        for b in old: 
            if b!='Plot Lines' or a in line: cut(a,b)
    for a in reuse:
        for b in line: cut(a,b,.06 if a=='H4 H2Base' else None)
    for a in[k for k in line if k[:4]=='Bett']:
        for b in[k for k in line if k[:4]!='Bett']: cut(a,b)
    for b in line+['H4 H2Shelf']: cut('Jack H2Jack0',b)
    # yard lines below hall 4: none may end under the floor
    P=pts('Plot Lines'); lo,hi=np.array((4,-8)),np.array((36,12)); rec('Hoflinien unter Halle 4',sum(any(((P_:=np.array([o.data.vertices[i].co[:2] for i in f.vertices])).max(0)>lo)&(P_.min(0)<hi)) and all((P_.max(0)>lo)&(P_.min(0)<hi)) for o in G['Plot Lines'] for f in o.data.polygons))
    hid={}; 
    for o in G['Plot Lines']:
        for f in o.data.polygons:
            q=np.array([o.data.vertices[i].co[:] for i in f.vertices])
            if q[:,2].min()>.033 and (q.max(0)[:2]>(11,-27)).all() and (q.min(0)[:2]<(37,-14)).all(): hid.setdefault(o.name.split('.')[0],[]).append([*np.round(q.min(0)[:2],2).tolist(),*np.round(q.max(0)[:2],2).tolist()])
    info['Hoflinien im Lager [x0,y0,x1,y1]']=hid
    # same outer size and wall faces as the parts of hall 2 they replace
    for a,b in twin.items(): P,Q=pts(a),pts(b); d=max(np.abs(P.min(0)-Q.min(0)).max(),np.abs(P.max(0)-Q.max(0)).max()); rec(f'Aussenmass {a} wie {b}',d>1e-3,d)
    for x,y,dx in[(35.88,y,1) for y in(-7,-4.8,-2,1,4,7,10.5)]+[(x,-7.87,0) for x in(6,19,28,34)]:
        for z in(1.2,5.4):
            for s in(-1,1):
                o,d=V((x+s*1.2*dx,y+s*1.2*(1-dx),z)),V((-s*dx,-s*(1-dx),0)); p_,q_=[tr(t).ray_cast(o,d)[0] for t in(('H4Right','Alt H2Right') if dx else ('H4Front','Alt H2Front'))]; rec(f'Wandflaeche {x} {y} {z} {s}',p_ is None or q_ is None or (p_-q_).length>.002,(p_,q_))
    for x,y,_ in A['H4Right']['hatches']:
        for dy in(-.4,0,.4):
            for z in(.95,1.2,1.6):
                for x0,d,w in((34.5,1,35.76),(37.5,-1,36.01)): h=tr('H4Right').ray_cast(V((x0,y+dy,z)),V((d,0,0)))[0]; rec(f'Luke y{y} {dy} z{z} {"innen" if d>0 else "aussen"}',h is None or abs(h.x-w)>.012,h)
        free(f'Tunnel innen {y}',(9,35.6,y-.4,y+.4,.96,1.6),MY+reuse)
        rec(f'Rahmen aussen {y}',(h:=tr('H4Right').ray_cast(V((37.5,y+.58,1.2)),V((-1,0,0)))[0]) is None or abs(h.x-36.035)>.003,h)
    near=MY+reuse+line+old
    near=[k for k in near if k not in('Plot Yard',)]
    free('Tor Halle 4',(9.52,14.48,-10,-6.7,.05,4.46),near); free('Gang am Hallenregal 2,5 m',(5.15,7.65,-6.5,-.1,.05,2.4),near); free('Gang zwischen den Linien',(10,35,.7,3.9,.05,2.2),near); free('Quergang hinter dem Tor',(6,35,-7.0,-5.1,.05,2.2),near)
    free('Durchgang Halle 4 zu Halle 2',(4,36,12.6,17.2,.05,4.5),near); free('Gasse vor Halle 4',(11,45.3,-13.1,-9.4,.05,3.5),near); free('Lkw-Spur x 42,72 bis 45,4',(42.72,45.39,-30,17.4,.05,3.2),near)
    # flicker, colours, budget, floating pieces
    own={o.name:k for k,l in G.items() for o in l}; h=lambda n:n.split('.')[0][-6:]
    b=lib.flicker([o for k in MY+line+reuse+['Plot Yard','Plot Lines'] for o in G[k]]); b={k:v for k,v in b.items() if h(k[0])!=h(k[1]) and (own[k[0]] in MY or own[k[1]] in MY)}; rec('Flackern neue Teile',sum(map(len,b.values())),[(k,sorted(v)[:3]) for k,v in b.items()][:8])
    for g,l in m['groups'].items(): rec(f'Dreiecke {g}',l>2500)
    known={n.rsplit('_',1)[1].upper() for f in('hall2','auto','plot','r2vehicles') for q in (ME.parent/f).glob('*manifest*.json') for n in json.loads(q.read_text(encoding='utf8'))['objects']}
    new={n.rsplit('_',1)[1] for n in m['objects']}-known; rec('Farben aus dem Bestand',len(new),new)
    rec('Ein Material je Mesh',sum(len(o.data.materials)!=1 for g in MY for o in G[g])); rec('Kollision fehlt',len(set(m['groups'])-set(m['collision'])))
    body=part_of("        lo=[];hi=[];nm=[]","\n(TMP/"); n,gs='Halle',MY; exec(textwrap.dedent(body))
if part=='fahrt':
    skip=('Plot Yard','Plot Lines','Lager ZBase','Lager ZRoof','Plot Roof','Plot Skylights','Plot Interior','H4 H2Base','H2 H2Base'); O=[k for k in G if k not in skip]; box_={k:(pts(k).min(0),pts(k).max(0)) for k in O}
    exec(textwrap.dedent(part_of('    def pose(x,y,a','    PI=math.pi; N_')).replace('cube(-.545,.545,-.88,.95,.12,2.55,X)','cube(-.545-PAD,.545+PAD,-.88-PAD,.95+PAD,.12,2.55,X)').replace('cube(-.43,.43,1.47,2.67,h+.03,h+1.48,X)','cube(-.43-PAD,.43+PAD,1.47,2.67+PAD,h+.03,h+1.48,X)'))
    PAD=0; face=lambda a,b: a+(b-a+PI)%(2*PI)-PI; cnt=0
    def trip(n,cs,dock_,load_,extra=()):
        "cs: corners from the storage aisle to the point behind the stop. Turns on the spot in every corner, like go() in wm02-lift.luau. Both directions"
        global cnt
        x,y,z=dock_; W=PI/2; rows=[]; a=0
        for (x0,y0),(x1,y1) in zip(cs,cs[1:]): a=face(a,math.atan2(-(x1-x0),y1-y0)); rows+=[(x0,y0,a,load_,.3),(x1,y1,a,load_,.3)]
        rows+=[(*cs[-1],face(a,W),load_,.3)]; hi_=[(*cs[-1],W,load_,z+.17),(x,y,W,load_,z+.17)]; back=[]; a=W; r=cs[::-1]
        for (x0,y0),(x1,y1) in zip(r,r[1:]): a=face(a,math.atan2(-(x1-x0),y1-y0)); back+=[(x0,y0,a,load_,.3),(x1,y1,a,load_,.3)]
        for k,w in(('hin',rows),('einfahren',hi_),('zurueck',[(*cs[-1],W,load_,.3)]+back)): cnt+=way(f'{n} {k}, Last {load_}, Luft {PAD}',w,extra)
    R=A['route']
    for n,q in R['stops'].items():
        gone=[k for k in O if 'Magazin' in n and k==n.split()[0]+' TPallet0Supply']; [O.remove(k) for k in gone]      # the stack itself is what the fork goes under
        for load_ in(0,1): trip(n,q['way'][::-1],(*q['lift'],q['pallet'][2]),load_)
        O.extend(gone)
    rec('Fahren auf x 42,1 neben der Lkw-Spur',LANE+.545>TRUCK[0]); info['Stapler rechte Kante geradeaus']=round(LANE+.545,3)
    r_=lambda x: x+math.hypot(.43,2.67); rec('Warteplatz ausserhalb der Lkw-Spur',HOLD+2.67>TRUCK[0]); info['Last beim Drehen bis x']=dict(Ecke=round(r_(LANE),2),Ziel=round(LANE+math.hypot(.545,.88),2)); rec('Drehen vor dem Bordstein',r_(LANE)>TRUCK[1]-.3)
    # air: same way with a wider forklift and load, without driving in
    keep=res[:]; 
    for pad in(.10,.15,.20,.25,.30):
        PAD=pad; res=[]; cs=R['stops']['Bett Fertigpalette']['way'][::-1]
        import io,contextlib
        with contextlib.redirect_stdout(io.StringIO()):
            rw=[]; a=0
            for (x0,y0),(x1,y1) in zip(cs,cs[1:]): a=face(a,math.atan2(-(x1-x0),y1-y0)); rw+=[(x0,y0,a,1,.3),(x1,y1,a,1,.3)]
            way('Luft',rw[1:]); way('Luft',[(EXIT,ALLEY-1.6,0,1,.3),(EXIT,ALLEY,0,1,.3)])
        if any(r['hits'] for r in res): info['Luft unterwegs reicht nicht fuer']=pad; break
        info['Luft unterwegs mindestens']=pad
    PAD=0; res=[]
    # the measures of R401 and the present corner of the way to hall 3, for the report. Not counted as errors
    def probe(n,rows):
        global res
        res=[]; way(n,rows); info['Vergleich '+n]=int(sum(r['hits'] for r in res)); res=[]
    N,W,E=0,PI/2,-PI/2
    probe('R401 Ecke 14,05/-11',[(14.05,-14,N,1,.3),(14.05,-11,N,1,.3),(14.05,-11,E,1,.3)]); probe('Spiel heute Ecke 14,2/-12 nach links',[(EXIT,-14,N,1,.3),(EXIT,-12,N,1,.3),(EXIT,-12,W,1,.3)]); probe('Ecke 14,2/-12,3 nach links',[(EXIT,-14,N,1,.3),(EXIT,ALLEY,N,1,.3),(EXIT,ALLEY,W,1,.3),(1.5,ALLEY,W,1,.3)])
    for x in(41.7,42.0): probe(f'Drehen auf x {x} am Einlauf',[(x,3.1,N,1,.3),(x,3.1,W,1,.3),(x,3.1,PI,1,.3)])
    res=keep; info['Staplerstellungen']=cnt
if part=='lkw':
    keepG={k:v for k,v in G.items()}
    for k in list(G):
        if k.split()[0]=='Lager': G['Z'+k[7:]]=G.pop(k)      # names the search skips
    G['Plot Interior2']=[]; X=[k for k in G if k in('H4 H2Base','H4 H2Lights','H4 H2Roof','H2 H2Base','H2 H2Lights','H2 H2Roof')]
    for k in X: G.pop(k)
    code=textwrap.dedent(part_of('    # big truck as rectangle','    for n in(1,2):\n        cx,cy=DOCK[n]; e=road').replace('plot(); cars(); ','')); exec(code)
    P=(45.1,22); AIR=.15
    rec('Lkw passt durch das Hoftor',not ok(24,-44.5,U))
    c_=Q[(np.abs(Q[:,0]-P[0])<HW)&(Q[:,1]>P[1]-FR)&(Q[:,1]<P[1]+BK)]; info['Unter dem Lkw am Platz']=[c_.min(0).tolist(),c_.max(0).tolist()] if len(c_) else None
    rec('Lkw steht frei am Platz, Front zur Strasse',len(c_))
    AIR=.10; bad=[round(float(y),1) for y in np.arange(-30,40,.25) if not ok(44.02,y,U)]; rec('Lkw-Spur Mitte x 44,02 von y -30 bis 40 frei',len(bad),bad[:5])
    def rect(x,y,a,q):
        u=np.linspace(q[0],q[1],25); w=np.linspace(q[2],q[3],50); B=np.array([(i,j) for i in u for j in(q[2],q[3])]+[(i,j) for i in(q[0],q[1]) for j in w]); c,s=math.cos(a),math.sin(a); return B@np.array([[c,s],[-s,c]])+(x,y)
    L_=lambda x,y,a: np.concatenate([rect(x,y,a,(-.545,.545,-.88,.95)),rect(x,y,a,(-.43,.43,1.47,2.67))])
    for n,ex in(('Stapler faehrt auf x 42,1',np.concatenate([L_(LANE,y,0) for y in np.arange(-12,11,2)])),('Stapler wartet vor der Ecke',L_(HOLD,ALLEY,-U)),('Stapler steht am Einlauf',L_(40.27,3.1,U))):
        bad=[round(float(y),1) for y in np.arange(-20,17,.25) if not ok(44.02,y,U,ex)]; rec('Lkw daneben, '+n,len(bad),bad[:5])
    AIR=.15; dock_=np.concatenate([L_(*q['lift'],U) for q in A['route']['stops'].values()])      # forklift at any stop
    # same search as hall 3 on a raster of 0.1 m (fast), the found way is tested again with the exact test
    exact=ok; keep_=lambda r:r and {k:r[k] for k in('laenge','wechsel','weg')}
    def raster(q): O_=np.zeros((1240,1240),bool); i=np.floor((q+62)*10).astype(int); i=i[((i>=0)&(i<1240)).all(1)]; O_[i[:,0],i[:,1]]=True; return O_
    u,w=[k.ravel() for k in np.meshgrid(np.arange(-BK-AIR,FR+AIR+.09,.1),np.linspace(-HW-AIR,HW+AIR,30))]; RA=raster(np.concatenate([Q,dock_]))
    def ok(x,y,a,extra=None):
        c,s_=math.cos(a),math.sin(a); return not RA[((x+u*c-w*s_+62)*10).astype(int),((y+u*s_+w*c+62)*10).astype(int)].any()
    def trial(n,starts,goal,h):
        global AIR
        r=search(starts,goal,h,None,120000); info[n]=keep_(r); AIR=.08; bad=[q for q in(r['weg'] if r else[]) if not exact(*q[:3],dock_)]; AIR=.15; rec(n,r is None or len(bad),bad[:3]); return r
    goal=lambda s: math.hypot(s[0]-P[0],s[1]-P[1])<2 and min(ang(s[2],U),ang(s[2],-U))<.4
    r=trial('Lkw zum Parkplatz bei Halle 2',IN,goal,H_(*P)); end=[tuple(r['weg'][-1][:3])]
    trial('Lkw vom Parkplatz zum Hoftor',end,OUT,H_(24,-50))
(TMP/f'hall4-{part}.json').write_text(json.dumps(dict(sha256=m['sha256'],results=res,info=info)),encoding='utf8'); print('#',part,'Pruefungen',len(res),'Fehler',sum(r['hits']>0 for r in res),{k:v if not isinstance(v,dict) else {a:b for a,b in v.items() if a!='weg'} for k,v in info.items()})

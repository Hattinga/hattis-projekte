"""bash run.sh check.py -- <halle|lager|fahrt|lkw|flackern>   parts, can run side by side.   -- fertig   joins them into check.json."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import tempfile,heapq
part=sys.argv[sys.argv.index('--')+1]; TMP=Path(tempfile.gettempdir()); res=[]; info={}
m=json.loads((ME/'manifest.json').read_text(encoding='utf8')); A=m['anchors']; assert hashlib.sha256((UP/'OP_Hall3.glb').read_bytes()).hexdigest()==m['sha256']
if part=='fertig':
    out={}
    for k in('halle','lager','fahrt','lkw','flackern'):
        d=json.loads((TMP/f'hall3-{k}.json').read_text(encoding='utf8')); assert d['sha256']==m['sha256'],k+' ist veraltet'; res+=d['results']; out.update(d['info'])
    bad=[r for r in res if r['hits']]; (ME/'check.json').write_text(json.dumps(dict(sha256=m['sha256'],errors=len(bad),checks=len(res),info=out,results=res),indent=0,ensure_ascii=False),encoding='utf8'); print('# Pruefungen',len(res),'Fehler',len(bad),bad[:20]); sys.exit()
bpy.ops.wm.read_factory_settings(use_empty=True); G={}
def load(tag,f,X=M.Identity(4),keep=lambda g:True):
    a=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(UP/f'OP_{f}.glb')); bpy.context.view_layer.update()
    for o in set(bpy.data.objects)-a:
        g=o.name.split('.')[0].rsplit('_',1)[0]
        if o.type!='MESH' or not keep(g): bpy.data.objects.remove(o); continue
        o.data.transform(X@o.matrix_world); o.matrix_world=M.Identity(4); G.setdefault((tag+' '+g).strip(),[]).append(o)
T=lambda x,y,z=0,t=0: M.Translation((x,y,z))@M.Rotation(t,4,'Z')
def pts(k): return np.array([v.co[:] for o in G[k] for v in o.data.vertices])
def rec(n,h,where=''):
    res.append(dict(check=n,hits=int(h))); 
    if h: print('  !',n,int(h),where)
trees={}
def tr(k):
    if k not in trees: trees[k]=tree(G[k])
    return trees[k]
def cut(a,b,low=None,base=0):
    if b=='Plot Yard':     # paving carries everything, only kerbs, pillars and the sign count
        if b+'+' not in trees: F=[[o.data.vertices[i].co for i in f.vertices] for o in G[b] for f in o.data.polygons]; F=[f for f in F if max(v.z for v in f)>.03 and max(abs(v.x) for v in f)<45.3 or min(v.y for v in f)<-43]; trees[b+'+']=BVHTree.FromPolygons([v for f in F for v in f],[(3*i,3*i+1,3*i+2) for i in range(len(F))])
        r=tr(a).overlap(trees[b+'+']); low=None
    else: r=tr(a).overlap(tr(b)); P=[p_ for o in G[a] for p_ in [[o.data.vertices[i].co for i in f.vertices] for f in o.data.polygons]]
    if low is not None: r=[(i,j) for i,j in r if max(v.z for v in P[i])>low]
    n=len(r); r=r if n>base*1.02 else []; rec(f'{a} / {b}'+(f' (Fuge wie Halle 2: {base})' if base else ''),len(r),[[round(c,2) for c in sum(P[i],V())/len(P[i])] for i,_ in r[:4]])
CF=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
def cube(x0,x1,y0,y1,z0,z1,X=None):
    v=[V((x,y,z)) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]; return BVHTree.FromPolygons([X@q for q in v] if X else v,CF)
def free(n,q,keys):
    k=cube(*q); lo,hi=np.array(q[0::2]),np.array(q[1::2])
    for g in keys: P=pts(g); rec(f'{n} / {g}',len(k.overlap(tr(g)))+int(((P>lo)&(P<hi)).all(1).sum()))
load('','Hall3'); MY=list(G); ZG=[g for g in MY if g[0]=='Z']; HG=[g for g in MY if g[0]!='Z']; REUSE=m['hall2Reuse']
def plot(): load('Plot','Plot',keep=lambda g:g not in('Button','Slat')); load('Beete','Plants')
def cars():
    for n,f,x,y,t in(('Quad','Quad2',0,0,0),('Pickup','Pickup',-30.5,-37.9,0),('Van','Van',-24.5,-37.9,0),('Truck','Truck',-.6,.5,0),('TruckBig','TruckBig',45.1,22,0)):
        load('Park '+n,f,T(x,y,.022,t))
HI=1.55       # hatch centre needs clear .91..1.6
if part=='halle':
    plot(); cars(); load('H2','Hall2',keep=lambda g:g[:2]=='H2' and 'Jack' not in g); load('H3','Hall2',T(DX,0),lambda g:g in REUSE); load('Jack','Hall2',T(7.5+DX,28,.025),lambda g:g=='H2Jack0')
    for n,q in LINES.items(): load(n,'Auto',T(*q),lambda g:g not in('TLink0','TOffice0'))
    line=[k for k in G if k.split()[0] in LINES]; reuse=[k for k in G if k[:3]=='H3 ']; gear=[g for g in HG if g[0]=='R']; shell=['H3Front','H3Right']
    load('Alt','Hall2',T(DX,0),lambda g:g in('H2Front','H2Right')); twin=dict(H3Front='Alt H2Front',H3Right='Alt H2Right')
    # 1 new parts against everything that is there
    for a in HG:
        for b in G:
            if b in MY or b in twin.values() or b.startswith('Plot') and a[0]=='H' and b in('Plot Yard',) or b=='H3 H2Base' and a in shell: continue
            if a in gear and b in('Plot Yard','Plot Lines'): cut(a,b,.06); continue      # feet stand 6 mm in the paving
            cut(a,b,base=len(tr(twin[a]).overlap(tr(b))) if a in twin and b in reuse else 0)
    for i,a in enumerate(gear):
        for b in gear[i+1:]: cut(a,b)
        for b in shell: 
            if a=='R3Link' and b=='H3Right': continue
            cut(a,b)
    r=[f for f in tr('R3Link').overlap(tr('H3Right'))]; info['R3Link in der Saeule']=len(r)
    # 2 reused parts of hall 2 against both lines. Floor marks lie under the machines: only parts above 0.06 count
    for a in reuse:
        for b in line: cut(a,b,.06 if a=='H3 H2Base' else None)
    for b in line+['H3 H2Shelf']: cut('Jack H2Jack0',b)
    # 3 joints: H3 parts sit on the same faces as the H2 parts they replace
    for a,b in(('H3Front','Alt H2Front'),('H3Right','Alt H2Right')): P,Q=pts(a),pts(b); d=max(np.abs(P.min(0)-Q.min(0)).max(),np.abs(P.max(0)-Q.max(0)).max()); rec(f'Aussenmass {a} wie {b}',d>1e-3,d)
    for x,y in[(x,y) for y in(20,22.2,25,28,31,34,37.5) for x in(-7.12,)]+[(x,19.13) for x in(-37,-24,-15,-9)]:
        for z in(1.2,5.4):
            for s in(-1,1):
                o,d=(V((x+s*1.2,y,z)),V((-s,0,0))) if x==-7.12 and y!=19.13 else (V((x,y+s*1.2,z)),V((0,-s,0))); k=('H3Right','Alt H2Right') if x==-7.12 else ('H3Front','Alt H2Front')
                p_,q_=[tr(t).ray_cast(o,d)[0] for t in k]; rec(f'Wandflaeche {x} {y} {z} {s}',p_ is None or q_ is None or (p_-q_).length>.002,(p_,q_))
    for hy in A['H3Right']['hatches']:
        y=hy[1]
        for dy in(-.4,0,.4):
            for z in(.95,1.2,1.6):
                for x,d,w in((-8.5,1,-7.24),(-5.5,-1,-6.99)): h=tr('H3Right').ray_cast(V((x,y+dy,z)),V((d,0,0)))[0]; rec(f'Luke y{y} {dy} z{z} {"innen" if d>0 else "aussen"}',h is None or abs(h.x-w)>.012,h)
        free(f'Tunnel innen {y}',(-34,-7.4,y-.4,y+.4,.96,1.6),shell+reuse+gear)
    # 4 clear spaces
    everything=[k for k in G if k!='Alt H2Front' and k!='Alt H2Right']; near=[k for k in everything if k in HG or k in reuse or k in line]
    free('Ladestrasse ab x -3,9, neue Teile',(-3.9,3.4,16,40,.06,5),HG); free('Ladestrasse ab x -3,35, Linien',(-3.35,3.4,16,40,.06,5),line)
    free('Tor Halle 3',(-33.48,-28.52,17,20.3,.05,4.46),near); free('Gang am Hallenregal 2,5 m',(-37.85,-35.35,20.5,26.9,.05,2.4),near); free('Gang zwischen den Linien',(-33,-8,27.7,30.9,.05,2.2),near); free('Quergang hinter dem Tor',(-37,-8,20.0,21.9,.05,2.2),near)
    free('Durchgang Halle 1 zu Halle 3',(-38,-8,15.6,17.6,.05,2.6),HG+['Plot Back','Plot Yard'])
    free('Unter dem Hochband',(-6.7,-3.9,27.2,31.15,2.0,2.60),gear); free('Karton auf dem Hochband',(-6.64,-6.14,26.4,33.1,2.735,3.36),HG)
    free('Rollengang',(-6.64,-6.14,32.52,34.9,.905,1.50),HG)
    lo=pts('R3Link'); i=(lo[:,1]>27.2)&(lo[:,1]<32.4); info['Hochband Unterkante']=round(float(lo[i][:,2].min()),4); rec('Hochband Unterkante 2,6',lo[i][:,2].min()<2.6)
    # 5 pallet place and gripper: load, forklift, gripper over its whole travel
    px,py,pz=A['R3Pal']['pallet']; fix=['R3Pal','R3Link','H3Right']
    free('Palettenladung',(px-.60,px+.60,py-.42,py+.42,pz+.01,pz+1.44),['R3Pal','H3Right','R3Link']+line); free('Zufahrt Palette',(px-.6,-1.0,py-.55,py+.55,.10,1.84),['R3Pal','R3Link']+line)
    load('Lift','Lift',T(px+2.07,py,.022,math.pi/2))
    for k in[k for k in G if k.startswith('Lift')]: cut(k,'R3Pal',.03)
    def moved(k,d): vs=[];fs=[]; [ (lambda n:(vs.extend(v.co+V(d) for v in o.data.vertices),fs.extend([n+i for i in p_.vertices] for p_ in o.data.polygons)))(len(vs)) for o in G[k]]; return BVHTree.FromPolygons(vs,fs)
    tv=m['move']['R3PalGrip']['travel']; near_=[k for k in fix+line if k in G]
    for x in np.linspace(tv['x'][0],tv['x'][1],9):
        for y in(tv['y'] if x>-.35 else (0,)):
            for z in((0,) if -1.6<x<-.32 else (0,-.64,-1.28) if x>-1 else (0,-.40)):
                t=moved('R3PalGrip',(x,y,z)); rec(f'Greifer {x:.2f} {y} {z}',sum(len(t.overlap(tr(k))) for k in near_)); 
                if z==0: c=cube(px+x-.29,px+x+.29,py+y-.2,py+y+.2,1.85-.60,1.845); rec(f'Karton am Greifer {x:.2f} {y}',sum(len(c.overlap(tr(k))) for k in near_))
        t=moved('R3PalBeam',(x,0,0)); rec(f'Bruecke {x:.2f}',sum(len([1 for i,j in t.overlap(tr(k))]) for k in near_)-(0))
    # 6 stand: something is close below every foot
    for g in('R3Link','R3Pal'): rec('Fuesse '+g,abs(pts(g)[:,2].min()-.016)>.003,pts(g)[:,2].min())
if part=='lager':
    plot(); cars(); load('Dock1','TruckBig',T(*DOCK[1],.022,-math.pi/2)); load('Dock2','TruckBig',T(*DOCK[2],.022,math.pi/2)); other=[k for k in G if k not in MY]
    for a in ZG:
        for b in other:
            if b!='Plot Lines': cut(a,b)
    P=pts('Plot Lines'); rec('Linien unter dem Boden',pts('ZBase')[:,2].max()<P[:,2].max()+.004); info['Linien z']=round(float(P[:,2].max()),4)
    for n in(1,2): q=pts(f'ZDock{n}'); rec(f'Dockmarkierung ueber Linien {n}',.046-P[:,2].max()<.01)
    for i,a in enumerate(ZG):
        for b in ZG[i+1:]:
            if {a,b}&{'ZWalls','ZBase','ZRoof'} and not {a,b}&{'ZRack'} : continue
            if 'ZBase' in(a,b) or 'Lamp' in b: continue      # lamps sit 1 mm in the housing
            cut(a,b)
    inner=[g for g in ZG if g!='ZBase']
    for n,x in((1,17.5),(2,30.5)): free(f'Tor {n}',(x-2.49,x+2.49,-27.9,-26.0,.06,3.62),inner); free(f'Ladezone {n}',(x-2.8,x+2.8,-32.6,-28.2,.06,4),ZG+['Plot Yard','Plot Lines'])
    free('Tor hinten 5 m',(REAR[0]+.01,REAR[1]-.01,-15,-13,.06,3.62),inner); free('Fahrachse x 14,2 hinten',(13.45,14.95,-26,-8,.06,3.62),inner)
    free('Gasse 5,6 m',(12,36,-23.3,-17.7,.06,4.3),ZG); free('Gasse Regal zu Regal',(20,28,-25.0,-16.0,.06,4.3),ZG)
    free('Reserve East',(4,36,-8,12,.05,9),MY); free('Fahrgasse rechts',(39.8,45.5,-44,16,.05,9),ZG); free('Weg westlich',(-6,10.4,-30,-9,.05,9),ZG); free('Einfahrt',(19,29,-44,-36.2,.06,9),MY)
    t=tr('ZRack'); info['Regalplaetze']=len(A['ZRack']['pallets']); rec('zwoelf Plaetze',len(A['ZRack']['pallets'])!=12)
    for i,q in enumerate(A['ZRack']['pallets']):
        x,y,z=q['point']; h=A['ZRack']['loadHeight'][q['level']-1]; s=1 if q['insert']=='+y' else -1
        for k in('ZRack','ZWalls','ZRoof','ZLights'):
            rec(f'Platz {i+1} / {k}',len(cube(x-.41,x+.41,y-.6,y+.6,z+.004,z+h).overlap(tr(k)))); y0,y1=sorted((y+s*.55,y-s*3.2)); rec(f'Einfahrt {i+1} / {k}',len(cube(x-.41,x+.41,y0,y1,z+.115,z+.12+h-.03).overlap(tr(k))))
        r=t.ray_cast(V((x+.27,y,z+.1)),V((0,0,-1)))[0]; rec(f'Auflage {i+1}',r is None or abs(r.z-z)>1e-3,r)
        rec(f'Hub {i+1}',z-.02+.17>2.1)
    info['groesster Hub']=round(LV[1]+.17,3)
    b=[pts(g)[:,2].min() for g in('ZRack','ZDock1','ZDock2')]; rec('Fuesse Regal und Docks',abs(b[0]-ZF)>.006 or max(b[1:])>.022,b)
    for n in(1,2):
        r,g=[pts(f'ZDock{n}Lamp{c}').mean(0) for c in 'RG']; rec(f'Ampel {n} getrennt, frei nach vorn',r[2]-g[2]<.45 or sum(len(cube(c[0]-.10,c[0]+.10,-31,-27.67,c[2]-.10,c[2]+.10).overlap(tr(f'ZDock{n}'))) for c in(r,g)))
if part=='fahrt':
    # forklift 2 as body and load (long side along the fork), positions every 5 cm / 5 degrees, height .10 to 2.6
    plot(); cars(); load('H2','Hall2',keep=lambda g:g[:2]=='H2' and 'Jack' not in g); load('H3','Hall2',T(DX,0),lambda g:g in REUSE)
    for n,q in LINES.items(): load(n,'Auto',T(*q),lambda g:g not in('TLink0','TOffice0'))
    skip=('Plot Yard','Plot Lines','ZBase','Plot Roof','Plot Skylights','Plot Interior'); O=[k for k in G if k not in skip]; box_={k:(pts(k).min(0),pts(k).max(0)) for k in O}
    def pose(x,y,a,load_,h,extra=()):
        "a: heading of the fork, 0 = +y. Returns names it touches"
        X=T(x,y,.022,a); hit=[]; C_=[cube(-.545,.545,-.88,.95,.12,2.55,X)]+([cube(-.43,.43,1.47,2.67,h+.03,h+1.48,X)] if load_ else [cube(-.35,.35,1.0,2.30,h+.03,h+.08,X)])
        for k in O+list(extra):
            lo,hi=box_[k]
            if (lo[:2]>np.array((x+3,y+3))).any() or (hi[:2]<np.array((x-3,y-3))).any(): continue
            if any(c.overlap(tr(k)) for c in C_): hit.append(k)
        return hit
    def way(n,pts_,extra=()):
        "rows x,y,a,load,h: straight or turning between rows"
        hit=set(); k_=0
        for p_,q in zip(pts_,pts_[1:]):
            d=max(math.hypot(q[0]-p_[0],q[1]-p_[1])/.10,abs(q[2]-p_[2])/math.radians(6),abs(q[4]-p_[4])/.2,1); k=int(math.ceil(d))
            for i in range(k+1): f=i/k; v=[p_[j]+(q[j]-p_[j])*f for j in(0,1,2)]; hit|={(o,*np.round(v,1)) for o in pose(*v,p_[3],p_[4]+(q[4]-p_[4])*f,extra)}; k_+=1
        rec('Fahrt '+n,len(hit),sorted(hit)[:4]); return k_
    PI=math.pi; N_,S_,W_,E_=0,PI,PI/2,-PI/2; cnt=0; AY=-20.5; GX=14.2; WY=-10.6
    for i,q in enumerate(A['ZRack']['pallets']):    # rack place <-> aisle, turn both ways, on to the rear gate
        x,y,z=q['point']; s=1 if q['insert']=='+y' else -1; a=N_ if s>0 else S_; o=y-s*2.07; e=AY
        cnt+=way(f'Regal {i+1}',[(x,o,a,1,z+.12),(x,e,a,1,z+.12),(x,e,a,1,.3),(x,e,a+PI/2,1,.3),(x,e,a-PI/2,1,.3)])
    for n in(1,2):
        cx,cy=DOCK[n]; load(f'Lkw{n}','TruckBig',T(cx,cy,.022,-PI/2)); ex=[k for k in G if k.startswith(f'Lkw{n}')]
        for k in ex: box_[k]=(pts(k).min(0),pts(k).max(0))
        for back in(1,-1):
            for d in(-.5,1.35,3.2):    # pallet on the truck -> clear of the truck -> middle of the gate -> aisle
                x=cx-back*d; o=cy+2.07; r=cy+1.28+2.80; t=E_ if x<cx else W_; ex_=[] if back<0 else ex
                cnt+=way(f'Dock {n} x{x:.2f}',[(x,r,S_,1,1.25),(x,r,S_,1,.3),(x,r,(t if t>0 else t+2*PI),1,.3),(cx,r,(t if t>0 else t+2*PI),1,.3),(cx,r,(0 if t>0 else 2*PI),1,.3),*[(X_,AY,(0 if t>0 else 2*PI)+u,1,.3) for X_,u in((cx,0),(cx,PI/2),(GX,PI/2),(GX,0))]],ex_)
    for load_ in(0,1):
        cnt+=way(f'Lager bis Ladestrasse Last {load_}',[(GX,AY,N_,load_,.3),(GX,WY,N_,load_,.3),(GX,WY,W_,load_,.3),(1.5,WY,W_,load_,.3),(1.5,WY,N_,load_,.3),(1.5,40,N_,load_,.3)])
        for n,(x,y) in dict(Sofaeinlauf=(-4.8,30.1),Vitrineneinlauf=(-4.8,21.3),Sofapalette=(-4.7,35.4),Vitrinenpalette=(-4.7,26.6),Palettierer=(-4.7,33.5)).items():
            z=.302 if 'einlauf' in n else .022; o=x+2.07; cnt+=way(f'{n} Last {load_}',[(1.5,y,N_,load_,z+.17),(1.5,y,W_,load_,z+.17),(o+0,y,W_,load_,z+.17)])
    info['Staplerstellungen']=cnt; tk=[k for k in G if k.startswith('Park Truck') and 'Big' not in k]; info['Luft Stapler zum kleinen Lkw']=round(1.5-.545-max(pts(k)[:,0].max() for k in tk),3)
if part=='lkw':
    # big truck as rectangle 2.52 x 8.73, curves with 32 degrees (38 are possible), search over position, heading and direction
    plot(); cars(); R_=5.1/math.tan(math.radians(32)); B_=5.1/2; FR,BK,HW=4.142,4.591,1.262; AIR=.15
    from mathutils.kdtree import KDTree
    Q=[]
    for k in G:
        if k in('Plot Lines','ZBase','ZRoof','ZLights','Plot Roof','Plot Skylights','Plot Interior') or k.startswith('Park TruckBig'): continue
        for o in G[k]:
            o.data.calc_loop_triangles(); c=[v.co for v in o.data.vertices]
            for t in o.data.loop_triangles:
                a,b,d=[c[i] for i in t.vertices]
                if max(a.z,b.z,d.z)<.11 or min(a.z,b.z,d.z)>3.2: continue
                for u,w in((a,b),(b,d),(d,a)):
                    n=max(1,int((u-w).length/.15)); Q+=[(u.x+(w.x-u.x)*i/n,u.y+(w.y-u.y)*i/n) for i in range(n+1)]
    Q=np.unique(np.round(np.array(Q),2),axis=0); step=.5; grid_={}
    for q in Q: grid_.setdefault((int(q[0]//5),int(q[1]//5)),[]).append(q)
    grid_={k:np.array(v) for k,v in grid_.items()}
    def ok(x,y,a,extra=None):
        c,s=math.cos(a),math.sin(a); X=int(x//5); Y=int(y//5)
        L=[grid_[k] for i in(-2,-1,0,1,2) for j in(-2,-1,0,1,2) if (k:=(X+i,Y+j)) in grid_]
        if extra is not None: L.append(extra)
        if not L: return True
        P=np.concatenate(L)-(x,y); u=P[:,0]*c+P[:,1]*s; w=-P[:,0]*s+P[:,1]*c; return not ((u>-BK-AIR)&(u<FR+AIR)&(np.abs(w)<HW+AIR)).any()
    def outline(x,y,a):
        u=np.linspace(-BK,FR,60); w=np.linspace(-HW,HW,18); P=np.concatenate([np.stack((u,0*u+s*HW),1) for s in(-1,1)]+[np.stack((0*w+e,w),1) for e in(-BK,FR)]); c,s=math.cos(a),math.sin(a); return P@np.array([[c,s],[-s,c]])+(x,y)
    def drive(x,y,a,k,d,l=step):
        "k curvature sign, d direction. Centre between the axles, rear axle is the pivot line"
        rx,ry=x-B_*math.cos(a),y-B_*math.sin(a)
        if k==0: rx+=d*l*math.cos(a); ry+=d*l*math.sin(a)
        else: r=R_*k; b=a+d*l/r; rx+=r*(math.sin(b)-math.sin(a)); ry-=r*(math.cos(b)-math.cos(a)); a=b
        return rx+B_*math.cos(a),ry+B_*math.sin(a),a%(2*math.pi)
    ang=lambda a,b: abs((a-b+math.pi)%(2*math.pi)-math.pi)
    def search(starts,goal,h,extra=None,limit=160000):
        key=lambda s:(round(s[0]/.5),round(s[1]/.5),round(s[2]/math.radians(6))%60,s[3]); open_=[]; best={}; n=0
        for s in starts: s=(*s,1); heapq.heappush(open_,(h(s),0,n,s,None)); n+=1
        seen={}
        while open_ and len(seen)<limit:
            f,c,_,s,pa=heapq.heappop(open_); k=key(s)
            if k in seen: continue
            seen[k]=(s,pa)
            if goal(s):
                path=[s]; 
                while pa is not None: s,pa=seen[pa]; path.append(s)
                path=path[::-1]; return dict(laenge=round(sum(math.hypot(a[0]-b[0],a[1]-b[1]) for a,b in zip(path,path[1:])),1),wechsel=sum(a[3]!=b[3] for a,b in zip(path,path[1:])),weg=[[round(v,2) for v in q[:3]]+[q[3]] for q in path[::4]+[path[-1]]])
            for d in(1,-1):
                for cu in(-1,0,1):
                    t=drive(*s[:3],cu,d)
                    if not(-49<t[0]<49 and -60<t[1]<44) or not ok(*t,extra): continue
                    t=(*t,d); k2=key(t); c2=c+step*(1 if d>0 else 1.6)+(.05 if cu else 0)+(5 if d!=s[3] else 0)
                    if k2 not in seen and c2<best.get(k2,1e9): best[k2]=c2; heapq.heappush(open_,(c2+h(t),c2,n:=n+1,t,k))
        return None
    U=math.pi/2; IN=[(x,-50,U) for x in(21.6,22.4,23.2,24,24.8,25.6,26.4)]; OUT=lambda s: s[1]<-49.5 and ang(s[2],-U)<.15 and s[3]>0
    H_=lambda gx,gy:(lambda s:1.05*math.hypot(s[0]-gx,s[1]-gy)); road=lambda n: outline(*DOCK[n],0); NEAR,TURN=2.2,math.radians(30)
    rec('Lkw passt durch das Hoftor',not ok(24,-44.5,U))
    for n in(1,2):
        cx,cy=DOCK[n]; e=road(3-n)
        for a in(0,math.pi): rec(f'Lkw steht frei an Dock {n} {a:.0f}',not ok(cx,cy,a,e))
        at=lambda s: math.hypot(s[0]-cx,s[1]-cy)<NEAR-.2 and min(ang(s[2],0),ang(s[2],math.pi))<TURN-.1 
        for w,ex in(('frei',None),('Nachbardock belegt',e)):
            r=search(IN,at,H_(cx,cy),ex); rec(f'Lkw zu Dock {n}, {w}',r is None); info[f'Zufahrt Dock {n}, {w}']=r and {k:r[k] for k in('laenge','wechsel','weg')}
        best_=None
        for a in(0,math.pi):
            r=search([(cx,cy,a)],OUT,H_(24,-50),None); info[f'Abfahrt vorwaerts Dock {n}, Front nach {"rechts" if a==0 else "links"}']=r and {k:r[k] for k in('laenge','wechsel','weg')}; best_=best_ or r
        rec(f'Lkw verlaesst Dock {n} vorwaerts',best_ is None)
    # the old way in from the gate to the parking place beside hall 2 must stay possible
    r=search(IN,lambda s: math.hypot(s[0]-45.1,s[1]-22)<2 and min(ang(s[2],U),ang(s[2],-U))<.4,H_(45.1,22)); rec('Lkw zum Parkplatz bei Halle 2',r is None); info['Zufahrt Parkplatz Halle 2']=r and {k:r[k] for k in('laenge','wechsel')}
if part=='flackern':
    plot(); load('H3','Hall2',T(DX,0),lambda g:g in REUSE); load('R','Goods4',T(-4.7-1.75,33.5-2,.022),lambda g:g=='Pallet')
    for n,q in LINES.items(): load(n,'Auto',T(*q),lambda g:g not in('TLink0','TOffice0'))
    own={o.name:k for k,l in G.items() for o in l}; near=[k for k in G if k in MY or k.split()[0] in('Sofa','Vitrine','H3','R') or k in('Plot Yard','Plot Lines','Plot Fence','Plot Back','Plot Roof')]
    b=lib.flicker([o for k in near for o in G[k]]); h=lambda n:n.split('.')[0][-6:]
    b={k:v for k,v in b.items() if h(k[0])!=h(k[1]) and (own[k[0]] in MY or own[k[1]] in MY)}; rec('Flackern',sum(map(len,b.values())),[(k,sorted(v)[:3]) for k,v in b.items()][:8])
    # nearly coplanar floors: every mark lies at least 8 mm over what it covers
    for g,l in m['groups'].items(): rec(f'Dreiecke {g}',l>2500)
    rec('ZWalls und ZRoof',m['groups']['ZWalls']+m['groups']['ZRoof']>6000); known=set()
    for f in('hall2','auto','plot','r2vehicles'):
        for q in (ME.parent/f).glob('*manifest*.json'):
            for n in json.loads(q.read_text(encoding='utf8'))['objects']: known.add(n.rsplit('_',1)[1].upper())
    new={n.rsplit('_',1)[1] for n in m['objects']}-known; rec('Farben aus dem Bestand',len(new),new)
    rec('Ein Material je Mesh',sum(len(o.data.materials)!=1 for g in MY for o in G[g])); rec('Kollision fehlt',len([g for g in m['groups'] if g not in m['collision'] and g not in('ZLights','R3PalBeam','R3PalGrip') and 'Lamp' not in g]))
    # nothing floats: every connected piece touches another one of its set or the ground
    for n,gs in(('Halle',['H3Front','H3Right','R3Link','R3Pal','R3PalBeam','R3PalGrip']),('Lager',[g for g in MY if g[0]=='Z'])):
        lo=[];hi=[];nm=[]
        for g in gs:
            for o in G[g]:
                bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); left=set(bm.verts)
                while left:
                    st=[left.pop()]; c=[]
                    while st: v=st.pop(); c.append(v.co[:]); [ (left.discard(w),st.append(w)) for e in v.link_edges for w in[e.other_vert(v)] if w in left]
                    c=np.array(c); lo.append(c.min(0)); hi.append(c.max(0)); nm.append(o.name)
                bm.free()
        lo,hi=np.array(lo)-.004,np.array(hi)+.004; done=lo[:,2]<.05
        while True:
            new=np.array([d or ((lo[done]<=hi[i])&(hi[done]>=lo[i])).all(1).any() for i,d in enumerate(done)])
            if (new==done).all(): break
            done=new
        rec('Schwebt '+n,int((~done).sum()),[(nm[i],np.round((lo[i]+hi[i])/2,2).tolist()) for i in np.nonzero(~done)[0][:6]]); info['Einzelteile '+n]=len(nm)
(TMP/f'hall3-{part}.json').write_text(json.dumps(dict(sha256=m['sha256'],results=res,info=info)),encoding='utf8'); print('#',part,'Pruefungen',len(res),'Fehler',sum(r['hits']>0 for r in res),{k:v if not isinstance(v,dict) else {a:b for a,b in v.items() if a!='weg'} for k,v in info.items()})

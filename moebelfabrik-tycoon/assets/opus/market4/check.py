"""bash run.sh check.py -- <teile|weg|strasse|flackern>   parts, can run side by side.   -- fertig   joins them into check.json."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import tempfile
part=sys.argv[sys.argv.index('--')+1]; TMP=Path(tempfile.gettempdir()); res=[]; info={}; PARTS=('teile','weg','strasse','flackern')
m=json.loads((ME/'manifest.json').read_text(encoding='utf8')); A=m['anchors']; assert hashlib.sha256((UP/'OP_Market4.glb').read_bytes()).hexdigest()==m['sha256']
if part=='fertig':
    out={}
    for k in PARTS:
        d=json.loads((TMP/f'market4-{k}.json').read_text(encoding='utf8')); assert d['sha256']==m['sha256'],k+' ist veraltet'; res+=d['results']; out.update(d['info'])
    bad=[r for r in res if r['hits']]; (ME/'check.json').write_text(json.dumps(dict(sha256=m['sha256'],errors=len(bad),checks=len(res),info=out,results=res),indent=0,ensure_ascii=False),encoding='utf8'); print('# Pruefungen',len(res),'Fehler',len(bad),bad[:20],out); sys.exit()
bpy.ops.wm.read_factory_settings(use_empty=True); G={}
def load(tag,f,X=M.Identity(4),keep=lambda g:True):
    a=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(UP/f'OP_{f}.glb')); bpy.context.view_layer.update()
    for o in set(bpy.data.objects)-a:
        g=o.name.split('.')[0].rsplit('_',1)[0]
        if o.type!='MESH' or not keep(g): bpy.data.objects.remove(o); continue
        o.data.transform(X@o.matrix_world); o.matrix_world=M.Identity(4); G.setdefault((tag+' '+g).strip(),[]).append(o)
T=lambda x,y,z=0,t=0: M.Translation((x,y,z))@M.Rotation(t,4,'Z')
P_={};trees={}
def pts(k):
    if k not in P_: P_[k]=np.array([v.co[:] for o in G[k] for v in o.data.vertices])
    return P_[k]
def tr(k):
    if k not in trees: trees[k]=tree(G[k])
    return trees[k]
def rec(n,h,where=''):
    res.append(dict(check=n,hits=int(h)))
    if h: print('  !',n,int(h),where)
def cut(a,b,low=None):
    r=tr(a).overlap(tr(b)); F=[[o.data.vertices[i].co for i in f.vertices] for o in G[a] for f in o.data.polygons]
    if low is not None: r=[q for q in r if max(v.z for v in F[q[0]])>low]
    rec(f'{a} / {b}',len(r),[[round(c,2) for c in sum(F[i],V())/len(F[i])] for i,_ in r[:4]])
def hull(poly,z0,z1):
    "Convex outline as prism"
    n=len(poly); return BVHTree.FromPolygons([V((x,y,z)) for z in(z0,z1) for x,y in poly],[tuple(range(n)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
def swept(a,b,r):
    "Exact outline of a circle moved from a to b"
    a,b=np.array(a[:2],float),np.array(b[:2],float); t=math.atan2(*(b-a)[::-1]) if np.abs(b-a).max()>1e-6 else 0; k=r/math.cos(math.pi/16)
    return [tuple(c+k*np.array((math.cos(t+u),math.sin(t+u)))) for c,s in((b,-1),(a,1)) for u in[s*math.pi/2+(i+.5)*math.pi/8 for i in range(8)]]
def hits(poly,z0,z1,keys):
    q=np.array(poly); lo,hi=q.min(0),q.max(0); h=hull(poly,z0,z1); out=[]
    for k in keys:
        p=pts(k)
        if (p[:,:2].min(0)>hi).any() or (p[:,:2].max(0)<lo).any(): continue
        n=len(h.overlap(tr(k))); I=p[(p[:,2]>z0)&(p[:,2]<z1)][:,:2]
        if len(I): e=np.roll(q,-1,0)-q; n+=int(((e[:,0]*(I[:,1:]-q[:,1])-e[:,1]*(I[:,:1]-q[:,0]))>0).all(1).sum())
        if n: out.append((k,n))
    return out
def rect(x0,x1,y0,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def free(n,x0,x1,y0,y1,z0,z1,keys): h=hits(rect(x0,x1,y0,y1),z0,z1,keys); rec(n,len(h),h)
load('','Market4'); MY=list(G); INN=[k for k in MY if k!='KOrder']; SHOW=[f'KShow{i}' for i in range(1,9)]; R_=.3
def plot():
    load('Plot','Plot',keep=lambda g:g not in('Button','Slat')); load('Basis','PlotBase',keep=lambda g:g not in('Site','Survey')); G['Basis Grass']=[o for o in G['Basis Grass'] if '5F8A3C' in o.name]; load('H3','Hall3',keep=lambda g:g[0]=='Z')
def board():     # company sign of the game (signboard in wm02-game.server.luau)
    for x,y,z,w,d,h in((3.9,-43.8,1.75,.14,.14,3.5),(8.1,-43.8,1.75,.14,.14,3.5),(3.9,-43.8,.06,.5,.5,.12),(8.1,-43.8,.06,.5,.5,.12),(6,-43.8,2.8,4.7,.2,1.5)):
        me=bpy.data.meshes.new('s'); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bm.to_mesh(me); bm.free(); me.transform(T(x,y,z)@M.Diagonal((w,d,h,1))); o=bpy.data.objects.new('s',me); G.setdefault('Firmenschild',[]).append(o)
if part=='teile':
    plot(); board(); load('Halle1','Auto'); load('Halle1b','Hall2',keep=lambda g:g=='TOffice1')
    for n,f,x,y,t in(('Pickup','Pickup',-30.5,-37.9,0),('Van','Van',-24.5,-37.9,0),('Quad','Quad2',0,0,0),('Dock1','TruckBig',17.5,-34.2,-math.pi/2)): load('Park '+n,f,T(x,y,.022 if n!='Quad' else 0,t))
    other=[k for k in G if k not in MY]
    for a in MY:
        for b in other:
            if b in('Basis Ground','Plot Yard') and a!='KLights' or a=='KOrder' and b=='Plot Base': continue      # stand in the paving, see Standhoehe
            cut(a,b)
    for g,z in dict(KBase=-.025,KWalls=0,KPath=0,KOrder=.021,**{g:FZ-.004 for g in('KTill','KDesk',*SHOW)},KShelf=FZ-.007).items(): rec('Standhoehe '+g,abs(pts(g)[:,2].min()-z)>.0015,pts(g)[:,2].min())
    rec('Boden ueber Belag und Linien',pts('KBase')[:,2].max()<.034+.004)
    for i,a in enumerate(MY):
        for b in MY[i+1:]:
            if {a,b}<={'KBase','KWalls','KRoof','KPath'} : continue
            if 'KBase' in(a,b) or 'KLights' in(a,b) and {'KWalls','KRoof'}&{a,b}: continue      # feet 4 mm in the floor, lamps in their mounts
            cut(a,b)
    near=[k for k in other if k not in('Plot Yard','Plot Lines','Basis Grass','Basis Ground')]
    free('Bauflaeche frei',MX0-.5,MX1+.5,MY0-1.2,MY1+.8,.06,7,near); free('Dock-Zufahrt ab x 6',6,48,-42,-27,.05,9,INN); free('Einfahrt',20.0,28,-46,-28,.06,9,INN); free('Hofweg vor Halle 1',-39,10,-22,-12,.05,9,INN); free('Parkplaetze',-39,-19,-42,-33,.05,9,INN)
    free('Schild am Zaun bleibt lesbar',3.6,8.4,-44.1,-43.5,.1,4,INN)
    free('Tuer 2,4 m',DOOR[0]+.01,DOOR[1]-.01,-37.2,-34.3,.06,3.04,MY); free('Liefertor 3,0 m',GATE[0]+.01,GATE[1]-.01,-27.2,-23,.06,3.0,MY); free('Lichte Hoehe 4,3 m',-13.4,1.4,-35.35,-24.75,3.3,4.3,MY)
    v=pts('KLights'); v=v[(v[:,1]>MY0)&(v[:,1]<MY1)]; info['lichte Hoehe unter Lampen']=round(float(v[:,2].min()-FZ),3); info['lichte Hoehe unter Bindern']=4.60
    free('Mittelgang 2,75 m',AX+.51,BX-.51,-35.4,-25.06,.06,4.3,MY); free('Gang zur Kasse 3,4 m',BX+.53,-4.0,-35.4,-25.06,.06,4.3,INN); free('Quergang 1,6 m',-13.3,-4.0,-31.595,-30.005,.06,4.3,INN); free('Gang vor dem Regal 1,7 m',-13.3,-3,-26.745,-25.06,.06,4.3,INN)
    h=np.diff(sorted(PY))-1.3; info['Abstand Podeste']=np.round(h,2).tolist(); info['Theken Abstand']=round(DY-1.27-(TY+1.24),2)
    for i,q in enumerate(A['KShelf']['slots']):
        x,y,z=q['point']; rec(f'Auflage Platz {i+1}',(lambda r:r is None or abs(r.z-z)>1e-3)(tr('KShelf').ray_cast(V((x,y+.1,z+.05)),V((0,0,-1)))[0]))
        for j,(a,b,c) in enumerate(q['packs']): e=hits(rect(a-.217,a+.217,b-.217,b+.217),c+.004,c+.60,MY); rec(f'Karton {i+1}.{j+1}',len(e),e); e=hits(rect(a-.217,a+.217,b-.9,b+.217),c+.02,c+.68,MY); rec(f'Einlegen {i+1}.{j+1}',len(e),e)
    rec('16 Plaetze, 32 Pakete',len(A['KShelf']['slots'])!=16 or sum(len(q['packs']) for q in A['KShelf']['slots'])!=32)
    for g in SHOW:
        x,y,z=A[g]['top']; e=hits(rect(x-.45,x+.45,y-.44,y+.44),z+.004,z+1.4,MY); rec('Musterplatz '+g,len(e),e); lo,hi=pts(g).min(0),pts(g).max(0); rec('Podest 1,0 x 1,3 '+g,abs(hi[0]-lo[0]-1)>.03 or abs(hi[1]-lo[1]-1.3)>.002,(hi-lo).tolist())
        c=V(A[g]['price']['center']); r=tr(g).ray_cast(c+V((.5,0,0)),V((-1,0,0)))[0]; rec('Preisschild '+g,r is None or abs(r.x-c.x)>1e-3,r)
    c=V(A['KRoof']['sign']['center']); r=tr('KRoof').ray_cast(c+V((0,-1,0)),V((0,1,0)))[0]; rec('Ladenschild',r is None or abs(r.y-c.y)>1e-3,r)
    s=A['KOrder']['screen']; n=V(s['normal']); r=tr('KOrder').ray_cast(V(s['center'])+n*.4,-n)[0]; rec('Bildschirm',r is None or (r-V(s['center'])).length>2e-3,r)
    lo,hi=pts('KOrder').min(0),pts('KOrder').max(0); info['KOrder Masse']=np.round(hi-lo,3).tolist(); info['KOrder Lage']=[np.round(lo,3).tolist(),np.round(hi,3).tolist()]; rec('KOrder Groesse',hi[0]-lo[0]>.6 or hi[1]-lo[1]>.9)
    e=hits(swept(A['KOrder']['stand'],A['KOrder']['stand'],R_),.1,1.6,list(G)); rec('KOrder Bedienplatz',len(e),e)
    for k in('Plot Interior','Halle1 TOffice0','Halle1b TOffice1'):
        p=pts(k); p=p[(p[:,0]>-8.6)&(p[:,1]>-3)&(p[:,1]<4)]; a=p[p[:,1]<.2][:,1]; b=p[p[:,1]>.2][:,1]; info['KOrder Luft zu '+k]=[round(float(lo[1]-a.max()),3) if len(a) else None,round(float(b.min()-hi[1]),3) if len(b) else None]
if part=='weg':
    plot(); board(); load('Park Dock1','TruckBig',T(17.5,-34.2,.022,-math.pi/2)); load('Park Truck','Truck',T(-.6,.5,.022)); C=A['Customer']; S=A['Staff']; K=list(G); ln=0
    def way(n,L,keys=K):
        global ln
        for a,b in zip(L,L[1:]):
            if a[2] is None and b[2] is None: continue      # street part, see 'strasse'
            ln+=math.dist(a[:2],b[:2]); e=hits(swept(a,b,R_),.15,1.60,keys); rec(f'{n} {a[:2]} {b[:2]}',len(e),e)
            for p in(a,b):
                if p[2] is None: continue
                h=max((r.z for k in keys if (r:=tr(k).ray_cast(V((p[0],p[1],.6)),V((0,0,-1)))[0]) is not None),default=None); rec(f'Boden {n} {p[:2]}',h is None or abs(h-p[2])>.02,h)
    tq=[q['point'] for q in C['tillQueue']]; dq=[q['point'] for q in C['deskQueue']]
    for i,s in C['shows'].items():
        way(f'Ankunft Muster {i}',C['arrive']*(i=='1')+C['arrive'][-1:]*(i!='1')+s['toShow']); way(f'Muster {i} Kasse',s['toTill']+tq[::-1]); way(f'Muster {i} hinaus',s['leave']+C['leave'][:1])
        for j,q in enumerate(A[f'KShow{i}']['view']): way(f'Betrachter {i}.{j+1}',[s['toShow'][-1],q['point']])
    way('Kasse Ausgabe',C['tillToDesk']+dq[::-1]); way('Ausgabe hinaus',C['deskToExit']+C['leave']); way('Theken',S['toCounters']); way('Regal',S['toShelf']); way('Helfer Ausgabe',S['helperToDesk']); way('Helfer Lager',S['fromStorage']['points']+S['toShelf'])
    for q in A['KShelf']['slots'][:8]: way('Stand vor dem Regal',[q['stand'],q['stand']])
    way('Helfer Platz',[S['helper']['point']]*2)
    # people who stand must not block: every waiting or working place against each other and against the lanes that pass by
    stand=tq+dq+[S[k]['point'] for k in('cashier','desk','helper')]+[A[g]['view'][j]['point'] for g in SHOW for j in(0,1)]
    d=min(math.dist(a[:2],b[:2]) for i,a in enumerate(stand) for b in stand[i+1:]); info['kleinster Abstand Standplaetze']=round(d,2); rec('Standplaetze ueberlappen',d<2*R_)
    def dist(p,a,b): p,a,b=[np.array(v[:2],float) for v in(p,a,b)]; t=np.clip((p-a)@(b-a)/max((b-a)@(b-a),1e-9),0,1); return float(np.linalg.norm(p-a-t*(b-a)))
    for n,L,O in(('Kasse zur Ausgabe',C['tillToDesk'][1:],tq+dq[:3]),('Ausgabe hinaus',C['deskToExit'][1:]+C['leave'][:2],tq+dq),('Ankunft',C['arrive'][4:]+[[-6.6,-30.8,0],[-10.9,-30.8,0]],stand)):
        x=min(dist(p,a,b) for p in O for a,b in zip(L,L[1:])); info['Abstand '+n]=round(x,2); rec('Laufweg an Wartenden vorbei: '+n,x<2*R_)
    info['Weglaenge geprueft']=round(ln)
    # collision boxes of the manifest: same ways again
    B_=[(g,r) for g,l in m['collision'].items() for r in l if r[4]+r[5]>.3 and r[5]<1.6]
    allw=[*C['arrive'][3:],*[p for s in C['shows'].values() for p in s['toShow']]]
    def boxhit(a,b):
        n=max(1,int(math.dist(a[:2],b[:2])/.05)); 
        for i in range(n+1):
            x,y=[a[k]+(b[k]-a[k])*i/n for k in(0,1)]
            for g,r in B_:
                if math.hypot(max(abs(x-r[0])-r[2]/2,0),max(abs(y-r[1])-r[3]/2,0))<R_: return g
    for n,L in([('Ankunft',C['arrive'][3:]),('Ausgabe',C['tillToDesk']+dq[::-1]),('Hinaus',C['deskToExit']+C['leave'][:7]),('Theken',S['toCounters']),('Regal',S['toShelf'])]+[(f'Muster {i}',C['arrive'][-1:]+s['toShow']) for i,s in C['shows'].items()]+[(f'Muster {i} Kasse',s['toTill']+tq[::-1]) for i,s in C['shows'].items()]):
        h=[boxhit(a,b) for a,b in zip(L,L[1:])]; rec('Kollision '+n,sum(x is not None for x in h),h)
if part=='strasse':
    net=json.loads((ME.parent.parent/'wm01'/'network.json').read_text(encoding='utf8')); load('Str','Street')
    for f in('NatureNE','NatureNW','NatureSE','NatureSW','HousesE','HousesW'): load(f,f)
    W={k:pts(k) for k in G if k not in MY}; C=A['Customer']; way=[(a,b) for L in(C['arrive'],C['leave']) for a,b in zip(L,L[1:]) if a[2] is None or b[2] is None]
    for name,x,y,r in net['lots'][:6]:
        c,s=math.cos(math.radians(r)),math.sin(math.radians(r)); X=(T(x,y,.028*y,math.radians(r))).inverted(); trees.clear(); P_.clear(); keys=[]
        for k,p in W.items():
            q=(p[:,:2]-(x,y))@np.array([[c,-s],[s,c]])
            if ((q[:,0]>8)&(q[:,0]<30)&(q[:,1]>-66)&(q[:,1]<-40)).any(): keys.append(k)
        for k in keys:
            vs=[];fs=[]
            for o in G[k]:
                q=np.array([(X@v.co)[:] for v in o.data.vertices]); n=len(vs); vs+=[V(v) for v in q]
                for f in o.data.polygons:
                    v=q[list(f.vertices)]
                    if v[:,0].max()>8 and v[:,0].min()<30 and v[:,1].max()>-66 and v[:,1].min()<-40: fs.append([n+i for i in f.vertices])
            if fs: trees[k]=BVHTree.FromPolygons(vs,fs); P_[k]=np.array([vs[i][:] for f in fs for i in f])
        g=[]
        for a,b in way:
            for i in range(12):   # any height, so a tree crown over the pavement is reported too
                p,q=[[a[k]+(b[k]-a[k])*t for k in(0,1)] for t in(i/12,(i+1)/12)]; h=hits(swept(p,q,R_),-9,9,[k for k in keys if k in trees and '_Mark' not in k]); g+=[(k,[round(v,1) for v in p]) for k,_ in h]
        info['Umgebung '+name]=dict(Meshes=len(trees),Treffer_Kontrollfeld=sum(n for _,n in hits(rect(9,29,-65,-46),-9,9,list(trees))))      # the wide field must hit something, otherwise the transform is wrong
        rec(f'Gehweg {name}: Hindernisse',len(g),g[:6])
if part=='flackern':
    load('Plot','Plot',keep=lambda g:g in('Yard','Lines','Fence','Base','Right','Interior')); load('Basis','PlotBase',keep=lambda g:g not in('Site','Survey')); own={o.name:k for k,l in G.items() for o in l}
    b=lib.flicker([o for l in G.values() for o in l]); h=lambda n:n.split('.')[0][-6:]; b={k:v for k,v in b.items() if h(k[0])!=h(k[1]) and (own[k[0]] in MY or own[k[1]] in MY)}; rec('Flackern',sum(map(len,b.values())),[(k,sorted(v)[:3]) for k,v in b.items()][:8])
    g=m['groups']; rec('Budget',g['KWalls']+g['KRoof']>4000 or max(g[k] for k in SHOW)>250 or m['triangles']>14000 or g['KOrder']>400); info['Dreiecke']=m['triangles']; info['KWalls+KRoof']=g['KWalls']+g['KRoof']; known=set()
    for f in('hall2','hall3','auto','plot','r2vehicles','r3goods'):
        for q in (ME.parent/f).glob('*manifest*.json'):
            for n in json.loads(q.read_text(encoding='utf8'))['objects']: known.add(n.rsplit('_',1)[1].upper())
    new={n.rsplit('_',1)[1] for n in m['objects']}-known; rec('Farben aus dem Bestand',len(new),new); rec('Ein Material je Mesh',sum(len(o.data.materials)!=1 for k in MY for o in G[k])); rec('Kollision fehlt',len([k for k in g if k not in m['collision'] and k!='KLights'])); info['Kollisionsquader']=sum(map(len,m['collision'].values()))
    # nothing floats. Every group may only lean on groups bought before it
    ORD=m['buildOrder']; lo=[];hi=[];nm=[]
    for k in MY:
        for o in G[k]:
            bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); left=set(bm.verts)
            while left:
                st=[left.pop()]; c=[]
                while st: v=st.pop(); c.append(v.co[:]); [(left.discard(w),st.append(w)) for e in v.link_edges for w in[e.other_vert(v)] if w in left]
                c=np.array(c); lo.append(c.min(0)); hi.append(c.max(0)); nm.append((k,o.name))
            bm.free()
    lo,hi=np.array(lo)-.004,np.array(hi)+.004; first=dict(KRoof=('KWalls',),KLights=('KWalls','KRoof')); info['Einzelteile']=len(nm)
    for k in MY:
        use=np.array([n[0]==k or n[0] in first.get(k,()) for n in nm]); done=(lo[:,2]<.05)&use
        while True:
            new=np.array([d or u and ((lo[done]<=hi[i])&(hi[done]>=lo[i])).all(1).any() for i,(d,u) in enumerate(zip(done,use))])
            if (new==done).all(): break
            done=new
        bad=[i for i in np.nonzero(use&~done)[0] if nm[i][0]==k]; rec('Schwebt '+k,len(bad),[(nm[i][1],np.round((lo[i]+hi[i])/2,2).tolist()) for i in bad[:6]])
(TMP/f'market4-{part}.json').write_text(json.dumps(dict(sha256=m['sha256'],results=res,info=info)),encoding='utf8'); print('#',part,'Pruefungen',len(res),'Fehler',sum(r['hits']>0 for r in res),info)

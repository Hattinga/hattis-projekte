"""bash run.sh check.py -- <teile|flackern>   parts, can run side by side.   -- fertig   joins them into check.json."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import tempfile
part=sys.argv[sys.argv.index('--')+1]; TMP=Path(tempfile.gettempdir()); res=[]; info={}; PARTS=('teile','flackern')
m=json.loads((ME/'manifest.json').read_text(encoding='utf8')); A=m['anchors']; assert hashlib.sha256((UP/'OP_Villa5.glb').read_bytes()).hexdigest()==m['sha256']
if part=='fertig':
    out={}
    for k in PARTS:
        d=json.loads((TMP/f'villa5-{k}.json').read_text(encoding='utf8')); assert d['sha256']==m['sha256'],k+' ist veraltet'; res+=d['results']; out.update(d['info'])
    bad=[r for r in res if r['hits']]; (ME/'check.json').write_text(json.dumps(dict(sha256=m['sha256'],errors=len(bad),checks=len(res),info=out,results=res),indent=0,ensure_ascii=False),encoding='utf8'); print('# Pruefungen',len(res),'Fehler',len(bad),bad[:20],out); sys.exit()
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(UP/'OP_Villa5.glb')); bpy.context.view_layer.update(); G={}
for o in bpy.data.objects: o.data.transform(o.matrix_world); o.matrix_world=M.Identity(4); G.setdefault(o.name.rsplit('_',1)[0],[]).append(o)
P_={k:np.array([v.co[:] for o in l for v in o.data.vertices]) for k,l in G.items()}; TR={k:tree(l) for k,l in G.items()}
def rec(n,h,where=''):
    res.append(dict(check=n,hits=int(h)))
    if h: print('  !',n,int(h),where)
def hull(poly,z0,z1):
    n=len(poly); return BVHTree.FromPolygons([V((x,y,z)) for z in(z0,z1) for x,y in poly],[tuple(range(n)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
def swept(a,b,r):
    a,b=np.array(a[:2],float),np.array(b[:2],float); t=math.atan2(*(b-a)[::-1]) if np.abs(b-a).max()>1e-6 else 0; k=r/math.cos(math.pi/16)
    return [tuple(c+k*np.array((math.cos(t+u),math.sin(t+u)))) for c,s in((b,-1),(a,1)) for u in[s*math.pi/2+(i+.5)*math.pi/8 for i in range(8)]]
def hits(poly,z0,z1,keys):
    q=np.array(poly); h=hull(poly,z0,z1); out=[]
    for k in keys:
        p=P_[k]; n=len(h.overlap(TR[k])); I=p[(p[:,2]>z0)&(p[:,2]<z1)][:,:2]; e=np.roll(q,-1,0)-q
        if len(I): n+=int(((e[:,0]*(I[:,1:]-q[:,1])-e[:,1]*(I[:,:1]-q[:,0]))>0).all(1).sum())
        if n: out.append((k,n))
    return out
def rect(x0,x1,y0,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def boxes(poly,z0,z1):
    "Collision boxes of the manifest that reach into the prism"
    h=hull(poly,z0,z1); out=[]
    for b in m['collision']:
        c,s=b['center'],b['size']; t=math.radians(b['yaw']); r=[(c[0]+math.cos(t)*u*s[0]/2-math.sin(t)*v*s[1]/2,c[1]+math.sin(t)*u*s[0]/2+math.cos(t)*v*s[1]/2) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]
        if c[2]+s[2]/2<=z0 or c[2]-s[2]/2>=z1: continue
        sep=False          # separating axes of two convex outlines
        for S in(r,poly):
            S=np.array(S); e=np.roll(S,-1,0)-S
            for n in np.stack((-e[:,1],e[:,0]),1):
                a_,b_=np.array(r)@n,np.array(poly)@n; sep|=a_.max()<=b_.min()+1e-9 or b_.max()<=a_.min()+1e-9
        if not sep: out.append(b['name'])
    return out
def free(n,poly,z0,z1,keys=tuple(G)):
    h=hits(poly,z0,z1,keys); rec(n,len(h),h); h=boxes(poly,z0,z1); rec('Kollision '+n,len(h),h)
V5=m['buildOrder'][:5]
if part=='teile':
    rec('Budget',m['triangles']>14000 or len(m['objects'])>90 or max(o['triangles'] for o in m['objects'].values())>10000); info.update(Meshes=len(m['objects']),Dreiecke=m['triangles'],Gruppen=m['groups'],Kollisionsquader=len(m['collision']))
    for n,e in m['objects'].items():
        lo,hi=bounds(bpy.data.objects[n]); rec('Masse '+n,np.abs((lo+hi)/2-e['center']).max()>2e-4 or np.abs(hi-lo-e['size']).max()>2e-4 or len(bpy.data.objects[n].data.materials)!=1)
    rec('Namen',set(m['objects'])!={o.name for o in bpy.data.objects}); rec('Gruppen',set(G)!=set(m['buildOrder']))
    b={k:(P_[k].min(0),P_[k].max(0)) for k in G}; info['Grenzen']={k:[np.round(x,2).tolist() for x in v] for k,v in b.items()}
    lo,hi=b['VBase']; rec('Sockel 26 m',abs(lo[0]+13)>.02 or abs(hi[0]-13)>.02 or abs(hi[1]-13)>.02); rec('Sockel bis -3',abs(lo[2]+3)>.002); rec('Treppe bis y -18',lo[1]<-18); p=P_['VBase']; p=p[p[:,1]<-13.1]; rec('nur Treppe vor dem Sockel',(np.abs(p[:,0])>1.81).any())
    for k in V5[1:]: rec('auf dem Sockel '+k,(b[k][0][:2]<-12.7).any() or (b[k][1][:2]>12.7).any())
    lo,hi=b['Statue']; rec('Denkmal 1,6 m, bis 3,2 m',hi[2]>3.2 or (hi-lo)[:2].max()>1.601 or np.abs((lo+hi)[:2]/2-(40,0)).max()>.01)
    # groups may touch VBase with their feet only, and must not touch each other
    N=list(G)
    for i,a_ in enumerate(N):
        for c in N[i+1:]:
            F=[max(o.data.vertices[v].co.z for v in f.vertices) for o in G[a_] for f in o.data.polygons]; H=[max(o.data.vertices[v].co.z for v in f.vertices) for o in G[c] for f in o.data.polygons]; r=TR[a_].overlap(TR[c])
            if 'VBase' in(a_,c): r=[q for q in r if min(F[q[0]],H[q[1]])>.05]
            rec(f'{a_} / {c}',len(r),len(r) and [np.round(sum((o.data.polygons[q].center for o in [G[a_][0]] for q in[0]),V()),2).tolist()])
    # doors and ways: figure 0.6 m wide, 1.55 m high
    free('Eingang 2,0 x 2,4 m',rect(-.99,.99,1.0,4.6),.10,2.5,V5)
    for i in range(14): y=-13-.35*(i+1); free(f'Treppe Stufe {i+1}',rect(-1.45,1.45,y,y+.35),-.2*(i+1)+.21,-.2*(i+1)+2.4,V5)
    zs=[-.2*i for i in range(15)]
    for i,z in enumerate(zs[1:],1): h=TR['VBase'].ray_cast(V((0,-13-.35*i+.17,z+.5)),V((0,0,-1)))[0]; rec(f'Stufenhoehe {i}',h is None or abs(h.z-z)>.002,h)
    W={'Vorplatz':[(0,-13),(0,-1),(0,3.5),(0,9.3)],'Wohnen':[(0,4.4),(-3.6,4.4),(-3.6,9.2),(-6.4,8.9)],'Kueche':[(0,4.75),(3.07,4.75),(3.07,9.2)],'Pool':[(0,-5.5),(-6,-5.5)],'Liegen':[(-5.2,-5.0),(-5.2,-2.7),(-7.4,-2.7),(-7.4,-5.6)],
       'Garten':[(1.4,-4.3),(2.75,-4.3),(3.75,-4.45),(4.65,-4.85),(9.0,-4.8),(9.0,-7),(8.5,-7)],'Auto':[(0,-.4),(9.25,.6),(7.35,2.2),(7.35,8.5)],'links am Haus':[(-9.2,-1),(-9.2,11.2),(5.3,11.2),(6.0,10.4)],'rechts am Haus':[(6.0,0),(6.0,10.4)]}
    ln=0
    for n,L_ in W.items():
        for p,q in zip(L_,L_[1:]): ln+=math.dist(p,q); free(f'Weg {n} {p} {q}',swept(p,q,.3),.26 if n in('Pool',) else .17,1.7,V5)
    info['Wege m']=round(ln)
    free('Einstieg Pool',rect(-6.45,-5.95,-7.0,-5.4),.53,2.0,V5)
    # signs: the places must be free of everything bought before, and before the next purchase
    for i,k in enumerate(m['buildOrder'][:6]):
        x,y,z=A[k]['buy']; q=swept((x,y),(x,y),.6)
        if z is None: rec('Kaufschild vor der Treppe',y>-18.6); continue
        h=hits(q,z+.06,z+2,V5[:i] if k!='Statue' else ['Statue']); rec('Kaufschild '+k,len(h),h); h=TR['Statue' if k=='Statue' else 'VBase'].ray_cast(V((x,y,1)),V((0,0,-1)))[0]
        if k!='Statue': rec('Standhoehe Kaufschild '+k,h is None or abs(h.z-z)>.02,h)
    for i,q in enumerate(A['Board']['panels']):
        c,n,s=V(q['center']),V(q['normal']),q['size']; e=0
        for u in(-.49,0,.49):
            for v in(-.49,0,.49): h=TR['Board'].ray_cast(c+V((u*s[0],0,v*s[1]))+n*.6,-n)[0]; e+=h is None or abs((h-c).dot(n))>1e-3
        rec(f'Anzeige {i+1} leer',e); rec(f'Anzeige {i+1} Groesse',s[0]<1.5 or s[1]<2 or abs(q['center'][2]-s[1]/2-.9)>1e-3)
    # every collision box stands where something is
    for c in m['collision']:
        l,h_=b[c['group']]; q,s=np.array(c['center']),np.array(c['size'])/2; o=.4 if c['yaw'] else .13; rec('Quader im Modell '+c['name'],((q-s)<l-o).any() or ((q+s)>h_+o).any() or (s<=0).any())
    rec('Quadernamen eindeutig',len({c['name'] for c in m['collision']})!=len(m['collision'])); rec('Gruppe ohne Kollision',len(set(G)-{c['group'] for c in m['collision']}))
if part=='flackern':
    f=lib.flicker([o for l in G.values() for o in l]); f={k:v for k,v in f.items() if k[0][-6:]!=k[1][-6:]}; rec('Flackern',sum(map(len,f.values())),[(k,sorted(v)[:3]) for k,v in f.items()][:8])
    known=set()
    for q in ME.parent.glob('*/*manifest*.json'):
        if q.parent!=ME:
            try: known|={n.rsplit('_',1)[1].upper() for n in json.loads(q.read_text(encoding='utf8'))['objects']}
            except(KeyError,IndexError,TypeError): pass
    info['Farben']=len({n[-6:] for n in m['objects']}); info['neue Farben']=sorted({n[-6:] for n in m['objects']}-known)
    # nothing floats. Every group may only lean on VBase and itself
    lo=[];hi=[];nm=[]
    for k,l in G.items():
        for o in l:
            bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); left=set(bm.verts)
            while left:
                st=[left.pop()]; c=[]
                while st: v=st.pop(); c.append(v.co[:]); [(left.discard(w),st.append(w)) for e in v.link_edges for w in[e.other_vert(v)] if w in left]
                c=np.array(c); lo.append(c.min(0)); hi.append(c.max(0)); nm.append((k,o.name))
            bm.free()
    lo,hi=np.array(lo)-.008,np.array(hi)+.008        # 16 mm: thin covers lie 15 mm above their slab against flicker
    info['Einzelteile']=len(nm); base=dict(Statue=.05,Board=.05)
    for k in G:
        use=np.array([n[0]==k or n[0]=='VBase' and k in V5 for n in nm]); done=((lo[:,2]<base.get(k,-2.9)))&use
        while True:
            new=np.array([d or u and ((lo[done]<=hi[i])&(hi[done]>=lo[i])).all(1).any() for i,(d,u) in enumerate(zip(done,use))])
            if (new==done).all(): break
            done=new
        bad=[i for i in np.nonzero(use&~done)[0] if nm[i][0]==k]; rec('Schwebt '+k,len(bad),[(nm[i][1],np.round((lo[i]+hi[i])/2,2).tolist()) for i in bad[:6]])
(TMP/f'villa5-{part}.json').write_text(json.dumps(dict(sha256=m['sha256'],results=res,info=info)),encoding='utf8'); print('#',part,'Pruefungen',len(res),'Fehler',sum(r['hits']>0 for r in res),info)

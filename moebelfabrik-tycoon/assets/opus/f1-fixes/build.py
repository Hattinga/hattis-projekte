"""F1 fixes B1-B5: edits copies of the shipped meshes, never the generators. blender -b --factory-startup -t 2 --python-exit-code 1 -P build.py"""
import bpy,sys,json,hashlib
from math import *
from pathlib import Path
from mathutils import Vector as V, Matrix as M
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent; OP=here.parent; UP=Path.home()/'RobloxUploads'; K=1/.28
sys.path.insert(0,str(OP/'street'))
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.preferences.filepaths.save_version=0
import geo,props as P
objs={}; orig={}; out={k:set() for k in('Dealer','Market','World','Plot')}; notes=dict(removedPlanters=[],newPlanters=[],hullsRemove=[],hullsInsert=[])
def load(f,want):
    with bpy.data.libraries.load(str(OP/f)) as (a,b): b.objects=[n for n in a.objects if want(n)]
    for o in b.objects:
        if o.type=='MESH':
            assert o.rotation_euler.to_quaternion().angle<1e-6 and (o.scale-V((1,1,1))).length<1e-6,o.name
            objs[o.name]=o; orig[o.name]=[tuple(o.location+v.co) for v in o.data.vertices]
load('trade/OP_Dealer.blend',lambda n:n.startswith('Dealer')); load('trade/OP_Market.blend',lambda n:n.startswith('Market'))
load('houses/Landmarks.blend',lambda n:n.startswith('Factory')); load('plot/Plot.blend',lambda n:n.startswith('Ground_')); load('street/OP_Street.blend',lambda n:'_Set_' in n)
def comps(name):
    "connected pieces, welded by position: [(vertex ids, lo, hi)] in the package frame"
    o=objs[name]; me=o.data; p=list(range(len(me.vertices))); seen={}
    def f(a):
        while p[a]!=a: p[a]=p[p[a]]; a=p[a]
        return a
    for v in me.vertices:
        k=tuple(round(c,4) for c in v.co)
        if k in seen: p[f(v.index)]=f(seen[k])
        else: seen[k]=v.index
    for e in me.edges: p[f(e.vertices[0])]=f(e.vertices[1])
    g={}
    for i in range(len(p)): g.setdefault(f(i),[]).append(i)
    r=[]
    for q in g.values():
        c=[o.location+me.vertices[i].co for i in q]; r.append((q,V([min(a[i] for a in c) for i in range(3)]),V([max(a[i] for a in c) for i in range(3)])))
    return r
def edit(pack,name,drop=None,add=((),()),expect=None,move=None,sharp=None):
    "drop pieces, move pieces, append faces; new faces are flat unless sharp is given"
    import bmesh
    o=objs[name]; bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); kill=[]; n=0
    for q,lo,hi in comps(name) if drop or move else ():
        if drop and drop(lo,hi): kill+=[bm.verts[i] for i in q]; n+=1
        elif move and move[0](lo,hi):
            n+=1
            for i in q: bm.verts[i].co=move[1](o.location+bm.verts[i].co)-o.location
    assert expect is None or n==expect,(name,'pieces',n,'expected',expect)
    bmesh.ops.delete(bm,geom=kill,context='VERTS'); vs=[bm.verts.new(V(v)-o.location) for v in add[0]]
    for f in add[1]:
        q=bm.faces.new([vs[i] for i in f]); q.smooth=sharp is not None
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]); bm.to_mesh(o.data); bm.free()
    if sharp is not None: o.data.set_sharp_from_angle(angle=sharp)
    out[pack].add(name); return n
class Bag:
    "collects new faces per colour in lot coordinates; s=-1 mirrors x like the dealer lot"
    def __init__(b,s=1): b.d={}; b.s=s; b.m=M.Identity(4)
    def put(b,c,vs,fs):
        A,F=b.d.setdefault(c,([],[])); n=len(A)
        for v in vs: p=b.m@V(v); A.append((p.x*b.s,p.y,p.z))
        F.extend(tuple(n+i for i in(f if b.s>0 else reversed(f))) for f in fs)
    def box(b,c,x,y,z,w,d,h,bottom=True):
        q=[(x+i*w/2,y+j*d/2,z+k*h/2) for k in(-1,1) for j in(-1,1) for i in(-1,1)]
        b.put(c,q,([(0,2,3,1)] if bottom else [])+[(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)])
    def rod(b,c,p,q,r=.014,n=3,caps=False):
        p,q=V(p),V(q); R=(q-p).normalized().to_track_quat('Z','Y').to_matrix()
        vs=[o+R@V((r*cos(tau*i/n),r*sin(tau*i/n),0)) for o in(p,q) for i in range(n)]
        b.put(c,vs,([tuple(reversed(range(n))),tuple(range(n,2*n))] if caps else [])+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
# ---- B1 crossings and B2 carts, both trade lots (u = x, dealer mirrored)
ZINC,SEAL,STEEL,GLASS='91A1A7','202D38','374853','9CC4D0'
def cart(b,x,y,a,z,col):
    "frame on four casters, open basket on struts and rear uprights, tapered so that carts nest"
    old=b.m; b.m=old@M.Translation((x,y,z))@M.Rotation(radians(a),4,'Z')
    fx=lambda yy:.22+.05*(yy+.42)/.84
    for s in(-1,1):
        b.rod(ZINC,(s*fx(-.42),-.42,.2),(s*fx(.44),.44,.2),.018)
        for yy in(-.36,.38):
            b.rod(SEAL,(s*fx(yy)-.021,yy,.076),(s*fx(yy)+.021,yy,.076),.076,6,True); b.box(STEEL,s*fx(yy),yy,.142,.066,.05,.116)
        b.rod(ZINC,(s*.27,.42,.19),(s*.285,.5,1.0),.018); b.rod(ZINC,(s*fx(-.1),-.1,.2),(s*.24,-.32,.54),.016)
        b.rod(ZINC,(s*.27,-.4,.94),(s*.283,.495,.95),.016)
        for yy in(-.18,.06,.3): b.rod(ZINC,(s*.268,yy,.53),(s*.276,yy,.945),.011)
    b.rod(ZINC,(-.225,-.4,.2),(.225,-.4,.2),.018)
    b.box(ZINC,0,-.4,.74,.55,.02,.43); b.box(ZINC,0,.025,.535,.545,.86,.02); b.box(col,0,.51,1.0,.62,.05,.05); b.m=old
def area(x0,x1,y0,y1,s,z=.03):
    a,c=sorted((x0*s,x1*s)); return lambda lo,hi:lo.x>a and hi.x<c and lo.y>y0 and hi.y<y1 and hi.z>z
for lot,s,acc in(('Market',1,'E36124'),('Dealer',-1,'077E82')):
    b=Bag(s); n=7; w=.5; p=.95
    for i in range(n):
        y=-30.5+(i-(n-1)/2)*p; b.put('DAD6C8',[(23.3,y-w/2,.024),(26.7,y-w/2,.024),(26.7,y+w/2,.024),(23.3,y+w/2,.024)],[(0,1,2,3)])
    edit(lot,lot+'Yard_DAD6C8',area(23.2,26.9,-33.9,-27.1,s,0),b.d.pop('DAD6C8'),6)
    b.m=M.Translation((16.2,-17,0))@M.Rotation(radians(-90),4,'Z')
    for sx in(-.75,.75):
        for i in range(3): cart(b,sx,-.2+i*.45,0,0,acc)
    b.box(STEEL,0,0,.3,.05,3.6,.06)                                   # centre rail, now on posts
    for y in(-1.75,0,1.75): b.box(STEEL,0,y,.135,.05,.05,.27,False)
    b.box(STEEL,0,1.9,.6,2.94,.05,.06)                                # end rail, was 1 cm short of the posts
    for sx in(-1.5,1.5): b.box(GLASS,sx,0,1.55,.03,3.73,1.1)          # side glass reaches the posts
    bay=area(14.3,18.1,-18.3,-15.7,s)
    edit(lot,f'{lot}Yard_{ZINC}',bay,b.d[ZINC],6*14); edit(lot,f'{lot}Yard_{SEAL}',bay,b.d[SEAL],6*4); edit(lot,f'{lot}Yard_{acc}',lambda lo,hi:bay(lo,hi) and hi.z<1.1,b.d[acc],6)
    edit(lot,f'{lot}Yard_{STEEL}',lambda lo,hi:area(14.2,18.2,-18.6,-15.4,s)(lo,hi) and (hi.z<.35 and hi.x-lo.x>3 and hi.y-lo.y<.06 and abs(lo.y+17.025)<.01 or lo.z>.5 and hi.z<.7),b.d[STEEL],2)
    edit(lot,f'{lot}Glass_{GLASS}',lambda lo,hi:area(14.3,18.1,-18.6,-15.4,s)(lo,hi) and .9<lo.z<1.1,b.d[GLASS],2)
b=Bag(1); shop=area(30.8,33.1,5.5,6.8,1)                              # the three carts inside the market
for i in range(3): cart(b,31.2+i*.75,6.1,0,.012,'E36124')
low=lambda lo,hi:shop(lo,hi) and hi.z<1.1
for c,n in((ZINC,42),(SEAL,12),('E36124',3)): edit('Market','MarketInside_'+c,low,b.d[c],n)
edit('Market','MarketInside_'+STEEL,None,b.d[STEEL])
# ---- B3 gear sign: from the roof edge onto the closed middle bay of the office front, all five factories
net=json.loads((OP.parent/'wm01/network.json').read_text()); fi=0
for i,(kind,x,y,a) in enumerate(net['sites']):
    if kind!='factory': continue
    wall=['DDA486','EED9AE','A3C2D3','EBC981','DDA486'][fi]; acc=['3B6EA2','2F827B','B4503B','F0B23F','2F827B'][fi]; fi+=1
    T=M.Translation((x,y,y*.028))@M.Rotation(radians(a),4,'Z'); I=T.inverted(); pre=next(n for n in objs if n.startswith(f'Factory{i:02}_'))[:16]
    def local(name,test):
        "piece test in the frame of the building"
        ids={}
        for q,lo,hi in comps(name):
            c=[I@(objs[name].location+objs[name].data.vertices[k].co) for k in q]; ids[tuple(lo)+tuple(hi)]=test(V([min(p[j] for p in c) for j in range(3)]),V([max(p[j] for p in c) for j in range(3)]))
        return lambda lo,hi:ids[tuple(lo)+tuple(hi)]
    sign=lambda lo,hi:lo.x>17.7 and hi.x<20.3 and lo.y>-14.3 and hi.y<-13.82 and lo.z>6.5
    pane=lambda lo,hi:lo.x>17.25 and hi.x<20.75 and lo.y>-13.95 and hi.y<-13.8 and lo.z>4.15 and hi.z<6.15
    def onto(p):
        q=I@p; return T@V((19+(q.x-19)*.9,-13.985+(q.y+13.92)*.9,5.17+(q.z-7.85)*.9))
    edit('World',pre+'F7F1E3',expect=10,move=(local(pre+'F7F1E3',sign),onto))
    back=local(pre+acc,lambda lo,hi:sign(lo,hi) and hi.y>-13.95); edit('World',pre+acc,back,expect=2,move=(local(pre+acc,lambda lo,hi:sign(lo,hi) and hi.y<-14),onto))
    edit('World',pre+'46535F',local(pre+'46535F',lambda lo,hi:sign(lo,hi) or pane(lo,hi)),expect=5); edit('World',pre+'5F9DB8',local(pre+'5F9DB8',pane),expect=1)
    edit('World',pre+wall,add=([tuple(T@V(p)) for p in((17.3,-14,4.2),(20.7,-14,4.2),(20.7,-14,6.1),(17.3,-14,6.1))],[(0,1,2,3)]))
# ---- B4 one smooth track per wheel: dark core with a lighter shoulder, both running out to a point
ctl=[(23.6,-26.6),(22.7,-23.9),(18.6,-21.6),(9,-19.6),(-2,-18.6),(-8.3,-17.4),(-11.3,-15.2),(-12,-12.2)]
c=[V(p) for p in ctl]; c=[2*c[0]-c[1]]+c+[2*c[-1]-c[-2]]; pts=[]
for k in range(1,len(c)-2):                                           # uniform cubic B-spline: no kinks, curvature continuous
    for q in range(24): t=q/24; pts.append(((1-t)**3*c[k-1]+(3*t**3-6*t*t+4)*c[k]+(-3*t**3+3*t*t+3*t+1)*c[k+1]+t**3*c[k+2])/6)
S=[0]
for u,v in zip(pts,pts[1:]): S.append(S[-1]+(v-u).length)
def at(s):
    k=min(max(next((i for i,v in enumerate(S) if v>s),len(S)-1),1),len(S)-1); t=(s-S[k-1])/(S[k]-S[k-1]); d=(pts[min(k+1,len(pts)-1)]-pts[max(k-2,0)]).normalized(); return pts[k-1].lerp(pts[k],t),V((-d.y,d.x))
L=S[-1]; N=46; ease=lambda t:(lambda u:u*u*(3-2*u))(min(1,max(0,t))); core=([],[]); edge=([],[])
def strip(B,rows):
    n=len(B[0]); w=len(rows[0]); B[0].extend(p for r in rows for p in r)
    for i in range(len(rows)-1):
        for j in range(w-1): B[1].append((n+i*w+j,n+(i+1)*w+j,n+(i+1)*w+j+1,n+i*w+j+1))
for side in(-.55,.55):
    R=[]
    for i in range(N+1):
        s=.002+(L-.004)*i/N; p,m=at(s); e=min(s,L-s); wob=.018*sin(s*1.7+side*4)+.012*sin(s*3.1)
        ci=.004+(.105+wob*.6)*ease((e-1.6)/4.5); ou=ci+.004+(.075+wob)*ease(e/3.5)
        R.append([(*(p+m*(side+o)),.016) for o in(-ou,-ci,ci,ou)])
    strip(core,[r[1:3] for r in R]); strip(edge,[r[:2] for r in R]); strip(edge,[r[2:] for r in R])
edit('Plot','Ground_A58E6B',lambda lo,hi:lo.z>.013,core,10); edit('Plot','Ground_BBA887',add=edge)
# ---- B5 planters: 20 loose ones go, the best spots beside benches and stops get one each
placed=json.loads((OP/'street/work/placed.json').read_text())['placed']; loose=[p for i,p in enumerate(placed) if i>=235 and p[0].startswith('Blumen')]; assert len(loose)==20
for k,c_,w,d,y in placed:
    if not any(c_ is p[1] for p in loose): geo.book(k,c_,w,d,y)
def inside(p,lo,hi):
    m=(lo+hi)/2; ca,sa=cos(p[4]),sin(p[4]); u,v=m.x-p[1][0],m.y-p[1][1]; return abs(ca*u+sa*v)<p[2]/2+.05 and abs(-sa*u+ca*v)<p[3]/2+.05 and hi.x-lo.x<2.1 and hi.y-lo.y<2.1
hue={}; dropped={}
for name in [n for n in objs if '_Set_' in n and n[-6:] in('C9C4B4','5E8F45','D8483B','F3B53A','F5F1E6')]:
    hits=[(lo,hi) for _,lo,hi in comps(name) if any(inside(p,lo,hi) for p in loose)]
    if not hits: continue
    for lo,hi in hits:
        j=next(j for j,p in enumerate(loose) if inside(p,lo,hi)); dropped.setdefault(j,{}).setdefault(name[-6:],0); dropped[j][name[-6:]]+=1
    edit('World',name,lambda lo,hi:any(inside(p,lo,hi) for p in loose))
for j,p in enumerate(loose):
    f=dropped[j]; flower=[k for k in f if k not in('C9C4B4','5E8F45')]; assert f['C9C4B4']==1 and f['5E8F45']==1 and len(flower)==1 and f[flower[0]]==(6 if 'kasten' in p[0] else 7),(p,f); hue[j]={'D8483B':'Red','F3B53A':'Yellow','F5F1E6':'White'}[flower[0]]
spots=[]
for k,c_,w,d,y in placed:
    if k in('Bank mit Eimer','Haltestelle'): spots.append((k,V(c_),w,y))
moved=set(); bad=[]
for k,c_,w,y in spots:
    done=False
    for j in sorted(range(20),key=lambda j:hypot(loose[j][1][0]-c_.x,loose[j][1][1]-c_.y)):
        if j in moved: continue
        box='kasten' in loose[j][0]; pw,pd=(1.85,.65) if box else (1.1,1.1); why=[]
        for sd in(-1,1):
            for back in(0,.15,.3,-.15):
                q=c_+V((cos(y),sin(y)))*sd*(w/2+.3+pw/2)+V((-sin(y),cos(y)))*back; r=geo.why(q,pw,pd,y,gap=.24)
                h=[geo.H(t) for t in geo.rect(q,pw,pd,y)+[tuple(q)]] if not r else [0,9]
                geo.cell(q); ce=geo.st['cell']; r=r or next(('new mesh' for k_ in('C9C4B4','5E8F45',geo.PAL[hue[j]]) if f'OPS_{ce}_Set_{k_}' not in objs),None)   # no extra draw calls
                if r or max(h)-min(h)>.3: why.append(r or 'slope'); continue
                z=sum(h)/len(h)
                with geo.at_((q.x,q.y,z),y): (P.flowerbox if box else P.planter)(hue[j])
                geo.book(loose[j][0],q,pw,pd,y); moved.add(j); done=True
                size=[1.8,.6,.8] if box else [1.0,1.0,.9]; cz=z+(.3 if box else .35)
                notes['newPlanters'].append(dict(kind=loose[j][0],frm=[round(t,2) for t in loose[j][1]],to=[round(q.x,3),round(q.y,3),round(z,3)],yaw=round(degrees(y),2),beside=k,colour=hue[j]))
                notes['hullsInsert'].append(dict(name='Kuebel',center=[round(q.x,3),round(q.y,3),round(cz,3)],size=size,yaw=round(degrees(y),2))); break
            if done: break
        if done: break
        bad.append((k,why))
        if len(why)==8 and box is False: break
print('planters moved',len(moved),'removed',20-len(moved)); print('spots skipped',sorted({(k,r) for k,w in bad for r in w}))
for (ce,g,k),(vs,fs) in geo.bat.items():
    name=f'OPS_{ce}_{g}_{geo.PAL[k]}'
    if name not in objs:
        me=bpy.data.meshes.new(name); objs[name]=bpy.data.objects.new(name,me); me.materials.append(geo.material(k)); orig[name]=None
    edit('World',name,add=(vs,fs),sharp=radians(37))
for j,p in enumerate(loose): notes['removedPlanters'].append(dict(kind=p[0],at=[round(t,2) for t in p[1]],movedAway=j in moved))
sm=json.loads((OP/'street/manifest.json').read_text())
for h in sm['collision']:
    if h['name'].startswith('Kuebel') and any(hypot(h['center'][0]-p[1][0],h['center'][1]-p[1][1])<.05 for p in loose): notes['hullsRemove'].append(h)
assert len(notes['hullsRemove'])==20
# ---- output: recentre, export one GLB per frame, manifest with Studio targets
src={}
for f in('street/manifest.json','houses/landmarks_manifest.json','trade/manifest-Dealer.json','trade/manifest-Market.json','plot/OP_PlotBase.manifest.json'): src.update(json.loads((OP/f).read_text())['objects'])
fold=json.loads((here/'studio_frames.json').read_text()); man=dict(asset='F1_Fixes',files={},removeOnly=[],insertOnly=[],objects={},collision=dict(remove=[],insert=[]),planters={k:notes[k] for k in('removedPlanters','newPlanters')})
def studio(frame,p):
    px,py,pz,c,s=fold[frame]; X,Y,Z=p[0]*K,p[2]*K,-p[1]*K; return [round(px+c*X+s*Z,3),round(py+Y,3),round(pz-s*X+c*Z,3)]   # Y rotation
sc=bpy.context.scene
for pack,names in out.items():
    col=bpy.data.collections.new('F1_'+pack); sc.collection.children.link(col)
    for n in sorted(names):
        o=objs[n]; me=o.data; parent={'Dealer':'Dealer','Market':'Market','Plot':'<Plot>.OPBase'}.get(pack) or('OPStreet' if n[:3]=='OPS' else 'OPTown'); path='Workspace.WerkstueckWM02.'+parent+'.'+n
        if not me.vertices: man['removeOnly'].append(path); continue
        c=[o.location+v.co for v in me.vertices]; lo,hi=[V([f(p[i] for p in c) for i in range(3)]) for f in(min,max)]; mid=(lo+hi)/2; me.transform(M.Translation(o.location-mid)); o.location=mid; me.update(); me.calc_loop_triangles(); col.objects.link(o); o.name=n
        e=src.get(n); t=len(me.loop_triangles); assert 0<t<=10000 and o.name==n,(n,t); hx=n[-6:]
        base=e or next(v for k,v in src.items() if k[:3]=='OPS' and k[-6:]==hx)
        frames=[pack] if pack!='Plot' else ['Muehle','Heide','West','Sued','Hang','Au']
        man['objects'][n]=dict(file=f'F1_Fixes{pack}.glb',center=[round(v,5) for v in mid],size=[round(v,5) for v in hi-lo],color=base['color'],transparency=base['transparency'],material=base['material'],triangles=t,trianglesOld=e['triangles'] if e else 0,
            studio=[dict(path=path.replace('<Plot>',f),position=studio(f,mid),size=[round((hi-lo)[i]*K,4) for i in(0,2,1)]) for f in frames])
        if not e: man['insertOnly'].append(path)
    f=UP/f'F1_Fixes{pack}.glb'; bpy.ops.object.select_all(action='DESELECT')
    for o in col.objects: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(f),export_format='GLB',use_selection=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False)
    man['files'][f.name]=hashlib.sha256(f.read_bytes()).hexdigest(); print(pack,'meshes',len(col.objects),'tris',sum(man['objects'][o.name]['triangles'] for o in col.objects),'old',sum(man['objects'][o.name]['trianglesOld'] for o in col.objects))
for k,q in(('remove',notes['hullsRemove']),('insert',notes['hullsInsert'])): man['collision'][k]=[dict(path='Workspace.WerkstueckWM02.OPStreet.Hulls.Kuebel',center=h['center'],size=h['size'],yaw=h['yaw'],studioPosition=studio('World',h['center']),studioSize=[round(h['size'][i]*K,3) for i in(0,2,1)]) for h in q]
(here/'manifest.json').write_text(json.dumps(man,indent=1)); json.dump({k:v for k,v in orig.items() if any(k in s for s in out.values())},open(Path(sys.argv[-1])/'orig.json','w')) if sys.argv[-2]=='--' else None
bpy.ops.wm.save_as_mainfile(filepath=str(here/'F1_Fixes.blend'),compress=True)
print('removeOnly',man['removeOnly'],'insertOnly',man['insertOnly'])
rows=['action\tpath\tposition\tsize\tyaw\tfile']
for n,o in man['objects'].items():
    for s in o['studio']: rows.append('\t'.join(('replace',s['path'],*(', '.join(map(str,s[k])) for k in('position','size')),'keep',o['file'])))
for k,t in(('remove','remove'),('insert','insert')): rows+=['\t'.join((t,h['path'],', '.join(map(str,h['studioPosition'])),', '.join(map(str,h['studioSize'])),str(h['yaw']),'collision part')) for h in man['collision'][k]]
(here/'instances.tsv').write_text('\n'.join(rows)+'\n')

"""Mesh emitters for the plot package. Metres, Z up. One closed solid per call, orientation fixed by volume."""
import bpy, json, struct, hashlib
import numpy as np
from math import sin, cos, tau, hypot
from pathlib import Path
from collections import defaultdict
from mathutils import Vector as V
GLASS='749DAC'; LAMP='FCF6DA'
groups=defaultdict(lambda:[[],[]])
solidsof=[]                         # every emission: group, key, vertex and face range, planes when convex
parts=defaultdict(list)            # group -> bounds of every solid, for the support check
state=dict(X=lambda a,b,c:(a,b,c), name=lambda g:g)
class frame:
    "Map local coordinates (and optionally group names) while emitting."
    def __init__(s,X,name=None): s.X,s.n=X,name
    def __enter__(s):
        s.o=dict(state); ox=s.o['X']; on=s.o['name']
        state['X']=lambda a,b,c:ox(*s.X(a,b,c))
        if s.n: state['name']=lambda g:on(s.n(g))
    def __exit__(s,*a): state.update(s.o)
def shift(x=0,y=0,z=0,turn=0):
    c,s=[(1,0),(0,1),(-1,0),(0,-1)][turn%4]
    return frame(lambda a,b,h:(x+a*c-b*s,y+a*s+b*c,z+h))
def add(g,c,vs,fs,closed=True):
    g=state['name'](g); vs=[V(state['X'](*v)) for v in vs]
    if closed:
        o=vs[0]; vol=0
        for f in fs:
            for i in range(1,len(f)-1): vol+=(vs[f[0]]-o).dot((vs[f[i]]-o).cross(vs[f[i+1]]-o))
        assert abs(vol)>1e-10,(g,c,vs[0])
        if vol<0: fs=[tuple(reversed(f)) for f in fs]
    A,B=groups[g+'_'+c]; n=len(A); solidsof.append((g,g+'_'+c,n,len(B),vs,fs,closed)); A.extend(vs); B.extend(tuple(i+n for i in f) for f in fs)
    parts[g].append((c,[min(v[i] for v in vs) for i in range(3)],[max(v[i] for v in vs) for i in range(3)]))
def loft(g,c,rings):
    n=len(rings[0]); vs=[p for r in rings for p in r]; fs=[tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))]
    for k in range(len(rings)-1):
        a=k*n
        for i in range(n): j=(i+1)%n; fs.append((a+i,a+j,a+n+j,a+n+i))
    add(g,c,vs,fs)
def bx(g,c,x0,x1,y0,y1,z0,z1):
    loft(g,c,[[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)] for z in(z0,z1)])
def bc(g,c,x,y,z,w,d,h): bx(g,c,x-w/2,x+w/2,y-d/2,y+d/2,z-h/2,z+h/2)
def ext(g,c,poly,a,b,axis):
    "Extrude a 2D outline along x (y,z), y (x,z) or z (x,y)."
    f={'x':lambda p,h:(h,p[0],p[1]),'y':lambda p,h:(p[0],h,p[1]),'z':lambda p,h:(p[0],p[1],h)}[axis]
    loft(g,c,[[f(p,h) for p in poly] for h in(a,b)])
def oct_(u0,u1,v0,v1,b): return [(u0+b,v0),(u1-b,v0),(u1,v0+b),(u1,v1-b),(u1-b,v1),(u0+b,v1),(u0,v1-b),(u0,v0+b)]
def cb(g,c,x0,x1,y0,y1,z0,z1,b,axis):
    "Box with chamfered long edges."
    r={'x':(y0,y1,z0,z1,x0,x1),'y':(x0,x1,z0,z1,y0,y1),'z':(x0,x1,y0,y1,z0,z1)}[axis]
    ext(g,c,oct_(*r[:4],b),r[4],r[5],axis)
def fr(g,c,x0,x1,y0,y1,z0,z1,b,face):
    "Box whose one face (e.g. 'y0','z1') is inset by b on its four sides: a panel with visible edge."
    L=[(x0,x1),(y0,y1),(z0,z1)]; a='xyz'.index(face[0]); i,j=[k for k in range(3) if k!=a]
    near,far=(L[a][1],L[a][0]) if face[1]=='0' else L[a]
    def ring(h,e):
        out=[]
        for p,q in((0,0),(1,0),(1,1),(0,1)):
            v=[0,0,0]; v[a]=h; v[i]=L[i][p]+(e if p==0 else -e); v[j]=L[j][q]+(e if q==0 else -e); out.append(tuple(v))
        return out
    s=1 if far>near else -1
    if abs(far-near)>b*1.01: loft(g,c,[ring(near,0),ring(far-s*b,0),ring(far,b)])
    else: loft(g,c,[ring(near,0),ring(far,b)])
def rod(g,c,p,q,r,n=8,r2=None,rot=.5):
    p,q=V(p),V(q); d=(q-p).normalized(); u=d.cross(V((0,0,1)) if abs(d.z)<.9 else V((1,0,0))).normalized(); w=d.cross(u); r2=r if r2 is None else r2
    loft(g,c,[[tuple(o+k*(cos((i+rot)*tau/n)*u+sin((i+rot)*tau/n)*w)) for i in range(n)] for o,k in((p,r),(q,r2))])
def lathe(g,c,x,y,prof,n=12,rot=0):
    "prof: (radius,z) from bottom to top, solid."
    loft(g,c,[[(x+r*cos((i+rot)*tau/n),y+r*sin((i+rot)*tau/n),z) for i in range(n)] for r,z in prof])
def ring(g,c,loops,n=32):
    vs=[(r*cos(i*tau/n),r*sin(i*tau/n),z) for r,z in loops for i in range(n)]; m=len(loops); fs=[]
    for k in range(m):
        a,b=k*n,(k+1)%m*n
        for i in range(n): j=(i+1)%n; fs.append((a+i,a+j,b+j,b+i))
    add(g,c,vs,fs)
def flat(g,c,polys,z):
    "Coplanar tiles facing up, no thickness."
    vs=[];fs=[]
    for p in polys:
        ar=sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p)))
        if abs(ar)<2e-3: continue
        if ar<0: p=p[::-1]
        fs.append(tuple(range(len(vs),len(vs)+len(p)))); vs+=[(x,y,z) for x,y in p]
    add(g,c,vs,fs,False)
def cull(needs):
    "Drop faces that lie inside another convex solid of the same group or of a group that must exist first."
    M=max(max(len(f) for f in s[5]) for s in solidsof); F=[];own=[]
    for i,s in enumerate(solidsof):
        for j,f in enumerate(s[5]):
            p=[s[4][k] for k in f]; n=V((0,0,0))
            for a,b in zip(p,p[1:]+p[:1]): n+=a.cross(b)
            n.normalize(); q=[v+n*.001 for v in p]; F.append(q+[q[0]]*(M-len(q))); own.append((i,j,n.z<-.9 and max(v.z for v in p)<=.031))
    F=np.array([[tuple(v) for v in q] for q in F]); lo,hi=F.min(1),F.max(1); idx=np.array([o[0] for o in own]); G=np.array([s[0] for s in solidsof])[idx]; dead=np.array([o[2] and solidsof[o[0]][0] not in('Slat',) for o in own])
    after={g:np.isin(G,[k for k in needs if g in needs[k]]) for g in needs}
    for i,s in enumerate(solidsof):
        if not s[6]: continue
        vs=np.array([tuple(v) for v in s[4]]); pl=[]
        for f in s[5]:
            p=vs[list(f)]; n=np.zeros(3)
            for a in range(len(p)): n+=np.cross(p[a],p[(a+1)%len(p)])
            if np.linalg.norm(n)<1e-9: continue
            n/=np.linalg.norm(n); pl.append((n,(p@n).max()))
        if any((vs@n).max()>d+2e-4 for n,d in pl): continue
        a,b=vs.min(0),vs.max(0)
        w=np.nonzero(~dead&(idx!=i)&after[s[0]]&(lo>=a-1e-5).all(1)&(hi<=b+1e-5).all(1))[0]
        if len(w):
            ok=np.ones(len(w),bool)
            for n,d in pl: ok&=((F[w]@n)<=d+1e-5).all(1)
            dead[w[ok]]=True
    gone=defaultdict(set)
    for k in np.nonzero(dead)[0]: i,j,_=own[k]; gone[solidsof[i][1]].add(solidsof[i][3]+j)
    n=0
    for k,x in gone.items(): n+=len(x); groups[k][1][:]=[f for i,f in enumerate(groups[k][1]) if i not in x]
    print('# verdeckte Flaechen entfernt',n,'von',len(own)); solidsof.clear()
def rgb(h): return [int(h[i:i+2],16)/255 for i in(0,2,4)]
def lin(h): return [((v+.055)/1.055)**2.4 if v>.04 else v/12.92 for v in rgb(h)]+[1]
def material(h):
    m=bpy.data.materials.get(h)
    if m: return m
    m=bpy.data.materials.new(h); m.use_nodes=True; m.diffuse_color=lin(h); p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=lin(h); p.inputs['Roughness'].default_value=.6
    if h==LAMP: p.inputs['Emission Color'].default_value=lin(h); p.inputs['Emission Strength'].default_value=2
    if h=='52FFAF': p.inputs['Emission Color'].default_value=lin(h); p.inputs['Emission Strength'].default_value=1.2
    return m
def finish(asset,out,here,collision,extra):
    "Write objects, GLB and manifest; read the GLB back and compare. Clears the emitters."
    from collections import OrderedDict
    col=bpy.data.collections.new(asset); bpy.context.scene.collection.children.link(col); rep=OrderedDict()
    for k,(vs,fs) in sorted(groups.items()):
        used=sorted({i for f in fs for i in f}); m={i:j for j,i in enumerate(used)}; vs=[vs[i] for i in used]; fs=[tuple(m[i] for i in f) for f in fs]
        lo=V([min(v[i] for v in vs) for i in range(3)]); hi=V([max(v[i] for v in vs) for i in range(3)]); mid=(lo+hi)/2
        me=bpy.data.meshes.new(k); me.from_pydata([v-mid for v in vs],[],fs); me.update()
        assert not me.validate(),k
        me.materials.append(material(k.split('_')[1])); o=bpy.data.objects.new(k,me); o.location=mid; col.objects.link(o)
        me.calc_loop_triangles(); n=len(me.loop_triangles); assert n<=10000,(k,n)
        h=k.split('_')[1]
        rep[k]=dict(center=[round(v,5) for v in mid],size=[round(v,5) for v in hi-lo],color=[round(v*255) for v in rgb(h)],
            transparency=.72 if h==GLASS else 0,material='Glass' if h==GLASS else 'Neon' if h==LAMP or h=='52FFAF' else 'SmoothPlastic',triangles=n)
    groups.clear(); bpy.context.view_layer.update()
    path=out/f'{asset}.glb'
    bpy.ops.object.select_all(action='DESELECT')
    for o in col.objects: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',export_animations=False,use_selection=True)
    f=path.read_bytes(); G=json.loads(f[20:20+struct.unpack_from('<I',f,12)[0]])
    assert len(G['nodes'])==len(rep)
    for nd in G['nodes']:
        assert not any(k in nd for k in('rotation','scale','matrix','children')); me=G['meshes'][nd['mesh']]; p,=me['primitives']
        assert G['accessors'][p['indices']]['count']==3*rep[nd['name']]['triangles'] and G['materials'][p['material']]['name']==nd['name'].split('_')[1]
    man=dict(asset=asset,sha256=hashlib.sha256(f).hexdigest(),frame='plot',objects=rep,collision=collision,**extra)
    (here/('manifest.json' if asset=='OP_Plot' else asset+'.manifest.json')).write_text(json.dumps(man,indent=1))
    print('#',asset,'Meshes',len(rep),'Dreiecke',sum(r['triangles'] for r in rep.values()),'max',max((r['triangles'],k) for k,r in rep.items()))
    t=defaultdict(int)
    for k,r in rep.items(): t[k.split('_')[0]]+=r['triangles']
    print('#',dict(t)); return col,rep

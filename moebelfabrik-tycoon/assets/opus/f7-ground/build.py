"""F7 ground: the same surface with soft normals. blender -b --factory-startup -t 4 --python-exit-code 1 -P build.py
Heights stay: triangles are only split in their own plane. The normals come from one field over the whole map:
the area weighted face normals within a few metres (Gauss). Same place, same normal, whatever mesh or triangle it is in."""
import sys,time,heapq,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from source import *
from collections import defaultdict
from mathutils.kdtree import KDTree
T0=time.time(); say=lambda *a: print(*a,round(time.time()-T0,1),flush=True)
LIMIT=60          # degrees. Ordinary meadow folds reach 54, the next one is at 79 (a sliver standing upright). Ridges are soft throughout, as before
SIGMA=(4.5,9,16)  # metres: town (8 m grid), first hills, far hills
BUDGET=.24        # extra triangles
GAIN=(1.219,1.283,1.116) # f2-install/ground.luau, Grass
S=load(); names=list(S); before=sum(len(t) for _,t,_ in S.values()); say('meshes',len(names),'triangles',before)
# ---------- One vertex list. id: points within 1.5 mm are one point, whatever mesh they are in
ridge=lambda n: kind(n)=='Ridge'
pos=[];col=[];tris=[];own=[]
for i,n in enumerate(names):
    v,t,c=S[n]; k=len(pos); pos+=list(v); col+=list(c) if c is not None else [None]*len(v); tris+=[tuple(int(j)+k for j in f) for f in t]; own+=[i]*len(t)
kd=KDTree(len(pos))
for i,p in enumerate(pos): kd.insert(p,i)
kd.balance(); pid=[-1]*len(pos)
for i,p in enumerate(pos):
    if pid[i]<0:
        for _,j,_ in kd.find_range(p,.0015):
            if pid[j]<0: pid[j]=i
lost=sum(len({pid[i] for i in t})<3 for t in tris) # triangles whose corners lie on one another
own=[o for o,t in zip(own,tris) if len({pid[i] for i in t})==3]; tris=[t for t in tris if len({pid[i] for i in t})==3]; say('without area',lost)
P=np.array(pos); F=np.array(tris); fn,area=face_normals(P[F]); isr=np.array([ridge(names[o]) for o in own])
# ---------- Hard edges: faces joined over edges below the limit make one smooth sheet
edge=defaultdict(list)
for f,t in enumerate(tris):
    for a,b in((0,1),(1,2),(2,0)): edge[tuple(sorted((pid[t[a]],pid[t[b]])))].append(f)
par=list(range(len(tris)))
def find(i):
    while par[i]!=i: par[i]=par[par[i]]; i=par[i]
    return i
hard=[]; angles=[]
for e,fs in edge.items():
    for g in fs[1:]:
        a=float(np.degrees(np.arccos(np.clip(fn[fs[0]]@fn[g],-1,1)))); angles.append(a)
        if min(area[fs[0]],area[g])<1e-4 or a<=LIMIT or isr[g]: par[find(fs[0])]=find(g)
        else: hard.append((fs[0],g,a))
sheet=defaultdict(list)
for f in range(len(tris)): sheet[find(f)].append(f)
assert all(find(a)!=find(b) for a,b,_ in hard),'a hard edge inside of a sheet'
alone={f:s for s,fs in sheet.items() if any(find(a)==s or find(b)==s for a,b,_ in hard) and area[fs].sum()<50 for f in fs}
say('folds 99/99.9/max',np.percentile(angles,[99,99.9,100]).round(1),'hard',[(round(a,1),names[own[f]]) for f,_,a in hard],'faces on their own',len(alone))
# ---------- Normal field for everything but the ridges
soft=np.array([not isr[f] and f not in alone for f in range(len(tris))]); X0,Y0=-760,-655; NX,NY=1520,1470
acc=np.zeros((3,NX*NY))
Q,A,N=P[F][soft],area[soft],fn[soft]; k=np.ceil(np.linalg.norm(Q-np.roll(Q,1,1),axis=2).max(1)/1.5).astype(int)
for q in np.unique(k):
    m=k==q; w=[((i+1/3)/q,(j+1/3)/q) for i in range(q) for j in range(q-i)]+[((i+2/3)/q,(j+2/3)/q) for i in range(q) for j in range(q-i-1)]
    w=np.array(w); w=np.c_[w,1-w.sum(1)]; xy=np.einsum('sk,tkd->tsd',w,Q[m][:,:,:2]).reshape(-1,2); c=(np.floor(xy[:,0]-X0).astype(int)*NY+np.floor(xy[:,1]-Y0).astype(int))
    for d in range(3): acc[d]+=np.bincount(c,np.repeat(N[m][:,d]*A[m]/q/q,len(w)),NX*NY)
fx,fy=np.meshgrid(np.fft.fftfreq(NX),np.fft.rfftfreq(NY),indexing='ij'); sp=np.fft.rfft2(acc.reshape(3,NX,NY)); G=[]
for s in SIGMA: G.append(np.fft.irfft2(sp*np.exp(-2*np.pi**2*s*s*(fx*fx+fy*fy)),s=(NX,NY)))
def step(t): t=np.clip(t,0,1); return t*t*(3-2*t)
def field(p):
    """Normal at places p (n,2 or 3)."""
    p=np.atleast_2d(p); x,y=p[:,0]-X0-.5,p[:,1]-Y0-.5; i,j=np.clip(np.floor(x).astype(int),0,NX-2),np.clip(np.floor(y).astype(int),0,NY-2); u,v=x-i,y-j
    g=[sum(w*q[:,i+a,j+b] for a,b,w in((0,0,(1-u)*(1-v)),(1,0,u*(1-v)),(0,1,(1-u)*v),(1,1,u*v))) for q in G]; g=[q/np.linalg.norm(q,axis=0) for q in g]
    d=np.maximum(0,np.maximum(np.abs(p[:,0])-392,np.maximum(p[:,1]-272,-288-p[:,1]))); s,t=step(d/60),step((d-60)/140)
    r=(g[0]*(1-s)+g[1]*s)*(1-t)+g[2]*t; return (r/np.linalg.norm(r,axis=0)).T
# ---------- Split where a straight blend between two corners misses the field most
nid=field(P); 
for i in range(len(pos)): nid[i]=nid[pid[i]]
nor=list(nid); live=[tuple(t) for t in tris]; dead=set(); owner=list(own); src=list(range(len(tris)))
E=defaultdict(set)
for f,t in enumerate(live):
    if soft[f]:
        for a,b in((0,1),(1,2),(2,0)): E[tuple(sorted((pid[t[a]],pid[t[b]])))].add(f)
softarea=list(area); heap=[]
def miss(e):
    a,b=e; m=(pos[a]+pos[b])/2; q=nor[a]+nor[b]; q=q/np.linalg.norm(q); return float(np.degrees(np.arccos(min(1,field(m)[0]@q))))
def push(e):
    if len(E[e])!=2: return # the border to roads, walks, yards and the shore stays as it is
    l=float(np.linalg.norm(pos[e[0]]-pos[e[1]]))
    if l<2: return
    m=miss(e); far=max(abs(pos[e[0]][0])-400,pos[e[0]][1]-280,-296-pos[e[0]][1])>0
    if m>.8: heapq.heappush(heap,(-m*min(l,16)*(.35 if far else 1),e,m))
for e in list(E): push(e)
say('edges to look at',len(heap),'worst',max(h[2] for h in heap)); room=int(before*BUDGET); added=0
while heap and added+2<=room:
    _,e,m=heapq.heappop(heap)
    if len(E.get(e,()))!=2: continue
    l=np.linalg.norm(pos[e[0]]-pos[e[1]])
    if min(np.linalg.norm(np.cross(pos[live[f][1]]-pos[live[f][0]],pos[live[f][2]]-pos[live[f][0]])) for f in E[e])<.05*l: continue # needles thinner than 5 cm
    mids={}; new=-1
    for f in list(E[e]):
        t=live[f]; j=next(j for j in range(3) if tuple(sorted((pid[t[j]],pid[t[(j+1)%3]])))==e); a,b,c=t[j],t[(j+1)%3],t[(j+2)%3]; key=tuple(sorted((a,b)))
        if key not in mids:
            i=len(pos); mids[key]=i; new=i if new<0 else new; pos.append((pos[a]+pos[b])/2); col.append(None if col[a] is None else (col[a]+col[b])/2); pid.append(new); nor.append(field(pos[new])[0])
        i=mids[key]; dead.add(f)
        for x,y in((a,b),(b,c),(c,a)): E[tuple(sorted((pid[x],pid[y])))].discard(f)
        for q in((a,i,c),(i,b,c)):
            g=len(live); live.append(q); owner.append(owner[f]); src.append(src[f])
            for x,y in((0,1),(1,2),(2,0)): E[tuple(sorted((pid[q[x]],pid[q[y]])))].add(g)
            added+=1
        added-=1
    del E[e]
    for o in {x for f in range(len(live)-4,len(live)) for x in live[f]}:
        k=tuple(sorted((pid[o],new)))
        if k[0]!=k[1]: push(k)
left=[h[2] for h in heap if len(E.get(h[1],()))==2]; say('added',added,'left',len(left),'worst left',max(left,default=0))
# ---------- Corner normals of the rest
def grouped(fs):
    """Plain area weighted corner normals inside a group of faces."""
    s=defaultdict(lambda:np.zeros(3))
    for f in fs:
        for i in tris[f]: s[pid[i]]+=fn[f]*area[f]
    return {i:v/np.linalg.norm(v) for i,v in s.items()}
rn=grouped([f for f in range(len(tris)) if isr[f]]); solo={s:grouped(sheet[s]) for s in set(alone.values())}
def corner(f,i):
    s=src[f]; return rn[pid[i]] if isr[s] else solo[alone[s]][pid[i]] if s in alone else nor[i]
# ---------- Write
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; mats={}
def lin(h): return [((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in(0,2,4)]+[1]
def mat(h,vc):
    k=h+('_VC' if vc else '')
    if k not in mats:
        m=mats[k]=bpy.data.materials.new(k); m.use_nodes=True; m.diffuse_color=lin(h); m.use_backface_culling=True; b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        b.inputs['Base Color'].default_value=lin(h); b.inputs['Roughness'].default_value=.85
        if vc:
            a=m.node_tree.nodes.new('ShaderNodeVertexColor'); a.layer_name='Pasture'; x=m.node_tree.nodes.new('ShaderNodeMixRGB'); x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[1].default_value=lin(h)
            m.node_tree.links.new(a.outputs[0],x.inputs[2]); m.node_tree.links.new(x.outputs[0],b.inputs['Base Color'])
    return mats[k]
# Mesh ids of today from the place file of 19.12.2026. F1 came later, its ids are not in the repo (null); install.luau returns all of them.
idold=json.loads((root/'old-meshes.json').read_text()); by=defaultdict(list)
for f,o in enumerate(owner):
    if f not in dead: by[o].append(f)
objs={}
for o,n in enumerate(names):
    ix,vs,cs,fs,ns={},[],[],[],[]
    for f in by[o]:
        q=[]
        for i in live[f]:
            k=tuple(np.round(pos[i],5))
            if k not in ix: ix[k]=len(vs); vs.append(pos[i]); cs.append(col[i])
            q.append(ix[k])
        fs.append(q); ns+=[tuple(corner(f,i)) for i in live[f]]
    vs=np.array(vs); lo,hi=vs.min(0),vs.max(0); c=(lo+hi)/2; h=n[-6:]; me=bpy.data.meshes.new(n); me.from_pydata([tuple(v) for v in vs-c],[],fs); me.materials.append(mat(h,cs[0] is not None)); me.update()
    assert not me.validate(verbose=True),n
    if cs[0] is not None:
        a=me.color_attributes.new(name='Pasture',type='FLOAT_COLOR',domain='POINT'); a.data.foreach_set('color',np.array(cs).ravel()); me.color_attributes.active_color=a
    me.shade_smooth(); me.normals_split_custom_set(ns); b=bpy.data.objects.new(n,me); b.location=c; sc.collection.objects.link(b)
    old=S[n][0]; assert abs(old.min(0)-lo).max()<1e-4 and abs(old.max(0)-hi).max()<1e-4,n; assert len(fs)<=10000,n
    grass=not ridge(n); rgb=[int(h[i:i+2],16) for i in(0,2,4)]
    objs[n]=dict(center=[round(float(v),5) for v in c],size=[round(float(v),5) for v in hi-lo],color=rgb,gameColor=[min(255,round(v*g)) for v,g in zip(rgb,GAIN)] if grass else rgb,material='Grass' if grass else 'SmoothPlastic',transparency=0,triangles=len(fs),trianglesBefore=len(S[n][1]),colorInGame='white, COLOR_0; Pasture only in COLOR_1 as in the F1 GLBs' if cs[0] is not None else None,oldMeshId=idold[n],file='F7_Ground.glb')
bpy.context.view_layer.update(); out=root/'F7_Ground.glb'
bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',export_animations=False,export_cameras=False,export_lights=False)
size=out.stat().st_size; assert size<15e6,size; after=sum(o['triangles'] for o in objs.values()); assert after<=before*1.25
(root/'manifest.json').write_text(json.dumps(dict(asset='F7_Ground',frame='world',sha256={out.name:hashlib.sha256(out.read_bytes()).hexdigest()},angleLimit=LIMIT,triangles=dict(before=before,after=after),objects=objs),indent=1))
bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=str(root/'Ground.blend'),compress=True)
say('DONE',len(objs),'triangles',before,after,'MB',round(size/1e6,2))
ins=root/'install.luau'; txt=ins.read_text(encoding='utf8'); a=txt.index('local DATA=[==[')+15; z=txt.index(']==]',a)
ins.write_text(txt[:a]+json.dumps({n:o['center']+o['size'] for n,o in objs.items()},separators=(',',':'))+txt[z:],encoding='utf8',newline='\n')

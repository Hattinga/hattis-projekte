"""GLB roundtrip, flicker test and clearances. blender -b --factory-startup -t 2 --python-exit-code 1 -P check.py"""
import bpy, json, re, hashlib, sys
import numpy as np
from pathlib import Path
from collections import defaultdict
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree
from math import radians
here=Path(__file__).resolve().parent; P=here.parents[2]; up=Path.home()/'RobloxUploads'
T=[]; tot={}
for a,mf in(('OP_Plot','manifest.json'),('OP_PlotBase','OP_PlotBase.manifest.json')):
    man=json.loads((here/mf).read_text()); f=up/(a+'.glb'); assert hashlib.sha256(f.read_bytes()).hexdigest()==man['sha256']
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(f)); O=man['objects']
    assert {o.name for o in bpy.data.objects}==set(O)
    for o in bpy.data.objects:
        r=O[o.name]; assert re.fullmatch(r'[A-Za-z0-9]+_[0-9A-F]{6}',o.name) and len(o.data.materials)==1
        assert (o.location-V(r['center'])).length<2e-4 and (o.dimensions-V(r['size'])).length<4e-4,o.name
        o.data.calc_loop_triangles(); assert len(o.data.loop_triangles)==r['triangles']
        if o.name.split('_')[0] in('Slat','Button'): continue
        for t in o.data.loop_triangles: T.append((a[3:]+':'+o.name,[tuple(o.matrix_world@o.data.vertices[i].co) for i in t.vertices]))
    tot[a]=(len(O),sum(r['triangles'] for r in O.values()))
print('# Import stimmt',tot)
A=np.array([t[1] for t in T]); names=[t[0] for t in T]
n=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]); ar=np.linalg.norm(n,axis=1); n/=np.maximum(ar,1e-12)[:,None]; d=(A[:,0]*n).sum(1)
def clip(p,q):
    for i in range(3):
        a,b=q[i],q[(i+1)%3]; o=[]
        for j in range(len(p)):
            c,e=p[j],p[(j+1)%len(p)]; s=lambda v:(b[0]-a[0])*(v[1]-a[1])-(b[1]-a[1])*(v[0]-a[0]); sc,se=s(c),s(e)
            if sc>=0:o.append(c)
            if (sc>0)!=(se>0) and sc!=se: k=sc/(sc-se); o.append((c[0]+(e[0]-c[0])*k,c[1]+(e[1]-c[1])*k))
        p=o
        if len(p)<3:return 0
    return abs(sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p))))/2
B=defaultdict(list)
for i in range(len(A)):
    if ar[i]>1e-7: B[tuple(np.round(n[i],2)+0.)].append(i)
hit=defaultdict(float); ex={}
for k,I in B.items():
    I=sorted(I,key=lambda i:d[i]); ax=int(np.argmax(np.abs(k))); uv=[j for j in range(3) if j!=ax]
    lo=A[I][:,:,uv].min(1); hi=A[I][:,:,uv].max(1); dd=d[I]
    for x,i in enumerate(I):
        e=np.searchsorted(dd,dd[x]+.0025)
        c=np.nonzero((lo[x+1:e]<hi[x]-1e-3).all(1)&(hi[x+1:e]>lo[x]+1e-3).all(1))[0]+x+1
        for y in c:
            j=I[y]
            if names[i][-6:]==names[j][-6:]: continue
            p,q=[[tuple(v[uv]) for v in A[z]] for z in(i,j)]
            f=lambda t:t if (t[1][0]-t[0][0])*(t[2][1]-t[0][1])-(t[1][1]-t[0][1])*(t[2][0]-t[0][0])>0 else t[::-1]
            s=clip(f(p),f(q))
            if s>2e-4: key=tuple(sorted((names[i],names[j]))); hit[key]+=s; ex.setdefault(key,(k,np.round(A[i].mean(0),2).tolist(),float(dd[y]-dd[x])))
print('# Flaechen gleicher Lage und Richtung (<2,5 mm):',len(hit))
for k,s in sorted(hit.items(),key=lambda t:-t[1])[:40]: print('  ',k,round(s,4),ex[k])
# clear opening, driving lane, quad bay and buttons
def inside(box,skip=()):
    lo,hi=np.array(box[0]),np.array(box[1]); m=((A.min(1)<hi)&(A.max(1)>lo)).all(1); return sorted({names[i] for i in np.nonzero(m)[0] if not names[i].split(':')[1].startswith(skip)})
print('# Toroeffnung 5 x 4,47 m:',inside(((-14.49,-13,.06),(-9.51,-10.0,4.47))))
print('# Quad-Platz:',inside(((-20.4,-16.8,.06),(-17.6,-13.2,1.8))))
print('# Einfahrt:',inside(((20.2,-44.9,.06),(27.8,-28,4))))
lua=(P/'tools/studio/wm02-game.server.luau').read_text(encoding='utf8'); mk=re.findall(r'(\w+)=\{(-?\d+),(-?\d+)[,}]',lua.split('local markers')[1].split('local solids')[0])
need={k:set(re.findall(r'"(\w+)"',v)) for k,v in re.findall(r'(\w+)=\{((?:"\w+",?)*)\}',(P/'tools/studio/wm02-economy.luau').read_text(encoding='utf8').split('local needs=')[1].split('M.total')[0])}
assert len(mk)==22
print('# Knoepfe geprueft',len(mk))
for k,x,y in mk:
    x,y=float(x),float(y); own=tuple(z+'_' for z in [k]+[g for g in need if k in need[g]]+['Interior'])
    r=inside(((x-.8,y-.8,.05),(x+.8,y+.8,1.6)),own)
    if r: print('#   Knopf',k,r)
# terrain under all six yards
bpy.ops.wm.open_mainfile(filepath=str(P/'assets/wm01/Werkstueck.blend')); lots=json.loads((P/'assets/wm01/network.json').read_text())['lots']
G=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('Ground')]; vs=[];fs=[]
for o in G: b=len(vs); vs+=[o.matrix_world@v.co for v in o.data.vertices]; fs+=[[i+b for i in p.vertices] for p in o.data.polygons]
t=BVHTree.FromPolygons(vs,fs)
for nme,x,y,a in lots[:6]:
    X=M.Translation((x,y,y*.028))@M.Rotation(radians(a),4,'Z'); r=[]
    for i in range(-499,500,14):
        for j in range(-449,450,14):
            h=t.ray_cast(X@V((i/10,j/10,20)),V((0,0,-1)))[0]; r.append((h.z-y*.028,i/10,j/10))
    if nme=='Au': print('# Au Westrand', {i/2:round(min(t.ray_cast(X@V((i/2,j,20)),V((0,0,-1)))[0].z-y*.028 for j in range(-44,45,4)),2) for i in range(-99,-85)})
    print('# Gelaende',nme,[round(v,4) for v in min(r)],[round(v,4) for v in max(r)],'unter -1 cm:',sum(q[0]<-.01 for q in r),'von',len(r))

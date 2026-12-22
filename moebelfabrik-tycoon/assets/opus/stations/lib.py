"""Shared helpers: kit.py primitives without image textures, capped segments, HEX names, manifest and checks."""
import sys, json, hashlib, math, random, os
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent; UP=Path(os.path.expanduser('~'))/'RobloxUploads'
sys.path.append(str(HERE.parent.parent/'opus-vergleich'))   # append: its bench.py and saw.py must never shadow ours
import bpy, bmesh, kit, numpy as np
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree
from kit import group, at, fillet, state, groups, COL
COL.update(OakLight='f0cfa0',Carton='d0a273',Tape='f3e6c8')
MAT=dict(Nickel='Metal',Copper='Metal',Glass='Glass',Lens='Neon',Run='Neon',Wait='Neon',Stop='Neon')
END=dict(Oak='OakDark',OakLight='OakDark',OakDark='Oak')
ends={'on':False}
def put(k,bm,grain=None):
    "Like kit.put, without UVs. Planks get their end grain in a second wood tone."
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.normal_update()
    X=state['m']; flip=X.determinant()<0; vs={}
    if ends['on'] and grain is None:
        s=[max(v.co[i] for v in bm.verts)-min(v.co[i] for v in bm.verts) for i in range(3)]; grain=s.index(max(s))
    for f in bm.faces:
        kk=END[k] if ends['on'] and abs(f.normal[grain])>.95 else k
        dst=groups.setdefault((state['g'],kk),bmesh.new()); ls=[l.vert for l in f.loops]
        if flip: ls.reverse()
        q=[]
        for v in ls:
            if (v,kk) not in vs: vs[v,kk]=dst.verts.new(X@v.co)
            q.append(vs[v,kk])
        dst.faces.new(q).smooth=True
    bm.free()
kit.put=put
def cap(r,s): return min(s,8 if r<.016 else 12 if r<.05 else 16 if r<.11 else 20)
def box(k,c,d,r=.004,seg=1,grain=None): kit.box(k,c,d,r,min(seg,2),grain)
def plank(k,c,d,r=.003,grain=None):
    ends['on']=True; kit.box(k,c,d,r,1,grain); ends['on']=False
def cyl(k,a,b,r,seg=20,r2=None,b_=0,bs=1): kit.cyl(k,a,b,r,cap(r,seg),r2,b_ if r>.02 else 0,1)
def ball(k,c,r,scale=(1,1,1),seg=14): kit.ball(k,c,r,scale,min(seg,8))
def lathe(k,p,c,axis,seg=24,closed=False): kit.lathe(k,p,c,axis,cap(max(a for a,_ in p),seg),closed)
def tube(k,pts,r,seg=10,bend=0,n=3,**w): kit.tube(k,pts,r,min(seg,8 if r<.03 else 12),bend,min(n,3),**w)
prism,loft,bolt=kit.prism,kit.loft,(lambda p,n,r=.009,k='Nickel',h=.005: kit.cyl(k,V(p),V(p)+V(n).normalized()*h,r,6))
def leg(k,a,b,w0,w1,r=.003):
    "Tapered square leg between two points"
    ends['on']=True
    kit.loft(k,[[V((p[0]+sx*w/2,p[1]+sy*w/2,p[2])) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))] for p,w in((a,w0),(b,w1))],True,r,2); ends['on']=False
def reset(off=(0,0,0)):
    bpy.ops.wm.read_factory_settings(use_empty=True); groups.clear(); kit.rnd.seed(7); state['m']=M.Translation(off)
def lin(h): return [((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in(0,2,4))]
def material(k):
    n='M_'+COL[k].upper(); m=bpy.data.materials.get(n)
    if m: return m
    m=bpy.data.materials.new(n); m.use_nodes=True; p=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); c=lin(COL[k])+[1]
    m.diffuse_color=c; p.inputs['Base Color'].default_value=c; p.inputs['Roughness'].default_value=kit.ROUGH.get(k,.58); p.inputs['Metallic'].default_value=.6 if k in('Nickel','Copper') else 0
    if MAT.get(k)=='Neon': p.inputs['Emission Color'].default_value=c; p.inputs['Emission Strength'].default_value=.6
    if k=='Glass': p.inputs['Alpha'].default_value=.22; p.inputs['Roughness'].default_value=.08
    return m
def bounds(o):
    a=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',a); a=a.reshape(-1,3); return a.min(0),a.max(0)
def finish(asset,frame,limit,extra,wood_names=()):
    """Write blend, GLB and manifest-<asset>.json. wood_names: groups that keep the old suffix (Large_Oak)."""
    obs={}
    for (g,k),bm in sorted(groups.items()):
        if not bm.faces: continue
        n=f'{g}_{k}' if g in wood_names else f'{g}_{COL[k].upper()}'; assert n not in obs,n
        bm.normal_update(); bmesh.ops.triangulate(bm,faces=bm.faces); me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free()
        me.materials.append(material(k)); me.set_sharp_from_angle(angle=math.radians(38))
        o=bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(o)
        w=o.modifiers.new('W','WEIGHTED_NORMAL'); w.keep_sharp=True
        new=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data=new; bpy.data.meshes.remove(me); new.name=n
        lo,hi=bounds(o); r=lambda a:[round(float(x),4) for x in a]
        obs[n]=dict(center=r((lo+hi)/2),size=r(hi-lo),color=[int(COL[k][i:i+2],16) for i in(0,2,4)],hex=COL[k].upper(),transparency=.72 if k=='Glass' else 0,material=MAT.get(k,'SmoothPlastic'),triangles=len(new.polygons))
    groups.clear(); tot=sum(o['triangles'] for o in obs.values()); by={}
    for n,o in obs.items(): g=n.rsplit('_',1)[0]; by[g]=by.get(g,0)+o['triangles']
    print('#',asset,'Meshes',len(obs),'Dreiecke',tot,by); assert tot<=limit,(tot,limit)
    UP.mkdir(exist_ok=True); glb=UP/f'OP_{asset}.glb'
    bpy.ops.export_scene.gltf(filepath=str(glb),export_apply=True); bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/f'{asset}.blend'),compress=True)
    man=dict(asset=f'OP_{asset}',sha256=hashlib.sha256(glb.read_bytes()).hexdigest(),frame=frame,triangles=tot,groups=by,objects=obs,**extra)
    (HERE/f'manifest-{asset.lower()}.json').write_text(json.dumps(man,indent=1),encoding='utf8'); verify(asset)
def flicker(obs):
    "Overlapping coplanar triangles that face the same way"
    T=[];own=[]
    for o in obs:
        co=np.array([v.co[:] for v in o.data.vertices]); o.data.calc_loop_triangles()
        for t in o.data.loop_triangles: T.append(co[list(t.vertices)]); own.append(o.name)
    T=np.array(T); n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); l=np.linalg.norm(n,axis=1); ok=l>2e-7; n=n/np.maximum(l,1e-12)[:,None]; d=(n*T[:,0]).sum(1); B={}
    for i in np.nonzero(ok)[0]:
        for h in(0,.5): B.setdefault((*np.round(n[i],2)+0.,int(math.floor(d[i]/.0004+h)),h),[]).append(i)
    bad={}
    for key,I in B.items():
        if len(I)<2: continue
        ax=np.argmax(np.abs(n[I[0]])); P=np.delete(T[I],ax,2); c=P.mean(1,keepdims=True); P=c+(P-c)*.985
        lo,hi=P.min(1),P.max(1)
        for a in range(len(I)):
            for b in np.nonzero((lo[a+1:]<hi[a]).all(1)&(hi[a+1:]>lo[a]).all(1))[0]+a+1:
                for S in(P[a],P[b]):
                    e=np.roll(S,-1,0)-S; m=np.stack((-e[:,1],e[:,0]),1); u,w=P[a]@m.T,P[b]@m.T
                    if ((u.max(0)<=w.min(0)+1e-9)|(w.max(0)<=u.min(0)+1e-9)).any(): break
                else:
                    k=(own[I[a]],own[I[b]]); bad.setdefault(k,set()).add(tuple(np.round(T[I[a]].mean(0),3).tolist()))
    return bad
def tree(obs,off=(0,0,0)):
    vs=[];fs=[]
    for o in obs:
        k=len(vs); vs+=[v.co+V(off) for v in o.data.vertices]; fs+=[[k+i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(vs,fs)
def pick(*g): return [o for o in bpy.data.objects if o.type=='MESH' and o.name.rsplit('_',1)[0] in g]
def verify(asset):
    m=json.loads((HERE/f'manifest-{asset.lower()}.json').read_text(encoding='utf8')); bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(UP/f'OP_{asset}.glb')); got={o.name:o for o in bpy.data.objects}; assert set(got)==set(m['objects']),set(got)^set(m['objects'])
    for n,e in m['objects'].items():
        o=got[n]; assert len(o.data.materials)==1 and max(abs(x) for x in o.location)<1e-6; o.data.transform(o.matrix_world); o.matrix_world=M.Identity(4); lo,hi=bounds(o)
        assert np.abs((lo+hi)/2-e['center']).max()<2e-4 and np.abs(hi-lo-e['size']).max()<2e-4 and len(o.data.polygons)==e['triangles'],n
        assert e['triangles']<=10000 and not bpy.data.images
    b=flicker(got.values()); print('#',asset,'GLB ok, Flackern',sum(map(len,b.values()))); [print('  !',k,len(v),sorted(v)[:5]) for k,v in b.items()]

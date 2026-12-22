"""Reimports the GLBs, compares them with the manifests, then tests the result against the WM-01 scene."""
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).parent))
import json
from common import *
from mathutils.bvhtree import BVHTree
UP=Path.home()/'RobloxUploads';rep={}
def close(a,b,e=.002):return all(abs(p-q)<e for p,q in zip(a,b))
def bounds(o):
    pt=[o.matrix_world@v.co for v in o.data.vertices];lo=[min(t) for t in zip(*pt)];hi=[max(t) for t in zip(*pt)]
    return [(a+b)/2 for a,b in zip(lo,hi)],[b-a for a,b in zip(lo,hi)]
S={}
for m in('manifest.json','landmarks_manifest.json'):
    man=json.loads((here/m).read_text());files={o['file'] for o in man['objects'].values()};seen=set()
    for f in sorted(files):
        b=(UP/f).read_bytes();sha=man['sha256'] if isinstance(man['sha256'],str) else man['sha256'][f];assert hashlib.sha256(b).hexdigest()==sha
        bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(UP/f));bpy.context.view_layer.update()
        for o in bpy.context.scene.objects:
            if o.type!='MESH':continue
            r=man['objects'][o.name];assert r['file']==f;c,s=bounds(o);assert close(c,r['center']) and close(s,r['size']),(o.name,c,r)
            o.data.calc_loop_triangles();assert len(o.data.loop_triangles)==r['triangles']<=10000 and len(o.data.materials)==1
            seen.add(o.name)
            S[o.name]=([tuple(o.matrix_world@v.co) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
    assert seen==set(man['objects']);rep[m]=dict(meshes=len(seen),triangles=sum(o['triangles'] for o in man['objects'].values()),collision=len(man['collision']),replaces=len(man['replaces']))
bpy.ops.wm.open_mainfile(filepath=str(here.parents[1]/'wm01/Werkstueck.blend'))
gone=set()
for m in('manifest.json','landmarks_manifest.json'):
    for n in json.loads((here/m).read_text())['replaces']:assert n in bpy.data.objects,n;gone.add(n)
def tree(sel):
    V=[];F=[];N=[]
    for o in bpy.data.objects:
        if o.type!='MESH' or o.name in gone or not sel(o.name):continue
        b=len(V);V+=[o.matrix_world@v.co for v in o.data.vertices]
        for p in o.data.polygons:F.append([b+i for i in p.vertices]);N.append(o.name)
    return BVHTree.FromPolygons(V,F),N
lay=('Meadow','Yard','Asphalt','Walk','Curb','Shingle','Water','Paving')
other,N=tree(lambda n:not n.startswith(('Ground','Skyline','City')) )
g,GN=tree(lambda n:n.startswith('Ground'))
hits={};all_=[]
for n,(V,F) in S.items():
    t=BVHTree.FromPolygons(V,F)
    for a,b in t.overlap(other):hits.setdefault(N[b].rsplit('_',1)[0],{}).setdefault(n.rsplit('_',1)[0],0);hits[N[b].rsplit('_',1)[0]][n.rsplit('_',1)[0]]+=1
rep['hits']=hits
# Positive control: the removed houses must collide with the new ones.
CV=[];CF=[]
for o in bpy.data.objects:
    if o.name in gone:
        b=len(CV);CV+=[o.matrix_world@v.co for v in o.data.vertices];CF+=[[b+i for i in p.vertices] for p in o.data.polygons]
old=BVHTree.FromPolygons(CV,CF);rep['controlOverlaps']=sum(len(BVHTree.FromPolygons(V,F).overlap(old)) for V,F in S.values());rep['testedAgainst']=len(set(N));assert rep['controlOverlaps']>0
# Lowest geometry must rest on the paving of the plot.
low={};worst=0;bad={}
for n,(V,F) in S.items():
    for v in V:
        h=g.ray_cast(Vector((v[0],v[1],v[2]+1.5)),Vector((0,0,-1)),6)
        if h[0] is None:bad['none']=bad.get('none',0)+1;continue
        dz=v[2]-h[0].z;tag=GN[h[2]].split('_')[3]
        if dz<.35 and dz>-1.4:
            low.setdefault(tag,[9,0]);low[tag][0]=min(low[tag][0],dz);low[tag][1]+=1
rep['ground']=low;rep['noGround']=bad
nat={}
for f in sorted(UP.glob('OP_Nature*.glb')):
    before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(f));bpy.context.view_layer.update()
    for o in set(bpy.data.objects)-before:
        if o.type!='MESH':continue
        t=BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[p.vertices for p in o.data.polygons])
        for n,(V,F) in S.items():
            h=len(t.overlap(BVHTree.FromPolygons(V,F))) if abs(o.matrix_world.translation.x-V[0][0])<260 else 0
            if h:nat.setdefault(o.name,{})[n]=h
rep['natureOverlap']=nat
print(json.dumps(rep,indent=1));(here/'check.json').write_text(json.dumps(rep,indent=1))
# Collision boxes: every lower corner needs building geometry close by.
from mathutils.kdtree import KDTree
A=[v for V,_ in S.values() for v in V];kd=KDTree(len(A))
for i,v in enumerate(A):kd.insert(v,i)
kd.balance();off=[]
for m in('manifest.json','landmarks_manifest.json'):
    for c in json.loads((here/m).read_text())['collision']:
        a=math.radians(c['yaw']);x,y,z=c['center'];w,d,h=c['size']
        n=sum(kd.find((x+u*w/2*math.cos(a)-v*d/2*math.sin(a),y+u*w/2*math.sin(a)+v*d/2*math.cos(a),z-h/2))[2]<.45 for u in(-1,1) for v in(-1,1))
        if n<4:off.append((c['name'],n))
print('collision corners off',len(off),off[:60])
rep=json.loads((here/'check.json').read_text());rep['collisionCornersOff']=off;(here/'check.json').write_text(json.dumps(rep,indent=1))
import collections
ol=collections.Counter()
for r in json.loads((here.parents[1]/'wm01/manifest.json').read_text()).values():
    for n,o in r['objects'].items():
        if n in gone:ol[n.split('_')[1]]+=o['triangles'];ol[n.split('_')[1]+'_n']+=1
print(ol)

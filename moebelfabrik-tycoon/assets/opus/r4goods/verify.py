"""Re-import OP_Goods7 and check it against manifest-goods7.json. flicker() copied from ../r2vehicles/verify.py.  bash run.sh verify.py"""
import sys; sys.dont_write_bytecode=True
import bpy, json, hashlib, re
from pathlib import Path
from collections import defaultdict
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree
ME=Path(__file__).resolve().parent; UP=Path.home()/'RobloxUploads'; rd=lambda p: json.loads(p.read_text(encoding='utf8')); bad=[]
def ok(c,*t):
    print('OK ' if c else 'BAD',*t)
    if not c: bad.append(t)
def bvh(tl,X=M.Identity(4)):
    vs=[X@v for t in tl for v in t]; return BVHTree.FromPolygons(vs,[(3*i,3*i+1,3*i+2) for i in range(len(tl))])
def flicker(T):
    P=defaultdict(list); hits=defaultdict(int)
    for n,tl in T.items():
        for t in tl:
            c=(t[1]-t[0]).cross(t[2]-t[0])
            if c.length<2e-6: continue
            k=c.normalized(); P[tuple(round(x,2)+0. for x in k)].append((k,k.dot(t[0]),n,t))
    def sat(a,b,k):
        for t in(a,b):
            for i in range(3):
                ax=k.cross(t[(i+1)%3]-t[i]).normalized(); A=[ax.dot(p) for p in a]; B=[ax.dot(p) for p in b]
                if min(max(A),max(B))-max(min(A),min(B))<1.5e-3: return False
        return True
    for L in P.values():
        L.sort(key=lambda q:q[1])
        for i,(k,d,n,t) in enumerate(L):
            for k2,d2,n2,t2 in L[i+1:]:
                if d2-d>4e-3: break
                if n2!=n and k.dot(k2)>.9999 and max(abs(k.dot(p-t[0])) for p in t2)<8e-4 and sat(t,t2,k): hits[(n,n2)+tuple(round(x,2) for x in sum(t,V())/3)]+=1
    return dict(hits)
g=rd(ME/'manifest-goods7.json'); g5=rd(ME.parent/'r2vehicles/manifest-goods5.json'); C=g['cells']; NAMES=[a+b for a in('Bed','Dresser') for b in('Kit','Sanded','','Paint','Carton')]
ok(set(g)==set(g5) and all(set(c)=={'origin','note','size'} for c in C.values()) and list(C)==NAMES and g['frame']=='local','manifest format as goods5, ten groups')
p=UP/'OP_Goods7.glb'; ok(hashlib.sha256(p.read_bytes()).hexdigest()==g['sha256'],'sha256',p.stat().st_size,'bytes')
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(p)); bpy.context.view_layer.update(); T={}; err=0; cnt=True
for o in list(bpy.data.objects):
    ok(o.type=='MESH' and len(o.data.materials)==1 and re.fullmatch('('+'|'.join(NAMES)+')_[0-9A-F]{6}',o.name),o.name,'one material') if o.type!='MESH' or len(o.data.materials)!=1 or '.' in o.name else None
    e=g['objects'][o.name]; T[o.name]=[[o.matrix_world@o.data.vertices[i].co for i in q.vertices] for q in o.data.polygons]; vs=[v for t in T[o.name] for v in t]; lo,hi=[V([f(v[i] for v in vs) for i in range(3)]) for f in(min,max)]
    err=max(err,((lo+hi)/2-V(e['center'])).length,((hi-lo)-V(e['size'])).length); cnt&=len(o.data.polygons)==e['triangles']
ok(set(T)==set(g['objects']),'names',len(T)); ok(err<2e-4 and cnt,'bounds error',round(err,6),'triangles',sum(map(len,T.values()))); ok(not bpy.data.images,'no textures')
G={k:[(n,t) for n in T if n.rsplit('_',1)[0]==k for t in T[n]] for k in C}; L={k:[[v-V(C[k]['origin']) for v in t] for _,t in G[k]] for k in C}; size={}
for k,tl in L.items():
    vs=[v for t in tl for v in t]; lo,hi=[V([f(v[i] for v in vs) for i in range(3)]) for f in(min,max)]; size[k]=hi-lo; lim=(.57,.42,.15) if k.endswith(('Kit','Sanded')) else(.44,.44,.6)
    ok(len(tl)<=700 and len(tl)==g['groups'][k] and all(hi[i]-lo[i]<=lim[i]+1e-4 and abs(hi[i]-lo[i]-C[k]['size'][i])<2e-4 for i in range(3)) and abs(lo.z)<2e-4 and max(abs(lo[i]+hi[i])/2 for i in(0,1))<2e-3,k,len(tl),'triangles',sum(n.rsplit('_',1)[0]==k for n in T),'meshes',[round(v,4) for v in hi-lo],'origin at bottom centre')
f=flicker(T); ok(not f,'coplanar faces of different colour',sum(f.values()),sorted({a[:2] for a in f}))
old={e['hex'] for q in ME.parent.rglob('manifest*.json') if q.parent!=ME and 'hall3' not in q.parts for e in rd(q).get('objects',{}).values() if isinstance(e,dict) and 'hex' in e}; new={e['hex'] for e in g['objects'].values()}
OWN={'4CAF3C','BFE59A','F7C21C','FFEAA0'}; ok(new-old==OWN,'only the four product tones are new',sorted(new-old)); ok(not any(e['transparency'] for e in g['objects'].values()),'no glass')
import colorsys
rgb=lambda h: V([int(h[i:i+2],16) for i in(0,2,4)]); hue=lambda h: colorsys.rgb_to_hsv(*(rgb(h)/255))[0]*360
for h in('4CAF3C','F7C21C'):
    d={k:round(abs((hue(h)-hue(o)+180)%360-180)) for k,o in dict(Stool='FF3738',Chair='00AEB2',Table='E5673B',Closet='A83DB2',StoolBox='3855FA').items()}; ok(min(d.values())>=25,h,'hue distance in degrees to the older main colours',d)
def tone(k):
    "Area-weighted colour of the faces seen from above"
    s=V(); w=0
    for n in T:
        if n.rsplit('_',1)[0]==k:
            for t in T[n]:
                c=(t[1]-t[0]).cross(t[2]-t[0])
                if c.z>.5*c.length and sum(p.z for p in t)/3>.03: s+=rgb(n[-6:])*c.z; w+=c.z
    return s/w
for a in('Bed','Dresser'): d=(tone(a+'Kit')-tone(a+'Sanded')).length; ok(d>60,a,'kit against sanded, mean tone from above',[round(q) for q in tone(a+'Kit')],[round(q) for q in tone(a+'Sanded')],'distance',round(d))
def parts(tl):
    "Loose pieces of a group"
    par=list(range(len(tl))); at={}
    def r(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    for i,t in enumerate(tl):
        for v in t: q=tuple(round(x,5) for x in v); par[r(i)]=r(at.setdefault(q,i))
    D=defaultdict(list); [D[r(i)].append(t) for i,t in enumerate(tl)]; return list(D.values())
def touch(a,b,B,gap=6e-4):
    if B[0].overlap(B[1]): return True
    return any(B[1].find_nearest(v,gap)[0] is not None for t in a for v in(*t,sum(t,V())/3)) or any(B[0].find_nearest(v,gap)[0] is not None for t in b for v in(*t,sum(t,V())/3))
for k in C:
    P=[q for n in T if n.rsplit('_',1)[0]==k for q in parts([[v-V(C[k]['origin']) for v in t] for t in T[n]])]; B=[bvh(q) for q in P]; on={i for i,q in enumerate(P) if min(v.z for t in q for v in t)<3e-4}; todo=list(on)
    while todo:
        i=todo.pop()
        for j in range(len(P)):
            if j not in on and touch(P[i],P[j],(B[i],B[j])): on.add(j); todo.append(j)
    ok(len(on)==len(P),k,'nothing floats:',len(on),'of',len(P),'pieces linked to the ground',[[round(x,3) for x in sum((v for t in P[i] for v in t),V())/(3*len(P[i]))] for i in range(len(P)) if i not in on])
for a in('Bed','Dresser'):
    c=size[a+'Carton']; ok(all(size[a+b][i]<c[i]-.003 for b in('','Paint') for i in range(3)),a,'fits into its carton'); ok(all(abs(size[a][i]-size[a+'Paint'][i])<3e-3 for i in range(3)),a,'raw and finished have the same size')
# places in the game: scaling by width as in wm02-quad.luau
FIT={k:min(1,.29/s.x) for k,s in size.items() if not k.endswith(('Kit','Sanded'))}
for k,s in FIT.items(): ok(size[k].z*s<.41 and size[k].y*s<.40,k,'scaled',[round(v*s,4) for v in size[k]],'below layer .41')
g6=rd(ME.parent/'r3goods/manifest-goods6.json'); before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(UP/'OP_Goods6.glb')); bpy.context.view_layer.update()
for k in('SofaCarton','VitrineCarton'):      # cartons of the older package for the mixed pallets
    L[k]=[[o.matrix_world@o.data.vertices[i].co-V(g6['cells'][k]['origin']) for i in q.vertices] for o in set(bpy.data.objects)-before if o.name.split('.')[0].rsplit('_',1)[0]==k for q in o.data.polygons]
    FIT[k]=.29/g6['cells'][k]['size'][0]; ok(L[k] and all(abs(size[c][i]-g6['cells'][k]['size'][i])<4e-3 for c in('BedCarton','DresserCarton') for i in range(3)),'cartons as large as',k,'(4 mm)')
X=lambda k,x,y,z,s=1: bvh(L[k],M.Translation((x,y,z))@M.Scale(s,4))
for a in(('BedCarton','DresserCarton'),('BedPaint','DresserPaint'),('Bed','Dresser'),('BedCarton','SofaCarton'),('DresserCarton','VitrineCarton'),('SofaCarton','DresserCarton'),('VitrineCarton','BedCarton')):
    B=[X(a[(n+n//4)%2],(n%2-.5)*.61+d,(n//2%2-.5)*.4,.1457+n//4*.41,FIT[a[(n+n//4)%2]]*.999) for n in range(12) for d in(-.16,.16)]; w=max(abs(v.x)*FIT[k]+.465 for k in a for t in L[k] for v in t); d=max(abs(v.y)*FIT[k]+.2 for k in a for t in L[k] for v in t)
    ok(not any(B[i].overlap(B[j]) for i in range(24) for j in range(i)) and d<=.4,'mixed pallet 24 units free (0.1 % play)',a,'half width',round(w,3),'half depth',round(d,3))
for k in('BedKit','BedSanded','DresserKit','DresserSanded'):
    A=X(k,-.305,-.2,0); ok(not any(A.overlap(b) for b in(X(k,.305,-.2,0),X(k,-.305,.2,0),X(k,-.305,-.2,.2))) ,k,'free beside each other in the pallet grid'); ok(size[k].x<=.57+1e-4 and size[k].z<.7-.08,k,'belt width and tunnel')
print('RESULT','ALL OK' if not bad else f'{len(bad)} BAD'); sys.exit(bool(bad))

"""blender -b -P patch.py -- <out dir> <json> (<pack> <frame> <old blend> <new blend> [<current blend>])...
Exports only the meshes that differ between two builds. The difference is applied face by face to the current mesh, so later repairs stay.
frame: studio position of the asset origin, x,y,z in studs."""
import bpy,sys,json,hashlib
from pathlib import Path
from collections import Counter
from mathutils import Vector as V
A=sys.argv[sys.argv.index('--')+1:];out,js=Path(A[0]),Path(A[1]);K=1/.28
def read(f):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(f) as(s,d):d.objects=s.objects
    r={}
    for o in d.objects:
        if o and o.type=='MESH' and not o.name.startswith('Market'):r[o.name]=([[tuple(o.location+o.data.vertices[i].co) for i in p.vertices] for p in o.data.polygons],o.data.materials[0].name)
    return r
def key(f):
    p=[tuple(round(c,3)+0. for c in v) for v in f];i=p.index(min(p));return tuple(p[i:]+p[:i])
def box(fs):
    q=list(zip(*[p for f in fs for p in f]));return [(min(a)+max(a))/2 for a in q],[max(a)-min(a) for a in q]
packs=[]
while len(A)>2:
    a=A[2:];n=next((i for i,x in enumerate(a) if x=='+'),len(a));packs.append(a[:n]);A=A[:2]+a[n+1:]
man=dict(files={},objects={});todo=[]
for name,frame,old,new,*cur in packs:
    o,n=read(old),read(new);c=read(cur[0]) if cur else {};fr=[float(x) for x in frame.split(',')]
    assert set(o)==set(n),set(o)^set(n)
    for k in sorted(o):
        a,b=Counter(map(key,o[k][0])),Counter(map(key,n[k][0]));gone,add=a-b,b-a
        if not gone and not add:continue
        now=c.get(k,o[k])[0];rest=[];need=sum((len(q)-2)*m for q,m in gone.items());near={}
        for q in gone:near.setdefault(q[0],[]);[near.setdefault(p,[]).append(set(q)) for p in q]
        for f in now:   # the current mesh may be triangulated
            q=key(f)
            if any(set(q)<=w for w in near.get(q[0],())):need-=len(q)-2
            else:rest.append(f)
        assert need==0,(k,"triangles of the old build are not in the current mesh",need)
        g=Counter(add)
        for f in n[k][0]:
            q=key(f)
            if g[q]>0:g[q]-=1;rest.append(f)
        (c0,s0),(c1,s1)=box(now),box(rest);S=lambda c:[round(fr[0]+c[0]*K,3),round(fr[1]+c[2]*K,3),round(fr[2]-c[1]*K,3)];Z=lambda s:[round(s[i]*K,4) for i in(0,2,1)]
        man['objects'][k]=dict(path='Workspace.WerkstueckWM02.'+('Dealer.' if k.startswith('Dealer') else 'OPTown.')+k,file=name+'.glb',position=S(c1),size=Z(s1),oldPosition=S(c0),oldSize=Z(s0),center=[round(x,5) for x in c1],sizeMetres=[round(x,5) for x in s1],triangles=sum(len(f)-2 for f in rest),trianglesOld=sum(len(f)-2 for f in now),facesOut=sum(gone.values()),facesIn=sum(add.values()))
        todo.append((name,k,rest,c1))
for name in dict.fromkeys(t[0] for t in todo):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for q,k,fs,c in todo:
        if q!=name:continue
        vs=[tuple(p[i]-c[i] for i in range(3)) for f in fs for p in f];ix=[];n=0
        for f in fs:ix.append(tuple(range(n,n+len(f))));n+=len(f)
        me=bpy.data.meshes.new(k);me.from_pydata(vs,[],ix);me.update();ob=bpy.data.objects.new(k,me);ob.location=c;bpy.context.scene.collection.objects.link(ob)
    f=out/(name+'.glb');bpy.ops.export_scene.gltf(filepath=str(f),export_format='GLB',export_animations=False);man['files'][f.name]=hashlib.sha256(f.read_bytes()).hexdigest()
js.write_text(json.dumps(man,indent=1))
for k,v in man['objects'].items():print(k,'tris',v['trianglesOld'],'->',v['triangles'],'faces -',v['facesOut'],'+',v['facesIn'],'moved' if v['position']!=v['oldPosition'] else '')
print('meshes',len(man['objects']),'max',max(v['triangles'] for v in man['objects'].values()))

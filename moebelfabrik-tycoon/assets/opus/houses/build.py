"""OP_Houses: places every home and shop of network.json, writes blend, two GLBs and the manifest."""
import json,time
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).parent))
from common import *
P=here.parents[1]/'wm01';UP=Path.home()/'RobloxUploads'
net=json.loads((P/'network.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
sites=[(i,*s) for i,s in enumerate(net['sites']) if s[0] in('home','shop')]
rng=random.Random(77)
WEIGHT=dict(giebel=7,traufe=10,walm=10,modern=11,lform=14,stadt=7,doppel=7,reihe=4,cafe=6,bakery=6,garage=6)
done=[];kits={};col=[];tris={};bad=0;use={}
for i,kind,x,y,a in sites:
    near=sorted(done,key=lambda d:math.dist(d[1:3],(x,y)))
    near=[d for d in near if math.dist(d[1:3],(x,y))<75]
    names=[t for t in(SHOPS if kind=='shop' else HOMES)]
    block=[d[3] for d in near[:3 if kind=='home' else 1]]
    names=[t for t in names if t not in block]
    # Rare types first: weight falls with every use.
    t=max(names,key=lambda t:WEIGHT[t]*rng.uniform(.75,1.25)/(1+use.get(t,0)))
    use[t]=use.get(t,0)+1
    v=variant(t,i,rng,avoid=[d[4]['wall'] for d in near[:2]])
    k=Kit()
    with k.at(x,y,y*.028,a):s=make(k,t,v,rng)
    f=flicker(k)
    if f:print('coplanar',i,t,f[:2])
    bad+=len(f);tris[i]=(t,count(k))
    # Plot containment in local coordinates.
    c,q=math.cos(math.radians(a)),math.sin(math.radians(a))
    for fs in k.faces.values():
        for face in fs:
            for p in face:
                u,w=(p[0]-x)*c+(p[1]-y)*q,-(p[0]-x)*q+(p[1]-y)*c
                assert abs(u)<11.5 and abs(w)<10.5 and p[2]>=y*.028-1e-6,(i,t,u,w,p[2])
    cell=f"{'E' if x>=0 else 'W'}_{math.floor(x/128)+5:02}_{math.floor(y/128)+4:02}"
    K=kits.setdefault(cell,Kit())
    for cc,fs in k.faces.items():K.faces.setdefault(cc,[]).extend(fs)
    for j,(ce,sz,yw) in enumerate(s['col']):
        col.append(dict(name=f'House{i:02}_{t}_{j}',site=i,center=[round(n,4) for n in ce],size=[round(n,4) for n in sz],yaw=round((yw+180)%360-180,3)))
    done.append((i,x,y,t,v))
print('types',use,'coplanar',bad)
by={}
for t,n in tris.values():by.setdefault(t,[]).append(n)
print({t:(len(l),round(sum(l)/len(l)),max(l)) for t,l in by.items()})
sc=bpy.context.scene;man=dict(asset='OP_Houses',sha256={},frame='world',objects={},collision=col,replaces=[])
for cell,K in sorted(kits.items()):
    c=bpy.data.collections.new('Houses'+cell);sc.collection.children.link(c)
    for o in objects(K,'Houses'+cell):
        c.objects.link(o);me=o.data;me.calc_loop_triangles();n=len(me.loop_triangles);assert n<=10000
        lo=[min(q) for q in zip(*[o.location+w.co for w in me.vertices])];hi=[max(q) for q in zip(*[o.location+w.co for w in me.vertices])]
        h=C[o['pal']]
        man['objects'][o.name]=dict(file=f'OP_Houses{cell[0]}.glb',center=[round((a+b)/2,5) for a,b in zip(lo,hi)],size=[round(b-a,5) for a,b in zip(lo,hi)],color=[int(h[i:i+2],16) for i in(0,2,4)],transparency=0,material=MAT.get(o['pal'],'SmoothPlastic'),triangles=n)
        del o['pal']
old=[k for r in json.loads((P/'manifest.json').read_text()).values() for k in r['objects']]
man['replaces']=sorted(k for k in old if k.startswith('Village') and k.split('_')[1] in('Home','Shop'))
bpy.context.view_layer.update()
for s in 'WE':
    bpy.ops.object.select_all(action='DESELECT')
    for o in sc.objects:o.select_set(man['objects'][o.name]['file'][9]==s)
    f=UP/f'OP_Houses{s}.glb'
    bpy.ops.export_scene.gltf(filepath=str(f),use_selection=True,export_format='GLB',export_apply=True,export_animations=False)
    man['sha256'][f.name]=hashlib.sha256(f.read_bytes()).hexdigest()
(here/'manifest.json').write_text(json.dumps(man,indent=1))
(here/'types.json').write_text(json.dumps({i:[t,v] for i,_,_,t,v in done}))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(here/'Houses.blend'),compress=True)
print('meshes',len(man['objects']),'tris',sum(o['triangles'] for o in man['objects'].values()),'max',max(o['triangles'] for o in man['objects'].values()),'replaces',len(man['replaces']),'collision',len(col))

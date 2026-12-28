"""Checks: GLB against manifest, clear of roads, pavements, buildings, props, plants, rescue points; yard clear of pads and purchases."""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).parent))
import re
from collections import defaultdict
from things import *
import mesh as K
UP=Path.home()/'RobloxUploads'; bad=0
def say(k,l,n=12):
    global bad; bad+=len(l); print('ok  ' if not l else 'FAIL',k,len(l),l[:n])
flat2=lambda t:BVHTree.FromPolygons([(p.x,p.y,0) for p in t[0]],t[1])
R_=flat2(tris(kinds('Asphalt','Walk','Curb')))
man={}
for a in('F1_Life','F1_LifePlot'):
    bpy.ops.wm.read_factory_settings(use_empty=True); m=man[a]=json.loads((here/f'manifest-{a}.json').read_text()); bpy.ops.import_scene.gltf(filepath=str(UP/f'{a}.glb')); o={x.name:x for x in bpy.data.objects if x.type=='MESH'}; e=[]
    if set(o)!=set(m['objects']): e.append('names')
    for n,x in o.items():
        q=[x.matrix_world@v.co for v in x.data.vertices]; i=m['objects'][n]; x.data.calc_loop_triangles()
        for k in range(3):
            lo,hi=min(p[k] for p in q),max(p[k] for p in q)
            if abs((lo+hi)/2-i['center'][k])>.001 or abs(hi-lo-i['size'][k])>.001: e.append(n)
        if len(x.data.loop_triangles)!=i['triangles']: e.append(n+' tris')
    say(a+' GLB = manifest',e)
def load_(f): return lib(f,lambda n:1)
L=load_('opus/f1-life/F1_Life.blend'); vs,fs=[],[]; own=[]
for o in L:
    n=len(vs); vs+=[o.matrix_basis@v.co for v in o.data.vertices]
    for p in o.data.polygons: fs.append(tuple(n+i for i in p.vertices)); own.append(o.name)
mine=BVHTree.FromPolygons(vs,fs)
pl=json.loads((here/'manifest-F1_Life.json').read_text())['places']
near=lambda p:min(pl,key=lambda k:hypot(pl[k]['center'][0]-p[0],pl[k]['center'][1]-p[1]))
def where(ids):
    d=defaultdict(int)
    for i in ids:
        c=sum((vs[j] for j in fs[i]),V((0,0,0)))/len(fs[i]); k=near(c); q=pl[k]; a=radians(-q['yaw']); u,v=c.x-q['center'][0],c.y-q['center'][1]; d[k,round(u*cos(a)-v*sin(a)),round(u*sin(a)+v*cos(a)),own[i][-6:]]+=1
    return sorted(d)
hit=[]
for i,f in enumerate(fs):
    c=sum((vs[j] for j in f),V((0,0,0)))/len(f)
    for p in [vs[j] for j in f]+[c]:
        r=R_.ray_cast(V((p.x,p.y,5)),V((0,0,-1)))
        if r[0] and p.z<gz(p.x,p.y)+7: hit.append(i); break
say('on road or pavement',where(hit))
# (61,85) from the orchard is the duck, which sits in the water of the fountain
for f in('houses/Houses','houses/Landmarks','street/OP_Street','nature/Nature'):
    t=bvh(load_(f'opus/{f}.blend')); w=[k for k in where({a for a,b in mine.overlap(t)}) if k[1:3]!=(61,85)]; say('cuts '+f,w,60)
tw=bvh(lib('wm01/Werkstueck.blend',lambda n:'_Tower_' in n)); say('cuts tower',where({a for a,b in mine.overlap(tw)}))
C=man['F1_Life']['collision']
def dist(h,x,y):
    a=radians(-h['yaw']); u,v=x-h['center'][0],y-h['center'][1]; u,v=u*cos(a)-v*sin(a),u*sin(a)+v*cos(a); return hypot(max(abs(u)-h['size'][0]/2,0),max(abs(v)-h['size'][1]/2,0))
say('tree axis closer than .6 m',[(h['name'],near(h['center'])) for h in C for t in net['trees'] if dist(h,*t[:2])<.6])
say('rescue point closer than 4 m',[(h['name'],near(h['center'])) for h in C for t in net['safe'] if dist(h,*t[:2])<4])
g=[]
for h in C:
    z=h['center'][2]-h['size'][2]/2; d=z-gz(*h['center'][:2])
    if d>.35 and not re.search('Roof|Seat|Fence|Container|Shelter|Jetty',h['name']) or d<-1.2: g.append((h['name'],near(h['center']),round(d,2)))
say('boxes off the ground',g)
# Draped surfaces must not dip below the ground
low=[]
for i,f in enumerate(fs):
    q=[vs[j] for j in f]; n=(q[1]-q[0]).cross(q[2]-q[0])
    if n.length<.02 or n.normalized().z<.97 or len(q)>3: continue
    for w in((1/3,1/3,1/3),(.5,.5,0),(0,.5,.5),(.5,0,.5)):
        p=q[0]*w[0]+q[1]*w[1]+q[2]*w[2]; d=p.z-gz(p.x,p.y)
        if -.5<d<.004: low.append(i); break
# Lawn colour at the rim of the pond and of the old square may meet the lawn around it
say('surface under the ground',[w for w in where(low) if w[3]!=LIME])
# Coplanar faces of different colours
def flicker(vs,fs,col,world_=False):
    b=defaultdict(list); O=[V(pl[near(vs[f[0]])]['center']) if world_ else V((0,0,0)) for f in fs]
    for i,f in enumerate(fs):
        q=[vs[j] for j in f]; n=(q[1]-q[0]).cross(q[2]-q[0])
        if n.length<1e-3: continue
        n.normalize(); d=n.dot(q[0]-O[i])
        b[tuple(round(v*40) for v in n)+tuple(O[i])].append((d,i,n))
    out=[]
    for l in b.values():
        l.sort(key=lambda t:t[0])
        for a in range(len(l)):
            for c in range(a+1,len(l)):
                if l[c][0]-l[a][0]>.03: break
                i,j=l[a][1],l[c][1]
                if col[i]==col[j]: continue
                p,q=[vs[k] for k in fs[i]],[vs[k] for k in fs[j]]
                if any(min(t[k] for t in p)>max(t[k] for t in q) or min(t[k] for t in q)>max(t[k] for t in p) for k in range(3)): continue
                n=l[a][2]
                if abs(n.dot(sum(q,V((0,0,0)))/len(q)-sum(p,V((0,0,0)))/len(p)))>.003: continue
                u=n.orthogonal().normalized(); w=n.cross(u); P2,Q2=[[(t.dot(u),t.dot(w)) for t in s] for s in(p,q)]
                r=K.clip(K.ccw(P2),K.ccw(Q2))
                if r and K.area(r)>.004: out.append(i)
    return out
say('coplanar world',where(flicker(vs,fs,own,True)),40)
# ---- yard
src=(A.parent/'tools/studio/wm02-game.server.luau').read_text(encoding='utf8'); block=src[src.index('local markers={'):src.index('local villa={}')]
pads={m[0]:(float(m[1]),float(m[2])) for m in re.findall(r'(\w+)=\{(-?[\d.]+),(-?[\d.]+)\}',block)}
for i in range(5): pads[f'Chair{i}']=(-34.5+4.05*i,1.6)
for n,at_ in dict(Pickup=(-30.5,-33.5),Van=(-24.5,-33.5)).items(): pads[n]=at_
for n,p in list(pads.items()):
    if n in('SofaIn','VitrineIn','HallShelfB'): pads[n+'4']=(p[0]+43,p[1]-27)
pads={n:p for n,p in pads.items() if not n.startswith('V') or n=='VitrineIn' or n=='Van'}
C=man['F1_LifePlot']['collision']; PL=load_('opus/f1-life/F1_LifePlot.blend'); pts=[(o.matrix_basis@v.co,o.name) for o in PL if o.name.startswith('LifeSite') for v in o.data.vertices]
say('yard: box closer than 2.5 m to a pad (%d pads)'%len(pads),[(h['name'],n) for h in C for n,p in pads.items() if dist(h,*p)<2.5])
trk=[(24,-45),(24,-28),(23.4,-24.5),(19,-21.5),(9,-19.6),(-2,-18.6),(-9,-17.6),(-12,-15),(-12,-10)]; way=[(a[0]+(b[0]-a[0])*i/9,a[1]+(b[1]-a[1])*i/9) for a,b in zip(trk,trk[1:]) for i in range(10)]
say('yard: closer than 5 m to the drive',[h['name'] for h in C if min(dist(h,*p) for p in way)<5])
# What can stand while the site is still there: everything but the halls, store and market that remove it
keep=dict(Hall=(-39.4,-6.6,-12.9,15.4),Quad=(-20.2,-17.8,-17.5,-12),Pickup=(-32.5,-28.5,-42,-32),Van=(-26.5,-22.5,-42,-32),Truck=(-2.6,1.4,-9,5),TruckBig=(43.2,47,17,27),HedgeW=(-49.6,-45.6,-41.6,41.6),HedgeE=(45.6,49.6,-41.6,41.6),FenceN=(-50,50,44.4,44.8),FenceW=(-20,19.8,-44.8,-44.1),FenceE=(28,50,-44.8,-44.1),Lines=(-38.7,-19.3,-41.1,-34.9),Curbs=(-37.5,-20.5,-40.8,-40.3),Statue=(-38.9,-37.1,-23.5,-21.7),Portal=(17,30.5,-45,-28))
say('yard: inside a kept footprint',sorted({(k,n,round(p.x),round(p.y)) for p,n in pts for k,(a,b_,c,d) in keep.items() if a<p.x<b_ and c<p.y<d}))
old=[o for o in lib('opus/plot/Plot.blend',lambda n:re.match('Site_|Survey_',n))]; T=bvh(old)
vs,fs,own=[],[],[]
for o in PL:
    n=len(vs); vs+=[o.matrix_basis@v.co for v in o.data.vertices]
    for p in o.data.polygons: fs.append(tuple(n+i for i in p.vertices)); own.append(o.name)
say('yard: cuts old site props',sorted({tuple(round(t) for t in vs[fs[a][0]][:2]) for a,b in BVHTree.FromPolygons(vs,fs).overlap(T) if own[a].startswith('LifeSite')}))
say('yard: coplanar',sorted({tuple(round(t) for t in vs[fs[i][0]][:2]) for i in flicker(vs,fs,own)}))
n1,n2=[sum(i['triangles'] for n,i in man[a]['objects'].items() if not n.startswith('LifeTrack')) for a in man]   # the tracks count for f1-fixes
print('triangles',n1,'+ 6 x',n2,'=',n1+6*n2); say('budget',[] if n1+6*n2<=60000 else ['over']); print('problems',bad)

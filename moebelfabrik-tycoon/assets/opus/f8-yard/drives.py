"""White marks of the driveways, one mesh per yard, laid exactly on the asphalt of ../f8-ground/Ground.blend (the asphalt itself belongs to f8-ground). bash run.sh drives.py
Run again when the ground changes. Writes F8_Drives.glb and the part "drives" of manifest.json, so run it after build.py. Frame: the yard, z=0 at its height (old origin)."""
import sys; from pathlib import Path
sys.dont_write_bytecode=True; me_=Path(__file__).resolve().parent; sys.path[:0]=[str(me_),str(me_.parent/'f8-ground')]
import lib
from lib import *
import plan,world
from world import np,YARDS,road as street,arrays,opened
from net import TOR,HOF,Z
here=me_; WHI='F4F1E4'; LINE=.012; CX=(TOR['x0']+TOR['x1'])/2; Y0=TOR['y']
ob=[o for o in opened(me_.parent/'f8-ground/Ground.blend') if o.name.startswith('Ground_')]
ALL=[(o.name.split('_')[3],*arrays(o)) for o in ob]; have={o.name for o in ob}; print('new asphalt meshes',sum('Asphalt' in n for n in have))
ALL+=[(o.name.split('_')[3],*arrays(o)) for o in opened(world.WM01) if o.name.startswith('Ground_') and '_Asphalt_' in o.name and o.name not in have|world.replaced()]   # cells the ground package left as they are
ob=ob+[0]*(len(ALL)-len(ob)); T3=np.concatenate([v[t] for k,v,t in ALL]); TAG=np.concatenate([[k]*len(t) for k,v,t in ALL]); print('ground meshes',len(ob),'triangles',len(T3))
def clip(poly,n,d):
    "keeps the side n.p<=d of a flat polygon with heights"
    r=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        x,y=a[:2]@n-d,b[:2]@n-d
        if x<=1e-9: r.append(a)
        if (x<-1e-9 and y>1e-9) or (x>1e-9 and y<-1e-9): r.append(a+(b-a)*(x/(x-y)))
    return r
rep={}; info={}
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.preferences.filepaths.save_version=0
for name,y in YARDS.items():
    L=T3.copy(); L[:,:,:2]=y.local(T3[:,:,:2]); L[:,:,2]-=y.z; near=(TAG=='Asphalt')&(np.abs(L[:,:,0].mean(1)-CX)<14)&(L[:,:,1].mean(1)>Y0-62)&(L[:,:,1].min(1)<Y0-1e-3); L=L[near]
    # edge of the street on the middle of the drive, and its direction there
    f=lambda u,v: float(street(y.world((u,v)))); a,b=Y0,Y0
    while f(CX,b)>0: b-=.25
    a=b+.25
    for _ in range(40):
        m=(a+b)/2
        if f(CX,m)>0: a=m
        else: b=m
    e=a; n=np.array([f(CX+.05,e)-f(CX-.05,e),f(CX,e+.05)-f(CX,e-.05)]); n/=-np.linalg.norm(n); d=n@np.array((CX,e))                       # n points into the street
    def take(polys,z,g,col):
        ix={}; vs=[]; fs=[]
        def vid(p):
            k=tuple(np.round(p*500).astype(int)[:2])
            for i in(-1,0,1):
                for j in(-1,0,1):
                    if (k[0]+i,k[1]+j) in ix: return ix[k[0]+i,k[1]+j]
            ix[k]=len(vs); vs.append((float(p[0]),float(p[1]),float(p[2]+z))); return ix[k]
        for q in polys:
            i=[vid(p) for p in q]; i=[a for a,b in zip(i,i[1:]+i[:1]) if a!=b]
            if len(set(i))<3 or len(set(i))!=len(i): continue
            ar=sum(vs[a][0]*vs[b][1]-vs[b][0]*vs[a][1] for a,b in zip(i,i[1:]+i[:1]))
            if abs(ar)<1e-4: continue
            fs.append(tuple(i if ar>0 else i[::-1]))
        if fs: add(g,col,vs,fs,False)
    g='Drive'+name
    def mark(quad):
        q=np.array(quad,float); out=[]
        for t in L:
            poly=[p for p in t]
            for a,b in zip(q,np.roll(q,-1,0)):
                m=np.array((b[1]-a[1],-(b[0]-a[0]))); m/=np.linalg.norm(m); poly=clip(poly,m,m@a)
                if len(poly)<3: break
            if len(poly)>2: out.append(poly)
        return out
    R=lambda x0,x1,y0,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]; M=[]
    end=e+2.0; v=Y0-1.2
    while v-1.8>end: M+=mark(R(CX-.07,CX+.07,v-1.8,v)); v-=3.9
    # stop line on the right hand side when leaving, parallel to the street
    t=np.array((-n[1],n[0])); t=t if t[0]<0 else -t; c=np.array((CX,e))-n*1.1; M+=mark((lambda a,b,w:[tuple(a-w),tuple(b-w),tuple(b+w),tuple(a+w)])(c+t*3.7,c+t*.25,n*.17) if np.cross(-t,n)>0 else (lambda a,b,w:[tuple(a+w),tuple(b+w),tuple(b-w),tuple(a-w)])(c+t*3.7,c+t*.25,n*.17))
    take(M,LINE,g,WHI)
    prof=[]
    from mathutils.bvhtree import BVHTree
    B=BVHTree.FromPolygons([V(p) for p in L.reshape(-1,3)],[(3*i,3*i+1,3*i+2) for i in range(len(L))])
    for v in np.r_[np.arange(Y0-.01,e,-2),e+.02]: h=next((h for k in(0,.013,-.017,.05,-.05,.1) for h in[B.ray_cast(V((CX+k,v+k/3,50)),V((0,0,-1)))] if h[0]),None); h or print('line no asphalt',name,v,e); h and prof.append([round(float(v),2),round(h[0].z,3)])
    info[name]=dict(origin=[round(y.ox,3),round(y.oy,3),round(y.z,3)],yaw=y.yaw,length=round(Y0-e,2),toStreetEdge=round(float(e),2),streetNormal=[round(float(c_),4) for c_ in n],steepest=round(max(abs((b[1]-a[1])/(b[0]-a[0])) for a,b in zip(prof,prof[1:]) if a[0]!=b[0])*100,1),profile=prof)
col=bpy.data.collections.new('F8_Drives'); bpy.context.scene.collection.children.link(col)
for k,(vs,fs) in sorted(groups.items()):
    used=sorted({i for f_ in fs for i in f_}); ix={i:j for j,i in enumerate(used)}; vs=[vs[i] for i in used]; fs=[tuple(ix[i] for i in f_) for f_ in fs]
    lo=V([min(v[i] for v in vs) for i in range(3)]); hi=V([max(v[i] for v in vs) for i in range(3)]); mid=(lo+hi)/2; me=bpy.data.meshes.new(k); me.from_pydata([v-mid for v in vs],[],fs); me.update(); me.validate(); h=k.split('_')[1]; me.materials.append(material(h)); o=bpy.data.objects.new(k,me); o.location=mid; col.objects.link(o); me.calc_loop_triangles(); o.select_set(True)
    info[k[5:].split('_')[0]].setdefault('objects',{})[k]=dict(center=[round(c,5) for c in mid],size=[round(c,5) for c in hi-lo],color=[round(c*255) for c in rgb(h)],transparency=0,material='SmoothPlastic',triangles=len(me.loop_triangles))
bpy.context.view_layer.update(); bpy.ops.export_scene.gltf(filepath=str(here/'F8_Drives.glb'),export_format='GLB',export_animations=False,use_selection=True)
sha=hashlib.sha256((here/'F8_Drives.glb').read_bytes()).hexdigest(); src=hashlib.sha256((me_.parent/'f8-ground/F8_Ground.glb').read_bytes()).hexdigest()
man=json.loads((here/'manifest.json').read_text()); man['drives']=dict(asset='F8_Drives',sha256=sha,ground=src,frame='yard, z=0 at the yard; marks only, asphalt and collision come from f8-ground',lift=LINE,yards=info); (here/'manifest.json').write_text(json.dumps(man,indent=1))
bpy.ops.wm.save_as_mainfile(filepath=str(here/'Drives.blend'))
for n,v in info.items(): print('#',n,{k:v[k] for k in('length','steepest')},{k:o['triangles'] for k,o in v['objects'].items()})

"""Fit a shared invisible collision surface to WM-01's final Blender triangles."""
from pathlib import Path
import tempfile,json
import numpy as np
from scipy.spatial import Delaunay
from scipy.spatial.distance import cdist
from shapely import STRtree,Polygon,Point
from shapely.geometry import box
root=Path(__file__).resolve().parents[2]
src=json.loads(Path(tempfile.gettempdir(),'wm01.json').read_text())
assert len(src['sites'])==94 and len(src['marks'][0][0])==3
samples={}; priority={'Asphalt':.025,'Curb':.035,'Yard':.02,'Paving':.06,'Walk':.05,'Meadow':.14}
for k,v,faces in src['layers']:
    for x,y,z in v:
        if not (-420<x<420 and -277<y<316):continue
        samples[x,y]=(z,min(samples.get((x,y),(0,100))[1],priority.get(k,.25)))
xyz=np.array([[x,y,z,t] for (x,y),(z,t) in samples.items()])
xy=xyz[:,:2]
chosen=set()
for axis in [0,1]:
    chosen.update([xy[:,axis].argmin(),xy[:,axis].argmax()])
chosen.update(np.where((np.abs(xy[:,0])%40==0)&(np.abs(xy[:,1])%40==0))[0])
from scipy.spatial import ConvexHull
chosen.update(ConvexHull(xy).vertices)
for step in range(60):
    ids=np.array(sorted(chosen))
    tri=Delaunay(xy[ids])
    faces=ids[tri.simplices]
    which=tri.find_simplex(xy,tol=1e-8)
    assert min(which)>=0
    m=tri.transform[which]
    weights=np.einsum('ijk,ik->ij',m[:,:2,:],xy-m[:,2,:])
    weights=np.c_[weights,1-weights.sum(axis=1)]
    err=abs(np.sum(weights*xyz[faces[which],2],axis=1)-xyz[:,2])
    ratio=err/xyz[:,3]
    if ratio.max()<=1.001:break
    add={}
    for i in np.where(ratio>1)[0]:
        j=which[i]
        if j not in add or ratio[i]>ratio[add[j]]:add[j]=i
    chosen.update(add.values())
assert ratio.max()<=1.001
out=[]
for face in faces:
    pts=xyz[face,:3]
    out.append([round(x,4) for x in pts.flatten()])
dest=root/'assets/wm02'
dest.mkdir(exist_ok=True)
(dest/'ground.json').write_text(json.dumps(out,separators=(',',':')))
print(len(out),'triangles',len(xyz),'samples',err[xyz[:,3]<=.025].max(),'road/yard max',err.max())

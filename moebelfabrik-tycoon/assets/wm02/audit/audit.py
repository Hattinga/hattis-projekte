"""Candidate screen for same-facing coplanar overlap. Run after extract.py."""
from pathlib import Path
import tempfile,sys,json
import numpy as np
import shapely as sh
from collections import defaultdict
root=Path(__file__).parent
tmp=Path(tempfile.gettempdir())/'WM02F'
def inspect(p):
    data=np.load(p)
    coords,owner,names=data['tri'],data['owner'],data['names']
    x,y,z=coords.transpose(1,0,2)
    normal=np.cross(y-x,z-x)
    area=np.linalg.norm(normal,axis=1)
    normal/=np.maximum(area,1e-14)[:,None]
    keys=np.column_stack([np.rint(normal*1000),np.rint((normal*x).sum(axis=1)*1000)]).astype('i4')
    order=np.lexsort(keys.T)
    cuts=np.r_[0,np.flatnonzero((keys[order][1:]!=keys[order][:-1]).any(axis=1))+1,len(order)]
    lower=coords.min(axis=1);upper=coords.max(axis=1)
    pairs=[]
    for a,b in zip(cuts[:-1],cuts[1:]):
        if b-a<2:continue
        ix=order[a:b]
        if len(ix)<48:
            i,j=np.triu_indices(len(ix),1)
            i,j=ix[i],ix[j]
        else:
            axes=np.roll([0,1,2],-normal[ix[0]].__abs__().argmax())[1:]
            boxes=sh.box(*lower[ix][:,axes].T,*upper[ix][:,axes].T)
            u,v=sh.STRtree(boxes).query(boxes)
            i,j=ix[u[u<v]],ix[v[u<v]]
        retain=(np.minimum(upper[i],upper[j])-np.maximum(lower[i],lower[j])>=-.00015).all(axis=1)
        if retain.any():pairs.append(np.column_stack([i[retain],j[retain]]))
    events=defaultdict(lambda:[0,0,None,0])
    if pairs:
        i,j=np.concatenate(pairs).T
        close=(np.abs(((coords[j]-x[i,None,:])*normal[i,None,:]).sum(axis=2)).max(axis=1)<.00015)&(area[i]>.0001)&(area[j]>.0001)
        i,j=i[close],j[close]
        drop=np.abs(normal[i]).argmax(axis=1)
        for k in range(3):
            u,v=i[drop==k],j[drop==k]
            if not len(u):continue
            axes=[q for q in range(3) if q!=k]
            l,r=coords[u][:,:,axes],coords[v][:,:,axes]
            # Shared borders have no area.
            mask=(np.minimum(l.max(axis=1),r.max(axis=1))-np.maximum(l.min(axis=1),r.min(axis=1))>.00001).all(axis=1)
            l,r,u,v=l[mask],r[mask],u[mask],v[mask]
            if not len(u):continue
            poly=sh.intersection(sh.polygons(l),sh.polygons(r))
            delta=sh.area(poly)/np.abs(normal[u,k])
            for t in np.flatnonzero(delta>.00005):
                a,b=u[t],v[t]
                key=tuple(sorted([str(names[owner[a]]),str(names[owner[b]])]))
                event=events[key]
                event[0]+=delta[t];event[1]+=1
                if delta[t]>event[3]:
                    xy=sh.centroid(poly[t])
                    point=x[a].copy()
                    point[axes]=[xy.x,xy.y]
                    point[k]+=(normal[a]@(x[a]-point))/normal[a,k]
                    event[2]=[point.round(4).tolist(),normal[a].round(4).tolist()]
                    event[3]=delta[t]
    rows=[dict(pair=k,area=round(v[0],6),pairs=v[1],sample=v[2]) for k,v in sorted(events.items(),key=lambda kv:-kv[1][0])]
    summary=dict(source=str(data['src']),meshes=len(names),triangles=len(coords),findings=rows)
    (root/(p.stem+'.json')).write_text(json.dumps(summary,indent=1))
    print(p.stem,len(rows),rows[:1],flush=True)
files=sorted(tmp.glob('*.npz'),key=lambda p:(0 if p.name.startswith('wm02') else 1 if p.name.startswith('wm01') else 2,p.name))
for p in files:
    if len(sys.argv)==1 or any(k in p.name for k in sys.argv[1:]):inspect(p)


"""Project sloped triangles onto a bounded grade with fixed parcel heights."""
import numpy as np
from math import hypot
def smooth(data):
    points={};values=[];locked=set();faces=[];tags=[]
    for tag,v,fs in data['layers']:
        ids=[]
        for x,y,z in v:
            if (x,y) not in points:
                points[x,y]=len(values);values.append((x,y,z))
            ids.append(points[x,y])
        if tag in ('Yard','Paving'):locked.update(ids)
        if tag in ('Asphalt','Curb','Walk','Meadow'):
            for f in fs:
                if tag=='Meadow' and (abs(v[f[0]][0])>394 or abs(v[f[0]][1])>220):continue
                faces.append([ids[i] for i in f]);tags.append(tag)
    points3=np.array(values); idx=np.array(faces)
    z=points3[:,2].copy()
    a,b,c=points3[idx,:2].transpose(1,0,2)
    dx,dy=(b-a).T;ex,ey=(c-a).T
    det=dx*ey-dy*ex
    gx=np.stack([dy-ey,ey,-dy],axis=1)/det[:,None]
    gy=np.stack([ex-dx,-ex,dx],axis=1)/det[:,None]
    free=~np.isin(idx,list(locked))
    limits=np.array([.093 if t=='Asphalt' else .21 if t!='Meadow' else .48 for t in tags])
    from scipy import sparse
    import osqp
    mask=(np.array(tags)=='Asphalt')&(det>.000001)
    unique,ids=np.unique(idx[mask].ravel(),return_inverse=True)
    n=len(unique)
    fixed=np.isin(unique,list(locked))
    eye=sparse.eye(n,format='csc')
    mats=[]
    for angle in np.arange(4)*np.pi/4:
        weights=(np.cos(angle)*gx[mask]+np.sin(angle)*gy[mask]).ravel()
        mats.append(sparse.coo_matrix((weights,(np.arange(len(weights))//3,ids.ravel())),shape=(mask.sum(),n)))
    A=sparse.vstack([*mats,eye],format='csc')
    lower=np.r_[np.full(4*mask.sum(),-.095),np.where(fixed,z[unique],-np.inf)]
    upper=np.r_[np.full(4*mask.sum(),.095),np.where(fixed,z[unique],np.inf)]
    solver=osqp.OSQP()
    solver.setup(P=eye,q=-z[unique],A=A,l=lower,u=upper,verbose=False,eps_abs=.00001,eps_rel=.000001,max_iter=15000)
    res=solver.solve()
    print('grade',res.info.status,res.info.prim_res)
    assert res.info.prim_res<.003
    z[unique[~fixed]]=res.x[~fixed]
    free&=~np.isin(idx,unique)
    for step in range(60):
        hs=z[idx]
        px=np.sum(gx*hs,axis=1);py=np.sum(gy*hs,axis=1)
        slope=np.hypot(px,py)
        bad=(slope>limits+.0001)&(det>.000001)&free.any(axis=1)
        if not bad.any():break
        grad=(gx[bad]*px[bad,None]+gy[bad]*py[bad,None])*free[bad]/slope[bad,None]
        delta=grad*((slope[bad]-limits[bad])/np.maximum(1e-14,(grad*grad).sum(axis=1)))[:,None]
        ids=idx[bad].ravel()
        z-=np.bincount(ids,weights=delta.ravel(),minlength=len(z))/np.maximum(1,np.bincount(ids,minlength=len(z)))
    print('Road max',slope[np.array(tags)=='Asphalt'].max(),'dz',max(abs(z-points3[:,2])))
    for tag,v,fs in data['layers']:
        v[:]=[(x,y,z[points[x,y]]) for x,y,_ in v]
    # Sample the actual triangles for markings and vegetation.
    from shapely import STRtree,Polygon,Point
    tris=[np.array([v[i] for i in f]) for tag,v,fs in data['layers'] for f in fs]
    tree=STRtree([Polygon(t[:,:2]) for t in tris])
    def surf(x,y):
        p=Point(x,y)
        matches=tree.query(p,predicate='intersects')
        if not len(matches):return 0
        a,b,c=tris[matches[0]]
        u,v=np.linalg.solve(np.stack([(b-a)[:2],(c-a)[:2]],axis=1),[x-a[0],y-a[1]])
        return a[2]+u*(b[2]-a[2])+v*(c[2]-a[2])
    for key in ['lights','safe','trees','details','rocks']:
        data[key]=[(x,y,surf(x,y),*args) for x,y,_,*args in data[key]]
    data['marks']=[[(x,y,surf(x,y)) for x,y in pair] for pair in data['marks']]
if __name__=='__main__':
    from conform import conform
    import tempfile,json
    from pathlib import Path
    p=Path(tempfile.gettempdir(),'wm01.json')
    d=json.loads(p.read_text())
    conform(d['layers'])
    smooth(d)
    p.write_text(json.dumps(d))

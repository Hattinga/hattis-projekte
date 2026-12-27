"""bash run.sh verify_fence.py : drive surface up to the new fence at Heide, without the wedges F1 took out of the place."""
import sys; D=__file__.replace(chr(92),'/').rsplit('/',1)[0]; sys.path.insert(0,D)
from world import *
src=open(D+'/geo.py').read(); C=json.loads((root/'collision.json').read_text()); J=np.array(json.loads((assets/'wm02/ground.json').read_text())).reshape(-1,3,3); F=np.array(json.loads((assets/'opus/f1-horizon/manifest.json').read_text())['fence'],float)
exec(src[src.index('def outside'):src.index('gone={}')])
rem={i for c in C.values() for i in c['removed']}; K=[]
for i,t in enumerate(J):
    if i in rem or t[:,0].max()<-60 or t[:,0].min()>25 or t[:,1].max()<255 or t[:,1].min()>300: 
        if i not in rem: K.append(t)
        continue
    a,b,d=[np.array((p[0],p[2],-p[1]))/.28 for p in t]; l=lambda u,v: np.linalg.norm(u-v)
    if l(a,b)>l(b,d): a,d=d,a
    if l(a,d)>l(b,d): a,b=b,a
    e=(d-b)/l(d,b); h=b+e*((a-b)@e)
    for q in(b,d):
        if l(a,h)>=.002 and l(q,h)>=.002:
            m=(a+q)/2*.28
            if outside(np.array((m[0],-m[2])))<=np.sqrt(.42**2+l(a,h)**2+l(q,h)**2)*.14+2: K.append(np.array([(p[0]*.28,-p[2]*.28,p[1]*.28) for p in(a,q,h)]))
K=np.array(K+[np.array(t).reshape(3,3) for c in C.values() for t in c['triangles']]); S=Surface(K)
g=np.stack(np.meshgrid(np.arange(-50.03,-4,.5),np.arange(262.03,283.2,.5),indexing='ij'),-1).reshape(-1,2)
g=g[(g[:,1]<271)|(g[:,0]>-31)]; z=S.z(g); print('samples',len(g),'holes',int(np.isnan(z).sum()),g[np.isnan(z)][::20].tolist()[:20])
assert not np.isnan(z).any()

"""bash run.sh geo.py, after export.py : outlines of yards, driveways and the two gone house plots for install.luau -> geo.json."""
import sys; from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import *
C=json.loads((root/'collision.json').read_text()); J=np.array(json.loads((assets/'wm02/ground.json').read_text())).reshape(-1,3,3); F=np.array(json.loads((assets/'opus/f1-horizon/manifest.json').read_text())['fence'],float)
def outside(p):
    """Distance to the old fence as in f1-horizon/remove.luau."""
    inn=False; best=1e9
    for a,b in zip(F,np.roll(F,-1,0)):
        if (b[1]>p[1])!=(a[1]>p[1]) and p[0]<(a[0]-b[0])*(p[1]-b[1])/(a[1]-b[1])+b[0]: inn=not inn
        best=min(best,float(segdist(p,a,b)))
    return -best if inn else best
gone={}
for n,c in C.items():
    k=0
    for i in c['removed']:
        a,b,d=[np.array((p[0],p[2],-p[1]))/.28 for p in J[i]]; l=lambda u,v: np.linalg.norm(u-v)
        if l(a,b)>l(b,d): a,d=d,a
        if l(a,d)>l(b,d): a,b=b,a
        e=(d-b)/l(d,b); h=b+e*((a-b)@e)
        for q in(b,d):
            if l(a,h)>=.002 and l(q,h)>=.002: m=(a+q)/2*.28; k+=outside(np.array((m[0],-m[2])))>np.sqrt(.42**2+l(a,h)**2+l(q,h)**2)*.14+2
    gone[n]=int(k)
yards={}
for n,y in YARDS.items():
    v=Y0
    while road(y.world(np.array([(24.,v)])))[0]>0: v-=.1
    way=[(28,Y0),(27.8,v),(20.2,v),(20,Y0)] if n!='Sued' else [(28,Y0),(29.8,Y0-3),(29.8,v),(18.2,v),(18.2,Y0-3),(20,Y0)]
    yards[n]=[y.world(np.array([(X0,Y1),(X1,Y1),(X1,Y0)]+way+[(X0,Y0)])).round(3).ravel().tolist()]
sites=[]
for i in GONE:
    k,x,yy,a=net['sites'][i]; w,d=size(k); c,s=cos(radians(a)),sin(radians(a)); sites.append(np.array([(x+u*c-v*s,yy+u*s+v*c) for u,v in((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))]).round(3).ravel().tolist())
(root/'geo.json').write_text(json.dumps(dict(gone=gone,yards=yards,sites=sites),separators=(',',':'))); print('DONE',gone)

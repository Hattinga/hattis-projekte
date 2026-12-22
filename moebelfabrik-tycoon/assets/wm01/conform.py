"""Close T junctions on tiled material boundaries, preserving all surface labels."""
from collections import defaultdict, Counter
from math import hypot
def conform(layers):
    edges=Counter()
    for tag,v,fs in layers:
        for i,j,k in fs:
            for a,b in [(i,j),(j,k),(k,i)]:edges[tuple(sorted((tuple(v[a]),tuple(v[b]))))]+=1
    loose=[e for e,n in edges.items() if n==1]
    endpoints=set(p for e in loose for p in e)
    cuts={}
    for a,b in loose:
        dx,dy=b[0]-a[0],b[1]-a[1]
        l=hypot(dx,dy)
        if l<.0001:continue
        row=[]
        for p in endpoints:
            if p==a or p==b:continue
            u,v=p[0]-a[0],p[1]-a[1]
            if abs(u*dy-v*dx)>.000014*l:continue
            t=(u*dx+v*dy)/l
            if .00002<t<l-.00002:row.append((t,p))
        if row:
            cuts[a,b]=[p for t,p in sorted(row)]
            cuts[b,a]=cuts[a,b][::-1]
    print('Split edges',len(cuts)//2)
    for tag,verts,fs in layers:
        out=[]
        for face in fs:
            loop=[]
            for a,b in zip(face,face[1:]+face[:1]):
                loop.append(a)
                for p in cuts.get((tuple(verts[a]),tuple(verts[b])),()):
                    loop.append(len(verts));verts.append(p)
            if len(loop)==3:out.append(face);continue
            mid=len(verts)
            verts.append(tuple(sum(verts[i][j] for i in face)/3 for j in range(3)))
            for a,b in zip(loop,loop[1:]+loop[:1]):
                out.append([a,b,mid])
        fs[:]=out
if __name__=='__main__':
    import json,tempfile
    from pathlib import Path
    p=Path(tempfile.gettempdir(),'wm01.json')
    d=json.loads(p.read_text())
    conform(d['layers'])
    p.with_name('wm01-test.json').write_text(json.dumps(d))


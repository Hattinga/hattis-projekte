from pathlib import Path
import json,itertools
d=json.loads(Path(__file__).with_name('Stock.json').read_text())
s,p=d['sizes'],d['origins']
loads=[k for k in s if k.startswith('Load')]
assert len(loads)==12
for k in loads:
    x,y,z=p[k]
    w,l,h=s[k]
    assert abs(x)+w/2<=.6 and abs(y-.56)+l/2<=.4
    if abs(z-.144)>.00001:
        assert any(abs(p[j][0]-x)+abs(p[j][1]-y)+abs(p[j][2]+s[j][2]-z)<1e-5 for j in loads)
for i,j in itertools.combinations(loads,2):
    assert any(abs(p[i][k]-p[j][k])+.00001>=(s[i][k]+s[j][k])/2 for k in range(3))
for i in range(3):
    packs=[k for k in s if k.startswith('ShelfPack'+str(i))]
    assert len(packs)==4*i
    for k in packs:
        x,y,z=p[k]
        assert abs(z-.19-.53*int(k[-2]))<.00001
        assert abs(x-(i-1)*2.1)+s[k][0]/2+.06<.76
        assert s[k][2]+.1<.468
print('12 packages supported, no overlap, 0/4/8 shelf slots checked')


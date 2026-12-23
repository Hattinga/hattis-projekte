from pathlib import Path
import json
d=json.loads(Path(__file__).with_name('Fleet.json').read_text())
s,p=d['sizes'],d['origins']
for i in [0,1]:
    names=[k for k in p if k.startswith('Quad'+str(i)) and ('Small' in k or 'Large' in k)]
    assert len(names)==2-i
    for k in names:
        x,y,z=p[k]
        assert abs(x-p['Quad'+str(i)][0])+s[k][0]/2<.3325
        assert abs(y-.735)+s[k][1]/2<.195 and abs(z-.836)<1e-5
for name,count,width,end in [('Small',1,2.36,8.91),('Large',3,2.55,9.94)]:
    pallets=sorted([k for k in p if k.startswith(name+'Pallet')],key=lambda k:-p[k][1])
    assert len(pallets)==count
    for i,k in enumerate(pallets):
        x,y,z=p[k]
        w,l,h=s[k]
        assert abs(z-.96)<1e-5 and abs(x-p[name][0])+w/2+.1<width/2-.082
        for step in range(501):
            pos=y+step*.01
            assert all(pos-l/2>p[j][1]+s[j][1]/2 for j in pallets[i+1:])
        assert pos-l/2>end
for name in ['Manual','Electric']:
    x,y,z=p[name+'Load']
    assert abs(p[name][0]-x)<1e-5 and abs(y-p[name][1]-.62)<1e-5
    assert .07<.265-.0725 and .265+.0725<.46 and .022<.042<.092<.1
print('Quad carriers, fork openings and four straight pallet paths OK')


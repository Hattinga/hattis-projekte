from pathlib import Path
from itertools import combinations
import json,struct
root=Path(__file__).parent
records=json.loads((root/'District.json').read_text())['tests']['centers']
data=(root/'District.glb').read_bytes()
scene=json.loads(data[20:20+struct.unpack_from('<I',data,12)[0]])
boxes=[]
for i,(x,y,r) in enumerate(records):
    def extents(mat):
        node=next(o for o in scene['nodes'] if o['name']==f'SixPlot{i}_'+mat)
        prim=scene['meshes'][node['mesh']]['primitives'][0]
        acc=scene['accessors'][prim['attributes']['POSITION']]
        offset=node['translation']
        return [acc['min'][0]+offset[0]-360,acc['max'][0]+offset[0]-360,
                -acc['max'][2]-offset[2],-acc['min'][2]-offset[2]]
    left,right,bottom,top=extents('Concrete')
    assert abs((right-left)*(top-bottom)-9000)<.01
    boxes.append([left,right,bottom,top])
    l,h,b,t=extents('Asphalt')
    if r==3:
        assert abs(l-126)<.001 and abs(h-left)<.001 and abs((b+t)/2-y+24)<.001
    elif r==2:
        assert abs(t+5)<.001 and abs(b-top)<.001
    else:
        assert abs(b-5)<.001 and abs(t-bottom)<.001
for (l,h,b,t),(a,c,d,e) in combinations(boxes,2):
    assert l>=c or h<=a or b>=e or t<=d
print('6 plot areas, 15 pairs and all road contacts verified in GLB')


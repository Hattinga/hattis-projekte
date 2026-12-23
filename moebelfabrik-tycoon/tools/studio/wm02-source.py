"""Print a verified Studio calibration table for one GLB. No upload."""
import json,sys,struct,hashlib,math
from pathlib import Path
from array import array
key=sys.argv[1]
src=Path(__file__).resolve().parents[2]/'assets/wm01'
meta=json.loads((src/'manifest.json').read_text())[key]
f=(Path.home()/'RobloxUploads'/meta['file']).read_bytes()
assert hashlib.sha256(f).hexdigest()==meta['sha256']
end=20+struct.unpack_from('<I',f,12)[0]
g=json.loads(f[20:end])
def srgb(x):
    return round(255*(x*12.92 if x<.0031308 else 1.055*x**(1/2.4)-.055))
rows={}
for n in g['nodes']:
    mesh=g['meshes'][n['mesh']]
    p,=mesh['primitives']
    a=g['accessors'][p['attributes']['POSITION']]
    v=g['bufferViews'][a['bufferView']]
    assert a['componentType']==5126 and v.get('byteStride',12)==12
    start=end+8+v.get('byteOffset',0)+a.get('byteOffset',0)
    xyz=array('f',f[start:start+a['count']*12])
    assert 'matrix' not in n and 'scale' not in n
    rx,ry,rz,rw=n.get('rotation',[0,0,0,1])
    assert abs(rx)+abs(rz)<1e-5
    c,s=1-2*ry*ry,2*ry*rw
    x,y,z=xyz[0::3],xyz[1::3],xyz[2::3]
    axes=([c*u+s*w for u,w in zip(x,z)],y,[c*w-s*u for u,w in zip(x,z)])
    center=[t+(max(a)+min(a))/2 for t,a in zip(n.get('translation',[0]*3),axes)]
    size=[max(a)-min(a) for a in axes]
    mat=g['materials'][p['material']]
    surf=mat['pbrMetallicRoughness']
    color=surf.get('baseColorFactor',[1,1,1,1])
    rgb=[srgb(x) for x in color[:3]]
    if n['name'].endswith('Meadow_8BAC56'):rgb=[139,172,86]
    assert mesh['name'] not in rows
    rows[mesh['name']]=[n['name'],*[round(q,6) for q in center+size],*rgb,round(1-color[3],4),int('baseColorTexture' in surf)]
print(json.dumps(rows,separators=(',',':')))

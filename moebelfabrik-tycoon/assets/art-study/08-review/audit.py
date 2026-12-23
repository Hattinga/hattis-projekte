"""Audit each GLB, using the embedded mesh and texture data."""
import json, struct
from pathlib import Path
import numpy as np
root=Path(__file__).parent
results={}
for path in sorted(root.parent.glob('*/*.glb')):
    data=path.read_bytes()
    n=struct.unpack_from('<I',data,12)[0]
    doc=json.loads(data[20:20+n])
    def array(i):
        a=doc['accessors'][i]
        v=doc['bufferViews'][a['bufferView']]
        k=dict(VEC3=3,VEC2=2,SCALAR=1)[a['type']]
        dt={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]
        start=28+n+v.get('byteOffset',0)+a.get('byteOffset',0)
        return np.ndarray((a['count'],k),dt,data,start,strides=(v.get('byteStride',k*np.dtype(dt).itemsize),np.dtype(dt).itemsize))
    triangles=0
    three=two=0
    for mesh in doc['meshes']:
        for p in mesh['primitives']:
            ix=array(p['indices']).reshape(-1,3)
            triangles+=len(ix)
            attr=p['attributes']
            assert 'NORMAL' in attr and 'TEXCOORD_0' in attr
            mat=doc['materials'][p['material']]['pbrMetallicRoughness']
            if 'baseColorTexture' not in mat:continue
            image=doc['images'][doc['textures'][mat['baseColorTexture']['index']]['source']]
            offset=doc['bufferViews'][image['bufferView']]['byteOffset']+28+n
            assert struct.unpack_from('>II',data,offset+16)==(512,512)
            xyz=array(attr['POSITION'])[ix].astype(float)
            uv=array(attr['TEXCOORD_0'])[ix].astype(float)
            a,b=xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]
            c,d=uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]
            three+=np.linalg.norm(np.cross(a,b),axis=1).sum()
            two+=np.abs(c[:,0]*d[:,1]-c[:,1]*d[:,0]).sum()
    key=path.stem
    stats=[len(doc['meshes']),triangles,round(float(512*(two/three)**.5),2) if three else None]
    results[key]=stats
    print(key,stats)
    if path.parent.name[:2]>'02':
        r=json.loads(path.with_suffix('.json').read_text())['stats']
        assert stats[:2]==[r['meshes'],r['triangles']] and r['max_mm']<=1
assert len(results)==13
(root/'audit.json').write_text(json.dumps(results,indent=2))


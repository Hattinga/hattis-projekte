"""AS-02 | python verify.py"""
import json
import struct
from pathlib import Path
from copy import deepcopy

root = Path(__file__).parent


def read(name):
    data = (root / (name + '.glb')).read_bytes()
    magic, version, size, length, kind = struct.unpack_from('<4sIII4s', data)
    assert (magic, version, size, kind) == (b'glTF', 2, len(data), b'JSON')
    model = json.loads(data[20:20+length])
    return model, data[20+length:]


def check(model):
    names = [m['name'] for m in model['materials']]
    assert len(set(names)) == len(names)
    assert len(model['images']) == 4 and all('bufferView' in i for i in model['images'])
    assert model['materials'][names.index('Glass')]['alphaMode'] == 'BLEND'
    usage = {}
    for node in model['nodes']:
        group = node['name'].split('_')[0]
        for prim in model['meshes'][node['mesh']]['primitives']:
            assert {'POSITION', 'NORMAL', 'TEXCOORD_0'} <= prim['attributes'].keys()
            usage.setdefault(names[prim['material']], set()).add(group)
    for k in ('Run','Wait','Stop','Brand','Safety'):
        assert usage.get(k) == {dict(Brand='Livery', Safety='Shield').get(k, k)}
    return model['materials'][names.index('Brand')]['pbrMetallicRoughness'].pop('baseColorFactor')


report = json.loads((root / 'measurements.json').read_text())
assert set(report['variants']) == {'Blue', 'Violet', 'Cyan'}
baseline = None
colors = set()
for name, stats in report['variants'].items():
    assert stats['max_mm'] <= 1
    model, binary = read(name)
    assert len(model['meshes']) == stats['meshes']
    assert sum(model['accessors'][p['indices']]['count'] for mesh in model['meshes']
               for p in mesh['primitives']) == stats['triangles'] * 3
    invalid = deepcopy(model)
    lamp = next(n for n in invalid['nodes'] if n['name']=='Run_Run')
    invalid['meshes'][lamp['mesh']]['primitives'][0]['material'] = next(
        i for i,m in enumerate(model['materials']) if m['name']=='Brand')
    try:
        check(invalid)
    except AssertionError:
        pass
    else:
        raise RuntimeError('Brand on signal accepted')
    color = tuple(check(model))
    assert all(abs((v/255)**2.2-c)<1e-6 for v,c in zip(bytes.fromhex(stats['color']),color))
    colors.add(color)
    if baseline is None:
        baseline = model, binary
    assert (model, binary) == baseline, name
    print(name, 'OK')
assert len(colors)==3



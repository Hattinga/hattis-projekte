"""AS-01: independent GLB and placement checks, run with python verify.py."""
from pathlib import Path
import json
import struct
import math

ROOT = Path(__file__).parent


def read_glb(data):
    magic, version, length, size, kind = struct.unpack_from('<4sIII4s', data)
    assert (magic, version, length, kind) == (b'glTF', 2, len(data), b'JSON')
    model = json.loads(data[20:20+size])
    assert len(model['images']) == 2
    assert all('bufferView' in image for image in model['images'])
    assert all('TEXCOORD_0' in p['attributes'] and 'NORMAL' in p['attributes']
               for mesh in model['meshes'] for p in mesh['primitives'])
    return model


def placement(report):
    assert report['max_mm'] <= 1
    assert report['meters']['Stool'] == [.4, .4, .45]
    for name, height in [('Stock', .90), ('Rack0', .16), ('RackTop', .31), ('Rack2', 1.32)]:
        assert report['meters'][name] == [.60, .45, .15]
        assert math.isclose(report['origins'][name][2], height, abs_tol=.00001)


def expect_failure(check, value):
    try:
        check(value)
    except AssertionError:
        return
    raise RuntimeError('Invalid sample accepted')


if __name__ == '__main__':
    a, b = [json.loads((ROOT / (s+'.json')).read_text()) for s in 'AB']
    for key in ('meters', 'origins', 'triangles'):
        assert a[key] == b[key]
    for style, report in zip('AB', (a, b)):
        placement(report)
        data = (ROOT / (style+'.glb')).read_bytes()
        model = read_glb(data)
        assert len(model['meshes']) == report['meshes']
        assert sum(model['accessors'][p['indices']]['count'] for mesh in model['meshes']
                   for p in mesh['primitives']) == report['triangles'] * 3
        expect_failure(read_glb, data[:-1])
        expect_failure(placement, dict(report, max_mm=1.01))
        expect_failure(placement, dict(report, origins=dict(report['origins'], Stock=[0, 0, .91])))
        print(style, 'OK')


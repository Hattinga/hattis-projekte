"""WM-02F. Execute with background Blender 5.1."""
from pathlib import Path
import bpy as b, sys
assert b.app.background
sys.dont_write_bytecode=True
root=Path(__file__).parent
def source(name):
    return (root.parent/name/'build.py').read_text(encoding='utf8')
buttons=source('buttons')
exec(buttons[:buttons.index("box('Base'")])
kept={k:v for k,v in groups.items() if k.split('_')[0] in ('Left','Right','Yard')}
for key,(v,f) in kept.items():
    if key in ('Left_185ACE','Right_185ACE'):
        v[:]=[(x,y,z+.015) for x,y,z in v]
    if key.startswith('Yard_'):
        v[:]=[(x,y-.12 if x<18.2 and y<-44 else y,z) for x,y,z in v]
shop=source('shop')
# Terminate glass inside both end posts. Cap rails at a different depth.
shop=shop.replace('middle,4,3.1,11.5,.18,6.2','middle,4,3.098,11.274,.18,6.172')
shop=shop.replace('middle,4,z,11.5,.46,.18','middle,4,z,11.32,.46,.18')
shop=shop.replace('25,3.9,6.7,29,1,1.4','25,3.9,6.7,29.06,1,1.4')
exec(shop[:shop.index("solid('Brand'")])
kept.update({'Shop'+k:v for k,v in groups.items() if k.split('_')[0] in ('Frame','Glass')})
groups=kept
assert 3.08-.08 < 8.75-11.32/2 < 8.75-11.274/2 < 3.08+.08
assert 8.75+11.274/2 < 8.75+11.32/2 < 14.5
assert max(y for x,y,z in groups['Yard_EBECE4'][0]) < -44.66
assert min(z for x,y,z in groups['Left_185ACE'][0])>5.01
exec(buttons[buttons.index('def color('):buttons.index('assert set(')])
exec(buttons[buttons.index('assert len(report)<100'):buttons.index('camera=b.data')].replace('WM02_Buttons','WM02_Finish'))
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(root/'Finish.blend'))
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=str(path))
assert len(b.data.objects)==len(report)
for o in b.data.objects:
    r=report[o.name]
    assert (Vector(r['size'])-o.dimensions).length<.0001
    assert (Vector(r['center'])-o.location).length<.0001
print('VERIFIED',len(report))


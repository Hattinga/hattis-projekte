import bpy as b, sys
from pathlib import Path
root=Path(__file__).parent/'views'
root.mkdir(exist_ok=True)
sc=b.context.scene
for name in sys.argv[sys.argv.index('--')+1:]:
    sc.camera=b.data.objects[name]
    sc.render.resolution_x,sc.render.resolution_y=(1920,1280) if name in ('Valley','Plan') else (1152,720)
    sc.render.filepath=str(root/(name+'.png'))
    b.ops.render.render(write_still=True)

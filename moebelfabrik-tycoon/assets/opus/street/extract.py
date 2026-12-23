"""Liest Boden und Gebaeude aus Werkstueck.blend und legt sie als work/ground.npz ab."""
import bpy, numpy as np
from pathlib import Path
from collections import defaultdict
root=Path(__file__).parent; src=root.parent.parent/'wm01'/'Werkstueck.blend'
bpy.ops.wm.open_mainfile(filepath=str(src))
bpy.context.view_layer.update()
acc=defaultdict(list); old=[]
for o in bpy.context.scene.objects:
    if o.type!='MESH': continue
    n=o.name; me=o.data
    if n.startswith('Ground_'): key=n.split('_')[3]
    elif n.startswith('Village'): key='Village'
    elif n.startswith('Street_'):
        if '_Light_' in n: old.append((n,)); 
        key='Lights' if '_Light_' in n else 'Stripe'
    else: continue
    me.calc_loop_triangles()
    v=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)
    M=np.array(o.matrix_world); v=v@M[:3,:3].T+M[:3,3]
    f=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',f)
    acc[key].append(v[f.reshape(-1,3)])
    if key=='Lights': old[-1]=(n,len(me.loop_triangles))
np.savez_compressed(root/'work'/'ground.npz',oldnames=np.array([o[0] for o in old]),oldtris=np.array([o[1] for o in old]),**{k:np.concatenate(v) for k,v in acc.items()})
print({k:sum(map(len,v)) for k,v in acc.items()},len(old),sum(o[1] for o in old))

"""F7 ground: the visible soft ground as it is in the game now. Read only. Blender metres, +Z up, +Y north."""
import bpy,json,numpy as np
from pathlib import Path
root=Path(__file__).resolve().parent; assets=root.parents[1]
WM01,HORIZON=assets/'wm01/Werkstueck.blend',assets/'opus/f1-horizon/Horizon.blend'
def kind(n): return 'Meadow' if '_Meadow_' in n else n.split('_')[1].rstrip('12') if n.startswith('F1H_') else ''
SOFT=('Meadow','Edge','Land','Ridge')
def arrays(o):
    """World vertices, triangles, vertex colours or None."""
    me=o.data; me.calc_loop_triangles(); m=np.array(o.matrix_world)
    v=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)@m[:3,:3].T+m[:3,3]
    t=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',t)
    c=None
    if 'Pasture' in me.color_attributes:
        a=me.color_attributes['Pasture']; assert a.domain=='POINT'
        c=np.empty(len(v)*4); a.data.foreach_get('color',c); c=c.reshape(-1,4)
    return v,t.reshape(-1,3),c
def load(want=lambda n: kind(n) in SOFT):
    """{name:(v,t,c)}: the meadow cells F1 left in place, and the land F1 added."""
    gone={r.split('.')[-1] for r in json.loads((HORIZON.parent/'manifest.json').read_text())['replaces']}; out={}
    for path in(WM01,HORIZON):
        bpy.ops.wm.open_mainfile(filepath=str(path)); bpy.context.view_layer.update()
        for o in sorted(bpy.data.objects,key=lambda o:o.name):
            if o.type=='MESH' and want(o.name) and not(path==WM01 and o.name in gone): out[o.name]=arrays(o)
    return out
def face_normals(p):
    n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); l=np.linalg.norm(n,axis=1); return n/np.maximum(l,1e-12)[:,None],l/2

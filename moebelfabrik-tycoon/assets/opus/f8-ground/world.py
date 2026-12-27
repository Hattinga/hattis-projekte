"""The ground as it is in the game today: F7 for meadow and hills, WM01 for the rest. Read only."""
import bpy
from plan import *
from collections import defaultdict
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(1,str(assets/'opus/f7-ground'))
F7=assets/'opus/f7-ground/Ground.blend'; WM01=assets/'wm01/Werkstueck.blend'; HORIZON=assets/'opus/f1-horizon/Horizon.blend'
HEX=dict(Meadow='8BAC56',Asphalt='505961',Curb='E2DDC9',Walk='ADAFA9',Yard='BBBDB7',Paving='B3A58F',Shingle='B1A37E',Water='429DA9')
def tag(n): return 'Meadow' if n.startswith('F1H_') else n.split('_')[3]
def arrays(o):
    me=o.data; me.calc_loop_triangles(); m=np.array(o.matrix_world)
    v=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)@m[:3,:3].T+m[:3,3]
    t=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',t); return v,t.reshape(-1,3)
def corners(o):
    me=o.data; n=np.empty(len(me.loops)*3); me.corner_normals.foreach_get('vector',n); l=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('loops',l); return n.reshape(-1,3)[l].reshape(-1,3,3)
def opened(path): bpy.ops.wm.open_mainfile(filepath=str(path)); bpy.context.view_layer.update(); return [o for o in bpy.data.objects if o.type=='MESH']
def replaced(): return {r.split('.')[-1] for r in json.loads((HORIZON.parent/'manifest.json').read_text())['replaces']}
def ground():
    """{name:(triangles n,3,3, corner normals n,3,3)}"""
    out={}
    for o in opened(F7):
        if not o.name.startswith('F1H_Ridge'): v,t=arrays(o); out[o.name]=(v[t],corners(o))
    gone=replaced()
    for o in opened(WM01):
        n=o.name
        if n.startswith('Ground_') and 'Meadow' not in n and n not in gone: v,t=arrays(o); out[n]=(v[t],flat(v[t]))
    return out
def flat(p): n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); n/=np.maximum(np.linalg.norm(n,axis=1),1e-12)[:,None]; return np.repeat(n[:,None],3,1)
def area2(p): return np.abs((p[:,1,0]-p[:,0,0])*(p[:,2,1]-p[:,0,1])-(p[:,2,0]-p[:,0,0])*(p[:,1,1]-p[:,0,1]))/2
class Surface:
    """Height and triangle straight below a place."""
    def __init__(s,P): s.P=P; s.b=BVHTree.FromPolygons([Vector(q) for q in P.reshape(-1,3)],[(i*3,i*3+1,i*3+2) for i in range(len(P))])
    def hit(s,x,y):
        for e in((0,0),(.002,.001),(-.002,-.001),(.001,-.003),(-.02,.01),(.02,-.01)):
            h=s.b.ray_cast(Vector((x+e[0],y+e[1],200)),Vector((0,0,-1)))
            if h[0]: return s.on(h[2],x,y),h[2]
        return None,None
    def on(s,i,x,y):
        a,b,c=s.P[i]; d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-7: return float(max(a[2],b[2],c[2]))
        u=((x-a[0])*(c[1]-a[1])-(c[0]-a[0])*(y-a[1]))/d; w=((b[0]-a[0])*(y-a[1])-(x-a[0])*(b[1]-a[1]))/d; return float(a[2]+u*(b[2]-a[2])+w*(c[2]-a[2]))
    def z(s,p): return np.array([s.hit(*q)[0] if s.hit(*q)[0] is not None else np.nan for q in np.asarray(p)[:,:2]])

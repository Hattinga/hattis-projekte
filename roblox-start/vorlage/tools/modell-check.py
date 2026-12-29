"""Checks a model before it goes to Roblox. Reads the exported file back in, changes nothing.
blender -b --factory-startup --python-exit-code 1 -P tools/modell-check.py -- model.glb [more.glb]
Finds: empty files, too many triangles, too wide parts, parts on the same centre, holes (back faces seen from outside), flicker (faces on top of each other)."""
import bpy, sys, math, time
from collections import defaultdict
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
STUD=.28; MAX_TRIS=10000; MAX_SIZE=2048*STUD
bad=0
def problem(text):
    global bad; bad+=1; print('  PROBLEM',text)
def check(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if path.lower().endswith('.fbx'): bpy.ops.import_scene.fbx(filepath=path)
    else: bpy.ops.import_scene.gltf(filepath=path)
    bpy.context.view_layer.update()
    obs=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.polygons)]
    print(path)
    if not obs: return problem('no mesh in the file')
    pts=[];tris=[];own=[];centres=defaultdict(list);total=0
    for k,o in enumerate(obs):
        me=o.data; me.calc_loop_triangles(); W=o.matrix_world; n=len(me.loop_triangles); total+=n
        co=[W@v.co for v in me.vertices]; lo=[min(c[i] for c in co) for i in range(3)]; hi=[max(c[i] for c in co) for i in range(3)]
        if n>MAX_TRIS: problem(f'{o.name}: {n} triangles, limit {MAX_TRIS}')
        if max(h-l for h,l in zip(hi,lo))>MAX_SIZE: problem(f'{o.name}: wider than 2048 studs')
        if len({s.material for s in o.material_slots if s.material})>1: problem(f'{o.name}: more than one material')
        # Same size on the same spot: wheels exported without their own place.
        centres[tuple(round(c,3) for c in lo+hi)].append(o.name)
        at=len(pts); pts+=co; flip=W.determinant()<0
        for t in me.loop_triangles:
            a,b,c=t.vertices; tris.append((at+a,at+c,at+b) if flip else (at+a,at+b,at+c)); own.append(k)
    for names in centres.values():
        if len(names)>1: problem('same place and size: '+', '.join(names))
    lo=V([min(p[i] for p in pts) for i in range(3)]); hi=V([max(p[i] for p in pts) for i in range(3)]); mid=(lo+hi)/2; r=(hi-lo).length/2 or 1
    print(f'  {len(obs)} meshes, {total} triangles, {" x ".join(f"{(hi[i]-lo[i])/STUD:.1f}" for i in range(3))} studs')
    tree=BVHTree.FromPolygons(pts,tris,all_triangles=True)
    normal=[(pts[b]-pts[a]).cross(pts[c]-pts[a]) for a,b,c in tris]
    # Look at the model from many sides. The first face hit must show its front.
    back=defaultdict(int);seen=0;start=time.time();GRID=40;DIRS=26
    for d in range(DIRS):
        z=1-2*(d+.5)/DIRS; a=d*2.39996; q=math.sqrt(1-z*z); out=V((q*math.cos(a),q*math.sin(a),z))
        if z<-.35: continue # nobody looks from far below
        side=out.orthogonal().normalized(); up=out.cross(side)
        for i in range(GRID):
            for j in range(GRID):
                o=mid+out*r*2+side*r*(2*(i+.5)/GRID-1)+up*r*(2*(j+.5)/GRID-1)
                h,_,t,_=tree.ray_cast(o,-out)
                if t is None: continue
                seen+=1
                if normal[t].dot(out)<-1e-9: back[obs[own[t]].name]+=1
        if time.time()-start>40: print('  stopped early, big model'); break
    for name,n in sorted(back.items(),key=lambda x:-x[1])[:10]:
        if n/max(1,seen)>.0015: problem(f'{name}: back faces visible, {100*n/seen:.1f} % of the view')
    # Faces of the same direction less than a millimetre apart flicker. Test the middle of every triangle.
    flicker=defaultdict(int)
    for t,(a,b,c) in enumerate(tris):
        n=normal[t]
        if n.length<1e-8: continue
        n=n.normalized(); p=(pts[a]+pts[b]+pts[c])/3
        for h,_,u,_ in tree.find_nearest_range(p,.0008):
            if u!=t and own[u]!=own[t] and normal[u].length>1e-8 and normal[u].normalized().dot(n)>.999: flicker[tuple(sorted((obs[own[t]].name,obs[own[u]].name)))]+=1
    for pair,n in sorted(flicker.items(),key=lambda x:-x[1])[:10]: problem(f'{pair[0]} and {pair[1]}: {n} faces on top of each other')
for f in sys.argv[sys.argv.index('--')+1:]: check(f)
print('ALL GOOD' if not bad else f'{bad} PROBLEMS'); sys.exit(1 if bad else 0)

"""Hands that really hold things, and the proof: overlap test between the hero and everything near him. Used by the scene_*.py files."""
import bpy,math,sys,io,contextlib
import numpy as np
from mathutils import Vector as V,Matrix as M
from mathutils.bvhtree import BVHTree
# The hand is a U. Channel axis, opening and a point on the palm in the hand's own space (studs, left hand; right is mirrored in x).
AXIS,PALM=V((.142,.925,-.353)).normalized(),V((-.023,-.12,-.30))
OPEN=(V((0,0,-1))-AXIS*AXIS.dot(V((0,0,-1)))).normalized()
def basis(a,b):a=V(a).normalized();b=V(b);b=(b-a*a.dot(b)).normalized();return M((a,b,a.cross(b))).transposed()
def parts(rig):return {o.name.split('.')[0][5:]:o for o in rig.children if o.name.startswith('Hero_')}
def grip(hero,rig,q,point,axis,opening,pole,deep=0):
    """Puts the hand q so that point (rig space) lies in its palm, axis along the channel and opening out of the hand; arm follows.
    deep moves the hand towards the thing (metres)."""
    P=parts(rig);K=hero.K;s=-1 if q=='Right' else 1;mir=lambda v:V((v.x*s,v.y,v.z))
    R=basis(axis,opening)@basis(mir(AXIS),mir(OPEN)).transposed();o=V(opening).normalized()
    w=V(point)+o*deep-R@(mir(PALM)*K)                                                     # wrist
    J=hero.J;B=P['UpperTorso'].matrix_basis;sh=B@(J[q+'Shoulder']-J['Root']);u=J[q+'Elbow']-J[q+'Shoulder'];f=J[q+'Wrist']-J[q+'Elbow'];a,b=u.length,f.length
    d=w-sh;l=d.length;d.normalize();ok=l<=(a+b)*.999;m=min(l,(a+b)*.999);x=(a*a-b*b+m*m)/(2*m);h=max(0,a*a-x*x)**.5;p=V(pole);p=(p-d*p.dot(d)).normalized();e=sh+d*x+p*h
    rot=lambda i,k:i.rotation_difference(k).to_matrix().to_4x4()
    P[q+'UpperArm'].matrix_basis=M.Translation(sh)@rot(u,e-sh);P[q+'LowerArm'].matrix_basis=M.Translation(e)@rot(f,w-e);P[q+'Hand'].matrix_basis=M.Translation(w)@R.to_4x4()
    print('GRIP',q,'reach',round(l,3),'of',round(a+b,3),'ok' if ok else 'TOO FAR','wrist bend',round(math.degrees((w-e).angle(o))));bpy.context.view_layer.update()
def surface(objs,lo=None,hi=None):
    "Triangles in world space, cut to a box."
    vs,ts,n=[],[],0;dg=bpy.context.evaluated_depsgraph_get()
    for o in objs:
        e=o.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles();v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);t=np.empty(len(m.loop_triangles)*3,'i');m.loop_triangles.foreach_get('vertices',t);e.to_mesh_clear()
        X=np.array(o.matrix_world);v=v.reshape(-1,3)@X[:3,:3].T+X[:3,3];t=t.reshape(-1,3)
        if lo is not None:c=v[t];t=t[((c.max(1)>=lo)&(c.min(1)<=hi)).all(1)]
        vs.append(v);ts.append(t+n);n+=len(v)
    return np.vstack(vs),np.vstack(ts)
def bvh(s):return BVHTree.FromPolygons(s[0].tolist(),s[1].tolist())
def samples(s):c=s[0][s[1]];return np.unique(np.vstack([c.reshape(-1,3),c.mean(1),(c[:,0]+c[:,1])/2,(c[:,1]+c[:,2])/2,(c[:,2]+c[:,0])/2]).round(5),axis=0)
def gap(a,b,A,B):
    "Smallest distance between two surfaces that do not cross (metres, sampled)."
    f=lambda S,T:min([d for p in samples(S) for d in [T.find_nearest(V(p),.6)[3]] if d is not None],default=9);return min(f(a,B),f(b,A))
def depth(a,b,A,B):
    "How deep corners and edge points of one closed thing lie inside the other."
    def f(S,T):
        m=0
        for p in samples(S):
            p=V(p);h=0
            for d in(V((.31,.17,.93)),V((-.5,.8,-.2)),V((.7,-.6,.1))):
                n=0;q=p
                while n<60:
                    r=T.ray_cast(q,d)
                    if r[0] is None:break
                    n+=1;q=r[0]+d.normalized()*1e-5
                h+=n%2
            if h==3:m=max(m,T.find_nearest(p)[3])
        return m
    return max(f(a,B),f(b,A))
NEXT=[{'Head','Handle1'},{'Head','Handle2'},{'Handle1','Handle2'},{'Head','UpperTorso'},{'UpperTorso','LowerTorso'},{'LeftUpperLeg','RightUpperLeg'}]+[{q+a,b if b.endswith('Torso') else q+b} for q in('Left','Right') for a,b in(('Foot','UpperLeg'),('UpperArm','UpperTorso'),('UpperArm','LowerArm'),('LowerArm','Hand'),('UpperLeg','LowerTorso'),('UpperLeg','UpperTorso'),('UpperLeg','LowerLeg'),('LowerLeg','Foot'))]
def loads(rig):return [o for o in rig.children if o.name.startswith('Load_')]
def carry(hero,rig,half,bottom,ys):
    """Both hands around the lower side edges of a box that hangs on the rig: half width, height of its underside, possible y of the hands.
    One finger goes under the box, the other beside it. Takes the first pose in which hand and forearm cross neither box nor body."""
    P=parts(rig);TB=bvh(surface(loads(rig)));body=[bvh(surface([P[k]])) for k in('UpperTorso','LowerTorso','LeftUpperLeg','RightUpperLeg')]
    for rise in(.45,.3,.15,0,-.15):
        for y in ys:
            for pole in(0,.3,-.3):
                log=[]
                for q,s in(('Left',1),('Right',-1)):
                    def go(d,z):
                        with contextlib.redirect_stdout(io.StringIO()) as t:grip(hero,rig,q,(s*half,y,bottom+z),(0,1,0),(-s,0,rise),(s,.15,pole),d)
                        t=t.getvalue().strip();return t,'FAR' not in t and not any(bvh(surface([P[q+k]])).overlap(TB) for k in('Hand','LowerArm'))
                    d=0
                    while d>-.1 and not go(d,0)[1]:d-=.002
                    z=0
                    while z<.06 and go(d,z+.001)[1]:z+=.001           # up until the finger carries the underside
                    t,ok=go(d,z);log.append(t+f' rise {rise} y {y} raised {z*1000:.0f} mm');ok=ok and .001<z<.059 and not any(bvh(surface([P[q+k]])).overlap(T) for k in('Hand','LowerArm') for T in body)
                    if not ok:break
                if ok:print('\n'.join(log));return
    print('GRIP carry failed')
def fit(place,x,scale,world,step=.03,reach=.5):
    "Places a thing with place(x, scale) at the free spot next to x: nothing of world or of the loads already there may cross it. Shrinks it if needed."
    sc=bpy.context.scene
    for k in range(8):
        for i in range(int(reach/step)*2+1):
            u=x+step*((i+1)//2)*(1 if i%2 else -1);old=set(sc.objects);place(u,scale);bpy.context.view_layer.update();new=[o for o in sc.objects if o not in old]
            A=surface(new);A[0][:,2]+=.002;lo,hi=A[0][A[1].ravel()].min(0),A[0][A[1].ravel()].max(0);hit=False
            for g in world+[[o] for o in old if o.name.startswith('Load_')]:
                B=surface(g,lo,hi)
                if len(B[1]) and bvh(A).overlap(bvh(B)):hit=True;break
            if not hit:print('FIT',new[0].name,'x',round(u,2),'scale',round(scale,2));return
            for o in new:bpy.data.objects.remove(o)
        scale*=.92
    print('FIT failed',x)
def test(rigs,near=.03,skip=(),goods=False):
    """Every figure in rigs {name: rig} against itself (joints left out), its load and everything visible around it.
    Prints crossings with depth, and what comes closer than near. Returns the number of crossings."""
    bpy.context.view_layer.update();own={};G={}
    for n,r in rigs.items():
        for k,o in parts(r).items():own[o]=(n,k);G[n+'.'+k]=[o]
    for o in bpy.context.scene.objects:
        if o.type!='MESH' or o in own or o.hide_render:continue
        k=o.name.split('.')[0].rsplit('_',1)[0] if not o.name.startswith('Load_') else o.name.split('.')[0]+'@'+','.join(f'{c:.2f}' for c in o.matrix_world.translation)
        G.setdefault(k,[]).append(o)
    bb={k:(lambda c:(c.min(0),c.max(0)))(np.array([o.matrix_world@V(c) for o in v for c in o.bound_box])) for k,v in G.items()}
    bad=0;done=set();cache={}
    for n in [*rigs]+['Load_']*goods:
        for k in[k for k in G if k.startswith(n+'.' if n in rigs else n)]:
            lo,hi=bb[k][0]-near,bb[k][1]+near;A=surface(G[k]);TA=bvh(A)
            for j in G:
                if j==k or (j,k) in done or any(s in j or s in k for s in skip):continue
                if j.startswith(n+'.') and {k.split('.')[1],j.split('.')[1]} in NEXT:continue
                if (bb[j][0]>hi).any() or (bb[j][1]<lo).any():continue
                done.add((k,j));B=surface(G[j],lo,hi)
                if not len(B[1]):continue
                TB=bvh(B);c=len(TA.overlap(TB))
                if c:
                    z=depth(A,B,TA,TB)*1000
                    if n in rigs or z>2:bad+=1;print('CROSS',k,'x',j,c,'triangle pairs, depth',round(z,1),'mm')
                elif n in rigs:
                    g=gap(A,B,TA,TB)
                    if g<near:print('NEAR ',k,'-',j,round(g*1000,1),'mm')
    print('RESULT',bad,'crossings');return bad
def zooms(out,views,lens=70,shoot=None):
    "Close-ups: views {name: (point, camera position)}."
    sc=bpy.context.scene;old=sc.camera
    for n,(p,c) in views.items():
        cd=bpy.data.cameras.new('Z');o=bpy.data.objects.new('Z',cd);sc.collection.objects.link(o);sc.camera=o;cd.lens=lens;cd.clip_start=.01;cd.clip_end=3000
        o.matrix_world=M.Translation(c)@(V(p)-V(c)).to_track_quat('-Z','Y').to_matrix().to_4x4();r=sc.render;r.filepath=f'{out}-{n}.png';r.resolution_x,r.resolution_y,r.resolution_percentage=900,700,100;sc.cycles.samples=12;bpy.ops.render.render(write_still=True)
    sc.camera=old

"""Shared parts of OP_Villa5: everything from ../hall3/common.py (unchanged) plus walls, windows, tiles and plants."""
import sys, importlib.util; from pathlib import Path
sys.dont_write_bytecode=True
ME=Path(__file__).resolve().parent
def mod(n,f): s=importlib.util.spec_from_file_location(n,f); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
h3c=mod('h3common',ME.parent/'hall3'/'common.py')
globals().update({k:v for k,v in vars(h3c).items() if not k.startswith('__') and k!='ME'}); lib.HERE=ME
RING=mod('flora',ME.parent/'nature'/'flora.py').SHAPES[36]
COL.update(White='f4f1e4',Stone='b9b4a6',Tile='cbccc5',Joint='7e888c',Grass='84ab52',Leaf='4b7a42',LeafL='629f4a',Trunk='7a5b3e',
    Wood='be8452',WoodD='9a6238',Amber='f3b62f',Red='d43a2f',Violet='9270c8',Lamp='fcf6da',Water='4cc3e0',Gold='f0b23f',Nickel='b1bfc5')
MAT.update(Lamp='Neon',Gold='Metal'); END.update(Gold='Gold')
G0=['VBase','VHouse','VGarden','VPool','VCar','Statue','Board']; SX,BX=40,50
BOX=[]
def solid(name,x0,x1,y0,y1,z0,z1):
    g=state['g']; r=lambda *a:[round(v,3) for v in a]; q=state['m']@V(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))
    BOX.append(dict(name=f'{g}_{name}',group=g,center=r(*q),size=r(x1-x0,y1-y0,z1-z0),yaw=0))
def quad(k,x0,x1,y0,y1,z):
    "One face, looks up"
    bm=groups.setdefault((state['g'],k),bmesh.new()); bm.faces.new([bm.verts.new(state['m']@V((x,y,z))) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]).smooth=True
def tiles(ks,x0,x1,y0,y1,z,nx,ny,gap=.03,shift=0):
    "Slabs as single faces over a darker ground, the gap shows the joint. shift: running bond along x"
    w,d=(x1-x0)/nx,(y1-y0)/ny; h=gap/2
    for j in range(ny):
        xs=[x0+i*w for i in range(nx+1)] if not(shift and j%2) else [x0]+[x0+(i+.5)*w for i in range(nx)]+[x1]
        for i,(a,b) in enumerate(zip(xs,xs[1:])): quad(ks[(i*2+j*3)%len(ks)],a+h,b-h,y0+j*d+h,y0+(j+1)*d-h,z)
def L(ax,k,u0,u1,c0,c1,z0,z1,r=0):
    "Box along a wall. ax x: u is x and c is y. ax y: the other way"
    if ax=='x': B(k,u0,u1,c0,c1,z0,z1,r)
    else: B(k,c0,c1,u0,u1,z0,z1,r)
def wall(ax,k,u0,u1,c0,c1,z0,z1,ops=()):
    "Wall with openings (u0,u1,z0,z1), sorted along u"
    a=u0
    for o in ops:
        if o[0]>a: L(ax,k,a,o[0],c0,c1,z0,z1)
        if o[2]>z0: L(ax,k,o[0],o[1],c0,c1,z0,o[2])
        if o[3]<z1: L(ax,k,o[0],o[1],c0,c1,o[3],z1)
        a=o[1]
    if u1>a: L(ax,k,a,u1,c0,c1,z0,z1)
def win(ax,c,u0,u1,z0,z1,n=1,t=.065,d=.07,glass=True):
    "Steel frame with n panes around the plane c"
    for a,b in((z0,z0+t),(z1-t,z1)): L(ax,'Steel',u0,u1,c-d,c+d,a,b)
    for i in range(n+1):
        a=u0 if i==0 else u1-t if i==n else u0+(u1-u0)*i/n-t/2; L(ax,'Steel',a,a+t,c-d,c+d,z0+t,z1-t)
    if glass: L(ax,'Glass',u0+t*.5,u1-t*.5,c-.012,c+.012,z0+t*.5,z1-t*.5)
def rail(ax,c,u0,u1,z,n,h=1.0,ends=(1,1)):
    "Glass railing on height z with n fields"
    for i in range(n+1):
        if i==0 and not ends[0] or i==n and not ends[1]: continue
        u=u0+(u1-u0)*i/n; L(ax,'Steel',u-.03,u+.03,c-.03,c+.03,z-.006,z+h)
    L(ax,'Steel',u0-.03,u1+.03,c-.04,c+.04,z+h,z+h+.05); L(ax,'Glass',u0,u1,c-.01,c+.01,z+.10,z+h-.06)
def blob(k,x,y,z,rx,rz,ry=None,j=.09):
    "Crown or bush, 36 triangles, centre x y z"
    r=kit.rnd; ry=ry or rx; t=r.random()*6.28; bm=bmesh.new(); vs=[]
    for p in RING[0]:
        q=M.Rotation(t,3,'Z')@p*(1+r.uniform(-j,j)); vs.append(bm.verts.new((x+q.x*rx,y+q.y*ry,z+q.z*rz)))
    for f in RING[1]: bm.faces.new([vs[i] for i in f])
    put(k,bm)
put=lib.put
def flower(k,x,y,z,r):
    "Blossom: flat pyramid, stands in the bush"
    t=kit.rnd.random(); q=[(x+r*math.cos(t+i*math.pi/2),y+r*math.sin(t+i*math.pi/2),z-.05) for i in range(4)]
    bm=bmesh.new(); q=[bm.verts.new(p) for p in q]; a=bm.verts.new((x,y,z+.05)); [bm.faces.new((q[i],q[(i+1)%4],a)) for i in range(4)]
    dst=groups.setdefault((state['g'],k),bmesh.new()); m={v:dst.verts.new(state['m']@v.co) for v in bm.verts}
    for f in bm.faces: dst.faces.new([m[v] for v in f.verts]).smooth=True
    bm.free()
def lantern(x,y,z,h=.75):
    B('Steel',x-.05,x+.05,y-.05,y+.05,z,z+h); B('Lamp',x-.06,x+.06,y-.06,y+.06,z+h-.002,z+h+.13); B('Steel',x-.08,x+.08,y-.08,y+.08,z+h+.128,z+h+.17)
def cull():
    "Drop faces nobody can see: inside another solid of the same group or of VBase, or lying on a surface up to 8 cm below"
    skip={'Glass','Water'}; D=[V((.31,.52,.795)),V((-.67,.23,-.705)),V((.4,-.86,.31))]; gone={}; per={}; T={}
    for (g,k),bm in groups.items(): bm.normal_update(); per.setdefault(g,[]).append((k,bm))
    def surf(gs,single):
        vs=[];fs=[]
        for g in gs:
            for k,bm in per[g]:
                if k in skip: continue
                bm.verts.index_update(); n=len(vs); vs+=[v.co.copy() for v in bm.verts]; fs+=[[n+v.index for v in f.verts] for f in bm.faces if single or any(len(e.link_faces)>1 for e in f.edges)]
        return BVHTree.FromPolygons(vs,fs)
    for g in per: q={g} if g in('Statue','Board','VBase') else {g,'VBase'}; T[g]=surf(q,True),surf(q,False)
    def inside(t,p,d):
        w=0
        for _ in range(60):
            h=t.ray_cast(p,d)
            if h[0] is None: break
            w+=1 if h[1].dot(d)>0 else -1; p=h[0]+d*2e-5
        return w>0
    for g,l in per.items():
        a_,t=T[g]; low=min(v.co.z for _,bm in l for v in bm.verts); kill=[]
        for k,bm in l:
            for f in bm.faces:
                n=f.normal; c=f.calc_center_median(); P=[v.co for v in f.verts]; S=[c]
                for a,b in zip(P,P[1:]+P[:1]):
                    m=max(2,min(24,int((b-a).length/.15)))
                    for i in range(m): e=a.lerp(b,i/m); S+=[e.lerp(c,min(.4,.004/max((e-c).length,1e-6)))]+[e.lerp(c,w) for w in(.35,.7)]
                down=n.z<-.95
                if down and max(v.z for v in P)<low+.002 and g in('Statue','Board','VBase'): kill.append((bm,f)); continue
                def hid(p):
                    q=p+n*.0008
                    if down and (h:=a_.ray_cast(q,V((0,0,-1)),.08))[0] is not None and h[1].z>.5: return True
                    return all(inside(t,q,d) for d in D)
                if all(hid(p) for p in S): kill.append((bm,f))
        by={}; [by.setdefault(id(bm),(bm,[]))[1].append(f) for bm,f in kill]; gone[g]=sum(len(f.verts)-2 for _,f in kill)
        for bm,fs in by.values(): bmesh.ops.delete(bm,geom=fs,context='FACES')
    print('# verdeckte Dreiecke entfernt',gone)
def taper(k,a,b,w0,w1): kit.loft(k,[[V((p[0]+sx*w/2,p[1]+sy*w/2,p[2])) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))] for p,w in((a,w0),(b,w1))])
def face(k,P): bm=groups.setdefault((state['g'],k),bmesh.new()); bm.faces.new([bm.verts.new(state['m']@V(p)) for p in P]).smooth=True

"""Wooden pallet 1.2 x 0.8 x 0.145 m, used by OP_Truck (TruckPallet_) and OP_Goods4 (Pallet)."""
import kit
H=.145
def pallet(c,O,L,K,r=.003,turn=False,nails=None):
    "Long side along x, or along y with turn. O, L, K are the three wood tones."
    x,y,z=c
    def b(k,p,d,g):
        if turn: p=(-p[1],p[0],p[2]); d=(d[1],d[0],d[2]); g=1-g
        kit.box(k,(x+p[0],y+p[1],z+p[2]),d,r,1,g)
    for j,(v,w) in enumerate(((-.3275,.145),(-.163,.10),(0,.145),(.163,.10),(.3275,.145))): b((O,L,O,L,O)[j],(0,v,.1335),(1.2,w,.023),0)
    for u in(-.5275,0,.5275): b(K,(u,0,.111),(.145,.8,.022),1)
    for v,w in((-.35,.10),(0,.145),(.35,.10)):
        b(L,(0,v,.011),(1.2,w,.022),0)
        for u in(-.5275,0,.5275): b(O if v else K,(u,v,.061),(.143,w-.002,.078),0)
        if nails:
            for u in(-.5275,0,.5275):
                for q in(-.035,.035): kit.cyl(nails,(x+u+q,y+v*.95,z+.144),(x+u+q,y+v*.95,z+H+.0006),.007,6)
_bev=kit.bev
def bev(bm,r,seg=2,ang=.5):
    "kit.loft bevels before its normals agree, which leaves small flanges at the ends. Align them first."
    import bmesh
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); return _bev(bm,r,seg,ang)
kit.bev=bev

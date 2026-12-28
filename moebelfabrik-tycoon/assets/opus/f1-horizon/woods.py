"""F1 horizon: woods as groups. Every trunk stands on the final surface, foot 25 cm below it."""
from math import *
from random import Random
from collections import defaultdict
from mathutils import Vector as V, Matrix as M
from land import *
import flora
def cone_fir(p,S_,slim):
    """Distant fir: trunk and two skirts, 16 triangles."""
    r=p.r; p.limb('Bark',[((0,0,-.25),S_*.035),((0,0,S_*.2),S_*.028)],3); a=r.random()*tau
    for z,h,q,c in((.13,.55,.25*slim,'Fir'),(.45,.55,.17*slim,'Fir' if r.random()<.6 else 'LeafD')):
        vs=[V((0,0,S_*(z+h)))]+[V((cos(a+tau*i/5)*S_*q,sin(a+tau*i/5)*S_*q,S_*z)) for i in range(5)]; p.add(c,vs,[(0,1+i,1+(i+1)%5) for i in range(5)],V((0,0,S_*z)),.25,V((0,0,0))); a+=.6
def woods(z_at,open_dist,roads,sites,site_xy,kd,blocks_at):
    r=Random(90); cells=defaultdict(lambda:[[],[],[]]); out=[]; grid=defaultdict(list)
    def crowd(x,y,g):
        i,j=floor(x/12),floor(y/12); return any(hypot(x-a,y-b)<g for u in(-1,0,1) for v in(-1,0,1) for a,b in grid[i+u,j+v])
    for n in range(60000):
        x,y=r.uniform(-700,700),r.uniform(-560,640)
        if frozen(x,y): continue
        m=wood(x,y); d=kd.find((x,y,0))[2]; hill=open_dist(x,y)
        near=d<48; edge=.02 if near else .06
        if hill>150 and r.random()<.35: continue
        if m<edge or d<5: continue
        if y>272 and hill<3 and inside(x,y,CITY) and (y>400 or r.random()<.72): continue
        gap=(5 if near else 6.6 if d<200 else 11.5)*(1.35-min(.45,m))
        if crowd(x,y,gap) or min(line_dist(x,y,roads[k]) for k in 'ABCD')<9 or abs(x)<590 and abs(y-river(x))<12.5: continue
        if any(seg(x,y,site_xy(k,0,0),site_xy(k,L,0))<11 for k in sites) or any(hypot(x-a,y-b)<e+2.5 for a,b,e in blocks_at): continue
        if any(abs(z_at(x+a,y+b)-z_at(x,y))>1.9 for a,b in((2,0),(-2,0),(0,2),(0,-2))): continue
        p=flora.Plant(r.randrange(1<<30)); con=fbm(x,y,170,77)>-.12 or hill>90; size=r.uniform(7,11.5)*(1+.25*min(1,m*2))
        if near and len(out)<100000:
            k=('fir' if r.random()<.8 else 'pine') if con else r.choice(('round','oval','round')); tone=('bright' if r.random()<.3 else 'fir') if con else 'gold' if r.random()<.06 else r.choice(('mix','light','dark'))
            flora.TREES[k](p,size,None,1,0,tone); p.xform(M.Translation((0,0,-.15)))
        elif con: k='cone'; cone_fir(p,size*1.1,r.uniform(.85,1.1))
        else: k='clump'; p.limb('Bark',[((0,0,-.25),size*.04),((0,0,size*.4),size*.03)],3); p.blob('LeafD' if r.random()<.55 else 'LeafL',(0,0,size*.58),size*.42,size*.38,size*.40,20,.12)
        # the foot follows the slope, so the whole trunk edge is in the ground
        z=min(z_at(x+a,y+b) for a,b in((0,0),(.3,0),(-.3,0),(0,.3),(0,-.3))); p.xform(M.Translation((x,y,z))@M.Rotation(r.random()*tau,4,'Z')); grid[floor(x/12),floor(y/12)].append((x,y))
        g=('N' if y>0 else 'S')+('W' if x<0 else 'E')+str(int(abs(x)>330)+2*int(abs(y)>290))
        for role,vs,fs,ns in p.parts:
            c=cells[g,role]; q=len(c[0]); c[0].extend(vs); c[1].extend(tuple(i+q for i in f) for f in fs); c[2].extend(ns)
        out.append((x,y,z,k,p.tris()))
    done={}
    for (g,role),(vs,fs,ns) in cells.items():
        n=ceil(len(fs)/9500)
        for a in range(n):
            i0,i1=a*len(fs)//n,(a+1)*len(fs)//n; ix,v2,f2={},[],[]
            for f in fs[i0:i1]:
                for i in f:
                    if i not in ix: ix[i]=len(v2); v2.append(vs[i])
                f2.append(tuple(ix[i] for i in f))
            done[g+('' if n==1 else 'abcdefgh'[a]),role]=(v2,f2,ns[i0*3:i1*3])
    return done,out

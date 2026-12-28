"""blender -b -P audit.py -- <houses dir>: openings, signs, lamps, chimneys, dormers cut or covered by other parts, tagged by the call that drew them."""
import sys,json,functools
from pathlib import Path
from collections import defaultdict
H=Path(sys.argv[-1]).resolve();sys.path.insert(0,str(H));sys.dont_write_bytecode=True
import hkit
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
ST=[];N=[0];KITS=[]
def wrap(f,name):
    @functools.wraps(f)
    def g(*a,**k):
        N[0]+=1;ST.append((name,N[0],sys._getframe(1).f_lineno))
        if name=='opening':
            s=a[0];s.ops[N[0]]=(s.stack[-1],a[2])
        try:return f(*a,**k)
        finally:ST.pop()
    return g
K=hkit.Kit;i0=K.__init__;p0=K.poly
def init(s):i0(s);s.t=[];s.ops={};KITS.append(s)
def poly(s,col,pts):
    p0(s,col,pts);s.t.append((col,s.faces[col][-1],tuple(ST) or (('poly',-1,sys._getframe(1).f_lineno),)))
K.__init__=init;K.poly=poly
for n in('opening','wall','box','rings','cyl','lathe','beam','extrude','plane','gable','hip','flat','chimney','rail'):setattr(K,n,wrap(getattr(K,n),n))
import homes
for n in('steps','canopy','lamp','dormer','bench'):setattr(homes,n,wrap(getattr(homes,n),n))
import shops
for n in('awning','disc','sign','table','tub','car'):setattr(shops,n,wrap(getattr(shops,n),n))
import common
src=(H/'build.py').read_text().split("sc=bpy.context.scene;man=")[0];ns={'__file__':str(H/'build.py'),'__name__':'x'};exec(compile(src,'build','exec'),ns)
B=[(k,f'{t} {i}',(x,y,y*.028,a)) for k,(i,x,y,t,v),a in zip([k for k in KITS if k.t],ns['done'],[s[4] for s in ns['sites']])]
src=(H/'landmarks.py').read_text().rsplit('main()',1)[0];ln={'__file__':str(H/'landmarks.py'),'__name__':'x'};exec(compile(src,'lm','exec'),ln)
fi=0
for i,(kind,x,y,a) in enumerate(ln['net']['sites']):
    if kind not in('church','factory'):continue
    k=ln['Kit']()
    with k.at(x,y,y*.028,a):ln['church'](k) if kind=='church' else ln['factory'](k,fi,i+9)
    fi+=kind=='factory';B.append((k,f'{kind} {i}',(x,y,y*.028,a)))
B=[b for b in B if b[1].split()[1] not in('30','82')]
print('buildings',len(B))
def key(t):
    """element id, label"""
    for q in t:
        if q[0]=='opening':
            return q[1],'opening'
    q=t[0];return (q[1] if q[1]>0 else -q[2]),f'{q[0]}@{q[2]}'
def tris(f):return [(f[0],f[i],f[i+1]) for i in range(1,len(f)-1)]
def cross(A,B,e=.01):
    """length of the common segment, 0 if they only touch"""
    A=[V(p) for p in A];B=[V(p) for p in B];n=(A[1]-A[0]).cross(A[2]-A[0]);m=(B[1]-B[0]).cross(B[2]-B[0])
    if n.length<1e-7 or m.length<1e-7:return 0
    n.normalize();m.normalize();da=[m.dot(p-B[0]) for p in A];db=[n.dot(p-A[0]) for p in B]
    if min(da)>-e or max(da)<e or min(db)>-e or max(db)<e:return 0
    d=n.cross(m)
    if d.length<1e-4:return 0
    d.normalize()
    def iv(P,q):
        r=[]
        for i in range(3):
            a,b=q[i],q[(i+1)%3]
            if a*b<0:r.append(d.dot(P[i].lerp(P[(i+1)%3],a/(a-b))))
        return (min(r),max(r)) if len(r)==2 else (0,0)
    a,b=iv(A,da),iv(B,db);return max(0,min(a[1],b[1])-max(a[0],b[0]))
WATCH=('opening','sign','disc','lamp','dormer','chimney')
res=defaultdict(lambda:[0,0,set()]);cov={}
from math import cos,sin
allT=[]
def local(b,p):
    x,y,z,a=b[2];from math import radians;c,s=cos(radians(a)),sin(radians(a));return ((p[0]-x)*c+(p[1]-y)*s,-(p[0]-x)*s+(p[1]-y)*c,p[2]-z)
for b in B:
    k=b[0];T=[];I=[];wallof={};lab={}
    for col,f,t in k.t:
        i,l=key(t);lab[i]=l
        if l=='opening':wallof[i]=next((q[1] for q in t if q[0]=='wall'),None)
        w=next((q[1] for q in t if q[0]=='wall'),None);d=next((q[1] for q in t if q[0]=='dormer'),None);o=next((q[0] for q in t if q[0] in('gable','hip','plane','flat')),'')
        for tr in tris(f):T.append(tr);I.append((i,l,w,d,o,col))
    fl=[p for t in T for p in t];tree=BVHTree.FromPolygons(fl,[(3*i,3*i+1,3*i+2) for i in range(len(T))]);b=(*b,T,I,tree);allT.append(b)
    for i,j in tree.overlap(tree):
        A,C=I[i],I[j]
        if A[0]==C[0] or A[1].split('@')[0] not in WATCH:continue
        if A[1]=='opening' and C[2] is not None and A[2]==C[2]:continue
        L=cross(T[i],T[j])
        if L<.03:continue
        if A[1]=='opening':
            r=k.ops[A[0]][1]['r'];fr=k.ops[A[0]][0];p=(fr[0]+fr[3]*fr[5]*r[0],fr[1]+fr[4]*fr[5]*r[0],fr[2]+r[1]);nm='opening %s w%.1f h%.1f'%(k.ops[A[0]][1]['k'],r[2],r[3])
        else:p=T[i][0];nm=A[1]
        q=local(b,p);res[(b[1],nm,tuple(round(c,1) for c in q),f'{C[1]} {C[4]} {C[5]}')][0]+=L
    # cover test
    for oid,(fr,o) in k.ops.items():
        u,z,w,h=o['r'];hit=defaultdict(int);n=0
        c,q,m=fr[3:];pt=lambda x,y,zz:(fr[0]+c*m*x-q*y,fr[1]+q*m*x+c*y,fr[2]+zz)
        d=V((q,-c,0))
        for a in range(9):
            for e in range(9):
                x=u-w/2+w*(a+.5)/9;zz=z+h*(e+.5)/9;n+=1
                if o['k']=='arch' and zz>z+h-w/2 and (x-u)**2+(zz-z-h+w/2)**2>(w/2)**2:n-=1;continue
                st=V(pt(x,o.get('deep',.14)-.16,zz));s=st;D=.75+.0
                while 1:
                    r=tree.ray_cast(s,d,D)
                    if r[0] is None:break
                    if I[r[2]][0]==oid:
                        s=r[0]+d*.002;D-=r[3]+.002
                        if D<=0:break
                        continue
                    hit[f'{I[r[2]][1]} {I[r[2]][4]} {I[r[2]][5]}']+=1;break
        if hit:
            p=local(b,pt(u,0,z));cov[(b[1],o['k'],tuple(round(v,1) for v in p),round(w,1),round(h,1))]={k_:round(v/n,2) for k_,v in hit.items()}
agg=defaultdict(list)
for (n,nm,p,o),v in res.items():agg[(n.split()[0],nm,(abs(p[0]),p[1],p[2]),o)].append((n.split()[1],round(v[0],2)))
print('== CUT');[print(k,'n=%d'%len(v),'len',max(q[1] for q in v),'e.g.',v[0][0]) for k,v in sorted(agg.items(),key=str)]
agg=defaultdict(list)
for (n,kd,p,w,h),v in cov.items():
    for o,f in v.items():agg[(n.split()[0],kd,(abs(p[0]),p[1],p[2]),w,h,o)].append((n.split()[1],f))
print('== COVERED');[print(k,'n=%d'%len(v),'frac',max(q[1] for q in v),'e.g.',v[0][0]) for k,v in sorted(agg.items(),key=str)]
print('== NEIGHBOURS')
for i,a in enumerate(allT):
    for b in allT[i+1:]:
        if V(a[2][:2]).__sub__(V(b[2][:2])).length>70:continue
        o=[(a[4][p][1],b[4][q][1]) for p,q in a[5].overlap(b[5]) if cross(a[3][p],b[3][q])>.03]
        if o:print(a[1],b[1],len(o),o[:3])
print('AUDIT DONE')

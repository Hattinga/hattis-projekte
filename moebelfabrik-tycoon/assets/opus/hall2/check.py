"""bash run.sh check.py   OP_Hall2 against the shifted line of OP_Auto, the yard and the lanes of R201. Writes check.json."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
bpy.ops.wm.read_factory_settings(use_empty=True); S={}
for f in('Hall2','Auto','Plot','PlotBase','Goods'):
    a=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(UP/f'OP_{f}.glb')); d=S[f]={}
    for o in set(bpy.data.objects)-a:
        o.data.transform(o.matrix_world); o.matrix_world=M.Identity(4); d.setdefault(o.name.split('.')[0].rsplit('_',1)[0],[]).append(o)
m=json.loads((ME/'manifest.json').read_text(encoding='utf8')); assert hashlib.sha256((UP/'OP_Hall2.glb').read_bytes()).hexdigest()==m['sha256']
H=S['Hall2']; res=[]; bad=0
LOCAL=[g for g in H if m['frames'][g]=='local']; HALL=[g for g in H if g in('H2Base','H2Left','H2Right','H2Front','H2Back','H2Roof','H2Gate','H2Lights')]
line={g:l for g,l in S['Auto'].items() if g not in('TLink0','TOffice0')}
def pts(l,off=(0,0,0)): return np.array([v.co[:] for o in l for v in o.data.vertices])+np.array(off)
def bb(l,off=(0,0,0)): q=pts(l,off); return q.min(0),q.max(0)
def rec(n,h,where=''):
    global bad
    h=int(h); res.append(dict(check=n,hits=h)); bad+=h>0
    if h: print('  !',n,h,where)
def tri(l,off=(0,0,0)):
    out=[]
    for o in l: o.data.calc_loop_triangles(); c=np.array([v.co[:] for v in o.data.vertices])+np.array(off); out+=[c[list(t.vertices)] for t in o.data.loop_triangles]
    return np.array(out)
def cube(x0,x1,y0,y1,z0,z1):
    v=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]; return BVHTree.FromPolygons([V(p_) for p_ in v],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
def free(n,q,groups_,off=(0,0,0)):
    k=cube(*q); lo,hi=np.array(q[0::2]),np.array(q[1::2])
    for g,l in groups_.items(): rec(f'{n} / {g}',len(k.overlap(tree(l,off)))+int(((pts(l,off)>lo)&(pts(l,off)<hi)).all(1).sum()))
def cut(n,a,b,offb=(0,0,0),offa=(0,0,0)):
    t,u=tree(a,offa),tree(b,offb); r=t.overlap(u); w=''
    if r: w=[[round(c,3) for c in sum((a_ for a_ in tri(a,offa)[:0]),np.zeros(3))]]; P_=[f for o in a for f in[[o.data.vertices[i].co+V(offa) for i in p_.vertices] for p_ in o.data.polygons]]; w=[[round(c,2) for c in sum(P_[i],V())/3] for i,_ in r[:4]]
    rec(n,len(r),w)
sh=(*SHIFT,0)
# 1 wall section: same faces as the right wall of hall 1 at both hatches
for y in(32.0,35.4):
    for dy in(-.4,0,.4):
        for z in(.95,1.2,1.6):
            a=tree(H['H2Right']); b=tree(S['Plot']['Right'],sh)
            for n,o,d in(('aussen',(37,y+dy,z),(-1,0,0)),('innen',(35,y+dy,z),(1,0,0))):
                p_,q_=[t.ray_cast(V(o),V(d))[0] for t in(a,b)]; e=abs(p_.x-q_.x) if p_ and q_ else 9
                rec(f'Wandflaeche {n} y{y+dy:.2f} z{z}',e>.002,(p_,q_))
# 2 line against every plot group. Feet stand 5 mm in the floor, H2Base is tested above 0.04
for g in H:
    if g in LOCAL or g in('H2Base','TOffice1'): continue
    for k,l in line.items(): cut(f'{g} / {k}',H[g],l,sh)
low=[o for o in H['H2Base']]
hi_=[t for t in tri(low) if t[:,2].max()>.04]; tb=BVHTree.FromPolygons([V(v) for t in hi_ for v in t],[(3*i,3*i+1,3*i+2) for i in range(len(hi_))])
for k,l in line.items(): rec(f'H2Base Aufkantung / {k}',len(tb.overlap(tree(l,sh))))
# 3 free spaces of R201
inner={g:l for g,l in H.items() if g not in LOCAL and g!='TOffice1'}
free('Hauptgasse',(9,35.4,20,30,.05,4.4),{**inner}); free('Hauptgasse Linie',(9,35.4,20,30,.05,4.4),line,sh)
free('Gasse am Regal',(5.35,9,19.5,30,.05,4.4),inner)
free('Tor',(9.52,14.48,17,20.3,.05,4.46),inner)
free('Fahrgasse',(39.8,47.5,-44,44,.05,5),{**inner})
free('Reserveflaeche East',(4,36,-8,12,.05,5),inner)
free('Weg vor Buero',(-12,-8.13,-.5,4.1,.05,2.3),{'TOffice1':H['TOffice1']})
# 4 goods tunnel through the hatches: only the closed wall may be there
for y in(32,35.4): free(f'Tunnel innen {y}',(9,35.6,y-.4,y+.4,.91,1.6),inner); free(f'Tunnel aussen {y}',(36.16,37,y-.4,y+.4,.91,1.6),inner)
# 5 gear against the hall and each other, office against hall 1
for a,b in(('H2Shelf',HALL),('H2Rack',HALL+['H2Shelf'])):
    for k in b:
        if k!='H2Base': cut(f'{a} / {k}',H[a],H[k])
for j in LOCAL:
    for k in H:
        if k not in LOCAL and k!='H2Base': cut(f'{j} Startplatz / {k}',H[j],H[k],offa=(7.5,28,.025))
    for k,l in line.items(): cut(f'{j} Startplatz / {k}',H[j],l,sh,(7.5,28,.025))
for k,l in {**{'Auto '+a:b for a,b in S['Auto'].items()},**{'Plot '+a:b for a,b in S['Plot'].items() if a not in('Base','Button','Slat','Yard')}}.items(): cut(f'TOffice1 / {k}',H['TOffice1'],l)
for g in H:
    if g in LOCAL: continue
    for k in('Fence','Posts','Plants','Lines','Right','Front','Roof','Safety'): cut(f'{g} / Plot {k}',H[g],S['Plot'][k]) if (g!='TOffice1') else None
# 6 slots: package 0.58 x 0.38 x 0.168 on every shelf slot, pallet with 1.0 m load in every rack slot and on its way in
A=m['anchors']; t=tree(H['H2Shelf']); ref=json.loads('[1,2,0,3]')
for i,(x,y,z) in enumerate(A['H2Shelf']['slots']):
    rec(f'Fach {i+1} frei',len(cube(x-.20,x+.20,y-.29,y+.29,z+.003,z+.46).overlap(t))); n=i%8; s=1.8*(i>7)
    rec(f'Fach {i+1} Lage',abs(y-(24.1+s+(n%2-.5)*.76))>1e-3 or abs(z-(.19+.53*ref[n//2]))>1e-3 or abs(x-4.75)>1e-3)
    h=t.ray_cast(V((x,y,z+.1)),V((0,0,-1)))[0]; rec(f'Fach {i+1} Auflage',h is None or abs(h.z-z)>1e-3)
for g in('H2Rack','H2Front','H2Right','H2Roof'):
    t=tree(H[g])
    for i,(x,y,z) in enumerate(A['H2Rack']['pallets']):
        rec(f'Palette {i+1} / {g}',len(cube(x-.6,x+.6,y-.4,y+.4,z+.004,z+1.144).overlap(t))); rec(f'Einfahrt {i+1} / {g}',len(cube(x-.6,x+2.4,y-.4,y+.4,z+.06,z+1.35).overlap(t)))
        if g=='H2Rack': h=t.ray_cast(V((x,y+.27,z+.1)),V((0,0,-1)))[0]; rec(f'Palette {i+1} Auflage',h is None or abs(h.z-z)>1e-3)
# 7 flicker inside OP_Hall2 and against the neighbours (other colour, same plane and direction)
for f,l,off in(('Linie',[o for g in line.values() for o in g],sh),('Buero 1 und Halle 1',[o for g in('TOffice0',) for o in S['Auto'][g]]+[o for g in('Right','Interior','Yard') for o in S['Plot'][g]],(0,0,0))):
    for o in l: o.data.transform(M.Translation(off))
    b=lib.flicker([o for g in H if g not in LOCAL for o in H[g]]+l); b={k:v for k,v in b.items() if k[0][-6:]!=k[1][-6:] and (k[0][:2]=='H2' or 'TOffice1' in k[0])!=(k[1][:2]=='H2' or 'TOffice1' in k[1])}
    rec('Flackern '+f,sum(map(len,b.values())),[(k,sorted(v)[:3]) for k,v in b.items()][:5])
for x in LOCAL: b=lib.flicker(H[x]); b={k:v for k,v in b.items() if k[0]!=k[1]}; rec('Flackern '+x,sum(map(len,b.values())),b)
# 8 limits
for g,l in H.items(): lo,hi=bb(l); print('#',g,np.round(lo,3).tolist(),np.round(hi,3).tolist())
lo,hi=bb([o for g in LOCAL for o in H[g]]); rec('Hubwagen Boden',lo[2]<-.001 or lo[2]>.006)
rec('Kollision',len([g for g in H if g not in m['collision'] and g not in('H2Lights',)]))
for g in('Grass','Site','Survey'):
    if g in S['PlotBase']: q=pts(S['PlotBase'][g]); i=(q[:,0]>4)&(q[:,0]<36)&(q[:,1]>19)&(q[:,1]<39)&(q[:,2]>.024); print('# PlotBase',g,'Punkte in Halle 2:',int(i.sum()),'bis z',q[i][:,2].max() if i.any() else 0)
(ME/'check.json').write_text(json.dumps(dict(errors=bad,checks=len(res),results=res),indent=0),encoding='utf8'); print('# Pruefungen',len(res),'Fehler',bad)

"""Unabhaengige Pruefung: GLB in leere Szene holen, gegen Manifest und Karte messen."""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from geo import *
import hashlib,re
res={}
def load(name,man):
    bpy.ops.wm.read_factory_settings(use_empty=True); f=Path.home()/'RobloxUploads'/(name+'.glb'); m=json.loads((root/man).read_text())
    assert hashlib.sha256(f.read_bytes()).hexdigest()==m['sha256']
    bpy.ops.import_scene.gltf(filepath=str(f)); bpy.context.view_layer.update(); T={}; worst=0
    for o in bpy.context.scene.objects:
        if o.type!='MESH': continue
        me=o.data; me.calc_loop_triangles(); v=np.array([o.matrix_world@q.co for q in me.vertices]); t=np.array([q.vertices[:] for q in me.loop_triangles]); T[o.name]=v[t]
        r=m['objects'][o.name]; assert re.fullmatch('[A-Za-z0-9_]+',o.name) and len(me.materials)==1 and len(t)==r['triangles']<=10000,(o.name,len(t),r)
        lo,hi=v.min(0),v.max(0); worst=max(worst,abs((lo+hi)/2-r['center']).max(),abs(hi-lo-r['size']).max())
    assert set(T)==set(m['objects']); assert worst<.002,worst
    print(name,'Meshes',len(T),'Dreiecke',sum(map(len,T.values())),'groesste Abweichung mm',round(worst*1000,2)); return T,m
T,_=load('OP_Cars','manifest-cars.json')
def inside(p,t):
    e,f,q=t[1]-t[0],t[2]-t[0],p-t[0]; A=np.array([[e@e,e@f],[e@f,f@f]]); u=np.linalg.solve(A,[q@e,q@f]) if abs(np.linalg.det(A))>1e-12 else (-1,-1)
    return min(u[0],u[1],1-u[0]-u[1])>.02
def zfight(T,ground_too=False):
    names=list(T); tr=np.concatenate([T[n] for n in names]); own=np.concatenate([[i]*len(T[n]) for i,n in enumerate(names)])
    e1,e2=tr[:,1]-tr[:,0],tr[:,2]-tr[:,0]; n=np.cross(e1,e2); a=np.linalg.norm(n,axis=1); n=n/np.maximum(a,1e-12)[:,None]; tree=bvh(tr); bad=[]
    if ground_too: gn=np.cross(gt[:,1]-gt[:,0],gt[:,2]-gt[:,0]); gn/=np.maximum(np.linalg.norm(gn,axis=1),1e-12)[:,None]
    for i in range(len(tr)):
        if a[i]<1e-3: continue
        
        for w in((1/3,1/3,1/3),(.6,.2,.2),(.2,.6,.2),(.2,.2,.6)):
            p=V(w[0]*tr[i,0]+w[1]*tr[i,1]+w[2]*tr[i,2])
            for r in tree.find_nearest_range(p,.0025):
                j=r[2]
                if j!=i and n[i]@n[j]>.999 and a[j]>1e-4 and inside(np.array(p),tr[j]): bad.append((names[own[i]],names[own[j]],[round(x,2) for x in p]))
            if ground_too:
                r=ground.find_nearest(p,.004)
                if r[0] and abs(n[i]@gn[r[2]])>.999: bad.append((names[own[i]],'Boden',[round(x,2) for x in p]))
    return bad
for k in('Hatch','Wagon','Van'):
    b=zfight({n:t for n,t in T.items() if n.startswith(k)}); print(' ',k,sum(len(t) for n,t in T.items() if n.startswith(k)),'Dreiecke, deckungsgleich',len(b),b[:3])
T,m=load('OP_Street','manifest.json'); b=zfight(T,True); print('deckungsgleiche Flaechen',len(b),b[:12])
# Freiraum: Vertices aller Nicht-Markierungen
v=np.concatenate([t.reshape(-1,3) for n,t in T.items() if '_Mark_' not in n]); v=np.unique(v.round(3),axis=0)
z=np.array([H(p) for p in v]); d=np.array([dist('Asphalt',p) for p in v]); la=np.array([hypot(*(lamps[:,:2]-p[:2]).T[:, [0]].ravel()) if 0 else np.hypot(*(lamps[:,:2]-p[:2]).T).min() for p in v]); h=v[:,2]-z
mast=la<.25; low=h<5.5
print('Abstand zur Fahrbahnkante: Moebel/Autos min %.2f m, Laternenmasten min %.2f m, Auslegerunterkante ueber Boden min %.2f m'%(d[low&~mast].min(),d[low&mast].min(),h[~low&(d<.3)].min()))

bad=np.where(low&~mast&(d<1))[0]; print('unter 1 m:',len(bad),[(v[i].round(2).tolist(),round(d[i],2),round(h[i],2),[n for n,t in T.items() if np.abs(t.reshape(-1,3)-v[i]).max(1).min()<.002]) for i in bad[::max(1,len(bad)//12)]])
if len(bad): J=json.loads((root/'work'/'placed.json').read_text()); print({min(J['placed'],key=lambda q:hypot(q[1][0]-v[i][0],q[1][1]-v[i][1]))[0] for i in bad})
assert d[low&~mast].min()>=1
hv=np.array([dist('Village',p) for p in v]); print('Abstand zu Gebaeuden min %.2f m'%hv[low].min())
print('Auf Wohn-/Hofplatten unter 5,5 m:',end=' ')
plates=[(k,x,y,radians(a)) for k,x,y,a in net['sites'] if k!='factory']; print({k:int(sum((rd(v[low,:2],(x,y),23,21,a)<=0).sum() for kk,x,y,a in plates if kk==k)) for k in('home','shop','church','tower')},'Hoefe',int(sum((rd(v[low,:2],(x,y),100,90,radians(a))<=0).sum() for _,x,y,a in net['lots'])))
print('Rettungspunkte min %.2f m'%min(rd([p],c['center'][:2],*c['size'][:2],radians(c['yaw'])).min() for c in m['collision'] if not c['name'].startswith('Laterne') for p in safe))
for name,(a,b_) in net['gates'].items():
    a,b_=np.array(a),np.array(b_); q=[a+(b_-a)*t for t in np.linspace(0,1,60)]; print('  Einfahrt',name,'%.2f'%min(rd(q,c['center'][:2],*c['size'][:2],radians(c['yaw'])).min() for c in m['collision']),end=';')
print()
tm=np.array([[np.hypot(*(np.array(c['center'][:2])-t[:2])) for t in trees] for c in m['collision']]); print('Kollision zu Baumstaemmen min %.2f m'%min(rd(trees[:,:2],c['center'][:2],*c['size'][:2],radians(c['yaw'])).min() for c in m['collision']))
# Markierungen: Hoehe ueber der Fahrbahn, Lage auf Asphalt/Werksplatte
mk=np.concatenate([t.reshape(-1,3) for n,t in T.items() if '_Mark_' in n]); hh=mk[:,2]-np.array([H(p) for p in mk]); on=np.array([hit(p)[1] for p in mk]); print('Markierungen ueber Boden mm:',round(hh.min()*1000,1),'bis',round(hh.max()*1000,1),{k:int((on==k).sum()) for k in set(on)})
J=json.loads((root/'work'/'placed.json').read_text()); ms=[(m_.mean(0),2.9,.13,yaw_of(m_[1]-m_[0])) for m_ in marks]; print('Markierung zu Mittelstrich min %.2f m'%min(min(rd(samples(c,w,d_,y,.2),*q).min() for q in ms if hypot(*(q[0]-c))<9) for k,c,w,d_,y in J['gm'][len(marks):] if any(hypot(*(q[0]-c))<9 for q in ms)))
# Bodenkontakt: Kollisionskoerper, Unterkante
gap=[]
for c in m['collision']:
    if 'Dach' in c['name'] or 'saeule' in c['name'].lower() and 'Brunnen' in c['name']: continue
    lo=c['center'][2]-c['size'][2]/2-min(H(p) for p in rect(c['center'],*c['size'][:2],radians(c['yaw']))); gap.append((round(lo,2),c['name']))
print('Unterkante Kollision ueber Boden max',max(gap),'min',min(gap)); print('OK')

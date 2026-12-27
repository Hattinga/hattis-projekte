"""bash run.sh views.py -- West [...] [old] : each yard from above at a slant and from the driver's seat at the driveway. Coloured as in the game, without the Roblox texture.
The bright plate with the white line is only a marker for the yard, 1 cm high."""
import sys; from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from world import *
from math import *
A=sys.argv[sys.argv.index('--')+1:]; was='old' in A; O=assets/'opus'; G=json.loads((root/'ground.json').read_text())['objects']; B=json.loads((root/'objects.json').read_text())['objects']
gone=[]
for m in('houses/manifest.json','houses/landmarks_manifest.json','nature/manifest.json','street/manifest.json'): gone+=[r.split('.')[-1] for r in json.loads((O/m).read_text()).get('replaces',[])]
gone=set(gone)|replaced(); soft=set(json.loads((O/'f7-ground/manifest.json').read_text())['objects']); skip=set() if was else set(G)|set(B)
bpy.ops.wm.open_mainfile(filepath=str(WM01)); sc=bpy.context.scene
for o in list(sc.objects):
    if o.type=='LIGHT' or o.name in gone|skip|soft or o.name.startswith(tuple(YARDS)): bpy.data.objects.remove(o)
def add(p,want=lambda n:True):
    with bpy.data.libraries.load(str(p)) as(s,d): d.objects=[n for n in s.objects if want(n)]
    for o in d.objects:
        if o and o.type=='MESH': sc.collection.objects.link(o)
ok=lambda n: n not in gone and n not in skip
for p in('houses/Houses.blend','houses/Landmarks.blend','nature/Nature.blend','street/OP_Street.blend','f1-life/F1_Life.blend'): add(O/p,ok)
add(HORIZON,lambda n:n.startswith('F1H_') and ok(n) and n not in soft); add(F7,ok)
if not was: add(root/'Ground.blend'); add(root/'Objects.blend')
lc=lambda c: ((c/255+.055)/1.055)**2.4 if c>10 else c/255/12.92
def mat(n,c,r=1):
    g=bpy.data.materials.new(n); g.use_nodes=True; b=next(x for x in g.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(*map(lc,c),1); b.inputs['Roughness'].default_value=r; b.inputs['Specular IOR Level'].default_value=0; return g
g=mat('Grass',(139,172,86)); s=mat('Sand',(214,194,167)); w=mat('Line',(255,255,255))
for o in sc.objects:
    n=o.name.split('.')[0]
    if o.type=='MESH' and('_Meadow_' in n or n.startswith(('F1H_Edge','F1H_Land'))): o.data.materials[0]=g
    if '_Yard_' in n: o.data.materials[0]=s
if not was:
    for y in YARDS.values():
        for a,b in(((X0,Y0),(20,Y0)),((28,Y0),(X1,Y0)),((X1,Y0),(X1,Y1)),((X1,Y1),(X0,Y1)),((X0,Y1),(X0,Y0))):
            a,b=np.array(a),np.array(b); l=np.linalg.norm(b-a); n=np.array((-(b-a)[1],(b-a)[0]))/l*.35; me=bpy.data.meshes.new('l'); me.from_pydata([(*y.world(p),y.z+.02) for p in(a,b,b+n,a+n)],[],[(0,1,2,3)]); me.materials.append(w); sc.collection.objects.link(bpy.data.objects.new('l',me))
        # the place of the villa, 28 m square at terrace height
        a,b,t=VILLA[y.name]; h=dict(West=10,Heide=17.4,Hang=6.2,Au=7.5,Muehle=.3,Sued=6.5)[y.name]*.28; me=bpy.data.meshes.new('v'); q=[y.world((a+u,b+v)) for u,v in((-13,-13),(13,-13),(13,13),(-13,13))]
        me.from_pydata([(*p,y.z+h-3) for p in q]+[(*p,y.z+h) for p in q],[],[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]); me.materials.append(w); sc.collection.objects.link(bpy.data.objects.new('v',me))
t=(16.1-12)/24*tau; la=radians(28); d=Vector((-sin(t),cos(t)*sin(la),cos(t)*cos(la))); l=bpy.data.lights.new('Sun','SUN'); l.energy=4; l.angle=.03; l.color=(1,.9,.77); o=bpy.data.objects.new('Sun',l); sc.collection.objects.link(o); o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
sc.world.node_tree.nodes['Background'].inputs[1].default_value=.55; sc.render.engine='CYCLES'; sc.cycles.samples=12; sc.cycles.use_denoising=True; sc.cycles.max_bounces=1; sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'; sc.view_settings.exposure=0
sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=960,600,100
bpy.context.view_layer.update()
S=Surface(np.concatenate([v[t] for v,t in[arrays(o) for o in sc.objects if o.type=='MESH' and o.name.startswith(('Ground_','F1H_Edge','F1H_Land'))]]))
def shot(name,p,q,lens):
    c=bpy.data.cameras.new(name); c.clip_end=4000; c.lens=lens; o=bpy.data.objects.new(name,c); sc.collection.objects.link(o); o.location=p; o.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.camera=o
    sc.render.filepath=str(root/'views'/f"{name}{'_vorher' if was else ''}.jpg"); sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=85; bpy.ops.render.render(write_still=True); print('VIEW',name)
for n in A:
    if n not in YARDS: continue
    y=YARDS[n]; at=lambda u,v,h: (*y.world((u,v)),y.z+h)
    shot(n+'_Schraeg',at(75,-150,95),at(3,-6,0),30); shot(n+'_Nord',at(-95,135,60),at(0,25,0),28)
    v=float(y.local(net['gates'][n][1])[1])-(3 if n!='Sued' else 1); z=S.hit(*y.world((24.5,v)))[0]; shot(n+'_Zufahrt',at(24,v-14,24),at(24,v+13,0),26); shot(n+'_Fahrer',(*y.world((25.5,v)),z+2.1),at(23,-35,.8),24)

import bpy,math,random,sys,hashlib
from pathlib import Path
from mathutils import Vector
here=Path(__file__).parent
sys.path.insert(0,str(here))
from hkit import *
from homes import HOMES
from shops import SHOPS
from garden import dress
MAT=dict(Glass='Glass')
def lin(h):return [((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in(0,2,4)]+[1]
def material(h):
    m=bpy.data.materials.get('M_'+h)
    if m:return m
    m=bpy.data.materials.new('M_'+h);m.use_nodes=True;m.diffuse_color=lin(h)
    p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=lin(h);p.inputs['Roughness'].default_value=.25 if h==C['Glass'] else .8
    m.use_backface_culling=True
    return m
WALLS=['White','Cream','Butter','Clay','Sage','Sky']
def variant(t,n,r,walls=None,avoid=()):
    pool=[w for w in(walls or WALLS) if w not in avoid] or list(walls or WALLS)
    W=r.choice(pool);roof=r.choice(['Tile','Slate','Brown'] if W not in('Clay',) else ['Slate','Brown'])
    if t=='modern':W=r.choice(['White','White','Sky' if 'Sky' in pool else 'White'])
    acc=r.choice([a for a in('Teal','Blue','Tile') if a!=roof])
    others=[w for w in(walls or WALLS) if w!=W];r.shuffle(others);others+=['White','Cream']
    W2='White' if W!='White' and t not in('doppel','reihe') else others[0]
    doors=['Teal','Blue','Tile','Brown'];r.shuffle(doors)
    return dict(wall=W,wall2=W2,wall3=others[1],roof=roof,acc=acc,door=doors[0],door2=doors[1],wood=r.choice(['Oak','Brown']),sh=r.random()<.6,fl=r.choice(['Tile','Gold',None]),trim=r.choice(['White','Slate']),fence=r.choice(['hedge','hedge','hedge','picket','rail']),n=n)
def make(k,t,v,r):
    n0=count(k);shop=t in SHOPS;mir=t not in('cafe',) and v['n']%3==1
    with k.at(0,0,0,0,mir):
        s=(SHOPS if shop else HOMES)[t](k,v,r);s['items']=dress(k,s,v,r,shop,n0)
        s['col']=[(k.pt((x,y,z+h/2)),(w,d,h),k.yaw()+sum(a)*k.stack[-1][5]) for x,y,z,w,d,h,*a in s['boxes']]
    return s
def count(k):return sum(len(f)-2 for fs in k.faces.values() for f in fs)
def objects(k,prefix,limit=9500):
    out=[]
    for c,fs in sorted(k.faces.items()):
        chunks=[[]];n=0
        for f in fs:
            if n+len(f)-2>limit:chunks.append([]);n=0
            chunks[-1].append(f);n+=len(f)-2
        for i,ch in enumerate(chunks):
            pts=[p for f in ch for p in f];lo=[min(q) for q in zip(*pts)];hi=[max(q) for q in zip(*pts)];m=[(a+b)/2 for a,b in zip(lo,hi)]
            V=[];F=[]
            for f in ch:
                F.append(tuple(range(len(V),len(V)+len(f))));V+=[tuple(a-b for a,b in zip(p,m)) for p in f]
            nm=f"{prefix}{'abcd'[i] if len(chunks)>1 else ''}_{C[c]}"
            me=bpy.data.meshes.new(nm);me.from_pydata(V,[],F);me.materials.append(material(C[c]));me.update()
            o=bpy.data.objects.new(nm,me);o.location=m;o['pal']=c;out.append(o)
    return out
def flicker(k,eps=.004):
    """Same-facing triangles on (nearly) the same plane that overlap."""
    from collections import defaultdict
    G=defaultdict(list)
    for c,fs in k.faces.items():
        for f in fs:
            a=Vector(f[0])
            n=Vector((0,0,0))
            for i in range(1,len(f)-1):n+=(Vector(f[i])-a).cross(Vector(f[i+1])-a)
            if n.length<1e-6:continue
            n.normalize();d=n.dot(a);key=(round(n.x,2),round(n.y,2),round(n.z,2))
            G[key].append((d,n,c,[Vector(p) for p in f]))
    bad=[]
    def sat(P,Q):
        for A in(P,Q):
            for i in range(len(A)):
                e=A[(i+1)%len(A)]-A[i]
                if e.length<1e-6:continue
                x=Vector((e.y,-e.x))/e.length
                a=[x.dot(p) for p in P];b=[x.dot(p) for p in Q]
                if min(max(a),max(b))-max(min(a),min(b))<.012:return False
        return True
    for L in G.values():
        L.sort(key=lambda t:t[0])
        for i,(d,n,c,P) in enumerate(L):
            u=n.orthogonal().normalized();w=n.cross(u);A=None
            for d2,n2,c2,Q in L[i+1:]:
                if d2-d>.03:break
                if (P[0]-Q[0]).length>40:continue
                if max(abs(n.dot(q-P[0])) for q in Q)>eps:continue
                A=A or [Vector((p.dot(u),p.dot(w))) for p in P]
                B=[Vector((p.dot(u),p.dot(w))) for p in Q]
                if c!=c2 and sat(A,B):bad.append((c,c2,(*(sum(Q,Vector())/len(Q)),*n)))
    return bad
def light():
    sc=bpy.context.scene
    if not sc.world:
        sc.world=bpy.data.worlds.new('S');sc.world.use_nodes=True;b=next(n for n in sc.world.node_tree.nodes if n.type=='BACKGROUND');b.inputs[0].default_value=(.69,.83,1,1);b.inputs[1].default_value=.74
        s=bpy.data.lights.new('Sun','SUN');s.energy=3;s.angle=.05;s.color=(1,.9,.77);o=bpy.data.objects.new('Sun',s);sc.collection.objects.link(o);o.rotation_euler=(math.radians(47),math.radians(-8),math.radians(-38))
    sc.render.engine='CYCLES';sc.cycles.samples=16;sc.cycles.use_denoising=True;sc.cycles.max_bounces=3;sc.render.threads_mode='FIXED';sc.render.threads=2
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
def camera(p,t,lens=35):
    d=bpy.data.cameras.new('Cam');d.lens=lens;d.clip_end=3000;o=bpy.data.objects.new('Cam',d);bpy.context.scene.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();return o
def render(n,c,flip=False,res=(960,600)):
    sc=bpy.context.scene;sc.camera=c;sc.render.resolution_x,sc.render.resolution_y=res;sc.render.resolution_percentage=100
    if flip:
        # Backfaces glow magenta: any reversed face is visible at once.
        for m in bpy.data.materials:
            if not m.name.startswith('M_') or m.node_tree.nodes.get('BF'):continue
            t=m.node_tree;p=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');o=next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL')
            g=t.nodes.new('ShaderNodeNewGeometry');mx=t.nodes.new('ShaderNodeMixShader');mx.name='BF';e=t.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(1,0,1,1)
            t.links.new(g.outputs['Backfacing'],mx.inputs[0]);t.links.new(p.outputs[0],mx.inputs[1]);t.links.new(e.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],o.inputs[0])
    sc.render.filepath=str(here/'views'/(n+'.png'));bpy.ops.render.render(write_still=True)

"""bash run.sh icons.py -- [names]   Camera, light and shot() come unchanged from ../icons/render.py."""
import sys,os; ME=os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode=True
want_=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
s=open(os.path.join(ME,'../icons/render.py'),encoding='utf8').read().split("\nshell=")[0]
a=s.index("for f in ('OP_Plot',)"); b=s.index('\n',a); s=s[:a]+"for f in ('OP_Auto','OP_Goods'):"+s[b:]
for x,y in(("if not want or 'Shelf' in want:","if False:"),("os.path.join(HERE,'out',name+'.png')","os.path.join(HERE,'icons',name+'.png')"),("sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []","[]")): assert x in s,x; s=s.replace(x,y)
exec(compile(s,'render.py','exec'))
sc.render.threads_mode='FIXED'; sc.render.threads=2
def col(h): return tuple((c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c in(int(h[i:i+2],16)/255 for i in(0,2,4)))
def solid(g,h,pts,y0,y1):
    n=len(pts); me=bpy.data.meshes.new(g); me.from_pydata([(x,y0,z) for x,z in pts]+[(x,y1,z) for x,z in pts],[],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)])
    import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    me.materials.append(flat(g+h,col(h))); o=bpy.data.objects.new(g,me); o.hide_render=True; sc.collection.objects.link(o); groups.setdefault(g,[]).append(o)
# Upgrade: gear with an arrow up
gear=[]
for i in range(10):
    for d,r in((-.30,1),(-.18,1.24),(.18,1.24),(.30,1)): t=2*math.pi*(i+d)/10; gear.append((r*math.cos(t),r*math.sin(t)))
solid('Up','3855fa',gear,0,.45); solid('Up','263745',[(.80*math.cos(i*math.pi/16),.80*math.sin(i*math.pi/16)) for i in range(32)],-.06,.1)
solid('Up','ff9a1f',[(-.22,-.62),(.22,-.62),(.22,.02),(.56,.02),(0,.70),(-.56,.02),(-.22,.02)],-.36,-.03)
def all_(m): return tuple(g for g in groups if g.startswith(m+'0') and g!='TPallet0Supply')
def mach(x): return ((x-1.32,7.7,0),(x+1.32,9.9,2.35))
# Pallet with twelve large packages on the lift table
base=dict((g,groups[g]) for g in('Large',)); m=[]
c=[v for o in groups['Large'] for v in [o.matrix_world@w.co for w in o.data.vertices]]; lo=[min(v[i] for v in c) for i in range(3)]; hi=[max(v[i] for v in c) for i in range(3)]
for k in range(8):
    i,j,l=k%2,k//2%2,k//4
    for o in groups['Large']: n=o.copy(); n.location=o.location+Vector((-5.1+.6*i-(lo[0]+hi[0])/2,6.68+.44*j-(lo[1]+hi[1])/2,.448+.17*l-lo[2])); sc.collection.objects.link(n); m.append(n)
groups['Load']=m
for o in groups['TPallet0Supply']: n=o.copy(); n.location=o.location+Vector((-.1,-7.5,.278)); sc.collection.objects.link(n); groups.setdefault('Pal',[]).append(n)
import bmesh
for n in groups['Pal']:   # lowest pallet of the stack only
    n.data=n.data.copy(); bm=bmesh.new(); bm.from_mesh(n.data); mw=n.matrix_world
    bpy.context.view_layer.update(); mw=n.matrix_world; bmesh.ops.delete(bm,geom=[v for v in bm.verts if (mw@v.co).z>.4475],context='VERTS'); bm.to_mesh(n.data); bm.free()
J={k:dict(show=all_('T'+v),box=mach(x),yaw=-24,pitch=9) for k,v,x in(('AutoSaw','Saw',-12.5),('AutoSand','Sand',-17),('AutoAssemble','Asm',-21.5),('AutoPaint','Paint',-26),('AutoPack','Pack',-30.5))}
J['Upgrade']=dict(show=('Up',),yaw=-22,pitch=14)
J['PalletIn']=dict(show=('TIn0','Pal','Load'))
J['Link']=dict(show=('TLink0',),box=((-16.6,2.0,0),(-14.6,6.2,3.6)),yaw=-50,pitch=22)
J['Office']=dict(show=('TOffice0',),yaw=-62,pitch=22)
for k,a in J.items():
    if not want_ or k in want_: shot(k,**a)
# contact sheet for looking at them
import numpy as np
W=np.zeros((512+0,256*5,4),'f'); W[...]=(.80,.86,.93,1)
for i,k in enumerate(J):
    im=bpy.data.images.load(os.path.join(ME,'icons',k+'.png')); assert tuple(im.size)==(256,256); p=np.array(im.pixels[:],'f').reshape(256,256,4); y,x=1-i//5,i%5
    q=W[y*256:y*256+256,x*256:x*256+256]; q[...,:3]=q[...,:3]*(1-p[...,3:])+p[...,:3]*p[...,3:]
im=bpy.data.images.new('S',1280,512); im.pixels=W.ravel(); im.filepath_raw=os.path.join(ME,'views','icons.png'); im.file_format='PNG'; im.save()
print('# Icons',len(J))

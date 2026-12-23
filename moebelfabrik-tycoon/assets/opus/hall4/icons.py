"""bash run.sh icons.py   Hall4.png. Camera, light and shot() come unchanged from ../icons/render.py, as in ../hall3/icons.py."""
import sys,os,json; ME=os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode=True
s=open(os.path.join(ME,'../icons/render.py'),encoding='utf8').read().split("\nshell=")[0]
a=s.index("for f in ('OP_Plot',)"); b=s.index('\n',a); s=s[:a]+"for f in ('OP_Hall4','OP_Hall2'):"+s[b:]
for x,y in(("if not want or 'Shelf' in want:","if False:"),("os.path.join(HERE,'out',name+'.png')","os.path.join(HERE,'icons',name+'.png')"),("sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []","[]")): assert x in s,x; s=s.replace(x,y)
exec(compile(s,'render.py','exec'))
from mathutils import Matrix as M
sc.render.threads_mode='FIXED'; sc.render.threads=2; bpy.context.view_layer.update()
MAN=json.load(open(os.path.join(ME,'manifest.json'),encoding='utf8'))
for g in MAN['hall2Reuse']:
    for o in groups[g]: o.matrix_world=M.Translation((*MAN['shift'],0))@o.matrix_world
bpy.context.view_layer.update()
shot('Hall4',['H4Front','H4Right',*[g for g in MAN['hall2Reuse'] if g!='H2Shelf']],yaw=-32,pitch=24)
im=bpy.data.images.load(os.path.join(ME,'icons','Hall4.png')); assert tuple(im.size)==(256,256) and min(im.pixels[:][3::4])==0; print('# Icon ok')

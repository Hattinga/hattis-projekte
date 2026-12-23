"""Ansichten im vorhandenen Ort: python -> blender -b -P views.py -- Name ..."""
import bpy,sys,json; from pathlib import Path; from math import *
root=Path(__file__).parent; names=sys.argv[sys.argv.index('--')+1:]; J=json.loads((root/'work'/'placed.json').read_text()); old=set(json.loads((root/'manifest.json').read_text())['replaces'])
exec((root/'render.py').read_text())
VIEWS=dict(Ortskern=((-24.5,-19,2.0),(-37.5,3,1.6),24),Platz=((-31,-10,7),(-42,0,.6),26),Kreuzung=((-14,-20.5,7.5),(-36,-8,.5),24),
 Kirche=((8,-10.5,2.2),(-14,-6.5,1.9),26),Strasse=((-29.5,30,2.6),(-28.5,0,1.0),26))
def halt(k,dx=-7,dy=-9,z=2.2):
    i,s,sd,c,y=J['stops'][k]; f=lambda u,v:(c[0]+cos(y)*u-sin(y)*v,c[1]+sin(y)*u+cos(y)*v); a,b=f(dx,dy),f(.2,0); h=bpy.data.scenes[0]['g'](*c[:2]); return (*a,h+z),(*b,h+1.15),30
bpy.ops.wm.open_mainfile(filepath=str(root.parent.parent/'wm01'/'Werkstueck.blend'))
sc=bpy.context.scene
if 'alt' not in names:
    for o in list(sc.objects):
        if o.name in old: bpy.data.objects.remove(o)
    with bpy.data.libraries.load(str(root/'OP_Street.blend')) as(a,b): b.collections=['OP_Street']
    sc.collection.children.link(bpy.data.collections['OP_Street'])
quality(); sc.cycles.samples=16; bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
def g(x,y):
    from mathutils import Vector
    z=60
    while True:
        r=sc.ray_cast(dg,Vector((x,y,z)),Vector((0,0,-1)))
        if not r[0]: return 0
        if r[4].name.startswith('Ground'): return r[1].z
        z=r[1].z-.01
for n in names:
    if n=='alt': continue
    if n.startswith('Halt'):
        i,s,sd,c,y=J['stops'][int(n[4:] or 0)]; f=lambda u,v:(c[0]+cos(y)*u-sin(y)*v,c[1]+sin(y)*u+cos(y)*v); a,b=f(-5.5,-7),f(.3,0); h=g(*c[:2]); v=((*a,h+2.0),(*b,h+1.3),28)
    elif n.startswith('Auto'):
        q=[p for p in J['placed'] if p[0]=='Parktasche'][int(n[4:])]; c=q[1]; y=q[4]; f=lambda u,v:(c[0]+cos(y)*u-sin(y)*v,c[1]+sin(y)*u+cos(y)*v); h=g(*c); v=((*f(-9,-6),h+2.4),(*f(0,0),h+.7),30)
    elif n.startswith('Werk'):
        q=[p for p in J['placed'] if p[0].startswith('Auto')][int(n[4:])]; c=q[1]; h=g(*c); y=q[4]; f=lambda u,v:(c[0]+cos(y)*u-sin(y)*v,c[1]+sin(y)*u+cos(y)*v); v=((*f(-9,-9),h+3.4),(*c,h+.7),30)
    else: v=VIEWS[n]
    shot(str(root/('views' if n in('Ortskern','Kreuzung','Haltestelle') and 'alt' not in names else 'work')/(n+'.png')),*v)

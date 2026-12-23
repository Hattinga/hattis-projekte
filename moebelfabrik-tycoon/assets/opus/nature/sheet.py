"""Typenblatt: vorn Unterwuchs, Mitte nahe Bäume, hinten Fernstufen. blender -b --factory-startup -t 2 -P sheet.py"""
import bpy,sys,math
from pathlib import Path
from mathutils import Vector as V,Matrix as M
root=Path(__file__).parent; sys.path.insert(0,str(root)); import flora
from flora import Plant,TREES
PAL=dict(Bark='84664E',Fir='43805C',LeafD='629F4A',LeafL='93BC4C',Accent='E5982F',Pale='ECE7DA',Violet='9270C8',Stone='A5A49A',Wiese='8BAC56')
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; mats={}
def mat(k):
    if k not in mats:
        h=PAL[k]; c=[((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in(0,2,4)]+[1]; m=mats[k]=bpy.data.materials.new(k); m.use_nodes=True; t=m.node_tree
        b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED'); out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL'); b.inputs['Base Color'].default_value=c; b.inputs['Roughness'].default_value=.85
        g=t.nodes.new('ShaderNodeNewGeometry'); x=t.nodes.new('ShaderNodeMixShader'); tr=t.nodes.new('ShaderNodeBsdfTransparent')
        t.links.new(g.outputs['Backfacing'],x.inputs[0]); t.links.new(b.outputs[0],x.inputs[1]); t.links.new(tr.outputs[0],x.inputs[2]); t.links.new(x.outputs[0],out.inputs[0])
    return mats[k]
def show(p,x,y,sub={}):
    p.xform(M.Translation((x,y,0)))
    for r,vs,fs,ns in p.parts:
        me=bpy.data.meshes.new(r); me.from_pydata(vs,[],fs); me.materials.append(mat(sub.get(r,r))); me.normals_split_custom_set(ns); sc.collection.objects.link(bpy.data.objects.new(r,me))
for i,(k,t) in enumerate((('round','mix'),('oval','mix'),('crown','light'),('birch','light'),('crown','gold'),('pine','fir'),('fir','fir'))):
    p=Plant(20+i); TREES[k](p,8.5,True,1,0,t); show(p,-22.5+i*7.5,8)
    p=Plant(40+i); TREES[k](p,8.5,False,1,0,t); show(p,-26+i*8.6,21)
low=[lambda p:flora.bush(p,True,1.15),lambda p:flora.bush(p,True,.8),lambda p:flora.fern(p,True,1.2),lambda p:flora.tuft(p,True,1.2),lambda p:flora.flowers(p,True,'Accent','Pale'),lambda p:flora.flowers(p,True,'Pale'),lambda p:flora.flowers(p,True,'Violet'),lambda p:flora.boulder(p,True,1.0,'Stone'),lambda p:flora.reed(p),lambda p:flora.stump(p,'Pale'),lambda p:flora.log(p,'Accent',3)]
for i,f in enumerate(low): p=Plant(60+i); f(p); show(p,-10.2+i*1.95+(1 if i==10 else 0),-6)
me=bpy.data.meshes.new('b'); me.from_pydata([(-200,-60,0),(200,-60,0),(200,300,0),(-200,300,0)],[],[(0,1,2,3)]); me.materials.append(mat('Wiese')); sc.collection.objects.link(bpy.data.objects.new('b',me))
sc.world=bpy.data.worlds.new('w'); sc.world.use_nodes=True; bg=next(n for n in sc.world.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.69,.83,1,1); bg.inputs[1].default_value=.74
l=bpy.data.lights.new('s','SUN'); l.energy=3; l.angle=.11; l.color=(1,.9,.77); o=bpy.data.objects.new('s',l); o.rotation_euler=(math.radians(40),math.radians(-28),0); sc.collection.objects.link(o)
c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); sc.camera=o; sc.render.engine='CYCLES'; sc.cycles.samples=20; sc.cycles.use_denoising=True; sc.cycles.max_bounces=3
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.resolution_x,sc.render.resolution_y=960,600
for n,p,t,f in(('Typen',(0,-27,9.5),(0,8,2.6),24),('Typen_nah',(0,-15.5,3.6),(0,-6,.35),21)):
    o.location=p; o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler(); c.lens=f; sc.render.filepath=str(root/'views'/(n+'.png')); bpy.ops.render.render(write_still=True)

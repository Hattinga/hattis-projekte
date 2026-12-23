"""Renders inside Werkstueck.blend with the replaced meshes hidden. Args: view names; 'alt' keeps the old houses."""
import json
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).parent))
from common import *
A=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(here.parents[1]/'wm01/Werkstueck.blend'))
sc=bpy.context.scene
for m,bl in(('manifest.json','Houses.blend'),('landmarks_manifest.json','Landmarks.blend')):
    if 'alt' in A or not (here/m).exists():continue
    for n in json.loads((here/m).read_text())['replaces']:bpy.data.objects.remove(bpy.data.objects[n])
    with bpy.data.libraries.load(str(here/bl)) as(s,d):d.objects=s.objects
    for o in d.objects:sc.collection.objects.link(o)
light();sc.cycles.samples=16
V=dict(Fahrt1=((-152,-28,1.75),(-104,-19,2.6),26),Fahrt2=((66,-77.5,.35),(112,-106,1.0),26),Ort=((-30,-165,75),(-8,10,0),32),Osten=((330,-190,60),(262,-90,0),32),
 Kirche=((9,-30,2.2),(-7,8,10.5),26),Fabrik=((-169,57,3.55),(-175,28,3.1),26),Fabrik2=((-184,-52,5),(-196,-6,4.5),24),Garten=((2,-104,3.2),(-12,-76,1.6),28))
z=lambda x,y:y*.028
for n in A:
    if n=='alt':continue
    p,t,l=V[n];render(('Bestand_' if 'alt' in A else '')+n,camera(p,t,l))

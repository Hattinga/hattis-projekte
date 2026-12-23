"""Typenblatt der vier Fahrzeuge."""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from cars import *
bpy.ops.wm.read_factory_settings(use_empty=True)
for r,(y,f) in enumerate(((0,0),(7.2,pi))):
    for i,(n,c) in enumerate(zip(SPEC,(['Red','Teal','White','Yellow'],['Blue','Cream','Yellow','Red'])[r])):
        with at_((i*3.1,y,0),f+.5): car(n,c)
finish('Typen'); exec((root/'render.py').read_text()); stage(); shot(str(root/'views'/'Fahrzeuge.png'),(2.6,-14.5,7.6),(4.75,2.6,.4),36)

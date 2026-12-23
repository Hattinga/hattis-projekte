"""Shared parts of OP_Hall3: everything from ../hall2/common.py, the wall kit from ../hall2/hall.py. Both unchanged."""
import sys, importlib.util; from pathlib import Path
sys.dont_write_bytecode=True
ME=Path(__file__).resolve().parent
def load(name,path):
    s=importlib.util.spec_from_file_location(name,path); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
h2c=load('h2common',ME.parent/'hall2'/'common.py')
globals().update({k:v for k,v in vars(h2c).items() if not k.startswith('__') and k!='ME'}); lib.HERE=ME
COL.update(LampR='e5484d'); MAT.update(LampR='Neon')
DX=-43                      # hall 3 = hall 2 moved by this
LINES={'Sofa':(0,23.2),'Vitrine':(0,14.4)}   # table line of OP_Auto, moved
X0,X1,Y0,Y1=11,37,-27,-14   # storage, outer size
ZF=.040                     # storage floor. 15 mm above the hall floors, because the white dashes of Lines_F4F1E4 (z .034) run through here
DOCK={1:(17.5,-34.2),2:(30.5,-34.2)}; REAR=(11.55,16.55)
LV=(.14,1.90)               # underside of the pallets in ZRack
def take():
    "As in hall2, but a hex colour that already has a name keeps it, so both emitters can share a group"
    name={v.lower():k for k,v in reversed(COL.items())}
    for n,(vs,fs) in p.groups.items():
        g,h=n.rsplit('_',1); k='Glass' if h==GLA else 'Lamp' if h==LAM else name.get(h.lower(),h)
        if h==LAM: COL[k]=h.lower(); MAT[k]='Neon'
        elif k==h: COL[h]=h.lower()
        bm=groups.setdefault((g,k),bmesh.new()); m={}
        for f in fs:
            for i in f:
                if i not in m: m[i]=bm.verts.new(vs[i])
            bm.faces.new([m[i] for i in f]).smooth=True
    p.groups.clear()
def ren(a,b,dx=0): return p.frame(lambda x,y,z:(x+dx,y,z),lambda g:g.replace(a,b))

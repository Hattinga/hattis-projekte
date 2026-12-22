"""Shared parts of OP_Hall2: ../stations/lib.py for furniture, ../plot/lib.py (as p) for the building. Both unchanged."""
import sys, importlib.util; from pathlib import Path
sys.dont_write_bytecode=True
ME=Path(__file__).resolve().parent; sys.path.append(str(ME.parent/'stations'))
import lib; from lib import *
s_=importlib.util.spec_from_file_location('plotlib',ME.parent/'plot'/'lib.py'); p=importlib.util.module_from_spec(s_); s_.loader.exec_module(p)
lib.HERE=ME
COL.update(Steel='263745',Orange='ff9a1f',Red='d43a2f',LampG='10b673',LampY='ffbf50',Screen='1c3a5c',Glass='749dac'); MAT.update(LampG='Neon',LampY='Neon')
PAN,STE,ZIN,BLU,AMB,WOO,WOD,WHI,GLA,LAM,MEM='EBECE4','263745','819298','3855FA','F3B62F','BE8452','9A6238','F4F1E4','749DAC','FCF6DA','9AA8AE'
SHIFT=(43,23.2)            # chair cabinet line = table line of OP_Auto, moved
FL,YARD=.020,.016          # feet sink 5 mm into floor (0.025) and yard (0.022)
COLL={}; ANCH={}; FRAME={}
def solid(g,x,y,w,d,h,b=0): COLL.setdefault(g,[]).append([round(v,3) for v in(x,y,w,d,h,b)])
def B(k,x0,x1,y0,y1,z0,z1,r=0): box(k,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(abs(x1-x0),abs(y1-y0),abs(z1-z0)),r)
def C(k,a,b,r,seg=12,r2=None): kit.cyl(k,a,b,r,seg,r2)
def P3(m,q): return [round(v,4) for v in m@V(q)]
def take():
    "Move the building emitters of plot/lib.py into the groups of stations/lib.py"
    for n,(vs,fs) in p.groups.items():
        g,h=n.rsplit('_',1); k='Glass' if h==GLA else h
        if h!=GLA: COL[h]=h.lower()
        if h==LAM: MAT[h]='Neon'
        bm=groups.setdefault((g,k),bmesh.new()); m={}
        for f in fs:
            for i in f:
                if i not in m: m[i]=bm.verts.new(vs[i])
            bm.faces.new([m[i] for i in f]).smooth=True
    p.groups.clear()

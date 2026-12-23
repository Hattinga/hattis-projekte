"""Shared parts of OP_Market4: everything from ../hall3 (common.py, hall.py, wall kit of store.py). All unchanged."""
import sys, importlib.util; from pathlib import Path
sys.dont_write_bytecode=True
ME=Path(__file__).resolve().parent
s_=importlib.util.spec_from_file_location('h3common',ME.parent/'hall3'/'common.py'); h3c=importlib.util.module_from_spec(s_); s_.loader.exec_module(h3c)
globals().update({k:v for k,v in vars(h3c).items() if not k.startswith('__') and k!='ME'}); lib.HERE=ME
COL.update(Leaf='4b7a42',Amber='f3b62f',Wood='be8452',WoodD='9a6238')
MX0,MX1,MY0,MY1=-14,2,-36,-24      # market, outer size
FZ=.040                            # floor, as in the storage: 18 mm over the paving
DOOR=(-7.2,-4.8,3.05); GATE=(-2.5,.5,3.2); H=5.2
AX,BX=-12.85,-9.1                  # the two rows of podiums, all face +x
PY=(-34.2,-32.25,-29.35,-27.4)     # gap of 1.6 m between the pairs = cross aisle
SHOWS=[(x,y) for y in PY for x in(BX,AX)]
TY,DY=-33.8,-29.9                  # middle of till and desk
SLOT=[-.85-.9*i for i in range(4)]
SX0=-11.75; PITCH=.98; SY_=-24.70; DECK=(.32,1.16)   # shelf: first post, width of a place, middle line, decks

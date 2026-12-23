"""Shared parts of OP_Hall4: everything from ../hall3/common.py, unchanged. Hall 4 = hall 2 moved by SHIFT, so hall 3 moved by (43,-27)."""
import sys, importlib.util; from pathlib import Path
sys.dont_write_bytecode=True
ME=Path(__file__).resolve().parent
s_=importlib.util.spec_from_file_location('h3common',ME.parent/'hall3'/'common.py'); h3c=importlib.util.module_from_spec(s_); s_.loader.exec_module(h3c)
globals().update({k:v for k,v in vars(h3c).items() if not k.startswith('__') and k not in('ME','DX','LINES')}); lib.HERE=ME
SHIFT=(0,-27)
LINES={'Bett':(43,-3.8),'Kommode':(43,-12.6)}      # table line of OP_Auto, moved
REUSE=['H2Base','H2Left','H2Back','H2Roof','H2Gate','H2Lights','H2Shelf']
LOAD=2.07                   # pallet centre in front of the forklift origin
LANE,ALLEY,EXIT=42.1,-12.3,14.2      # way of forklift 2: loading road x, alley y, x of the rear gate
HOLD=39.9                   # wait here while a truck passes, the load ends at 42.57
TRUCK=(42.72,45.4)          # free strip of the big truck (2.52 wide), kerb on the right
STOPS={                     # pallet centre, underside, what happens there
'Bett Einlauf':(38.2,3.1,.302,'Holz ablegen'),'Bett Fertigpalette':(38.3,8.4,.022,'volle Palette holen'),'Bett Magazin':(38.3,10.6,.024,'Leerpaletten'),
'Kommode Einlauf':(38.2,-5.7,.302,'Holz ablegen'),'Kommode Fertigpalette':(38.3,-.4,.022,'volle Palette holen'),'Kommode Magazin':(38.3,1.8,.024,'Leerpaletten')}
def way(y,aisle=-20.5):
    "Corners from the point straight behind the stop to the aisle of the storage, format of wm02-lift.luau"
    return [[LANE,y],[LANE,ALLEY],[EXIT,ALLEY],[EXIT,aisle]]

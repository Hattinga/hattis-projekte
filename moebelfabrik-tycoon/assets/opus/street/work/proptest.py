import sys; sys.path.insert(0,'.')
from cars import *; import props as P
bpy.ops.wm.read_factory_settings(use_empty=True)
T=lambda:sum(len(f)-2 for (v,fs) in bat.values() for f in fs)
def add(x,y,fn,*a,yaw=0):
    t=T()
    with at_((x,y,0),yaw): fn(*a)
    print(getattr(fn,'__name__',fn),a,T()-t)
for i,(n,c) in enumerate(zip(SPEC,['Red','Teal','White','Yellow'])): add(-9+i*2.8,6,car,n,c,'Car')
add(0,0,P.lamp); 
for i,k in enumerate(['Stop','Yield','Priority','Zebra','DeadEnd','Bus','Curve']): add(-7+i*1.15,-1,P.sign,k)
add(-8,-1,P.nameplate,0,pi/2)
for i,f in enumerate([P.bin_,P.hydrant,P.mailbox,P.powerbox,P.bollard,P.planter,P.flowerbox,P.bench]): add(-8+i*1.55,-4,f)
add(5,-1.5,P.shelter); add(5,2.5,P.pillar); add(8.6,1,P.fountain); add(6,-4.5,P.hoop,0); add(6,-4.5,P.bike,.25,'Red')
col,o=finish('Test'); exec(open('render.py').read())
stage(); shot('work/props1.png',(-5,-13,2.6),(-2.6,0,1.1),32); shot('work/props2.png',(5,-11,3.2),(5.2,0,1.2),32); shot('work/cars1.png',(-13,-2,2.2),(-6.5,6,.6),36); shot('work/cars2.png',(3,13.5,2.6),(-4.5,6,.6),36)

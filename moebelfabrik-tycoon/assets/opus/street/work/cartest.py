import sys; sys.path.insert(0,'.')
from cars import *
bpy.ops.wm.read_factory_settings(use_empty=True)
for i,(n,c) in enumerate(zip(SPEC,['Red','Teal','White','Yellow'])):
    st['cell']=n
    with at_((i*2.9,0,0)): car(n,c,'Car')
    
    print(n,sum(len(f)-2 for (ce,g,k),(v,fs) in bat.items() if ce==n for f in fs))
col,o=finish('Cars')
exec(open('render.py').read())
stage(); shot('work/cars1.png',(-3,-9,3.2),(4.2,0,.6),40); shot('work/cars2.png',(11.5,9,3.2),(4.6,0,.6),40)

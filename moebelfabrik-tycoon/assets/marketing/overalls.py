"""Front of the shirt and overalls for the avatar's torso. python overalls.py"""
from pathlib import Path
from PIL import Image,ImageDraw
S=3;W,H=608,576
im=Image.new('RGB',(W*S,H*S),'#23262F');d=ImageDraw.Draw(im)
def r(a,b,c,e,f,q=0):d.rounded_rectangle([a*S,b*S,c*S,e*S],q*S,fill=f)
D,L,N,B='#2F62D9','#86A8F5','#234CB0','#F3C552'
r(-20,392,W+20,H+20,D);r(134,150,474,H,D,16)
for x in(134,406):r(x,-20,x+68,190,D)
for a,b in(((146,162),(462,162)),((146,162),(146,392)),((462,162),(462,392))):      # seams
    for i in range(0,22,2):d.line([tuple((a[k]+(b[k]-a[k])*(i+z)/22)*S for k in(0,1)) for z in(0,1.1)],fill=L,width=4*S)
r(224,232,384,354,N,12);r(224,232,384,258,L,6)
for x in(168,440):
    d.ellipse([(x-21)*S,145*S,(x+21)*S,187*S],fill='#9A7420');d.ellipse([(x-17)*S,147*S,(x+17)*S,181*S],fill=B)
im.resize((W,H),Image.LANCZOS).save(Path(__file__).parent/'overalls.png')

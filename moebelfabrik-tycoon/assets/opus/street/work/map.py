import sys,json,numpy as np
from PIL import Image,ImageDraw
from pathlib import Path
r=Path(__file__).parent; d=json.load(open(r.parent.parent.parent/'wm01/network.json')); g=np.load(r/'ground.npz')
x0,y0,x1,y1,s=map(float,sys.argv[1:6]); out=sys.argv[6]
W,H=int((x1-x0)*s),int((y1-y0)*s); im=Image.new('RGB',(W,H),(140,175,90)); D=ImageDraw.Draw(im)
P=lambda p:((p[0]-x0)*s,(y1-p[1])*s)
for k,c in [('Yard','#bbbdb7'),('Paving','#b3a58f'),('Asphalt','#505961'),('Walk','#adafa9'),('Curb','#e2ddc9'),('Village','#c06050')]:
    for t in g[k]:
        if t[:,0].max()<x0 or t[:,0].min()>x1 or t[:,1].max()<y0 or t[:,1].min()>y1: continue
        D.polygon([P(p) for p in t],fill=c)
def circ(x,y,rr,c,f=None): a,b=P((x,y)); q=rr*s; D.ellipse((a-q,b-q,a+q,b+q),outline=c,fill=f)
for a,b in d['marks']: D.line([P(a),P(b)],fill='white',width=2)
for t in d['trees']: circ(t[0],t[1],t[3]*.3,'#204020'); circ(t[0],t[1],.4,None,'#402010')
for t in d['details']: circ(t[0],t[1],1.6 if t[3]<8 else .8,'#446020')
for t in d['lights']: circ(t[0],t[1],.4,'black','yellow')
for t in d['safe']: circ(t[0],t[1],.8,'red')
for i,r_ in enumerate(d['roads']): D.text(P(r_[len(r_)//2]),'R%d'%i,fill='cyan')
J=json.load(open(r/'placed.json')); from math import cos,sin
def rc(c,w,d_,y,f=None,o=None): D.polygon([P((c[0]+cos(y)*u*w/2-sin(y)*v*d_/2,c[1]+sin(y)*u*w/2+cos(y)*v*d_/2)) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))],fill=f,outline=o)
for k,c,w,h,y in J['gm']: rc(c,w,h,y,'white' if k in('Zebra','Haltelinie') else '#222' if k!='Flicken' else '#3a4048')
for k,c,w,h,y in sorted(J['placed'],key=lambda q:'Park' not in q[0] and 'platz' not in q[0]): 
    f='#d8c8a0' if 'Park' in k or 'platz' in k else '#2040ff' if 'Auto' in k else '#ff2020' if 'Schild' in k or 'name' in k else '#ff00ff'; rc(c,w,h,y,f,'black')
    if 'Schild' in k and s>6: D.text(P(c),k.split()[-1][:5],fill='yellow')
step=10 if x1-x0<250 else 50
for x in range(int(x0//step+1)*step,int(x1),step): D.line([P((x,y0)),P((x,y1))],fill='#888888'); D.text(P((x,y1)),str(x),fill='black')
for y in range(int(y0//step+1)*step,int(y1),step): D.line([P((x0,y)),P((x1,y))],fill='#888888'); D.text(P((x0,y)),str(y),fill='black')
im.save(out)

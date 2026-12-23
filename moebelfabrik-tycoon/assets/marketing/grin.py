"""Big Roblox grin that replaces the neutral mouth. python grin.py"""
from pathlib import Path
from PIL import Image,ImageDraw
S=4;W,H=600,330
im=Image.new('RGBA',(W*S,H*S),(0,0,0,0));d=ImageDraw.Draw(im)
def curve(p,n=30):
    o=[];k=len(p)
    for i in range(k):
        a,b,c,e=p[i-1],p[i],p[(i+1)%k],p[(i+2)%k]
        for j in range(n):
            t=j/n;o.append(tuple(S*.5*(2*b[q]+(c[q]-a[q])*t+(2*a[q]-5*b[q]+4*c[q]-e[q])*t*t+(3*b[q]-a[q]-3*c[q]+e[q])*t**3) for q in(0,1)))
    return o
d.rounded_rectangle([60*S,70*S,540*S,250*S],60*S,fill=(245,205,48,255))
m=[(70,60),(180,104),(300,116),(424,100),(538,46),(520,150),(430,242),(300,274),(172,246),(88,164)]
d.polygon(curve([(300+(x-300)*1.05,158+(y-158)*1.11) for x,y in m]),fill=(38,20,18,255));d.polygon(curve(m),fill=(255,255,255,255))
mask=Image.new('L',im.size,0);ImageDraw.Draw(mask).polygon(curve(m),fill=255)
t=Image.new('RGBA',im.size,(0,0,0,0));q=ImageDraw.Draw(t);c=(190,200,216,255)
for x in(140,220,300,380,460):q.line([(x*S,30*S),((300+(x-300)*.9)*S,300*S)],fill=c,width=5*S)
q.line(curve([(40,110),(180,172),(300,186),(424,170),(560,96),(300,400)],30)[0:120],fill=c,width=5*S,joint='curve')
im.paste(Image.alpha_composite(im,t),(0,0),mask)
im.resize((W,H),Image.LANCZOS).save(Path(__file__).parent/'grin.png')

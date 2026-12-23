import os,sys
from PIL import Image,ImageDraw
H=os.path.dirname(os.path.abspath(__file__)); fs=sorted(f for f in os.listdir(H+'/out') if f.endswith('.png'))
n=8; im=Image.new('RGB',(n*150,-(-len(fs)//n)*165),'#142B47'); d=ImageDraw.Draw(im)
for i,f in enumerate(fs):
    a=Image.open(f'{H}/out/{f}').resize((140,140)); x,y=i%n*150+5,i//n*165+4; im.paste(a,(x,y),a); d.text((x,y+142),f[:-4],fill='white')
im.save(sys.argv[1])

"""python sheet.py <folder with old-*.png>"""
import sys
from PIL import Image, ImageDraw, ImageFont
im=Image.new('RGB',(1806,1176),'#142b47'); d=ImageDraw.Draw(im); f=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',28)
for x,t,p in((0,'Bestand · 27.720 Dreiecke',sys.argv[1]+'/old-'),(906,'OP_Quad · 23.%s Dreiecke'%sys.argv[2],'views/')):
    d.text((x+16,6),t,font=f,fill='#ffbf50')
    for i,v in enumerate(('front','rear')): im.paste(Image.open(p+v+'.png').convert('RGB'),(x,50+i*566))
im.save('views/vergleich.png')

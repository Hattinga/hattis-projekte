from PIL import Image, ImageDraw, ImageFont
F=lambda s:ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',s)
T={'Bench':('Werkbank','detail',11712,6660),'Saw':('Industriesäge','detail',20118,27372),'Quad':('Quad','rear',37442,27720)}
for m,(name,v2,o,a) in T.items():
    im=Image.new('RGB',(1820,1190),'#142b47'); d=ImageDraw.Draw(im)
    d.text((20,12),name,font=F(38),fill='white')
    for x,who,t,n in((0,'astra','Astra',a),(910,'opus','Opus 5.6',o)):
        d.text((x+20,62),f'{t}   ·   {n:,} Dreiecke'.replace(',','.'),font=F(26),fill='#ffbf50')
        for y,v in((105,'main'),(648,v2)): im.paste(Image.open(f'views/{m}-{v}-{who}.png').convert('RGB'),(x+(3 if x else 0),y))
    im.save(f'Vergleich-{m}.jpg',quality=90)

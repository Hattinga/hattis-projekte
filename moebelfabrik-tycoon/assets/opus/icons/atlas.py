"""Two 1024 atlases plus icons.json with cell offsets."""
from PIL import Image
import os,json
H=os.path.dirname(os.path.abspath(__file__)); UP=os.path.expanduser('~/RobloxUploads/')
A='Wood Boards Sanded Stool StoolPaint Carton Screws Lacquer Wrap Quad Starter Sand Assemble Paint Pack Coin'.split()
B=sorted(f[:-4] for f in os.listdir(H+'/out') if f.endswith('.png') and f[:-4] not in A+['Kit'])
out={}
for name,ids,c in(('OP_IconsA',A,256),('OP_IconsB',B,128)):
    im=Image.new('RGBA',(1024,1024),(0,0,0,0)); n=1024//c; assert len(ids)<=n*n
    for i,k in enumerate(ids):
        # bleed colour into transparent pixels so scaled edges stay clean
        s=Image.open(f'{H}/out/{k}.png').convert('RGBA').resize((c-8,c-8),Image.LANCZOS)
        im.paste(s,(i%n*c+4,i//n*c+4)); out[k]=[name[-1],i%n*c,i//n*c,c]
    im.save(UP+name+'.png',optimize=True); im.save(f'{H}/{name}.png',optimize=True); print(name,len(ids),os.path.getsize(UP+name+'.png'))
json.dump(out,open(H+'/icons.json','w'),indent=0); print({k:v for k,v in out.items() if v[0]=='B'})

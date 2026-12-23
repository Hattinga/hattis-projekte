"""Grade and export: raw-*.png -> icon-512.png, thumbnail-1920x1080.png. python finish.py"""
from pathlib import Path
from PIL import Image,ImageEnhance,ImageFilter,ImageChops
here=Path(__file__).parent
def grade(im):
    im=im.convert('RGB')
    im=im.point([round(255*min(1,max(0,(x/255-.02)*1.05))**.93) for x in range(256)]*3)     # lift, keep highlights
    im=ImageEnhance.Color(im).enhance(1.16);im=ImageEnhance.Contrast(im).enhance(1.05)
    glow=im.point(lambda x:max(0,x-215)*3).filter(ImageFilter.GaussianBlur(im.width/90))
    return ImageChops.screen(im,glow.point(lambda x:round(x*.16))).filter(ImageFilter.UnsharpMask(1.4,55,2))
grade(Image.open(here/'raw-icon.png')).resize((512,512),Image.LANCZOS).save(here/'icon-512.png',optimize=True)
grade(Image.open(here/'raw-thumb.png')).save(here/'thumbnail-1920x1080.png',optimize=True)

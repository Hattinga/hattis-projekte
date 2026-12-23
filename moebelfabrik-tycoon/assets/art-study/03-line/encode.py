"""Encode the Blender camera passes into a silent 10-second preview."""
import os,subprocess,shutil
from pathlib import Path
root=Path(__file__).parent
tmp=Path(os.environ['TEMP'])
ff=shutil.which('ffmpeg') or str(next((tmp/'werkstueck-video').rglob('ffmpeg*.exe')))
frames=tmp/'Werkstueck-AS03-final'
assert all((frames/f'{i:03}.png').is_file() for i in range(120))
font="fontfile='C\\:/Windows/Fonts/segoeuib.ttf'"
layers=['pad=864:540:0:0:color=0x101722']
for i,title in enumerate(['Zuschnitt','Schleifen','Montage','Lackieren','Verpacken']):
    layers.append(f"drawtext={font}:text='0{i+1}     {title}':fontsize=21:fontcolor=white:x=28:y=503:enable='between(n,{24*i},{24*i+23})'")
    layers.append(f"drawbox=x={668+i*35}:y=510:w=28:h=5:color=0x648aff:t=fill:enable='gte(n,{24*i})'")
subprocess.run([ff,'-v','error','-y','-framerate','12','-i',str(frames/'%03d.png'),'-vf',','.join(layers),'-c:v','libx264','-threads','4','-pix_fmt','yuv420p','-crf','16','-movflags','+faststart',str(root/'Maschinen.mp4')],check=True)
subprocess.run([ff,'-v','error','-xerror','-i',str(root/'Maschinen.mp4'),'-f','null','-'],check=True)


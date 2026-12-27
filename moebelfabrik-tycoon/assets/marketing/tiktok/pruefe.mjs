// node pruefe.mjs : prueft die fertigen Dateien auf Format, Laenge, Lautheit, Magenta- und Schwarzbilder.
import fs from 'node:fs';import {spawnSync} from 'node:child_process';import {fileURLToPath} from 'node:url';
const K=fileURLToPath(new URL('ausgabe/',import.meta.url)),ff=process.env.FFMPEG||process.env.LOCALAPPDATA+'/Programs/SYNTRA/ffmpeg.exe';let schlecht=0;
for(const f of fs.readdirSync(K).filter(f=>f.endsWith('.mp4'))){
 const r=spawnSync(ff,['-hide_banner','-i',K+f,'-an','-vf','scale=27:48:flags=area,format=rgb24','-f','rawvideo','-'],{maxBuffer:1e9}),t=String(r.stderr),u=String(spawnSync(ff,['-hide_banner','-i',K+f,'-vn','-af','ebur128=peak=true','-f','null','-']).stderr),b=r.stdout,g=27*48*3,n=b.length/g;let mag=0,schw=0;
 for(let i=0;i<n;i++){let m=0,s=0;for(let k=i*g;k<(i+1)*g;k+=3){m+=b[k]>190&&b[k+1]<80&&b[k+2]>190;s+=b[k]+b[k+1]+b[k+2]}if(m>60)mag++;if(s/g<6)schw++}
 const ton=spawnSync(ff,['-v','error','-i',K+f,'-vn','-ac','1','-ar','8000','-f','s16le','-'],{maxBuffer:1e8}).stdout.length/16000,tonOk=Math.abs(ton-n/60)<.1;
 const format=/h264.*yuv420p.*1080x1920.*60 fps/.test(t)&&/aac.*48000/.test(t),I=u.match(/I:\s+(-?[\d.]+) LUFS/g).at(-1),P=u.match(/Peak:\s+(-?[\d.]+) dBFS/g).at(-1);
 if(!format||mag||schw||!tonOk)schlecht++;console.log(f,(n/60).toFixed(2)+' s',format?'Format ok':'FORMAT FALSCH','Ton '+ton.toFixed(2)+(tonOk?' s':' s ZU KURZ'),'Magenta '+mag,'Schwarz '+schw,I,P);
}
process.exit(schlecht?1:0);

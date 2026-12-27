// node cut.mjs [Name ...] : schneidet die TikToks aus videos.json nach ausgabe/<name>.mp4, 1080x1920, 60 Bilder/s.
// bild: [Szene, Dauer, Versatz in s, Tempo]. huss: Zeitpunkte, je eine Dreier-Salve. text: [von, bis, Text, 1 = gelb]. Zeiten in Sekunden.
import fs from 'node:fs';import os from 'node:os';import path from 'node:path';import {spawnSync,spawn} from 'node:child_process';import {fileURLToPath} from 'node:url';
const K=path.dirname(fileURLToPath(import.meta.url)),root=path.join(K,'../../..'),FPS=60;
const ff=process.env.FFMPEG||process.env.LOCALAPPDATA+'/Programs/SYNTRA/ffmpeg.exe';
const V=JSON.parse(fs.readFileSync(path.join(K,'videos.json'))),T=JSON.parse(fs.readFileSync(path.join(K,'../trailer/shots.json')));
const nur=process.argv.slice(2);for(const n of nur)if(!V[n])throw Error('Unbekannt: '+n);
const W=fs.mkdtempSync(path.join(os.tmpdir(),'tiktok-'));fs.mkdirSync(path.join(K,'ausgabe'),{recursive:true});
const lauf=a=>{const r=spawnSync(ff,['-hide_banner','-v','error',...a],{cwd:W,maxBuffer:1e9});if(r.status!==0)throw Error(String(r.stderr)+'\n'+a.join(' ').slice(0,600));return r.stdout};
const los=a=>new Promise((ok,nein)=>{const p=spawn(ff,['-hide_banner','-v','error',...a],{cwd:W});let e='';p.stderr.on('data',d=>e+=d);p.on('close',c=>c?nein(Error(e)):ok())});
const V0=process.env.LOCALAPPDATA+'/Roblox/Versions';
const schrift=(fs.existsSync(V0)?fs.readdirSync(V0):[]).map(v=>`${V0}/${v}/content/fonts/Montserrat-Black.ttf`).find(p=>fs.existsSync(p))||'C:/Windows/Fonts/ariblk.ttf';
fs.copyFileSync(schrift,path.join(W,'s.ttf'));
// Ordner in ton/. Von Little Dudes Salven nur 2 bis 4, die erste ist zu lang fuer einen halben Takt.
const ERZAEHLER='adam',HUSS='dude';
const klappen={};
function klappe(nr){ // letztes Bild mit Magenta (auch ein halbes), danach beginnt die Szene
 if(klappen[nr])return klappen[nr];
 const b=lauf(['-i',path.join(K,'clips',nr+'.mp4'),'-vf',`fps=${FPS},scale=48:27:flags=area,format=rgb24`,'-f','rawvideo','-']),g=48*27*3,n=Math.floor(b.length/g);let z=-1;
 for(let i=0;i<n;i++){let m=0;for(let k=i*g;k<(i+1)*g;k+=3)m+=b[k]>190&&b[k+1]<80&&b[k+2]>190;if(m>48*27*(z<0?.8:.02))z=i}
 if(z<0)throw Error('Keine Klappe in '+nr);return klappen[nr]={ab:z+1,n};
}
const TON={sand:[.65,4.65],hum:[5.7,9.7],engine:[10.75,14.75],lift:[15.8,19.8],tape:[20.45,21.3],sale:[21.55,22.55],done:[22.8,23.5],buy:[23.75,24.35],click:[24.6,24.67]};
async function schneide(name,v){
 let t=0;const teile=[],jobs=[];
 for(const [i,[id,dauer,versatz=0,tempo=1]] of v.bild.entries()){
  const nr=String(id).padStart(2,'0'),k=klappe(nr),s=T.shots.find(x=>x.id===id),n=Math.round((t+dauer)*FPS)-Math.round(t*FPS);
  const p=k.ab+Math.round(((s?s.vorlauf+T.rand:0)+versatz)*FPS);const q=Math.ceil(n*tempo);if(p<k.ab||p+q>k.n)throw Error('Clip '+nr+' zu kurz');
  const f=`${name}-${i}.mp4`;teile.push(f);t+=dauer;
  jobs.push(()=>los(['-y','-i',path.join(K,'clips',nr+'.mp4'),'-vf',`fps=${FPS},trim=start_frame=${p}:end_frame=${p+q},setpts=N/${FPS}/${tempo}/TB,fps=${FPS},transpose=2,crop='min(iw,ih*9/16)':'min(ih,iw*16/9)',scale=1080:1920:flags=lanczos,unsharp=5:5:0.45,setsar=1,eq=contrast=1.04:saturation=1.08,format=yuv420p`,'-an','-frames:v',String(n),'-c:v','libx264','-preset','veryfast','-crf','12','-r',String(FPS),f]));
 }
 for(let i=0;i<jobs.length;i+=3)await Promise.all(jobs.slice(i,i+3).map(f=>f()));
 const sek=+t.toFixed(3),N=Math.round(sek*FPS);let w=0;
 const datei=x=>{const f=`${name}-w${w++}.txt`;fs.writeFileSync(path.join(W,f),x);return f};
 const zeilen=(von,bis,text,gr,y,farbe,pop,rand)=>text.split('\n').map((z,i)=>`drawtext=fontfile=s.ttf:textfile=${datei(z)}:expansion=none:fontsize='${pop&&von>0?`${gr}*(1+0.25*exp(-max(t-${von},0)*18))`:gr}':fontcolor=${farbe}:borderw=${rand}:bordercolor=black:x=(w-tw)/2:y=${y+Math.round(i*gr*1.18)}-th/2:enable='gte(t,${von})*lt(t,${bis})'`);
 const d=[];
 for(const [a,b,x,gelb] of v.text){const l=Math.max(...x.split('\n').map(z=>z.length)),gr=Math.min(118,Math.floor(900/(l*.70)));d.push(...zeilen(a,b,x,gr,430,gelb?'0xFFD23F':'white',true,11))}
 for(const [a,b,x] of v.klein||[])d.push(...zeilen(a,b,x,46,1330,'white',false,6));
 v.huss.forEach((h,i)=>{const bis=Math.min(h+.49,(v.huss[i+1]??99)-.02);for(let k=0;k<3;k++)d.push(...zeilen(+(h+k*.14).toFixed(2),bis,'HUSS!',112,330+k*128,(i+k)%2?'0xFFD23F':'white',true,12))});
 // Ton
 const ein=[],m=[],fa=[];let e=teile.length;const add=(...a)=>{ein.push(...a);return e++};
 const musik=[];
 v.musik.forEach(([f,ab,bei,lang,laut],i)=>{const q=add('-i',path.join(root,'assets/audio/music',f));fa.push(`[${q}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=${ab}:${ab+lang},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st=${lang-.04}:d=0.04,volume=${laut},adelay=${Math.round(bei*1000)}:all=1[m${i}]`);musik.push(`[m${i}]`)});
 const st=add('-i',path.join(root,'assets/opus/audio/OP_Sounds.wav'));
 v.ton.forEach(([n,bei,lang,laut,h=1],i)=>{const [p,q]=TON[n],dd=Math.min(lang,(q-p)/h);fa.push(`[${st}:a]atrim=${p}:${p+dd*h},asetpts=PTS-STARTPTS,asetrate=${Math.round(44100*h)},aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.005,afade=t=out:st=${Math.max(0,dd-.05)}:d=0.05,volume=${laut*.7},adelay=${Math.round(bei*1000)}:all=1[t${i}]`);m.push(`[t${i}]`)});
 v.stimme.forEach(([n,bei],i)=>{const q=add('-i',path.join(K,'ton',ERZAEHLER,n+'.wav'));fa.push(`[${q}:a]aresample=48000,aformat=channel_layouts=stereo,highpass=f=90,acompressor=threshold=-18dB:ratio=3:makeup=2,volume=1.1,adelay=${Math.round(bei*1000)}:all=1[v${i}]`);m.push(`[v${i}]`)});
 v.huss.forEach((h,i)=>{const q=add('-i',path.join(K,'ton',HUSS,`huss${i%3+2}.wav`));fa.push(`[${q}:a]aresample=48000,aformat=channel_layouts=stereo,highpass=f=120,volume=1.6,adelay=${Math.round(h*1000)}:all=1[y${i}]`);m.push(`[y${i}]`)});
 const bildf=teile.map((_,i)=>`[${i}:v]`).join('')+`concat=n=${teile.length}:v=1:a=0,fps=${FPS},setpts=N/${FPS}/TB,${d.join(',')},format=yuv420p[v]`;
 const stumm=path.join(W,name+'-v.mp4');fs.writeFileSync(path.join(W,name+'-f.txt'),bildf);
 await los(['-y',...teile.flatMap(f=>['-i',f]),'-/filter_complex',name+'-f.txt','-map','[v]','-frames:v',String(N),'-c:v','libx264','-preset','medium','-crf','18','-maxrate','25M','-bufsize','50M','-r',String(FPS),'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',stumm]);
 const fassung=async(aus,spuren,filter)=>{
  // Stille ab 0 als erste Spur, sonst beginnt die Mischung erst mit der ersten Spur und verschluckt alles davor.
  const g=filter.join(';')+`;anullsrc=r=48000:cl=stereo:d=${sek}[null];[null]${spuren.join('')}amix=inputs=${spuren.length+1}:normalize=0:duration=longest,apad,atrim=0:${sek}`,raw=path.join(W,aus+'.wav');
  // Eingaben beginnen im Bildteil bei teile.length, hier bei 0.
  const g0=g.replace(/\[(\d+):a\]/g,(_,n)=>`[${n-teile.length}:a]`);fs.writeFileSync(path.join(W,aus+'-a.txt'),g0+'[a]');
  await los(['-y',...ein,'-/filter_complex',aus+'-a.txt','-map','[a]',raw]);
  const r=spawnSync(ff,['-hide_banner','-i',raw,'-af','ebur128','-f','null','-']);const I=+String(r.stderr).match(/I:\s+(-?[\d.]+) LUFS/g).at(-1).match(/-?[\d.]+/)[0];
  await los(['-y','-i',stumm,'-i',raw,'-map','0:v','-map','1:a','-c:v','copy','-af',`volume=${(-14-I).toFixed(2)}dB,alimiter=limit=0.84:level=0`,'-c:a','aac','-b:a','192k','-ar','48000','-t',String(sek),'-movflags','+faststart',path.join(K,'ausgabe',aus+'.mp4')]);
  console.log(`${aus}.mp4 ${sek} s, ${(fs.statSync(path.join(K,'ausgabe',aus+'.mp4')).size/1e6).toFixed(1)} MB, vorher ${I} LUFS`);
 };
 await fassung(name,[...musik,...m],fa);
 if(v.stimme.length>2)await fassung(name+'-ohne-musik',m,fa.filter(x=>!/\[m\d+\]$/.test(x)));
}
for(const n of nur.length?nur:Object.keys(V))await schneide(n,V[n]);
fs.rmSync(W,{recursive:true,force:true});

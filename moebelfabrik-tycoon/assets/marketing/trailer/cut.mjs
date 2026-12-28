// node cut.mjs [clips=Ordner] [aus=Datei.mp4] [musik=Datei] [logo=PNG] [arbeit=Ordner] [zeitlupe=5:2,14:2] [versatz=5:-3] [probe=1]
// Schneidet die Clips auf die Schlaege aus shots.json. Fehlende Clips sind ein Fehler, ausser mit probe=1.
import fs from 'node:fs';import os from 'node:os';import path from 'node:path';import {spawnSync} from 'node:child_process';import {fileURLToPath} from 'node:url';
const hier=path.dirname(fileURLToPath(import.meta.url)),root=path.join(hier,'../../..');
const ff=process.env.FFMPEG||process.env.LOCALAPPDATA+'/Programs/SYNTRA/ffmpeg.exe';
const arg=Object.fromEntries(process.argv.slice(2).map(a=>{const i=a.indexOf('=');return[a.slice(0,i),a.slice(i+1)]}));
for(const k in arg)if(!['clips','aus','musik','logo','arbeit','zeitlupe','versatz','probe'].includes(k)){console.error('Unbekannt: '+k);process.exit(1)}
const S=JSON.parse(fs.readFileSync(path.join(hier,'shots.json'),'utf8')),FPS=S.fps,N=S.frames;
const clips=path.resolve(arg.clips||path.join(hier,'clips')),aus=path.resolve(arg.aus||path.join(hier,'ausgabe/trailer.mp4'));
const W=path.resolve(arg.arbeit||fs.mkdtempSync(path.join(os.tmpdir(),'trailer-')));fs.mkdirSync(W,{recursive:true});fs.mkdirSync(path.dirname(aus),{recursive:true});
const paare=t=>Object.fromEntries((t||'').split(',').filter(Boolean).map(x=>x.split(':').map(Number)));
const lupe=paare(arg.zeitlupe),versatz=paare(arg.versatz);
const lauf=(a,o={})=>{const r=spawnSync(ff,['-hide_banner','-v','error',...a],{maxBuffer:1e9,cwd:W,...o});if(r.status!==0){console.error(String(r.stderr));console.error('ffmpeg: '+a.join(' ').slice(0,900));process.exit(1)}return r.stdout};
let ab=0;for(const s of S.shots){if(s.von!==ab||s.bis<=s.von)throw Error('Luecke vor Shot '+s.id);ab=s.bis}if(ab!==N)throw Error('Ende stimmt nicht');
const schrift=n=>{for(const v of fs.existsSync(process.env.LOCALAPPDATA+'/Roblox/Versions')?fs.readdirSync(process.env.LOCALAPPDATA+'/Roblox/Versions'):[]){const p=`${process.env.LOCALAPPDATA}/Roblox/Versions/${v}/content/fonts/${n}`;if(fs.existsSync(p))return p}return 'C:/Windows/Fonts/ariblk.ttf'};
fs.copyFileSync(schrift('Montserrat-Black.ttf'),path.join(W,'schrift.ttf')); // kurzer Name, weil drawtext Doppelpunkte im Pfad schlecht vertraegt
// Klappe: das letzte Magenta-Bild, danach beginnt die Aufnahme. Dazu zaehlen, wie viele Bilder wirklich neu sind.
const BW=48,BH=27;
function klappe(datei){
 const b=lauf(['-i',datei,'-vf',`fps=${FPS},scale=${BW}:${BH}:flags=area,format=rgb24`,'-f','rawvideo','-']);
 const g=BW*BH*3,n=Math.floor(b.length/g);let letzte=-1;
 for(let i=0;i<n;i++){let m=0;for(let k=i*g;k<(i+1)*g;k+=3)m+=b[k]>190&&b[k+1]<80&&b[k+2]>190;if(m>BW*BH*.8)letzte=i}
 const neu=(von,bis)=>{let c=0;for(let i=Math.max(1,von);i<Math.min(n,bis);i++){let d=0;for(let k=0;k<g;k++)d+=Math.abs(b[i*g+k]-b[(i-1)*g+k]);if(d>g*.02)c++}return c/((Math.min(n,bis)-von)/FPS)};
 return {ab:letzte+1,n,neu};
}
const teile=[];
for(const [i,s] of S.shots.entries()){
 const n=s.bis-s.von,nr=String(s.id).padStart(2,'0'),clip=path.join(clips,nr+'.mp4'),naechster=S.shots[i+1];
 const ein=[];let vor;
 if(fs.existsSync(clip)){
  const k=klappe(clip),z=lupe[s.id]||1;
  if(!k.ab){console.error(`Clip ${nr}: keine Klappe gefunden, neu aufnehmen`);process.exit(1)}
  const p=k.ab+Math.round((s.vorlauf+S.rand*z)*FPS)+(versatz[s.id]||0);
  if(p<k.ab||p+n*z>k.n){console.error(`Clip ${nr}: zu kurz oder Versatz falsch, braucht ${p+n*z} Bilder, hat ${k.n}`);process.exit(1)}
  console.log(`${nr} ${s.name}: Klappe bis Bild ${k.ab}, Schnitt ab ${p}, echte Bilder/s ${k.neu(p,p+n*z).toFixed(0)}`);
  ein.push('-i',clip);vor=`fps=${FPS},trim=start_frame=${p}:end_frame=${p+n*z},setpts=(PTS-STARTPTS)/${z},fps=${FPS}`;
 }else if(arg.probe){console.log(nr+' '+s.name+': Platzhalter');ein.push('-f','lavfi','-i',`testsrc2=s=1920x1080:r=${FPS}:d=${n/FPS+1}`);vor='null'}
 else{console.error('Clip fehlt: '+clip);process.exit(1)}
 const f=[vor,`crop='min(iw,ih*16/9)':'min(ih,iw*9/16)'${s.balken===false?':0:0':''}`,'scale=1920:1080:flags=lanczos:in_color_matrix=bt709:out_color_matrix=bt709:in_range=tv:out_range=tv','setsar=1','format=yuv420p',`tpad=stop_mode=clone:stop=4,trim=end_frame=${n}`,'setpts=N/'+FPS+'/TB',
  'eq=contrast=1.04:saturation=1.06'];
 if(s.start==='wisch')f.push("dblur=angle=0:radius=90:enable='lt(n,3)'","dblur=angle=0:radius=34:enable='between(n,3,6)'");
 if(naechster?.start==='wisch')f.push(`dblur=angle=0:radius=34:enable='between(n,${n-6},${n-4})'`,`dblur=angle=0:radius=90:enable='gte(n,${n-3})'`);
 if(s.start==='blitz')f.push('fade=t=in:start_frame=0:nb_frames=9:color=white');
 if(s.start==='blende')f.push('fade=t=in:start_frame=0:nb_frames=45');
 const t=`t${nr}.mp4`;lauf(['-y',...ein,'-vf',f.join(','),'-an','-c:v','libx264','-preset','veryfast','-crf','10','-r',String(FPS),'-video_track_timescale','15360','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',t]);
 teile.push(t);
}
// Balken, Texte und Logo liegen auf der ganzen Zeitachse.
const BALKEN=130,offen=S.shots.filter(s=>s.balken===false);
const zu=offen.map(s=>`clip(min((n-${s.von})/8,(${s.bis}-n)/8),0,1)`).join('+')||'0';
const wort=t=>{const f='wort'+wort.n+++'.txt';fs.writeFileSync(path.join(W,f),t);return f};wort.n=0;
const da=(a,b)=>`alpha='clip(min((n-${a})/8,(${b}-n)/10),0,1)'`;
// Im Filter verbinden, nicht mit dem concat-Demuxer: der baut den Filter je Datei neu auf, und die Bildzaehlung n faengt wieder bei 0 an.
const T=teile.length,TONBLATT=T+2,EXTRA=T+3;
let v=teile.map((t,i)=>`[${i}:v]trim=end_frame=${S.shots[i].bis-S.shots[i].von},setpts=N/${FPS}/TB,setsar=1,format=yuv420p[p${i}];`).join('')+teile.map((t,i)=>`[p${i}]`).join('')+`concat=n=${T}:v=1:a=0,fps=${FPS},setpts=N/${FPS}/TB[film];[film][${T}:v]overlay=0:'-${BALKEN}*(${zu})':eval=frame[x1];[x1][${T+1}:v]overlay=0:'${1080-BALKEN}+${BALKEN}*(${zu})':eval=frame[x2];[x2]`;
v+=S.texte.map(t=>`drawtext=fontfile=schrift.ttf:textfile=${wort(t.text)}:fontsize=92:fontcolor=white:shadowcolor=black@0.55:shadowx=0:shadowy=5:x=(w-tw)/2:y=${1080-BALKEN}-th-70:enable='between(n,${t.von},${t.bis})':${da(t.von,t.bis)}`).join(',');
const L=S.logo,ein=[];
if(arg.logo){ein.push('-loop','1','-framerate',String(FPS),'-t',String(N/FPS),'-i',path.resolve(arg.logo));
 v+=`,eq=brightness='-0.14*clip((n-${L.von})/18,0,1)':eval=frame[x3];[${EXTRA}:v]format=rgba,scale=1300:620:force_original_aspect_ratio=decrease,fade=t=in:st=${L.von/FPS}:d=0.2:alpha=1[lg];[x3][lg]overlay=(W-w)/2:(H-h)/2:enable='gte(n,${L.von})'`;
}else{
 // Der Name springt auf den Schlag etwas zu gross ins Bild und setzt sich.
 const gr=g=>`fontsize='${g}*(1+0.22*exp(-max(n-${L.von},0)/4))'`;
 v+=`,eq=brightness='-0.14*clip((n-${L.von})/18,0,1)':eval=frame`;
 for(const [t,g,y,c] of [[L.zeile1,132,445,'white'],[L.zeile2,190,615,'0xFFBF50']])v+=`,drawtext=fontfile=schrift.ttf:textfile=${wort(t)}:${gr(g)}:fontcolor=${c}:shadowcolor=black@0.6:shadowx=0:shadowy=7:x=(w-tw)/2:y=${y}-th/2:enable='gte(n,${L.von})'`;
}
v+=`,fade=t=out:start_frame=${N-24}:nb_frames=24,format=yuv420p[v]`;
// Ton: Musik (oder Klicks zum Pruefen) und Geraeusche aus dem Tonblatt des Spiels, Bereiche wie in wm02-audio.luau.
const TON={sand:[.65,4.65],hum:[5.7,9.7],engine:[10.75,14.75],lift:[15.8,19.8],tape:[20.45,21.3],sale:[21.55,22.55],done:[22.8,23.5],buy:[23.75,24.35],click:[24.6,24.67]};
const sek=N/FPS;let a='',m=[];
if(arg.musik){ein.push('-i',path.resolve(arg.musik));a+=`[${arg.logo?EXTRA+1:EXTRA}:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:${sek},volume=0.9[mu];`}
else{ein.push('-f','lavfi','-i',`aevalsrc='${S.hits.map(h=>`between(t,${h/FPS},${h/FPS+.06})*sin(2*PI*1000*(t-${h/FPS}))`).join('+')}':s=48000:d=${sek}`);a+=`[${arg.logo?EXTRA+1:EXTRA}:a]aformat=channel_layouts=stereo[mu];`;console.log('Keine Musik angegeben: Klicks auf den Schlaegen')}
m.push('[mu]');let k=0;
for(const s of S.shots)for(const [name,wann,lang,laut,hoehe=1] of s.ton||[]){const [p,q]=TON[name],d=Math.min(lang,(q-p)/hoehe),ms=Math.round((s.von/FPS+wann)*1000);
 a+=`[${TONBLATT}:a]atrim=${p}:${p+d*hoehe},asetpts=PTS-STARTPTS,asetrate=${Math.round(44100*hoehe)},aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.02,afade=t=out:st=${Math.max(0,d-.12)}:d=0.12,volume=${laut},adelay=${ms}:all=1[g${k}];`;m.push(`[g${k++}]`)}
a+=`${m.join('')}amix=inputs=${m.length}:normalize=0:duration=first,alimiter=limit=0.89:level=0,apad,atrim=0:${sek}[a]`;
fs.writeFileSync(path.join(W,'filter.txt'),v+';'+a);
const balken=['-f','lavfi','-i',`color=black:s=1920x${BALKEN}:r=${FPS}:d=${sek}`];
lauf(['-y',...teile.flatMap(t=>['-i',t]),...balken,...balken,'-i',path.join(root,'assets/opus/audio/OP_Sounds.wav'),...ein,'-/filter_complex','filter.txt','-map','[v]','-map','[a]','-frames:v',String(N),'-c:v','libx264','-preset','slow','-crf','16','-maxrate','60M','-bufsize','120M','-r',String(FPS),'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-ar','48000','-t',String(sek),'-movflags','+faststart',aus]);
const bilder=lauf(['-i',aus,'-map','0:v','-f','framecrc','-']).toString().split('\n').filter(l=>/^0,/.test(l)).length;if(bilder!==N){console.error(`Falsche Laenge: ${bilder} statt ${N} Bilder`);process.exit(1)}
const mb=fs.statSync(aus).size/1e6;console.log(`${aus}  ${mb.toFixed(1)} MB`);if(mb>=375){console.error('Zu gross fuer Roblox');process.exit(1)}
if(!arg.arbeit)fs.rmSync(W,{recursive:true,force:true});

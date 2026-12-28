// STIMME=<stimme> node zerlege.mjs <datei.mp3> <name> [name ...] : trennt eine Aufnahme an den langen Pausen in ton/<stimme>/roh/<name>.wav. LUECKE (s) und SCHWELLE sind einstellbar.
import {spawnSync} from 'node:child_process';import path from 'node:path';import {fileURLToPath} from 'node:url';
const K=path.dirname(fileURLToPath(import.meta.url)),ff=process.env.FFMPEG||process.env.LOCALAPPDATA+'/Programs/SYNTRA/ffmpeg.exe',[datei,...namen]=process.argv.slice(2),R=44100;
const r=spawnSync(ff,['-v','error','-i',datei,'-ac','1','-ar',String(R),'-f','s16le','-'],{maxBuffer:1e9});if(r.status)throw Error(String(r.stderr));
const b=new Int16Array(r.stdout.buffer,r.stdout.byteOffset,r.stdout.length>>1),h=R/100,laut=[];
for(let i=0;i+h<=b.length;i+=h){let s=0;for(let k=i;k<i+h;k++)s+=b[k]*b[k];laut.push(Math.sqrt(s/h)>+(process.env.SCHWELLE||250))}
const luecke=+(process.env.LUECKE||.7)*100,st=[];let a=-1,z=-1;
laut.forEach((l,i)=>{if(!l)return;if(a<0)a=i;else if(i-z>luecke){st.push([a,z]);a=i}z=i});if(a>=0)st.push([a,z]);
const gut=st.filter(([a,z])=>z-a>8);console.log(gut.map(([a,z])=>(a/100).toFixed(2)+'-'+(z/100).toFixed(2)).join('  '));
if(gut.length!==namen.length)throw Error(`${gut.length} Stuecke, aber ${namen.length} Namen`);
gut.forEach(([a,z],i)=>{const x=spawnSync(ff,['-v','error','-y','-i',datei,'-ss',String(Math.max(0,a/100-.05)),'-to',String(z/100+.12),'-ac','1','-ar',String(R),path.join(K,'ton',process.env.STIMME,'roh',namen[i]+'.wav')]);if(x.status)throw Error(String(x.stderr))});

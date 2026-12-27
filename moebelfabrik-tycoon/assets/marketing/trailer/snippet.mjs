// node snippet.mjs <1-14|englisch|messen|pruefen|stopp|status> [licht=gold|morgen] [standbild=0.5] [halten=8] [zeitlupe=2] [stand=A|C] [freunde=1] [trotzdem=1]
// Schreibt fertigen Luau-Code nach stdout. In den Client des Spieltests schicken.
import fs from 'node:fs';
const dir=new URL('.',import.meta.url);
const [was,...rest]=process.argv.slice(2);
if(was==='status'){console.log('return tostring(workspace:GetAttribute("WMTrailer"))');process.exit()}
const s=JSON.parse(fs.readFileSync(new URL('shots.json',dir)));
const n=Number(was),nr=Number.isInteger(n)&&s.shots.some(x=>x.id===n);
if(!nr&&!['englisch','messen','pruefen','stopp'].includes(was)){console.error('Unbekannt: '+was);process.exit(1)}
const lua=v=>typeof v==='string'?JSON.stringify(v):String(v);
const o=nr?{shot:n}:{was};
for(const r of rest){const [k,v]=r.split('=');if(!['licht','standbild','halten','zeitlupe','stand','freunde','trotzdem'].includes(k)||!v){console.error('Unbekannt: '+r);process.exit(1)}
 o[k]=['freunde','trotzdem'].includes(k)?true:isNaN(v)?v:Number(v)}
const tab=t=>'{'+Object.entries(t).map(([k,v])=>k+'='+lua(v)).join(',')+'}';
const plan=`{rand=${s.rand},klappe=${s.klappe},`+s.shots.map(x=>`[${x.id}]=`+tab({name:x.name,stand:x.stand,vorlauf:x.vorlauf,dauer:(x.bis-x.von)/s.fps})).join(',')+'}';
console.log(fs.readFileSync(new URL('kamera.luau',dir),'utf8').replace(/\r/g,'').replace('local PLAN=nil --@PLAN',()=>'local PLAN='+plan).replace('local AUFTRAG=nil --@AUFTRAG',()=>'local AUFTRAG='+tab(o)));

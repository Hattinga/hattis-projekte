// node snippet.mjs <Szene> [standbild=0.5] [halten=6] [bpm=120]  : fertiger Luau-Code nach stdout, in den Client des Spieltests schicken.
import fs from 'node:fs';
const [n,...rest]=process.argv.slice(2),o={shot:Number(n)};
if(!o.shot)throw Error('Szene fehlt');
for(const r of rest){const [k,v]=r.split('=');if(!['standbild','halten','bpm'].includes(k)||isNaN(v))throw Error('Unbekannt: '+r);o[k]=Number(v)}
const s=fs.readFileSync(new URL('szene.luau',import.meta.url),'utf8').replace(/\r/g,'');
console.log(s.replace('local AUFTRAG=nil --@AUFTRAG',()=>'local AUFTRAG={'+Object.entries(o).map(([k,v])=>k+'='+v).join(',')+'}'));

// node pruefe.mjs : rechnet jede Kamerafahrt gegen die Kollisionskoerper des vollen Hofs nach (aus dem Spielcode gelesen, ohne Studio).
import fs from 'node:fs';import os from 'node:os';import path from 'node:path';import {execFileSync} from 'node:child_process';import {fileURLToPath} from 'node:url';
const hier=path.dirname(fileURLToPath(import.meta.url)),root=path.join(hier,'../../..');
const lies=p=>fs.readFileSync(path.join(root,p),'utf8').replace(/\r/g,'');
const srv=lies('tools/studio/wm02-game.server.luau');
let sol=srv.slice(srv.indexOf('local solids={'),srv.indexOf('local function pos(plot,x,y,z)')).replace('require(script.YardSolids)','YARDSOLIDS');
const liste=n=>`{"${n}Saw","${n}Sand","${n}Assemble","${n}Paint","${n}Pack"}`;
const quad=lies('tools/studio/wm02-quad.luau');
const zeile=k=>quad.match(new RegExp('^V\\.'+k+'=.*$','m'))[0];
const kam=fs.readFileSync(path.join(hier,'kamera.luau'),'utf8').replace(/\r/g,'').replace('local AUFTRAG=nil','local AUFTRAG={nurbahn=true}');
const code=`
local rows={-34.2,-32.25,-29.35,-27.4}
local V={line={},moved={Statue={-76.6,-28}}} ${zeile('shift')} ${zeile('lines')} ${zeile('halls')} ${zeile('hall4')} V.SHELF2=1.8
for _,n in {"Saw","Sand","Assemble","Paint","Pack"} do V.line["Chair"..n]={base=n} end
local line=V.line
local M={chairs=${liste('Chair')},auto=${liste('Table')},lines={}}
for n,inn in {Closet="ClosetIn",Sofa="SofaIn",Vitrine="VitrineIn",Bed="BedIn",Dresser="DresserIn"} do table.insert(M.lines,{name=n,kind=n,inn=inn,ids={n.."Saw",n.."Sand",n.."Assemble",n.."Paint",n.."Pack"}}) end
local YARDSOLIDS=(function() ${lies('tools/studio/wm02-yard-solids.luau')} end)()
${sol}
local Yard=(function() local Vector3,CFrame=nil,nil ${lies('tools/studio/wm02-yard.luau')} end)()
for id,rows in solids do
 if id:find("^V%u") then continue end
 for _,r in rows do
  local own=rows[1]
  local dx,dy=0,0
  if not FREE[id] then dx,dy=Yard.by(own[1],own[2]) end
  print("K",id,r[1]+dx,r[2]+dy,r[3],r[4],r[5],r[6] or 0,r[7] or 0)
 end
end
local BAHN,bahn=(function() ${kam} end)()
for id,b in BAHN do
 if b.auge and not b.an then for i=0,40 do local e,z,f=bahn(id,i/40) print("B",id,i/40,e[1],e[2],e[3],if b.folgt then 24 else z[1],if b.folgt then -52-i*.35 else z[2],if b.folgt then 1.4 else z[3],f) end end
end
-- Lkw: Kamera haengt am Fahrzeug, darum die ganze Strecke mal alle Abstaende.
do local b=BAHN[10] local p,q=b.fahrt.weg[1],b.fahrt.weg[2]
 for i=0,40 do for j=0,4 do
  local e,z=bahn(10,j/4) local x=p[1]+(q[1]-p[1])*i/40
  print("B",10,i/40,x+e[2],p[2]+e[1],e[3],x+z[2],p[2],z[3],70)
 end end
end`.replace(/^/,`local FREE={} for _,k in {${[...srv.match(/local free=\{(.*?)\}/s)[1].matchAll(/(\w+)=true/g)].map(m=>`"${m[1]}"`).join(',')}} do FREE[k]=true end\n`);
const tmp=path.join(os.tmpdir(),'trailer-pruefe.luau');fs.writeFileSync(tmp,code);
const out=execFileSync(path.join(root,'.local/luau-0.747/bin/luau.exe'),[tmp],{encoding:'utf8',maxBuffer:1e8});fs.unlinkSync(tmp);
const koerper=[],fahrt={};
for(const l of out.split('\n')){const [a,id,...n]=l.trim().split(/\t/);if(a==='K'){const [x,y,w,d,h,b,g]=n.map(Number);koerper.push({id,x,y,w,d,h,b,g:g*Math.PI/180})}else if(a==='B')(fahrt[id]??=[]).push(n.map(Number))}
const leer=new Set(['1','2','3']);let fehler=0;
const drin=(k,p,r)=>{const c=Math.cos(k.g),s=Math.sin(k.g),dx=p[0]-k.x,dy=p[1]-k.y;return Math.abs(dx*c+dy*s)<k.w/2+r&&Math.abs(-dx*s+dy*c)<k.d/2+r&&p[2]>k.b-r&&p[2]<k.b+k.h+r};
console.log(koerper.length+' Koerper');
const weg={5:k=>true,6:k=>/^Table/.test(k),12:k=>/^(H[234]|Z|K|Dock|HallShelf|WoodRack|Palletizer|Closet|Sofa|Vitrine|Bed|Dresser)/.test(k)};
for(const [id,ps] of Object.entries(fahrt)){
 const ks=leer.has(id)?koerper.filter(k=>k.id==='Starter'):koerper,bad=new Set();let tempo=0;
 ps.forEach((p,i)=>{const [u,x,y,z,a,b,c]=p;
  for(const k of ks)if(!/^H?\d?Base$|^[ZK]Base$/.test(k.id)&&drin(k,[x,y,z],.25))bad.add(`${Math.round(u*100)}% in ${k.id}`);
  const n=Math.hypot(a-x,b-y,c-z);
  for(let d=.3;d<n-1.6;d+=.15){const q=[x+(a-x)*d/n,y+(b-y)*d/n,z+(c-z)*d/n];const k=ks.find(k=>!weg[id]?.(k.id)&&!/Base$/.test(k.id)&&drin(k,q,0));if(k){bad.add(`Blick verdeckt nach ${d.toFixed(1)} m von ${k.id}`);break}}
 });
 if([...bad].some(b=>b.includes('% in')))fehler++;
 console.log(id.padStart(2),bad.size?[...bad].slice(0,6).join('; '):'frei');
}
process.exit(fehler?1:0);

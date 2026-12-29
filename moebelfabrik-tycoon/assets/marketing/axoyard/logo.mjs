// node logo.mjs : zeichnet Logo, Titelbild und Banner als SVG und nimmt sie mit Edge als PNG auf.
import fs from 'node:fs';import os from 'node:os';import path from 'node:path';import {spawnSync} from 'node:child_process';import {fileURLToPath,pathToFileURL} from 'node:url';
const K=path.dirname(fileURLToPath(import.meta.url)),DUNKEL='#0b0b0c',HELL='#ffffff',SCHATTEN='#17171a';
// AX: Das rechte Bein vom A ist zugleich ein Strich vom X. Breite 122, Hoehe 100.
const AX=[[[0,100],[48,0],[74,0],[122,100],[96,100],[61,27],[26,100]],[[68.33,57.6],[81.25,84.9],[74,100],[48,100]],[[96,0],[122,0],[101.7,42.4],[88.75,15.1]]];
// Buchstaben, Hoehe 100: [Breite, Flaechen]. Die zweite Flaeche ist ein Loch.
const B={
 A:[98,[[0,100],[36,0],[62,0],[98,100],[72,100],[49,33],[26,100]]],
 X:[98,[[0,0],[28,0],[49,32],[70,0],[98,0],[64,50],[98,100],[70,100],[49,68],[28,100],[0,100],[34,50]]],
 O:[90,[[14,0],[76,0],[90,14],[90,86],[76,100],[14,100],[0,86],[0,14]],[[24,23],[24,77],[66,77],[66,23]]],
 Y:[96,[[0,0],[28,0],[48,37],[68,0],[96,0],[60,63],[60,100],[36,100],[36,63]]],
 R:[90,[[0,0],[74,0],[88,14],[88,51],[74,65],[70,65],[90,100],[62,100],[43,66],[24,66],[24,100],[0,100]],[[24,22],[24,45],[64,45],[64,22]]],
 D:[90,[[0,0],[68,0],[90,22],[90,78],[68,100],[0,100]],[[24,23],[24,77],[58,77],[66,69],[66,31],[58,23]]],
 S:[84,[[14,0],[84,0],[84,22],[24,22],[24,39],[70,39],[84,53],[84,86],[70,100],[0,100],[0,78],[60,78],[60,61],[14,61],[0,47],[0,14]]],
 T:[84,[[0,0],[84,0],[84,23],[54,23],[54,100],[30,100],[30,23],[0,23]]],
 U:[88,[[0,0],[24,0],[24,77],[64,77],[64,0],[88,0],[88,86],[74,100],[14,100],[0,86]]],
 I:[24,[[0,0],[24,0],[24,100],[0,100]]]};
const ENG={AX:-8,YA:-26,AR:-4,OY:-4,XO:-4};
const f=n=>+n.toFixed(2),pfad=(fl,x,y,s)=>fl.map(p=>'M'+p.map(([a,b])=>f(x+a*s)+' '+f(y+b*s)).join('L')+'Z').join('');
function wort(t,x,y,h,luft){const s=h/100;let d='',w=0;[...t].forEach((c,i)=>{d+=pfad(B[c].slice(1),x+w*s,y,s);w+=B[c][0]+(i<t.length-1?luft+(ENG[c+t[i+1]]||0):0)});return {d,w:w*s}}
const svg=(w,h,innen)=>`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}"><rect width="${w}" height="${h}" fill="${DUNKEL}"/>${innen}</svg>\n`;
const weg=(d,farbe)=>`<path fill="${farbe}" fill-rule="evenodd" d="${d}"/>`;
const mitte=(w,h,hoehe)=>pfad(AX,w/2-.61*hoehe,h/2-hoehe/2,hoehe/100);
function quer(w,h,hoehe){ // Zeichen links, Schriftzug rechts, beides gleich hoch und zusammen mittig
 const lang=wort('AXOYARD',0,0,hoehe*.60,13).w,luecke=hoehe*.26,x=(w-(hoehe*1.22+luecke+lang))/2,y=(h-hoehe)/2,tx=x+hoehe*1.22+luecke;
 const kh=hoehe*.24,eng=wort('STUDIOS',0,0,kh,0).w,luft=(lang-eng)/6/(kh/100);
 return weg(pfad(AX,w*.80-h*1.0,-h*.35,h*1.7/100),SCHATTEN)+weg(pfad(AX,x,y,hoehe/100)+wort('AXOYARD',tx,y,hoehe*.60,13).d+wort('STUDIOS',tx,y+hoehe-kh,kh,luft).d,HELL);
}
// Titelbild ohne Schrift: Roblox legt Symbol und Gruppennamen darueber.
const muster=(w,h)=>[[-.10,'#141416'],[.30,'#1b1b1f'],[.70,'#26262b']].map(([x,c])=>weg(pfad(AX,w*x,-h*.15,h*1.3/100),c)).join('');
const aus={logo:svg(1024,1024,weg(mitte(1024,1024,480),HELL)),cover:svg(1440,456,muster(1440,456)),banner:svg(1920,1080,quer(1920,1080,200))};
for(const [n,s] of Object.entries(aus))fs.writeFileSync(path.join(K,n+'.svg'),s);
fs.writeFileSync(path.join(K,'zeichen.svg'),`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 122 100"><path fill="${HELL}" d="${pfad(AX,0,0,1)}"/></svg>\n`);
const edge=['C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe','C:/Program Files/Google/Chrome/Application/chrome.exe'].find(x=>fs.existsSync(x)),T=fs.mkdtempSync(path.join(os.tmpdir(),'axo-'));
const foto=(s,w,h,ziel)=>{const q=path.join(T,'a.html');fs.writeFileSync(q,`<style>body{margin:0}svg{display:block;width:${w}px;height:${h}px}</style>`+s);fs.rmSync(path.join(K,ziel),{force:true});
 spawnSync(edge,['--headless=new','--disable-gpu','--hide-scrollbars','--force-device-scale-factor=1','--default-background-color=00000000',`--user-data-dir=${T}/p`,`--window-size=${w},${h}`,`--screenshot=${path.join(K,ziel)}`,pathToFileURL(q).href],{timeout:40000});if(!fs.existsSync(path.join(K,ziel)))throw Error('Kein Bild: '+ziel)};
foto(aus.logo,1024,1024,'logo-1024.png');foto(aus.logo,512,512,'logo-512.png');foto(aus.cover,1440,456,'cover-1440x456.png');foto(aus.banner,1920,1080,'banner-1920x1080.png');
foto(fs.readFileSync(path.join(K,'zeichen.svg'),'utf8'),1220,1000,'zeichen-1220.png');
try{fs.rmSync(T,{recursive:true,force:true,maxRetries:5,retryDelay:300})}catch{}

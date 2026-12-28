// node messen.mjs <hwnd> [region.json] : sucht die Magenta-Flaeche (snippet.mjs messen) im Fenster und merkt sich den Bildbereich.
// Das Einzelbild bleibt im Speicher, es wird nichts abgelegt.
import fs from 'node:fs';import {execFileSync} from 'node:child_process';
const ff=process.env.FFMPEG||process.env.LOCALAPPDATA+'/Programs/SYNTRA/ffmpeg.exe';
const [hwnd,ziel='region.json']=process.argv.slice(2);
if(!/^\d+$/.test(hwnd||'')){console.error('Fensternummer fehlt');process.exit(1)}
const b=execFileSync(ff,['-v','error','-f','lavfi','-i',`gfxcapture=hwnd=${hwnd}:capture_cursor=0,hwdownload,format=bgra,format=rgb24`,'-frames:v','1','-f','image2pipe','-c:v','ppm','-'],{maxBuffer:2e8});
const [,w,h]=b.subarray(0,40).toString('latin1').match(/^P6\s+(\d+)\s+(\d+)\s+255\s/).map(Number);
const o=b.length-w*h*3,m=(x,y)=>{const i=o+(y*w+x)*3;return b[i]>225&&b[i+1]<40&&b[i+2]>225};
const zeilen=[],spalten=[];
for(let y=0;y<h;y++){let n=0;for(let x=0;x<w;x+=2)n+=m(x,y);if(n>w*.15)zeilen.push(y)}
for(let x=0;x<w;x++){let n=0;for(let y=0;y<h;y+=2)n+=m(x,y);if(n>h*.15)spalten.push(x)}
if(zeilen.length<50||spalten.length<50){console.error('Keine Messflaeche gefunden. Ist "snippet.mjs messen" gelaufen und Studio nicht minimiert?');process.exit(1)}
const l=spalten[0],r=spalten.at(-1)+1,t=zeilen[0],u=zeilen.at(-1)+1;
const breite=(r-l)&~1,hoehe=(u-t)&~1;
const reg={fenster:[w,h],links:l,oben:t,rechts:w-l-breite,unten:h-t-hoehe,breite,hoehe};
fs.writeFileSync(ziel,JSON.stringify(reg));console.log(JSON.stringify(reg));
if(breite<1280)console.log('Hinweis: Das Bild ist klein. Leisten in Studio schliessen, damit es groesser wird.');

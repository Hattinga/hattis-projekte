// Logo and banner of Axoyard Studios. node logo.mjs writes the SVG files, Edge or Chrome turns them into PNG (see README.md).
import fs from 'node:fs'
const DARK='#0B2F3A',SKIN='#FFB3C6',SHADE='#F78FAB',GILL='#F0476F',HAT='#FFC42E',HATD='#E89A0C'
const f=n=>n.toFixed(1)
// One gill: a curved stalk with fronds on both sides, longest in the middle.
function gill(x0,y0,cx,cy,x1,y1,size){
 let back='',front=''
 const at=t=>[(1-t)**2*x0+2*t*(1-t)*cx+t*t*x1,(1-t)**2*y0+2*t*(1-t)*cy+t*t*y1]
 for(let i=1;i<=6;i++){
  const t=.22+i*.13,[x,y]=at(t),[a,b]=at(t-.02),d=Math.atan2(y-b,x-a)*180/Math.PI,len=size*(1-.09*Math.abs(i-3))
  for(const s of [-1,1]){
   const e=`<ellipse cx="${f(len*.55)}" cy="0" rx="${f(len*.62)}" ry="${f(size*.24)}" transform="translate(${f(x)} ${f(y)}) rotate(${f(d+s*58)})"`
   back+=e+` fill="${DARK}" stroke="${DARK}" stroke-width="18"/>`;front+=e+` fill="${GILL}"/>`
  }
 }
 const p=`<path d="M${x0} ${y0}Q${cx} ${cy} ${x1} ${y1}" fill="none" stroke-linecap="round"`
 return [back+p+` stroke="${DARK}" stroke-width="44"/>`,front+p+` stroke="${SHADE}" stroke-width="24"/>`]
}
const half=[gill(150,268,92,214,62,150,40),gill(136,306,72,292,30,262,40),gill(146,346,88,368,48,392,38)]
const side=k=>half.map(g=>g[k]).join('')
const both=k=>side(k)+`<g transform="matrix(-1 0 0 1 512 0)">${side(k)}</g>`
const HEAD='M256 206C356 206 408 252 408 318C408 392 340 432 256 432C172 432 104 392 104 318C104 252 156 206 256 206Z'
const DOME='M128 236C128 142 184 84 256 84C328 84 384 142 384 236Z'
let teeth='';for(let i=0;i<8;i++)teeth+=`<rect x="-7" y="-31" width="14" height="16" rx="3" transform="rotate(${i*45})"/>`
const eye=x=>`<ellipse cx="${x}" cy="314" rx="21" ry="25" fill="${DARK}"/><circle cx="${x+7}" cy="304" r="8" fill="#fff"/><circle cx="${x-7}" cy="324" r="4" fill="#fff" opacity=".8"/>`
export const mascot=both(0)+both(1)+
`<path d="${HEAD}" fill="${SKIN}" stroke="${DARK}" stroke-width="18"/>
<path d="M113 340C126 396 188 423 256 423C324 423 386 396 399 340C376 384 322 402 256 402C190 402 136 384 113 340Z" fill="${SHADE}" opacity=".75"/>
<path d="${HEAD}" fill="none" stroke="${DARK}" stroke-width="18"/>
<ellipse cx="146" cy="352" rx="22" ry="13" fill="${GILL}" opacity=".45"/><ellipse cx="366" cy="352" rx="22" ry="13" fill="${GILL}" opacity=".45"/>
${eye(168)}${eye(344)}
<path d="M200 346Q256 398 312 346" fill="none" stroke="${DARK}" stroke-width="12" stroke-linecap="round"/>
<path d="${DOME}" fill="${HAT}" stroke="${DARK}" stroke-width="18" stroke-linejoin="round"/>
<path d="M330 112C360 138 375 180 375 228H338C340 180 340 144 330 112Z" fill="${HATD}" opacity=".7"/>
<path d="${DOME}" fill="none" stroke="${DARK}" stroke-width="18" stroke-linejoin="round"/>
<path d="M168 150C178 128 192 116 206 109" fill="none" stroke="#fff" stroke-width="13" stroke-linecap="round" opacity=".85"/>
<g transform="translate(256 168)" fill="${DARK}">${teeth}<circle r="23"/><circle r="10" fill="${HAT}"/></g>
<rect x="94" y="222" width="324" height="36" rx="18" fill="${HAT}" stroke="${DARK}" stroke-width="18"/>
<rect x="103" y="243" width="306" height="10" rx="5" fill="${HATD}" opacity=".7"/>`
// Carpenter's pencil in the corner of the mouth, for the second version of the logo.
const pencil=`<g transform="translate(292 360) rotate(14)"><path d="M0 -13H104L142 0L104 13H0Z" fill="${DARK}" stroke="${DARK}" stroke-width="18" stroke-linejoin="round"/>
<path d="M0 -13H104V13H0Z" fill="#2F7DE1"/><path d="M0 4H104V13H0Z" fill="#1F5CB0"/><path d="M0 -9H100" stroke="#8FC0FF" stroke-width="4"/>
<path d="M104 -13L142 0L104 13Z" fill="#F6D7A7"/><path d="M127 -5.2L142 0L127 5.2Z" fill="${DARK}"/></g>
<path d="M284 366Q300 359 312 346" fill="none" stroke="${DARK}" stroke-width="12" stroke-linecap="round"/>`
const bg=(w,h,x,y)=>{let r='';for(let i=0;i<20;i+=2){const a=i*18*Math.PI/180,b=(i+1)*18*Math.PI/180,l=2600;r+=`<path d="M${x} ${y}L${f(x+l*Math.cos(a))} ${f(y+l*Math.sin(a))}L${f(x+l*Math.cos(b))} ${f(y+l*Math.sin(b))}Z"/>`}
 return `<rect width="${w}" height="${h}" fill="#1FA7A0"/><g fill="#35BDB2">${r}</g>`}
const svg=(w,h,body)=>`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}">${body}</svg>`
const FONT=`font-family="Segoe UI Black,Arial Black,sans-serif" font-weight="900"`
const word=(x,y,s,t,c)=>`<text x="${x}" y="${y}" font-size="${s}" ${FONT} fill="${c}" stroke="${DARK}" stroke-width="${s*.16}" stroke-linejoin="round" paint-order="stroke">${t}</text>`
const out={
 logo:svg(512,512,bg(512,512,256,262)+`<g transform="translate(256 256) scale(.92) translate(-256 -258)">${mascot}</g>`),
 'mascot':svg(512,512,mascot),
 'logo-pencil':svg(512,512,bg(512,512,256,262)+`<g transform="translate(256 256) scale(.92) translate(-256 -258)">${mascot}${pencil}</g>`),
 banner:svg(1920,1080,bg(1920,1080,470,540)+`<g transform="translate(140 206) scale(1.3)">${mascot}</g>`+word(860,560,186,'AXOYARD','#fff')+word(866,712,118,'STUDIOS',HAT)),
}
const dir=new URL('.',import.meta.url)
for(const [n,s] of Object.entries(out))fs.writeFileSync(new URL(n+'.svg',dir),s)

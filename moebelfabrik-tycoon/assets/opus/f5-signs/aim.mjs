// Which way to the two shops at every street-name post. node aim.mjs -> posts.json (Blender metres, yaw of the arrow in degrees)
import fs from 'node:fs';
const P=new URL('../../../',import.meta.url),rd=f=>fs.readFileSync(new URL(f,P),'utf8');
const src=rd('tools/studio/wm02-roads.luau'),g=JSON.parse(src.slice(src.indexOf('[==[')+4,src.lastIndexOf(']==]')));
const N=g.nodes,placed=JSON.parse(rd('assets/opus/street/work/placed.json')).placed.filter(p=>p[0]==='Strassenname');
if(process.argv[2]==='keys'){console.log(Object.keys(g),Object.keys(g.paths));process.exit()}
const net=JSON.parse(rd('assets/wm01/network.json')).roads;
const seg=(p,a,b)=>{const d=[b[0]-a[0],b[1]-a[1]],l=d[0]**2+d[1]**2,t=l?Math.max(0,Math.min(1,((p[0]-a[0])*d[0]+(p[1]-a[1])*d[1])/l)):0;return Math.hypot(p[0]-a[0]-d[0]*t,p[1]-a[1]-d[1]*t)};
const clear=p=>Math.min(...net.flatMap(r=>r.slice(1).map((b,i)=>seg(p,r[i],b))));
const out=[];
for(const [,p] of placed){const row={p:p.map(v=>+v.toFixed(3)),clear:+clear(p).toFixed(2)};
 for(const [k,to] of [['Market','Market'],['Dealer','Dealer']]){const h=g.paths[to];if(!h)continue;
  let s=-1,best=1e9;N.forEach((n,i)=>{const d=Math.hypot(n[0]-p[0],n[1]-p[1]);if(d<best&&h[i]!==undefined){best=d;s=i}});
  let i=s-0,len=0,q=N[i];const nx=()=>{const j=h[i];return j>0?j-1:-1};
  while(len<22){const j=nx();if(j<0)break;len+=Math.hypot(N[j][0]-q[0],N[j][1]-q[1]);i=j;q=N[j]}
  const a=N[s],yaw=Math.atan2(q[1]-a[1],q[0]-a[0]);row[k]=+(yaw*180/Math.PI).toFixed(1);
  row['end'+k]=[1,-1].map(e=>+clear([p[0]+Math.cos(yaw)*1.05*e,p[1]+Math.sin(yaw)*1.05*e]).toFixed(2));
  let tot=0,c=s;while(h[c]>0){const j=h[c]-1;tot+=Math.hypot(N[j][0]-N[c][0],N[j][1]-N[c][1]);c=j}row['far'+k]=Math.round(tot);}
 out.push(row)}
fs.writeFileSync(new URL('posts.json',import.meta.url),'[\n'+out.map(r=>JSON.stringify(r)).join(',\n')+'\n]\n');out.forEach(r=>console.log(JSON.stringify(r)));

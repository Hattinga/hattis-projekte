// node make_install.mjs : ground.json, objects.json, collision.json and geo.json -> install.luau. Checks its own packing.
import fs from 'node:fs';
const J=f=>JSON.parse(fs.readFileSync(new URL(f,import.meta.url)));const G=J('ground.json'),B=J('objects.json'),C=J('collision.json'),geo=J('geo.json');
const r4=v=>+v.toFixed(4),row=o=>[...o.center,...o.size].map(r4);
const list=m=>Object.fromEntries(Object.entries(m.objects).map(([n,o])=>[n,o.center?[row(o.old),row(o)]:[row(o.old)]]));
const AB=Array.from({length:90},(_,i)=>{let b=35+i;if(b>=61)b++;if(b>=92)b++;return String.fromCharCode(b)}); // no = and no backslash
const pack=(v,n)=>{let s='';for(let i=0;i<n;i++){s=AB[v%90]+s;v=Math.floor(v/90)}if(v)throw Error('too big');return s};
const un=(s,i,n)=>{let v=0;for(let k=i;k<i+n;k++){const b=s.charCodeAt(k);v=v*90+(b>92?b-37:b>61?b-36:b-35)}return v};
const sub=(a,b)=>a.map((x,i)=>x-b[i]),len=a=>Math.hypot(...a),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
const halves=t=>{let [a,b,c]=t.map(p=>[p[0]/.28,p[2]/.28,-p[1]/.28]);if(len(sub(a,b))>len(sub(b,c)))[a,c]=[c,a];if(len(sub(a,c))>len(sub(b,c)))[a,b]=[b,a];
 const e=sub(c,b),d=e.map(x=>x/len(e)),k=dot(sub(a,b),d),h=b.map((x,i)=>x+d[i]*k);return (len(sub(a,h))>=.002)*((len(sub(b,h))>=.002)+(len(sub(c,h))>=.002))};
const ground={};
for(const [n,g] of Object.entries(C)){
 const T=g.triangles.map(t=>[t.slice(0,3),t.slice(3,6),t.slice(6)]),min=[0,1,2].map(k=>Math.floor(Math.min(...T.flat().map(p=>p[k])))),ix=new Map();let v='',f='',add=0;
 for(const t of T){const q=t.map(p=>p.map((x,k)=>Math.round((x-min[k])*1000))),id=q.map(p=>{const k=p.join();if(!ix.has(k)){ix.set(k,ix.size);v+=p.map(x=>pack(x,3)).join('')}return ix.get(k)});
  if(new Set(id).size<3)continue;f+=id.map(i=>pack(i,2)).join('');add+=halves(q.map(p=>p.map((x,k)=>x/1000+min[k])))}
 for(let i=0;i<f.length;i+=6)for(let k=0;k<6;k+=2)if(un(f,i+k,2)>=ix.size)throw Error('index');
 const back=un(v,0,3)/1000+min[0];if(Math.abs(back-T[0][0][0])>.0006)throw Error('packing');
 ground[n]={loops:g.loops.map(l=>l.flat().map(r4)),remove:g.remove,gone:geo.gone[n]||0,add,min,corners:ix.size,v,f};
}
const D={count:Object.keys(G.objects).length+Object.keys(B.objects).length,meshes:{F8_Ground:list(G),F8_Objects:list(B)},ground,trunks:B.trunks,hulls:B.hulls.map(h=>h.slice(0,7)),walls:B.walls,yards:geo.yards,sites:geo.sites};
const s=JSON.stringify(D);if(s.includes(']==]'))throw Error('bracket');
const out=fs.readFileSync(new URL('install.template.luau',import.meta.url),'utf8').replace('@DATA@',()=>s);fs.writeFileSync(new URL('install.luau',import.meta.url),out);console.log('install.luau',out.length,'characters',Object.fromEntries(Object.entries(ground).map(([n,g])=>[n,[g.remove,g.gone,g.add,g.corners]])));

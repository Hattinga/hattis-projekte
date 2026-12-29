// Keeps one connection to Roblox Studio open, studio.mjs starts it by itself. Only this computer can reach it, and the extra
// header keeps web pages out: a browser may not send it to another address.
import {spawn} from 'node:child_process';import http from 'node:http';import path from 'node:path';
const PORT=Number(process.argv[2]||47815),IDLE=30*60e3;
const p=spawn('cmd.exe',['/c','.\\mcp.bat'],{cwd:path.join(process.env.LOCALAPPDATA,'Roblox'),stdio:['pipe','pipe','ignore'],windowsHide:true});
let buf='',id=0,used=Date.now();const wait=new Map();
p.stdout.setEncoding('utf8');p.stdout.on('data',d=>{buf+=d;let i;while((i=buf.indexOf('\n'))>=0){const l=buf.slice(0,i).trim();buf=buf.slice(i+1);if(!l)continue;try{const m=JSON.parse(l);wait.get(m.id)?.(m);wait.delete(m.id)}catch{}}});
p.on('exit',()=>process.exit(1));p.on('error',()=>process.exit(1));
const send=o=>p.stdin.write(JSON.stringify({jsonrpc:'2.0',...o})+'\n');
const ask=(method,params)=>new Promise(r=>{const n=++id;wait.set(n,r);send({id:n,method,params})});
await ask('initialize',{protocolVersion:'2024-11-05',capabilities:{},clientInfo:{name:'studio-bridge',version:'1'}});send({method:'notifications/initialized'});
const s=http.createServer((q,a)=>{if(q.method!=='POST'||q.headers['x-studio-bridge']!=='1'){a.statusCode=403;return a.end()}
 used=Date.now();let b='';q.setEncoding('utf8');q.on('data',d=>b+=d);q.on('end',async()=>{try{const {method,params}=JSON.parse(b);a.end(JSON.stringify(await ask(method,params)))}catch(e){a.statusCode=400;a.end(String(e))}})});
s.on('error',()=>{p.kill();process.exit(1)});s.listen(PORT,'127.0.0.1');
setInterval(()=>{if(Date.now()-used>IDLE){p.stdin.end();p.kill();process.exit()}},60e3);

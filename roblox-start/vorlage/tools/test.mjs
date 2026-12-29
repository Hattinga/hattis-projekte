// node tools/test.mjs : everything that can be checked without Studio. Compiles all scripts, runs tools/tests/*.luau, checks text keys.
import fs from 'node:fs';import path from 'node:path';import {spawnSync} from 'node:child_process';import {fileURLToPath} from 'node:url';
const R=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..'),exe=process.platform==='win32'?'.exe':'';
const find=n=>[process.env.LUAU_DIR&&path.join(process.env.LUAU_DIR,n+exe),path.join(R,'.local/luau',n+exe)].find(f=>f&&fs.existsSync(f))||n;
const files=d=>fs.readdirSync(d,{withFileTypes:true}).flatMap(e=>e.isDirectory()?files(path.join(d,e.name)):[path.join(d,e.name)]).filter(f=>f.endsWith('.luau'));
if(spawnSync(find('luau'),['--help']).error){console.log('luau fehlt. Von https://github.com/luau-lang/luau/releases laden und nach .local/luau entpacken oder in den PATH legen.');process.exit(1)}
let bad=0;const src=files(path.join(R,'src')),tests=files(path.join(R,'tools/tests'));
for(const f of [...src,...tests]){const r=spawnSync(find('luau-compile'),['--null',f],{encoding:'utf8'});if(r.status){bad++;console.log((r.stdout+r.stderr).trim())}}
console.log('compile:',src.length+tests.length,'files');
for(const f of tests){const r=spawnSync(find('luau'),[path.basename(f)],{cwd:path.dirname(f),encoding:'utf8'});console.log((r.stdout+r.stderr).trim());if(r.status)bad++}
const rows=new Set([...fs.readFileSync(path.join(R,'src/shared/Text.luau'),'utf8').matchAll(/^ (\w+)=\{"/gm)].map(m=>m[1]));
for(const f of src){const s=fs.readFileSync(f,'utf8');for(const m of s.matchAll(/(?:\bt\(|Text\.get\([^\n]*?,)\s*"(\w+)"\)/g))if(!rows.has(m[1])){bad++;console.log(path.relative(R,f)+': text key missing: '+m[1])}}
console.log(bad?bad+' PROBLEMS':'ALL GOOD');process.exit(bad?1:0);

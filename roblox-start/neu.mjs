// node neu.mjs <Zielordner> "<Name des Spiels>" : legt ein neues Spiel aus der Vorlage an. Braucht kein Git und kein Internet.
import fs from 'node:fs';import path from 'node:path';import {fileURLToPath} from 'node:url';
const [,,ziel,name]=process.argv;
if(!ziel||!name){console.log('node neu.mjs <Zielordner> "<Name des Spiels>"');process.exit(1)}
const Z=path.resolve(ziel),V=path.join(path.dirname(fileURLToPath(import.meta.url)),'vorlage');
if(fs.existsSync(Z)&&fs.readdirSync(Z).length){console.error('Der Ordner ist nicht leer: '+Z);process.exit(1)}
if(/["\\\n]/.test(name)){console.error('Der Name darf keine Anführungszeichen oder Rückstriche enthalten.');process.exit(1)}
const kurz=name.normalize('NFD').replace(/[^A-Za-z0-9]+/g,'')||'Spiel';
fs.cpSync(V,Z,{recursive:true});
const alle=d=>fs.readdirSync(d,{withFileTypes:true}).flatMap(e=>e.isDirectory()?alle(path.join(d,e.name)):[path.join(d,e.name)]);
for(const f of alle(Z)){const s=fs.readFileSync(f,'utf8'),n=s.replaceAll('__NAME__',name).replaceAll('__START__',path.dirname(V).replaceAll('\\','/')).replaceAll('__SPEICHER__',kurz+'_v1').replaceAll('__DATUM__',new Date().toLocaleDateString('de-AT',{day:'2-digit',month:'2-digit',year:'numeric'}));if(n!==s)fs.writeFileSync(f,n)}
// Own file name, so two new games are never mixed up in Studio.
fs.renameSync(path.join(Z,'leer.rbxlx'),path.join(Z,kurz+'.rbxlx'));
console.log(`Angelegt: ${Z}\nWeiter: KONZEPT.md ausfüllen, dann "node tools/test.mjs".`);

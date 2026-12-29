// The one tool for Roblox Studio. Every command first checks that the open place is the one from spiel.json.
const HELP=`node tools/studio.mjs <command>
  open                      start Studio with the local place (only while placeId is 0)
  status                    open places and whether scripts match
  check                     compare repo and place, changes nothing (exit code 1 if different)
  push [--force]            repo -> place, creates missing scripts. Stops if somebody edited a script in Studio
  pull                      place -> repo, for scripts that were edited in Studio
  play [device|desktop]     quiet play test, without a name on the device from spiel.json
  stop                      end the play test
  run <Edit|Server|Client> <file.luau | "code">
  shot <file.png> [--fenster]  picture of the game. With --fenster the whole window: only there you see AlwaysOnTop
                            signs, the Roblox bar and the notch
  click <Hud.Panel.Close>   real mouse click on a button below PlayerGui, checks that it was hit
  texts                     look for texts that are too long, in all languages, while the game runs
  tools [name]              all tools of the Studio connection, or the parameters of one
  log                       output window
  clean                     remove test attributes, back to normal graphics (also done by save)
  save                      clean, check, then save the place. Never publishes
  tool <name> [json]        any other tool of the Studio connection`;
import fs from 'node:fs';import path from 'node:path';import {spawn,spawnSync} from 'node:child_process';import {fileURLToPath} from 'node:url';
const HERE=path.dirname(fileURLToPath(import.meta.url)),R=path.resolve(HERE,'..'),PORT=47815;
const game=JSON.parse(fs.readFileSync(path.join(R,'spiel.json'),'utf8'));
const stop=m=>{console.error('STOP: '+m);process.exit(1)};
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function ask(method,params){const r=await fetch(`http://127.0.0.1:${PORT}`,{method:'POST',headers:{'x-studio-bridge':'1'},body:JSON.stringify({method,params}),signal:AbortSignal.timeout(280000)});return r.json()}
async function connect(){try{await ask('ping',{});return}catch{}
 spawn(process.execPath,[path.join(HERE,'bruecke.mjs'),String(PORT)],{detached:true,stdio:'ignore',windowsHide:true}).unref();
 for(let i=0;i<40;i++){await sleep(500);try{await ask('ping',{});await sleep(1500);return}catch{}}
 stop('keine Verbindung. In Studio: Assistant, Einstellungen, MCP-Server einschalten.')}
async function call(name,args={}){const r=await ask('tools/call',{name,arguments:args});if(r.error)stop(name+': '+JSON.stringify(r.error));
 const text=(r.result.content||[]).filter(c=>c.type==='text').map(c=>c.text).join('\n');if(r.result.isError)stop(name+': '+text);
 return {text,images:(r.result.content||[]).filter(c=>c.data)}}
// Finds the Studio window with our place. Number and name are asked inside Studio, never taken from the window title.
// Places that were never saved all have number 0, so the name written by push decides, or the place must have no scripts yet.
let title='';
async function studio(){let list=[];for(let i=0;i<8;i++){list=JSON.parse((await call('list_roblox_studios')).text).studios;if(list.length)break;await sleep(1000)}
 if(!list.length)stop('Studio ist nicht offen.');
 const seen=[],hits=[];for(const s of list){const id=s.id??s.studio_id;let m;try{m=(await call('execute_luau',{studio_id:id,datamodel_type:'Edit',code:'local s=game:GetService("ServerScriptService") return "P"..string.format("%.0f",game.PlaceId).."|"..#s:GetDescendants().."|"..tostring(s:GetAttribute("Spiel") or "").."|"'})).text.match(/P(\d+)\|(\d+)\|(.*?)\|/)}catch{}
  if(!m){seen.push('nicht lesbar');continue}
  seen.push(m[1]+(m[3]?" ("+m[3]+")":""));if(Number(m[1])===game.placeId&&(game.placeId!==0||(m[3]?m[3]===game.name:m[2]==='0'))){hits.push(id);title=s.name}}
 if(hits.length===1)return hits[0];
 if(hits.length)stop(`${hits.length} offene Places passen zu diesem Spiel. Die übrigen Fenster schließen. Nichts geändert.`)
 stop(`Der offene Place ist ${seen.join(', ')}, in spiel.json steht ${game.placeId} (${game.name}). Nichts geändert.${game.placeId?'':' Solange placeId 0 ist, muss auch "name" in spiel.json zum Namen in der Klammer passen.'}`)}
const luau=(id,mode,code)=>call('execute_luau',{studio_id:id,datamodel_type:mode,code}).then(r=>r.text);
const quote=s=>{let e='==';while(s.includes(']'+e+']')||s.endsWith(']'+e))e+='=';return `[${e}[\n${s}]${e}]`};

// Folder in the repo -> place in the game. The ending decides the kind of script.
const ROOTS={server:'ServerScriptService.Game',shared:'ReplicatedStorage.Shared',first:'ReplicatedFirst.First',client:'StarterPlayer.StarterPlayerScripts.Client'};
const norm=s=>s.replace(/^\ufeff/,'').replace(/\r/g,'').replace(/\s+$/,'');
const hash=s=>{let h=0;const b=Buffer.from(norm(s));for(const c of b)h=(h*31+c)%4294967296;return b.length+':'+h};
function local(){const out={};for(const [dir,root] of Object.entries(ROOTS)){const base=path.join(R,'src',dir);if(!fs.existsSync(base))continue;
  const walk=(d,p)=>{for(const e of fs.readdirSync(d,{withFileTypes:true})){const f=path.join(d,e.name);if(e.isDirectory())walk(f,[...p,e.name]);else if(e.name.endsWith('.luau')){
   const kind=e.name.endsWith('.server.luau')?'Script':e.name.endsWith('.client.luau')?'LocalScript':'ModuleScript';
   const src=fs.readFileSync(f,'utf8');out[[root,...p,e.name.replace(/(\.server|\.client)?\.luau$/,'')].join('.')]={file:f,kind,src,hash:hash(src)}}}};walk(base,[])}return out}
const LOOK=`local out={}
for _,root in {${Object.values(ROOTS).map(r=>'"'+r+'"').join(',')}} do
 local o=game for n in string.gmatch(root,"[^%.]+") do o=o and o:FindFirstChild(n) end
 if o then for _,s in o:GetDescendants() do if s:IsA("LuaSourceContainer") then
  local t=string.gsub(string.gsub(s.Source,"\\r",""),"%s+$","") local h=0
  for i=1,#t do h=(h*31+string.byte(t,i))%4294967296 end
  table.insert(out,"S "..#t..":"..string.format("%.0f",h).." "..(s:GetAttribute("RepoHash") or "-").." "..s.ClassName.." "..s:GetFullName())
 end end end
end
return table.concat(out,"\\n")`;
async function remote(id){const out={};for(const l of (await luau(id,'Edit',LOOK)).split('\n')){const m=l.match(/S (\d+:\d+) (\S+) (\w+) (.+?)"?\s*$/);if(m)out[m[4]]={hash:m[1],synced:m[2],kind:m[3]}}return out}
function compare(a,b){const r={missing:[],different:[],edited:[],extra:[]};
 for(const [n,f] of Object.entries(a)){const o=b[n];if(!o||o.kind!==f.kind)r.missing.push(n);else if(o.hash!==f.hash)(o.synced===o.hash?r.different:r.edited).push(n)}
 r.extra=Object.keys(b).filter(n=>!a[n]);r.same=Object.keys(a).length-r.missing.length-r.different.length-r.edited.length;return r}
function report(r){console.log(`gleich ${r.same}, fehlen ${r.missing.length}, verschieden ${r.different.length}, in Studio geändert ${r.edited.length}, nur im Place ${r.extra.length}`);
 for(const k of ['missing','different','edited','extra'])for(const n of r[k])console.log('  '+k+' '+n);return !(r.missing.length+r.different.length+r.edited.length+r.extra.length)}
async function idle(id){const m=(await call('get_studio_state',{studio_id:id})).text;if(/"?(is_?playing|is_?running)"?\s*:\s*true/i.test(m)||/datamodel[^\]]*Server/i.test(m))stop('Der Spieltest läuft noch. Erst "stop".')}
async function clean(id){return luau(id,'Edit',`pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end)
pcall(function() settings().Rendering.QualityLevel=Enum.QualityLevel.Automatic end)
for name in workspace:GetAttributes() do if string.sub(name,1,4)=="Test" then workspace:SetAttribute(name,nil) end end
local gone={} for _,o in game:GetDescendants() do if string.sub(o.Name,1,5)=="TEMP_" then table.insert(gone,o:GetFullName()) o:Destroy() end end
return "clean, removed: "..(if #gone>0 then table.concat(gone,", ") else "nothing")`)}

const [,,cmd,a,b]=process.argv;
if(!cmd||!HELP.includes('\n  '+cmd)){console.log(HELP);process.exit(cmd?1:0)}
if(cmd==='open'){if(game.placeId)stop('Dieses Spiel liegt bei Roblox. In Studio über "Meine Spiele" öffnen.');
 const file=fs.readdirSync(R).find(f=>f.endsWith('.rbxlx')),versions=path.join(process.env.LOCALAPPDATA,'Roblox','Versions');
 const exe=fs.readdirSync(versions).map(v=>path.join(versions,v,'RobloxStudioBeta.exe')).filter(f=>fs.existsSync(f)).sort((x,y)=>fs.statSync(y).mtimeMs-fs.statSync(x).mtimeMs)[0];
 if(!file||!exe)stop(file?'Roblox Studio ist nicht installiert.':'keine .rbxlx-Datei im Ordner.');
 spawn(exe,[path.join(R,file)],{detached:true,stdio:'ignore'}).unref();console.log('Studio startet mit '+file+', das dauert etwa 30 Sekunden.');process.exit()}
await connect();
if(cmd==='tools'){const all=(await ask('tools/list',{})).result.tools;console.log(a?JSON.stringify(all.find(t=>t.name===a),null,1):all.map(t=>t.name+': '+(t.description||'').split('\n')[0].slice(0,110)).join('\n'));process.exit()}
const id=await studio();
if(cmd==='status'){console.log(`${game.name}, Place ${game.placeId}`);console.log((await call('get_studio_state',{studio_id:id})).text);report(compare(local(),await remote(id)))}
else if(cmd==='check')process.exitCode=report(compare(local(),await remote(id)))?0:1;
else if(cmd==='push'){await idle(id);const files=local(),r=compare(files,await remote(id));
 if(r.edited.length&&a!=='--force')stop('In Studio geändert: '+r.edited.join(', ')+'. Erst "pull", oder "push --force", wenn die Änderung weg darf.');
 // First the name, so a push that breaks off can be repeated.
 await luau(id,'Edit',`game:GetService("ServerScriptService"):SetAttribute("Spiel",${JSON.stringify(game.name)}) return "ok"`);
 for(const n of [...r.missing,...r.different,...r.edited]){const f=files[n],parts=n.split('.');
  await luau(id,'Edit',`local parts=${'{'+parts.map(p=>JSON.stringify(p)).join(',')+'}'}
local o=game:GetService(parts[1])
for i=2,#parts-1 do local c=o:FindFirstChild(parts[i]) if not c then c=Instance.new("Folder") c.Name=parts[i] c.Parent=o end o=c end
local s=o:FindFirstChild(parts[#parts])
if s and s.ClassName~="${f.kind}" then s:Destroy() s=nil end
if not s then s=Instance.new("${f.kind}") s.Name=parts[#parts] end
s.Source=${quote(f.src.replace(/^\ufeff/,'').replace(/\r/g,''))}
s:SetAttribute("RepoHash","${f.hash}")
s.Parent=o
return "ok"`);console.log('  push '+n)}
 const after=compare(files,await remote(id));process.exitCode=report(after)?0:1;
 if(after.extra.length)console.log('Nur im Place: von Hand prüfen und löschen, das Werkzeug löscht nichts.')}
else if(cmd==='pull'){const files=local(),r=compare(files,await remote(id));
 for(const n of r.edited){const parts=n.split('.');const text=await luau(id,'Edit',`local o=game:GetService("${parts[0]}") for _,n in {${parts.slice(1).map(p=>JSON.stringify(p)).join(',')}} do o=o[n] end
local t=string.gsub(o.Source,"\\r","") local out={} for i=1,#t do out[i]=string.format("%02x",string.byte(t,i)) end return "HEX"..table.concat(out).."END"`);
  const m=text.match(/HEX([0-9a-f]*)END/);if(!m)stop('nicht lesbar: '+n);const src=Buffer.from(m[1],'hex').toString('utf8');
  fs.writeFileSync(files[n].file,norm(src)+'\n');await luau(id,'Edit',`local o=game:GetService("${parts[0]}") for _,n in {${parts.slice(1).map(p=>JSON.stringify(p)).join(',')}} do o=o[n] end o:SetAttribute("RepoHash","${hash(src)}") return "ok"`);console.log('  pull '+n)}
 for(const n of r.extra)console.log('  nur im Place, von Hand übernehmen: '+n)}
else if(cmd==='play'){await idle(id);const d=a||game.device;
 if(!report(compare(local(),await remote(id))))stop('Repo und Place sind verschieden, der Test würde alten Code prüfen. Erst "push".');
 console.log(await luau(id,'Edit',d==='desktop'?`pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return "desktop"`:
 `local s=game:GetService("StudioDeviceSimulatorService") s:SetDeviceAsync("${d}") pcall(function() s:SetOrientationAsync(Enum.ScreenOrientation.LandscapeRight) end) return "${d}"`));
 console.log((await call('start_stop_play',{studio_id:id,is_start:true})).text);
 console.log(await luau(id,'Client',`local g=Instance.new("SoundGroup") g.Name="TestMute" g.Volume=0 g.Parent=game.SoundService
for _,o in game:GetDescendants() do if o:IsA("Sound") then o.SoundGroup=g end end
game.DescendantAdded:Connect(function(o) if o:IsA("Sound") then o.SoundGroup=g end end) return "muted"`))}
else if(cmd==='stop')console.log((await call('start_stop_play',{studio_id:id,is_start:false})).text);
else if(cmd==='run'){if(!/^(Edit|Server|Client)$/.test(a||'')||!b)stop('run <Edit|Server|Client> <datei.luau | "code">');console.log(await luau(id,a,b.endsWith('.luau')?fs.readFileSync(b,'utf8'):b))}
else if(cmd==='shot'&&b==='--fenster'){const f=path.resolve(a);fs.mkdirSync(path.dirname(f),{recursive:true});
 const r=spawnSync('powershell.exe',['-NoProfile','-ExecutionPolicy','Bypass','-File',path.join(HERE,'fenster.ps1'),title,f],{encoding:'utf8'});console.log((r.stdout+r.stderr).trim());process.exitCode=r.status}
else if(cmd==='click'){if(!a)stop('click <Pfad unter PlayerGui>');
 // The simulator adds the notch to click positions, AbsolutePosition does not have it. A gui without insets shows how wide it is.
 const at=await luau(id,'Client',`local o=game.Players.LocalPlayer.PlayerGui
for _,n in {${a.split('.').map(n=>JSON.stringify(n)).join(',')}} do o=o:FindFirstChild(n) if not o then return "missing "..n end end
local g=Instance.new("ScreenGui") g.ScreenInsets=Enum.ScreenInsets.None g.Parent=game.Players.LocalPlayer.PlayerGui task.wait(.1)
local left=-g.AbsolutePosition.X g:Destroy()
o:SetAttribute("TestHit",nil)
o.Activated:Once(function() o:SetAttribute("TestHit",true) end)
local c=o.AbsolutePosition+o.AbsoluteSize/2
return "XY "..math.round(c.X+left).." "..math.round(c.Y).." notch "..left`);
 const m=at.match(/XY (-?\d+) (-?\d+)/);if(!m)stop(at);const x=+m[1],y=+m[2];
 await call('user_mouse_input',{studio_id:id,datamodel_type:'Client',actions:[{action:'moveTo',x,y},{action:'mouseButtonClick',mouse_button:'left',x,y}]});
 const hit=await luau(id,'Client',`task.wait(.3) local o=game.Players.LocalPlayer.PlayerGui for _,n in {${a.split('.').map(n=>JSON.stringify(n)).join(',')}} do o=o and o:FindFirstChild(n) end return "HIT "..tostring(o and o:GetAttribute("TestHit"))`);
 if(!/HIT true/.test(hit))stop('daneben geklickt oder verdeckt: '+a+', '+at);console.log('getroffen: '+a)}
else if(cmd==='texts'){const r=await luau(id,'Client',`local p=game.Players.LocalPlayer
local Text=require(game.ReplicatedStorage.Shared.Text) local size=game:GetService("TextService")
local before,out,n=p:GetAttribute("Language"),{},0
for _,code in Text.codes do
 p:SetAttribute("Language",code) task.wait(.15)
 for _,root in {p.PlayerGui,workspace} do for _,o in root:GetDescendants() do
  if (o:IsA("TextLabel") or o:IsA("TextButton")) and o.Text~="" and o.AbsoluteSize.X>0 then
   n+=1
   local scale,up=1,o while up and up~=game do for _,c in up:GetChildren() do if c:IsA("UIScale") then scale*=c.Scale end end up=up.Parent end
   local box=o.AbsoluteSize/scale
   -- Scaled text always "fits", so ask whether it would still fit in size 12.
   local need=size:GetTextSize(o.ContentText,if o.TextScaled then 12 else o.TextSize,o.Font,Vector2.new(if o.TextWrapped or o.TextScaled then box.X else 1e5,1e5))
   if need.X>box.X+1 or need.Y>box.Y+1 then table.insert(out,code.." "..o:GetFullName()..": "..o.ContentText) end
  end
 end end
end
p:SetAttribute("Language",before)
return "TEXTS "..n.." checked, "..#out.." too long\\n"..table.concat(out,"\\n")`);console.log(r);process.exitCode=/ 0 too long/.test(r)?0:1}
else if(cmd==='shot'){const state=(await call('get_studio_state',{studio_id:id})).text;const r=await call('screen_capture',{studio_id:id,capture_id:'ScreenCapture_1',datamodel_type:/Client/.test(state)?'Client':'Edit'});
 if(!r.images.length)stop('kein Bild. Ist das Studio-Fenster minimiert? '+r.text);const f=path.resolve(a||'shot.png');fs.mkdirSync(path.dirname(f),{recursive:true});fs.writeFileSync(f,Buffer.from(r.images[0].data,'base64'));console.log(f)}
else if(cmd==='log')console.log((await call('get_console_output',{studio_id:id})).text);
else if(cmd==='clean'){await idle(id);console.log(await clean(id))}
else if(cmd==='save'){await idle(id);console.log(await clean(id));if(!report(compare(local(),await remote(id))))stop('Nicht gespeichert, Repo und Place sind verschieden.');console.log((await call('save_place',{studio_id:id})).text)}
else if(cmd==='tool')console.log((await call(a,{studio_id:id,...JSON.parse(b||'{}')})).text);

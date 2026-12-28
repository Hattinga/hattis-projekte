const fs=require('fs'),R='C:/Projekte/hattis-projekte/moebelfabrik-tycoon/';
const J=f=>JSON.parse(fs.readFileSync(f,'utf8'));const L=s=>'[==['+s+']==]';
const install=fs.readFileSync(R+'tools/studio/op01-install.luau','utf8');
const wrap=(name,info,pre,post)=>`local Http=game:GetService('HttpService')\nlocal model=assert(game.ServerStorage:FindFirstChild('${name}'),'not inserted')\nlocal info=Http:JSONDecode(${L(info)})\n${pre}\nlocal res=(function()\n${install}\nend)()\nif res:sub(1,2)~='OK' then return res end\n${post}`;
const boxes=(m)=>JSON.stringify((m.collision||[]).map(r=>[r.name||'Hull',...r.center,...r.size,r.yaw||0]));
const hull=(json,frame,parent,q)=>`for _,b in Http:JSONDecode(${L(json)}) do local p=Instance.new('Part') p.Name=b[1] p.Anchored=true p.Transparency=1 p.CastShadow=false p.CanTouch=false p.CanQuery=${q} p.Size=Vector3.new(b[5],b[7],b[6])/.28 p.CFrame=${frame}*CFrame.new(b[2]/.28,b[4]/.28,-b[3]/.28)*CFrame.Angles(0,math.rad(b[8]),0) p.Parent=${parent} n+=1 end`;
const W="local W=workspace.WerkstueckWM02 local frame=CFrame.new(4600,0,0) local n=0";
const life=J(R+'assets/opus/f1-life/manifest-F1_Life.json'),plot=J(R+'assets/opus/f1-life/manifest-F1_LifePlot.json'),hor=J(R+'assets/opus/f1-horizon/manifest.json');
const S='inst/';const I=f=>fs.readFileSync(f,'utf8').trim();
fs.writeFileSync(S+'life.luau',wrap('F1_Life',I('i_life.json'),W,`model.Name='F1Life' model.Parent=W local h=Instance.new('Folder') h.Name='Hulls' h.Parent=model ${hull(boxes(life),'frame','h','true')} return res..' hulls '..n`));
fs.writeFileSync(S+'near.luau',wrap('F1_HorizonNear',I('i_near.json'),W,`for _,o in model:GetDescendants() do if o:IsA('BasePart') then o.CastShadow=false end end model.Name='F1Near' model.Parent=W local h=Instance.new('Folder') h.Name='Hulls' h.Parent=model ${hull(boxes(hor),'frame','h','false')} return res..' hulls '..n`));
fs.writeFileSync(S+'far.luau',wrap('F1_HorizonFar',I('i_far.json'),W,`for _,o in model:GetDescendants() do if o:IsA('BasePart') then o.CastShadow=false end end model.Name='F1Far' if model:IsA('Model') then model.ModelStreamingMode=Enum.ModelStreamingMode.Persistent end model.Parent=W return res..' '..model.ClassName..' '..tostring(model:IsA('Model') and model.ModelStreamingMode)`));
fs.writeFileSync(S+'plot.luau',`local Http=game:GetService('HttpService') local W=workspace.WerkstueckWM02 local out={} local n=0
local src=assert(game.ServerStorage:FindFirstChild('F1_LifePlot'),'not inserted') local info=Http:JSONDecode(${L(I('i_plot.json'))})
for _,name in {'West','Heide','Hang','Au','Muehle','Sued'} do local plot=W[name] local model=src:Clone() local frame=plot:GetPivot()
local res=(function()\n${install}\nend)() assert(res:sub(1,2)=='OK',res)
for _,k in {'Ground_BBA887','Ground_CDBF9F','Ground_A58E6B','Grass_8BAC56'} do local o=plot.OPBase:FindFirstChild(k) if o then o:Destroy() else table.insert(out,name..' lacks '..k) end end
for _,o in model:GetDescendants() do if o:IsA('MeshPart') then o.Parent=if o.Name:find('^LifeSite') then plot.OPSite else plot.OPBase end end
${hull(boxes(plot),'frame','plot.OPSite','true')} table.insert(out,name..' '..res) end src:Destroy() return table.concat(out,'\\n')..' hulls '..n`);
fs.writeFileSync(S+'remove.luau',fs.readFileSync(R+'assets/opus/f1-horizon/remove.luau','utf8').replace('local APPLY=false','local APPLY=true'));
// fixes: swap mesh, keep rotation and looks
const rows=fs.readFileSync(R+'assets/opus/f1-fixes/instances.tsv','utf8').trim().split(/\r?\n/).slice(1).map(l=>l.split('\t'));
const v=s=>s.split(',').map(Number);
fs.writeFileSync(S+'fixes.luau',`local Http=game:GetService('HttpService') local rows=Http:JSONDecode(${L(JSON.stringify(rows.filter(r=>r[0]=='replace'&&!/OPBase/.test(r[1])).map(r=>[r[1].replace('Workspace.WerkstueckWM02.',''),v(r[2]),v(r[3]),r[5].replace('.glb','')])))})
local W=workspace.WerkstueckWM02 local n,o={},{} local miss=0
for _,f in {'F1_FixesDealer','F1_FixesMarket','F1_FixesWorld'} do n[f]={} for _,x in game.ServerStorage[f]:GetDescendants() do if x:IsA('MeshPart') then n[f][x.Name]=x end end end
for _,r in rows do local old=W for _,k in r[1]:split('.') do old=old and old:FindFirstChild(k) end local new=n[r[4]][r[1]:match('[^.]+$')]
 if not old or not new then miss+=1 table.insert(o,r[1]..' '..tostring(old)..' '..tostring(new)) continue end
 local rot=old.CFrame.Rotation old:ApplyMesh(new) old.Size=Vector3.new(unpack(r[3])):Max(Vector3.one*.001) old.CFrame=CFrame.new(unpack(r[2]))*rot end
for _,f in {'F1_FixesDealer','F1_FixesMarket','F1_FixesWorld'} do game.ServerStorage[f]:Destroy() end
local H=W.OPStreet.Hulls local rem,ins=0,0
for _,r in Http:JSONDecode(${L(JSON.stringify(rows.filter(r=>r[0]=='remove').map(r=>[v(r[2]),v(r[3])])))}) do for _,x in H:GetChildren() do if x.Name=='Kuebel' and (x.Position-Vector3.new(unpack(r[1]))).Magnitude<.1 then x.Name='KuebelAlt' rem+=1 break end end end
local alt={} for _,x in H:GetChildren() do if x.Name=='KuebelAlt' then table.insert(alt,x) end end
for i,r in Http:JSONDecode(${L(JSON.stringify(rows.filter(r=>r[0]=='insert').map(r=>[v(r[2]),v(r[3]),+r[4]])))}) do local x=alt[i] x.Name='Kuebel' x.Size=Vector3.new(unpack(r[2])) x.CFrame=CFrame.new(unpack(r[1]))*CFrame.Angles(0,math.rad(r[3]),0) ins+=1 end
for i=ins+1,#alt do alt[i]:Destroy() end
return 'meshes '..#rows..' missing '..miss..' planters matched '..rem..' placed '..ins..'\\n'..table.concat(o,'\\n')`);
for(const f of fs.readdirSync(S))console.log(f,fs.statSync(S+f).size);

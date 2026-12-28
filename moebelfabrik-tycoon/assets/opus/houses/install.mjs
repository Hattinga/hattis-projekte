// node install.mjs <json> <id of each file in it> [go]: prints the Luau that swaps the repaired meshes in. Without "go" it only checks.
import fs from 'node:fs';
const [json,...ids]=process.argv.slice(2),go=ids.at(-1)==='go'&&ids.pop();const {files,objects:o}=JSON.parse(fs.readFileSync(new URL(json,import.meta.url))),names=Object.keys(files);if(ids.length!==names.length)throw 'one id per file: '+names;
const rows=Object.fromEntries(Object.entries(o).map(([k,v])=>[k,{f:names.indexOf(v.file)+1,path:v.path,p:v.position,s:v.size,op:v.oldPosition,os:v.oldSize,c:v.center,m:v.sizeMetres}]));
console.log(`local D=game:GetService("HttpService"):JSONDecode([==[${JSON.stringify(rows)}]==]) local IDS={${ids}} local GO=${!!go}`+String.raw`
assert(game.PlaceId==79033653140107 and not game:GetService("RunService"):IsRunning())
local function v(a) return Vector3.new(a[1],a[2],a[3]) end
local function up(a) return Vector3.new(a[1],a[3],-a[2]) end
local bad,old,new,turn,out={},{},{},{},{}
for n,r in D do
 local o=game for w in r.path:gmatch("[^%.]+") do o=o and o:FindFirstChild(w) end
 if not o then table.insert(bad,"missing "..n) continue end
 old[n]=o
 if (o.Position-v(r.op)).Magnitude>.05 or (o.Size-v(r.os)).Magnitude>.05 then table.insert(bad,"moved or resized "..n.." "..tostring(o.Position).." "..tostring(o.Size)) end
 if o.CFrame.UpVector.Y<.9999 then table.insert(bad,"tilted "..n) end
end
-- The importer may turn everything by 180 degrees. Only one of both turns puts all meshes at their place.
for f,id in IDS do
 local model=game:GetService("InsertService"):LoadAsset(id)
 local mine,first={},nil
 for _,o in model:GetDescendants() do
  if o:IsA("LuaSourceContainer") then table.insert(bad,"script in asset") end
  if o:IsA("MeshPart") then o.Name=o.Name:gsub("^m_","") if not D[o.Name] or D[o.Name].f~=f or mine[o.Name] then table.insert(bad,"unexpected "..o.Name) else mine[o.Name]=o first=first or o end end
 end
 for n,r in D do if r.f==f and not mine[n] then table.insert(bad,"asset lacks "..n) end end
 local fits=0
 for _,yaw in {CFrame.Angles(0,math.pi,0),CFrame.identity} do
  local worst,try=0,{}
  for n,o in mine do if not D[n] then continue end
   local rel=first.CFrame:ToObjectSpace(o.CFrame)
   worst=math.max(worst,(up(D[first.Name].c)+yaw:VectorToWorldSpace(rel.Position)-up(D[n].c)).Magnitude/5,(o.Size-Vector3.new(D[n].m[1],D[n].m[3],D[n].m[2])).Magnitude)
   try[n]=(yaw*rel.Rotation).Rotation
  end
  table.insert(out,("asset %d worst %.5f"):format(f,worst))
  if worst<.003 then fits+=1 for n,o in mine do new[n]=o turn[n]=try[n] end end
 end
 if fits~=1 then table.insert(bad,"layout of asset "..f.." does not fit") end
end
if #bad>0 or not GO then return (if #bad>0 then "NOTHING CHANGED\n" else "CHECK OK\n")..table.concat(bad,"\n").."\n"..table.concat(out,"\n") end
local History=game:GetService("ChangeHistoryService") History:SetWaypoint("Before F9 houses")
local undo,n={},0
local ok,why=pcall(function()
 for name,o in old do
  local r,back=D[name],o:Clone()
  local color,mat,shadow,collide=o.Color,o.Material,o.CastShadow,o.CanCollide
  table.insert(undo,function() o:ApplyMesh(back) o.Size=back.Size o.CFrame=back.CFrame end)
  new[name].CollisionFidelity=o.CollisionFidelity new[name].RenderFidelity=o.RenderFidelity
  o:ApplyMesh(new[name]) o.Size=v(r.s) o.CFrame=CFrame.new(v(r.p))*turn[name]
  assert(o.MeshId==new[name].MeshId and o.Color==color and o.Material==mat and o.CastShadow==shadow and o.CanCollide==collide,name) n+=1
 end
end)
if not ok then for i=#undo,1,-1 do undo[i]() end error("taken back: "..tostring(why),0) end
History:SetWaypoint("F9 houses") return "OK "..n.." meshes swapped"`);

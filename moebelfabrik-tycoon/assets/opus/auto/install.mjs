// node install.mjs <asset id> > file.luau   Studio Edit: exchanges the machines TSaw, TSand, TAsm, TPaint and TPack in ServerStorage.OP_Plot.
import fs from 'node:fs';
const m=JSON.parse(fs.readFileSync(new URL('manifest.json',import.meta.url))),rows={};
for(const [n,o] of Object.entries(m.objects)) if(/^T(Saw|Sand|Asm|Paint|Pack)[01]/.test(n)) rows[n]={c:o.center,s:o.size,m:o.material,t:o.transparency};
console.log(`local ROWS=game:GetService("HttpService"):JSONDecode([==[${JSON.stringify(rows)}]==]) local ID=${process.argv[2]}`+String.raw`
assert(game.PlaceId==79033653140107 and not game:GetService("RunService"):IsRunning())
local M=.28
local home=game.ServerStorage.OP_Plot
local function up(a) return Vector3.new(a[1],a[3],-a[2])/M end
local source=game:GetService("InsertService"):LoadAsset(ID)
local got,anchor={},nil
for _,o in source:GetDescendants() do
 assert(not o:IsA("LuaSourceContainer"),"script in asset")
 if o:IsA("MeshPart") and ROWS[o.Name] then assert(not got[o.Name]) got[o.Name]=o anchor=anchor or o end
end
for n in ROWS do assert(got[n],"missing "..n) end
-- The importer may turn everything by 180 degrees. Only one of both turns puts all meshes at their place.
local turn,scale
for _,yaw in {CFrame.identity,CFrame.Angles(0,math.pi,0)} do
 for _,k in {1,1/M} do
  local worst=0
  for n,o in got do
   local rel=yaw:VectorToWorldSpace(anchor.CFrame:VectorToObjectSpace(o.Position-anchor.Position))
   worst=math.max(worst,(rel*k-(up(ROWS[n].c)-up(ROWS[anchor.Name].c))).Magnitude)
  end
  if worst<.02 then assert(not turn,"two ways fit") turn,scale=yaw,k end
 end
end
assert(turn,"layout does not fit")
local old,sample={},nil
for _,o in home:GetChildren() do if o.Name:match("^TSaw[01]") or o.Name:match("^TSand[01]") or o.Name:match("^TAsm[01]") or o.Name:match("^TPaint[01]") or o.Name:match("^TPack[01]") then old[#old+1]=o sample=sample or o end end
assert(#old>80,"old parts "..#old)
local made=0
for n,o in got do
 local r=ROWS[n]
 local p=o:Clone() p:ClearAllChildren()
 p.TextureID="" p.Color=Color3.fromHex(n:match("_(%x+)$")) p.Material=Enum.Material[r.m] p.Transparency=r.t
 p.Anchored=true p.CanCollide=false p.CanTouch=false p.CanQuery=false p.CastShadow=sample.CastShadow p.Locked=sample.Locked
 p.Size=Vector3.new(r.s[1],r.s[3],r.s[2])/M
 p.CFrame=CFrame.new(up(r.c))*(turn*anchor.CFrame:ToObjectSpace(o.CFrame).Rotation).Rotation
 p.Parent=home made+=1
end
for _,o in old do o:Destroy() end
source:Destroy()
return "exchanged "..#old.." by "..made.." scale "..scale.." turned "..tostring(turn~=CFrame.identity)`);

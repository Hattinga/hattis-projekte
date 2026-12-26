-- F7, Edit only, DRAFT: longer truck bay in the beds of ServerStorage.OP_Plot.Beds. Safe to run again. Run it again after build-r201-models.luau, that one brings the old beds back.
-- The parts stay and get new meshes (ApplyMesh). Everything is checked, also on copies, before the first real part changes.
local ASSET=83794996172236 -- id of F7_Beds, or 0 for a model of that name in ServerStorage
-- name -> new centre and size, old centre and size in Blender metres, written by build.py
local DATA=[==[{"Plants_4B7A42":[0.00143,0.0,0.69993,98.23022,83.4,1.09986,0.00143,0.0,0.69993,98.23022,83.4,1.09986],"Plants_6A9A45":[0.0219,-0.18886,0.43319,94.55443,81.08737,0.62637,0.0219,-0.18886,0.43319,94.55443,81.08737,0.62637],"Plants_7A5B3E":[0.0,0.0,0.09,98.52,83.72,0.18,0.0,0.0,0.09,98.52,83.72,0.18],"Plants_B4B8B2":[0.0,0.0,0.13,98.8,84.0,0.26,0.0,0.0,0.13,98.8,84.0,0.26],"Plants_CBCCC5":[46.26,23.05,0.012,1.48,11.2,0.024,46.26,22.725,0.012,1.48,10.55,0.024],"Plants_F0C34A":[0.00029,-0.08064,0.24,93.61543,78.44528,0.18,0.00029,-0.08064,0.24,93.61543,78.44528,0.18]}]==]
assert(game.PlaceId==79033653140107 and not game:GetService("RunService"):IsRunning())
local Http,Insert,Tags,History=game:GetService("HttpService"),game:GetService("InsertService"),game:GetService("CollectionService"),game:GetService("ChangeHistoryService")
local storage,S=game.ServerStorage,.28
local beds=storage.OP_Plot.Beds
local info,total={},0
for name,r in Http:JSONDecode(DATA) do
 local function at(i) return Vector3.new(r[i],r[i+2],-r[i+1]) end
 local function size(i) return Vector3.new(r[i],r[i+2],r[i+1]) end
 info[name]={at=at(1),size=size(4),oldAt=at(7),oldSize=size(10)} total+=1
end
assert(total==6,"data "..total)
-- 1. New meshes by name
local model=if ASSET>0 then Insert:LoadAsset(ASSET) else assert(storage:FindFirstChild("F7_Beds"),"F7_Beds not inserted"):Clone()
local new,n,first={},0,nil
for _,o in model:GetDescendants() do
 assert(not o:IsA("LuaSourceContainer"),"script in asset")
 if o:IsA("MeshPart") then assert(info[o.Name] and not new[o.Name],"unexpected "..o.Name) new[o.Name]=o n+=1 first=first or o end
end
assert(n==total,"new "..n)
-- The importer may turn everything by 180 degrees. Only one of both turns puts all meshes at their place.
local turn
local seen={}
for _,yaw in {CFrame.Angles(0,math.pi,0),CFrame.identity} do
 local try,worst={},0
 for name,o in new do
  local rel=first.CFrame:ToObjectSpace(o.CFrame)
  worst=math.max(worst,(info[first.Name].at+yaw:VectorToWorldSpace(rel.Position)-info[name].at).Magnitude,(o.Size-info[name].size).Magnitude)
  try[name]=(yaw*rel.Rotation).Rotation
 end
 table.insert(seen,("%.5f"):format(worst))
 if worst<=.003 then assert(not turn,"both turns fit") turn=try end
end
assert(turn,"layout of the import does not fit: "..table.concat(seen," "))
-- 2. Old parts: one of each name, with the old or already the new measures
local old,count={},0
for _,o in beds:GetDescendants() do
 if o:IsA("MeshPart") then assert(info[o.Name] and not old[o.Name],"unexpected in Beds: "..o.Name) old[o.Name]=o count+=1 end
end
assert(count==total,"old "..count)
for name,o in old do
 local i=info[name]
 local function fits(at,size) return (o.Position-at/S).Magnitude<.05 and (o.Size-size/S).Magnitude<.05 end
 assert(fits(i.oldAt,i.oldSize) or fits(i.at,i.size),"other place or size "..name)
end
local KEEP={"Parent","Color","Material","MaterialVariant","Transparency","Reflectance","CollisionFidelity","RenderFidelity","CollisionGroup","CanCollide","CanQuery","CanTouch","CastShadow","DoubleSided","Anchored","Locked","TextureID"}
local function look(o)
 local r={} for _,k in KEEP do r[k]=o[k] end
 local t=Tags:GetTags(o) table.sort(t)
 r.children=#o:GetChildren() r.tags=table.concat(t,",") r.attributes=Http:JSONEncode(o:GetAttributes())
 return r
end
local function swap(o,name)
 o:ApplyMesh(new[name]) o.Size=info[name].size/S o.CFrame=CFrame.new(info[name].at/S)*turn[name]
end
local function same(a,b,name)
 for k,v in a do assert(v==b[k],("%s: %s %s -> %s"):format(name,k,tostring(v),tostring(b[k]))) end
end
-- 3. Rehearsal on copies
local before,was={},{}
for name,o in old do
 new[name].CollisionFidelity=o.CollisionFidelity new[name].RenderFidelity=o.RenderFidelity
 before[name]=look(o) table.insert(was,name.." "..o.MeshId)
 local c=o:Clone() swap(c,name)
 local r=look(c) r.Parent=o.Parent -- a copy has no parent
 same(before[name],r,name) assert(c.MeshId==new[name].MeshId,"mesh "..name) c:Destroy()
end
-- 4. The swap
History:SetWaypoint("Before F7 beds")
for name,o in old do swap(o,name) same(before[name],look(o),name) end
model:Destroy()
History:SetWaypoint("F7 beds")
return "OK "..total.." meshes, layout "..table.concat(seen," ").."\nmesh ids before:\n"..table.concat(was,"\n")

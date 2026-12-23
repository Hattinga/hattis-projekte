-- Edit-only WM-02 site setup. 'district' contains sites, lights and trees from network.json.
assert(game.PlaceId==79033653140107 and not game:GetService("RunService"):IsRunning())
local world=workspace.WerkstueckWM02
local bank=game.ServerStorage
assert(not bank:FindFirstChild("WM02Templates"))
local folder=Instance.new("Folder")
folder.Name="WM02Templates"
folder.Parent=bank
local kit=workspace.WM02_Kit
assert(kit:GetAttribute("WM02Asset")=="71602210165833")
kit.Parent=folder
local origin=world:GetPivot()
local hulls=Instance.new("Folder")
hulls.Name="WMSolids"
local function at(x,y,h,a)
 return origin*CFrame.new(x/.28,h/.28,-y/.28)*CFrame.Angles(0,math.rad(a or 0),0)
end
local function wall(cf,name,x,y,w,d,h)
 local p=Instance.new("Part")
 p.Anchored=true p.CanTouch=false p.CastShadow=false p.Transparency=1
 p.Size=Vector3.new(w,h,d)/.28
 p.CFrame=cf*CFrame.new(x/.28,(h*.5-.04)/.28,-y/.28)
 p.Name=name p.Parent=hulls
end
for _,t in district.sites do
 local k,x,y,angle,h,w,d=table.unpack(t)
 local c=at(x,y,y*.028,angle)
 if k=="factory" then
  wall(c,k,-3,4,36,26,8)
  wall(c,k,19,-6,13,16,6.6)
 elseif k=="tower" then wall(c,k,0,0,5.6,5.6,19)
 elseif k=="church" then wall(c,k,0,1,12,14,9) wall(c,k,0,-6,5,5,16)
 else wall(c,k,0,0,w,d,h) end
end
for _,t in district.trees do
 wall(at(t[1],t[2],t[3]),"Trunk",0,0,t[4]*.06,t[4]*.06,t[4]*.4)
end
for _,t in district.lights do wall(at(t[1],t[2],t[3]),"Lamp",0,0,.24,.24,7) end
for _,name in {"Market","Dealer"} do
 local s=if name=="Market" then 1 else -1
 local c=world[name]:GetPivot()
 wall(c,name,-12*s,23.6,44,30.8,9)
 wall(c,"Shop",25*s,20,29,32,8)
 for i=1,4 do
  local x=-12*s-25+10*i
  for _,side in {-1,1} do wall(c,"Bollard",x+side*3.23,7.3,.32,.32,1.1) end
 end
end
hulls.Parent=world
local plotNames={"West","Heide","Hang","Au","Muehle","Sued"}
for _,name in plotNames do
 local plot=world[name]
 local old=Instance.new("Folder")
 old.Name=name old.Parent=folder
 for _,o in plot:GetDescendants() do
  if o:IsA("MeshPart") then o.Parent=old end
 end
 assert(#old:GetChildren()==96)
end
local rig=workspace.P02Vehicle.Quad:Clone()
rig.Name="Rig"
rig.Drive.Enabled=false
rig.Parent=folder
local cargo=Instance.new("Folder")
cargo.Name="Cargo" cargo.Parent=folder
for _,o in workspace.WerkstueckIN01:GetDescendants() do
 if o:IsA("MeshPart") and (o.Name:match("^Large_") or o.Name:match("^Small_")) then
  o:Clone().Parent=cargo
 end
end
assert(#cargo:GetChildren()==6)
local spawn=Instance.new("SpawnLocation")
spawn.Size=Vector3.new(10,.2,10)
spawn.Anchored=true spawn.CanCollide=false spawn.CanTouch=false spawn.Transparency=1
spawn.Name="WMEntry" spawn.Duration=0
spawn.CFrame=CFrame.new(world.West:GetAttribute("spawn"))
spawn.Enabled=false
spawn.Parent=world
workspace:SetAttribute("WM02Active",true)
workspace:SetAttribute("WestTycoon",false)
local scripts=game.StarterPlayer.StarterPlayerScripts
for _,s in {scripts.WestCompany,scripts.WestBuild,scripts.P0909DeviceClient,scripts.MA04Roof,scripts.IN01Motion,scripts.IN01Controls,game.ServerScriptService.WestTycoon,game.ServerScriptService.P0909DeviceQA,game.ServerScriptService.IN01Test} do
 s:SetAttribute("WM02WasEnabled",s.Enabled)
 s.Enabled=false
end
game:GetService("ChangeHistoryService"):SetWaypoint("WM-02 empty sites")
return {#hulls:GetChildren(),#folder:GetChildren()}

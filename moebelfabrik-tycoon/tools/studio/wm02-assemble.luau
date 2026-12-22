-- Edit mode. Inject net with lots, sockets and safe from assets/wm01/network.json.
assert(game.PlaceId==79033653140107 and not game:GetService("RunService"):IsRunning())
assert(not workspace:FindFirstChild("WerkstueckWM02"))
local origin=Vector3.new(4600,0,0)
local function point(a) return origin+Vector3.new(a[1],a[3],-a[2])/.28 end
local function pose(row)
 return CFrame.new(point({row[2],row[3],.028*row[3]}))*CFrame.Angles(0,math.rad(row[4]),0)
end
local world=Instance.new("Model")
world.Name="WerkstueckWM02"
world.WorldPivot=CFrame.new(origin)
world:SetAttribute("WM02Origin",origin)
world:SetAttribute("MetresPerStud",.28)
for _,k in {"NW","NE","SW","SE","West","Market","Dealer"} do
 local m=workspace["WM01_"..k]
 assert(m:GetAttribute("WM02Asset"))
 m.Name=k
 m.Parent=world
end
local ref=world.West
ref.WorldPivot=pose(net.lots[1])
for i,row in net.lots do
 local name=row[1]
 local m=world:FindFirstChild(name)
 if not m then
  m=ref:Clone()
  m.Name=name
  m:PivotTo(pose(row))
  for _,o in m:GetDescendants() do
   if o:IsA("MeshPart") then o.Name=o.Name:gsub("^West_",name.."_") end
  end
  m.Parent=world
 end
 m.WorldPivot=pose(row)
 m:SetAttribute("SiteId",name)
 for id,p in net.sockets[name] do
  if id=="bays" then
   for j,bay in p do m:SetAttribute("Bay"..j,point(bay)) end
  else m:SetAttribute(id,point(p)) end
 end
 if i>1 and i<=6 then
  for id,p in net.sockets.West do
   assert((pose(row):PointToWorldSpace(ref:GetPivot():PointToObjectSpace(point(p)))-point(net.sockets[name][id])).Magnitude<.005,id)
  end
 end
end
local rescue=Instance.new("Configuration")
rescue.Name="RoadCandidates"
for i,p in net.safe do
 rescue:SetAttribute("Point"..i,CFrame.new(point(p))*CFrame.Angles(0,p[4]-math.pi/2,0))
end
rescue.Parent=world
local meshes=0
for _,o in world:GetDescendants() do
 if o:IsA("MeshPart") then meshes+=1 assert(o.Anchored) end
end
assert(meshes==3034,meshes)
world.Parent=workspace
local cam=workspace.CurrentCamera
cam.CFrame=CFrame.lookAt(point({-110,-316,86}),point({46,251,40}))
cam.Focus=CFrame.new(point({0,0,0}))
game:GetService("ChangeHistoryService"):SetWaypoint("WM-02 imported map")
return {meshes=meshes,extent=tostring(world:GetExtentsSize()),pivot=tostring(world:GetPivot())}

local Http=game:GetService('HttpService') local W=workspace.WerkstueckWM02 local out={} local n=0
local src=assert(game.ServerStorage:FindFirstChild('F1_LifePlot'),'not inserted') local info=Http:JSONDecode([==[{"count":18,"anchor":"LifeGround_8BAC56","at":[0.0,0.0,0.01],"sumC":[-9.494,-5.507,14.932],"sumS":[1273.111,994.398,25.372],"tris":3903,"looks":{},"ambiguous":[],"frame":"plot"}]==])
for _,name in {'West','Heide','Hang','Au','Muehle','Sued'} do local plot=W[name] local model=src:Clone() local frame=plot:GetPivot()
local res=(function()
-- OP-01, Edit only. Inject: model (imported instance), info (op01-source.py info), frame CFrame (target of the Blender origin).
-- Uses the importer's relative layout, scales metres to studs and proves the result with count and coordinate sums.
assert(game.PlaceId==79033653140107 and not game:GetService("RunService"):IsRunning())
local S=.28
local function vec(a) return Vector3.new(a[1],a[3],-a[2]) end
local parts,anchor={},nil
for _,o in model:GetDescendants() do
 assert(not o:IsA("LuaSourceContainer"),"script in asset")
 if o:IsA("MeshPart") then
  table.insert(parts,o)
  if o.Name==info.anchor then anchor=o end
 end
end
assert(#parts==info.count,"count "..#parts.."/"..info.count)
assert(anchor,"anchor missing")
local look={}
for key,list in info.looks do
 local mat,t=key:match("^(%a+)|([%d%.]+)$")
 for _,hex in list do look[hex]={Enum.Material[mat],tonumber(t)} end
end
-- The import may arrive turned about the vertical axis. The rows are axis aligned, so take the anchor's own rotation.
local raw=anchor.CFrame
local at=vec(info.at)
local rows,dc,ds
local tol=.0005*#parts+.05
-- Imports face either way depending on the exporter. Only one of both turns reproduces the source sums.
for _,yaw in {CFrame.Angles(0,math.pi,0),CFrame.identity} do
 local try,c,s={},Vector3.zero,Vector3.zero
 for _,o in parts do
  local rel=raw:ToObjectSpace(o.CFrame)
  local pos=at+yaw:VectorToWorldSpace(rel.Position)
  c+=pos s+=o.Size
  try[o]={pos,yaw*rel.Rotation,o.Size}
 end
 dc=(c-vec(info.sumC)).Magnitude
 ds=(s-Vector3.new(info.sumS[1],info.sumS[3],info.sumS[2])).Magnitude
 if dc<=tol and ds<=tol then rows=try break end
end
if not rows then return "MISMATCH centre "..dc.." size "..ds.." tol "..tol end
for o,r in rows do
 local hex=o.Name:match("_(%x%x%x%x%x%x)$")
 o.Anchored=true o.CanCollide=false o.CanQuery=false o.CanTouch=false
 o.Size=r[3]:Max(Vector3.one*.00028)/S
 o.CFrame=frame*CFrame.new(r[1]/S)*r[2]
 if hex then o.Color=Color3.fromHex(hex) end
 local l=look[hex]
 o.Material=if l then l[1] else Enum.Material.SmoothPlastic
 o.Transparency=if l then l[2] else 0
 if o.Transparency>.2 then o.CastShadow=false end
 o.DoubleSided=false
end
return "OK "..#parts.." centre "..dc.." size "..ds

end)() assert(res:sub(1,2)=='OK',res)
for _,k in {'Ground_BBA887','Ground_CDBF9F','Ground_A58E6B','Grass_8BAC56'} do local o=plot.OPBase:FindFirstChild(k) if o then o:Destroy() else table.insert(out,name..' lacks '..k) end end
for _,o in model:GetDescendants() do if o:IsA('MeshPart') then o.Parent=if o.Name:find('^LifeSite') then plot.OPSite else plot.OPBase end end
for _,b in Http:JSONDecode([==[[["SiteTrailer",-43.25,-34,1.475,6,2.4,2.95,90],["Toilet",-43.5,-29.6,1.15,1.2,1.2,2.3,90],["SiteSign",-43.6,-26.1,1.3,2.9,0.2,2.6,90],["Digger",41.1658,-7.106,1.25,1.9,2.4,2.5,20],["DiggerArm",42.2344,-9.1647,1.5,0.7,2,1.6,20],["Heap",42.6,-12.2,0.3565,2.7,2.7,0.713,0],["Timber",28.2,31.6,0.64,4.6,1.7,1.28,12],["Timber",27.4,28.4,0.35,3.6,1.3,0.7,12],["Load",21.6,32,0.403,1.2,0.8,0.806,8],["Load",22.9,30.2,0.358,1.2,0.8,0.716,20],["Mixer",17.4,30.6,0.75,1.2,1.1,1.5,-30],["PlanTable",13,7,0.5,2.1,1,1,25],["Covered",17.2,9.6,0.525,2.5,1.05,1.05,-12],["Panels",11.8,11.4,0.25,2.5,1.2,0.5,60],["Pipes",-31.5,31.5,0.6,3.8,2.1,1.2,8],["Heap",-25.6,33.4,0.279,2.565,2.565,0.558,0],["Barrier",39.6,-41.4,0.5,2,0.4,1,0]]]==]) do local p=Instance.new('Part') p.Name=b[1] p.Anchored=true p.Transparency=1 p.CastShadow=false p.CanTouch=false p.CanQuery=true p.Size=Vector3.new(b[5],b[7],b[6])/.28 p.CFrame=frame*CFrame.new(b[2]/.28,b[4]/.28,-b[3]/.28)*CFrame.Angles(0,math.rad(b[8]),0) p.Parent=plot.OPSite n+=1 end table.insert(out,name..' '..res) end src:Destroy() return table.concat(out,'\n')..' hulls '..n
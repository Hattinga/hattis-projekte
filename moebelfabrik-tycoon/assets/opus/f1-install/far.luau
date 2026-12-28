local Http=game:GetService('HttpService')
local model=assert(game.ServerStorage:FindFirstChild('F1_HorizonFar'),'not inserted')
local info=Http:JSONDecode([==[{"count":190,"anchor":"F1H_RoadA_505961","at":[41.85652,385.36896,9.87146],"sumC":[1926.254,36459.273,6598.762],"sumS":[50325.144,35611.502,12454.513],"tris":99340,"looks":{},"ambiguous":[],"frame":"world"}]==])
local W=workspace.WerkstueckWM02 local frame=CFrame.new(4600,0,0) local n=0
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

end)()
if res:sub(1,2)~='OK' then return res end
for _,o in model:GetDescendants() do if o:IsA('BasePart') then o.CastShadow=false end end model.Name='F1Far' if model:IsA('Model') then model.ModelStreamingMode=Enum.ModelStreamingMode.Persistent end model.Parent=W return res..' '..model.ClassName..' '..tostring(model:IsA('Model') and model.ModelStreamingMode)
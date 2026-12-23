local Http=game:GetService('HttpService')
local model=assert(game.ServerStorage:FindFirstChild('F1_HorizonNear'),'not inserted')
local info=Http:JSONDecode([==[{"count":172,"anchor":"F1H_Fence_SE_B98A5A","at":[192.29588,-144.33163,-4.09635],"sumC":[1838.77,7198.982,524.732],"sumS":[11077.774,7362.863,986.74],"tris":76943,"looks":{"Neon|0":["FFA126"]},"ambiguous":[],"frame":"world"}]==])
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
for _,o in model:GetDescendants() do if o:IsA('BasePart') then o.CastShadow=false end end model.Name='F1Near' model.Parent=W local h=Instance.new('Folder') h.Name='Hulls' h.Parent=model for _,b in Http:JSONDecode([==[[["SiteFrontA",77.976,268.695,12.527,15,0.7,12,0],["SiteSignA",84.276,259.815,8.275,2,0.3,2.2,0],["SiteFrontB",388.726,48.69,6.377,15,0.7,12,-90],["SiteFrontC",-388.748,111.996,8.137,15,0.7,12,73.48],["SiteSignC",-378.443,115.511,4.234,2,0.3,2.2,73.48],["Edge",-357.5,-286,-3.043,65.6,0.6,17.32,0],["Edge",-292.5,-286,-2.826,65.6,0.6,17.113,0],["Edge",-227.5,-286,-2.606,65.6,0.6,17.339,0],["Edge",-162.5,-286,-2.798,65.6,0.6,17.648,0],["Edge",-97.5,-286,-3.042,65.6,0.6,17.159,0],["Edge",-32.5,-286,-2.993,65.6,0.6,17.131,0],["Edge",32.5,-286,-2.739,65.6,0.6,17.639,0],["Edge",97.5,-286,-2.634,65.6,0.6,17.484,0],["Edge",162.5,-286,-2.915,65.6,0.6,17.078,0],["Edge",227.5,-286,-3.067,65.6,0.6,17.225,0],["Edge",292.5,-286,-2.825,65.6,0.6,17.709,0],["Edge",357.5,-286,-2.471,65.6,0.6,17.372,0],["Edge",390,-251.25,-2.73,70.1,0.6,21.161,90],["Edge",390,-181.75,0.367,70.1,0.6,19.033,90],["Edge",390,-112.25,2.357,70.1,0.6,18.946,90],["Edge",390,-42.75,4.303,70.1,0.6,18.946,90],["Edge",390,26.75,6.305,70.1,0.6,19.058,90],["Edge",390,96.25,8.251,70.1,0.6,18.834,90],["Edge",390,165.75,10.141,70.1,0.6,18.946,90],["Edge",390,235.25,12.087,70.1,0.6,18.946,90],["Edge",357.2,270,13.06,66.2,0.6,17,180],["Edge",291.6,270,13.06,66.2,0.6,17,180],["Edge",226,270,13.06,66.2,0.6,17,180],["Edge",160.4,270,13.06,66.2,0.6,17,180],["Edge",94.8,270,13.06,66.2,0.6,17,180],["Edge",62,290,14.22,40.6,0.6,19.32,90],["Edge",28,310,15.393,68.6,0.6,17.199,180],["Edge",-6,290,13.708,40.6,0.6,20.568,-90],["Edge",-38,270,12.466,64.6,0.6,18.085,180],["Edge",-102,270,13.034,64.6,0.6,17.052,180],["Edge",-166,270,13.06,64.6,0.6,17,180],["Edge",-230,270,13.06,64.6,0.6,17,180],["Edge",-294,270,13.06,64.6,0.6,17,180],["Edge",-358,270,13.06,64.6,0.6,17,180],["Edge",-390,235.25,12.087,70.1,0.6,18.946,-90],["Edge",-390,165.75,10.141,70.1,0.6,18.946,-90],["Edge",-390,96.25,8.195,70.1,0.6,18.946,-90],["Edge",-390,26.75,6.112,70.1,0.6,19.22,-90],["Edge",-390,-42.75,4.239,70.1,0.6,18.526,-90],["Edge",-390,-112.25,2.459,70.1,0.6,19.034,-90],["Edge",-390,-181.75,0.402,70.1,0.6,19.08,-90],["Edge",-390,-251.25,-2.724,70.1,0.6,21.172,-90]]]==]) do local p=Instance.new('Part') p.Name=b[1] p.Anchored=true p.Transparency=1 p.CastShadow=false p.CanTouch=false p.CanQuery=false p.Size=Vector3.new(b[5],b[7],b[6])/.28 p.CFrame=frame*CFrame.new(b[2]/.28,b[4]/.28,-b[3]/.28)*CFrame.Angles(0,math.rad(b[8]),0) p.Parent=h n+=1 end return res..' hulls '..n
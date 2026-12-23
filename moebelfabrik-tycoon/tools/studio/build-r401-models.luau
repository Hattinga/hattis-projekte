-- Studio Edit (R4-01), written from the manifests of assets/opus/hall4, market4 and assets/opus/r4goods.
-- Puts the parts of the fourth hall and the furniture store into ServerStorage.OP_Plot and the bed and dresser
-- goods into WM02Templates.Cargo. Insert the assets OP_Hall4 and OP_Goods7 (ids below) and OP_Market4 into ServerStorage first. Can run again.
-- HALL4=110567195938190 GOODS7=98294994642636 MARKET4=104145178130015
local storage=game.ServerStorage
local T=storage.WM02Templates
local out={}
local function install(model,info,frame)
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
end
local function put(name,info,frame)
 local model=assert(storage:FindFirstChild(name),name.." missing"):Clone()
 local r=install(model,info,frame)
 table.insert(out,name.." "..r)
 assert(r:sub(1,2)=="OK",r)
 local list={}
 for _,o in model:GetDescendants() do if o:IsA("MeshPart") then table.insert(list,o) end end
 return list
end
local old=storage.OP_Plot:FindFirstChild("Hall4")
if old then old:Destroy() end
local hall=Instance.new("Model") hall.Name="Hall4"
for _,o in put("OP_Hall4",{["count"]=14,["anchor"]="H4Front_3855FA",["at"]={20.0,-9.07,3.85},["sumC"]={374.863,-57.395,47.031},["sumS"]={231.089,129.551,69.681},["looks"]={["Glass|0.72"]={"749DAC"},["Neon|0"]={"FCF6DA"}}},CFrame.identity) do o.Parent=hall end
hall.Parent=storage.OP_Plot
local before=storage.OP_Plot:FindFirstChild("Market4")
if before then before:Destroy() end
local market=Instance.new("Model") market.Name="Market4"
for _,o in put("OP_Market4",{["count"]=106,["anchor"]="KPath_7E888C",["at"]={6.175,-39.63,0.059},["sumC"]={-654.453,-3071.353,129.724},["sumS"]={490.805,330.113,100.443},["looks"]={["Neon|0"]={"10B673","FCF6DA"},["Metal|0"]={"B1BFC5"},["Glass|0.72"]={"749DAC"}}},CFrame.identity) do o.Parent=market end
market.Parent=storage.OP_Plot
for name,row in {["Bed"]={-0.35000000000000003,2.0,0.424},["BedCarton"]={0.75,2.0,0.4344},["BedKit"]={-1.75,2.0,0.569},["BedPaint"]={0.2,2.0,0.424},["BedSanded"]={-1.0,2.0,0.57},["Dresser"]={2.9000000000000004,2.0,0.424},["DresserCarton"]={4.0,2.0,0.4344},["DresserKit"]={1.5,2.0,0.569},["DresserPaint"]={3.45,2.0,0.424},["DresserSanded"]={2.25,2.0,0.57}} do
 for _,o in T.Cargo:GetChildren() do if o.Name:match("^"..name.."_") then o:Destroy() end end
 T.Cargo:SetAttribute(name,Vector3.new(row[1],0,-row[2])/.28)
 T.Cargo:SetAttribute(name.."Width",row[3]/.28)
end
for _,o in put("OP_Goods7",{["count"]=40,["anchor"]="BedCarton_D0A273",["at"]={0.75,2.0,0.297},["sumC"]={46.634,79.999,6.901},["sumS"]={17.566,12.495,7.845},["looks"]={}},CFrame.identity) do o:ClearAllChildren() o.Parent=T.Cargo end
return table.concat(out,"\n")

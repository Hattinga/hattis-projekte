-- Studio Edit (R3-01), written from the manifests of assets/opus/hall3 and assets/opus/r3goods.
-- Puts the parts of the third hall, the central storage and the docks into ServerStorage.OP_Plot and the sofa and glass cabinet
-- goods into WM02Templates.Cargo. Insert the assets OP_Hall3 and OP_Goods6 (HALL3 and GOODS6 below) into ServerStorage first. Can run again.
-- HALL3=90909961194416 GOODS6=90952815055866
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
local old=storage.OP_Plot:FindFirstChild("Hall3")
if old then old:Destroy() end
local hall=Instance.new("Model") hall.Name="Hall3"
for _,o in put("OP_Hall3",{["count"]=88,["anchor"]="H3Front_3855FA",["at"]={-23.0,17.93,3.85},["sumC"]={890.544,-196.373,250.115},["sumS"]={839.956,492.828,208.677},["looks"]={["Glass|0.72"]={"749DAC"},["Neon|0"]={"10B673","E5484D","FCF6DA"},["Metal|0"]={"B1BFC5"}}},CFrame.identity) do o.Parent=hall end
hall.Parent=storage.OP_Plot
for name,row in {["Sofa"]={-0.35000000000000003,2.0,0.424},["SofaCarton"]={0.75,2.0,0.4328},["SofaKit"]={-1.75,2.0,0.569},["SofaPaint"]={0.2,2.0,0.424},["SofaSanded"]={-1.0,2.0,0.57},["Vitrine"]={2.9000000000000004,2.0,0.424},["VitrineCarton"]={4.0,2.0,0.4328},["VitrineKit"]={1.5,2.0,0.569},["VitrinePaint"]={3.45,2.0,0.424},["VitrineSanded"]={2.25,2.0,0.57}} do
 for _,o in T.Cargo:GetChildren() do if o.Name:match("^"..name.."_") then o:Destroy() end end
 T.Cargo:SetAttribute(name,Vector3.new(row[1],0,-row[2])/.28)
 T.Cargo:SetAttribute(name.."Width",row[3]/.28)
end
for _,o in put("OP_Goods6",{["count"]=40,["anchor"]="SofaCarton_D0A273",["at"]={0.75,2.0,0.297},["sumC"]={48.05,79.795,7.26},["sumS"]={17.768,12.291,8.344},["looks"]={["Glass|0.72"]={"83B4CB"}}},CFrame.identity) do o:ClearAllChildren() o.Parent=T.Cargo end
return table.concat(out,"\n")

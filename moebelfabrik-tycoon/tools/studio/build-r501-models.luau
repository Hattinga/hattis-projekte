-- Studio Edit (R5-01), written from the manifests of assets/opus/villa5 and assets/opus/r5luxe.
-- Puts the villa, the statue, the finishing press and the badges into ServerStorage.OP_Plot, the ranking board into Board5
-- and the luxury furniture into WM02Templates.Cargo. Insert the assets OP_Villa5 and OP_Luxe8 into ServerStorage first. Can run again.
-- VILLA5=129926297492793 LUXE8=79392436808892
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
for _,name in {"Villa5","Lux5","Board5"} do
 local old=storage.OP_Plot:FindFirstChild(name)
 if old then old:Destroy() end
end
local villa,board,lux=Instance.new("Model"),Instance.new("Model"),Instance.new("Model")
villa.Name="Villa5" board.Name="Board5" lux.Name="Lux5"
-- The statue keeps its place beside the villa, V.moved takes it into the yard. The board stands on its own origin.
for _,o in put("OP_Villa5",{["count"]=83,["anchor"]="VBase_263745",["at"]={0.0,-2.45,-0.5829},["sumC"]={815.008,30.749,114.772},["sumS"]={725.162,648.076,147.228},["looks"]={["Metal|0"]={"B1BFC5","F0B23F"},["Neon|0"]={"10B673","FCF6DA"},["Glass|0.72"]={"749DAC"},["SmoothPlastic|0.2"]={"4CC3E0"}}},CFrame.identity) do
 local own=o.Name:match("^Board_")
 if own then o.CFrame=CFrame.new(-50/.28,0,0)*o.CFrame end
 o.Parent=if own then board else villa
end
for name,row in {["TableLux"]={-3.3,2,0.422},["ClosetLux"]={-2.75,2,0.424},["SofaLux"]={-2.2,2,0.424},["VitrineLux"]={-1.65,2,0.424},["BedLux"]={-1.1,2,0.424},["DresserLux"]={-0.55,2,0.424},["TableLuxCarton"]={0.0,2,0.4328},["ClosetLuxCarton"]={0.55,2,0.4328},["SofaLuxCarton"]={1.1,2,0.4328},["VitrineLuxCarton"]={1.65,2,0.4328},["BedLuxCarton"]={2.2,2,0.4344},["DresserLuxCarton"]={2.75,2,0.4344}} do
 for _,o in T.Cargo:GetChildren() do if o.Name:match("^"..name.."_") then o:Destroy() end end
 T.Cargo:SetAttribute(name,Vector3.new(row[1],0,-row[2])/.28)
 T.Cargo:SetAttribute(name.."Width",row[3]/.28)
end
local badges={{-18.5,5.814,0.955},{-23.0,5.814,0.955},{-27.5,5.814,0.955},{-32.0,5.814,0.955},{-36.5,5.814,0.955}}
for _,o in put("OP_Luxe8",{["count"]=49,["anchor"]="LuxModule_DCA42A",["at"]={4.02,2.0,1.1785},["sumC"]={25.444,97.527,22.642},["sumS"]={20.608,17.369,22.079},["looks"]={["Fabric|0"]={"14564F","1F7D70"},["Neon|0"]={"FFD65C"},["Metal|0"]={"B1BFC5"},["Glass|0.72"]={"83B4CB"}}},CFrame.identity) do
 o:ClearAllChildren()
 if o.Name:match("^LuxModule_") then o.CFrame=CFrame.new(-37.0/.28,0,-6.800000000000001/.28)*o.CFrame o.Parent=lux
 elseif o.Name:match("^MaxBadge_") then
  -- One badge on every machine of the table line, the other lines are moved copies.
  for i,at in badges do
   local copy=o:Clone()
   copy.CFrame=CFrame.new(at[1]/.28,at[3]/.28,-at[2]/.28)*o.CFrame
   copy.Parent=lux
  end
  o:Destroy()
 else o.Parent=T.Cargo end
end
villa.Parent=storage.OP_Plot board.Parent=storage.OP_Plot lux.Parent=storage.OP_Plot
return table.concat(out,"\n")

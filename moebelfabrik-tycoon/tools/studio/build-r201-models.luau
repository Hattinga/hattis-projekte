-- Studio Edit (R2-01), written from the manifests of assets/opus/hall2 and assets/opus/r2vehicles.
-- History: the forklift of this file was replaced on 26.12. by V2_Lift, see assets/opus/v2-vehicles/install.mjs.
-- Puts the second hall into ServerStorage.OP_Plot, the closet goods into WM02Templates.Cargo and builds the templates RigTruckBig,
-- Lift, Jack0 and Jack1. Insert the assets 137746455683434 (OP_Hall2), 111382283608559 (OP_Plants), 107144230016938 (OP_Goods5), 86512016376911 (OP_Lift) and
-- 89878873029312 (QA_TruckBig) into ServerStorage first. Can run again.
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
local half=CFrame.Angles(0,math.pi,0)
-- Hall, racks and office extension stand in the frame of the plot, the jacks around their own origin.
local old=storage.OP_Plot:FindFirstChild("Hall2")
if old then old:Destroy() end
local hall=Instance.new("Model") hall.Name="Hall2"
for i=0,1 do
 local j=T:FindFirstChild("Jack"..i)
 if j then j:Destroy() end
 j=Instance.new("Model") j.Name="Jack"..i j.Parent=T
end
for _,o in put("OP_Hall2",{["count"]=77,["anchor"]="H2Roof_819298",["at"]={20.0,29.0,6.672},["sumC"]={1024.08,1517.138,184.338},["sumS"]={840.652,546.719,178.275},["looks"]={["Glass|0.72"]={"749DAC"},["Neon|0"]={"10B673","FCF6DA","FFBF50"},["Metal|0"]={"B1BFC5"}}},CFrame.identity) do
 local jack=o.Name:match("^H2Jack(%d)_")
 if jack then o.CFrame=half*o.CFrame o.Parent=T["Jack"..jack] else o.Parent=hall end
end
hall.Parent=storage.OP_Plot
-- Beds with the bay for the big truck.
for _,o in storage.OP_Plot:GetChildren() do if o.Name:match("^Plants") or o.Name=="Beds" then o:Destroy() end end
local beds=Instance.new("Model") beds.Name="Beds"
for _,o in put("OP_Plants",{["count"]=6,["anchor"]="Plants_B4B8B2",["at"]={0.0,0.0,0.13},["sumC"]={46.284,22.456,1.605},["sumS"]={485.2,421.203,2.37},["looks"]={}},CFrame.identity) do o.CanCollide=false o.Parent=beds end
beds.Parent=storage.OP_Plot
for name,row in {["Closet"]={-0.35000000000000003,2.0,0.424},["ClosetCarton"]={0.75,2.0,0.4328},["ClosetKit"]={-1.75,2.0,0.569},["ClosetPaint"]={0.2,2.0,0.424},["ClosetSanded"]={-1.0,2.0,0.57}} do
 for _,o in T.Cargo:GetChildren() do if o.Name:match("^"..name.."_") then o:Destroy() end end
 T.Cargo:SetAttribute(name,Vector3.new(row[1],0,-row[2])/.28)
 T.Cargo:SetAttribute(name.."Width",row[3]/.28)
end
for _,o in put("OP_Goods5",{["count"]=23,["anchor"]="ClosetCarton_D0A273",["at"]={0.75,2.0,0.297},["sumC"]={-9.945,45.415,4.898},["sumS"]={9.234,5.787,5.697},["looks"]={}},CFrame.identity) do o:ClearAllChildren() o.Parent=T.Cargo end
-- Forklift: Root is the origin, Fork moves up and down, Holder is the middle of the pallet underside.
local lift=T:FindFirstChild("Lift")
if lift then lift:Destroy() end
lift=Instance.new("Model") lift.Name="Lift"
local function frame(name,parent,offset)
 local p=Instance.new("Part")
 p.Name=name p.Size=Vector3.one*.5 p.Transparency=1 p.CanCollide=false p.CanTouch=false p.CanQuery=false p.CastShadow=false
 p.Anchored=parent==nil p.Massless=parent~=nil
 p.CFrame=if parent then parent.CFrame*offset else CFrame.identity
 p.Parent=lift
 if parent then
  local w=Instance.new("Weld") w.Name="Joint" w.Part0=parent w.Part1=p w.C0=offset w.Parent=p
 end
 return p
end
local root=frame("Root")
local fork=frame("Fork",root,CFrame.identity)
frame("Holder",fork,CFrame.new(0,-.05/.28,-2.07/.28))
lift.PrimaryPart=root
lift:SetAttribute("Seat",Vector3.new(0,.8,.14)/.28)
for _,o in put("OP_Lift",{["count"]=19,["anchor"]="Lift_343A41",["at"]={0.0,-0.04,1.3375},["sumC"]={0.3,-4.776,12.936},["sumS"]={9.606,13.215,16.647},["looks"]={["Metal|0"]={"B1BFC5"},["Neon|0"]={"F4F8FF"}}},half) do
 o:ClearAllChildren()
 o.Anchored=false o.Massless=true
 local base=if o.Name:match("^LiftFork_") then fork else root
 local w=Instance.new("Weld") w.Part0=base w.Part1=o w.C0=base.CFrame:ToObjectSpace(o.CFrame) w.Parent=o
 o.Parent=lift
end
lift.Parent=T
local M=.28
local function build(kind,source,rows,d)
 local old=T:FindFirstChild("Rig"..kind)
 if old then old:Destroy() end
 local rig=T.Rig:Clone()
 rig.Name="Rig"..kind
 for _,o in rig:GetChildren() do
  if not o.Name:match("^Wheel") and not o.Name:match("^Knuckle") and o.Name~="Chassis" and o.Name~="Seat" and o.Name~="Constraints" then o:Destroy() end
 end
 for _,o in rig:GetDescendants() do if o:IsA("WeldConstraint") then o:Destroy() end end
 local chassis=rig.Chassis
 local hub=d.radius/M
 local height=hub+.785714
 -- Manifest point to the rig: the driver looks along -Z, the chassis centre is the origin.
 local function at(x,y,z) return Vector3.new(-x/M,z/M-height,y/M) end
 rig:SetAttribute("Height",height) rig:SetAttribute("Radius",hub)
 rig:SetAttribute("Top",d.top) rig:SetAttribute("Steer",38)
 rig:SetAttribute("Door",at(d.door[1],d.door[2],0)+Vector3.new(0,3,0))
 chassis.CFrame=CFrame.identity
 chassis.Size=Vector3.new(1.2143,1.0714,d.axle*2/M+1.6)
 local track,axle=d.track/M,d.axle/M
 local function weld(p,root)
  local w=Instance.new("WeldConstraint") w.Part0=root w.Part1=p w.Parent=p
 end
 for name,s in {FL={-1,-1},FR={1,-1},RL={-1,1},RR={1,1}} do
  local wheel=rig["Wheel"..name]
  wheel.Size=Vector3.new(d.width/M,hub*2,hub*2)
  wheel.CFrame=CFrame.new(s[1]*track,-.785714,s[2]*axle)
  if s[2]<0 then
   rig["Knuckle"..name].CFrame=CFrame.new(s[1]*(track-.678589),-.785714,s[2]*axle)
   local a=chassis["Steer"..name.."_A0"]
   a.CFrame=CFrame.new(s[1]*(track-.678589),-.785714,s[2]*axle)*a.CFrame.Rotation
  else chassis["Drive"..name.."_A0"].CFrame=CFrame.new(s[1]*track,-.785714,s[2]*axle) end
 end
 local seat=rig.Seat
 seat.CFrame=CFrame.new(at(d.seat[1],d.seat[2],d.seat[3])-Vector3.new(0,seat.Size.Y*.5,0))
 seat.CanCollide=false
 weld(seat,chassis)
 for i,c in d.hulls do
  local p=Instance.new("Part")
  p.Name="Hull"..i p.Transparency=1 p.Massless=true p.CanTouch=false p.CastShadow=false
  p.TopSurface=Enum.SurfaceType.Smooth p.BottomSurface=Enum.SurfaceType.Smooth
  p.Size=Vector3.new(c[4],c[6],c[5])/M
  p.CFrame=CFrame.new(at(c[1],c[2],c[3]))
  weld(p,chassis) p.Parent=rig
 end
 local found=0
 for name,x,y,z,sx,sy,sz,alpha,material in rows:gmatch("([%w_]+)=([^,;]+),([^,;]+),([^,;]+),([^,;]+),([^,;]+),([^,;]+),([^|;]+)|(%a+)") do
  local src
  for _,o in source:GetDescendants() do if o:IsA("MeshPart") and o.Name==name then src=o end end
  assert(src,"missing "..name)
  local want=Vector3.new(sx,sz,sy)/M
  local ratio=src.Size/want
  assert(math.max(ratio.X,ratio.Y,ratio.Z)/math.min(ratio.X,ratio.Y,ratio.Z)<1.05,name.." has other proportions")
  local p=src:Clone()
  p:ClearAllChildren()
  p.Size=want
  p.CFrame=CFrame.new(at(tonumber(x),tonumber(y),tonumber(z)))
  p.Color=Color3.fromHex(name:match("_(%x+)$")) p.TextureID=""
  p.Material=Enum.Material[material] p.Transparency=tonumber(alpha)
  p.Anchored=false p.Massless=true p.CanCollide=false p.CanTouch=false p.CanQuery=false
  p.CollisionFidelity=Enum.CollisionFidelity.Box
  p:SetAttribute("Art",true)
  local side,row=name:match("^Truck([LR])(%a+)_")
  weld(p,if row then rig["Wheel"..(if row=="Front" then "F" else "R")..side] else chassis)
  p.Parent=rig
  found+=1
 end
 for _,p in rig:GetChildren() do if p:IsA("BasePart") and not p:GetAttribute("Art") then p.Anchored=true p.Transparency=1 end end
 rig.PrimaryPart=chassis
 rig.Parent=T
 return found
end

table.insert(out,"TruckBig "..build("TruckBig",storage.QA_TruckBig,[[TruckBar_1D2126=0.46,-3.445,1.835,0.379,0.26241,0.28368,0|SmoothPlastic;TruckLBack_22252A=0.935,2.55,0.48,0.26,0.95943,0.95943,0|SmoothPlastic;TruckLBack_B1BFC5=0.935,2.55,0.48,0.247,0.588,0.588,0|Metal;TruckLFront_22252A=0.935,-2.55,0.48,0.26,0.95943,0.95943,0|SmoothPlastic;TruckLFront_B1BFC5=0.935,-2.55,0.48,0.247,0.588,0.588,0|Metal;TruckPallet1_C8905B=0.0,-0.5,1.2125,0.8,1.2,0.1,0|SmoothPlastic;TruckPallet1_E8BF8C=0.0,-0.5,1.224,0.8,1.2,0.123,0|SmoothPlastic;TruckPallet1_F0CFA0=0.0,-0.5,1.213,0.8,1.2,0.145,0|SmoothPlastic;TruckPallet2_C8905B=0.0,1.35,1.2125,0.8,1.2,0.1,0|SmoothPlastic;TruckPallet2_E8BF8C=0.0,1.35,1.224,0.8,1.2,0.123,0|SmoothPlastic;TruckPallet2_F0CFA0=0.0,1.35,1.213,0.8,1.2,0.145,0|SmoothPlastic;TruckPallet3_C8905B=0.0,3.2,1.2125,0.8,1.2,0.1,0|SmoothPlastic;TruckPallet3_E8BF8C=0.0,3.2,1.224,0.8,1.2,0.123,0|SmoothPlastic;TruckPallet3_F0CFA0=0.0,3.2,1.213,0.8,1.2,0.145,0|SmoothPlastic;TruckRBack_22252A=-0.935,2.55,0.48,0.26,0.95943,0.95943,0|SmoothPlastic;TruckRBack_B1BFC5=-0.935,2.55,0.48,0.247,0.588,0.588,0|Metal;TruckRFront_22252A=-0.935,-2.55,0.48,0.26,0.95943,0.95943,0|SmoothPlastic;TruckRFront_B1BFC5=-0.935,-2.55,0.48,0.247,0.588,0.588,0|Metal;Truck_1D2126=0.0,0.2315,1.5525,2.524,8.707,2.625,0|SmoothPlastic;Truck_343A41=0.0,-0.08,1.665,2.062,8.12,2.41,0|SmoothPlastic;Truck_3855FA=0.0,0.2105,1.8325,2.28,8.53899,2.625,0|SmoothPlastic;Truck_83B4CB=0.0,-3.25395,2.11973,2.23842,1.4559,0.9057,0.75|Glass;Truck_B1BFC5=0.0,0.165,1.675,2.5,8.614,2.47,0|Metal;Truck_CDB78E=0.0,0.22252,1.8825,2.287,8.45496,2.065,0|SmoothPlastic;Truck_F4F8FF=0.0,0.18654,1.0275,1.93,8.64893,1.065,0|Neon;Truck_FCB739=0.0,0.20935,1.66475,2.08,8.6033,2.3395,0|SmoothPlastic;Truck_FF3738=0.0,4.542,0.715,2.098,0.098,0.54,0|SmoothPlastic]],
 {radius=.48,width=.26,track=.935,axle=2.55,top=36,seat={.46,-2.95,1.5},door={1.75,-3.1},hulls={{0.0,0.225,0.77,1.1,8.55,0.54},{0.0,-2.98,1.98,2.26,2.24,1.7},{0.0,1.365,1.09,2.3,6.17,0.1},{0.0,-1.685,2.0,2.18,0.07,1.72},{0.0,4.43,1.355,2.08,0.06,0.43},{0.0,1.365,2.99,2.28,6.23,0.26}}}))
return table.concat(out,"\n")

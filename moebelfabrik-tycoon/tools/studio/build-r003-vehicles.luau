-- Studio Edit. Builds ServerStorage.WM02Templates.RigPickup, RigVan and RigTruck from the ATV rig and the imported
-- meshes of assets/opus/vehicles and assets/opus/truck. The numbers come from the manifests (metres, front is -Y).
-- Insert assets 130517299437668 (OP_Pickup), 114152742736612 (OP_Van) and 100218512006935 (OP_Truck) as
-- ServerStorage.QA_Pickup, QA_Van and QA_Truck first.
local T=game.ServerStorage.WM02Templates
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
  local side,row=name:match("^"..kind.."([LR])(%a+)_")
  weld(p,if row then rig["Wheel"..(if row=="Front" then "F" else "R")..side] else chassis)
  p.Parent=rig
  found+=1
 end
 for _,p in rig:GetChildren() do if p:IsA("BasePart") and not p:GetAttribute("Art") then p.Anchored=true p.Transparency=1 end end
 rig.PrimaryPart=chassis
 rig.Parent=T
 return found
end
local S=game.ServerStorage
build("Pickup",S.QA_Pickup,[[PickupBar_1D2126=0.19198,-0.33085,0.98614,0.32375,0.20154,0.27003,0|SmoothPlastic;PickupLBack_22252A=0.735,1.25,0.34,0.22,0.67959,0.67959,0|SmoothPlastic;PickupLBack_B1BFC5=0.735,1.25,0.34,0.209,0.42,0.42,0|Metal;PickupLFront_22252A=0.735,-1.25,0.34,0.22,0.67959,0.67959,0|SmoothPlastic;PickupLFront_B1BFC5=0.735,-1.25,0.34,0.209,0.42,0.42,0|Metal;PickupRBack_22252A=-0.735,1.25,0.34,0.22,0.67959,0.67959,0|SmoothPlastic;PickupRBack_B1BFC5=-0.735,1.25,0.34,0.209,0.42,0.42,0|Metal;PickupRFront_22252A=-0.735,-1.25,0.34,0.22,0.67959,0.67959,0|SmoothPlastic;PickupRFront_B1BFC5=-0.735,-1.25,0.34,0.209,0.42,0.42,0|Metal;Pickup_1D2126=0.0,0.12092,0.93831,1.74,4.21208,1.37661,0|SmoothPlastic;Pickup_3855FA=0.0,0.1135,1.049,1.624,4.137,1.378,0|SmoothPlastic;Pickup_83B4CB=0.0,-0.08551,1.3239,1.55085,1.39503,0.55457,0.75|Glass;Pickup_B1BFC5=0.0,0.1015,0.7565,1.712,4.211,0.943,0|Metal;Pickup_CDB78E=0.0,0.1575,0.8,1.6206,3.915,0.624,0|SmoothPlastic;Pickup_F4F8FF=0.0,0.10291,0.65425,1.54,4.15818,0.5565,0|Neon;Pickup_FCB739=0.0,0.15668,0.65375,1.54,4.05063,0.1625,0|SmoothPlastic;Pickup_FF3738=0.0,2.174,0.805,1.54,0.016,0.17,0|SmoothPlastic]],
 {radius=.34,width=.22,track=.735,axle=1.25,top=48,seat={.19,.17,.66},door={1.35,-.1},
 hulls={{0,.14,.49,1.08,4.12,.42},{0,-1.36,.88,1.48,1.2,.24},{0,-.06,1.04,1.58,1.4,1.36},{.7775,1.42,.845,.065,1.5,.17},{-.7775,1.42,.845,.065,1.5,.17}}})
build("Van",S.QA_Van,[[VanBar_1D2126=0.22198,-0.37085,1.17114,0.33375,0.20735,0.27817,0|SmoothPlastic;VanLBack_22252A=0.755,1.3,0.31,0.2,0.61963,0.61963,0|SmoothPlastic;VanLBack_B1BFC5=0.755,1.3,0.31,0.19,0.384,0.384,0|Metal;VanLFront_22252A=0.755,-1.3,0.31,0.2,0.61963,0.61963,0|SmoothPlastic;VanLFront_B1BFC5=0.755,-1.3,0.31,0.19,0.384,0.384,0|Metal;VanRBack_22252A=-0.755,1.3,0.31,0.2,0.61963,0.61963,0|SmoothPlastic;VanRBack_B1BFC5=-0.755,1.3,0.31,0.19,0.384,0.384,0|Metal;VanRFront_22252A=-0.755,-1.3,0.31,0.2,0.61963,0.61963,0|SmoothPlastic;VanRFront_B1BFC5=-0.755,-1.3,0.31,0.19,0.384,0.384,0|Metal;Van_1D2126=0.0,0.22169,1.12185,1.78,4.54055,1.70371,0|SmoothPlastic;Van_3855FA=0.0,0.1975,1.251,1.68,4.455,1.782,0|SmoothPlastic;Van_83B4CB=0.0,0.54738,1.48694,1.63805,3.35324,0.92188,0.75|Glass;Van_B1BFC5=0.0,0.20625,1.1825,1.756,4.5485,1.815,0|Metal;Van_CDB78E=0.0,0.26,0.99,1.68359,4.24,0.644,0|SmoothPlastic;Van_F4F8FF=0.0,0.20263,0.7555,1.612,4.47874,0.739,0|Neon;Van_FCB739=0.0,0.25679,0.83,1.612,4.37042,0.29,0|SmoothPlastic;Van_FF3738=0.0,2.434,1.165,1.612,0.016,0.19,0|SmoothPlastic]],
 {radius=.31,width=.2,track=.755,axle=1.3,top=44,seat={.22,.13,.84},door={1.38,-.2},
 hulls={{0,.235,.49,1.1,4.43,.42},{0,-1.475,.95,1.48,1.09,.46},{0,-.23,1.24,1.64,1.4,1.76},{.815,1.445,1.37,.05,1.95,1.3},{-.815,1.445,1.37,.05,1.95,1.3}}})
build("Truck",S.QA_Truck,[[TruckBar_1D2126=0.3,-2.115,1.605,0.359,0.24893,0.26891,0|SmoothPlastic;TruckLBack_22252A=0.86,1.7,0.42,0.22,0.8395,0.8395,0|SmoothPlastic;TruckLBack_B1BFC5=0.86,1.7,0.42,0.209,0.516,0.516,0|Metal;TruckLFront_22252A=0.86,-1.7,0.42,0.22,0.8395,0.8395,0|SmoothPlastic;TruckLFront_B1BFC5=0.86,-1.7,0.42,0.209,0.516,0.516,0|Metal;TruckPallet_C8905B=0,1.65,1.0225,0.8,1.2,0.1,0|SmoothPlastic;TruckPallet_E8BF8C=0,1.65,1.034,0.8,1.2,0.123,0|SmoothPlastic;TruckPallet_F0CFA0=0,1.65,1.023,0.8,1.2,0.145,0|SmoothPlastic;TruckRBack_22252A=-0.86,1.7,0.42,0.22,0.8395,0.8395,0|SmoothPlastic;TruckRBack_B1BFC5=-0.86,1.7,0.42,0.209,0.516,0.516,0|Metal;TruckRFront_22252A=-0.86,-1.7,0.42,0.22,0.8395,0.8395,0|SmoothPlastic;TruckRFront_B1BFC5=-0.86,-1.7,0.42,0.209,0.516,0.516,0|Metal;Truck_1D2126=0,0.25631,1.22865,2.19,6.08738,2.05729,0|SmoothPlastic;Truck_22252A=-0,-0.17848,1.04,0.47,1.07304,0.18,0|SmoothPlastic;Truck_343A41=0.7575,-0.26,0.64,0.395,0.72,0.36,0|SmoothPlastic;Truck_3855FA=0,0.16556,1.445,1.97,5.78689,2.01,0|SmoothPlastic;Truck_83B4CB=0,-1.85851,1.78767,1.84888,1.56501,0.81101,0.75|Glass;Truck_B1BFC5=0,0.2445,1.20275,2.166,6.101,1.6505,0|Metal;Truck_CDB78E=0,0.19431,1.336,1.977,5.85139,0.808,0|SmoothPlastic;Truck_F4F8FF=0,0.20792,0.8925,1.92,5.96216,0.875,0|Neon;Truck_FCB739=0,0.25659,1.53375,1.92,5.86482,1.8175,0|SmoothPlastic;Truck_FF3738=0,1.195,1.29225,1.92,4.196,1.0195,0|SmoothPlastic]],
 {radius=.42,width=.22,track=.86,axle=1.7,top=40,seat={.3,-1.62,1.27},door={1.58,-1.8},
 hulls={{0,.24,.675,1.04,5.92,.45},{0,-1.9,1.685,1.86,1.72,1.51},{0,1.095,.925,2,4.09,.05},{0,-.92,1.475,1.9,.06,1.05},{.97,1.095,1.105,.06,4.09,.31},{-.97,1.095,1.105,.06,4.09,.31},{0,3.255,.9,1.56,.09,.7}}})
S.QA_Pickup:Destroy() S.QA_Van:Destroy() S.QA_Truck:Destroy()

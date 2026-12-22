-- WM-02: vehicles and visible goods. Reuses the physical chassis and steerable axles, parked until the owner sits.
local templates=game.ServerStorage.WM02Templates
local M=require(script.Parent.Economy)
local V={}
-- Stage to template. Stools, cartons and supplies stand on their base, one per unit.
local art={Geschliffen="Sanded",Rohhocker="Stool",Fertig="StoolPaint",Karton="Carton",Schrauben="Screws",Lack="Lacquer",Verpackung="Wrap",
 TischBausatz="TableKit",TischGeschliffen="TableSanded",Rohtisch="Table",TischFertig="TablePaint",TischKarton="TableCarton",Leerpalette="Pallet",
 StuhlBausatz="ChairKit",StuhlGeschliffen="ChairSanded",Rohstuhl="Chair",StuhlFertig="ChairPaint",StuhlKarton="ChairCarton"}
local flat={Sanded=true,ChairKit=true,ChairSanded=true,TableKit=true,TableSanded=true}
-- Hand stations: mesh prefix, centre and where the figure stands (assets/opus/line-a, line-b).
-- The chair line uses the same stations, moved by shift.
V.shift={1.5,10}
-- Top of the frames under both pallets.
V.PALLET_IN,V.PALLET_OUT=.302,.022
local parts={PalletIn="PalletIn",PalletOut="TablePack"}
V.line={
 Saw={x=-36,y=-6,stand={-36.88,-6.7}},
 Sand={art="Sand0",x=-31.95,y=-6,stand={-31.81,-6.6}},
 Assemble={art="Asm0",x=-27.9,y=-6,stand={-27.75,-6.72}},
 Paint={art="Paint0",x=-23.85,y=-6,stand={-23.85,-6.7}},
 Pack={art="Pack0",x=-19.8,y=-6,stand={-19.8,-6.7}},
}
local spots={}
for i,id in M.order do
 local a=V.line[id]
 V.line[M.chairs[i]]={art=a.art,base=id,x=a.x+V.shift[1],y=a.y+V.shift[2],stand={a.stand[1]+V.shift[1],a.stand[2]+V.shift[2]}}
end
for id,a in V.line do
 spots[M.stations[id].work]={a.x,1.013,a.y}
 spots[M.stations[id].out]={a.x+1.85,.853,a.y}
end
-- Automatic line (assets/opus/auto): mesh prefix of each purchase, prompts and package places in plot metres.
V.art={TableSaw="TSaw0",TableSand="TSand0",TableAssemble="TAsm0",TablePaint="TPaint0",TablePack="TPack0",TablePallet="TPallet0",
 TableSaw2="TSaw1",TableSand2="TSand1",TableAssemble2="TAsm1",TablePaint2="TPaint1",TablePack2="TPack1",
 PalletIn="TIn0",TableLink="TLink0",Office="TOffice0"}
V.auto={Feed={-2.9,8.8},PalletOut={-3.1,12.2},TablePallet={-3.1,14.3}}
V.lineOrder={"PalletOut","TablePallet","TablePack","TablePaint","TableAssemble","TableSand","TableSaw","Feed"}
local BELT=.984
local floors={TableBelt1={-33,BELT,12.2},TableBelt2={-6.6,BELT,12.2},TableLink={-15.2,2.684,11}}
for i=1,4 do floors["Feed"..i]={-7.2+i*.8,BELT,8.8} end
for i,id in M.auto do
 local x=-12.5-4.5*(i-1)
 V.auto[id]={x,7.3}
 floors[M.stations[id].work]={x,BELT,8.8}
 floors[M.stations[id].out]={x-(if i==5 then 2.5 else 2.25),BELT,8.8}
end
-- Pallets: centre and floor height. Four large packages a layer.
local stacks={PalletIn={-4.8,6.9,V.PALLET_IN,.2},PalletOut={-4.7,12.2,V.PALLET_OUT,.43}}
-- Parking places in the yard, plot metres and heading. Package places relative to the vehicle in metres:
-- across, height above the ground, along (rear is positive), from the manifests in assets/opus/vehicles.
V.park={Quad={-19,-15,math.pi},Pickup={-30.5,-37.9,0},Van={-24.5,-37.9,0},Truck={-.6,.5,0}}
-- Widest package in one truck slot.
local TRUCK=.43
local beds={Pickup={height=.56,slots={}},Van={height=.53,yaw=math.pi/2,slots={}},Truck={height=.64,slots={}}}
for _,y in {.985,1.425,1.865} do
 for _,x in {-.23,.23} do table.insert(beds.Pickup.slots,{x,.705,y}) end
end
for _,y in {.755,1.625} do
 for _,x in {-.44,0,.44} do
  table.insert(beds.Van.slots,{x,.708,y}) table.insert(beds.Van.slots,{x,.708,y+.435})
 end
end
for _,h in {1.098,1.708} do
 for _,y in {1.04,1.65,2.26} do
  for _,x in {-.67,-.23,.23,.67} do table.insert(beds.Truck.slots,{x,h,y}) end
 end
end
-- Hall shelf against the left wall, front towards the hall. Waist height fills first.
local rack=CFrame.new(-38.3/.28,.03/.28,1.5/.28)*CFrame.Angles(0,math.pi/2,0)
local levels={1,2,0,3}
V.SHELF2=1.8 -- the second shelf stands this far behind the first
local function carry(p,root)
 p.Massless=true p.CanCollide=false p.CanTouch=false p.CanQuery=false
 p.Anchored=false
 -- A Weld follows when the figure or vehicle is placed somewhere else.
 local w=Instance.new("Weld")
 w.Part0=root w.Part1=p w.C0=root.CFrame:ToObjectSpace(p.CFrame) w.Parent=p
end
local function weld(p,root)
 p.Massless=true p.CanCollide=false p.CanTouch=false p.CanQuery=false
 p.Anchored=false
 local w=Instance.new("WeldConstraint")
 w.Part0=root w.Part1=p w.Parent=p
end
function V.spawn(player,plot,parent,kind)
 -- Pickup and van are complete templates, the ATV gets the art of its plot.
 local rig=(if kind=="Quad" then templates.Rig else templates["Rig"..kind]):Clone()
 rig.Name=kind
 rig:SetAttribute("Owner",player.UserId)
 local seat=rig.Seat
 local chassis=rig.Chassis
 for _,p in rig:GetDescendants() do
  if p:IsA("BasePart") then
   if not p:GetAttribute("Art") then p.Transparency=1 end
   p.Anchored=not p:GetAttribute("Art")
  end
 end
 rig:SetAttribute("TestThrottle",nil)
 rig:SetAttribute("TestSteer",nil)
 local place=V.park[kind]
 local start=plot:GetPivot()*CFrame.new(place[1]/.28,.25+(rig:GetAttribute("Height") or 1.785714),-place[2]/.28)*CFrame.Angles(0,place[3],0)
 rig:PivotTo(start)
 for _,src in if kind=="Quad" then templates[plot.Name]:GetChildren() else {} do
  if not src.Name:find("_ATV") then continue end
  local p=src:Clone()
  local side,axle=p.Name:match("_ATV([LR])(%a+)_")
  local root=chassis
  if side and not p.Name:find("Bumper") then
   -- The driver faces local south. Attach each tyre to its closest axle.
   local best=math.huge
   for _,wheel in {rig.WheelFL,rig.WheelFR,rig.WheelRL,rig.WheelRR} do
    local dist=(wheel.Position-p.Position).Magnitude
    if dist<best then best=dist root=wheel end
   end
   p.CFrame=p.CFrame+(root.Position-p.Position)
  end
  weld(p,root)
  p.Parent=rig
 end
 local prompt=seat.DrivePrompt
 local L=require(game.ReplicatedFirst.WMText)
 prompt.AutoLocalize=false
 prompt.ActionText=L.text(player:GetAttribute("WMLanguage"),"ride")
 prompt.ObjectText=if kind=="Quad" then "Quad" else L.text(player:GetAttribute("WMLanguage"),kind)
 prompt.MaxActivationDistance=9
 prompt.RequiresLineOfSight=false
 prompt.KeyboardKeyCode=Enum.KeyCode.F
 seat.CanTouch=false
 seat.Disabled=false
 prompt.Triggered:Connect(function(p)
  if p~=player or seat.Occupant then return end
  local char=p.Character
  local body=char and char:FindFirstChild("HumanoidRootPart")
  local hum=char and char:FindFirstChildOfClass("Humanoid")
  if hum and hum.Health>0 and body and (body.Position-seat.Position).Magnitude<10 then seat:Sit(hum) end
 end)
 local function park(value)
  for _,p in rig:GetDescendants() do
   if p:IsA("BasePart") and not p.Name:find("_ATV") and not p:GetAttribute("Art") then
    p.AssemblyLinearVelocity=Vector3.zero
    p.AssemblyAngularVelocity=Vector3.zero
    p.Anchored=value
   end
  end
  if not value then
   for _,p in {chassis,rig.WheelFL,rig.WheelFR,rig.WheelRL,rig.WheelRR} do
    if p:CanSetNetworkOwnership() then p:SetNetworkOwner(player) end
   end
  end
 end
 local driver
 seat:GetPropertyChangedSignal("Occupant"):Connect(function()
  local hum=seat.Occupant
  if hum and hum.Parent~=player.Character then hum.Sit=false return end
  -- Out of a closed cab next to the driver's door.
  local door=rig:GetAttribute("Door")
  local body=not hum and door and driver and driver:FindFirstChild("HumanoidRootPart")
  if body then body.CFrame=chassis.CFrame*CFrame.new(door) end
  driver=hum and hum.Parent
  prompt.Enabled=not hum
  park(hum==nil)
 end)
 rig.Parent=parent
 local connection=game:GetService("RunService").Heartbeat:Connect(function()
  if not seat.Occupant then return end
  V.drive(rig,seat.ThrottleFloat,seat.SteerFloat)
 end)
 rig.Destroying:Connect(function() connection:Disconnect() end)
 return rig
end
function V.drive(rig,throttle,steer)
 local joints=rig.Constraints
 local speed=rig.Seat.AssemblyLinearVelocity.Magnitude
 local turn=math.clamp(math.abs(steer),0,1)
 -- Same road speed for every wheel size, heavier vehicles are a little slower.
 local radius=rig:GetAttribute("Radius") or 1
 local limit=((rig:GetAttribute("Top") or 48)-22*math.min(1,turn*2))/radius
 local spin=-throttle*(if throttle>=0 then limit else 10/radius)
 local angle=-steer*(rig:GetAttribute("Steer") or 32)/(1+1.6*(speed/40)^2)
 joints.DriveRL.AngularVelocity=spin joints.DriveRR.AngularVelocity=spin
 joints.SteerFL.TargetAngle=angle joints.SteerFR.TargetAngle=angle
end
-- Height of a package on the truck in metres. The upper layer rests on what lies below it.
local heights={}
local function tall(b)
 local new=art[M.stage(b)]
 local kind=new or if b.stage=="Bausatz" then "Boards" elseif M.units(b)==1 then "Small" else "Large"
 if not heights[kind] then
  local cargo=templates.Cargo
  local base=if new then cargo:GetAttribute(kind).Y else (if kind=="Boards" then cargo:GetAttribute(kind) else cargo[kind.."_Oak"].Position).Y-.3
  local top=base
  for _,o in cargo:GetChildren() do
   if o.Name:match("^"..kind.."_") then
    local cf,size=o.CFrame,o.Size*.5
    top=math.max(top,cf.Y+math.abs(cf.RightVector.Y)*size.X+math.abs(cf.UpVector.Y)*size.Y+math.abs(cf.LookVector.Y)*size.Z)
   end
  end
  local scale=if new and not flat[new] then math.min(1,TRUCK/.28/cargo:GetAttribute(new.."Width")) else 1
  heights[kind]=(top-base)*scale*.28
 end
 return heights[kind]
end
-- Shows every package at its place. Only packages that moved or changed are rebuilt.
function V.display(s,all)
 local group=s.folder:FindFirstChild("Goods")
 if not group then
  group=Instance.new("Model")
  group.Name="Goods"
  group.Parent=s.folder
  s.shown={} s.pallets={}
 end
 local char=s.player.Character
 for id,old in s.shown do
  if all or not s.data.profile.batches[id] then old.model:Destroy() s.shown[id]=nil end
 end
 for id,b in s.data.profile.batches do
  local slot=b.locationId
  local spot=spots[slot]
  local vehicle,pair,side=slot:match("^(%a+)(%d+)_(%d)$")
  local bed=beds[vehicle]
  local worker=slot:match("^Crew(%a+)$")
  local anchor
  if slot:sub(1,4)=="Hand" then anchor=char and char:FindFirstChild("HumanoidRootPart")
  elseif worker then anchor=s.crew[worker] and s.crew[worker].root
  elseif bed then anchor=s.rigs[vehicle] and s.rigs[vehicle].Chassis
  elseif slot:sub(1,4)=="Rack" then anchor=s.rigs.Quad and s.rigs.Quad.Chassis end
  local rise=0
  if vehicle=="Truck" and tonumber(pair)>6 then
   local under="^Truck"..(tonumber(pair)-6).."_"
   for _,other in s.data.profile.batches do if other.locationId:find(under) then rise=math.max(rise,tall(other)) end end
  end
  local key=M.stage(b).."|"..slot.."|"..rise
  local old=s.shown[id]
  if old and old.key==key and old.anchor==anchor then continue end
  if old then old.model:Destroy() s.shown[id]=nil end
  local floor,stack=floors[slot],stacks[vehicle]
  local placed=spot or floor or stack or vehicle=="Shelf"
  if not anchor and not placed then continue end
  local small=M.units(b)==1
  local kind=if small then "Small" else "Large"
  local origin=templates.Cargo[kind.."_Oak"].Position
  -- Sawn goods use the board stack. A normal package holds boards of half the length.
  local scale=Vector3.one
  local copies={0}
  local new=art[M.stage(b)]
  if new then
   kind=new
   origin=templates.Cargo:GetAttribute(new)+Vector3.new(0,.084/.28,0)
   if flat[new] then
    if small then scale=Vector3.new(.48,1,1) end
   else
    -- Full size on a station, sized to a package slot everywhere else.
    if not spot then
     local width=templates.Cargo:GetAttribute(new.."Width")
     scale=Vector3.one*math.min(1,(if vehicle=="Truck" then TRUCK else .29)/.28/width)
     origin-=Vector3.new(0,.084/.28*(1-1/scale.Y),0)
    end
    if not small and not spot then copies=if bed then {-.22,.22} else {-.16,.16}
    elseif not small and slot:find("Out") then copies={-.595,.595} end
   end
  elseif b.stage=="Bausatz" then
   kind="Boards" origin=templates.Cargo:GetAttribute("Boards")
   if small then scale=Vector3.new(.48,1,1) end
  end
  local offset=if small then (if slot:sub(-1)=="2" then .16 else -.16) else 0
  local cf
  if spot then
   cf=s.plot:GetPivot()*CFrame.new(spot[1]/.28,spot[2]/.28,-spot[3]/.28)
  elseif floor then
   cf=s.plot:GetPivot()*CFrame.new(floor[1]/.28,floor[2]/.28,-floor[3]/.28)
  elseif stack then
   local n=tonumber(pair)-1
   cf=s.plot:GetPivot()*CFrame.new((stack[1]+(n%2-.5)*.61+offset)/.28,(stack[3]+.145+.084+n//4*stack[4])/.28,-(stack[2]+(n//2%2-.5)*.4)/.28)
  elseif vehicle=="Shelf" then
   local n=tonumber(pair)-1
   local second=n>7
   n%=8
   cf=s.plot:GetPivot()*(if second then CFrame.new(0,0,-V.SHELF2/.28) else CFrame.identity)*rack*CFrame.new(((n%2-.5)*.76+offset)/.28,(.243+.53*levels[n//2+1])/.28,0)
  elseif bed then
   local n=(tonumber(pair)-1)*2+1
   local a,c=bed.slots[n],bed.slots[n+1]
   local x,y=(a[1]+c[1])*.5,(a[3]+c[3])*.5
   if small then
    local own=if side=="2" then c else a
    x,y=own[1],own[3]
   end
   cf=anchor.CFrame*CFrame.new(x/.28,((if vehicle=="Truck" then 1.098+rise else a[2])-bed.height+.084)/.28,y/.28)*CFrame.Angles(0,bed.yaw or 0,0)
  elseif slot:sub(1,4)=="Rack" then
   cf=anchor.CFrame*CFrame.new(offset/.28,.35/.28,.735/.28)
  else
   cf=anchor.CFrame*CFrame.new(offset/.28,.45,-1.7)
  end
  local model=Instance.new("Model")
  model.Name=id
  -- OP01Motion knows how a package travels to this place.
  model:SetAttribute("Slot",slot)
  for _,src in templates.Cargo:GetChildren() do
   if src.Name:match("^"..kind.."_") then
    for i,shift in copies do
     local p=src:Clone()
     if i>1 then p.Name..="_"..i end
     p:SetAttribute("Batch",id)
     p.Size*=scale
     p.CFrame=cf*CFrame.new((src.Position-origin)*scale+Vector3.new(shift/.28,0,0))*src.CFrame.Rotation
     if anchor then carry(p,anchor) end
     p.Parent=model
    end
   end
  end
  model.Parent=group
  s.shown[id]={key=key,anchor=anchor,model=model}
 end
 for name,at in stacks do
  local on=s.data.built[parts[name]] and M.used(s.data,name)>0
  local old=s.pallets[name]
  if on and not old then
   local model=Instance.new("Model")
   model.Name=name
   local origin=templates.Cargo:GetAttribute("Pallet")
   for _,src in templates.Cargo:GetChildren() do
    if src.Name:match("^Pallet_") then
     local p=src:Clone()
     p.CFrame=s.plot:GetPivot()*CFrame.new(at[1]/.28,at[3]/.28,-at[2]/.28)*CFrame.new(src.Position-origin)*src.CFrame.Rotation
     p.Parent=model
    end
   end
   model.Parent=group
   s.pallets[name]=model
  elseif old and not on then old:Destroy() s.pallets[name]=nil end
 end
 local truck=s.rigs.Truck
 if truck then
  local loaded=false
  for _,b in s.data.profile.batches do if b.locationId:find("^Truck") then loaded=true break end end
  if truck:GetAttribute("Loaded")~=loaded then
   truck:SetAttribute("Loaded",loaded)
   for _,p in truck:GetChildren() do if p.Name:find("^TruckPallet_") then p.Transparency=if loaded then 0 else 1 end end
  end
 end
end
return V

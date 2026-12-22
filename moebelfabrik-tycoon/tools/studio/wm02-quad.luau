-- WM-02: vehicles and visible goods. Reuses the physical chassis and steerable axles, parked until the owner sits.
local templates=game.ServerStorage.WM02Templates
local M=require(script.Parent.Economy)
local V={}
-- Stage to template. Stools, cartons and supplies stand on their base, one per unit.
local art={Geschliffen="Sanded",Rohhocker="Stool",Fertig="StoolPaint",Karton="Carton",Schrauben="Screws",Lack="Lacquer",Verpackung="Wrap",
 TischBausatz="TableKit",TischGeschliffen="TableSanded",Rohtisch="Table",TischFertig="TablePaint",TischKarton="TableCarton",Leerpalette="Pallet",
 SchrankBausatz="ClosetKit",SchrankGeschliffen="ClosetSanded",Rohschrank="Closet",SchrankFertig="ClosetPaint",SchrankKarton="ClosetCarton",
 StuhlBausatz="ChairKit",StuhlGeschliffen="ChairSanded",Rohstuhl="Chair",StuhlFertig="ChairPaint",StuhlKarton="ChairCarton"}
local flat={Sanded=true,ChairKit=true,ChairSanded=true,TableKit=true,TableSanded=true,ClosetKit=true,ClosetSanded=true}
-- Hand stations: mesh prefix, centre and where the figure stands (assets/opus/line-a, line-b).
-- The chair line uses the same stations, moved by shift.
V.shift={1.5,10}
-- Top of the frames under both pallets.
V.PALLET_IN,V.PALLET_OUT=.302,.022
-- The closet line is the table line with the same meshes, moved into the second hall.
V.hall={43,23.2}
local HX,HY=V.hall[1],V.hall[2]
local parts={PalletIn="PalletIn",PalletOut="TablePack",ClosetIn="ClosetIn",ClosetOut="ClosetPack",WoodRack="WoodRack"}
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
 PalletIn="TIn0",TableLink="TLink0",Office="TOffice0",ClosetIn="TIn0",HallShelf="H2Shelf",WoodRack="H2Rack",Office2="TOffice1"}
-- Purchases whose meshes are drawn in the first hall and stand in the second one.
V.moved={ClosetIn=true,ClosetPallet=true}
V.auto={Feed={-2.9,8.8},PalletOut={-3.1,12.2},TablePallet={-3.1,14.3},HallShelf={5.35,25}}
-- Per line of M.lines, from the finished goods back to the wood.
V.lineOrder={{"PalletOut","TablePallet","TablePack","TablePaint","TableAssemble","TableSand","TableSaw","Feed"},
 {"ClosetOut","ClosetPallet","ClosetPack","ClosetPaint","ClosetAssemble","ClosetSand","ClosetSaw","ClosetFeed"}}
local BELT=.984
local floors={TableBelt1={-33,BELT,12.2},TableBelt2={-6.6,BELT,12.2},TableLink={-15.2,2.684,11}}
for i=1,4 do floors["Feed"..i]={-7.2+i*.8,BELT,8.8} end
for i,id in M.auto do
 local x=-12.5-4.5*(i-1)
 V.auto[id]={x,7.3}
 floors[M.stations[id].work]={x,BELT,8.8}
 floors[M.stations[id].out]={x-(if i==5 then 2.5 else 2.25),BELT,8.8}
 local own=M.closet[i]
 V.art[own]=V.art[id] V.art[own.."2"]=V.art[id.."2"]
 V.moved[own]=true V.moved[own.."2"]=true
 for from,to in {[M.stations[id].work]=M.stations[own].work,[M.stations[id].out]=M.stations[own].out} do
  floors[to]={floors[from][1]+HX,BELT,8.8+HY}
 end
end
V.art.ClosetPallet=V.art.TablePallet
for from,to in {TableBelt1="ClosetBelt1",TableBelt2="ClosetBelt2",Feed1="ClosetFeed1",Feed2="ClosetFeed2",Feed3="ClosetFeed3",Feed4="ClosetFeed4"} do
 floors[to]={floors[from][1]+HX,floors[from][2],floors[from][3]+HY}
end
for i,id in V.lineOrder[1] do V.auto[V.lineOrder[2][i]]={V.auto[id][1]+HX,V.auto[id][2]+HY} end
-- Pallets: height below the pallet, height of a layer and the centres. Four large packages a layer, twelve pairs a pallet.
local stacks={PalletIn={z=V.PALLET_IN,layer=.2,at={{-4.8,6.9}}},PalletOut={z=V.PALLET_OUT,layer=.43,at={{-4.7,12.2}}},
 ClosetIn={z=V.PALLET_IN,layer=.2,at={{HX-4.8,HY+6.9}}},ClosetOut={z=V.PALLET_OUT,layer=.41,at={{HX-4.7,HY+12.2}}},
 WoodRack={z=.6,layer=.2,at={{37.2,22.6},{37.2,23.5},{37.2,24.4}}}}
V.stacks=stacks
-- Parking places in the yard, plot metres and heading. Package places relative to the vehicle in metres:
-- across, height above the ground, along (rear is positive), from the manifests in assets/opus/vehicles.
V.park={Quad={-19,-15,math.pi},Pickup={-30.5,-37.9,0},Van={-24.5,-37.9,0},Truck={-.6,.5,0},TruckBig={45.1,22,0}}
-- Widest package in one truck slot.
local TRUCK=.43
-- rows is the number of pairs in one layer of a truck, layers the number of layers, floor the lowest one.
local beds={Pickup={height=.56,slots={}},Van={height=.53,yaw=math.pi/2,slots={}},
 Truck={height=.64,slots={},rows=6,layers=2,floor=1.098,width=TRUCK,copy=.22},
 TruckBig={height=.70,yaw=math.pi/2,slots={},rows=4,layers=3,floor=1.288,width=.29,copy=.15}}
-- Middle of the three pallets on the big truck, metres behind its centre, and the underside of a pallet.
V.bigPallets={-.5,1.35,3.2}
V.BIG_PALLET=1.0675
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
for _,y in V.bigPallets do
 for _=1,3 do
  for _,row in {-.3,.3} do
   for _,x in {-.207,.207} do
    table.insert(beds.TruckBig.slots,{x,1.288,y+row-.15}) table.insert(beds.TruckBig.slots,{x,1.288,y+row+.15})
   end
  end
 end
end
-- Hall shelf against the left wall, front towards the hall. Waist height fills first.
local rack2=CFrame.new(4.75/.28,.03/.28,-24.1/.28)*CFrame.Angles(0,math.pi/2,0)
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
-- Parking place of a vehicle, for the centre of its chassis.
function V.place(plot,kind,rig)
 local place=V.park[kind]
 return plot:GetPivot()*CFrame.new(place[1]/.28,.25+(rig:GetAttribute("Height") or 1.785714),-place[2]/.28)*CFrame.Angles(0,place[3],0)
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
 rig:PivotTo(V.place(plot,kind,rig))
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
local function tall(b,width)
 local new=art[M.stage(b)]
 local kind=new or if b.stage=="Bausatz" then "Boards" elseif M.units(b)==1 then "Small" else "Large"
 local key=kind..width
 if not heights[key] then
  local cargo=templates.Cargo
  local base=if new then cargo:GetAttribute(kind).Y else (if kind=="Boards" then cargo:GetAttribute(kind) else cargo[kind.."_Oak"].Position).Y-.3
  local top=base
  for _,o in cargo:GetChildren() do
   if o.Name:match("^"..kind.."_") then
    local cf,size=o.CFrame,o.Size*.5
    top=math.max(top,cf.Y+math.abs(cf.RightVector.Y)*size.X+math.abs(cf.UpVector.Y)*size.Y+math.abs(cf.LookVector.Y)*size.Z)
   end
  end
  local scale=if new and not flat[new] then math.min(1,width/.28/cargo:GetAttribute(new.."Width")) else 1
  heights[key]=(top-base)*scale*.28
 end
 return heights[key]
end
-- Where package number n of a pallet lies, metres across, up and along from the middle of its underside.
local function onPallet(n,offset,layer)
 return (n%2-.5)*.61+offset,.145+.084+n//4*layer,(n//2%2-.5)*.4
end
local function pallet(s,name,cf,root)
 local model=Instance.new("Model")
 model.Name=name
 local origin=templates.Cargo:GetAttribute("Pallet")
 for _,src in templates.Cargo:GetChildren() do
  if src.Name:match("^Pallet_") then
   local p=src:Clone()
   p.CFrame=cf*CFrame.new(src.Position-origin)*src.CFrame.Rotation
   if root then carry(p,root) end
   p.Parent=model
  end
 end
 model.Parent=s.folder.Goods
 return model
end
-- Shows every package at its place. Only packages that moved or changed are rebuilt.
-- s.lift.load holds the packages on the fork: they are still booked at their old place.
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
 local fork=s.lift and s.lift.load
 -- Highest package per pair on a truck, and the pallets in use.
 local high,used={},{}
 for id,b in s.data.profile.batches do
  if fork and fork[id] then continue end
  local name,pair=b.locationId:match("^(%a+)(%d+)_%d$")
  if not name then continue end
  local bed=beds[name]
  if bed and bed.rows then high[name..pair]=math.max(high[name..pair] or 0,tall(b,bed.width)) end
  if stacks[name] or bed then used[name..(tonumber(pair)-1)//12+1]=true end
 end
 for id,b in s.data.profile.batches do
  local slot=b.locationId
  local lifted=fork and fork[id]
  -- On the fork the place counts within the pallet.
  if lifted then slot="Fork"..(lifted-1)//2+1 .."_"..(lifted-1)%2+1 end
  local spot=spots[slot]
  local vehicle,pair,side=slot:match("^(%a+)(%d+)_(%d)$")
  local bed=beds[vehicle]
  local worker=slot:match("^Crew(%a+)$")
  local anchor
  if lifted then anchor=s.lift.holder
  elseif slot:sub(1,4)=="Hand" then anchor=char and char:FindFirstChild("HumanoidRootPart")
  elseif worker then anchor=s.crew[worker] and s.crew[worker].root
  elseif bed then anchor=s.rigs[vehicle] and s.rigs[vehicle].Chassis
  elseif slot:sub(1,4)=="Rack" then anchor=s.rigs.Quad and s.rigs.Quad.Chassis end
  local rise=0
  if bed and bed.rows then
   local layer=(tonumber(pair)-1)%(bed.rows*bed.layers)//bed.rows
   for i=1,layer do rise+=high[vehicle..tonumber(pair)-i*bed.rows] or 0 end
  end
  local key=M.stage(b).."|"..slot.."|"..rise
  local old=s.shown[id]
  if old and old.key==key and old.anchor==anchor then continue end
  if old then old.model:Destroy() s.shown[id]=nil end
  local floor,stack=floors[slot],stacks[vehicle]
  local placed=spot or floor or stack or vehicle=="Shelf" or vehicle=="HallShelf"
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
     scale=Vector3.one*math.min(1,(if bed and bed.rows then bed.width else .29)/.28/width)
     origin-=Vector3.new(0,.084/.28*(1-1/scale.Y),0)
    end
    if not small and not spot then copies=if bed then {-(bed.copy or .22),bed.copy or .22} else {-.16,.16}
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
   local x,z,y=onPallet(n%12,offset,stack.layer)
   local at=stack.at[n//12+1]
   cf=s.plot:GetPivot()*CFrame.new((at[1]+x)/.28,(stack.z+z)/.28,-(at[2]+y)/.28)
  elseif lifted then
   -- The holder looks along the fork, the long side of a pallet lies along it.
   local x,z,y=onPallet(tonumber(pair)-1,offset,if M.stage(b)=="Holzpaket" then .2 else .41)
   cf=anchor.CFrame*CFrame.Angles(0,-math.pi/2,0)*CFrame.new(x/.28,z/.28,-y/.28)
  elseif vehicle=="Shelf" or vehicle=="HallShelf" then
   local n=tonumber(pair)-1
   local second=n>7
   n%=8
   cf=s.plot:GetPivot()*(if second then CFrame.new(0,0,-V.SHELF2/.28) else CFrame.identity)*(if vehicle=="Shelf" then rack else rack2)*CFrame.new(((n%2-.5)*.76+offset)/.28,(.243+.53*levels[n//2+1])/.28,0)
  elseif bed then
   local n=(tonumber(pair)-1)*2+1
   local a,c=bed.slots[n],bed.slots[n+1]
   local x,y=(a[1]+c[1])*.5,(a[3]+c[3])*.5
   if small then
    local own=if side=="2" then c else a
    x,y=own[1],own[3]
   end
   cf=anchor.CFrame*CFrame.new(x/.28,((if bed.rows then bed.floor+rise else a[2])-bed.height+.084)/.28,y/.28)*CFrame.Angles(0,bed.yaw or 0,0)
  elseif worker=="Porter" then
   cf=anchor.CFrame*s.crew.Porter.bed*CFrame.new(0,.084/.28,0)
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
 for name,stack in stacks do
  for i,at in stack.at do
   local key=name..i
   local on=s.data.built[parts[name]] and used[key]
   local old=s.pallets[key]
   if on and not old then
    s.pallets[key]=pallet(s,name..("ABC"):sub(i,i),s.plot:GetPivot()*CFrame.new(at[1]/.28,stack.z/.28,-at[2]/.28))
   elseif old and not on then old:Destroy() s.pallets[key]=nil end
  end
 end
 if fork and not s.pallets.Fork then s.pallets.Fork=pallet(s,"Fork",s.lift.holder.CFrame*CFrame.Angles(0,-math.pi/2,0),s.lift.holder)
 elseif not fork and s.pallets.Fork then s.pallets.Fork:Destroy() s.pallets.Fork=nil end
 -- The pallets of the trucks are part of their models.
 for name,groups in {Truck={"^TruckPallet_"},TruckBig={"^TruckPallet1_","^TruckPallet2_","^TruckPallet3_"}} do
  local rig=s.rigs[name]
  for i,pattern in if rig then groups else {} do
   local on=used[name..i]==true
   if rig:GetAttribute("Loaded"..i)==on then continue end
   rig:SetAttribute("Loaded"..i,on)
   for _,p in rig:GetChildren() do if p.Name:find(pattern) then p.Transparency=if on then 0 else 1 end end
  end
 end
end
return V

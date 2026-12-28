-- WM-02: vehicles and visible goods. Reuses the physical chassis and steerable axles, parked until the owner sits.
local templates=game.ServerStorage.WM02Templates
local M=require(script.Parent.Economy)
local R=require(game.ReplicatedFirst.WMRigs)
local Yard=require(game.ReplicatedFirst.WMYard)
local V={}
-- Stage to template. Stools, cartons and supplies stand on their base, one per unit.
local art={Geschliffen="Sanded",Rohhocker="Stool",Fertig="StoolPaint",Karton="Carton",Schrauben="Screws",Lack="Lacquer",Verpackung="Wrap",
 TischBausatz="TableKit",TischGeschliffen="TableSanded",Rohtisch="Table",TischFertig="TablePaint",TischKarton="TableCarton",Leerpalette="Pallet",
 SchrankBausatz="ClosetKit",SchrankGeschliffen="ClosetSanded",Rohschrank="Closet",SchrankFertig="ClosetPaint",SchrankKarton="ClosetCarton",
 SofaBausatz="SofaKit",SofaGeschliffen="SofaSanded",Rohsofa="Sofa",SofaFertig="SofaPaint",SofaKarton="SofaCarton",
 VitrineBausatz="VitrineKit",VitrineGeschliffen="VitrineSanded",Rohvitrine="Vitrine",VitrineFertig="VitrinePaint",VitrineKarton="VitrineCarton",
 BettBausatz="BedKit",BettGeschliffen="BedSanded",Rohbett="Bed",BettFertig="BedPaint",BettKarton="BedCarton",
 KommodeBausatz="DresserKit",KommodeGeschliffen="DresserSanded",Rohkommode="Dresser",KommodeFertig="DresserPaint",KommodeKarton="DresserCarton",
 StuhlBausatz="ChairKit",StuhlGeschliffen="ChairSanded",Rohstuhl="Chair",StuhlFertig="ChairPaint",StuhlKarton="ChairCarton"}
-- Luxury cartons, and the unpacked piece the store shows.
for kind,stage in M.luxuryOf do art[stage]=kind.."LuxCarton" art["Show"..kind]=kind.."Lux" end
local flat={Sanded=true,ChairKit=true,ChairSanded=true,TableKit=true,TableSanded=true,ClosetKit=true,ClosetSanded=true,SofaKit=true,SofaSanded=true,VitrineKit=true,VitrineSanded=true,
 BedKit=true,BedSanded=true,DresserKit=true,DresserSanded=true}
-- Hand stations: mesh prefix, centre and where the figure stands (assets/opus/line-a, line-b).
-- The chair line uses the same stations, moved by shift.
V.shift={1.5,10}
-- Top of the frames under both pallets.
V.PALLET_IN,V.PALLET_OUT=.302,.022
-- The other lines are the table line with the same meshes, moved into the other halls. halls moves the building,
-- hall4 is the way from the third to the fourth hall.
V.lines={Closet={43,23.2},Sofa={0,23.2},Vitrine={0,14.4},Bed={43,-3.8},Dresser={43,-12.6}}
V.halls=-43
V.hall4={43,-27}
local parts={PalletIn="PalletIn",PalletOut="TablePack",ClosetIn="ClosetIn",ClosetOut="ClosetPack",WoodRack="WoodRack",
 SofaIn="SofaIn",SofaOut="SofaPack",VitrineIn="VitrineIn",VitrineOut="VitrinePack",MixOut="Palletizer",Store="ZRack",
 BedIn="BedIn",BedOut="BedPack",DresserIn="DresserIn",DresserOut="DresserPack"}
local market={}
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
 PalletIn="TIn0",TableLink="TLink0",Office="TOffice0",HallShelf="H2Shelf",WoodRack="H2Rack",Office2="TOffice1",
 HallShelfB="H2Shelf",HallShelfC="H2Shelf",Dock1="ZDock1",Dock2="ZDock2",Palletizer="R3Pal",OrderDesk="KOrder"}
-- A second group of meshes of the same purchase.
V.extra={Palletizer="R3Link"}
-- Purchases whose meshes are drawn somewhere else, with the way in metres.
V.moved={HallShelfB={V.halls,0},HallShelfC={0,V.hall4[2]},HallMore={0,3.6},HallMoreB={V.halls,3.6},HallMoreC={0,V.hall4[2]+3.6}} -- 3.6: two shelf units
for _,id in {"HallMore","HallMoreB","HallMoreC"} do V.art[id]=V.art.HallShelf end
for _,part in {"Base","Left","Back","Roof","Gate","Lights"} do V.art["H3"..part]="H2"..part V.moved["H3"..part]={V.halls,0} V.art["H4"..part]="H2"..part V.moved["H4"..part]={0,V.hall4[2]} end
V.auto={Feed={-2.9,8.8},PalletOut={-3.1,12.2},TablePallet={-3.1,14.3},HallShelf={5.35,25},HallShelfB={5.35+V.halls,25},HallShelfC={5.35,-2},MixOut={-3.1,33.5},Store={24,-20.5},KShelf={-4.6,-25.6},KTill={.4,-33.8},KDesk={.4,-29.9}}
-- Top level: a badge on every machine. Luxury finish: a press on the packing machine.
V.art.TableMax,V.art.TableLux="MaxBadge","LuxModule"
-- Per line of M.lines, from the finished goods back to the wood.
V.lineOrder={{"PalletOut","TablePallet","TablePack","TablePaint","TableAssemble","TableSand","TableSaw","Feed"}}
local BELT=.984
local floors={TableBelt1={-22.5,BELT,12.2},TableBelt2={-6.6,BELT,12.2},TableLink={-15.2,2.684,11}}
for i=1,4 do floors["Feed"..i]={-7.2+i*.8,BELT,8.8} end
-- Belt1 lies halfway along the belt, so both halves take the same time.
for i,id in M.auto do
 local x=-12.5-4.5*(i-1)
 V.auto[id]={x,7.3}
 floors[M.stations[id].work]={x,BELT,8.8}
 floors[M.stations[id].out]={x-(if i==5 then 2.5 else 2.25),BELT,8.8}
end
-- floors: package places of the table line and their names in the others.
for n,L in M.lines do
 local by=V.lines[L.name]
 if not by then continue end
 for i,id in M.auto do
  local own=L.ids[i]
  V.art[own]=V.art[id] V.art[own.."2"]=V.art[id.."2"]
  V.moved[own]=by V.moved[own.."2"]=by
  for _,key in {"work","out"} do
   local at=floors[M.stations[id][key]]
   floors[M.stations[own][key]]={at[1]+by[1],at[2],at[3]+by[2]}
  end
 end
 V.art[L.pallet]=V.art.TablePallet V.moved[L.pallet]=by
 for _,part in {"Max","Lux"} do V.art[L.kind..part]=V.art["Table"..part] V.moved[L.kind..part]=by end
 V.art[L.inn]=V.art.PalletIn V.moved[L.inn]=by
 for from,to in {TableBelt1=L.belt.."1",TableBelt2=L.belt.."2",Feed1=L.feed.."1",Feed2=L.feed.."2",Feed3=L.feed.."3",Feed4=L.feed.."4"} do
  floors[to]={floors[from][1]+by[1],floors[from][2],floors[from][3]+by[2]}
 end
 local list={L.out,L.pallet}
 for i=5,1,-1 do table.insert(list,L.ids[i]) end
 table.insert(list,L.feed)
 V.lineOrder[n]=list
 for i,id in V.lineOrder[1] do V.auto[list[i]]={V.auto[id][1]+by[1],V.auto[id][2]+by[2]} end
end
-- Shelf of the furniture market: sixteen places in two levels, cartons in full size.
for i=0,15 do
 for side=1,2 do local id="KShelf"..i+1 .."_"..side market[id]=true floors[id]={-11.26+i%8*.98,(if i<8 then .32 else 1.16)+.084,-24.7} end
end
floors.MixGate={-6.39,BELT,33.5}
-- Pallets: height below the pallet, height of a layer and the centres. Four large packages a layer, twelve pairs a pallet.
local stacks={PalletIn={z=V.PALLET_IN,layer=.2,at={{-4.8,6.9}}},PalletOut={z=V.PALLET_OUT,layer=.43,at={{-4.7,12.2}}},
 WoodRack={z=.6,layer=.2,at={{37.2,22.6},{37.2,23.5},{37.2,24.4}}},MixOut={z=V.PALLET_OUT,layer=.41,at={{-4.7,33.5}}}}
for _,L in M.lines do
 local by=V.lines[L.name]
 if by then
  stacks[L.inn]={z=V.PALLET_IN,layer=.2,at={{by[1]-4.8,by[2]+6.9}}}
  stacks[L.out]={z=V.PALLET_OUT,layer=.41,at={{by[1]-4.7,by[2]+12.2}}}
 end
end
-- Central storage (assets/opus/hall3): two rows of three places on two levels. The pallets stand across, y is their long side.
stacks.Store={layer=.41,yaw=math.pi/2,at={}}
for _,y in {-15.1,-25.9} do for _,z in {.14,1.9} do for _,x in {23.1,24,24.9} do table.insert(stacks.Store.at,{x,y,z}) end end end
V.stacks=stacks
-- Parking places in the yard, plot metres and heading. Package places relative to the vehicle in metres:
-- across, height above the ground, along (rear is positive), from the manifests in assets/opus/vehicles.
V.park={Quad={-19.3,-12.3,-math.pi/2},Pickup={-28.4,-36,0},Van={-23.9,-36,0},Truck={-19.4,-35.5,0},TruckBig={46.4,30,0}} -- TruckBig: middle of the trailer
-- Villa (R5-01): own piece of land outside of the yard, 28 m square. Middle in plot metres, height of the terrace
-- above the origin of the plot in studs, quarter turns so that the stairs face the yard. Measured on the ground.
-- The terrace lies 0.8 m or more above the highest ground, so that no grass or bush looks through it.
V.villa={West={63.6,54.3,10,0},Heide={89.3,60.4,17.4,3},Hang={82,43.6,6.2,3},Au={28.7,75.6,7.5,0},Muehle={-128.7,-1,.3,1},Sued={-48.4,141.9,6.5,0}}
-- Monument in the yard and the ranking board at the dealer: place in the world with heading, size and text fields in metres.
V.moved.Statue={-76.6,-28}
V.board={5838,15.6,-583,0}
V.BOARD={6.2,.7,4.16}
V.panels={{-2,-.05,1.95,1.7,2.1},{0,-.05,1.95,1.7,2.1},{2,-.05,1.95,1.7,2.1}}
function V.villaFrame(plot)
 local at=V.villa[plot.Name]
 return plot:GetPivot()*CFrame.new(at[1]/.28,at[3],-at[2]/.28)*CFrame.Angles(0,at[4]*math.pi/2,0)
end
-- Places of the big truck at the two docks, last the middle of the gate.
V.docks={{18.85,-34.2,math.pi/2,17.5},{31.85,-34.2,math.pi/2,30.5}}
-- The models have the pallets along the truck. The forklift comes from the side and puts them down across.
for name,pattern in {RigTruckBig="^TrailerPallet%d_",RigSupply="^TruckPallet%d_"} do
 for _,p in templates[name]:GetDescendants() do
  if p:IsA("BasePart") and p.Name:find(pattern) then p.CFrame*=CFrame.Angles(0,math.pi/2,0) end
 end
end
-- Widest package in one truck slot.
local TRUCK=.43
-- rows is the number of pairs in one layer of a truck, layers the number of layers, floor the lowest one.
local beds={Pickup={height=.72,slots={}},Van={height=.58,yaw=math.pi/2,slots={}},
 Truck={height=.7,slots={},rows=6,layers=2,floor=1.308,width=TRUCK,copy=.22},
 TruckBig={height=.70,slots={},rows=4,layers=3,floor=1.288,width=.29,copy=.15}}
-- Middle of the three pallets, metres behind the middle of the trailer or of a supply truck, and the underside of a pallet.
V.bigPallets={-1.85,0,1.85}
V.supplyPallets={.81,2.16,3.51}
V.BIG_PALLET,V.SUPPLY_PALLET=1.14,1.163
beds.Deliver={height=.7,slots={},rows=4,layers=3,floor=1.311,width=.29,copy=.15}
for _,y in {1.42,1.86,2.3} do
 for _,x in {-.23,.23} do table.insert(beds.Pickup.slots,{x,1.1,y}) end
end
for _,y in {1.43,2.3} do
 for _,x in {-.44,0,.44} do
  table.insert(beds.Van.slots,{x,.812,y}) table.insert(beds.Van.slots,{x,.812,y+.435})
 end
end
for _,h in {1.308,1.918} do
 for _,y in {1.55,2.16,2.77} do
  for _,x in {-.67,-.23,.23,.67} do table.insert(beds.Truck.slots,{x,h,y}) end
 end
end
for name,at in {TruckBig=V.bigPallets,Deliver=V.supplyPallets} do
 for _,y in at do
  for _=1,3 do
   for _,row in {-.207,.207} do
    for _,x in {-.3,.3} do
     table.insert(beds[name].slots,{x-.15,1.288,y+row}) table.insert(beds[name].slots,{x+.15,1.288,y+row})
    end
   end
  end
 end
end
-- Hall shelf against the left wall, front towards the hall. Waist height fills first.
local rack2=CFrame.new(4.75/.28,.03/.28,-24.1/.28)*CFrame.Angles(0,math.pi/2,0)
local racks={HallShelf=rack2,HallShelfB=CFrame.new(V.halls/.28,0,0)*rack2,HallShelfC=CFrame.new(0,0,-V.hall4[2]/.28)*rack2}
local rack=CFrame.new(-38.3/.28,.03/.28,1.5/.28)*CFrame.Angles(0,math.pi/2,0)
racks.Shelf=rack
for id,cf in racks do racks[id]=CFrame.new(Yard.point(cf.Position*.28)/.28)*cf.Rotation end
beds.Fetch=beds.Deliver
local levels={1,2,0,3}
V.SHELF2=1.8 -- the second shelf stands this far behind the first
-- Units of eight pairs. In the first hall the tools stand behind the second one, so the others follow in front of the first.
function V.shelfUnit(place,unit) return V.SHELF2*(if place=="Shelf" and unit>2 then 2-unit else unit-1) end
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
V.ASPHALT=.022 -- metres above the ground of the yard, Z of assets/opus/f8-yard/net.py
-- Parking place of a vehicle, for the centre of its chassis. With a trailer the place is the middle of the trailer and
-- the tractor stands in front of it.
function V.place(plot,kind,rig,place)
 place=place or V.park[kind]
 return plot:GetPivot()*CFrame.new(place[1]/.28,V.ASPHALT/.28+(rig:GetAttribute("Height") or 1.785714),-place[2]/.28)*CFrame.Angles(0,place[3],0)*CFrame.new(0,0,-(rig:GetAttribute("Behind") or 0))
end
-- Puts a vehicle somewhere, a trailer straight behind it.
function V.put(rig,cf)
 rig:PivotTo(cf)
 local t=rig:FindFirstChild("Trailer")
 if t then t:PivotTo(rig.Chassis.CFrame*CFrame.new(0,0,rig:GetAttribute("Behind"))) end
end
-- Parks a vehicle at home. Another empty one of the same owner that stands there goes home first.
function V.home(plot,rigs,kind,seen)
 local rig=rigs[kind]
 local at=V.place(plot,kind,rig)
 local behind=rig:GetAttribute("Behind") or 0
 local middle=at*CFrame.new(0,0,behind*.6)
 seen=seen or {}
 seen[kind]=true
 for name,other in rigs do
  local chassis=not seen[name] and other:FindFirstChild("Chassis")
  if not chassis or other.Seat.Occupant then continue end
  local rel=middle:PointToObjectSpace(chassis.Position)
  if math.abs(rel.X)<9 and math.abs(rel.Z)<18+behind*.6 and math.abs(rel.Y)<8 then V.home(plot,rigs,name,seen) end
 end
 V.put(rig,at)
end
-- The part that carries the goods: the trailer behind a tractor, the vehicle itself otherwise.
function V.bed(rig) local t=rig:FindFirstChild("Trailer") return t and t:FindFirstChild("Bed") or rig:FindFirstChild("Chassis") end
-- Street lamps and signs stand right at the kerb. The two trucks swing over it in a bend and would hang there, so thin posts do not stop them.
do
 local P=game:GetService("PhysicsService")
 for _,name in {"WMLamp","WMTruck"} do if not P:IsCollisionGroupRegistered(name) then P:RegisterCollisionGroup(name) end end
 P:CollisionGroupSetCollidable("WMLamp","WMTruck",false)
 local function thin(p)
  if p:IsA("BasePart") and (p.Name=="Lamp" or p.Name=="Schild" and math.max(p.Size.X,p.Size.Z)<1) then p.CollisionGroup="WMLamp" end
 end
 local map=workspace:FindFirstChild("WerkstueckWM02")
 local street=map and map:FindFirstChild("OPStreet")
 for _,posts in {map and map:FindFirstChild("WMSolids") or false,street and street:FindFirstChild("Hulls") or false} do
  if posts then
   for _,p in posts:GetChildren() do thin(p) end
   posts.ChildAdded:Connect(thin)
  end
 end
end
-- Doors open and close for everybody, OP01Motion swings them. Closed side walls stop people.
function V.doors(rig,open)
 if (rig:GetAttribute("Open")==true)==open then return end
 rig:SetAttribute("Open",open)
 local t=rig:FindFirstChild("Trailer")
 for _,p in if t then t:GetChildren() else {} do if p.Name:find("^BedSide") then p.CanCollide=not open end end
end
-- Goods go in or out of a van or pickup: its doors open by themselves for a moment. Doors opened by hand stay open.
local born,brief=setmetatable({},{__mode="k"}),setmetatable({},{__mode="k"})
local OPENFOR=3.5
local function peek(rig)
 local chassis=rig:FindFirstChild("Chassis")
 if not chassis or not rig:GetAttribute("Gate") or rig:FindFirstChild("Trailer") then return end
 local function moving() return not chassis.Anchored and chassis.AssemblyLinearVelocity.Magnitude>4 end
 -- What lies on a vehicle that has just been put there was not loaded now.
 if time()-(born[rig] or 0)<3 or moving() or rig:GetAttribute("Open") and not brief[rig] then return end
 local first=not brief[rig]
 brief[rig]=time()+OPENFOR
 V.doors(rig,true)
 if first then task.spawn(function()
  while rig.Parent and brief[rig] and time()<brief[rig] and not moving() do task.wait(.1) end
  if brief[rig] then brief[rig]=nil V.doors(rig,false) end
 end) end
end
-- Seat for a friend. On the ATV it is the front rack.
local function mateSeat(player,rig,kind)
 local chassis=rig.Chassis
 local seat=Instance.new("Seat")
 seat.Name="Mate"
 seat.Size=Vector3.new(1.4,.2,1.4)
 seat.CFrame=chassis.CFrame*CFrame.new(rig:GetAttribute("Mate"))
 seat.Transparency=1
 seat.CanTouch=false
 weld(seat,chassis)
 local prompt=Instance.new("ProximityPrompt")
 prompt.Name="MatePrompt"
 prompt.AutoLocalize=false
 prompt.MaxActivationDistance=9
 prompt.RequiresLineOfSight=false
 prompt.KeyboardKeyCode=Enum.KeyCode.F
 prompt:SetAttribute("WMRide","mate")
 prompt:SetAttribute("WMRider",player.UserId)
 prompt.Parent=seat
 prompt.Triggered:Connect(function(p)
  if p==player or seat.Occupant then return end
  local char=p.Character
  local body=char and char:FindFirstChild("HumanoidRootPart")
  local hum=char and char:FindFirstChildOfClass("Humanoid")
  if hum and hum.Health>0 and not hum.SeatPart and body and (body.Position-seat.Position).Magnitude<10 then seat:Sit(hum) end
 end)
 local guest
 seat:GetPropertyChangedSignal("Occupant"):Connect(function()
  local hum=seat.Occupant
  -- Out on the other side than the driver.
  local door=rig:GetAttribute("Door") or Vector3.new(-3.2,1,0)
  local body=not hum and guest and guest:FindFirstChild("HumanoidRootPart")
  if body then body.CFrame=chassis.CFrame*CFrame.new(-door.X,door.Y,door.Z) end
  guest=hum and hum.Parent
  prompt.Enabled=not hum
 end)
 seat.Parent=rig
end
-- Who simulates the vehicle, nil is the server. Every moving part belongs to it.
function V.own(rig,player)
 for _,p in rig:GetDescendants() do
  if p:IsA("BasePart") and (p.Name=="Chassis" or p.Name=="Bed" or p.Name:find("^BedWheel") or p.Name:find("^Wheel") or p.Name:find("^Knuckle") or p.Name:find("^Hub")) and p:CanSetNetworkOwnership() then
   p:SetNetworkOwner(player)
  end
 end
end
-- The owner gets on, by the bubble or by the button of the HUD.
function V.ride(prompt,p)
 local seat=prompt.Parent
 if prompt:GetAttribute("WMRider")~=p.UserId or not prompt.Enabled or seat.Occupant then return end
 local char=p.Character
 local body=char and char:FindFirstChild("HumanoidRootPart")
 local hum=char and char:FindFirstChildOfClass("Humanoid")
 if hum and hum.Health>0 and not hum.SeatPart and body and (body.Position-seat.Position).Magnitude<10 then seat:Sit(hum) end
end
function V.spawn(player,plot,parent,kind)
 local rig=templates["Rig"..kind]:Clone()
 rig.Name=kind
 rig:SetAttribute("Owner",player.UserId)
 born[rig]=time()
 R.build(rig,kind)
 if kind:find("^Truck") then
  for _,p in rig:GetDescendants() do if p:IsA("BasePart") and p.CollisionGroup=="Default" then p.CollisionGroup="WMTruck" end end
 end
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
 V.put(rig,V.place(plot,kind,rig))
 local prompt=seat.DrivePrompt
 local L=require(game.ReplicatedFirst.WMText)
 prompt.AutoLocalize=false
 prompt.ActionText=L.text(player:GetAttribute("WMLanguage"),"ride")
 prompt.ObjectText=if kind=="Quad" then "Quad" else L.text(player:GetAttribute("WMLanguage"),kind)
 prompt.MaxActivationDistance=9
 prompt.RequiresLineOfSight=false
 prompt.KeyboardKeyCode=Enum.KeyCode.F
 prompt:SetAttribute("WMRide","driver")
 prompt:SetAttribute("WMRider",player.UserId)
 mateSeat(player,rig,kind)
 seat.CanTouch=false
 seat.Disabled=false
 prompt.Triggered:Connect(function(p) V.ride(prompt,p) end)
 local gate=rig:GetAttribute("Gate")
 local handle
 if gate then
  -- Anybody may open the doors of a parked vehicle, that changes nothing about the goods.
  local p=Instance.new("Part")
  p.Name="Gate" p.Size=Vector3.one*.5 p.Transparency=1 p.CFrame=chassis.CFrame*CFrame.new(gate)
  weld(p,chassis)
  handle=Instance.new("ProximityPrompt")
  handle.Name="GatePrompt" handle.AutoLocalize=false handle.ObjectText=prompt.ObjectText
  handle.KeyboardKeyCode=Enum.KeyCode.G handle.GamepadKeyCode=Enum.KeyCode.DPadUp
  handle.MaxActivationDistance=9 handle.RequiresLineOfSight=false
  local function name() handle.ActionText=L.text(player:GetAttribute("WMLanguage"),if rig:GetAttribute("Open") then "close" else "open") end
  name()
  rig:GetAttributeChangedSignal("Open"):Connect(name)
  handle.Triggered:Connect(function() if not seat.Occupant then brief[rig]=nil V.doors(rig,not rig:GetAttribute("Open")) end end)
  handle.Parent=p
  p.Parent=rig
 end
 -- Nobody at the wheel: the server takes the vehicle and brakes it, it is only held once it stands.
 local parking=0
 local park
 local function coast()
  parking+=1
  local mine=parking
  if chassis.Anchored or chassis.AssemblyLinearVelocity.Magnitude<3 then park(true) return end
  V.own(rig,nil)
  task.spawn(function()
   local since=time()
   while rig.Parent and parking==mine and time()-since<2.5 do
    local dt=game:GetService("RunService").Heartbeat:Wait()
    local speed=0
    for _,p in rig:GetDescendants() do
     if p:IsA("BasePart") and p.AssemblyRootPart==p then
      local v=p.AssemblyLinearVelocity
      local flat=Vector3.new(v.X,0,v.Z)
      speed=math.max(speed,v.Magnitude)
      local left=math.max(0,flat.Magnitude-55*dt)
      p.AssemblyLinearVelocity=(if flat.Magnitude>.01 then flat.Unit*left else Vector3.zero)+Vector3.yAxis*v.Y
      p.AssemblyAngularVelocity*=math.exp(-dt*3)
     end
    end
    if speed<2 then break end
   end
   if rig.Parent and parking==mine and not seat.Occupant then park(true) end
  end)
 end
 function park(value)
  -- A trailer has walls on both sides for the forklift, they open as soon as it stands.
  -- In a sharp bend a wall would swing into the cab. A forklift that still stands at the truck gets out first.
  local bed=rig:FindFirstChild("Trailer") and V.bed(rig)
  brief[rig]=nil
  if value then V.doors(rig,bed~=nil and bed.CFrame.LookVector:Dot(chassis.CFrame.LookVector)>.71)
  elseif bed and rig:GetAttribute("Fork") then
   local from,till=bed.Position,time()+20
   task.spawn(function()
    while rig.Parent and seat.Occupant and rig:GetAttribute("Fork") and time()<till and (bed.Position-from).Magnitude<30 do task.wait(.2) end
    if rig.Parent and seat.Occupant then V.doors(rig,false) end
   end)
  else V.doors(rig,false) end
  if handle then handle.Enabled=value end
  for _,p in rig:GetDescendants() do
   if p:IsA("BasePart") and p.Name~="Mate" and p.Name~="Gate" and not p:GetAttribute("Art") then
    p.AssemblyLinearVelocity=Vector3.zero
    p.AssemblyAngularVelocity=Vector3.zero
    p.Anchored=value
   end
  end
  if not value then V.own(rig,player) end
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
  if hum then parking+=1 park(false) else coast() end
 end)
 V.doors(rig,rig:FindFirstChild("Trailer")~=nil)
 rig.Parent=parent
 -- A hard hit takes away speed much faster than the brakes can. top follows the speed at the rate of hard braking.
 -- A device that hangs looks the same, but its vehicle is back at full speed at once. low follows the speed at the
 -- rate of hard pulling away, so a hit only counts when the speed does not jump back for a moment.
 -- After a gap in the connection the new speed may be lower by all the braking since the last one: idle is that time.
 -- The normal tenth of a second between two updates does not count.
 local top,low,since=0,0,nil
 local idle,move,spin=0,nil,nil
 -- The driver's device decides about the speed. Far above the top speed the server takes the vehicle over and stops it.
 local fast,held=0,nil
 local function hit()
  since=nil
  rig:SetAttribute("Hit",(rig:GetAttribute("Hit") or 0)+1)
 end
 -- A vehicle that falls through the world returns to its parking place with its driver, before Roblox destroys it.
 local floor=workspace.FallenPartsDestroyHeight+200
 local function stop()
  for _,p in rig:GetDescendants() do if p:IsA("BasePart") then p.AssemblyLinearVelocity=Vector3.zero p.AssemblyAngularVelocity=Vector3.zero end end
 end
 local connection=game:GetService("RunService").Heartbeat:Connect(function(dt)
  if not chassis.Parent then return end
  if chassis.Position.Y<floor then
   if not chassis.Anchored then V.own(rig,nil) end
   stop()
   V.put(rig,V.place(plot,kind,rig))
   local hum=seat.Occupant
   if hum then hum.Sit=false end
   top=0 low=0 since=nil idle=0 fast=0 held=nil
   return
  end
  if not seat.Occupant then
   if since then hit() end
   top=0 idle=0 fast=0 held=nil
   return
  end
  local v,turn=chassis.AssemblyLinearVelocity,chassis.AssemblyAngularVelocity
  local speed=(v*Vector3.new(1,0,1)).Magnitude
  if held then
   if time()>held then held=nil V.own(rig,player) end
  else
   fast=if speed>rig:GetAttribute("Top")*1.5+15 then fast+dt else 0
   if fast>.75 then
    fast=0 held=time()+2
    V.own(rig,nil)
    stop()
   end
  end
  if speed>1 and v==move and turn==spin then
   idle=math.min(idle+dt,1)
   top=math.max(speed,top-V.BRAKE*dt)
  else
   top=math.max(speed,top-V.BRAKE*(dt+math.max(0,idle-.1)))
   idle=0 move=v spin=turn
  end
  if since then
   low=math.min(speed,low+V.PULL*dt)
   if speed-low>V.HIT then since=nil top=speed
   elseif time()-since>V.WAIT then hit() end
  elseif top-speed>V.HIT then
   top=speed low=speed since=time()
  end
 end)
 rig.Destroying:Connect(function() connection:Disconnect() end)
 return rig
end
-- Brakes reach 75, a slide across about 105. The quad pulls away with 46.
V.BRAKE,V.PULL,V.HIT,V.WAIT=110,70,18,2
-- A player's vehicle is driven by WM02Drive on his device. This is for tests that drive on the server.
V.drive,V.lock=R.drive,R.lock
-- Height of a package on the truck in metres. The upper layer rests on what lies below it.
local heights={}
-- Cartons and supplies on a pallet fill their place, so a full pallet and a full truck look full. A place is .3 m across and .4 m deep.
-- No side grows much more than the others, a low box lies there twice. Second value: how many on top of each other.
local ACROSS,DEEP,LAYER,STRETCH=.29,.385,.395,1.5
-- Bundles of wood lie there twice, WOOD is the height of one.
local WOOD=.19
local boxes={Screws=true,Lacquer=true,Wrap=true}
local sizes={}
local function fill(kind)
 if not boxes[kind] and not kind:find("Carton$") then return nil end
 local row=sizes[kind]
 if not row then
  local low,top=Vector3.one*math.huge,-Vector3.one*math.huge
  for _,o in templates.Cargo:GetChildren() do
   if o:IsA("BasePart") and o.Name:match("^"..kind.."_") then
    local cf,s=o.CFrame,o.Size*.5
    local a,b,c=cf.RightVector,cf.UpVector,cf.LookVector
    local h=Vector3.new(math.abs(a.X)*s.X+math.abs(b.X)*s.Y+math.abs(c.X)*s.Z,math.abs(a.Y)*s.X+math.abs(b.Y)*s.Y+math.abs(c.Y)*s.Z,math.abs(a.Z)*s.X+math.abs(b.Z)*s.Y+math.abs(c.Z)*s.Z)
    low=low:Min(cf.Position-h) top=top:Max(cf.Position+h)
   end
  end
  local d=(top-low)*.28
  local x,y,z=ACROSS/d.X,LAYER/d.Y,DEEP/d.Z
  local most=math.min(x,y,z)*STRETCH
  local n=if kind=="Wrap" then 1 else math.max(1,math.ceil(y/most-.05))
  row={Vector3.new(math.min(x,most),math.min(y/n,most),math.min(z,most)),n,d.Y}
  sizes[kind]=row
 end
 return row[1],row[2],row[3]
end
local function tall(b,width)
 local new=art[M.stage(b)]
 local kind=new or if b.stage=="Bausatz" then "Boards" elseif M.units(b)==1 then "Small" else "Large"
 local key=kind..width
 if width==.29 and new then
  local size,n,high=fill(new)
  if size then return size.Y*n*high end
 end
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
  heights[key]=(top-base)*scale*.28+(if width==.29 and not new and kind~="Boards" then WOOD else 0)
 end
 return heights[key]
end
-- Where package number n of a pallet lies, metres across, up and along from the middle of its underside.
-- Machines by the place of the package in them.
local working={}
for _,L in M.lines do for _,id in L.ids do working[M.stations[id].work]=id end end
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
-- Goods outside of the stock: a sample on its display place and the carton in the arms of a customer.
local function copy(stage,cf,scale,parent,root)
 local kind=art[stage]
 local origin=templates.Cargo:GetAttribute(kind)
 for _,src in templates.Cargo:GetChildren() do
  if not src.Name:match("^"..kind.."_") then continue end
  local p=src:Clone()
  p.Size*=scale
  p.CFrame=cf*CFrame.new((src.Position-origin)*scale)*src.CFrame.Rotation
  p.CanTouch=false p.CanCollide=false p.CanQuery=false p.Anchored=true
  if root then carry(p,root) end
  p.Parent=parent
 end
end
function V.carton(s,stage,root,parent) copy(stage,root.CFrame*CFrame.new(0,-.55,-1.55),.8,parent,root) end
function V.sample(s,stage,x,y,parent)
 copy(stage,s.plot:GetPivot()*Yard.frame(x,y,.24)*CFrame.Angles(0,-math.pi/2,0),2,parent)
end
-- Shows every package at its place. Only packages that moved or changed are rebuilt.
-- load of a forklift holds the packages on its fork: they are still booked at their old place.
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
  if all or not s.data.profile.batches[id] then
   if old.rig and not all then peek(old.rig) end
   old.model:Destroy() s.shown[id]=nil
  end
 end
 local fork,forks={},{}
 for _,name in {"lift","lift2"} do
  local c=s[name]
  if c and c.load then
   forks[name]=c
   for id,n in c.load do fork[id]={c,n} end
  end
 end
 -- Highest package per pair on a truck, and the pallets in use.
 local high,used={},{}
 for id,b in s.data.profile.batches do
  if fork[id] then continue end
  local name,pair=b.locationId:match("^(%a+)(%d+)_%d$")
  if not name then continue end
  local bed=beds[name]
  if bed and bed.rows then high[name..pair]=math.max(high[name..pair] or 0,tall(b,bed.width)) end
  if stacks[name] or bed then used[name..(tonumber(pair)-1)//12+1]=true end
 end
 for id,b in s.data.profile.batches do
  local slot=b.locationId
  local lift=fork[id]
  local lifted=lift and lift[2]
  -- On the fork the place counts within the pallet.
  if lifted then slot="Fork"..(lifted-1)//2+1 .."_"..(lifted-1)%2+1 end
  local spot=spots[slot]
  local vehicle,pair,side=slot:match("^(%a+)(%d+)_(%d)$")
  local bed=beds[vehicle]
  local worker=slot:match("^Crew(%a+)$")
  local anchor,own
  if lifted then anchor=lift[1].holder
  elseif slot:sub(1,4)=="Hand" then anchor=char and char:FindFirstChild("HumanoidRootPart")
  elseif worker then anchor=s.crew[worker] and s.crew[worker].root
  elseif bed then
   own=s.rigs[vehicle] or s.trucks[vehicle] and s.trucks[vehicle].model
   anchor=own and V.bed(own)
  elseif slot:sub(1,4)=="Rack" then anchor=s.rigs.Quad and s.rigs.Quad.Chassis end
  local rise=0
  if bed and bed.rows then
   local layer=(tonumber(pair)-1)%(bed.rows*bed.layers)//bed.rows
   for i=1,layer do rise+=high[vehicle..tonumber(pair)-i*bed.rows] or 0 end
  end
  -- In a machine the work shows before the package leaves it.
  local machine=working[slot]
  local stage=M.stage(b)
  if machine and s.data.half[machine] then
   stage=M.stations[machine].to
   local kind=machine:match("^%u%l+")
   if machine:find("Pack$") and s.data.built[kind.."Lux"] then stage=M.luxuryOf[kind] or stage end
  end
  local key=stage.."|"..slot.."|"..rise
  local old=s.shown[id]
  if old and old.key==key and old.anchor==anchor then continue end
  if own and not all then peek(own) end
  if old and old.rig and old.rig~=own then peek(old.rig) end
  if old then old.model:Destroy() s.shown[id]=nil end
  local floor,stack=floors[slot],stacks[vehicle]
  local placed=spot or floor or stack or racks[vehicle]
  if not anchor and not placed then continue end
  local small=M.units(b)==1
  local kind=if small then "Small" else "Large"
  local origin=templates.Cargo[kind.."_Oak"].Position
  -- Sawn goods use the board stack. A normal package holds boards of half the length.
  local scale=Vector3.one
  local copies={0}
  local piles,step=1,0
  local new=art[stage]
  if new then
   kind=new
   origin=templates.Cargo:GetAttribute(new)+Vector3.new(0,.084/.28,0)
   if flat[new] then
    if small then scale=Vector3.new(.48,1,1) end
   else
    -- Full size on a station, sized to a package slot everywhere else.
    if not spot and not market[slot] then
     local width=templates.Cargo:GetAttribute(new.."Width")
     scale=Vector3.one*math.min(1,(if bed and bed.rows then bed.width else .29)/.28/width)
     local size,n,high
     if stack or lifted or bed and bed.width==.29 then size,n,high=fill(new) end
     if size then scale=size piles=n step=size.Y*high/.28 end
     origin-=Vector3.new(0,.084/.28*(1-1/scale.Y),0)
    end
    if market[slot] then copies=if small then {0} else {-.235,.235}
    elseif not small and not spot then copies=if bed then {-(bed.copy or .22),bed.copy or .22} else {-.16,.16}
    elseif not small and slot:find("Out") then copies={-.595,.595} end
   end
  elseif b.stage=="Bausatz" then
   kind="Boards" origin=templates.Cargo:GetAttribute("Boards")
   if small then scale=Vector3.new(.48,1,1) end
  elseif stack or lifted or bed and bed.width==.29 then piles,step=2,WOOD/.28
  end
  local offset=if small then (if slot:sub(-1)=="2" then .16 else -.16) else 0
  if market[slot] then offset=if not small then 0 elseif slot:sub(-1)=="2" then .235 else -.235 end
  local cf
  if spot then
   cf=s.plot:GetPivot()*Yard.frame(spot[1],spot[3],spot[2])
  elseif floor then
   cf=s.plot:GetPivot()*Yard.frame(floor[1],floor[3],floor[2])*CFrame.new(if market[slot] then offset/.28 else 0,0,0)
  elseif stack then
   local n=tonumber(pair)-1
   local x,z,y=onPallet(n%12,offset,if M.stage(b)=="Holzpaket" then WOOD*2 else stack.layer)
   local at=stack.at[n//12+1]
   cf=s.plot:GetPivot()*Yard.frame(at[1],at[2],at[3] or stack.z)*CFrame.Angles(0,stack.yaw or 0,0)*CFrame.new(x/.28,z/.28,-y/.28)
  elseif lifted then
   -- The holder looks along the fork, the long side of a pallet lies along it.
   local x,z,y=onPallet(tonumber(pair)-1,offset,if M.stage(b)=="Holzpaket" then WOOD*2 else .41)
   cf=anchor.CFrame*CFrame.Angles(0,-math.pi/2,0)*CFrame.new(x/.28,z/.28,-y/.28)
  elseif racks[vehicle] then
   local n=tonumber(pair)-1
   local unit=n//8+1
   n%=8
   cf=s.plot:GetPivot()*CFrame.new(0,0,-V.shelfUnit(vehicle,unit)/.28)*racks[vehicle]*CFrame.new(((n%2-.5)*.76+offset)/.28,(.243+.53*levels[n//2+1])/.28,0)
  elseif bed then
   local n=(tonumber(pair)-1)*2+1
   local a,c=bed.slots[n],bed.slots[n+1]
   local x,y=(a[1]+c[1])*.5,(a[3]+c[3])*.5
   if small then
    local own=if side=="2" then c else a
    x,y=own[1],own[3]
   end
   cf=anchor.CFrame*CFrame.new(x/.28,((if bed.rows then bed.floor+rise else a[2])-bed.height+.084)/.28,y/.28)*CFrame.Angles(0,bed.yaw or 0,0)
  elseif M.porters[worker] then
   cf=anchor.CFrame*s.crew[worker].bed*CFrame.new(0,.084/.28,0)
  elseif slot:sub(1,4)=="Rack" then
   cf=anchor.CFrame*CFrame.new(offset/.28,.35/.28,.735/.28)
  else
   cf=anchor.CFrame*CFrame.new(offset/.28,.45,-1.7)
  end
  local model=Instance.new("Model")
  model.Name=id
  -- OP01Motion knows how a package travels to this place.
  model:SetAttribute("Slot",slot)
  if machine and s.data.due[slot] then
   model:SetAttribute("End",workspace:GetServerTimeNow()+s.data.due[slot]-time())
   model:SetAttribute("Span",M.seconds(s.data,machine)) model:SetAttribute("Slide",M.slideTime(s.data,machine))
  end
  for _,src in templates.Cargo:GetChildren() do
   if src.Name:match("^"..kind.."_") then
    for i=1,#copies*piles do
     local shift=copies[(i-1)%#copies+1]
     local p=src:Clone()
     if i>1 then p.Name..="_"..i end
     p:SetAttribute("Batch",id)
     p.Size*=scale
     p.CFrame=cf*CFrame.new((src.Position-origin)*scale+Vector3.new(shift/.28,(i-1)//#copies*step,0))*src.CFrame.Rotation
     if anchor then carry(p,anchor) end
     p.Parent=model
    end
   end
  end
  if M.master(b) then
   local glow=Instance.new("ParticleEmitter")
   glow.Name="Master"
   glow.Texture="rbxasset://textures/particles/sparkles_main.dds"
   glow.Color=ColorSequence.new(Color3.fromHex("FFC83D")) glow.LightEmission=.6
   glow.Size=NumberSequence.new({NumberSequenceKeypoint.new(0,0),NumberSequenceKeypoint.new(.3,.8),NumberSequenceKeypoint.new(1,0)})
   glow.Rate=8 glow.ZOffset=1 glow.Lifetime=NumberRange.new(.8,1.4) glow.Speed=NumberRange.new(.5,1.2) glow.SpreadAngle=Vector2.new(180,180)
   glow.Parent=model:FindFirstChildWhichIsA("BasePart")
  end
  model.Parent=group
  s.shown[id]={key=key,anchor=anchor,model=model,rig=own}
 end
 for name,stack in stacks do
  for i,at in stack.at do
   local key=name..i
   local on=s.data.built[parts[name]] and used[key]
   local old=s.pallets[key]
   if on and not old then
    s.pallets[key]=pallet(s,name..("ABCDEFGHIJKL"):sub(i,i),s.plot:GetPivot()*Yard.frame(at[1],at[2],at[3] or stack.z)*CFrame.Angles(0,stack.yaw or 0,0))
   elseif old and not on then old:Destroy() s.pallets[key]=nil end
  end
 end
 for _,name in {"lift","lift2"} do
  local c,old=forks[name],s.pallets[name]
  if c and not old then s.pallets[name]=pallet(s,"Fork",c.holder.CFrame*CFrame.Angles(0,-math.pi/2,0),c.holder)
  elseif old and not c then old:Destroy() s.pallets[name]=nil end
 end
 -- The pallets of the trucks are part of their models.
 for name,groups in {Truck={"^TruckPallet_"},TruckBig={"^TrailerPallet1_","^TrailerPallet2_","^TrailerPallet3_"},
  Deliver={"^TruckPallet1_","^TruckPallet2_","^TruckPallet3_"},Fetch={"^TruckPallet1_","^TruckPallet2_","^TruckPallet3_"}} do
  local rig=s.rigs[name] or s.trucks[name] and s.trucks[name].model
  for i,pattern in if rig then groups else {} do
   local on=used[name..i]==true
   if rig:GetAttribute("Loaded"..i)==on then continue end
   rig:SetAttribute("Loaded"..i,on)
   for _,p in rig:GetDescendants() do if p.Name:find(pattern) then p.Transparency=if on then 0 else 1 end end
  end
 end
end
return V

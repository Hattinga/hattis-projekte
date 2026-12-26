-- R2-01 and R3-01 forklifts. The economy decides which pallet moves next, this module times the way and carries the step out when the
-- pallet stands. Clients drive the model along the timetable (OP01Motion). Goods stay booked at their old place until then,
-- so a truck that leaves or a player who takes something loses nothing.
local M=require(script.Parent.Economy)
local V=require(script.Parent.Quad)
local Crew=require(script.Parent.Crew)
local Yard=require(game.ReplicatedFirst.WMYard)
local templates=game.ServerStorage.WM02Templates
local L={}
-- Metres and radians on the plot, heading 0 is north (+y), a quarter turn is west. From assets/opus/r2vehicles.
local LOAD=2.09       -- middle of the pallet in front of the origin
local GRAB=.03        -- the fork touches the pallet this far above its underside
local WEST,EAST=math.pi/2,-math.pi/2
-- way: corners from a place to the aisles, the first one straight behind the forklift. Two ways share their last corners.
local LANE=40.9       -- second hall: aisle between rack and truck
local ROAD=1.5        -- third hall: loading road beside the infeeds
local GATE,AISLE=Yard.at(14.2,-20.5) -- gate and middle of the central storage
local CROSS=-12.3     -- road between the fourth hall and the storage
local _,DOCK=Yard.at(17.5,-29.8) -- in front of the docks
local function hallWay(y) return {{ROAD,y},{ROAD,CROSS},{GATE,CROSS},{GATE,AISLE}} end
-- Fourth hall: in front of it to the lane beside the truck, turning point from assets/opus/hall4.
local EDGE=42.1
local fourth={BedIn=true,BedOut=true,DresserIn=true,DresserOut=true}
local function eastWay(y) return {{EDGE,y},{EDGE,CROSS},{GATE,CROSS},{GATE,AISLE}} end
local homes={}
do
 local x,y=Yard.at(43.2,36)
 homes.lift={x=x,y=y,a=math.pi,way={{LANE,y}}}
 x,y=Yard.at(19.5,-17.6)
 homes.lift2={x=x,y=y,a=math.pi,way={{x,AISLE}}}
end
local TRAVEL,LIFTED=.12,.3
local FLOOR=.02
-- The truck counts as parked from this distance and is then set exactly into its place.
local NEAR,TURN=2.2,math.rad(30)
-- The big truck of the owner in a place, set exactly into it. Both directions work, the second value is true for the other one.
local function parked(s,spot)
 local rig=s.rigs.TruckBig
 if not rig or rig.Seat.Occupant or not rig.Chassis.Anchored then return false end
 local behind=CFrame.new(0,0,rig:GetAttribute("Behind"))
 local place=V.place(s.plot,"TruckBig",rig,spot)*behind
 local bed=V.bed(rig).CFrame
 if bed.LookVector:Dot(rig.Chassis.CFrame.LookVector)<math.cos(TURN) then return false end
 local rel=place:ToObjectSpace(bed)
 local _,yaw=rel:ToOrientation()
 local back=math.abs(yaw)>math.pi/2
 local off=if back then math.pi-math.abs(yaw) else math.abs(yaw)
 if math.sqrt(rel.X^2+rel.Z^2)*.28>NEAR or math.abs(rel.Y)>6 or off>TURN then return false end
 if math.abs(rel.X)+math.abs(rel.Z)>.05 or math.abs(rel.Y)>.6 then
  V.put(rig,place*CFrame.Angles(0,if back then math.pi else 0,0)*behind:Inverse())
 end
 return true,back
end
-- True when the big truck stands at the rack of the second hall.
function L.docked(s) return parked(s,V.park.TruckBig) end
-- Number of the dock with the big truck.
function L.dock(s)
 for i,spot in V.docks do
  if s.data.built["Dock"..i] then
   local ok,back=parked(s,spot)
   if ok then return i,back end
  end
 end
end
-- What tells the two forklifts apart: at is the place of the truck, false or nil without one.
local kinds={
 lift={at=L.docked,plan=M.liftPlan,act=M.liftAct},
 lift2={at=L.dock,plan=M.storePlan,act=M.storeAct}
}
-- Where a forklift stands with its fork under a pallet, and the height of the pallet's underside. turn is the quarter
-- turn of the pallet on the fork: on the truck it lies across.
local function dock(place,n,at,back)
 if place=="TruckBig" or M.trucks[place] then
  local supply=M.trucks[place]
  if supply then at,back=1,false end
  local along=(if back then 1 else -1)*(if supply then V.supplyPallets else V.bigPallets)[n]
  if type(at)=="number" then
   local spot=V.docks[at]
   local gate=spot[4]
   local x=(if supply then gate else spot[1])-along
   return {x=x,y=spot[2]+LOAD,a=math.pi,z=if supply then V.SUPPLY_PALLET else V.BIG_PALLET,turn=math.pi/2,way={{x,DOCK},{gate,DOCK},{gate,AISLE}}}
  end
  local spot=V.park.TruckBig
  local y=spot[2]+along
  return {x=spot[1]-LOAD,y=y,a=EAST,z=V.BIG_PALLET,turn=math.pi/2,way={{LANE,y}}}
 end
 local stack=V.stacks[place]
 local x,y=Yard.at(stack.at[n][1],stack.at[n][2])
 local z=stack.at[n][3] or stack.z
 if place=="Store" then
  local north=y>AISLE
  return {x=x,y=y+(if north then -LOAD else LOAD),a=if north then 0 else math.pi,z=z,turn=0,way={{x,AISLE}}}
 end
 return {x=x+LOAD,y=y,a=WEST,z=z,turn=0,way=if fourth[place] then eastWay(y) elseif x>20 then {{LANE,y}} else hallWay(y)}
end
-- Any truck that moves on the lane beside the fourth hall. A turning forklift needs that room.
local lane={}
local function busy(s)
 local pivot=s.plot:GetPivot()
 for _,rig in s.rigs do
  local at=pivot:PointToObjectSpace(V.bed(rig).Position)*.28
  local last=lane[rig]
  lane[rig]=rig.Chassis.Position
  if at.X>40 and at.X<47 and at.Z+Yard.shift.East[2]<16 and at.Z+Yard.shift.East[2]>-14 and last and (last-rig.Chassis.Position).Magnitude>.4 then return true end
 end
 return false
end
setmetatable(lane,{__mode="k"})
-- Corners between two places: both ways without the corners they share.
local function route(a,b)
 local i,j=#a,#b
 while i>1 and j>1 and a[i][1]==b[j][1] and a[i][2]==b[j][2] do i-=1 j-=1 end
 local list={}
 for k=1,i do table.insert(list,a[k]) end
 for k=j,1,-1 do table.insert(list,b[k]) end
 return list
end
local function frame(s,at)
 return s.plot:GetPivot()*CFrame.new(at.x/.28,FLOOR/.28,-at.y/.28)*CFrame.Angles(0,at.a,0)
end
local function settle(s,c)
 local at=c.at
 c.root.CFrame=frame(s,at)
 c.fork.C0=CFrame.new(0,at.h/.28,0)
 if c.mast then c.mast.C0=CFrame.new(0,at.h/.28*.5,0) end
 c.hold.C0=c.rest*CFrame.Angles(0,at.turn,0)
end
-- Timetable from the present place to another one, as rows of time, x, y, heading, fork height and pallet turn.
local function go(s,c,to,now)
 local at=table.clone(c.at)
 local loaded=c.load~=nil
 local carry=if loaded then LIFTED else TRAVEL
 local rows,t={},0
 local function row() table.insert(rows,("%.2f,%.3f,%.3f,%.4f,%.3f,%.4f"):format(t,at.x,at.y,at.a,at.h,at.turn)) end
 local function step(change,seconds)
  local same=true
  for k,v in change do if math.abs(at[k]-v)>.001 then same=false end at[k]=v end
  if same then return end
  t+=math.max(seconds,.15) row()
 end
 -- The short way round.
 local function face(a)
  a=at.a+(a-at.a+math.pi)%(2*math.pi)-math.pi
  return {a=a},math.abs(a-at.a)/2.2
 end
 row()
 local lane,fast=if loaded then 1.5 else 2,if loaded then 2.2 else 3
 -- Out of a place backwards, everything else forwards. Long stretches are faster.
 local function drive(x,y,back)
  local dx,dy=x-at.x,y-at.y
  local way=math.sqrt(dx*dx+dy*dy)
  if way<.05 then at.x=x at.y=y return end
  if not back then step(face(math.atan2(-dx,dy))) end
  step({x=x,y=y},way/(if way>4 then fast else lane))
 end
 local points=route(c.way,to.way)
 if c.docked then
  if loaded then step({h=at.h+.12},.35) else step({h=at.h-GRAB},.2) end
  drive(points[1][1],points[1][2],true)
 else drive(points[1][1],points[1][2]) end
 step({h=carry},math.abs(at.h-carry)/.9)
 for i=2,#points do drive(points[i][1],points[i][2]) end
 if to==homes[c.kind] then
  drive(to.x,to.y) step(face(to.a))
 else
  local turn,seconds=face(to.a)
  turn.turn=to.turn
  step(turn,math.max(seconds,.5))
  local high=to.z+(if loaded then GRAB+.12 else 0)
  step({h=high},math.abs(high-at.h)/.9)
  step({x=to.x,y=to.y},math.sqrt((to.x-at.x)^2+(to.y-at.y)^2)/lane)
  step({h=to.z+GRAB},.35)
 end
 at.a=(at.a+math.pi)%(2*math.pi)-math.pi
 c.at=at
 c.docked=to~=homes[c.kind]
 c.way=to.way
 c.arrive=now+t
 c.model:SetAttribute("Path",("%.3f;"):format(workspace:GetServerTimeNow())..table.concat(rows,";"))
end
function L.hire(s,id)
 local kind=if id=="Lift2" then "lift2" else "lift"
 local home=homes[kind]
 local model=templates.Lift:Clone()
 model.Name=id
 local root=model.Root
 local c={model=model,root=root,fork=model.Fork.Joint,hold=model.Holder.Joint,holder=model.Holder,
  mast=model:FindFirstChild("Mast") and model.Mast.Joint,kind=kind,way=home.way,at={x=home.x,y=home.y,a=home.a,h=TRAVEL,turn=0}}
 c.rest=c.hold.C0
 s[kind]=c
 settle(s,c)
 model.Parent=s.folder
 Crew.driver(s,function(figure)
  if s[kind]~=c or not model.Parent then figure:Destroy() return end
  local body=Crew.clean(figure,false)
  figure.Name="Driver"
  local w=Instance.new("Weld")
  w.Part0=root w.Part1=body w.C0=CFrame.new(model:GetAttribute("Seat")+Vector3.new(0,body.Size.Y*.5+.35,0)) w.Parent=body
  body.CFrame=root.CFrame*w.C0
  figure.Parent=model
 end)
 return c
end
-- Until when a forklift may stand at the big truck: its wall stays open that long.
local function near(c,place,now)
 if place=="TruckBig" then c.near=math.huge elseif c.near==math.huge then c.near=now+4 end
end
-- One tick. True when goods moved or have to be drawn somewhere else.
local function tick(s,c,now)
 local kind=kinds[c.kind]
 local docked,back=kind.at(s)
 local plan=c.plan
 -- The truck drives off below the fork: the goods stay on it.
 if plan and c.arrive and (plan.from=="TruckBig" or plan.to=="TruckBig") and (not docked or back~=c.back or docked~=c.place) and c.phase~="home" then
  c.void=true
  if c.load and plan.from=="TruckBig" then c.load=nil return true end
 end
 if c.arrive then
  if now<c.arrive then return false end
  c.arrive=nil
  settle(s,c)
  c.model:SetAttribute("Path",nil)
  local phase,void=c.phase,c.void
  c.phase=nil c.void=nil
  if phase=="pick" and not void then
   local load=M.liftLoad(s.data,plan)
   if next(load) then
    c.load=load c.phase="drop"
    near(c,plan.to,now)
    V.display(s)
    go(s,c,dock(plan.to,plan.b,docked,back),now)
    return true
   end
  elseif phase=="drop" then
   if not void then kind.act(s.data,plan,docked) end
   c.load=nil c.plan=nil
   return true
  end
  c.plan=nil
 end
 plan=kind.plan(s.data,docked)
 if plan and (fourth[plan.from] or fourth[plan.to]) and busy(s) then return false end
 if plan then
  c.plan=plan c.back=back c.place=docked c.phase="pick"
  near(c,plan.from,now)
  go(s,c,dock(plan.from,plan.a,docked,back),now)
 elseif c.docked then
  -- A short rest at the last place, then home.
  c.idle=c.idle or now+4
  if now>c.idle then c.idle=nil c.phase="home" near(c,nil,now) go(s,c,homes[c.kind],now) end
  return false
 end
 c.idle=nil
 return false
end
function L.step(s,now)
 local moved=false
 local fork=false
 for kind in kinds do
  local c=s[kind]
  if c then
   moved=tick(s,c,now) or moved
   if c.near and now<c.near then fork=true end
  end
 end
 if s.rigs.TruckBig then s.rigs.TruckBig:SetAttribute("Fork",fork) end
 return moved
end
return L

-- R2-01 forklift. The economy decides which pallet moves next, this module times the way and carries the step out when the
-- pallet stands. Clients drive the model along the timetable (OP01Motion). Goods stay booked at their old place until then,
-- so a truck that leaves or a player who takes something loses nothing.
local M=require(script.Parent.Economy)
local V=require(script.Parent.Quad)
local Crew=require(script.Parent.Crew)
local templates=game.ServerStorage.WM02Templates
local L={}
-- Metres and radians on the plot, heading 0 is north (+y), a quarter turn is west. From assets/opus/r2vehicles.
local LOAD=2.07       -- middle of the pallet in front of the origin
local LANE=40.9       -- aisle between rack and truck
local GRAB=.05        -- the fork touches the pallet this far above its underside
local WEST,EAST=math.pi/2,-math.pi/2
local HOME={x=43.2,y=36,a=math.pi}
local TRAVEL,LIFTED=.12,.3
local FLOOR=.02
-- The truck counts as parked from this distance and is then set exactly into its place.
local NEAR,TURN=2.2,math.rad(30)
local function bigTruck(s)
 local rig=s.rigs.TruckBig
 if not rig or rig.Seat.Occupant or not rig.Chassis.Anchored then return nil end
 local rel=V.place(s.plot,"TruckBig",rig):ToObjectSpace(rig.Chassis.CFrame)
 local _,yaw=rel:ToOrientation()
 local back=math.abs(yaw)>math.pi/2
 local off=if back then math.pi-math.abs(yaw) else math.abs(yaw)
 if math.sqrt(rel.X^2+rel.Z^2)*.28>NEAR or math.abs(rel.Y)>6 or off>TURN then return nil end
 return rig,back,rel
end
-- True when the big truck stands at the rack. Both directions work.
function L.docked(s)
 local rig,back,rel=bigTruck(s)
 if not rig then return false end
 if math.abs(rel.X)+math.abs(rel.Z)>.05 or math.abs(rel.Y)>.6 then
  rig:PivotTo(V.place(s.plot,"TruckBig",rig)*CFrame.Angles(0,if back then math.pi else 0,0))
 end
 return true,back
end
-- Where the forklift stands with its fork under a pallet, and the height of the pallet's underside. turn is the quarter
-- turn of the pallet on the fork: on the truck it lies across.
local function dock(place,n,back)
 if place=="TruckBig" then
  local spot=V.park.TruckBig
  return {x=spot[1]-LOAD,y=spot[2]+(if back then 1 else -1)*V.bigPallets[n],a=EAST,z=V.BIG_PALLET,turn=math.pi/2}
 end
 local stack=V.stacks[place]
 return {x=stack.at[n][1]+LOAD,y=stack.at[n][2],a=WEST,z=stack.z,turn=0}
end
local function frame(s,at)
 return s.plot:GetPivot()*CFrame.new(at.x/.28,FLOOR/.28,-at.y/.28)*CFrame.Angles(0,at.a,0)
end
local function settle(s,c)
 local at=c.at
 c.root.CFrame=frame(s,at)
 c.fork.C0=CFrame.new(0,at.h/.28,0)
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
 local lane=if loaded then 1.5 else 2
 if c.docked then
  if loaded then step({h=at.h+.12},.35) else step({h=at.h-GRAB},.2) end
  step({x=LANE},math.abs(at.x-LANE)/lane)
 elseif math.abs(at.x-LANE)>.01 then
  step(face(if at.x>LANE then WEST else EAST)) step({x=LANE},math.abs(at.x-LANE)/lane)
 end
 step({h=carry},math.abs(at.h-carry)/.9)
 if math.abs(to.y-at.y)>.05 then
  step(face(if to.y>at.y then 0 else math.pi))
  step({y=to.y},math.abs(to.y-at.y)/(if loaded then 2.2 else 3))
 end
 if to==HOME then
  step(face(EAST)) step({x=HOME.x},math.abs(HOME.x-at.x)/lane) step(face(HOME.a))
 else
  local turn,seconds=face(to.a)
  turn.turn=to.turn
  step(turn,math.max(seconds,.5))
  local high=to.z+(if loaded then GRAB+.12 else 0)
  step({h=high},math.abs(high-at.h)/.9)
  step({x=to.x},math.abs(to.x-at.x)/lane)
  step({h=to.z+GRAB},.35)
 end
 at.a=(at.a+math.pi)%(2*math.pi)-math.pi
 c.at=at
 c.docked=to~=HOME
 c.arrive=now+t
 c.model:SetAttribute("Path",("%.3f;"):format(workspace:GetServerTimeNow())..table.concat(rows,";"))
end
function L.hire(s)
 local model=templates.Lift:Clone()
 local root=model.Root
 local c={model=model,root=root,fork=model.Fork.Joint,hold=model.Holder.Joint,holder=model.Holder,
  at={x=HOME.x,y=HOME.y,a=HOME.a,h=TRAVEL,turn=0}}
 c.rest=c.hold.C0
 s.lift=c
 settle(s,c)
 model.Parent=s.folder
 Crew.driver(s,function(figure)
  if s.lift~=c or not model.Parent then figure:Destroy() return end
  local body=Crew.clean(figure,false)
  figure.Name="Driver"
  local w=Instance.new("Weld")
  w.Part0=root w.Part1=body w.C0=CFrame.new(model:GetAttribute("Seat")+Vector3.new(0,body.Size.Y*.5+.35,0)) w.Parent=body
  body.CFrame=root.CFrame*w.C0
  figure.Parent=model
 end)
end
-- One tick. True when goods moved or have to be drawn somewhere else.
function L.step(s,now)
 local c=s.lift
 if not c then return false end
 local docked,back=L.docked(s)
 local plan=c.plan
 -- The truck drives off below the fork: the goods stay on it.
 if plan and c.arrive and (plan.from=="TruckBig" or plan.to=="TruckBig") and (not docked or back~=c.back) and c.phase~="home" then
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
    V.display(s)
    go(s,c,dock(plan.to,plan.b,back),now)
    return true
   end
  elseif phase=="drop" then
   if not void then M.liftAct(s.data,plan,docked) end
   c.load=nil c.plan=nil
   return true
  end
  c.plan=nil
 end
 plan=M.liftPlan(s.data,docked)
 if plan then
  c.plan=plan c.back=back c.phase="pick"
  go(s,c,dock(plan.from,plan.a,back),now)
 elseif c.docked then
  -- A short rest at the last place, then home.
  c.idle=c.idle or now+4
  if now>c.idle then c.idle=nil c.phase="home" go(s,c,HOME,now) end
  return false
 end
 c.idle=nil
 return false
end
return L

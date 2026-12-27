-- R0-03 crew: one hired figure per station, and a supply worker with a pallet jack in the halls behind (R2-01 to R4-01). The economy decides every step, this module only walks the
-- figure there and carries the step out on arrival. Clients animate the walk (OP01Motion).
local players=game:GetService("Players")
local M=require(script.Parent.Economy)
local V=require(script.Parent.Quad)
local Yard=require(game.ReplicatedFirst.WMYard)
local templates=game.ServerStorage.WM02Templates
local C={}
local SPEED=3.4 -- metres per second
-- Pallet jacks from assets/opus/hall2: how far the driver stands behind the load and the origin, height of the load and
-- of the platform, both grips, metres. The jack points away from the driver.
local jacks={
 {name="Jack0",speed=2.8,load={1.84,.095},origin=1.42,ride=0,grips={.13,.8863,1.0404}},
 {name="Jack1",speed=5.5,load={1.35,.1},origin=.8,ride=.147,grips={.155,.49,1.12}}
}
local function jackOf(s,id) return jacks[if s.data.built["PorterJack"..id:sub(7)] then 2 else 1] end
local FLOOR=.025
local previous={}
for _,list in {M.order,M.chairs} do for i,id in list do previous[id]=list[i-1] end end
-- Where a crew member stands for a place: plot metres and facing (shelf means west).
-- PorterC does in the fourth hall what PorterB does in the third.
local away={PorterB={0,0},PorterC=V.hall4}
local function target(id,spot)
 if id=="Porter" then
  local station=M.stationOf(spot)
  if station then return {x=V.auto[station][1],y=28.4} end
  return {x=7.6,y=24.1+V.shelfUnit("HallShelf",((tonumber(spot:match("^HallShelf(%d+)_")) or 1)-1)//8+1),shelf=true}
 end
 -- Staff of the furniture market: two behind their counters, one between storage and shelf.
 if M.staff[id] then
  if id~="Stocker" then return {x=.84,y=if id=="Cashier" then -33.8 else -29.9,shelf=true} end
  local place,n=spot:match("^(%a+)(%d+)_")
  n=tonumber(n)-1
  if place=="KShelf" then return {x=-11.26+n%8*.98,y=-25.78} end
  local at=V.stacks.Store.at[n//12+1]
  return {x=at[1],y=if at[2]>-20 then -16.5 else -24.5,store=true,back=at[2]<=-20}
 end
 local by=away[id]
 if by then
  local station=M.stationOf(spot)
  if station then
   local at=V.auto[station]
   -- In front of the first line the jack stays along the lane, across it would reach into the wall.
  if at[2]-by[2]>26 then return {x=at[1],y=28.4+by[2]} end
  return {x=at[1],y=21.6+by[2],along=true}
  end
  return {x=7.6+V.halls+by[1],y=24.1+V.shelfUnit("HallShelf",((tonumber(spot:match("^HallShelf%u(%d+)_")) or 1)-1)//8+1)+by[2],shelf=true}
 end
 local n=tonumber(spot:match("^Shelf(%d+)_"))
 if n then return {x=-37.3,y=-1.5+V.shelfUnit("Shelf",(n-1)//8+1)+(if M.chairs and table.find(M.chairs,id) then .45 else -.25),shelf=true} end
 local own=V.line[id]
 if spot==M.stations[id].work then return {x=own.stand[1],y=own.stand[2]} end
 local from=if spot==M.stations[id].out then own else V.line[previous[id]]
 return {x=from.x+1.85,y=own.y-.75}
end
local function same(a,b) return a.x==b.x and a.y==b.y end
-- Along the aisle in front of the own line, so nobody walks through a station.
local function route(id,a,b)
 if id=="Porter" then
  if a.x==b.x then return {a,b} end
  return {a,{x=a.x,y=27},{x=b.x,y=27},b}
 end
 if M.staff[id] then
  if a.store==b.store then return {a,b} end
  local shelf,store=if a.store then b else a,if a.store then a else b
  local way={shelf,{x=-1,y=-25.78},{x=-1,y=-20.5},{x=9,y=-12.4},{x=14.05,y=-12.4},{x=14.05,y=-20.5},{x=store.x,y=-20.5},store}
  if a.store then
   local back={}
   for i=#way,1,-1 do table.insert(back,way[i]) end
   return back
  end
  return way
 end
 local by=away[id]
 if by then
  if a.x==b.x and (a.shelf and b.shelf) then return {a,b} end
  -- One lane in front of each line, joined by the aisle beside the shelf.
  local side=by[1]-35.6
  local function lane(p) return if p.shelf then nil else (if p.y-by[2]>26 then 28.1 else 21.6)+by[2] end
  local la,lb=lane(a),lane(b)
  if la and la==lb then return {a,{x=a.x,y=la},{x=b.x,y=la},b} end
  local points={a}
  if la then table.insert(points,{x=a.x,y=la}) table.insert(points,{x=side,y=la}) else table.insert(points,{x=side,y=a.y}) end
  if lb then table.insert(points,{x=side,y=lb}) table.insert(points,{x=b.x,y=lb}) else table.insert(points,{x=side,y=b.y}) end
  table.insert(points,b)
  return points
 end
 local row=V.line[id].y
 local lane,side=row-1.6,if row<0 then -37.45 else -37.2
 if a.shelf and b.shelf then return {a,b} end
 if a.shelf then return {a,{x=side,y=a.y},{x=side,y=lane},{x=b.x,y=lane},b} end
 if b.shelf then return {a,{x=a.x,y=lane},{x=side,y=lane},{x=side,y=b.y},b} end
 if math.abs(a.x-b.x)<2.5 then return {a,b} end
 return {a,{x=a.x,y=lane},{x=b.x,y=lane},b}
end
local function pose(s,c,at)
 if not at.along or not c.look then c.look=if at.shelf then math.pi/2 elseif at.back then math.pi else 0 end
 c.root.CFrame=s.plot:GetPivot()*(Yard.frame(at.x,at.y,FLOOR)+Vector3.yAxis*c.rise)*CFrame.Angles(0,c.look,0)
end
-- A friend's avatar for each station, otherwise a neutral figure in company blue.
local function friends(p)
 if p.UserId<=0 then return {} end
 -- Roblox sometimes refuses the list for a moment (too many requests). The figures load in the background anyway.
 for _,pause in {3,8,20,0} do
  local ok,page=pcall(function() return players:GetFriendsAsync(p.UserId):GetCurrentPage() end)
  if ok then return page end
  if pause==0 or not p.Parent then break end
  task.wait(pause)
 end
 return {}
end
local function neutral()
 local d=Instance.new("HumanoidDescription")
 local skin,shirt,trousers=Color3.fromHex("D7A47C"),Color3.fromHex("3855FA"),Color3.fromHex("263745")
 d.HeadColor=skin d.LeftArmColor=skin d.RightArmColor=skin
 d.TorsoColor=shirt d.LeftLegColor=trousers d.RightLegColor=trousers
 return players:CreateHumanoidModelFromDescription(d,Enum.HumanoidRigType.R15)
end
-- An avatar without scripts and collisions. nil when Roblox does not answer.
local function figure(list,index)
 local ok,model
 if #list>0 then
  local friend=list[index%#list+1]
  ok,model=pcall(function() return players:CreateHumanoidModelFromUserId(friend.Id) end)
  -- The tool poses need the fifteen-part figure.
  if ok and model and not model:FindFirstChild("UpperTorso") then model:Destroy() ok=false end
 end
 if not ok or not model then ok,model=pcall(neutral) end
 return if ok then model else nil
end
-- The jack is welded to the driver, both hands hold it.
local function jack(s,c)
 local kind=jackOf(s,c.id)
 local old=c.model:FindFirstChild("Jack")
 if old then old:Destroy() end
 c.speed=kind.speed
 c.rise=c.stand+kind.ride/.28
 c.model:SetAttribute("Rise",FLOOR/.28+c.rise)
 c.model:SetAttribute("Ride",kind.ride>0)
 c.bed=CFrame.new(0,kind.load[2]/.28-c.rise,-kind.load[1]/.28)
 local group=Instance.new("Model")
 group.Name="Jack"
 local at=CFrame.new(0,-c.rise,-kind.origin/.28)
 for _,src in templates[kind.name]:GetChildren() do
  local p=src:Clone()
  p.Anchored=false p.CanCollide=false p.CanTouch=false p.CanQuery=false p.Massless=true
  p.CFrame=c.root.CFrame*at*src.CFrame
  local w=Instance.new("Weld")
  w.Part0=c.root w.Part1=p w.C0=at*src.CFrame w.Parent=p
  p.CastShadow=false
  p.Parent=group
 end
 local hum=c.model:FindFirstChildOfClass("Humanoid")
 for _,side in {"Right","Left"} do
  local hand,arm=c.model:FindFirstChild(side.."Hand"),c.model:FindFirstChild(side.."UpperArm")
  if not hand or not arm then continue end
  local goal=Instance.new("Attachment")
  goal.Name="Grip"..side
  goal.Position=(at*CFrame.new(Vector3.new(if side=="Right" then kind.grips[1] else -kind.grips[1],kind.grips[3],kind.grips[2])/.28)).Position
  goal.Parent=c.root
  local k=hum:FindFirstChild("Jack"..side) or Instance.new("IKControl")
  if k.Target then k.Target:Destroy() end
  k.Name="Jack"..side k.Type=Enum.IKControlType.Position
  k.ChainRoot=arm k.EndEffector=hand k.Target=goal k.SmoothTime=0
  k.Parent=hum
 end
 if s.brand then s.brand(group) end
 group.Parent=c.model
end
-- Shared with the forklift driver.
function C.clean(model,anchored)
 local root=model:FindFirstChild("HumanoidRootPart")
 local hum=model:FindFirstChildOfClass("Humanoid")
 for _,o in model:GetDescendants() do
  if o:IsA("BaseScript") then o:Destroy()
  elseif o:IsA("BasePart") then
   o.CanCollide=false o.CanTouch=false o.CanQuery=false o.Massless=true o.Anchored=anchored and o==root
  end
 end
 hum.EvaluateStateMachine=false
 hum.RequiresNeck=false
 hum.DisplayDistanceType=Enum.HumanoidDisplayDistanceType.None
 hum.HealthDisplayType=Enum.HumanoidHealthDisplayType.AlwaysOff
 if not hum:FindFirstChildOfClass("Animator") then Instance.new("Animator",hum) end
 return root,hum
end
local function dress(s,c,model)
 local root,hum=C.clean(model,true)
 model.Name="Crew"..c.id
 model:SetAttribute("Station",c.id)
 model.ModelStreamingMode=Enum.ModelStreamingMode.Atomic
 model.PrimaryPart=root
 c.rise=hum.HipHeight+root.Size.Y*.5
 c.stand=c.rise
 model:SetAttribute("Rise",FLOOR/.28+c.rise)
 c.model=model c.root=root
 if M.porters[c.id] then jack(s,c) end
 pose(s,c,c.at)
 for _,o in model:GetDescendants() do if o:IsA("BasePart") then o.CastShadow=false end end -- they stay under the roof
 model.Parent=s.folder
end
-- Figures load one after the other. Until then the station simply waits.
local function load(s)
 if s.crewLoading then return end
 s.crewLoading=true
 task.spawn(function()
  s.friends=s.friends or friends(s.player)
  local waiting=true
  while waiting and s.folder.Parent do
   waiting=false
   for id,c in s.crew do
    if c.root then continue end
    waiting=true
    local model=figure(s.friends,(table.find(M.all,id) or #M.all+1)+s.owner)
    if not s.folder.Parent then if model then model:Destroy() end return end
    -- A restart may have dismissed the crew in the meantime.
    if s.crew[id]~=c then if model then model:Destroy() end break end
    if model then dress(s,c,model) V.display(s) else task.wait(5) end
    break
   end
  end
  s.crewLoading=nil
 end)
end
-- Where a crew member waits.
local function post(id) return if M.staff[id] then "KShelf1_1" elseif M.porters[id] then M.porters[id].shelf.."1_1" else M.stations[id].work end
function C.hire(s,id)
 s.crew[id]={id=id,at=target(id,post(id))}
 load(s)
end
-- The electric jack replaces the hand jack.
function C.jack(s,id)
 local c=s.crew[id]
 if not c or not c.root then return end
 jack(s,c)
 pose(s,c,c.at)
 V.display(s,true)
end
-- The figure of the forklift driver, loaded in the background.
function C.driver(s,done)
 task.spawn(function()
  s.friends=s.friends or friends(s.player)
  local model=figure(s.friends,#M.all+2+s.owner)
  if model then done(model) end
 end)
end
local function go(s,c,plan,now)
 local to=target(c.id,plan.spot)
 c.plan=plan
 if same(to,c.at) then c.arrive=now return end
 local points=route(c.id,c.at,to)
 local text,length={},0
 local lastX,lastY
 for i,p in points do
  local x,y=Yard.at(p.x,p.y)
  table.insert(text,("%.2f,%.2f"):format(x,y))
  if i>1 then
   local dx,dy=x-lastX,y-lastY
   length+=math.sqrt(dx^2+dy^2)
   -- A jack goes backwards instead of turning round on the spot (walk in op01-motion does the same).
   if math.abs(dx)+math.abs(dy)>.01 then
    local look=math.atan2(-dx,dy)
    c.look=if M.porters[c.id] and math.cos(look-(c.look or 0))<-.5 then look+math.pi else look
   end
  end
  lastX,lastY=x,y
 end
 c.at=to
 local speed=c.speed or SPEED
 c.arrive=now+length/speed
 c.model:SetAttribute("Walk",("%.3f;%.2f;"):format(workspace:GetServerTimeNow(),speed)..table.concat(text,";"))
end
-- One tick for all crew members of an owner. True when goods, stock or work changed.
function C.step(s,now)
 local changed=false
 for id,c in s.crew do
  if not c.root then continue end
  if c.arrive then
   if now<c.arrive then continue end
   c.arrive=nil
   pose(s,c,c.at)
   c.model:SetAttribute("Walk",nil)
   local plan=c.plan
   c.plan=nil
   if plan.batch then
    if (if M.staff[id] then M.staffAct(s.data,plan,id) elseif M.porters[id] then M.porterAct(s.data,plan,id) else M.crewAct(s.data,id,plan,now)) then changed=true end
    c.pause=now+.35
   end
  end
  if now<(c.pause or 0) then continue end
  local plan=if M.staff[id] then M.staffPlan(s.data,id) elseif M.porters[id] then M.porterPlan(s.data,id) else M.crewPlan(s.data,id)
  local home=same(c.at,target(id,post(id)))
  local working=plan.action=="Work" and home
  if c.model:GetAttribute("Working")~=working then c.model:SetAttribute("Working",working) end
  local reason=plan.reason or "working"
  if c.reason~=reason then
   c.reason=reason
   s.player:SetAttribute("WMCrew"..id,reason)
  end
  if working then
   if M.finish(s.data,id,now) then changed=true end
  elseif plan.batch or not home then go(s,c,plan,now) end
 end
 return changed
end
return C

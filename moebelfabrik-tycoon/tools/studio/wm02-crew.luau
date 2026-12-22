-- R0-03 crew: one hired figure per station. The economy decides every step, this module only walks the
-- figure there and carries the step out on arrival. Clients animate the walk (OP01Motion).
local players=game:GetService("Players")
local M=require(script.Parent.Economy)
local V=require(script.Parent.Quad)
local C={}
local SPEED=3.4 -- metres per second
local FLOOR=.025
local previous={}
for _,list in {M.order,M.chairs} do for i,id in list do previous[id]=list[i-1] end end
-- Where a crew member stands for a place: plot metres and facing (shelf means west).
local function target(id,spot)
 local n=tonumber(spot:match("^Shelf(%d+)_"))
 if n then return {x=-37.3,y=if n>8 then .3 else -1.5,shelf=true} end
 local own=V.line[id]
 if spot==M.stations[id].work then return {x=own.stand[1],y=own.stand[2]} end
 local from=if spot==M.stations[id].out then own else V.line[previous[id]]
 return {x=from.x+1.85,y=own.y-.75}
end
local function same(a,b) return a.x==b.x and a.y==b.y end
-- Along the aisle in front of the own line, so nobody walks through a station.
local function route(id,a,b)
 local row=V.line[id].y
 local lane,side=row-1.6,if row<0 then -37.7 else -37.2
 if a.shelf and b.shelf then return {a,b} end
 if a.shelf then return {a,{x=side,y=a.y},{x=side,y=lane},{x=b.x,y=lane},b} end
 if b.shelf then return {a,{x=a.x,y=lane},{x=side,y=lane},{x=side,y=b.y},b} end
 if math.abs(a.x-b.x)<2.5 then return {a,b} end
 return {a,{x=a.x,y=lane},{x=b.x,y=lane},b}
end
local function pose(s,c,at)
 c.root.CFrame=s.plot:GetPivot()*CFrame.new(at.x/.28,FLOOR/.28+c.rise,-at.y/.28)*CFrame.Angles(0,if at.shelf then math.pi/2 else 0,0)
end
-- A friend's avatar for each station, otherwise a neutral figure in company blue.
local function friends(p)
 if p.UserId<=0 then return {} end
 local ok,page=pcall(function() return players:GetFriendsAsync(p.UserId):GetCurrentPage() end)
 return if ok then page else {}
end
local function neutral()
 local d=Instance.new("HumanoidDescription")
 local skin,shirt,trousers=Color3.fromHex("D7A47C"),Color3.fromHex("3855FA"),Color3.fromHex("263745")
 d.HeadColor=skin d.LeftArmColor=skin d.RightArmColor=skin
 d.TorsoColor=shirt d.LeftLegColor=trousers d.RightLegColor=trousers
 return players:CreateHumanoidModelFromDescription(d,Enum.HumanoidRigType.R15)
end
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
local function dress(s,c,model)
 local root=model:FindFirstChild("HumanoidRootPart")
 local hum=model:FindFirstChildOfClass("Humanoid")
 for _,o in model:GetDescendants() do
  if o:IsA("BaseScript") then o:Destroy()
  elseif o:IsA("BasePart") then
   o.CanCollide=false o.CanTouch=false o.CanQuery=false o.Massless=true o.Anchored=o==root
  end
 end
 hum.EvaluateStateMachine=false
 hum.RequiresNeck=false
 hum.DisplayDistanceType=Enum.HumanoidDisplayDistanceType.None
 hum.HealthDisplayType=Enum.HumanoidHealthDisplayType.AlwaysOff
 if not hum:FindFirstChildOfClass("Animator") then Instance.new("Animator",hum) end
 model.Name="Crew"..c.id
 model:SetAttribute("Station",c.id)
 model.ModelStreamingMode=Enum.ModelStreamingMode.Atomic
 model.PrimaryPart=root
 c.rise=hum.HipHeight+root.Size.Y*.5
 model:SetAttribute("Rise",FLOOR/.28+c.rise)
 c.model=model c.root=root
 pose(s,c,c.at)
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
    local model=figure(s.friends,table.find(M.all,id)+s.owner)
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
function C.hire(s,id)
 s.crew[id]={id=id,at=target(id,M.stations[id].work)}
 load(s)
end
local function go(s,c,plan,now)
 local to=target(c.id,plan.spot)
 c.plan=plan
 if same(to,c.at) then c.arrive=now return end
 local points=route(c.id,c.at,to)
 local text,length={},0
 for i,p in points do
  table.insert(text,("%.2f,%.2f"):format(p.x,p.y))
  if i>1 then length+=math.sqrt((p.x-points[i-1].x)^2+(p.y-points[i-1].y)^2) end
 end
 c.at=to
 c.arrive=now+length/SPEED
 c.model:SetAttribute("Walk",("%.3f;%.2f;"):format(workspace:GetServerTimeNow(),SPEED)..table.concat(text,";"))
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
    if M.crewAct(s.data,id,plan,now) then changed=true end
    c.pause=now+.35
   end
  end
  if now<(c.pause or 0) then continue end
  local plan=M.crewPlan(s.data,id)
  local home=same(c.at,target(id,M.stations[id].work))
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

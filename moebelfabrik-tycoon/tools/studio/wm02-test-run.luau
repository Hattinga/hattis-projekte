-- Client Play, fresh WMSaveScope, no WMTestMoney. Plays the whole first run up to the new start (QA-03) in real time.
-- Walks, buys, works, loads and sells through the remotes of the game. It follows the goal of the HUD and decides purchases,
-- loads and stock like a player. Vehicles are set to the goal after the measured driving time, they are not driven.
-- Reached 41 of 44 purchases in 64 minutes on 2026-12-28, everything after that has never run.
-- Replace TIMES with {Quad={Market=,Dealer=,Between=},Pickup=...,Van=...} in seconds. Log in the attribute RunLog of the player.
local TIMES=TIMES_HERE
local LIMIT=4*3600
local p=game.Players.LocalPlayer local w=workspace.WerkstueckWM02 local st=game.ReplicatedStorage
local flat=Vector3.new(1,0,1)
local function a(k) return p:GetAttribute("WM"..k) end
-- A stopped bot can be started again in the same session. It goes on with its own clock, the pause does not count.
local t0=os.clock()-(p:GetAttribute("RunClock") or 0)
local lines=string.split(p:GetAttribute("RunLog") or "","\n") if lines[1]=="" then lines={} end
local trips,sold,hops,moving,waited={},0,0,0,0
for k,v in string.gmatch(p:GetAttribute("RunSums") or "","(%a+)=([%d%.]+)") do
 v=tonumber(v) if k=="sold" then sold=v elseif k=="hops" then hops=v elseif k=="moving" then moving=v elseif k=="waited" then waited=v else trips[k]=v end
end
local function keepSums()
 p:SetAttribute("RunClock",os.clock()-t0)
 local l={"sold="..sold,"hops="..hops,"moving="..moving,"waited="..waited} for k,v in trips do table.insert(l,k.."="..v) end
 p:SetAttribute("RunSums",table.concat(l,","))
end
local function clock() local t=os.clock()-t0 return ("%d:%02d:%02d"):format(t//3600,t%3600//60,t%60) end
local function log(m) table.insert(lines,clock().." "..m) p:SetAttribute("RunLog",table.concat(lines,"\n")) end
local function status(m) p:SetAttribute("RunState",clock().." $"..tostring(a("Money")).." "..tostring(a("Count")).."/"..tostring(a("Total")).." "..m) end
p:SetAttribute("RunStop",nil) p:SetAttribute("RunDone",nil)
local function hum() return p.Character:FindFirstChildOfClass("Humanoid") end
local function root() return p.Character.HumanoidRootPart end
local function plot() return w[a("Plot")] end
local function biz() return plot().Business end
local function dist(v) return ((root().Position-v)*flat).Magnitude end
local function off() if hum().SeatPart then hum().Sit=false hum():ChangeState(Enum.HumanoidStateType.Jumping) task.wait(.9) end end
local function walk(goal,reach)
 off()
 if dist(goal)<=reach then return true end
 for try=1,3 do
  local path=game:GetService("PathfindingService"):CreatePath({AgentRadius=1.8,AgentCanJump=false})
  pcall(path.ComputeAsync,path,root().Position,goal)
  if path.Status~=Enum.PathStatus.Success then pcall(path.ComputeAsync,path,root().Position,goal+plot():GetPivot().ZVector*8) end
  local pts=path.Status==Enum.PathStatus.Success and path:GetWaypoints() or {{Position=goal}}
  table.insert(pts,{Position=goal})
  for _,q in pts do
   local s=os.clock()
   repeat hum():MoveTo(q.Position) task.wait(.05) until dist(q.Position)<1.6 or dist(goal)<=reach or os.clock()-s>4
   if dist(goal)<=reach then hum():MoveTo(root().Position) return true end
  end
 end
 -- The way there was not found: set the figure there and count it.
 hops+=1 log(("hop to %.0f %.0f from %.0f studs"):format(goal.X,goal.Z,dist(goal)))
 p.Character:PivotTo(CFrame.new(goal+Vector3.new(0,3,0))) task.wait(.6)
 return true
end
local ticket,goods
st.WMShop.OnClientEvent:Connect(function(id,_,list) ticket=id goods=list end)
local function press(pr) st.WMAction:FireServer(pr) task.wait(.6) end
-- Vehicles: the largest one that is not needed to finish an old load.
local room={Quad=2,Pickup=6,Van=12}
local home={}
local function car(kind) return biz():FindFirstChild(kind) end
local function best()
 if (a("Rack") or 0)>0 and car(a("Vehicle")) then return a("Vehicle") end
 for _,k in {"Van","Pickup","Quad"} do if car(k) then return k end end
end
local at={}
for _,k in {"Quad","Pickup","Van"} do
 home[k]=p:GetAttribute("RunHome"..k)
 if home[k] and biz():FindFirstChild(k) then for _,g in {"Market","Dealer"} do if (biz()[k].Chassis.Position-w[g]:GetAttribute("Bay2")).Magnitude<60 then at[k]=g end end end
end
local function parkHome(kind)
 local c=car(kind).Chassis
 home[kind]=home[kind] or c.CFrame p:SetAttribute("RunHome"..kind,home[kind])
 if kind=="Quad" then return home.Quad end
 local q=home.Quad
 return CFrame.new(q.Position.X,home[kind].Position.Y,q.Position.Z)*q.Rotation+plot():GetPivot().ZVector*(6/.28)
end
local function beside(kind) local c=car(kind).Chassis walk((c.CFrame*CFrame.new(-6,0,0)).Position,3) end
local function drive(goal)
 local kind=best() parkHome(kind)
 local from=at[kind] or "Home"
 if from==goal then return end
 beside(kind)
 local seat=car(kind).Seat
 for _=1,4 do st.WMAction:FireServer(seat:FindFirstChild("DrivePrompt")) task.wait(.9) if hum().SeatPart==seat then break end end
 if hum().SeatPart~=seat then log("no seat in "..kind) return end
 local T=TIMES[kind]
 local sec=if from~="Home" and goal~="Home" then T.Between else T[if from=="Home" then goal else from]
 moving+=sec task.wait(sec)
 local cf=if goal=="Home" then parkHome(kind) else CFrame.new(w[goal]:GetAttribute("Bay2")+Vector3.new(0,3.2,0))*w[goal]:GetPivot().Rotation
 local rig=car(kind)
 for _=1,3 do
  rig:PivotTo(cf) for _,o in rig:GetDescendants() do if o:IsA("BasePart") then o.AssemblyLinearVelocity=Vector3.zero o.AssemblyAngularVelocity=Vector3.zero end end
  task.wait(1.2)
  if goal=="Home" or a("Bay")==goal.."2" then break end
 end
 at[kind]=goal trips[goal]=(trips[goal] or 0)+1
 status("arrived "..goal.." with "..kind)
end
local function goHome() local k=best() if (at[k] or "Home")~="Home" then drive("Home") off() end end
local function shop(id,...) st.WMShop:FireServer(id,...) task.wait(.55) end
local function transfer(id) beside(a("Vehicle")) local r=a("TransferRevision") shop(id,r) return a("TransferRevision")~=r end
local function shelf(id) walk(biz().Store.Position,6) local r=a("TransferRevision") shop(id,r) return a("TransferRevision")~=r end
local function station(target)
 local found,near=nil,1e9
 for _,o in biz():GetChildren() do
  local pr=o:IsA("BasePart") and o.Name:find("Work") and o:FindFirstChildOfClass("ProximityPrompt")
  if pr then local d=(o.Position-target).Magnitude if d<near then found,near=o,d end end
 end
 return found
end
local function use(target)
 local o=station(target) if not o then return false end
 local r=a("TransferRevision") walk(o.Position,5) press(o.ProximityPrompt)
 if a("TransferRevision")~=r or a("Running") then return true end
 -- Full hands cannot take anything from the vehicle, the shelf keeps the load meanwhile.
 if (a("Rack") or 0)>0 and (a("Hand") or 0)>=2 then shelf("ShelfPut") end
 -- The goods are still on the vehicle and it stands too far away.
 if (a("Rack") or 0)>0 and (a("Hand") or 0)<2 and transfer("Take") then
  r=a("TransferRevision") walk(o.Position,5) press(o.ProximityPrompt)
 end
 return a("TransferRevision")~=r or a("Running")~=nil
end
local function teaching() local g=a("Guide") return g and g>=1 and g<=5 end
local function hired(id) return biz():FindFirstChild("Hire"..id) ~=nil or a("Crew"..id)~=nil end
-- Finished goods in the shelf that nobody works on any more.
local need={ShelfCut="Sand",ShelfSanded="Assemble",ShelfRaw="Paint",ShelfPainted="Pack",ShelfChairCut="ChairSand",ShelfChairSanded="ChairAssemble",ShelfChairRaw="ChairPaint",ShelfChairPainted="ChairPack"}
local missing=function() local m={} for id,n in (a("Missing") or ""):gmatch("(%w+):(%d+)") do table.insert(m,{id=id,price=tonumber(n)}) m[id]=true end return m end
local function sellable()
 local m=missing()
 for id in (a("ShelfList") or ""):gmatch("%a+") do
  if id=="ShelfPacked" or id=="ShelfChairPacked" then return id end
  if need[id] and m[need[id]] then return id end
 end
end
-- Pads in the order of their price. A player keeps the money for the next wood and supplies.
local function build()
 local keep=if teaching() then 80 else 110
 local n=0
 while n<12 do
  local pick
  for _,row in ipairs(missing()) do
   local pad=biz():FindFirstChild(row.id.."Pad")
   if pad and pad:GetAttribute("WMOpen") and a("Money")-row.price>=keep then pick=row break end
  end
  if not pick then return end
  n+=1 local money=a("Money") local pad=biz()[pick.id.."Pad"]
  walk(pad.Position+Vector3.new(6,0,0),2) walk(pad.Position,.9) task.wait(1.5)
  if missing()[pick.id] then
   walk(pad.Position+Vector3.new(-6,0,0),2) walk(pad.Position,.9) task.wait(1.8)
   if missing()[pick.id] then log("pad does not sell: "..pick.id) return end
  end
  log(("buy %s $%d, left $%d (%d/%d)"):format(pick.id,pick.price,a("Money"),a("Count"),a("Total")))
 end
end
local function loadUp()
 while (a("RackMax")-a("Rack"))>=2 do
  if (a("Hand") or 0)>0 then if not transfer("Stow") then return end
  else local id=sellable() if not id or not shelf(id) then return end end
 end
end
local function sell()
 drive("Dealer")
 local pr=w.Dealer.Bay2.ProximityPrompt
 for _=1,4 do
  if a("SaleStage")==nil or a("SaleStage")=="Holzpaket" then break end
  local before=a("Money") press(pr) task.wait(.4)
  if a("Money")>before then sold+=1 log(("sale %d: +$%d, now $%d"):format(sold,a("Money")-before,a("Money"))) end
 end
end
local function supply()
 drive("Market") off()
 local desk=w.Market.Checkout
 for try=1,3 do ticket=nil walk(desk.Position,7) press(desk.ProximityPrompt) if ticket then break end end
 if not ticket then log("no ticket") return end
 local function buy(id,n) local r=a("TransferRevision") local old=ticket shop(id,old,n) local t=os.clock() while ticket==old and os.clock()-t<3 do task.wait(.1) end return a("TransferRevision")~=r end
 -- Supplies first, large when they fit, then wood for the rest of the space.
 local stock={Screws={"Assemble","ChairAssemble"},Paint={"Paint","ChairPaint"},Wrap={"Pack","ChairPack"}}
 for _,kind in {"Screws","Paint","Wrap"} do
  local low=false
  for _,id in stock[kind] do local n=(a("St"..id) or ""):match("|(%d+)|") if n and tonumber(n)<(if teaching() then 4 else 12) then low=true end end
  if low and a("RackMax")-a("Rack")>=1 then
   for _,row in goods do
    if row.id==kind and row.open then
     local big,small=row.orders.Rack["2"],row.orders.Rack["1"]
     if a("RackMax")>=6 and big.most>0 and a("Money")>=row.price[2]+75 then buy(big.id,1)
     elseif small.most>0 and a("Money")>=row.price[1]+30 then buy(small.id,1) end
     break
    end
   end
  end
 end
 local large=(a("RackMax")-a("Rack"))//2
 local pay=math.floor((a("Money")-(if a("RackMax")>=6 then 20 else 0))/60)
 local free=if (a("ShelfMax") or 0)>0 then math.max(1,(a("ShelfMax")-a("Shelf"))//2) else 9
 local n=math.min(large,pay,free)
 if n>0 then buy("Market",n) elseif a("RackMax")-a("Rack")>=1 and a("Money")>=30 then buy("NormalRack",1) end
 -- Supplies fill the quad completely: the wood travels in the hands.
 if not (a("RackItems") or ""):find("Holzpaket") and (a("Hand") or 0)==0 then buy(if a("Money")>=60 then "LargeHand" else "NormalHand",1) end
end
local last,same="",0
local waitingSince
local function tick()
 local goal,icon,target=a("Goal"),a("GoalIcon"),a("Target")
 local v=best()
 local athome=v==nil or (at[v] or "Home")=="Home"
 status(tostring(goal).." "..tostring(icon))
 if goal=="working" then task.wait(.3) return end
 if goal=="getKit" then walk(target,.8) task.wait(1.5) if car("Quad") then parkHome("Quad") log("starter kit") end return end
 for _,k in {"Quad","Pickup","Van"} do if car(k) and not home[k] then parkHome(k) end end
 if goal=="restartReady" then
  goHome() off() walk(target,3)
  log(("restart ready: $%d, %d/%d, goals %s"):format(a("Money"),a("Count"),a("Total"),tostring(a("Restart"))))
  st.WMRestart:FireServer("Restart",a("Run")) task.wait(4)
  log(("after the restart: run %s, gems %s, $%s, %s/%s"):format(tostring(a("Run")),tostring(a("Gems")),tostring(a("Money")),tostring(a("Count")),tostring(a("Total"))))
  return a("Run")==1
 end
 if athome then build() goal,icon,target=a("Goal"),a("GoalIcon"),a("Target") end
 if goal=="buildNext" then goHome() walk(target+Vector3.new(5,0,0),2) walk(target,.9) task.wait(1.6) return end
 -- With a crew the load leaves when it is worth the trip, or when nothing more is coming.
 if goal=="toDealer" or goal=="toMarket" or goal=="fromShelf" or goal=="buySupply" then
  if athome then
   if (a("Hand") or 0)>0 then transfer("Stow") end
   loadUp()
   local crew=not missing().HireSaw
   local half=a("Rack")*2>=a("RackMax")
   local stocked=crew and (a("Shelf") or 0)>=8
   if crew and stocked and not half and goal~="buySupply" then
    waitingSince=waitingSince or os.clock()
    if os.clock()-waitingSince<120 then waited+=4 task.wait(4) return end
   end
   waitingSince=nil
  end
  goal=a("Goal")
  if a("SaleStage") and a("SaleStage")~="Holzpaket" then sell() return end
  if goal=="fromShelf" then local id=sellable() or (a("ShelfList") or ""):match("%a+") if id then shelf(id) end return end
  supply() return
 end
 goHome() off()
 if goal=="stow" or goal=="stowVehicle" then transfer("Stow")
 elseif goal=="toShelf" then
  if (a("Hand") or 0)==0 then transfer("Take") end
  if not shelf("ShelfPut") then task.wait(1) end
 elseif goal=="fill" or goal=="process" or goal=="collect" then use(target)
 else log("unknown goal "..tostring(goal)) task.wait(2) end
end
task.spawn(function()
 log("start, save "..tostring(workspace:GetAttribute("WMSaveScope")).." test money "..tostring(workspace:GetAttribute("WMTestMoney")).." $"..tostring(a("Money")))
 local done=false
 while not done and os.clock()-t0<LIMIT and not p:GetAttribute("RunStop") do
  local ok,r=pcall(tick) keepSums()
  if not ok then log("ERROR "..tostring(r)) task.wait(1) elseif r==true then done=true end
  local key=table.concat({tostring(a("Goal")),tostring(a("GoalIcon")),tostring(a("Money")),tostring(a("Hand")),tostring(a("Rack")),tostring(a("Shelf")),tostring(a("Count")),tostring(a("TransferRevision"))},"|")
  if key==last then same+=1 else last=key same=0 end
  if same==40 then log("no progress: "..key.." shelf "..tostring(a("ShelfList")).." rack "..tostring(a("RackItems")).." hand "..tostring(a("HandItems"))) end
  if same>=150 then log("STUCK "..key) break end
  task.wait(.05)
 end
 log(("END %s, trips market %d dealer %d home %d, driving %.0f s, waiting for the crew %.0f s, sales %d, hops %d"):format(if done then "PASS" else "FAIL",trips.Market or 0,trips.Dealer or 0,trips.Home or 0,moving,waited,sold,hops))
 p:SetAttribute("RunDone",done)
end)
return "started"

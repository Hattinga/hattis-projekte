-- Run from Studio plugin in Edit mode. Avoid saving the temporary scripts.
assert(game.PlaceId==79033653140107 and not game:GetService("RunService"):IsRunning())
local ss=game.ServerScriptService
local sp=game.StarterPlayer.StarterPlayerScripts
-- Requires a fresh WMSaveScope. Never run this against the normal test profile.
assert(workspace:GetAttribute("WMSaveScope"))
assert(not ss:FindFirstChild("TestWM02G") and not sp:FindFirstChild("TestWM02G"))
local s=Instance.new("Script")
s.Name="TestWM02G"
s.Source=[==[local test=game:GetService("StudioTestService")
if not game:GetService("RunService"):IsStudio() or test:GetTestArgs()~="WM02G" then return end
local players=game.Players
local world=workspace.WerkstueckWM02
local log={"Place "..game.PlaceId}
local function waitFor(name,fn,seconds)
 local start=os.clock()
 repeat
  if fn() then table.insert(log,name) return end
  task.wait(.2)
 until os.clock()-start>(seconds or 30)
 error(name.." timeout")
end
local function main()
 waitFor("two clients",function() return #players:GetPlayers()==2 end,180)
 local p,q=table.unpack(players:GetPlayers())
 waitFor("plots",function() return p:GetAttribute("WMPlot") and q:GetAttribute("WMPlot") end)
 local qid=if q.UserId>0 then q.UserId else 900000000-q.UserId
 local a,b=world[p:GetAttribute("WMPlot")],world[q:GetAttribute("WMPlot")]
 assert(a~=b and a:GetAttribute("Owner")==p.UserId and b:GetAttribute("Owner")==q.UserId)
 table.insert(log,p.Name.." "..a.Name.." / "..q.Name.." "..b.Name)
 local cmd=Instance.new("RemoteEvent")
 cmd.Name="TestWM02G" cmd.Parent=game.ReplicatedStorage
 local ack={}
 cmd.OnServerEvent:Connect(function(player,msg) ack[player]=msg end)
 waitFor("HUD",function() return ack[p]=="ready" and ack[q]=="ready" end,140)
 local function send(player,id,site)
  ack[player]=nil
  cmd:FireClient(player,id,site)
  waitFor(player.Name.." "..id,function() return ack[player]~=nil end)
  assert(ack[player]=="ok",tostring(ack[player]))
 end
 waitFor("avatars",function()
  return p.Character and p.Character.PrimaryPart and q.Character and q.Character.PrimaryPart
 end,90)
 task.wait(2)
 -- Next to a pad, not on it: the client walks onto it by itself.
 local function move(player,pad)
  player.Character:PivotTo(pad.CFrame*CFrame.new(0,1.3,4))
  task.wait(3.5)
 end
 local function ready(player,plot)
  local pad=plot.Business.StarterPad
  local distance=(player.Character.PrimaryPart.Position-pad.Position).Magnitude
  table.insert(log,"spawn "..player.Name.." "..math.round(distance))
  if distance>9.9 then move(player,pad) end
 end
 ready(p,a)
 ready(q,b)
 assert(not a.Business.StarterPad:FindFirstChildOfClass("ProximityPrompt"),"pads are no prompts")
 send(p,"StarterPad",a.Name)
 send(q,"StarterPad",b.Name)
 task.wait(1)
 table.insert(log,"kits "..tostring(p:GetAttribute("WMStarter")).."/"..tostring(q:GetAttribute("WMStarter")))
 local home=nil
 waitFor("both starter kits",function() return a.Business:FindFirstChild("Quad") and b.Business:FindFirstChild("Quad") end)
 home=a.Business.Quad:GetPivot()
 -- In the tutorial only the pad of the lesson is open, so both skip it.
 assert(not a.Business.SandPad:GetAttribute("WMOpen") and not b.Business.SandPad:GetAttribute("WMOpen"),"pads hidden in the tutorial")
 send(p,"skip",a.Name) send(q,"skip",b.Name)
 waitFor("pads after the tutorial",function() return a.Business.BasePad:GetAttribute("WMOpen") and b.Business.BasePad:GetAttribute("WMOpen") end)
 move(q,a.Business.BasePad)
 send(q,"foreign",a.Name)
 assert(p:GetAttribute("WMMoney")==100 and q:GetAttribute("WMMoney")==100 and not a.Business:FindFirstChild("Base"))
 move(p,a.Business.BasePad)
 send(p,"BasePad",a.Name)
 waitFor("single debit",function() return p:GetAttribute("WMMoney")==85 end)
 assert(q:GetAttribute("WMMoney")==100 and b.Business.BasePad:GetAttribute("WMOpen"))
 -- The wood of the starter kit goes to the own shelf, so the hands are free.
 assert(p:GetAttribute("WMHand")==2 and q:GetAttribute("WMHand")==2,"wood in the kit")
 move(q,b.Business.BasePad) send(q,"BasePad",b.Name)
 for player,plot in {[p]=a,[q]=b} do
  move(player,plot.Business.ShelfPad) send(player,"ShelfPad",plot.Name)
  waitFor(player.Name.." shelf",function() return (player:GetAttribute("WMShelfMax") or 0)>0 end)
  move(player,plot.Business.Store) send(player,"Store",plot.Name)
  assert(player:GetAttribute("WMHand")==0 and player:GetAttribute("WMShelf")==2 and player:GetAttribute("WMMoney")==73,"kit stored")
 end
 local market=world.Market
 local bay=market.Bay2
 local function park(site,x)
  site.Business.Quad:PivotTo(CFrame.new(market:GetAttribute("Bay2")+Vector3.new(x,2,0))*market:GetPivot().Rotation)
 end
 park(a,-6)
 waitFor("reserved",function() return bay:GetAttribute("WMReserved")==p.UserId end)
 park(b,6)
 task.wait(1)
 assert(bay:GetAttribute("WMReserved")==p.UserId and not q:GetAttribute("WMBay"))
 table.insert(log,"second vehicle denied")
 move(q,market.Checkout)
 send(q,"denied","Market")
 assert(q:GetAttribute("WMMoney")==73 and q:GetAttribute("WMRack")==0)
 park(a,45)
 waitFor("takeover",function() return bay:GetAttribute("WMReserved")==q.UserId end)
 send(q,"buy","Market")
 waitFor("one purchase",function() return q:GetAttribute("WMMoney")==13 and q:GetAttribute("WMRack")==2 end)
 assert(p:GetAttribute("WMMoney")==73 and p:GetAttribute("WMRack")==0)
 -- One model per package, every part of it hangs on the vehicle or on the player.
 local function verifyCargo(anchor)
  local goods={}
  for _,o in b.Business.Goods:GetChildren() do if not tostring(o:GetAttribute("Slot")):find("^Shelf") then table.insert(goods,o) end end
  assert(#goods==1,"packages "..#goods)
  local seen={}
  for _,o in goods[1]:GetChildren() do
   assert(not seen[o.Name] and o:GetAttribute("Batch")==goods[1].Name,"part "..o.Name)
   seen[o.Name]=true
   local weld=o:FindFirstChildOfClass("Weld")
   assert(weld and weld.Part0==anchor,"weld "..o.Name)
  end
  for _,o in game.ServerStorage.WM02Templates.Cargo:GetChildren() do
   if o.Name:match("^Large_") then assert(seen[o.Name],"missing "..o.Name) end
  end
 end
 local rig=b.Business.Quad
 verifyCargo(rig.Chassis)
 move(p,rig.Seat)
 send(p,"Take",b.Name)
 assert(p:GetAttribute("WMHand")==0 and q:GetAttribute("WMRack")==2)
 verifyCargo(rig.Chassis)
 move(q,rig.Seat)
 send(q,"Take",b.Name)
 assert(q:GetAttribute("WMHand")==2 and q:GetAttribute("WMRack")==0)
 verifyCargo(q.Character.HumanoidRootPart)
 send(q,"Stow",b.Name)
 verifyCargo(rig.Chassis)
 assert(q:GetAttribute("WMHand")==0 and q:GetAttribute("WMRack")==2)
 table.insert(log,"one model per batch")
 -- Both saw at the same time, each on the own machine, and use their own shelf.
 local function own(player) return player:GetAttribute("WMHand"),player:GetAttribute("WMShelf"),player:GetAttribute("WMMoney"),player:GetAttribute("WMRunning") end
 local function untouched(name,player,fn)
  local before={own(player)} fn() local after={own(player)}
  for i=1,4 do assert(before[i]==after[i],name.." changed "..player.Name.." "..i.." "..tostring(before[i]).." to "..tostring(after[i])) end
 end
 move(q,rig.Seat)
 send(q,"Take",b.Name)
 move(p,market.Checkout)
 untouched("hand purchase",q,function() send(p,"LargeHand","Market") end)
 assert(p:GetAttribute("WMHand")==2 and q:GetAttribute("WMHand")==2)
 move(p,a.Business.Work) move(q,b.Business.Work)
 untouched("first saw",q,function() send(p,"Work",a.Name) end)
 send(q,"Work",b.Name)
 assert(p:GetAttribute("WMRunning")=="Saw" and q:GetAttribute("WMRunning")=="Saw","both saws")
 waitFor("both cut",function() return not p:GetAttribute("WMRunning") and not q:GetAttribute("WMRunning") end,30)
 untouched("first boards",q,function() send(p,"Work",a.Name) end)
 send(q,"Work",b.Name)
 assert(p:GetAttribute("WMHand")==2 and q:GetAttribute("WMHand")==2,"boards in hand")
 move(p,a.Business.Store)
 untouched("first shelf",q,function() send(p,"Store",a.Name) end)
 assert(p:GetAttribute("WMHand")==0 and p:GetAttribute("WMShelf")==4,"stored")
 -- The second player stands at the foreign shelf with full hands.
 move(q,a.Business.Store)
 untouched("foreign shelf, owner",p,function() untouched("foreign shelf, guest",q,function() send(q,"steal",a.Name) end) end)
 move(q,b.Business.Store)
 send(q,"Store",b.Name)
 assert(q:GetAttribute("WMHand")==0 and q:GetAttribute("WMShelf")==4)
 untouched("take from shelf",q,function() send(p,"Store",a.Name) end)
 assert(p:GetAttribute("WMHand")==2 and p:GetAttribute("WMShelf")==2)
 -- A friend rides along: only the owner drives, only others take the second seat.
 local car=a.Business.Quad
 car:PivotTo(home) task.wait(1)
 local function beside(player) player.Character:PivotTo(car.Chassis.CFrame*CFrame.new(4,1.5,0)) task.wait(2) end
 beside(q) send(q,"seat Seat",a.Name) assert(not car.Seat.Occupant,"stranger drives")
 send(q,"seat Mate",a.Name) assert(car.Mate.Occupant and car.Mate.Occupant.Parent==q.Character,"friend sits")
 send(q,"stand",a.Name)
 local off=car.Chassis.CFrame:PointToObjectSpace(q.Character.PrimaryPart.Position)
 table.insert(log,("friend out at %.1f %.1f %.1f"):format(off.X,off.Y,off.Z))
 assert(not car.Mate.Occupant and math.abs(off.X)>2,"friend out while parked")
 beside(q) send(q,"seat Mate",a.Name) assert(car.Mate.Occupant,"friend sits again")
 beside(p) send(p,"seat Mate",a.Name) assert(car.Mate.Occupant.Parent==q.Character,"seat taken")
 send(p,"seat Seat",a.Name) assert(car.Seat.Occupant and car.Seat.Occupant.Parent==p.Character,"owner drives")
 local from,low=car.Chassis.Position,1
 cmd:FireClient(p,"gas",a.Name)
 local start=os.clock() while os.clock()-start<3.5 do low=math.min(low,car.Chassis.CFrame.UpVector.Y) task.wait() end
 local way=(car.Chassis.Position-from).Magnitude
 local apart=(q.Character.PrimaryPart.Position-car.Mate.Position).Magnitude
 table.insert(log,("ride %.0f studs, upright %.2f, friend %.1f from the seat"):format(way,low,apart))
 assert(way>15 and low>.9 and apart<5,"ride")
 send(q,"stand",a.Name) assert(not car.Mate.Occupant,"friend out")
 send(p,"stand",a.Name) task.wait(1) assert(not car.Seat.Occupant and car.Chassis.Anchored,"parked")
 local left=q:GetAttribute("WMMoney")
 cmd:FireClient(q,"leave")
 waitFor("release",function() return not b:GetAttribute("Owner") and not b:FindFirstChild("Business") and not bay:GetAttribute("WMReserved") end)
 -- SYS-01: the departed player's last purchase is stored and the lease is free.
 local store=game:GetService("DataStoreService"):GetDataStore("Werkstueck_Test",workspace:GetAttribute("WMSaveScope"))
 local fresh=Instance.new("DataStoreGetOptions")
 fresh.UseCache=false
 waitFor("saved on leave",function()
  local r=store:GetAsync("Player_"..string.format("%.0f",qid),fresh)
  return r and r.sessionId=="" and r.data.state.money==left
 end,40)
end
local ok,msg=pcall(main)
test:EndTest((if ok then "PASS" else "FAIL "..tostring(msg)).." | "..table.concat(log,", "))]==]
s.Parent=ss
local c=Instance.new("LocalScript")
c.Name="TestWM02G"
c.Source=[==[local p=game.Players.LocalPlayer
local cmd=game.ReplicatedStorage:WaitForChild("TestWM02G",200)
if not cmd then return end
local w=workspace:WaitForChild("WerkstueckWM02")
local shop=game.ReplicatedStorage.WMShop
local ticket,allowed
shop.OnClientEvent:Connect(function(id,parked) ticket=id allowed=parked end)
local function press(pr)
 assert(pr.Enabled,"inactive")
 local d=(p.Character.PrimaryPart.Position-pr.Parent.Position).Magnitude
 assert(d<=pr.MaxActivationDistance,"distance "..d)
 game.ReplicatedStorage.WMAction:FireServer(pr)
 task.wait(1.2)
end
-- Walks onto a pad and stays there, longer than one purchase takes.
local function step(pad)
 local root=p.Character.PrimaryPart
 local function away() return ((root.Position-pad.Position)*Vector3.new(1,0,1)).Magnitude end
 local t=os.clock()
 repeat p.Character.Humanoid:MoveTo(pad.Position) task.wait(.1) until away()<1 or os.clock()-t>5
 assert(away()<2.5,"did not reach the pad "..away())
 task.wait(1.6)
end
local function act(id,name)
 if id=="leave" then game:GetService("StudioTestService"):LeaveTest() return end
 if id=="Take" or id=="Stow" then
  local version=p:GetAttribute("WMTransferRevision")
  shop:FireServer(id,version)
  task.wait(.65)
  shop:FireServer(id,version)
  task.wait(.45)
 elseif id=="skip" then
  game.ReplicatedStorage.WMSkipGuide:FireServer()
  task.wait(.6)
 elseif id=="foreign" then
  step(w[name]:WaitForChild("Business",5):WaitForChild("BasePad",5))
 elseif id:match("^seat ") then
  local pr=w[name].Business.Quad:WaitForChild(id:sub(6),5):FindFirstChildOfClass("ProximityPrompt")
  if pr.Enabled then pr:InputHoldBegin() task.wait(.2) pr:InputHoldEnd() end
  task.wait(1.2)
 elseif id=="gas" then
  local seat=w[name].Business.Quad.Seat local t=os.clock()
  while os.clock()-t<3 do seat.ThrottleFloat=1 game:GetService("RunService").Heartbeat:Wait() end
  seat.ThrottleFloat=0
 elseif id=="stand" then
  p.Character.Humanoid.Sit=false task.wait(1.2)
 elseif id=="steal" then
  game.ReplicatedStorage.WMAction:FireServer(w[name].Business.Store.ProximityPrompt)
  task.wait(1)
 elseif name=="Market" then
  ticket=nil
  press(w.Market.Checkout.ProximityPrompt)
  assert(ticket and (id=="LargeHand" or allowed==(id=="buy")),"checkout access")
  shop:FireServer(if id=="LargeHand" then id else "Market",ticket)
  task.wait(.55)
  shop:FireServer(if id=="LargeHand" then id else "Market",ticket)
  task.wait(.3)
 elseif id:match("Pad$") then
  assert(w[name].Business[id]:GetAttribute("WMOpen"),"pad closed")
  step(w[name].Business[id])
 else
  press(w[name].Business[id].ProximityPrompt)
 end
end
cmd.OnClientEvent:Connect(function(...)
 local ok,msg=pcall(act,...)
 cmd:FireServer(if ok then "ok" else tostring(msg))
end)
p.PlayerGui:WaitForChild("WM02HUD",50)
local character=p.Character or p.CharacterAdded:Wait()
character:WaitForChild("HumanoidRootPart",60)
task.wait(4)
cmd:FireServer("ready")]==]
c.Parent=sp
workspace:SetAttribute("WM02Result","pending")
task.spawn(function()
 local ok,result=pcall(function()
  return game:GetService("StudioTestService"):ExecuteMultiplayerTestAsync(2,"WM02G")
 end)
 s:Destroy()
 c:Destroy()
 workspace:SetAttribute("WM02Result",tostring(ok).." "..tostring(result))
end)

return "started"

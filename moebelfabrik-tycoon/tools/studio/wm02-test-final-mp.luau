-- Studio Edit: several clients, each with a complete factory of the last run (QA-01). Opens one window per client.
-- Needs game.ServerStorage.QA_Seed. The result ends up in the workspace attribute WM02Result, the temporary scripts are removed.
assert(game.PlaceId==79033653140107 and not game:GetService("RunService"):IsRunning())
local clients=game.ServerStorage:GetAttribute("QAClients") or 2
local scope="QA01MP"..os.time()
local ss=game.ServerScriptService
local sp=game.StarterPlayer.StarterPlayerScripts
assert(not ss:FindFirstChild("TestFinalMP") and not sp:FindFirstChild("TestFinalMP"))
local seed=game.ServerStorage.QA_Seed:Clone() seed.Name="QA_SeedMP" seed.Parent=game.ServerStorage
seed.Source=seed.Source:gsub("return function%(scope,skip,money%)","return function(scope,skip,money,who)"):gsub("local owner=3493645144","local owner=who")
local fill=require(seed) seed:Destroy()
for i=1,clients do local r=fill(scope,{},5000000,900000000+i) assert(r:find("^true"),r) end
local s=Instance.new("Script")
s.Name="TestFinalMP"
s.Source=[==[local test=game:GetService("StudioTestService")
local count=tonumber(tostring(test:GetTestArgs()):match("^FinalMP(%d+)"))
if not game:GetService("RunService"):IsStudio() or not count then return end
local players=game.Players
local world=workspace.WerkstueckWM02
local log={}
local errors={}
game:GetService("LogService").MessageOut:Connect(function(m,k) if k==Enum.MessageType.MessageError and #errors<5 then table.insert(errors,m:sub(1,200)) end end)
local function waitFor(name,fn,seconds)
 local start=os.clock()
 repeat if fn() then return end task.wait(.2) until os.clock()-start>(seconds or 30)
 error(name.." timeout")
end
local function main()
 waitFor("clients",function() return #players:GetPlayers()==count end,240)
 local all=players:GetPlayers()
 local cmd=Instance.new("RemoteEvent") cmd.Name="TestFinalMP" cmd.Parent=game.ReplicatedStorage
 local ack={}
 cmd.OnServerEvent:Connect(function(p,msg) ack[p]=msg end)
 for _,p in all do waitFor("ready "..p.Name,function() return ack[p]=="ready" and p:GetAttribute("WMPlot") and (p:GetAttribute("WMMoney") or 0)>=5000000 end,150) end
 local function send(p,...) ack[p]=nil cmd:FireClient(p,...) waitFor(p.Name.." "..tostring((...)),function() return ack[p]~=nil end,100) return ack[p] end
 local seen={}
 for _,p in all do local plot=p:GetAttribute("WMPlot") assert(not seen[plot] and world[plot]:GetAttribute("Owner")==p.UserId) seen[plot]=p table.insert(log,p.Name.." "..plot) end
 -- Load of the running factories, everybody at home.
 task.wait(15)
 local stats=game:GetService("Stats") local sum,n,most,phys=0,0,0,0
 local start=os.clock() while os.clock()-start<25 do game:GetService("RunService").Heartbeat:Wait() local t=stats.HeartbeatTime*1000 sum+=t n+=1 most=math.max(most,t) phys=math.max(phys,stats.PhysicsStepTime*1000) end
 table.insert(log,("server heartbeat %.2f ms mean %.2f max, physics max %.2f, %d MB, send %.0f kB/s"):format(sum/n,most,phys,stats:GetTotalMemoryUsageMb(),stats.DataSendKbps))
 for _,p in all do table.insert(log,p.Name.." "..send(p,"fps")) end
 -- A stranger uses every prompt of the first plot. Neither side may change.
 local a,q=all[1],all[2]
 local folder=world[a:GetAttribute("WMPlot")].Business
 local function count2(p) local r={} for k,v in p:GetAttributes() do if k:find("^WM") then r[k]=v end end return r end
 -- The own running factory may sell a first masterpiece meanwhile, that gem does not count.
 local function goods(p) local kinds=0 for n in (p:GetAttribute("WMMasters") or ""):gmatch(":(%d+)") do if tonumber(n)>0 then kinds+=1 end end return p:GetAttribute("WMHand"),p:GetAttribute("WMRack"),(p:GetAttribute("WMGems") or 0)-kinds end
 local built=#folder:GetChildren()
 local tried,moved=0,0
 local before={goods(q)} local paid=q:GetAttribute("WMMoney")
 local owned=a:GetAttribute("WMBuilt")
 local hits,own={},{}
 for _,pr in folder:GetDescendants() do
  if pr:IsA("ProximityPrompt") and pr.Parent:IsA("BasePart") and q.Character and q.Character.PrimaryPart then
   local m0,g0,q0=a:GetAttribute("WMMoney"),{goods(a)},{goods(q)}
   q.Character:PivotTo(pr.Parent.CFrame.Rotation+pr.Parent.Position+Vector3.new(0,2,0)) task.wait(.1)
   cmd:FireClient(q,"press",pr) tried+=1 task.wait(.15)
   local g1={goods(a)} for i=1,3 do if g0[i]~=g1[i] then table.insert(hits,pr:GetFullName():sub(-40)) end end
   local q1={goods(q)} for i,name in {"hand","rack","gems"} do if q0[i]~=q1[i] then table.insert(own,("%s %s>%s at %s"):format(name,tostring(q0[i]),tostring(q1[i]),pr:GetFullName():sub(-40))) end end
   if a:GetAttribute("WMMoney")<m0 then table.insert(hits,"money "..pr:GetFullName():sub(-40)) end
  end
 end
 local after={goods(q)}
 table.insert(log,"foreign prompts "..tried..", changed "..#hits.." "..table.concat(hits," / ").." stranger: "..table.concat(own," / "))
 assert(#hits==0 and before[1]==after[1] and before[2]==after[2] and before[3]==after[3],"stranger got something")
 assert(q:GetAttribute("WMMoney")>=paid,"stranger paid")
 -- Remotes that need the own office, sent from the foreign one.
 local auto=q:GetAttribute("WMAuto") q.Character:PivotTo(folder:FindFirstChild("AutoOrder",true) and folder.AutoOrder:GetPivot() or q.Character:GetPivot()) task.wait(.3)
 send(q,"trade","AutoWood3") send(q,"trade","OrderDeliverWood3") task.wait(.5)
 assert(q:GetAttribute("WMAuto")==auto,"remote office")
 -- The second player rides along in every vehicle of the first one: straight on, then a curve.
 local road,best=nil,math.huge
 for _,cf in world.RoadCandidates:GetAttributes() do local d=(cf.Position-folder.Quad.Chassis.Position).Magnitude if d>150 and d<best then road,best=cf,d end end
 for _,kind in {"Quad","Pickup","Van","Truck","TruckBig"} do
  local car=folder:FindFirstChild(kind) if not car then table.insert(log,"no "..kind) continue end
  local back=car:GetPivot()
  car:PivotTo(road*CFrame.new(0,.62+(car:GetAttribute("Height") or 1.785714),0)) task.wait(.5)
  for i,name in {"Mate","Seat"} do
   local who=if i==1 then q else a
   who.Character:PivotTo(car[name].CFrame*CFrame.new(if i==1 then 6 else -6,1.5,0)) task.wait(1.5)
   send(who,"sit",car[name])
   assert(car[name].Occupant and car[name].Occupant.Parent==who.Character,kind.." "..name)
  end
  local from,low,far=car.Chassis.Position,1,0
  local look=car.Chassis.CFrame.LookVector
  cmd:FireClient(a,"gas",car.Seat)
  local t0,gas,sim=os.clock(),0,time() while os.clock()-t0<5 do gas=math.max(gas,car.Seat.ThrottleFloat) low=math.min(low,car.Chassis.CFrame.UpVector.Y) far=math.max(far,(q.Character.PrimaryPart.Position-car.Mate.Position).Magnitude) task.wait() end
  local turn=math.deg(math.acos(math.clamp(look:Dot(car.Chassis.CFrame.LookVector),-1,1)))
  table.insert(log,("%s ride %.0f studs, turned %.0f, upright %.2f, friend %.1f, gas %.1f, time %.1f"):format(kind,(car.Chassis.Position-from).Magnitude,turn,low,far,gas,time()-sim)..(" at %.1f %.1f, hits "):format((car.Chassis.Position.X-4600)*.28,-car.Chassis.Position.Z*.28)..(function() local l={} for _,o in workspace:GetPartBoundsInBox(car.Chassis.CFrame,car.Chassis.Size+Vector3.new(4,3,4)) do if o.CanCollide and o.Name~="Surface" and not o:IsDescendantOf(car) and not o:FindFirstAncestorWhichIsA("Accessory") and not (o.Parent and o.Parent:FindFirstChildOfClass("Humanoid")) then table.insert(l,o:GetFullName():sub(-45)) end end return table.concat(l,",") end)())
  assert((car.Chassis.Position-from).Magnitude>20 and low>.9 and far<5,kind.." ride")
  send(q,"stand") send(a,"stand") task.wait(.5)
  assert(not car.Mate.Occupant and not car.Seat.Occupant,kind.." empty")
  local out=car.Chassis.CFrame:PointToObjectSpace(q.Character.PrimaryPart.Position)
  assert(out.X>2,kind.." out at "..tostring(out))
  car:PivotTo(back)
 end
 -- Everybody leaves except the first one. Plots are free, profiles saved.
 local store=game:GetService("DataStoreService"):GetDataStore("Werkstueck_Test",workspace:GetAttribute("WMSaveScope"))
 local fresh=Instance.new("DataStoreGetOptions") fresh.UseCache=false
 for i=2,count do
  local p=all[i] local plot,id=world[p:GetAttribute("WMPlot")],900000000-p.UserId
  cmd:FireClient(p,"leave")
  waitFor("release "..plot.Name,function() return not plot:GetAttribute("Owner") and not plot:FindFirstChild("Business") end,60)
  waitFor("saved "..id,function() local r=store:GetAsync("Player_"..string.format("%.0f",id),fresh) return r and r.sessionId=="" end,60)
 end
 table.insert(log,"left and saved")
 task.wait(5)
 assert(a.Parent and folder.Parent,"first one stays")
end
local ok,msg=pcall(main)
test:EndTest((if ok and #errors==0 then "PASS" else "FAIL "..tostring(msg)).." | "..table.concat(log,"\n").."\n"..table.concat(errors,"\n"))]==]
s.Parent=ss
local c=Instance.new("LocalScript")
c.Name="TestFinalMP"
c.Source=[==[local p=game.Players.LocalPlayer
if not tostring(game:GetService("StudioTestService"):GetTestArgs()):find("^FinalMP") then return end
local cmd=game.ReplicatedStorage:WaitForChild("TestFinalMP",250)
if not cmd then return end
cmd.OnClientEvent:Connect(function(id,x)
 if id=="leave" then game:GetService("StudioTestService"):LeaveTest() return end
 if id=="sit" then
  local pr=x:FindFirstChildOfClass("ProximityPrompt") pr:InputHoldBegin() task.wait(.2) pr:InputHoldEnd() task.wait(1.2) cmd:FireServer("ok") return
 elseif id=="gas" then
  -- Brakes after the curve: at full speed the quad hits the tree at -162/18 beside the road and tips.
  local t=os.clock() while os.clock()-t<3.5 do x.ThrottleFloat=if os.clock()-t<2.8 then 1 else -1 x.SteerFloat=if os.clock()-t>2 then .5 else 0 game:GetService("RunService").Heartbeat:Wait() end
  x.ThrottleFloat=0 x.SteerFloat=0 return
 elseif id=="stand" then p.Character.Humanoid.Sit=false task.wait(1.2) cmd:FireServer("ok") return end
 if id=="press" then if x then game.ReplicatedStorage.WMAction:FireServer(x) end return end
 if id=="trade" then game.ReplicatedStorage.WMTrade:FireServer(x) task.wait(.5) cmd:FireServer("ok") return end
 local t,n,worst=0,0,0
 while t<8 do local d=game:GetService("RunService").RenderStepped:Wait() t+=d n+=1 worst=math.max(worst,d) end
 cmd:FireServer(("%.0f fps, worst %.0f ms"):format(n/t,worst*1000))
end)
p.PlayerGui:WaitForChild("WM02HUD",90)
local character=p.Character or p.CharacterAdded:Wait()
character:WaitForChild("HumanoidRootPart",90)
task.wait(4)
while not p:GetAttribute("WMMoney") do task.wait(.5) end
cmd:FireServer("ready")]==]
c.Parent=sp
workspace:SetAttribute("WM02Result","pending")
task.spawn(function()
 local ok,result=pcall(function() return game:GetService("StudioTestService"):ExecuteMultiplayerTestAsync(clients,"FinalMP"..clients) end)
 s:Destroy() c:Destroy()
 workspace:SetAttribute("WMSaveScope",nil)
 workspace:SetAttribute("WM02Result",tostring(ok).." "..tostring(result))
end)
return "started "..scope

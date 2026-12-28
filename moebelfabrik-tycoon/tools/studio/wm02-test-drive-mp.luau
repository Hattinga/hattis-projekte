-- Studio Edit: four clients with full factories drive to the hardware store at the same time, park side by side, buy together and
-- then compete for one bay (QA-03). Opens one window per client. Needs game.ServerStorage.QA_Seed.
-- Replace ROUTES with the Market routes of wm02-routes.py. The driver is the one of wm02-test-hits.luau.
assert(game.PlaceId==79033653140107 and not game:GetService("RunService"):IsRunning())
local clients=4
local scope="QA03MP"..os.time()
local ss=game.ServerScriptService
local sp=game.StarterPlayer.StarterPlayerScripts
assert(not ss:FindFirstChild("TestDriveMP") and not sp:FindFirstChild("TestDriveMP"))
local seed=game.ServerStorage.QA_Seed:Clone() seed.Name="QA_SeedMP" seed.Parent=game.ServerStorage
seed.Source=seed.Source:gsub("return function%(scope,skip,money%)","return function(scope,skip,money,who)"):gsub("local owner=3493645144","local owner=who")
local fill=require(seed) seed:Destroy()
for i=1,clients do local r=fill(scope,{},5000000,900000000+i) assert(r:find("^true"),r) end
local s=Instance.new("Script")
s.Name="TestDriveMP"
s.Source=[==[local test=game:GetService("StudioTestService")
if not game:GetService("RunService"):IsStudio() or test:GetTestArgs()~="DriveMP" then return end
local routes=game:GetService("HttpService"):JSONDecode([=[ROUTES]=])
local players=game.Players
local world=workspace.WerkstueckWM02
local market=world.Market
local log,errors={},{}
game:GetService("LogService").MessageOut:Connect(function(m,k) if k==Enum.MessageType.MessageError and #errors<5 then table.insert(errors,m:sub(1,200)) end end)
local function waitFor(name,fn,seconds)
 local start=os.clock()
 repeat if fn() then return end task.wait(.2) until os.clock()-start>(seconds or 30)
 error(name.." timeout")
end
local kinds={"Quad","Pickup","Van","Truck"}
local function main()
 waitFor("clients",function() return #players:GetPlayers()==4 end,240)
 local all=players:GetPlayers()
 local cmd=Instance.new("RemoteEvent") cmd.Name="TestDriveMP" cmd.Parent=game.ReplicatedStorage
 local ack={}
 cmd.OnServerEvent:Connect(function(p,msg) ack[p]=msg end)
 for _,p in all do waitFor("ready "..p.Name,function() return ack[p]=="ready" and p:GetAttribute("WMPlot") and (p:GetAttribute("WMMoney") or 0)>=5000000 end,150) end
 local function fire(p,...) ack[p]=nil cmd:FireClient(p,...) end
 local function answer(p,name,seconds) waitFor(p.Name.." "..name,function() return ack[p]~=nil end,seconds or 30) return tostring(ack[p]) end
 local function send(p,name,...) fire(p,name,...) return answer(p,name) end
 task.wait(8)
 -- Every player gets on the own vehicle on the public road in front of the own gate.
 local cars={}
 local ray=RaycastParams.new() ray.RespectCanCollide=true
 for i,p in all do
  local plot=p:GetAttribute("WMPlot") local pts for _,r in routes do if r[1]==plot then pts=r[2] end end
  local line=table.move(pts,7,#pts-2,1,{})
  local bay=market:GetAttribute("Bay"..i) local y=-bay.Z*.28
  table.insert(line,{-321,y}) table.insert(line,{-335,y})
  local car=world[plot].Business[kinds[i]]
  local function at(q) return Vector3.new(4600+q[1]/.28,0,-q[2]/.28) end
  local a,b=at(line[1]),at(line[2])
  local near,best=nil,math.huge
  for _,cf in world.RoadCandidates:GetAttributes() do local d=((cf.Position-a)*Vector3.new(1,0,1)).Magnitude if d<best then near,best=cf,d end end
  local hit=workspace:Raycast(Vector3.new(a.X,near.Y+20,a.Z),Vector3.new(0,-60,0),ray) assert(hit,"no road "..plot)
  local y0=hit.Position.Y+(car:GetAttribute("Height") or 1.785714)+.2
  car:PivotTo(CFrame.lookAt(Vector3.new(a.X,y0,a.Z),Vector3.new(b.X,y0,b.Z))) task.wait(.5)
  p.Character:PivotTo(car.Seat.CFrame*CFrame.new(-6,1.5,0)) task.wait(1.5)
  send(p,"sit",car.Seat)
  assert(car.Seat.Occupant and car.Seat.Occupant.Parent==p.Character,plot.." seat")
  cars[i]={car=car,line=line,rack=0,plot=plot,up=1,top=0,close=math.huge}
 end
 local start=os.clock()
 for i,p in all do fire(p,"drive",cars[i].car,cars[i].line) end
 local stats=game:GetService("Stats") local sum,n,most,phys,send0=0,0,0,0,0
 waitFor("all arrive",function()
  local left=0
  for i,p in all do
   local c=cars[i] local ch=c.car.Chassis
   c.up=math.min(c.up,ch.CFrame.UpVector.Y) c.top=math.max(c.top,ch.AssemblyLinearVelocity.Magnitude)
   for j,o in cars do if j~=i then c.close=math.min(c.close,(o.car.Chassis.Position-ch.Position).Magnitude) end end
   if ack[p] then c.answer=c.answer or ack[p] else left+=1 end
  end
  local t=stats.HeartbeatTime*1000 sum+=t n+=1 most=math.max(most,t) phys=math.max(phys,stats.PhysicsStepTime*1000) send0=math.max(send0,stats.DataSendKbps)
  return left==0
 end,290)
 table.insert(log,("four driving: heartbeat %.2f ms mean %.2f max, physics max %.2f, send max %.0f kB/s, %.0f s"):format(sum/n,most,phys,send0,os.clock()-start))
 local stopped=0
 for i,p in all do local c=cars[i] table.insert(log,("%s %s %s: %s, top %.0f, upright %.2f, closest %.0f studs"):format(p.Name,c.plot,kinds[i],c.answer,c.top,c.up,c.close)) if not c.answer:find("^OK") then stopped+=1 end end
 assert(stopped==0,stopped.." did not arrive")
 task.wait(2)
 for i,p in all do
  assert(cars[i].up>.8,"tipped "..kinds[i])
  assert(p:GetAttribute("WMBay")=="Market"..i,p.Name.." bay "..tostring(p:GetAttribute("WMBay")))
  assert(market["Bay"..i]:GetAttribute("WMReserved")==p.UserId,"reserved "..i)
  send(p,"stand")
  waitFor("parked "..kinds[i],function() return cars[i].car.Chassis.Anchored end,15)
 end
 -- All four order in the same moment, each two units of wood into the own vehicle.
 for i,p in all do p.Character:PivotTo(market.Checkout.CFrame*CFrame.new((i-2.5)*4,1.5,3)) end
 task.wait(1.5)
 for i,p in all do assert(p:GetAttribute("WMVehicle")==kinds[i],"vehicle "..tostring(p:GetAttribute("WMVehicle"))) cars[i].rack=p:GetAttribute("WMRack") end
 for _,p in all do fire(p,"buy") end
 for _,p in all do local r=answer(p,"buy") assert(r=="ok",p.Name.." buy "..r) end
 task.wait(1.5)
 local racks={}
 for i,p in all do racks[i]=cars[i].rack..">"..p:GetAttribute("WMRack") assert(p:GetAttribute("WMRack")==cars[i].rack+2,"rack "..table.concat(racks," ")) end
 table.insert(log,"bought together, racks "..table.concat(racks," "))
 -- One bay, four quads. Only one may own it, and each release passes it on to exactly one other player.
 for i,p in all do cars[i].car:PivotTo(CFrame.new(3700+i*40,-5.5+60,600)) end
 local frame=CFrame.new(market:GetAttribute("Bay2"))*market:GetPivot().Rotation
 local quads={}
 for i,p in all do
  local q=world[cars[i].plot].Business.Quad quads[i]=q
  if i~=1 then q:PivotTo(CFrame.new(3700+i*40,-5.5+90,600)) end
 end
 for i,p in all do quads[i]:PivotTo(frame*CFrame.new(0,2,-15+(i-1)*10)) p.Character:PivotTo(quads[i].Chassis.CFrame*CFrame.new(5,2,0)) end
 for i,p in all do waitFor("quad in use "..i,function() return p:GetAttribute("WMVehicle")=="Quad" end,10) end
 local had,order={},{}
 for round=1,4 do
  task.wait(1.5)
  local owner,count=nil,0
  for i,p in all do if p:GetAttribute("WMBay")=="Market2" then owner=i count+=1 end end
  assert(count==1,"owners in round "..round..": "..count)
  assert(market.Bay2:GetAttribute("WMReserved")==all[owner].UserId and not had[owner],"handover "..round)
  had[owner]=true table.insert(order,all[owner].Name)
  quads[owner]:PivotTo(CFrame.new(3700+owner*40,-5.5+90,600))
 end
 task.wait(1.5)
 assert(not market.Bay2:GetAttribute("WMReserved"),"bay free at the end")
 table.insert(log,"one bay for four, owners in turn: "..table.concat(order,", "))
end
local ok,msg=pcall(main)
test:EndTest((if ok and #errors==0 then "PASS" else "FAIL "..tostring(msg)).." | "..table.concat(log,"\n").."\n"..table.concat(errors,"\n"))]==]
s.Parent=ss
local c=Instance.new("LocalScript")
c.Name="TestDriveMP"
c.Source=[==[local p=game.Players.LocalPlayer
if game:GetService("StudioTestService"):GetTestArgs()~="DriveMP" then return end
local Rigs=require(game.ReplicatedFirst:WaitForChild("WMRigs"))
local w=workspace:WaitForChild("WerkstueckWM02")
local cmd=game.ReplicatedStorage:WaitForChild("TestDriveMP",250)
if not cmd then return end
local function follow(q,pts,drive)
 local c=q.Chassis
 local line={c.Position*Vector3.new(1,0,1)}
 for _,t in pts do
  local v=Vector3.new(4600+t[1]/.28,0,-t[2]/.28)
  if (v-line[#line]).Magnitude>1 then table.insert(line,v) end
 end
 local base=(q.WheelFL.Position-q.WheelRL.Position).Magnitude
 local fast=q:GetAttribute("Top")
 local big=q.Name:find("Truck")~=nil
 local seg,start,still,last,back,backs,round=1,time(),time(),c.Position,0,0,nil
 -- Point on the route a given distance after the closest one, and how far the route bends until there.
 local function ahead(p,far)
  local a,b=line[seg],line[seg+1]
  local t=math.clamp((p-a):Dot(b-a)/(b-a).Magnitude^2,0,1)
  while t>=1 and seg<#line-1 do
   seg+=1 a,b=line[seg],line[seg+1]
   t=math.clamp((p-a):Dot(b-a)/(b-a).Magnitude^2,0,1)
  end
  local at,k=a:Lerp(b,t),seg
  local first=(b-a).Unit
  while k<#line do
   local rest=line[k+1]-at
   if rest.Magnitude>=far or k==#line-1 then
    local dir=(line[k+1]-line[k]).Unit
    return at+dir*math.min(far,rest.Magnitude),math.acos(math.clamp(first:Dot(dir),-1,1))
   end
   far-=rest.Magnitude at=line[k+1] k+=1
  end
  return at,0
 end
 while q.Parent do
  local p=c.Position*Vector3.new(1,0,1)
  local speed=c.AssemblyLinearVelocity.Magnitude
  q:SetAttribute("MaxSpeed",math.max(q:GetAttribute("MaxSpeed") or 0,speed))
  q:SetAttribute("Up",math.min(q:GetAttribute("Up") or 1,c.CFrame.UpVector.Y))
  q:SetAttribute("Seconds",math.round((time()-start)*10)/10)
  local left=(line[#line]-p).Magnitude
  local done=seg>=#line-1 and left<6
  if (c.Position-last).Magnitude>4 then still=time() last=c.Position end
  if not done and time()-still>2.5 then
   backs+=1 back=time()+(if big then 3 else 1.6) still=back
   local hit={}
   local op=OverlapParams.new()
   op.FilterType=Enum.RaycastFilterType.Exclude
   op.FilterDescendantsInstances={q,w.WMGround}
   for _,o in q:GetChildren() do
    if o:IsA("BasePart") and o.CanCollide then
     for _,x in workspace:GetPartBoundsInBox(o.CFrame,o.Size+Vector3.one*.3,op) do if x.CanCollide then hit[x.Parent.Name.."."..x.Name]=true end end
    end
   end
   local l={}
   for k in hit do table.insert(l,k) end
   q:SetAttribute("Contact",(q:GetAttribute("Contact") or "")..(" [%.0f %.0f %.0f %s]"):format(c.Position.X,c.Position.Y,c.Position.Z,table.concat(l,","):sub(1,70)))
  end
  if done or backs>8 or c.Position.Y< -150 or time()-start>240 then
   drive(0,0)
   q:SetAttribute("Backs",backs)
   q:SetAttribute("Result",if done then "OK" else "Stop")
   break
  end
  local goal=ahead(p,(if big then 14 else 9)+speed*.35)
  local a=c.CFrame:VectorToObjectSpace(goal-p)
  local angle=math.atan2(a.X,-a.Z)
  -- A point inside the turning circle is never reached, a person backs up then.
  if math.abs(angle)<.9 or time()<back then round=nil else round=round or time() end
  if round and time()-round>2.5 then backs+=1 back=time()+(if big then 3 else 1.6) still=back round=nil end
  if time()<back then
   drive(-1,-math.clamp(angle*2,-1,1))
  else
   local need=if math.abs(angle)>1.4 then 90*math.sign(angle) else math.deg(math.atan(2*base*math.sin(angle)/(goal-p).Magnitude))
   local _,bend=ahead(p,25+speed*1.1)
   local target=math.max(if big then 9 else 12,fast*(1-1.1*math.max(bend,math.abs(angle))))
   if left<60 and seg>=#line-2 then target=math.min(target,math.max(8,left*.6)) end
   drive(if speed>target+7 then -.6 elseif speed>target then 0 else 1,math.clamp(need*1.15/math.deg(Rigs.lock(q,speed)),-1,1))
  end
  game:GetService("RunService").Heartbeat:Wait()
 end
end
local ticket
game.ReplicatedStorage:WaitForChild("WMShop").OnClientEvent:Connect(function(id) ticket=id end)
cmd.OnClientEvent:Connect(function(id,x,line)
 if id=="sit" then
  game.ReplicatedStorage.WMAction:FireServer(x:FindFirstChild("DrivePrompt") or x:FindFirstChildOfClass("ProximityPrompt")) task.wait(1.2) cmd:FireServer("ok")
 elseif id=="stand" then p.Character.Humanoid.Sit=false task.wait(1.2) cmd:FireServer("ok")
 elseif id=="drive" then
  local seat=x.Seat
  -- The control script of Roblox overwrites the throttle of the seat, so the driver uses the test attributes of the vehicle.
  -- Frame rate of this window, and the last 2.5 s of speed and throttle before every contact.
  local frames,slow,since,trace,notes=0,math.huge,os.clock(),{},{}
  local c1=game:GetService("RunService").RenderStepped:Connect(function() frames+=1 local t=os.clock()-since if t>=1 then slow=math.min(slow,frames/t) frames=0 since=os.clock() end end)
  local c2=x:GetAttributeChangedSignal("Contact"):Connect(function()
   local solid=0 for _,m in workspace:GetChildren() do local h=m:FindFirstChild("CarHull") if h and h.CanCollide and (h.Position-x.Chassis.Position).Magnitude<43 then solid+=1 end end
   table.insert(notes,("{%s | solid %d}"):format(table.concat(trace," "),solid))
  end)
  local driving=true
  task.spawn(function() while driving do table.insert(trace,("%.1f/%.1f"):format(x.Chassis.AssemblyLinearVelocity.Magnitude,x:GetAttribute("TestThrottle") or 0)) if #trace>10 then table.remove(trace,1) end task.wait(.25) end end)
  local ok,why=pcall(follow,x,line,function(t,s) x:SetAttribute("TestThrottle",t) x:SetAttribute("TestSteer",s) end)
  driving=false c1:Disconnect() c2:Disconnect() x:SetAttribute("TestThrottle",nil) x:SetAttribute("TestSteer",nil)
  cmd:FireServer(if ok then ("%s after %s s, backed up %s times, slowest second %.0f fps%s %s"):format(tostring(x:GetAttribute("Result")),tostring(x:GetAttribute("Seconds")),tostring(x:GetAttribute("Backs")),slow,x:GetAttribute("Contact") or "",table.concat(notes," ")) else "error "..tostring(why))
 elseif id=="buy" then
  ticket=nil game.ReplicatedStorage.WMAction:FireServer(w.Market.Checkout.ProximityPrompt)
  local t=os.clock() repeat task.wait(.05) until ticket or os.clock()-t>5
  if not ticket then cmd:FireServer("no ticket") return end
  game.ReplicatedStorage.WMShop:FireServer("Market",ticket) task.wait(1) cmd:FireServer("ok")
 end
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
 local ok,result=pcall(function() return game:GetService("StudioTestService"):ExecuteMultiplayerTestAsync(clients,"DriveMP") end)
 s:Destroy() c:Destroy()
 workspace:SetAttribute("WMSaveScope",nil)
 workspace:SetAttribute("WM02Result",tostring(ok).." "..tostring(result))
end)
return "started "..scope

-- T04. Client Play only, fresh WMSaveScope. Plays the first round like a player: walks, presses
-- prompts and steers by the HUD arrow. Never moves the character or the quad directly.
-- Progress is written to the local player attribute T04Log, the end to T04Done.
local run=game:GetService("RunService")
assert(run:IsStudio() and run:IsClient() and run:IsRunning() and game.PlaceId==79033653140107)
local p=game.Players.LocalPlayer
local w=workspace.WerkstueckWM02
local store=game.ReplicatedStorage
local t0=os.clock()
local lines={}
p:SetAttribute("T04Done",nil)
local function get(k) return p:GetAttribute("WM"..k) end
local function log(msg)
 table.insert(lines,string.format("%5.1f %s | $%s %s hand %s quad %s | %s",os.clock()-t0,msg,tostring(get("Money")),tostring(get("Cargo")),tostring(get("Hand")),tostring(get("Rack")),tostring(get("Hint"))))
 p:SetAttribute("T04Log",table.concat(lines,"\n"))
end
local function wait(what,limit,test)
 local t=os.clock()
 while not test() do
  if os.clock()-t>limit then error("timeout: "..what,0) end
  task.wait(.1)
 end
end
local function body() return p.Character.HumanoidRootPart,p.Character:FindFirstChildOfClass("Humanoid") end
local function walk(goal,reach)
 local root,hum=body()
 local function left() return ((root.Position-goal)*Vector3.new(1,0,1)).Magnitude end
 for _=1,4 do
  local path=game:GetService("PathfindingService"):CreatePath({AgentRadius=1.8,AgentHeight=5,AgentCanJump=false})
  local ok=pcall(path.ComputeAsync,path,root.Position,goal)
  local pts=if ok and path.Status==Enum.PathStatus.Success then path:GetWaypoints() else {{Position=goal}}
  for _,pt in pts do
   local t=os.clock()
   repeat hum:MoveTo(pt.Position) task.wait(.05)
   until ((root.Position-pt.Position)*Vector3.new(1,0,1)).Magnitude<1.6 or os.clock()-t>3 or left()<=reach
   if left()<=reach then hum:MoveTo(root.Position) return end
  end
 end
 error("walk stuck, "..math.round(left()).." studs left",0)
end
-- Roblox offers a prompt only while it is on screen, so look at it first.
local function press(pr)
 local cam,root=workspace.CurrentCamera,(body())
 local goal=pr.Parent.Position
 local flat=(goal-root.Position)*Vector3.new(1,0,1)
 local back=if flat.Magnitude>.1 then flat.Unit else root.CFrame.LookVector
 cam.CameraType=Enum.CameraType.Scriptable
 cam.CFrame=CFrame.lookAt(root.Position-back*12+Vector3.yAxis*7,goal)
 task.wait(.4)
 pr:InputHoldBegin() task.wait(.1) pr:InputHoldEnd() task.wait(.5)
 cam.CameraType=Enum.CameraType.Custom
end
local plot,biz,quad,seat
local function mount()
 local _,hum=body()
 walk((quad.Chassis.CFrame*CFrame.new(-5.5,0,0)).Position,2)
 press(seat.DrivePrompt)
 wait("mount",4,function() return seat.Occupant==hum end)
end
local function dismount()
 local _,hum=body()
 seat.ThrottleFloat=0 seat.SteerFloat=0
 hum.Sit=false hum:ChangeState(Enum.HumanoidStateType.Jumping)
 wait("dismount",4,function() return not seat.Occupant and quad.Chassis.Anchored end)
 task.wait(.6)
end
local function drive(arrived)
 local guide=p.PlayerGui.WM02HUD.RoadGuide
 local start,moving,last=os.clock(),os.clock(),quad.Chassis.Position
 local result,top,up=nil,0,1
 run:BindToRenderStep("T04Drive",201,function()
  if arrived() then result="ok" return end
  local forward,heading=workspace.CurrentCamera.CFrame.LookVector,seat.CFrame.LookVector
  local diff=math.atan2(heading.Z*forward.X-heading.X*forward.Z,heading.X*forward.X+heading.Z*forward.Z)
  local angle=math.rad(guide.Direction.Rotation)-diff
  angle=math.atan2(math.sin(angle),math.cos(angle))
  local speed=seat.AssemblyLinearVelocity.Magnitude
  top=math.max(top,speed) up=math.min(up,seat.CFrame.UpVector.Y)
  local target=math.clamp(49-53*math.abs(angle),9,48)
  local metres=tonumber(guide.Distance.Text:match("^%d+"))
  if metres and metres<=22 then target=math.min(target,math.max(7,metres*1.6)) end
  if (quad.Chassis.Position-last).Magnitude>4 then moving=os.clock() last=quad.Chassis.Position end
  if os.clock()-moving>8 or os.clock()-start>150 then result="stuck" return end
  if not guide.Visible then seat.ThrottleFloat=0 seat.SteerFloat=0 return end
  seat.ThrottleFloat=math.clamp((target-speed)*.05+target/48,0,1)
  seat.SteerFloat=math.clamp(angle*1.35,-1,1)
 end)
 repeat task.wait(.1) until result
 run:UnbindFromRenderStep("T04Drive")
 seat.ThrottleFloat=0 seat.SteerFloat=0
 log(string.format("drive %s %.1f s, top %.0f, upright %.2f, at %s",result,os.clock()-start,top,up,tostring(quad.Chassis.Position)))
 if result~="ok" then error("drive "..result,0) end
end
local function round()
 wait("join",60,function() return get("Plot") end)
 task.wait(3)
 if get("LanguageConfirmed")==false then store.WMLanguage:FireServer("de") task.wait(.5) end
 plot=w[get("Plot")] biz=plot:WaitForChild("Business")
 assert(get("Money")==100,"needs a fresh profile")
 log("join")
 local pad=biz:WaitForChild("StarterPad")
 walk(pad.Position,5) press(pad.ProximityPrompt)
 quad=biz:WaitForChild("Quad",5) seat=quad.Seat log("starter kit")
 mount() log("mounted")
 drive(function() return (get("Bay") or ""):sub(1,6)=="Market" and seat.AssemblyLinearVelocity.Magnitude<30 end)
 dismount()
 local ticket,parked
 local link=store.WMShop.OnClientEvent:Connect(function(a,b) ticket=a parked=b end)
 walk(w.Market.Checkout.Position,6) press(w.Market.Checkout.ProximityPrompt)
 wait("shop",4,function() return ticket end)
 log("till, parked "..tostring(parked))
 store.WMShop:FireServer("Market",ticket) task.wait(.7) link:Disconnect() log("bought large")
 assert(get("Rack")==2,"wood not on quad")
 mount()
 local saw=biz.Work
 drive(function() return ((quad.Chassis.Position-saw.Position)*Vector3.new(1,0,1)).Magnitude<21 end)
 dismount()
 walk(saw.Position,5) press(saw.ProximityPrompt) log("saw pressed")
 assert(get("Cargo")=="Busy","saw did not start")
 local root,hum=body()
 local tracks={} for _,t in hum.Animator:GetPlayingAnimationTracks() do table.insert(tracks,t.Name) end
 log("during saw: tracks "..table.concat(tracks,",").." walkspeed "..hum.WalkSpeed)
 press(saw.ProximityPrompt)
 assert(get("Cargo")=="Busy","second press changed the cut")
 wait("cut",12,function() return get("Cargo")=="Ready" end) log("cut done")
 press(saw.ProximityPrompt) log("collected")
 assert(get("Hand")==2,"boards not in hand")
 walk((quad.Chassis.CFrame*CFrame.new(-5.5,0,0)).Position,2)
 store.WMShop:FireServer("Stow",get("TransferRevision")) task.wait(.7) log("stowed")
 assert(get("Rack")==2,"boards not on quad")
 mount()
 drive(function() return (get("Bay") or ""):sub(1,6)=="Dealer" and seat.AssemblyLinearVelocity.Magnitude<30 end)
 local bay=w.Dealer["Bay"..get("Bay"):sub(-1)]
 press(bay.ProximityPrompt) log("sold")
 assert(get("Money")==125 and get("Cargo")=="Empty","wrong payout")
 press(bay.ProximityPrompt) log("sold again?")
 assert(get("Money")==125,"paid twice")
end
task.spawn(function()
 local ok,err=pcall(round)
 run:UnbindFromRenderStep("T04Drive")
 log(if ok then "PASS" else "FAIL "..tostring(err))
 p:SetAttribute("T04Done",true)
end)
return "started"

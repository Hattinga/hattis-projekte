-- Server Play only. Inject local routes=<decoded array from wm02-routes.py>.
-- Keep the player's quad away from the test starts. Results are attributes of RouteTest.Quad.
local run=game:GetService("RunService")
assert(run:IsStudio() and run:IsServer() and run:IsRunning() and game.PlaceId==79033653140107)
local w=workspace.WerkstueckWM02
local p=assert(game.Players:GetPlayers()[1])
local V=require(game.ServerScriptService.WM02Game.Quad)
local function follow(q,pts,drive)
 local c=q.Chassis
 local fast=q:GetAttribute("Top")
 local start=time()
 local i=1
 local still=time()
 local last=c.Position
 while q.Parent do
  local p=c.Position
  local function delta()
   return Vector3.new(4600+pts[i][1]/.28-p.X,0,-pts[i][2]/.28-p.Z)
  end
  while i<#pts and delta().Magnitude<15 do i+=1 end
  local d=delta()
  local a=c.CFrame:VectorToObjectSpace(d)
  local angle=math.atan2(a.X,-a.Z)
  local speed=c.AssemblyLinearVelocity.Magnitude
  q:SetAttribute("MaxSpeed",math.max(q:GetAttribute("MaxSpeed") or 0,speed))
  q:SetAttribute("Up",math.min(q:GetAttribute("Up") or 1,c.CFrame.UpVector.Y))
  local target=math.clamp(fast*(1-1.1*math.abs(angle)),10,fast)
  if i==#pts then target=math.min(target,d.Magnitude*1.35) end
  if (p-last).Magnitude>4 then still=time() last=p end
  local done=i==#pts and d.Magnitude<4
  if done or time()-still>4 or p.Y< -150 or time()-start>210 then
   drive(0,0)
   q:SetAttribute("Result",if done then "OK" else "Stop")
   break
  end
  q:SetAttribute("Point",i)
  q:SetAttribute("Seconds",math.round((time()-start)*10)/10)
  drive(if speed>target+7 then -.6 else target/fast,math.clamp(angle*.8/V.lock(q,speed),-1,1))
  game:GetService("RunService").Heartbeat:Wait()
 end
end

-- Inject local returning=true for loaded departures using the Market routes.
for index,item in routes do
 task.delay(if returning then (index-1)*6 else 0,function()
 local site=w[item[1]]
 local old=site:FindFirstChild("RouteTest")
 if old then old:Destroy() end
 local f=Instance.new("Folder") f.Name="RouteTest" f.Parent=site
 local rig=V.spawn(p,site,f,"Quad")
 if returning then
  local start=w.Market:GetAttribute("Bay2")+Vector3.new(0,2.04,0)
  rig:PivotTo(CFrame.lookAt(start,start+Vector3.xAxis))
  V.display({folder=f,player=p,plot=site,rigs={Quad=rig},trucks={},crew={},data={built={},profile={batches={Large1={id="Large1",stage="Karton",locationId="Rack"}}}}})
  assert(#f.Goods:GetChildren()>0)
  local path={}
  for j=#item[2]-1,1,-1 do table.insert(path,item[2][j]) end
  for _,point in {{-19,-20},{-19,-15}} do
   local v=site:GetPivot():PointToWorldSpace(Vector3.new(point[1],0,-point[2])/.28)
   table.insert(path,{(v.X-4600)*.28,-v.Z*.28})
  end
  item[2]=path
 end
 rig.Seat.DrivePrompt.Enabled=false
 for _,o in rig:GetDescendants() do if o:IsA("BasePart") then o.Anchored=false end end
 V.own(rig,nil)
 task.spawn(function()
  follow(rig,item[2],function(t,s) V.drive(rig,t,s) end)
  if rig.Parent and rig:GetAttribute("Result")=="OK" then
   for _,o in f:GetDescendants() do
    if o:IsA("BasePart") then o.Anchored=true o.CanCollide=false o.Transparency=1 end
   end
  end
 end)
 end)
end return #routes

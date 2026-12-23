-- Server Play: every vehicle drives all routes without a driver, the hit detection of V.spawn is measured along the way.
-- Replace ROUTES with the joined output of wm02-routes.py for Market and Dealer. Six market routes come first.
return function(kinds)
local w=workspace.WerkstueckWM02
local p=game.Players:GetPlayers()[1]
local V=require(game.ServerScriptService.WM02Game.Quad)
local routes=game:GetService("HttpService"):JSONDecode([==[ROUTES]==])
local function follow(q,pts,drive)
 local c=q.Chassis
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
  local target=math.clamp(49-53*math.abs(angle),10,48)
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
  drive(math.clamp((target-speed)*.05+target/48,0,1),math.clamp(angle*1.45,-1,1))
  game:GetService("RunService").Heartbeat:Wait()
 end
end

local out={}
-- Market and dealer trips run one after the other, otherwise the vehicles meet head-on in the town.
for _,kind in kinds do for half=0,1 do
 local left=0 local rows={}
 for index,item in routes do
  if (index>6)~=(half==1) then continue end
  left+=1
  task.delay((index-1)%6*4,function()
   local site=w[item[1]]
   local f=Instance.new("Folder") f.Name="RouteTest" f.Parent=site
   local rig=V.spawn(p,site,f,kind)
   rig:PivotTo(V.place(site,"Quad",rig))
   for _,o in rig:GetDescendants() do if o:IsA("BasePart") then o.Anchored=false end if o:IsA("ProximityPrompt") then o.Enabled=false end end
   for _,o in {rig.Chassis,rig.WheelFL,rig.WheelFR,rig.WheelRL,rig.WheelRR} do o:SetNetworkOwner(nil) end
   local top,peak,where=0,0,nil
   local con=game:GetService("RunService").Heartbeat:Connect(function(dt)
    local v=(rig.Chassis.AssemblyLinearVelocity*Vector3.new(1,0,1)).Magnitude
    top=math.max(v,top-V.BRAKE*dt)
    if top-v>peak then peak=top-v where=("%.0f %.0f %.0f at %.0f"):format(rig.Chassis.Position.X,rig.Chassis.Position.Y,rig.Chassis.Position.Z,top) end
   end)
   follow(rig,item[2],function(t,s) V.drive(rig,t,s) end)
   con:Disconnect()
   table.insert(rows,("%s %s %s %ss top %.0f up %.2f peak %.1f (%s)"):format(kind,item[1],if index<=6 then "Market" else "Dealer",tostring(rig:GetAttribute("Seconds")),rig:GetAttribute("MaxSpeed") or 0,rig:GetAttribute("Up") or 0,peak,tostring(where))..(if rig:GetAttribute("Result")=="OK" then "" else " STOP"))
   f:Destroy() left-=1
  end)
 end
 repeat task.wait(.5) until left==0
 for _,r in rows do table.insert(out,r) end
end end
return table.concat(out,"\n")
end

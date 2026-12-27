-- Server Play: every vehicle drives all routes without a driver, the hit detection of V.spawn is measured along the way.
-- Replace ROUTES with the joined output of wm02-routes.py for Market and Dealer. Six market routes come first.
return function(kinds)
local w=workspace.WerkstueckWM02
local p=game.Players:GetPlayers()[1]
local V=require(game.ServerScriptService.WM02Game.Quad)
local routes=game:GetService("HttpService"):JSONDecode([==[ROUTES]==])
-- Drives like a person: full throttle, slower before a bend, looks ahead along the route, backs off when stuck.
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
   drive(if speed>target+7 then -.6 elseif speed>target then 0 else 1,math.clamp(need*1.15/math.deg(V.lock(q,speed)),-1,1))
  end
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
   V.own(rig,nil)
   local top,peak,where=0,0,nil
   local con=game:GetService("RunService").Heartbeat:Connect(function(dt)
    local v=(rig.Chassis.AssemblyLinearVelocity*Vector3.new(1,0,1)).Magnitude
    top=math.max(v,top-V.BRAKE*dt)
    if top-v>peak then peak=top-v where=("%.0f %.0f %.0f at %.0f"):format(rig.Chassis.Position.X,rig.Chassis.Position.Y,rig.Chassis.Position.Z,top) end
   end)
   follow(rig,item[2],function(t,s) V.drive(rig,t,s) end)
   con:Disconnect()
   table.insert(rows,("%s %s %s %ss top %.0f up %.2f peak %.1f (%s)"):format(kind,item[1],if index<=6 then "Market" else "Dealer",tostring(rig:GetAttribute("Seconds")),rig:GetAttribute("MaxSpeed") or 0,rig:GetAttribute("Up") or 0,peak,tostring(where))..(if rig:GetAttribute("Result")=="OK" then "" else " STOP").." backs "..tostring(rig:GetAttribute("Backs"))..(rig:GetAttribute("Contact") or ""))
   f:Destroy() left-=1
  end)
 end
 repeat task.wait(.5) until left==0
 for _,r in rows do table.insert(out,r) end
end end
return table.concat(out,"\n")
end

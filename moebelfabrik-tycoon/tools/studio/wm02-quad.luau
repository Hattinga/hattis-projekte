-- WM-02: reuse the physical chassis and steerable axles. Park until the owner sits.
local templates=game.ServerStorage.WM02Templates
local V={}
-- Hall shelf against the left wall, front towards the hall. Waist height fills first.
local rack=CFrame.new(-38.3/.28,.03/.28,1.5/.28)*CFrame.Angles(0,math.pi/2,0)
local levels={1,2,0,3}
local function weld(p,root)
 p.Massless=true p.CanCollide=false p.CanTouch=false p.CanQuery=false
 p.Anchored=false
 local w=Instance.new("WeldConstraint")
 w.Part0=root w.Part1=p w.Parent=p
end
function V.spawn(player,plot,parent)
 local rig=templates.Rig:Clone()
 rig.Name="Quad"
 rig:SetAttribute("Owner",player.UserId)
 local seat=rig.Seat
 local chassis=rig.Chassis
 for _,p in rig:GetDescendants() do
  if p:IsA("BasePart") then
   p.Transparency=1
   p.Anchored=true
  end
 end
 rig:SetAttribute("TestThrottle",nil)
 rig:SetAttribute("TestSteer",nil)
 local start=plot:GetPivot()*CFrame.new(-19/.28,2.035714,15/.28)*CFrame.Angles(0,math.pi,0)
 rig:PivotTo(start)
 for _,src in templates[plot.Name]:GetChildren() do
  if not src.Name:find("_ATV") then continue end
  local p=src:Clone()
  local side,axle=p.Name:match("_ATV([LR])(%a+)_")
  local root=chassis
  if side and not p.Name:find("Bumper") then
   -- The driver faces local south. Attach each tyre to its closest axle.
   local best=math.huge
   for _,wheel in {rig.WheelFL,rig.WheelFR,rig.WheelRL,rig.WheelRR} do
    local dist=(wheel.Position-p.Position).Magnitude
    if dist<best then best=dist root=wheel end
   end
   p.CFrame=p.CFrame+(root.Position-p.Position)
  end
  weld(p,root)
  p.Parent=rig
 end
 local prompt=seat.DrivePrompt
 local L=require(game.ReplicatedFirst.WMText)
 prompt.AutoLocalize=false
 prompt.ActionText=L.text(player:GetAttribute("WMLanguage"),"ride")
 prompt.ObjectText="Quad"
 prompt.MaxActivationDistance=9
 prompt.RequiresLineOfSight=false
 prompt.KeyboardKeyCode=Enum.KeyCode.F
 seat.CanTouch=false
 seat.Disabled=false
 prompt.Triggered:Connect(function(p)
  if p~=player or seat.Occupant then return end
  local char=p.Character
  local body=char and char:FindFirstChild("HumanoidRootPart")
  local hum=char and char:FindFirstChildOfClass("Humanoid")
  if hum and hum.Health>0 and body and (body.Position-seat.Position).Magnitude<10 then seat:Sit(hum) end
 end)
 local function park(value)
  for _,p in rig:GetDescendants() do
   if p:IsA("BasePart") and not p.Name:find("_ATV") then
    p.AssemblyLinearVelocity=Vector3.zero
    p.AssemblyAngularVelocity=Vector3.zero
    p.Anchored=value
   end
  end
  if not value then
   for _,p in {chassis,rig.WheelFL,rig.WheelFR,rig.WheelRL,rig.WheelRR} do
    if p:CanSetNetworkOwnership() then p:SetNetworkOwner(player) end
   end
  end
 end
 seat:GetPropertyChangedSignal("Occupant"):Connect(function()
  local hum=seat.Occupant
  if hum and hum.Parent~=player.Character then hum.Sit=false return end
  prompt.Enabled=not hum
  park(hum==nil)
 end)
 rig.Parent=parent
 local connection=game:GetService("RunService").Heartbeat:Connect(function()
  if not seat.Occupant then return end
  V.drive(rig,seat.ThrottleFloat,seat.SteerFloat)
 end)
 rig.Destroying:Connect(function() connection:Disconnect() end)
 return rig
end
function V.drive(rig,throttle,steer)
 local joints=rig.Constraints
 local speed=rig.Seat.AssemblyLinearVelocity.Magnitude
 local turn=math.clamp(math.abs(steer),0,1)
 local limit=48-22*math.min(1,turn*2)
 local spin=-throttle*(if throttle>=0 then limit else 10)
 local angle=-steer*32/(1+1.6*(speed/40)^2)
 joints.DriveRL.AngularVelocity=spin joints.DriveRR.AngularVelocity=spin
 joints.SteerFL.TargetAngle=angle joints.SteerFR.TargetAngle=angle
end
function V.display(s)
 local old=s.folder:FindFirstChild("Goods")
 if old then old:Destroy() end
 if not next(s.data.profile.batches) then return end
 local group=Instance.new("Model")
 group.Name="Goods"
 local char=s.player.Character
 for id,b in s.data.profile.batches do
  local small=id:sub(1,6)=="Normal"
  local kind=if small then "Small" else "Large"
  local origin=templates.Cargo[kind.."_Oak"].Position
  -- Sawn goods use the board stack. A normal package holds boards of half the length.
  local length=1
  if b.stage=="Bausatz" then
   kind="Boards" origin=templates.Cargo:GetAttribute("Boards")
   if small then length=.48 end
  end
  local scale=Vector3.new(length,1,1)
  local slot=b.locationId
  local offset=if small then (if slot:sub(-1)=="2" then .16 else -.16) else 0
  local anchor,cf
  if slot=="Bench" or slot=="Output" then
   cf=s.plot:GetPivot()*CFrame.new((if slot=="Bench" then -36 else -34.15)/.28,(if slot=="Bench" then 1.01 else .85)/.28,6/.28)
  elseif slot:sub(1,5)=="Shelf" then
   local n=tonumber(slot:sub(6,6))-1
   cf=s.plot:GetPivot()*rack*CFrame.new(((n%2-.5)*.76+offset)/.28,(.243+.53*levels[n//2+1])/.28,0)
  elseif slot:sub(1,4)=="Hand" then
   anchor=char and char:FindFirstChild("HumanoidRootPart")
   if not anchor then continue end
   cf=anchor.CFrame*CFrame.new(offset/.28,.45,-1.7)
  else
   anchor=s.rig.Chassis
   cf=anchor.CFrame*CFrame.new(offset/.28,.35/.28,.735/.28)
  end
  for _,src in templates.Cargo:GetChildren() do
   if src.Name:match("^"..kind.."_") then
    local p=src:Clone()
    p:SetAttribute("Batch",id)
    p.Size*=scale
    p.CFrame=cf*CFrame.new((src.Position-origin)*scale)*src.CFrame.Rotation
    if anchor then weld(p,anchor) end
    p.Parent=group
   end
  end
 end
 group.Parent=s.folder
end
return V

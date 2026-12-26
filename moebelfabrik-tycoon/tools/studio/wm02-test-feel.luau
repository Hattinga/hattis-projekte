-- Server Play only: how the vehicles pull away, corner and brake, measured on a level plate in the sky. Takes about 25 s.
-- Inject local cars={Van={...}} to try other numbers of WMRigs.cars.
assert(game:GetService("RunService"):IsRunning() and game.PlaceId==79033653140107)
local R=require(game.ReplicatedFirst.WMRigs)
local T=game.ServerStorage.WM02Templates
local beat=game:GetService("RunService").Heartbeat
local folder=Instance.new("Folder") folder.Name="FeelTest" folder.Parent=workspace
local out,left={},0
for i,kind in {"Quad","Pickup","Van","Truck","TruckBig"} do
 for k,v in (cars or {})[kind] or {} do R.cars[kind][k]=v end
 local at=Vector3.new(4600+(i-3)*1100,900,0)
 local plate=Instance.new("Part") plate.Size=Vector3.new(1000,4,2000) plate.Position=at plate.Anchored=true
 plate.CustomPhysicalProperties=PhysicalProperties.new(1,1,0,1,1) plate.Parent=folder
 local rig=T["Rig"..kind]:Clone()
 R.build(rig,kind)
 for _,o in rig:GetDescendants() do if o:IsA("BasePart") then o.Anchored=true end end
 rig:PivotTo(CFrame.new(at+Vector3.new(0,2.2+(rig:GetAttribute("Height") or 1.785714),900)))
 rig.Parent=folder
 left+=1
 task.spawn(function()
  local c=rig.Chassis
  for _,o in rig:GetDescendants() do if o:IsA("BasePart") then o.Anchored=false end end
  for _,o in rig:GetDescendants() do if o:IsA("BasePart") and o:CanSetNetworkOwnership() then o:SetNetworkOwner(nil) end end
  local top=R.cars[kind].top
  local function speed() return (c.AssemblyLinearVelocity*Vector3.new(1,0,1)).Magnitude end
  local function run(seconds,gas,steer,fn) local t=time() while time()-t<seconds do R.drive(rig,gas,steer) if fn and fn(time()-t) then return end beat:Wait() end end
  run(1,0,0)
  local marks={} local pitch=0
  run(6,1,0,function(t) for _,m in {.4,.74,.97} do if not marks[m] and speed()>=m*top then marks[m]=t end end return marks[.97] end)
  local v0,roll,slip,low=speed(),0,0,1e9 local last,turned=c.CFrame.LookVector,0
  run(3,1,1,function(t)
   local l=c.CFrame.LookVector turned+=math.acos(math.clamp(last:Dot(l),-1,1)) last=l
   if t>.5 then roll=math.max(roll,math.abs(math.deg(math.asin(c.CFrame.RightVector.Y)))) low=math.min(low,speed())
    local v=c.CFrame:VectorToObjectSpace(c.AssemblyLinearVelocity) slip=math.max(slip,math.abs(math.deg(math.atan2(v.X,-v.Z)))) end end)
  run(1.5,1,0) local v1=speed() local stop
  run(5,-1,0,function(t) if speed()<2 then stop=t return true end end)
  table.insert(out,("%s top %d: 40%% %.2f, 74%% %.2f, 97%% %.2f s | curve %.0f deg/s, speed %.0f to %.0f, roll %.1f, slip %.1f | %.0f to 0 in %.2f s, up %.2f"):format(kind,top,marks[.4] or -1,marks[.74] or -1,marks[.97] or -1,math.deg(turned)/3,v0,low,roll,slip,v1,stop or -1,c.CFrame.UpVector.Y))
  left-=1
 end)
end
local t=time() repeat task.wait(.2) until left==0 or time()-t>26
folder:Destroy()
return table.concat(out,"\n")

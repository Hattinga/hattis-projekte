-- WM-02: the driver's own device steers the vehicle, LocalScript StarterPlayerScripts.WM02Drive. It owns the physics, so
-- nothing waits for the server. Throttle and steering come from the standard controls: keys, triggers and stick, thumbstick.
local R=require(game.ReplicatedFirst:WaitForChild("WMRigs"))
local player=game.Players.LocalPlayer
-- Nothing below the dead zone, everything from full on. A thumbstick held diagonally still gives most of both.
local function shape(x,dead,full)
 return math.sign(x)*math.clamp((math.abs(x)-dead)/(full-dead),0,1)
end
local rig
game:GetService("RunService").PreSimulation:Connect(function()
 local hum=player.Character and player.Character:FindFirstChildOfClass("Humanoid")
 local seat=hum and hum.SeatPart
 local own=seat and seat:IsA("VehicleSeat") and seat.Parent
 if own and own:GetAttribute("Owner")~=player.UserId then own=nil end
 if rig and rig~=own then R.stop(rig) end
 rig=own
 if not rig then return end
 -- Tests set these two on the server and drive with the real owner.
 R.drive(rig,rig:GetAttribute("TestThrottle") or shape(seat.ThrottleFloat,.15,.8),rig:GetAttribute("TestSteer") or shape(seat.SteerFloat,.08,.95))
end)
-- The view lags behind in bends, so the driver sees the side of the vehicle, and it widens with speed. Both are added after
-- the standard camera and taken off again before its next step, so its own follow, zoom and touch control stay as they are.
local SWING,WIDE,SOFT=.38,9,3.2 -- seconds of the turn it is behind, degrees at full speed, how fast it follows
local gui,run=game:GetService("GuiService"),game:GetService("RunService")
local swing,wide=0,0
local base,fov,seen
local params=RaycastParams.new()
params.FilterType=Enum.RaycastFilterType.Exclude
run:BindToRenderStep("WMDriveViewOff",Enum.RenderPriority.Camera.Value-1,function()
 local camera=workspace.CurrentCamera
 if base and camera.CFrame==seen then camera.CFrame=base end
 if fov then camera.FieldOfView-=fov end
 base,fov=nil,nil
end)
run:BindToRenderStep("WMDriveView",Enum.RenderPriority.Camera.Value+1,function(dt)
 local camera=workspace.CurrentCamera
 local chassis=rig and rig:FindFirstChild("Chassis")
 if camera.CameraType~=Enum.CameraType.Custom or gui.ReducedMotionEnabled then swing=0 wide=0 return end
 -- After getting off the view goes back softly.
 local speed=if chassis then chassis.CFrame.LookVector:Dot(chassis.AssemblyLinearVelocity) else 0
 local k=1-math.exp(-SOFT*dt)
 local turn=if speed>6 then math.clamp(chassis.AssemblyAngularVelocity.Y,-1.6,1.6) else 0
 swing+=(-turn*SWING*math.clamp((speed-6)/20,0,1)-swing)*k
 wide+=(WIDE*math.clamp((speed-15)/50,0,1)-wide)*k
 if wide>.05 then fov=wide camera.FieldOfView+=wide end
 local focus=camera.Focus.Position
 local arm=camera.CFrame.Position-focus
 if math.abs(swing)<.004 or arm.Magnitude<4 then return end
 -- In front of a wall next to the road, not behind it. Posts do not count.
 params.FilterDescendantsInstances=if rig then {rig,player.Character} else {player.Character}
 local to=CFrame.Angles(0,swing,0)
 local way=to*arm
 local hit=workspace:Raycast(focus,way,params)
 if hit and hit.Instance.Transparency<.5 then
  local size=hit.Instance.Size
  if size.X+size.Y+size.Z-math.min(size.X,size.Y,size.Z)-math.max(size.X,size.Y,size.Z)>3 then way=way.Unit*math.max(6,hit.Distance-1) end
 end
 base=camera.CFrame
 camera.CFrame=(to*base.Rotation)+focus+way
 seen=camera.CFrame
end)

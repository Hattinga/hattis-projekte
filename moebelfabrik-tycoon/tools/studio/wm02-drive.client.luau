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

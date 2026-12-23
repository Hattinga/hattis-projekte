-- Client Play only. Start seated on the West quad, empty, facing out at spawn.
assert(game.PlaceId==79033653140107 and game:GetService("RunService"):IsStudio() and game:GetService("RunService"):IsClient())
local p=game.Players.LocalPlayer
local g=p.PlayerGui.WM02HUD.RoadGuide
local q=workspace.WerkstueckWM02.West.Business.Quad
local seat=q.Seat
assert(seat.Occupant and seat.Occupant.Parent==p.Character and g.Visible)
q:SetAttribute("BrakeSeen",nil)
q:SetAttribute("GuideTime",nil)
local rs=game:GetService("RunService")
local t0=time()
local last=q.Chassis.Position
local moving=t0
rs:UnbindFromRenderStep("TestGuide")
rs:BindToRenderStep("TestGuide",201,function()
 local forward=workspace.CurrentCamera.CFrame.LookVector
 local heading=seat.CFrame.LookVector
 local diff=math.atan2(heading.Z*forward.X-heading.X*forward.Z,heading.X*forward.X+heading.Z*forward.Z)
 local angle=math.rad(g.Direction.Rotation)-diff
 angle=math.atan2(math.sin(angle),math.cos(angle))
 local speed=seat.AssemblyLinearVelocity.Magnitude
 local target=math.clamp(49-53*math.abs(angle),9,48)
 local metres=tonumber(g.Distance.Text:match("^%d+"))
 if g.Distance.Text:find("Bremsen") or g.Distance.Text:find("Brake") then q:SetAttribute("BrakeSeen",true) end
 if metres and metres<=22 then target=math.min(target,math.max(7,metres*1.6)) end
 if (q.Chassis.Position-last).Magnitude>4 then moving=time() last=q.Chassis.Position end
 if not g.Visible or not seat.Occupant or time()-moving>4 or time()-t0>65 then
  seat.ThrottleFloat=0 seat.SteerFloat=0
  q:SetAttribute("GuideTime",time()-t0)
  rs:UnbindFromRenderStep("TestGuide")
  return
 end
 seat.ThrottleFloat=math.clamp((target-speed)*.05+target/48,0,1)
 seat.SteerFloat=math.clamp(angle*1.35,-1,1)
end)
return true

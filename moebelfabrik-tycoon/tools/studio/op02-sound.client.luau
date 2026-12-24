-- OP-02: feedback sounds, birds and engines. Local only, driven by what the server replicates.
local A=require(game.ReplicatedFirst:WaitForChild("WMAudio"))
local service=game:GetService("SoundService")
local player=game:GetService("Players").LocalPlayer
local world=workspace:WaitForChild("WerkstueckWM02",60)
if not world then return end
-- Notices of the server carry their text key.
local tones={mates={"done",.4},masterMade={"done",.6},masterSold={"sale",.6},sold={"sale",.4},unlocked={"buy",.5},targetDone={"done",.4},perkBought={"done",.4},restarted={"done",.4},guideDone={"done",.4},bought={"sale",.2},ordered={"sale",.2}}
player:GetAttributeChangedSignal("WMNotice"):Connect(function() task.defer(function()
 local tone=tones[player:GetAttribute("WMNoticeKey") or ""]
 if tone then A.once(service,tone[1],tone[2]) end
end) end)
local gui=player:WaitForChild("PlayerGui"):WaitForChild("WM02HUD",60)
if gui then
 local function button(o) if o:IsA("GuiButton") then o.Activated:Connect(function() A.once(service,"click",.25) end) end end
 gui.DescendantAdded:Connect(button)
 for _,o in gui:GetDescendants() do button(o) end
end
local birds=A.new(service,"birds",.06)
birds:Play()
-- Engines run while somebody sits in the vehicle.
local engines={}
local kinds={Quad=1.25,Pickup=1,Van=.95,Truck=.75,TruckBig=.62}
local function rig(o)
 local base=kinds[o.Name]
 if not base then return end
 -- A vehicle far away has no parts yet. It gets its sound when they arrive.
 local seat=o:FindFirstChild("Seat")
 while not seat and o.Parent do task.wait(1) seat=o:FindFirstChild("Seat") end
 if not seat or engines[seat] then return end
 engines[seat]={base=base,rev=0}
 seat.Destroying:Once(function() engines[seat]=nil end)
end
local function business(f) f.ChildAdded:Connect(rig) for _,o in f:GetChildren() do task.spawn(rig,o) end end
local function plot(p)
 p.ChildAdded:Connect(function(c) if c.Name=="Business" then business(c) end end)
 local f=p:FindFirstChild("Business") if f then business(f) end
end
world.ChildAdded:Connect(plot)
for _,p in world:GetChildren() do plot(p) end
local tick=0
game:GetService("RunService").Heartbeat:Connect(function(dt)
 tick+=dt
 if tick<.05 then return end
 for seat,e in engines do
  local on=seat.Occupant~=nil
  if on or e.sound then
   if not e.sound then e.sound=A.new(seat,"engine",0,130) end
   local speed=seat.AssemblyLinearVelocity.Magnitude
   e.rev+=((if on then .8+math.min(speed,60)/45+math.abs(seat.ThrottleFloat)*.2 else .5)-e.rev)*math.min(1,tick*4)
   e.sound.PlaybackSpeed=e.base*e.rev
   e.sound.Volume+=((if on then .2+math.min(speed,50)/50*.15 else 0)-e.sound.Volume)*math.min(1,tick*5)
   A.set(e.sound,on or e.sound.Volume>.01)
  end
 end
 tick=0
end)

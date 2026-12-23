-- F1 D3: light shafts and dust under the skylights of the first hall. Roblox has no volumetric light, so every shaft is
-- a few nested beams along the sun. Only drawn near the camera, phones get one beam per shaft and no dust.
if game.PlaceId~=79033653140107 then return end
local world=workspace:WaitForChild("WerkstueckWM02",60)
if not world then return end
local M=.28
local phone=game:GetService("UserInputService").TouchEnabled
local NEAR=230
local widths=if phone then {.8} else {1,.72,.44}
local tint=ColorSequence.new(Color3.fromRGB(255,238,206))
local halls={}
-- Middle of the skylights in plot metres (assets/opus/plot/build.py): under the glass and on the floor.
local spots={}
for _,x in {-33,-23,-13} do for _,y in {-4.2,5.25} do table.insert(spots,{x,y}) end end
local function build(group,plot)
 local pivot=plot:GetPivot()
 -- The real sun stands too low for the middle of the hall, so the shafts lean the same way but less.
 local sun=pivot:VectorToObjectSpace(game.Lighting:GetSunDirection())
 local flat=Vector3.new(-sun.X,0,-sun.Z)
 local lean=if flat.Magnitude>.01 then flat.Unit*1.5/M else Vector3.zero
 local base=Instance.new("Part")
 base.Name="LightShafts"
 base.Anchored=true base.CanCollide=false base.CanQuery=false base.CanTouch=false base.Transparency=1 base.CastShadow=false
 base.Size=Vector3.new(27,.2,17)/M
 base.CFrame=pivot*CFrame.new(-23/M,4.2/M,-.5/M)
 local beams={}
 for _,at in spots do
  local top=Vector3.new(at[1]/M,5.9/M,-at[2]/M)
  local a,b=Instance.new("Attachment"),Instance.new("Attachment")
  a.Parent=base b.Parent=base
  a.WorldPosition=pivot*top
  b.WorldPosition=pivot*(Vector3.new(top.X,.1/M,top.Z)+lean)
  for _,w in widths do
   local beam=Instance.new("Beam")
   beam.Attachment0=a beam.Attachment1=b
   beam.FaceCamera=true beam.Segments=1
   beam.Width0=2.6/M*w beam.Width1=3.8/M*w
   beam.Color=tint beam.LightEmission=.7 beam.LightInfluence=0
   beam.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,.9),NumberSequenceKeypoint.new(.55,.95),NumberSequenceKeypoint.new(1,1)})
   beam.Enabled=false beam.Parent=base
   table.insert(beams,beam)
  end
 end
 if not phone then
  local dust=Instance.new("ParticleEmitter")
  dust.Rate=9 dust.Lifetime=NumberRange.new(7,11) dust.Speed=NumberRange.new(.1,.5)
  dust.SpreadAngle=Vector2.new(180,180) dust.Acceleration=Vector3.new(.03,-.12,0)
  dust.Size=NumberSequence.new(.09) dust.LightEmission=.6 dust.LightInfluence=.2 dust.Color=tint
  dust.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,1),NumberSequenceKeypoint.new(.25,.45),NumberSequenceKeypoint.new(.8,.55),NumberSequenceKeypoint.new(1,1)})
  dust.Enabled=false dust.Parent=base
  table.insert(beams,dust)
 end
 base.Parent=workspace
 halls[group]={base=base,beams=beams,on=false}
end
local function drop(group)
 local h=halls[group]
 if h then halls[group]=nil h.base:Destroy() end
end
local function watch(plot)
 local function folder(f)
  if f.Name~="Business" then return end
  local function add(c) if c.Name=="Skylights" and not halls[c] then build(c,plot) end end
  f.ChildAdded:Connect(add)
  f.ChildRemoved:Connect(drop)
  for _,c in f:GetChildren() do add(c) end
 end
 plot.ChildAdded:Connect(folder)
 plot.ChildRemoved:Connect(function(f) for group in halls do if group.Parent==nil or group:IsDescendantOf(f) then drop(group) end end end)
 for _,f in plot:GetChildren() do folder(f) end
end
local names={West=true,Heide=true,Hang=true,Au=true,Muehle=true,Sued=true}
world.ChildAdded:Connect(function(c) if names[c.Name] then watch(c) end end)
for _,c in world:GetChildren() do if names[c.Name] then watch(c) end end
while true do
 task.wait(.5)
 local eye=workspace.CurrentCamera.CFrame.Position
 for group,h in halls do
  if not group:IsDescendantOf(workspace) then drop(group) continue end
  local on=(h.base.Position-eye).Magnitude<NEAR
  if on~=h.on then h.on=on for _,b in h.beams do b.Enabled=on end end
 end
end

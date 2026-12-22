-- OP-01 motion. Purely visual and local: the server keeps owning state, goods and vehicles.
-- Runs beside the WM-02 scripts and only reads what they replicate.
local run=game:GetService("RunService")
local players=game:GetService("Players")
local world=workspace:WaitForChild("WerkstueckWM02",60)
if not world then return end
local M=.28
local REACH=160 -- studs, no motion beyond
local function ease(t) t=math.clamp(t,0,1) return t*t*(3-2*t) end
local function sound(parent,id,volume,looped)
 local s=Instance.new("Sound")
 s.SoundId="rbxassetid://"..id s.Volume=volume s.Looped=looped
 s.RollOffMode=Enum.RollOffMode.InverseTapered
 s.RollOffMinDistance=8 s.RollOffMaxDistance=90
 s.Parent=parent
 return s
end
local plots={}

-- The owner's right hand follows the saw handle, the left one holds the board down.
local function grip(st,owner)
 local c=owner and owner.Character
 local hum=c and c:FindFirstChildOfClass("Humanoid")
 if st.body==c and st.ik then return end
 for _,o in st.ik or {} do o:Destroy() end
 st.ik=nil st.body=nil
 if not hum or hum.RigType~=Enum.HumanoidRigType.R15 then return end
 local handle
 for o in st.tool do if o.Name:find("3855FA") then handle=o end end
 if not handle or not c:FindFirstChild("RightHand") or not c:FindFirstChild("LeftHand") then return end
 local ik={}
 for side,place in {Right=handle.CFrame,Left=st.pivot*CFrame.new(-36.95/M,.93/M,6.3/M)} do
  local goal=Instance.new("Attachment")
  goal.Name="Saw"..side
  goal.Parent=handle
  goal.WorldCFrame=place
  local k=Instance.new("IKControl")
  k.Name="Saw"..side k.Type=Enum.IKControlType.Position
  k.ChainRoot=c[side.."UpperArm"]
  k.EndEffector=c[side.."Hand"]:FindFirstChild(side.."GripAttachment") or c[side.."Hand"]
  local elbow=Instance.new("Attachment")
  elbow.Name="Elbow"..side
  elbow.Position=Vector3.new(if side=="Right" then 3 else -3,-4,1)
  elbow.Parent=c.HumanoidRootPart
  k.Pole=elbow
  k.Target=goal k.Weight=0 k.SmoothTime=.05
  k.Parent=hum
  table.insert(ik,goal) table.insert(ik,elbow) table.insert(ik,k)
  if side=="Left" then st.rest=goal st.restAt=place end
 end
 st.ik=ik st.body=c
end

-- Hand saw: 12 cm stroke along the blade while the plot owner's cargo is being cut.
local STROKE=Vector3.new(0,-.11971,-.99281)*.06/M
local function addTool(st,o)
 if st.tool[o] then return end
 st.tool[o]=o.CFrame
end
local function dust(st)
 local a=Instance.new("Part")
 a.Name="SawDust" a.Anchored=true a.CanCollide=false a.CanQuery=false a.CanTouch=false
 a.Transparency=1 a.CastShadow=false a.Size=Vector3.new(.15,.1,.5)
 a.CFrame=st.pivot*CFrame.new(-36.57/M,.99/M,6/M)
 a.Parent=workspace.CurrentCamera
 local e=Instance.new("ParticleEmitter")
 e.Color=ColorSequence.new(Color3.fromHex("E8BF8C"),Color3.fromHex("C8905B"))
 e.LightEmission=0 e.LightInfluence=1
 e.Texture="rbxasset://textures/particles/smoke_main.dds"
 e.Size=NumberSequence.new({NumberSequenceKeypoint.new(0,.26),NumberSequenceKeypoint.new(1,.1)})
 e.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,0),NumberSequenceKeypoint.new(1,.4)})
 e.Lifetime=NumberRange.new(.35,.7) e.Rate=60
 e.Speed=NumberRange.new(1.5,4) e.SpreadAngle=Vector2.new(55,55)
 e.Acceleration=Vector3.new(0,-22,0) e.Rotation=NumberRange.new(0,360)
 e.Enabled=false e.Parent=a
 return a,e,sound(a,9114769852,.45,true)
end

-- Goods are rebuilt on every sync. Fly a ghost from the last pose of the same batch.
local flights={}
local function watchGoods(st,group)
 task.defer(function()
  local count,since=0,os.clock()
  repeat
   count=#group:GetChildren()
   run.Heartbeat:Wait()
  until (count>0 and #group:GetChildren()==count) or os.clock()-since>1
  if not group.Parent then return end
  local rows={}
  for _,o in group:GetChildren() do
   local id=o:GetAttribute("Batch")
   if id and o:IsA("BasePart") then
    rows[id]=rows[id] or {}
    table.insert(rows[id],o)
   end
  end
  local root=players.LocalPlayer.Character and players.LocalPlayer.Character.PrimaryPart
  for id,list in rows do
   local from=st.last[id]
   local to=list[1].Position
   st.live[id]=list[1]
   -- A sync without a move keeps the pose. Long trips happened while out of view.
   if not from or (from.Position-to).Magnitude<.7 or (from.Position-to).Magnitude>45 then continue end
   if not root or (root.Position-to).Magnitude>REACH then continue end
   local flight={t=0,parts={},origin=from,lead=list[1]}
   for _,o in list do
    local ghost=o:Clone()
    for _,c in ghost:GetChildren() do c:Destroy() end
    ghost.Anchored=true ghost.CanCollide=false ghost.CanQuery=false ghost.CanTouch=false
    ghost.Parent=workspace.CurrentCamera
    o.LocalTransparencyModifier=1
    table.insert(flight.parts,{ghost,o,list[1].CFrame:ToObjectSpace(o.CFrame)})
   end
   table.insert(flights,flight)
  end
 end)
end

-- Bought parts rise out of the floor and settle. Skipped while a saved plot is being restored.
local rises={}
local skip={Goods=true,Quad=true,Gate=true}
local function watchBuild(st,group)
 if skip[group.Name] or not group:IsA("Model") or os.clock()-st.born<4 then return end
 local root=players.LocalPlayer.Character and players.LocalPlayer.Character.PrimaryPart
 if not root or (st.pivot.Position-root.Position).Magnitude>REACH*2 then return end
 -- Streaming delivers the model first and its meshes later.
 local r={t=0,parts={},drop=1.2,group=group}
 local function add(o)
  if not o:IsA("MeshPart") or not o.Anchored then return end
  table.insert(r.parts,{o,o.CFrame})
  r.drop=math.clamp(math.max(r.drop,o.Size.Y*.35),1.2,8)
 end
 for _,o in group:GetDescendants() do add(o) end
 r.link=group.DescendantAdded:Connect(add)
 table.insert(rises,r)
end

-- Handlebar turns with the front axle around the raked steering column.
local BASE=Vector3.new(0,.17,-.42)/M
local AXIS=Vector3.new(0,.245,.105).Unit
local function watchQuad(st,rig)
 local chassis=rig:WaitForChild("Chassis",20)
 local joints=rig:WaitForChild("Constraints",20)
 local servo=joints and joints:WaitForChild("SteerFL",20)
 if not chassis or not servo then return end
 local entry={chassis=chassis,servo=servo,parts={},angle=0,shown=0}
 local function add(o)
  if o:IsA("BasePart") and o.Name:find("_ATVBar_") then
   -- Writing the CFrame of a welded part would drag the whole vehicle. Swap in a local joint.
   local rel=chassis.CFrame:ToObjectSpace(o.CFrame)
   local joint=Instance.new("Weld")
   joint.Name="Steer" joint.Part0=chassis joint.Part1=o joint.C0=rel
   joint.Parent=o
   local function drop(c) if c:IsA("WeldConstraint") then task.defer(c.Destroy,c) end end
   for _,c in o:GetChildren() do drop(c) end
   o.ChildAdded:Connect(drop)
   entry.parts[joint]=rel
  end
 end
 for _,o in rig:GetChildren() do add(o) end
 rig.ChildAdded:Connect(add)
 st.quads[rig]=entry
 rig.Destroying:Once(function() st.quads[rig]=nil end)
end

local function watchPlot(plot)
 if plots[plot] then return end
 local st={plot=plot,pivot=plot:GetPivot(),tool={},last={},live={},quads={},born=os.clock(),blend=0,phase=0}
 plots[plot]=st
 local function folder(f)
  st.born=os.clock() st.last={} st.live={}
  local function child(c)
   if c.Name=="Goods" then watchGoods(st,c)
   elseif c.Name=="Quad" then task.spawn(watchQuad,st,c)
   else watchBuild(st,c) end
  end
  f.ChildAdded:Connect(child)
  f.DescendantAdded:Connect(function(o)
   if o:IsA("BasePart") and o.Name:find("_Cut0Tool_") then task.defer(addTool,st,o) end
  end)
  for _,o in f:GetDescendants() do
   if o:IsA("BasePart") and o.Name:find("_Cut0Tool_") then addTool(st,o) end
  end
  for _,c in f:GetChildren() do child(c) end
 end
 plot.ChildAdded:Connect(function(c) if c.Name=="Business" then folder(c) end end)
 local f=plot:FindFirstChild("Business")
 if f then folder(f) end
end
for _,name in {"West","Heide","Hang","Au","Muehle","Sued"} do
 local plot=world:FindFirstChild(name)
 if plot then watchPlot(plot) end
end
world.ChildAdded:Connect(function(c)
 if c.Name=="West" or c.Name=="Heide" or c.Name=="Hang" or c.Name=="Au" or c.Name=="Muehle" or c.Name=="Sued" then watchPlot(c) end
end)

local function finishFlight(f,i)
 for _,row in f.parts do
  row[1]:Destroy()
  if row[2].Parent then row[2].LocalTransparencyModifier=0 end
 end
 table.remove(flights,i)
 if f.lead.Parent then
  local s=sound(f.lead,9113466745,.3,false)
  s.PlayOnRemove=false s:Play()
  s.Ended:Once(function() s:Destroy() end)
 end
end

run.RenderStepped:Connect(function(dt)
 dt=math.min(dt,.1)
 local camera=workspace.CurrentCamera
 local eye=camera.CFrame.Position
 local busy={}
 for _,p in players:GetPlayers() do
  if p:GetAttribute("WMCargo")=="Busy" then busy[p:GetAttribute("WMPlot") or ""]=p end
 end
 for plot,st in plots do
  local close=(st.pivot.Position-eye).Magnitude<REACH*2
  local on=busy[plot.Name] and close and next(st.tool)~=nil
  st.blend=math.clamp(st.blend+(if on then dt else -dt)*4,0,1)
  if on and not st.dust then st.dust,st.emitter,st.sound=dust(st) end
  if st.dust then
   st.emitter.Enabled=on or false
   if on and not st.sound.Playing then st.sound:Play() elseif not on and st.sound.Playing then st.sound:Stop() end
  end
  if on then grip(st,busy[plot.Name]) end
  if st.blend>0 or st.moving then
   st.phase+=dt*2*math.pi*1.7
   st.moving=st.blend>0
   local shift=st.pivot:VectorToWorldSpace(STROKE)*math.sin(st.phase)*st.blend
   for o,rest in st.tool do
    if o.Parent then o.CFrame=rest+shift else st.tool[o]=nil end
   end
   for _,o in st.ik or {} do if o:IsA("IKControl") then o.Weight=ease(st.blend) end end
   if st.rest and st.rest.Parent then st.rest.WorldCFrame=st.restAt end
   if st.blend==0 then
    for _,o in st.ik or {} do o:Destroy() end
    st.ik=nil st.body=nil st.rest=nil
   end
  end
  for id,o in st.live do
   if o.Parent then st.last[id]=o.CFrame else st.live[id]=nil end
  end
  for _,q in st.quads do
   if not q.chassis.Parent or (q.chassis.Position-eye).Magnitude>REACH then continue end
   local goal=math.rad(math.clamp(q.servo.CurrentAngle,-32,32))*.8
   q.angle+=(goal-q.angle)*(1-math.exp(-dt*14))
   if math.abs(q.angle-q.shown)<.002 then continue end
   q.shown=q.angle
   local turn=CFrame.new(BASE)*CFrame.fromAxisAngle(AXIS,q.angle)*CFrame.new(-BASE)
   for joint,rel in q.parts do
    if joint.Parent then joint.C0=turn*rel else q.parts[joint]=nil end
   end
  end
 end
 for i=#flights,1,-1 do
  local f=flights[i]
  f.t+=dt/.45
  if f.t>=1 or not f.lead.Parent then finishFlight(f,i) continue end
  local a=ease(f.t)
  local goal=f.lead.CFrame
  local cf=f.origin:Lerp(goal,a)+Vector3.new(0,math.sin(a*math.pi)*1.3,0)
  for _,row in f.parts do row[1].CFrame=cf*row[3] end
 end
 for i=#rises,1,-1 do
  local r=rises[i]
  if #r.parts>0 or not r.group.Parent then r.t+=dt/.7 end
  local done=r.t>=1 or not r.group.Parent
  local t=math.min(r.t,1)-1
  local settle=1+2.2*t^3+1.2*t^2 -- ease out with a slight overshoot
  local y=if done then 0 else -r.drop*(1-settle)
  for _,row in r.parts do
   if row[1].Parent then row[1].CFrame=row[2]+Vector3.new(0,y,0) end
  end
  if done then r.link:Disconnect() table.remove(rises,i) end
 end
end)

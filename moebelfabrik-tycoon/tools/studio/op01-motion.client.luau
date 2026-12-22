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

-- Per station, plot metres as (x, height, -y): tool meshes, both hands, stroke, strokes per second.
-- shift lifts the tool out of its rest and over the goods first. Figures from the manifests in assets/opus.
local SAW=Vector3.new(0,-.11971,-.99281)*.06
local WOOD={"E8BF8C","C8905B"}
local stations={
 Saw={tool="_Cut0Tool_",left=Vector3.new(-36.95,.93,6.3),stroke=SAW,rate=1.7,dust=Vector3.new(-36.57,.99,6),color=WOOD,sound=true},
 Sand={tool="Sand0Tool_",right=Vector3.new(-31.39,1.0675,6.16),left=Vector3.new(-32.25,.902,6.32),stroke=Vector3.new(0,0,-.07),rate=1.5,dust=Vector3.new(-31.39,.95,6.05),color=WOOD},
 Assemble={tool="Asm0Tool_",right=Vector3.new(-27.33,1.02,6.297),left=Vector3.new(-28.18,.902,6.32),shift=Vector3.new(0,0,-.018),stroke=Vector3.new(0,0,-.018),rate=1.1},
 Paint={tool="Paint0Tool_",right=Vector3.new(-23.49,1.005,6.446),left=Vector3.new(-24.15,.87,6.46),lift=.06,shift=Vector3.new(-.32,.06,0),stroke=Vector3.new(.16,0,0),rate=.7,mist=Vector3.new(-23.49,1.07,6.295),color={"FF3738","FF3738"}},
 Pack={tool="Pack0Tool_",right=Vector3.new(-19.306,.975,6.414),left=Vector3.new(-20.1,.91,6.44),lift=.08,shift=Vector3.new(-.44,.08,0),stroke=Vector3.new(0,.08,0),rate=.8},
}
-- The owner's right hand follows the tool, the left one holds the goods.
local function grip(st,owner)
 local c=owner and owner.Character
 local hum=c and c:FindFirstChildOfClass("Humanoid")
 if st.body==c and st.ik and st.gripped==st.id then return end
 for _,o in st.ik or {} do o:Destroy() end
 st.ik=nil st.body=nil
 if not hum or hum.RigType~=Enum.HumanoidRigType.R15 then return end
 local def=stations[st.id]
 local handle
 for o in st.tool do if o.Name:find("3855FA") then handle=o end end
 if not handle or not c:FindFirstChild("RightHand") or not c:FindFirstChild("LeftHand") then return end
 local ik={}
 for side,place in {Right=if def.right then st.pivot*CFrame.new(def.right/M) else handle.CFrame,Left=st.pivot*CFrame.new(def.left/M)} do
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
 st.ik=ik st.body=c st.gripped=st.id
end
local function letGo(st)
 for _,o in st.ik or {} do o:Destroy() end
 st.ik=nil st.body=nil st.rest=nil
end

local function toolOf(name)
 for id,def in stations do if name:find(def.tool,1,true) then return id end end
 return nil
end
local function addTool(st,o)
 local list=st.tools[toolOf(o.Name)]
 if not list[o] then list[o]=o.CFrame end
end
local function dust(st,def)
 local a=Instance.new("Part")
 a.Name="SawDust" a.Anchored=true a.CanCollide=false a.CanQuery=false a.CanTouch=false
 a.Transparency=1 a.CastShadow=false a.Size=Vector3.new(.15,.1,.5)
 a.CFrame=st.pivot*CFrame.new((def.dust or def.mist)/M)
 a.Parent=workspace.CurrentCamera
 local e=Instance.new("ParticleEmitter")
 e.Color=ColorSequence.new(Color3.fromHex(def.color[1]),Color3.fromHex(def.color[2]))
 e.LightEmission=0 e.LightInfluence=1
 e.Texture="rbxasset://textures/particles/smoke_main.dds"
 e.Size=NumberSequence.new({NumberSequenceKeypoint.new(0,.26),NumberSequenceKeypoint.new(1,.1)})
 e.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,0),NumberSequenceKeypoint.new(1,.4)})
 e.Lifetime=NumberRange.new(.35,.7) e.Rate=60
 e.Speed=NumberRange.new(1.5,4) e.SpreadAngle=Vector2.new(55,55)
 e.Acceleration=Vector3.new(0,-22,0) e.Rotation=NumberRange.new(0,360)
 if def.mist then
  -- Spray leaves the gun towards the booth.
  a.Size=Vector3.one*.1
  e.EmissionDirection=Enum.NormalId.Front e.SpreadAngle=Vector2.new(9,9)
  e.Speed=NumberRange.new(4,5) e.Lifetime=NumberRange.new(.18,.26) e.Acceleration=Vector3.zero
  e.Size=NumberSequence.new(.08,.45) e.Transparency=NumberSequence.new(.45,1)
 end
 e.Enabled=false e.Parent=a
 return {part=a,emitter=e,sound=if def.sound then sound(a,9114769852,.45,true) else nil}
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
 local st={plot=plot,pivot=plot:GetPivot(),tools={Saw={},Sand={},Assemble={},Paint={},Pack={}},dusts={},last={},live={},quads={},born=os.clock(),blend=0,phase=0}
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
   if o:IsA("BasePart") and toolOf(o.Name) then task.defer(addTool,st,o) end
  end)
  for _,o in f:GetDescendants() do
   if o:IsA("BasePart") and toolOf(o.Name) then addTool(st,o) end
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
  if p:GetAttribute("WMRunning") then busy[p:GetAttribute("WMPlot") or ""]=p end
 end
 for plot,st in plots do
  local close=(st.pivot.Position-eye).Magnitude<REACH*2
  local owner=busy[plot.Name]
  local wanted=owner and owner:GetAttribute("WMRunning")
  -- A new station starts once the tool of the last one is back at rest.
  if wanted and wanted~=st.id and st.blend==0 and stations[wanted] then
   st.id=wanted st.tool=st.tools[wanted] st.phase=0
  end
  local def=stations[st.id]
  if def then
   local on=wanted==st.id and close and next(st.tool)~=nil
   st.blend=math.clamp(st.blend+(if on then dt else -dt)*(if def.lift then 2.5 else 4),0,1)
   if on and def.color and not st.dusts[st.id] then st.dusts[st.id]=dust(st,def) end
   local d=st.dusts[st.id]
   if on then grip(st,owner) end
   if st.blend>0 or st.moving then
    st.phase+=dt*2*math.pi*def.rate
    st.moving=st.blend>0
    local b=st.blend
    local move=def.stroke*math.sin(st.phase)*b*b
    if def.lift then
     -- First straight out of the holder, then across.
     local side=ease((b-.35)/.65)
     move+=Vector3.new(def.shift.X*side,def.shift.Y*ease(b/.35),0)
    elseif def.shift then move+=def.shift*b end
    local shift=st.pivot:VectorToWorldSpace(move/M)
    for o,rest in st.tool do
     if o.Parent then o.CFrame=rest+shift else st.tool[o]=nil end
    end
    if d and def.mist then d.part.CFrame=st.pivot*CFrame.new((def.mist+move)/M) end
    for _,o in st.ik or {} do if o:IsA("IKControl") then o.Weight=ease(b*2) end end
    if st.rest and st.rest.Parent then st.rest.WorldCFrame=st.restAt end
    if b==0 then letGo(st) end
   end
   if d then
    d.emitter.Enabled=(on and st.blend>.8) or false
    if d.sound then
     if on and not d.sound.Playing then d.sound:Play() elseif not on and d.sound.Playing then d.sound:Stop() end
    end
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

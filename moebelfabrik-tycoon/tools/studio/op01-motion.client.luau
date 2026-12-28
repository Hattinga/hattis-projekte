-- OP-01 motion. Purely visual and local: the server keeps owning state, goods and vehicles.
-- Runs beside the WM-02 scripts and only reads what they replicate.
local run=game:GetService("RunService")
local players=game:GetService("Players")
local world=workspace:WaitForChild("WerkstueckWM02",60)
if not world then return end
local M=.28
local REACH=160 -- studs, no motion beyond
local function ease(t) t=math.clamp(t,0,1) return t*t*(3-2*t) end
local A=require(game.ReplicatedFirst:WaitForChild("WMAudio"))
local Yard=require(game.ReplicatedFirst:WaitForChild("WMYard"))
-- Seats, steering and goods in the hands (op01-pose.luau).
local module=script:WaitForChild("Pose",20)
local Pose=if module then require(module) else nil
-- What the automatic machines do with the package on their table (op01-machine.luau).
module=script:WaitForChild("Machine",20)
local Machine=if module then require(module) else nil
local plots={}
-- True place of the parts that are just dropping in. Nobody may take a part in the air for its rest.
local home={}
local function restOf(o) return home[o] or o.CFrame end

-- Per station, plot metres as (x, height, -y): tool meshes, both hands, stroke, strokes per second.
-- shift lifts the tool out of its rest and over the goods first. Figures from the manifests in assets/opus.
local SAW=Vector3.new(0,-.11971,-.99281)*.06
local WOOD={"E8BF8C","C8905B"}
local stations={
 Saw={tool="_Cut0Tool_",left=Vector3.new(-36.95,.93,6.3),stroke=SAW,rate=1.7,dust=Vector3.new(-36.57,.99,6),color=WOOD,sound="saw"},
 Sand={tool="Sand0Tool_",right=Vector3.new(-31.39,1.0675,6.16),left=Vector3.new(-32.25,.902,6.32),stroke=Vector3.new(0,0,-.07),rate=1.5,dust=Vector3.new(-31.39,.95,6.05),color=WOOD,sound="sand"},
 Assemble={tool="Asm0Tool_",right=Vector3.new(-27.33,1.02,6.297),left=Vector3.new(-28.18,.902,6.32),shift=Vector3.new(0,0,-.018),stroke=Vector3.new(0,0,-.018),rate=1.1,sound="drill"},
 Paint={tool="Paint0Tool_",right=Vector3.new(-23.49,1.005,6.446),left=Vector3.new(-24.15,.87,6.46),lift=.06,shift=Vector3.new(-.32,.06,0),stroke=Vector3.new(.16,0,0),rate=.7,mist=Vector3.new(-23.49,1.07,6.295),color={"FF3738","FF3738"},sound="spray"},
 Pack={tool="Pack0Tool_",right=Vector3.new(-19.306,.975,6.414),left=Vector3.new(-20.1,.91,6.44),lift=.08,shift=Vector3.new(-.44,.08,0),stroke=Vector3.new(0,.08,0),rate=1.18,sound="tape"},
}
-- The chair line repeats the stations 1.5 m further right and 10 m further back.
for _,id in {"Saw","Sand","Assemble","Paint","Pack"} do
 local def=table.clone(stations[id])
 if id=="Paint" then def.color={"00AEB2","00AEB2"} end
 for _,key in {"left","right","dust","mist"} do
  if def[key] then def[key]+=Vector3.new(1.5,0,-10) end
 end
 stations["Chair"..id]=def
end
-- The worker's right hand follows the tool, the left one holds the goods.
-- st is one station here, c the owner's or the crew member's figure.
local function grip(st,c)
 local hum=c and c:FindFirstChildOfClass("Humanoid")
 if st.body==c and st.ik then return end
 for _,o in st.ik or {} do o:Destroy() end
 st.ik=nil st.body=nil
 if not hum or hum.RigType~=Enum.HumanoidRigType.R15 then return end
 local def=stations[st.id]
 local handle
 for o in st.tool do if o.Name:find("3855FA") then handle=o end end
 if not handle or not c:FindFirstChild("RightHand") or not c:FindFirstChild("LeftHand") or not c:FindFirstChild("HumanoidRootPart") then return end
 if Pose then Pose.free(c) end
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
 st.ik=ik st.body=c
end
local function letGo(st)
 for _,o in st.ik or {} do o:Destroy() end
 st.ik=nil st.body=nil st.rest=nil
end

local loud={saw=.45,sand=.35,drill=.45,spray=.7,tape=.3}
local bases={"Saw","Sand","Assemble","Paint","Pack"}
-- Both lines use the same meshes, the model they stand in tells them apart.
local function toolOf(o)
 for _,id in bases do
  if o.Name:find(stations[id].tool,1,true) then
   return if o.Parent and o.Parent.Name:sub(1,5)=="Chair" then "Chair"..id else id
  end
 end
 return nil
end
local function addTool(st,o)
 local id=toolOf(o)
 local list=id and st.subs[id].tool
 if not list then return end
 -- A restart destroys the old tools, nobody may hold on to them.
 for t in list do if not t:IsDescendantOf(workspace) then list[t]=nil end end
 if not list[o] then list[o]=restOf(o) end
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
 return {part=a,emitter=e}
end

-- Travel on the automatic lines in seconds, with corners as (x, height, -y). A crew carton takes the lift first.
-- A little longer than the server needs: the next stretch then goes on from the present place without a stop.
local slide={TableLink=6.2,MixGate=2.7}
local corners={}
-- Way of each line from the table line, in metres.
for name,by in {Table={0,0},Closet={43,23.2},Sofa={0,23.2},Vitrine={0,14.4},Bed={43,-3.8},Dresser={43,-12.6}} do
 slide[name.."Belt1"]=6.3 slide[name.."Belt2"]=6.3
 corners[name.."Belt1"]={Yard.point(Vector3.new(-34+by[1],.984,-8.8-by[2])),Yard.point(Vector3.new(-34+by[1],.984,-12.2-by[2]))}
end
slide.TableBelt1=5.3
-- Cartons of the glass cabinets take the high belt to the palletizer.
local high={Vector3.new(-6.39,.984,-26.6),Vector3.new(-6.39,2.814,-26.6),Vector3.new(-6.39,2.814,-32.86),Vector3.new(-6.39,.984,-32.86)}
for i,p in high do high[i]=Yard.point(p) end
-- The gripper of the palletizer carries the carton onto the pallet and slides back. rest is the lower edge of its cups.
local GRIP=Yard.point(Vector3.new(-4.7,1.85,-33.5))
local grips={}
local function gripper(st)
 local f=st.plot:FindFirstChild("Business")
 local group=f and f:FindFirstChild("Palletizer")
 if not group then return nil end
 local g=grips[group]
 if not g then
  g={group=group,pivot=st.pivot,parts={},off=Vector3.zero}
  grips[group]=g
  group.Destroying:Once(function() grips[group]=nil end)
 end
 for _,o in group:GetChildren() do
  local kind=o.Name:match("^R3Pal(Grip)_") or o.Name:match("^R3Pal(Beam)_")
  if kind and not g.parts[o] then g.parts[o]={restOf(o),kind=="Beam"} end
 end
 return g
end
local function moveGrip(g,off)
 off=Vector3.new(math.clamp(off.X,-1.69,.3),math.clamp(off.Y,-1.28,0),if off.X>-.35 then math.clamp(off.Z,-.2,.2) else 0)
 g.off=off
 local all,beam=g.pivot:VectorToWorldSpace(off/M),g.pivot:VectorToWorldSpace(Vector3.new(off.X/M,0,0))
 for o,row in g.parts do if home[o] then continue end o.CFrame=row[1]+(if row[2] then beam else all) end
end
local lifts={
 {Vector3.new(-17.3,.984,5.2),Vector3.new(-17.3,2.684,5.2),Vector3.new(-15.2,2.684,5.2)},
 {Vector3.new(-15.8,.984,-4.8),Vector3.new(-15.8,2.684,-4.8),Vector3.new(-15.2,2.684,-4.8)}
}
-- Down from the high belt of the crew onto the last belt.
local down={Yard.point(Vector3.new(-15.2,2.684,-12.2)),Yard.point(Vector3.new(-15.2,.984,-12.2))}
local function travel(st,slot,from,model)
 if not slot then return nil end
 if model:GetAttribute("Slide") then return model:GetAttribute("Slide") end
 local kind,part=slot:match("^(%u%l+)(%u%a+)%d?$")
 local seconds=slide[slot] or corners[(kind or "").."Belt1"] and part:match("Out$") and part~="Out" and 1.7
  or slot:match("Feed%d$") and 1.1
 -- The last belt of the table line is faster, and the cartons of the crew join it halfway.
 if slot=="TableBelt2" then seconds=if st.pivot:PointToObjectSpace(from.Position).X*M>-20 then 3.2 else 4.7 end
 if not seconds then return nil end
 local via=corners[slot]
 if slot=="TableBelt2" and st.pivot:PointToObjectSpace(from.Position).Y*M>1.9 then via=down end
 if slot=="TableLink" then via=lifts[if st.pivot:PointToObjectSpace(from.Position).Z>0 then 1 else 2] end
 if slot=="MixGate" and st.pivot:PointToObjectSpace(from.Position).Z*M+Yard.shift.North[2]>-30 then via=high end
 return seconds,via
end
-- Point at share a of the way along the corners, at constant speed.
local function along(points,a)
 local total=0
 for i=2,#points do total+=(points[i]-points[i-1]).Magnitude end
 local way=a*total
 for i=2,#points do
  local d=(points[i]-points[i-1]).Magnitude
  if way<=d or i==#points then return points[i-1]:Lerp(points[i],if d>0 then math.min(way/d,1) else 1) end
  way-=d
 end
 return points[1]
end
-- A package that moved is rebuilt. Fly a ghost from its last pose.
local flights={}
local finishFlight,hug
local function watchBatch(st,model)
 -- The pallet on the forklift only appears and disappears.
 if model.Name=="Fork" then return end
 local slot=model:GetAttribute("Slot") or ""
 local id=model.Name:match("%d+$") or model.Name
 -- Goods that lie on a fork or come from it do not fly: the pallet moves with them.
 local still=slot:sub(1,4)=="Fork" or (st.where[id] or ""):sub(1,4)=="Fork"
 local same=st.where[id]==slot
 st.where[id]=slot
 -- It stays where it was until it is clear whether it travels.
 local moved={}
 local before=st.last[id]
 for _,f in flights do if f.id==id and f.st==st and f.at then before=f.at end end
 local first=model:FindFirstChildWhichIsA("BasePart")
 if before and first and first.Anchored and not still and not same then
  local by=before.Position-first.Position
  if by.Magnitude<140 then for _,o in model:GetChildren() do if o:IsA("BasePart") then moved[o]=o.CFrame o.CFrame+=by end end end
 end
 local function show() for o,cf in moved do o.CFrame=cf end table.clear(moved) end
 task.defer(function()
  local count,since=0,os.clock()
  repeat
   count=#model:GetChildren()
   run.Heartbeat:Wait()
  until (count>0 and #model:GetChildren()==count) or os.clock()-since>1
  local list={}
  for _,o in model:GetChildren() do if o:IsA("BasePart") then table.insert(list,o) end end
  show()
  if not model.Parent or #list==0 then return end
  local root=players.LocalPlayer.Character and players.LocalPlayer.Character.PrimaryPart
  -- The name changes with the goods, the number stays.
  local from=st.last[id]
  local to=list[1].Position
  st.live[id]=list[1]
  if Machine then Machine.goods(st,slot,model,list) end
  -- A package that is still on its way goes on from where it is.
  for i=#flights,1,-1 do
   if flights[i].id==id and flights[i].st==st then
    if flights[i].at then from=flights[i].at end
    finishFlight(flights[i],i,true)
   end
  end
  local hand=slot:match("^Crew(%a+)$")
  if hand and hand:sub(1,6)~="Porter" and st.crew[hand] then hug(model,st.crew[hand].model) end
  if still then return end
  -- Assembled furniture and cartons rise from the table when the machine has made them.
  local grow=same and (slot:find("AssembleWork$") or slot:find("PackWork$"))
  if same and not grow then return end
  -- Long trips happened while out of view.
  local seconds,via
  if from and not grow then seconds,via=travel(st,slot,from,model) end
  if not from or not grow and (from.Position-to).Magnitude<.7 or (from.Position-to).Magnitude>(if seconds then 140 else 45) then return end
  if not root or (root.Position-to).Magnitude>REACH then return end
  local flight={t=0,parts={},origin=from,lead=list[1],seconds=seconds,id=id,st=st}
  local low,top=Vector3.one*math.huge,-Vector3.one*math.huge
  for _,o in list do low=low:Min(o.Position-o.Size*.5) top=top:Max(o.Position+o.Size*.5) end
  if grow then flight.grow=low.Y flight.seconds=.5
  elseif slot:match("^%u%l+Out%d+_%d$") and slot:sub(1,3)~="Mix" then
   -- From the end of the belt over the pallet and down.
   local up=math.max(from.Position.Y,to.Y)+.25/M
   flight.seconds=1.4
   flight.points={from.Position,Vector3.new(from.Position.X,up,from.Position.Z),Vector3.new(to.X,up,to.Z),to}
  elseif slot:find("Feed4$") then
   -- The wood goes over the rail of the infeed.
   local up=math.max(from.Position.Y,to.Y)+.12/M
   flight.points={from.Position,Vector3.new(from.Position.X,up,from.Position.Z),Vector3.new(to.X,up,to.Z),to}
  end
  if slot=="MixGate" then local g=gripper(st) if g then g.hold=model end end
  if slot:match("^MixOut") then
   -- Up, across and down below the gripper.
   local up=Vector3.yAxis*(.47/M)
   flight.seconds=2.6
   flight.points={from.Position,from.Position+up,Vector3.new(to.X,from.Position.Y+up.Y,to.Z),to}
   flight.grip=gripper(st)
   flight.top=Vector3.new((low.X+top.X)*.5,top.Y,(low.Z+top.Z)*.5)-to
  end
  if via then
   -- Corners are points below the middle of the package, but the first part can lie beside it.
   local floor=(st.pivot*Vector3.new(0,(if slot=="TableLink" then 2.684 else .984)/M,0)).Y
   local beside=Vector3.new(to.X-(low.X+top.X)*.5,to.Y-floor,to.Z-(low.Z+top.Z)*.5)
   flight.points={from.Position}
   for _,p in via do table.insert(flight.points,st.pivot*(p/M)+beside) end
   table.insert(flight.points,to)
  end
  for _,o in list do
   local ghost=o:Clone()
   -- The sparkles of a masterpiece travel along.
   for _,c in ghost:GetChildren() do if not c:IsA("ParticleEmitter") then c:Destroy() end end
   local glow=o:FindFirstChildWhichIsA("ParticleEmitter")
   if glow then glow.Enabled=false flight.glow=glow end
   ghost.Anchored=true ghost.CanCollide=false ghost.CanQuery=false ghost.CanTouch=false
   ghost.Parent=workspace.CurrentCamera
   o.LocalTransparencyModifier=1
   table.insert(flight.parts,{ghost,o,list[1].CFrame:ToObjectSpace(o.CFrame)})
  end
  table.insert(flights,flight)
 end)
end
local function watchGoods(st,group)
 local function add(model)
  if Pose then Pose.track(model) end
  watchBatch(st,model)
 end
 group.ChildAdded:Connect(add)
 for _,model in group:GetChildren() do add(model) end
end

-- Bought parts drop in one after another like building bricks. Skipped while a saved plot is being restored.
local FALL,TOUCH=.42,.62 -- seconds per piece and the share of it until the first contact
local rises={}
local skip={Goods=true,Quad=true,Pickup=true,Van=true,Truck=true,TruckBig=true,Lift=true,Lift2=true,Gate=true,SupplyDeliver=true,SupplyFetch=true}
local function watchBuild(st,group)
 if skip[group.Name] or group.Name:sub(1,5)=="Guest" or not group:IsA("Model") or os.clock()-st.born<4 then return end
 local root=players.LocalPlayer.Character and players.LocalPlayer.Character.PrimaryPart
 if not root or (st.pivot.Position-root.Position).Magnitude>REACH*2 then return end
 -- Streaming delivers the model first and its meshes later.
 local r={born=os.clock(),parts={},group=group,clicks=0,last=0}
 local function add(o)
  if not o:IsA("MeshPart") or not o.Anchored or o.CanCollide or home[o] then return end
  local row={o=o,home=o.CFrame}
  home[o]=row.home
  table.insert(r.parts,row)
  r.first=r.first or os.clock()
  -- A late one joins the pieces that still wait.
  if r.start then row.at=math.min(os.clock()-r.start,r.span) end
  o.LocalTransparencyModifier=1
 end
 for _,o in group:GetDescendants() do add(o) end
 r.link=group.DescendantAdded:Connect(add)
 table.insert(rises,r)
end
-- From the bottom to the top. The whole build takes 1.2 to 1.8 seconds with any number of pieces.
local function startBuild(r)
 local low,top=math.huge,-math.huge
 for _,row in r.parts do
  local y,h=row.home.Position.Y,row.o.Size.Y*.5
  low=math.min(low,y-h) top=math.max(top,y+h)
 end
 table.sort(r.parts,function(a,b)
  local x,y=a.home.Position.Y,b.home.Position.Y
  if x~=y then return x<y end
  return a.o.Size.Magnitude>b.o.Size.Magnitude
 end)
 r.start=os.clock()
 r.drop=math.clamp((top-low)*.6,5,13)
 -- Floors would fall through the buyer, lamps and ceilings through the roof.
 if r.group.Name:find("Base") or r.group.Name:find("Light") or r.group.Name:find("^Yard") or r.group.Name:find("^Interior") or r.group.Name:find("Roof") then r.drop=.6 end
 r.span=math.clamp(.9+.07*#r.parts,1.2,1.8)-FALL
 for i,row in r.parts do row.at=if #r.parts>1 then (i-1)/(#r.parts-1)*r.span else 0 end
end
-- Always gives every part back, also those that were streamed out or destroyed meanwhile.
local function finishBuild(r)
 r.link:Disconnect()
 for _,row in r.parts do
  row.o.CFrame=row.home
  row.o.LocalTransparencyModifier=0
  home[row.o]=nil
 end
end
local function stepBuild(r)
 local now=os.clock()
 if not r.group.Parent or now-r.born>5 then return true end
 if not r.start then
  -- The meshes of one purchase arrive together or shortly after each other.
  if r.first and now-r.first>.1 then startBuild(r) end
  return false
 end
 local t=now-r.start
 local done=true
 for i,row in r.parts do
  if row.down then continue end
  local u=(t-row.at)/FALL
  if u<1 then done=false end
  if u<0 then continue end
  if not row.shown then row.shown=true row.o.LocalTransparencyModifier=0 end
  local y=0
  if u<TOUCH then y=r.drop*(1-(u/TOUCH)^2)
  else
   if u<1 then local v=(u-TOUCH)/(1-TOUCH) y=v*(1-v)*1.6 else row.down=true end
   if not row.hit then
    row.hit=true
    if r.clicks<10 and now-r.last>.08 and row.o.Parent then
     r.clicks+=1 r.last=now
     A.once(row.o,"click",.3,80).PlaybackSpeed=.8+.4*i/#r.parts
    end
   end
  end
  row.o.CFrame=row.home+Vector3.new(0,y,0)
 end
 return done
end

-- Handlebar and steering wheels turn with the front axle around their column. Every vehicle brings
-- column, door hinges and extra wheels as attributes (assets/opus/v2-vehicles/rig.luau).
local function watchQuad(st,rig)
 local bar={mesh="Bar_",base=rig:GetAttribute("Bar"),axis=rig:GetAttribute("BarAxis"),turn=if rig.Name=="Quad" then .8 else 2.6}
 -- A vehicle far away has no parts yet. Wait until they arrive.
 local chassis,servo
 while rig.Parent do
  chassis=rig:FindFirstChild("Chassis")
  local joints=rig:FindFirstChild("Constraints")
  servo=joints and joints:FindFirstChild("SteerFL")
  if chassis and servo then break end
  task.wait(1)
 end
 if not chassis or not servo then return end
 local entry={chassis=chassis,servo=servo,bar=bar,parts={},angle=0,shown=0,rig=rig,doors={},spins={},open=if rig:GetAttribute("Open") then 1 else 0,swung=0,way=0}
 -- Writing the CFrame of a welded part would drag the whole vehicle. Swap in a local joint. Only its Transform moves: a new
 -- C0 in every frame would rebuild the vehicle and slow it down.
 local function hang(o,root)
  local rel=root.CFrame:ToObjectSpace(o.CFrame)
  local joint=Instance.new("Motor6D")
  joint.Name="Steer" joint.Part0=root joint.Part1=o joint.C0=rel
  joint.Parent=o
  local function drop(c) if c:IsA("WeldConstraint") then task.defer(c.Destroy,c) end end
  for _,c in o:GetChildren() do drop(c) end
  o.ChildAdded:Connect(drop)
  return joint,rel
 end
 local function add(o)
  if not o:IsA("BasePart") then return end
  local hinge,spin=o:GetAttribute("Hinge"),o:GetAttribute("Spin")
  if hinge or spin then
   -- The parts of a trailer hang on its bed.
   local root=if o.Parent==rig then chassis else o.Parent:WaitForChild("Bed",20)
   if not root or not o.Parent then return end
   local joint,rel=hang(o,root)
   if hinge then entry.doors[joint]={rel,CFrame.new(hinge),o:GetAttribute("Axis"),math.rad(o:GetAttribute("Swing"))} entry.swung=-1
   else
    -- The second rear axle of a truck goes up and down with the first one.
    local side=o.Name:match("([LR])Back2_")
    entry.spins[joint]={rel,spin,if root==chassis and side then rig:WaitForChild("WheelR"..side,20) else nil}
   end
  elseif o.Name:find(bar.mesh,1,true) then
   local joint,rel=hang(o,chassis)
   entry.parts[joint]=rel
  end
 end
 for _,o in rig:GetDescendants() do task.spawn(add,o) end
 rig.DescendantAdded:Connect(add)
 st.quads[rig]=entry
 rig.Destroying:Once(function() st.quads[rig]=nil end)
end

-- Crew figures: the server sends the way once, every client walks it on its own.
local moves={walk="rbxassetid://507777826",idle="rbxassetid://507766388"}
-- Both hands on the goods in front of a figure of the crew or a customer. The package moves to the middle of the body.
function hug(goods,body)
 local root,hum=body:FindFirstChild("HumanoidRootPart"),body:FindFirstChildOfClass("Humanoid")
 if not root or not hum then return end
 local low,top,welds=Vector3.one*math.huge,-Vector3.one*math.huge,{}
 for _,o in goods:GetDescendants() do
  local w=o:IsA("Weld") and o.Part0==root and o.Part1 and o or nil
  if w then
   local r,s=w.C0,w.Part1.Size*.5
   local h=Vector3.new(math.abs(r.RightVector.X)*s.X+math.abs(r.UpVector.X)*s.Y+math.abs(r.LookVector.X)*s.Z,math.abs(r.RightVector.Y)*s.X+math.abs(r.UpVector.Y)*s.Y+math.abs(r.LookVector.Y)*s.Z,math.abs(r.RightVector.Z)*s.X+math.abs(r.UpVector.Z)*s.Y+math.abs(r.LookVector.Z)*s.Z)
   low=low:Min(r.Position-h) top=top:Max(r.Position+h) table.insert(welds,w)
  end
 end
 if #welds==0 then return end
 local by=Vector3.new(-(low.X+top.X)*.5,0,0)
 for _,w in welds do w.C0=CFrame.new(by)*w.C0 end
 local made={}
 for _,side in {"Right","Left"} do
  local hand,arm=body:FindFirstChild(side.."Hand"),body:FindFirstChild(side.."UpperArm")
  if not hand or not arm then continue end
  local goal=Instance.new("Attachment")
  goal.Name="Hug"..side
  goal.Position=Vector3.new((if side=="Right" then 1 else -1)*math.min((top.X-low.X)*.5+.1,1.6),low.Y+math.min((top.Y-low.Y)*.4,.5),(low.Z+top.Z)*.5)
  goal.Parent=root
  local k=Instance.new("IKControl")
  k.Name="Hug"..side k.Type=Enum.IKControlType.Position k.ChainRoot=arm k.EndEffector=hand k.Target=goal k.SmoothTime=.08
  k.Parent=hum
  table.insert(made,goal) table.insert(made,k)
 end
 goods.Destroying:Once(function() for _,o in made do o:Destroy() end end)
end
local function watchCrew(st,model)
 local root=model:WaitForChild("HumanoidRootPart",20)
 local hum=model:WaitForChild("Humanoid",20)
 local animator=hum and hum:WaitForChild("Animator",20)
 if not root or not animator then return end
 local entry={model=model,root=root,station=model:GetAttribute("Station"),tracks={}}
 for name,id in moves do
  local a=Instance.new("Animation")
  a.AnimationId=id
  local ok,track=pcall(animator.LoadAnimation,animator,a)
  if ok then
   track.Looped=true
   track.Priority=if name=="walk" then Enum.AnimationPriority.Movement else Enum.AnimationPriority.Idle
   entry.tracks[name]=track
  end
 end
 local function read()
  local text=model:GetAttribute("Walk")
  if not text then return end
  local rows=string.split(text,";")
  local path={start=tonumber(rows[1]),speed=tonumber(rows[2]),points={},lengths={},total=0}
  for i=3,#rows do
   local x,y=rows[i]:match("^(.-),(.+)$")
   local p=Vector3.new(tonumber(x),0,-tonumber(y))
   if #path.points>0 then
    local d=(p-path.points[#path.points]).Magnitude
    table.insert(path.lengths,d) path.total+=d
   end
   table.insert(path.points,p)
  end
  -- The message needs a moment. The figure starts where it stands and catches up softly.
  path.late=math.clamp((workspace:GetServerTimeNow()-path.start)*path.speed,0,2) path.seen=os.clock()
  if path.late>=2 then path.late=0 end
  entry.path=path
 end
 model:GetAttributeChangedSignal("Walk"):Connect(read)
 read()
 if model.Name:sub(1,5)=="Guest" then
  entry.fade=1 entry.guest=true
  task.spawn(function()
   local goods=model:WaitForChild("Goods",600)
   if goods then task.wait() hug(goods,model) end
  end)
 end
 st.crew[entry.station]=entry
 model.Destroying:Once(function() if st.crew[entry.station]==entry then st.crew[entry.station]=nil end end)
end
local function play(entry,name)
 if entry.playing==name then return end
 for id,track in entry.tracks do if id~=name then track:Stop(.2) end end
 local track=entry.tracks[name]
 if track then track:Play(.2) end
 entry.playing=name
end
-- Customers appear and disappear softly at the pavement.
local function fadeGuest(entry,dt)
 local path=entry.path
 local out=false
 if entry.model:GetAttribute("Leaving") and path and path.start then out=(workspace:GetServerTimeNow()-path.start)*path.speed>path.total-1.4 end
 local to=math.clamp(entry.fade+(if out then dt else -dt)*2.5,0,1)
 if to==entry.fade and to==0 then return end
 entry.fade=to
 for _,o in entry.model:GetDescendants() do if o:IsA("BasePart") then o.LocalTransparencyModifier=to end end
end
local function walk(st,entry,dt)
 if entry.guest then fadeGuest(entry,dt) end
 local path=entry.path
 if not path or not path.start then
  play(entry,"idle")
  -- The server turns the figure at its goal, here it does so in a moment.
  local mine,now=entry.mine,entry.root.CFrame
  if mine and entry.root.Anchored then
   if now~=mine then entry.aim=now end
   if entry.aim then
    local k=1-math.exp(-dt*10)
    local cf=mine:Lerp(entry.aim,k)
    if (cf.Position-entry.aim.Position).Magnitude>6 or (cf.Position-entry.aim.Position).Magnitude<.01 and cf.LookVector:Dot(entry.aim.LookVector)>.9999 then cf=entry.aim entry.mine=nil entry.aim=nil else entry.mine=cf end
    entry.root.CFrame=cf
    if entry.mine then entry.mine=entry.root.CFrame end
   end
  end
  return
 end
 local way=(workspace:GetServerTimeNow()-path.start)*path.speed
 if way>=path.total then
  entry.path=nil
  play(entry,"idle")
  return
 end
 way=math.max(way-path.late*(1-ease((os.clock()-path.seen)/.8)),0)
 local i=1
 while i<#path.lengths and way>path.lengths[i] do way-=path.lengths[i] i+=1 end
 local a,b=path.points[i],path.points[i+1]
 local at=a:Lerp(b,if path.lengths[i]>0 then way/path.lengths[i] else 1)/M+Vector3.yAxis*(entry.model:GetAttribute("Rise") or 3)
 local world=st.pivot*at
 local ahead=st.pivot:VectorToWorldSpace(b-a)
 if ahead.Magnitude>.01 then
  -- Turn smoothly at the corners.
  local now=(entry.mine or entry.root.CFrame).LookVector
  local to=math.atan2(-ahead.X,-ahead.Z)
  local from=math.atan2(-now.X,-now.Z)
  local off=(to-from+math.pi)%(2*math.pi)-math.pi
  -- A jack goes backwards instead of turning round on the spot, as in wm02-crew.luau.
  if entry.station:sub(1,6)=="Porter" and math.cos(off)<-.5 then off=(off+2*math.pi)%(2*math.pi)-math.pi end
  entry.root.CFrame=CFrame.new(world)*CFrame.Angles(0,from+off*(1-math.exp(-dt*12)),0)
  entry.mine=entry.root.CFrame entry.aim=nil
 end
 -- On the electric jack the worker stands.
 local ride=entry.model:GetAttribute("Ride")
 play(entry,if ride then "idle" else "walk")
 -- 14 studs a second is the pace of the animation at full speed.
 if not ride and entry.tracks.walk then entry.tracks.walk:AdjustSpeed(math.clamp(path.speed/M/14,.4,1.8)) end
end
-- Forklift: rows of time, x, y, heading and fork height, already with speeding up and braking. Supply truck: with the pitch
-- in the sixth place. The server sends the timetable once.
local lifts2={}
local function watchLift(st,model)
 local truck=model.Name:sub(1,6)=="Supply"
 local root=model:WaitForChild(if truck then "Chassis" else "Root",20)
 local entry={model=model,pivot=st.pivot,root=root,truck=truck and (model:GetAttribute("Rise") or 2.75)}
 if not truck then
  local fork=model:WaitForChild("Fork",20)
  entry.lift=fork and fork:WaitForChild("Joint",20)
  if not entry.lift then return end
  local mast=model:WaitForChild("Mast",20)
  entry.mast=mast and mast:WaitForChild("Joint",20)
 end
 if not root then return end
 -- Wheels roll with the way driven. Only this client turns them.
 entry.wheels={} entry.way=0
 local function wheel(o)
  if not o:IsA("BasePart") or not (if truck then o:GetAttribute("Art") and o.Name:find("^Truck[LR]%a+%d?_") and (o.Name:find("Front") or o.Name:find("Back")) else o.Name:find("^LiftWheel")) then return end
  local rel=root.CFrame:ToObjectSpace(o.CFrame)
  local joint=o:FindFirstChildOfClass("Weld")
  if truck then
   joint=Instance.new("Weld")
   joint.Name="Roll" joint.Part0=root joint.Part1=o joint.C0=rel joint.Parent=o
   for _,c in o:GetChildren() do if c:IsA("WeldConstraint") then c:Destroy() end end
  elseif not joint or joint.Part0~=root then return end
  -- A rim turns as fast as the tyre around it.
  local radius=if truck then .48/M elseif o.Name:find("Front") then .26/M else .21/M
  entry.wheels[joint]={rel,radius}
 end
 for _,o in model:GetDescendants() do wheel(o) end
 model.DescendantAdded:Connect(function(o) task.defer(wheel,o) end)
 local function read()
  local text=model:GetAttribute("Path")
  if not text then return end
  local rows=string.split(text,";")
  local path={start=tonumber(rows[1]),rows={}}
  for i=2,#rows do
   local row=string.split(rows[i],",")
   for k,v in row do row[k]=tonumber(v) end
   table.insert(path.rows,row)
  end
  entry.path=path
 end
 model:GetAttributeChangedSignal("Path"):Connect(read)
 read()
 lifts2[model]=entry
 model.Destroying:Once(function() lifts2[model]=nil end)
 local function sit(figure)
  if figure.Name~="Driver" then return end
  local hum=figure:WaitForChild("Humanoid",20)
  local animator=hum and hum:WaitForChild("Animator",20)
  if not animator then return end
  local a=Instance.new("Animation")
  a.AnimationId="rbxassetid://2506281703"
  local ok,track=pcall(animator.LoadAnimation,animator,a)
  if ok then track.Looped=true track.Priority=Enum.AnimationPriority.Action track:Play(0) end
 end
 model.ChildAdded:Connect(sit)
 for _,c in model:GetChildren() do task.spawn(sit,c) end
end
local function roll(e,cf)
 local d=e.root.CFrame:VectorToObjectSpace(cf.Position-e.root.Position)
 e.root.CFrame=cf
 if d.Magnitude>20 or math.abs(d.Z)<.0005 then return end
 e.way-=d.Z
 for joint,w in e.wheels do
  if not joint.Parent then e.wheels[joint]=nil continue end
  local rel=w[1]
  local now=CFrame.new(rel.Position)*CFrame.Angles(-e.way/w[2]%(2*math.pi),0,0)*rel.Rotation
  joint.C0=now*joint.C1
 end
end
local function driveLift(e,eye)
 local path=e.path
 if path and not e.noise then e.noise=A.new(e.root,if e.truck then "engine" else "lift",if e.truck then .22 else .16,if e.truck then 110 else 70) if e.truck then e.noise.PlaybackSpeed=.8 end end
 if e.noise then A.set(e.noise,path~=nil) end
 if not path then return end
 local now=workspace:GetServerTimeNow()-path.start
 local rows=path.rows
 local last=rows[#rows]
 local a,b,t=last,last,1
 for i=2,#rows do
  if now<rows[i][1] then a,b=rows[i-1],rows[i] t=math.clamp((now-a[1])/math.max(b[1]-a[1],.01),0,1) break end
 end
 if a==last then e.path=nil end
 if e.path and (e.root.Position-eye).Magnitude>REACH*2 then return end
 local function at(k) return a[k]+(b[k]-a[k])*t end
 if e.truck then
  -- Fades in and out at the end of the driveway.
  local fade=math.floor(math.clamp((-54-at(3))/8,0,1)*20)/20
  if fade~=(e.fade or 0) then
   e.fade=fade
   for _,o in e.root:GetConnectedParts(true) do o.LocalTransparencyModifier=fade end
  end
 end
 if e.truck then roll(e,e.pivot*CFrame.new(at(2)/M,e.truck+at(5)/M,-at(3)/M)*CFrame.Angles(0,at(4),0)*CFrame.Angles(at(6),0,0)) return end
 roll(e,e.pivot*CFrame.new(at(2)/M,.02/M,-at(3)/M)*CFrame.Angles(0,at(4),0))
 e.lift.C0=CFrame.new(0,at(5)/M,0)
 if e.mast then e.mast.C0=CFrame.new(0,at(5)/M*.5,0) end
end

local function watchPlot(plot)
 if plots[plot] then return end
 local st={plot=plot,pivot=plot:GetPivot(),subs={},crew={},last={},live={},where={},work={},quads={},born=os.clock()}
 for id in stations do st.subs[id]={id=id,pivot=st.pivot,tool={},blend=0,phase=0} end
 plots[plot]=st
 local function folder(f)
  st.born=os.clock() st.last={} st.live={} st.crew={} st.where={} st.work={}
  local function child(c)
   if c.Name=="Goods" then watchGoods(st,c)
   elseif c:GetAttribute("Kind") then task.spawn(watchQuad,st,c)
   elseif c.Name:sub(1,4)=="Crew" or c.Name:sub(1,5)=="Guest" then task.spawn(watchCrew,st,c)
   elseif c.Name=="Lift" or c.Name=="Lift2" then task.spawn(watchLift,st,c)
   elseif c.Name:sub(1,6)=="Supply" then task.spawn(watchLift,st,c)
   else watchBuild(st,c) end
  end
  f.ChildAdded:Connect(child)
  f.DescendantAdded:Connect(function(o)
   if o:IsA("BasePart") and toolOf(o) then task.defer(addTool,st,o) end
  end)
  for _,o in f:GetDescendants() do
   if o:IsA("BasePart") and toolOf(o) then addTool(st,o) end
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

-- Automatic line: the signal tower shows the state by lamp position and colour, tools turn while it works.
local lit={Run="G",Blocked="Y",NeedSupply="R",NeedWood="R",Free="G",Taken="R"}
local machines={}
local lampColor={G=Color3.fromHex("10B673"),Y=Color3.fromHex("FFBF50"),R=Color3.fromHex("E5484D")}
local function lamps(group,st)
 local m=machines[group]
 if not m then
  m={st=st}
  machines[group]=m
  group.Destroying:Once(function() machines[group]=nil end)
 end
 local state,parts=group:GetAttribute("State"),group:GetChildren()
 if m.state==state and m.count==#parts then return end
 m.state,m.count=state,#parts
 local on=lit[state]
 m.run=state=="Run"
 -- One hum per line, at its middle machine.
 if group.Name:find("Assemble") then
  local spot=group:FindFirstChildWhichIsA("MeshPart")
  if not m.hum and spot and m.run then m.hum=A.new(spot,"hum",.16,70) end
  if m.hum then A.set(m.hum,m.run and spot~=nil) end
 end
 if Machine then Machine.group(m.st,group,restOf) end
 for _,o in parts do
  local lamp=o.Name:match("Lamp(%u)_")
  if lamp then
   o.Material=if lamp==on then Enum.Material.Neon else Enum.Material.SmoothPlastic
   o.Color=if lamp==on then lampColor[lamp] else lampColor[lamp]:Lerp(Color3.new(),.65)
  end
 end
end
task.spawn(function()
 while task.wait(.4) do
  local eye=workspace.CurrentCamera.CFrame.Position
  for _,st in plots do
   if (st.pivot.Position-eye).Magnitude>REACH*3 then st.away=true continue end
   local f=st.plot:FindFirstChild("Business")
   for _,group in if f then f:GetChildren() else {} do
    -- Parts may have streamed out and in again meanwhile.
    if st.away and machines[group] then machines[group].count=nil end
    if group:GetAttribute("State") then lamps(group,st) end
   end
   st.away=nil
  end
 end
end)
function finishFlight(f,i,more)
 if f.glow and f.glow.Parent and not more then f.glow.Enabled=true end
 for _,row in f.parts do
  row[1]:Destroy()
  if row[2].Parent then row[2].LocalTransparencyModifier=0 end
 end
 table.remove(flights,i)
 if f.lead.Parent and not f.seconds and not more then
  A.once(f.lead,"drop",.3,90)
 end
end

-- Hands of a figure that works at a station belong to its tool.
local function atStation(c)
 for _,st in plots do
  for _,sub in st.subs do if sub.body==c then return true end end
 end
 return false
end
local function quadOf(rig)
 for _,st in plots do if st.quads[rig] then return st.quads[rig] end end
 return nil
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
  local running=owner and owner:GetAttribute("WMRunning")
  -- The ways follow the server time, so a figure is in the right place as soon as somebody looks.
  if close then for _,entry in st.crew do if entry.root.Parent then walk(st,entry,dt) end end end
  for id,sub in st.subs do
   local def=stations[id]
   local worker=st.crew[id]
   local body=if running==id then owner.Character
    elseif worker and worker.model:GetAttribute("Working") then worker.model else nil
   local on=body~=nil and close and next(sub.tool)~=nil
   if not on and sub.blend==0 and not sub.moving then
    -- Nothing to do for an idle station, the sound below is already off.
    if sub.dust then sub.dust.emitter.Enabled=false end
    continue
   end
   sub.blend=math.clamp(sub.blend+(if on then dt else -dt)*(if def.lift then 2.5 else 4),0,1)
   if on and def.color and not sub.dust then sub.dust=dust(sub,def) end
   local d=sub.dust
   if on then grip(sub,body) end
   if on and not sub.noise then sub.noise=A.new(next(sub.tool),def.sound,0,90) sub.noise.Looped=true end
   if sub.noise then
    -- The crew works all day, so it is quieter than the owner.
    sub.noise.Volume=loud[def.sound]*(if running==id then 1 else .3)
    if sub.noise.Parent then A.set(sub.noise,on) else sub.noise=nil end
   end
   sub.phase+=dt*2*math.pi*def.rate
   sub.moving=sub.blend>0
   local b=sub.blend
   local move=def.stroke*math.sin(sub.phase)*b*b
   if def.lift then
    -- First straight out of the holder, then across.
    local side=ease((b-.35)/.65)
    move+=Vector3.new(def.shift.X*side,def.shift.Y*ease(b/.35),0)
   elseif def.shift then move+=def.shift*b end
   local shift=st.pivot:VectorToWorldSpace(move/M)
   for o,rest in sub.tool do
    if not o.Parent then sub.tool[o]=nil elseif not home[o] then o.CFrame=rest+shift end
   end
   if d and def.mist then d.part.CFrame=st.pivot*CFrame.new((def.mist+move)/M) end
   for _,o in sub.ik or {} do if o:IsA("IKControl") then o.Weight=ease(b*2) end end
   if sub.rest and sub.rest.Parent then sub.rest.WorldCFrame=sub.restAt end
   if b==0 then letGo(sub) end
   if d then d.emitter.Enabled=(on and b>.8) or false end
  end
  if close then
   for id,o in st.live do
    if o.Parent then st.last[id]=o.CFrame else st.live[id]=nil end
   end
  elseif next(st.last) then st.last={} end
  for _,q in st.quads do
   if not q.chassis.Parent or (q.chassis.Position-eye).Magnitude>REACH then continue end
   local open=if q.rig:GetAttribute("Open") then 1 else 0
   if q.open~=open then q.open=if open>q.open then math.min(1,q.open+dt*1.6) else math.max(0,q.open-dt*1.6) end
   if q.swung~=q.open then
    q.swung=q.open
    local a=ease(q.open)
    for joint,d in q.doors do
     if joint.Parent then joint.Transform=d[1]:Inverse()*d[2]*CFrame.fromAxisAngle(d[3],d[4]*a)*d[2]:Inverse()*d[1] else q.doors[joint]=nil end
    end
   end
   if next(q.spins) then
    q.way+=q.chassis.CFrame.LookVector:Dot(q.chassis.AssemblyLinearVelocity)*dt
    for joint,w in q.spins do
     if not joint.Parent then q.spins[joint]=nil continue end
     local turn=-q.way/w[2]%(2*math.pi)
     local rise=if w[3] and w[3].Parent then math.clamp(q.chassis.CFrame:PointToObjectSpace(w[3].Position).Y+.785714,-.6,.6) else 0
     if w[4]~=turn or math.abs(rise-(w[5] or 0))>.005 then
      w[4]=turn w[5]=rise
      joint.Transform=w[1]:Inverse()*CFrame.new(w[1].Position+Vector3.yAxis*rise)*CFrame.Angles(turn,0,0)*w[1].Rotation
     end
    end
   end
   local goal=math.rad(math.clamp(q.servo.CurrentAngle,-40,40))*q.bar.turn
   q.angle+=(goal-q.angle)*(1-math.exp(-dt*14))
   if math.abs(q.angle-q.shown)<.002 then continue end
   q.shown=q.angle
   local turn=CFrame.new(q.bar.base)*CFrame.fromAxisAngle(q.bar.axis,q.angle)*CFrame.new(-q.bar.base)
   for joint,rel in q.parts do
    if joint.Parent then joint.Transform=rel:Inverse()*turn*rel else q.parts[joint]=nil end
   end
  end
 end
 for model,e in lifts2 do if model.Parent then driveLift(e,eye) end end
 if Machine then Machine.step(dt,eye,home,A) end
 for i=#flights,1,-1 do
  local f=flights[i]
  f.t+=dt/(f.seconds or .45)
  -- The package is being rebuilt for the next stretch: the ghost goes on until the new one is there.
  f.gone=if f.lead.Parent then 0 else (f.gone or 0)+dt
  if f.gone>0 and f.gone<.3 then f.t=math.min(f.t,.999) end
  if f.t>=1 or f.gone>=.3 then finishFlight(f,i) continue end
  local goal=f.lead.CFrame
  local cf
  if f.points then cf=goal.Rotation+along(f.points,f.t)
  elseif f.seconds then cf=goal.Rotation+f.origin.Position:Lerp(goal.Position,f.t)
  else
   local a=ease(f.t)
   cf=f.origin:Lerp(goal,a)+Vector3.new(0,math.sin(a*math.pi)*1.3,0)
  end
  f.at=cf
  for _,row in f.parts do row[1].CFrame=cf*row[3] end
  if f.grow then
   local tall=.25+.75*ease(f.t)
   for _,row in f.parts do
    local full=row[2].Size
    if math.abs(row[2].CFrame.UpVector.Y)>.99 then
     row[1].Size=Vector3.new(full.X,full.Y*tall,full.Z)
     local p=row[2].Position
     row[1].CFrame=row[2].CFrame.Rotation+Vector3.new(p.X,f.grow+(p.Y-f.grow)*tall,p.Z)
    end
   end
  end
  if f.grip then
   local g=f.grip
   local to=g.pivot:PointToObjectSpace(cf.Position+f.top)*M-GRIP
   moveGrip(g,g.off:Lerp(to,if f.t>.15 then 1 else 1-math.exp(-dt*16))) g.busy=os.clock()
  end
 end
 for _,g in grips do
  -- While a carton waits at the gate or comes near it, the gripper is above it.
  local to=if g.hold and g.hold.Parent and g.hold:GetAttribute("Slot")=="MixGate" then Vector3.new(-1.69,0,0) else Vector3.zero
  if (g.off-to).Magnitude>.004 and os.clock()-(g.busy or 0)>.1 then
   local off=g.off:Lerp(to,1-math.exp(-dt*4))
   moveGrip(g,Vector3.new(off.X,g.off.Y*math.exp(-dt*9),off.Z))
  end
 end
 for i=#rises,1,-1 do
  if stepBuild(rises[i]) then finishBuild(rises[i]) table.remove(rises,i) end
 end
 if Pose then Pose.step(dt,eye,REACH,atStation,quadOf) end
end)

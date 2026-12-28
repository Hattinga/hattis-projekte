-- X-08: look of the walk-on pads and the arrows. In the tutorial they lead from step to step, afterwards they only show every
-- green pad the player can pay. The server decides purchases and goals, this only draws.
if game.PlaceId~=79033653140107 then return end
if workspace:GetAttribute("WM02Active")~=true then return end
local run=game:GetService("RunService")
local tweens=game:GetService("TweenService")
local pathing=game:GetService("PathfindingService")
local service=game:GetService("SoundService")
local player=game:GetService("Players").LocalPlayer
local A=require(game.ReplicatedFirst:WaitForChild("WMAudio"))
local L=require(game.ReplicatedFirst:WaitForChild("WMText"))
local map=workspace:WaitForChild("WerkstueckWM02")
local hud=player:WaitForChild("PlayerGui"):WaitForChild("WM02HUD")
local route=require(player.PlayerScripts:WaitForChild("WM02Hud"):WaitForChild("Navigation"))
local function attr(key) return player:GetAttribute("WM"..key) end
local hex=Color3.fromHex
local GREEN,GLOW,AMBER,RED,GREY=hex("10B673"),hex("52FFAF"),hex("FFB01F"),hex("FF6B5E"),hex("8C949E")
local flat=Vector3.new(1,0,1)
local function level(v) return (v*flat).Magnitude end

local folder=Instance.new("Folder")
folder.Name="WMGuideParts"
folder.Parent=workspace
local function part(name,size,color,shape)
 local p=Instance.new("Part")
 p.Name=name p.Anchored=true p.CanCollide=false p.CanTouch=false p.CanQuery=false p.CastShadow=false
 p.Material=Enum.Material.Neon p.Color=color p.Size=size
 if shape then p.Shape=shape end
 p.Parent=folder
 return p
end
local HIDDEN=CFrame.new(0,-400,0)
local function body()
 local c=player.Character
 local root=c and c:FindFirstChild("HumanoidRootPart")
 local hum=c and c:FindFirstChildOfClass("Humanoid")
 if root and hum and hum.Health>0 then return root,hum end
end

-- Pads. Same measures as in the server script: radius of the disc, time to stand on it, height of the anchor.
local DISC,DWELL,LIFT=2.95,.35,.85/.28
-- The upper part of an own pad stands this much higher than built, so there is something to press down.
local RAISE=.34
local moving={Button_10B673=true,Button_3A5167=true,Button_52FFAF=true,Button_FFFFFF=true}
local pads={}
local fill=part("Fill",Vector3.new(.05,1,1),GREEN,Enum.PartType.Cylinder)
local wave=part("Wave",Vector3.new(.05,1,1),GLOW,Enum.PartType.Cylinder)
fill.CFrame=HIDDEN wave.CFrame=HIDDEN
local puff=part("Puff",Vector3.one*.2,GLOW)
puff.Transparency=1
local burst=Instance.new("ParticleEmitter")
burst.Texture="rbxasset://textures/particles/sparkles_main.dds"
burst.Enabled=false
burst.LightEmission=.7
burst.Lifetime=NumberRange.new(.5,.9)
burst.Speed=NumberRange.new(9,16)
burst.SpreadAngle=Vector2.new(55,55)
burst.Acceleration=Vector3.new(0,-22,0)
burst.Rotation=NumberRange.new(0,360)
burst.Size=NumberSequence.new({NumberSequenceKeypoint.new(0,.9),NumberSequenceKeypoint.new(1,0)})
burst.Parent=puff
local function sparkle(at,color,n)
 puff.CFrame=CFrame.new(at)
 burst.Color=ColorSequence.new(color,Color3.new(1,1,1))
 burst:Emit(n)
end
local flatten=CFrame.Angles(0,0,math.pi/2)
local function ground(pad) return pad.CFrame-Vector3.yAxis*LIFT end
local function paint(e)
 if e.body then e.body.Color=(if e.ready then GREEN else GREY):Lerp(Color3.new(),.45) end
 for mesh in e.meshes do
  local top,glow=mesh.Name=="Button_10B673",mesh.Name=="Button_52FFAF"
  if top then mesh.Color=if e.ready then GREEN else GREY
  elseif glow then
   mesh.Material=if e.ready then Enum.Material.Neon else Enum.Material.SmoothPlastic
   mesh.Color=if e.ready then GLOW else GREY:Lerp(Color3.new(),.25)
   e.glow=mesh
  elseif mesh.Name=="Button_FFFFFF" then mesh.Color=if e.ready then Color3.new(1,1,1) else hex("C9CED4") end
 end
end
local function place(e)
 e.drawn=e.depth
 local up=e.pad.CFrame.UpVector*(RAISE-e.depth)
 for mesh,cf in e.meshes do if moving[mesh.Name] then mesh.CFrame=cf+up end end
 if e.body then e.body.CFrame=ground(e.pad)*CFrame.new(0,.16+RAISE-e.depth,0)*flatten end
end
local function drop(e) if e.body then e.body:Destroy() e.body=nil end end
local function collect(e)
 local disc=e.pad:FindFirstChild("Disc")
 local old=e.meshes
 e.meshes={} e.glow=nil
 if not disc then drop(e) return end
 -- Meshes that are already lifted keep the place the server gave them.
 for _,o in disc:GetChildren() do if o:IsA("MeshPart") then e.meshes[o]=old[o] or o.CFrame end end
 if not e.body then
  e.body=part("Body",Vector3.new(.36,5,5),GREEN,Enum.PartType.Cylinder)
  e.body.Material=Enum.Material.SmoothPlastic
 end
 paint(e) place(e)
end
local spent
local function watch(pad)
 if pads[pad] or pad:GetAttribute("WMOwner")~=player.UserId then return end
 local e={pad=pad,meshes={},depth=0,drawn=0,speed=0}
 pads[pad]=e
 local function change()
  local was=e.open
  e.open=pad:GetAttribute("WMOpen")==true
  e.ready=pad:GetAttribute("WMReady")==true
  if was and not e.open and e.touched and os.clock()-e.touched<1.5 then
   -- Bought: the sound of the notice plays anyway, the wave and the sparks belong to the spot.
   local at=ground(pad)
   sparkle(at.Position+Vector3.yAxis,GREEN,26)
   wave.CFrame=at*CFrame.new(0,.3,0)*flatten
   wave.Size=Vector3.new(.05,DISC*1.6,DISC*1.6) wave.Transparency=.15
   tweens:Create(wave,TweenInfo.new(.5,Enum.EasingStyle.Quad,Enum.EasingDirection.Out),{Size=Vector3.new(.05,DISC*4,DISC*4),Transparency=1}):Play()
  elseif e.open and not was then
   local root=body()
   if root and level(root.Position-pad.Position)<=DISC then spent=pad.Position end
  end
  paint(e)
 end
 pad:GetAttributeChangedSignal("WMOpen"):Connect(change)
 pad:GetAttributeChangedSignal("WMReady"):Connect(change)
 pad.ChildRemoved:Connect(function() collect(e) end)
 pad.ChildAdded:Connect(function(disc)
  disc.ChildAdded:Connect(function() if disc.Parent==pad then collect(e) end end)
  collect(e)
 end)
 change() collect(e)
end
map.DescendantAdded:Connect(function(o)
 if o:IsA("BasePart") and o.Name:sub(-3)=="Pad" then task.defer(function() if o.Parent and o:GetAttribute("WMPrice") then watch(o) end end) end
end)
map.DescendantRemoving:Connect(function(o) if pads[o] then drop(pads[o]) pads[o]=nil end end)
for _,o in map:GetDescendants() do if o:IsA("BasePart") and o:GetAttribute("WMPrice") then watch(o) end end

local since,on,fresh=0,nil,true
local shown=false
local function drawPads(dt)
 local root,hum=body()
 local at=root and root.Position
 local free=root~=nil and not hum.SeatPart and not root.Anchored
 local pulse=.5+.5*math.sin(os.clock()*4)
 local stand
 if spent and (not at or level(at-spent)>DISC) then spent=nil end
 for pad,e in pads do
  if not e.open then continue end
  local dist=if at then (pad.Position-at).Magnitude else math.huge
  local below=free and level(pad.Position-at)<=DISC and math.abs(pad.Position.Y-at.Y)<3.5
  if below then stand=e end
  -- A spring: quick down, a little bounce on the way back.
  local want=if below then RAISE-.02 else 0
  if e.depth~=want or e.speed~=0 then
   local step=math.min(dt,1/30)
   e.speed+=((want-e.depth)*420-e.speed*24)*step
   e.depth+=e.speed*step
   if math.abs(e.depth-want)<.003 and math.abs(e.speed)<.02 then e.depth=want e.speed=0 end
   if math.abs(e.depth-e.drawn)>.004 or e.speed==0 then place(e) end
  end
  if e.glow and e.ready and dist<90 then e.glow.Color=GLOW:Lerp(GREEN,pulse*.75) end
 end
 -- The fill grows while the player stands still long enough for the server.
 if stand~=on then
  on=stand since=os.clock()
  if stand then stand.wait=nil end
  if stand and fresh then spent=stand.pad.Position end
 end
 fresh=not free
 if stand and not spent then
  local a=math.min(1,(os.clock()-since)/DWELL)
  stand.touched=os.clock()
  local width=math.max(.2,a*DISC*1.42)
  fill.Color=if stand.ready then GLOW else RED
  fill.Transparency=.1
  fill.Size=Vector3.new(.05,width,width)
  fill.CFrame=ground(stand.pad)*CFrame.new(0,.41+RAISE-stand.depth,0)*flatten
  shown=true
  if a==1 then stand.wait=(stand.wait or os.clock()) if os.clock()-stand.wait>.25 then spent=stand.pad.Position stand.wait=nil end end
 elseif shown then
  shown=false
  fill.CFrame=HIDDEN
 end
end

-- Arrows. A fixed pool: every chevron is two bars, the big arrow is a bar and two wedges.
local COUNT=9
local bars,frames={},{}
-- Neon washes out on the light yard, so the colour is a deep orange.
local ORANGE=hex("FF6A00")
for i=1,COUNT*2 do bars[i]=part("Chevron",Vector3.new(.7,.1,2.2),ORANGE) frames[i]=HIDDEN end
local function newArrow(color,parent)
 local a={size=0,shaft=part("Arrow",Vector3.one,color),tipL=Instance.new("WedgePart"),tipR=Instance.new("WedgePart")}
 for _,p in {a.tipL,a.tipR} do
  p.Name="Arrow" p.Anchored=true p.CanCollide=false p.CanTouch=false p.CanQuery=false p.CastShadow=false
  p.Material=Enum.Material.Neon p.Color=color
 end
 for _,p in {a.shaft,a.tipL,a.tipR} do p.CFrame=HIDDEN p.Parent=parent end
 return a
end
local zone=part("Zone",Vector3.new(1,.1,1),GREEN)
local big=Instance.new("Model")
big.Name="Target"
big.Parent=folder
local main=newArrow(AMBER,big)
-- One green arrow for each of the closest pads that can be paid.
local MOST=8
local marks=Instance.new("Model")
marks.Name="Pads" marks.Parent=folder
local padArrows={}
for i=1,MOST do padArrows[i]=newArrow(GREEN,marks) end
zone.CFrame=HIDDEN zone.Transparency=.72
local function outline(name,transparency)
 local h=Instance.new("Highlight")
 h.Name=name h.FillColor=AMBER h.OutlineColor=Color3.new(1,1,1)
 h.FillTransparency=transparency h.OutlineTransparency=.1
 h.Enabled=false h.Parent=folder
 return h
end
-- The arrow shines through walls, the thing to use only gets a frame.
local far=outline("ArrowLight",.35)
far.Adornee=big
local mark=outline("ThingLight",.8)
mark.DepthMode=Enum.HighlightDepthMode.Occluded
local near=outline("PadLight",.35)
near.FillColor=GREEN near.Adornee=marks

local look=RaycastParams.new()
look.FilterType=Enum.RaycastFilterType.Exclude
look.RespectCanCollide=true
local function floor(p,up)
 local hit=workspace:Raycast(p+Vector3.yAxis*(up or 6),Vector3.yAxis*-(40+(up or 6)),look)
 return if hit then hit.Position else p-Vector3.yAxis*2.5
end

-- What to do right now, derived from the goal of the server and where the player and the vehicle are.
local PAD={getKit=true,buildNext=true,restartReady=true}
local TASK={Saw="hintSaw",Sand="hintSand",Assemble="hintAssemble",Paint="hintPaint",Pack="hintPack"}
-- What a station takes, for goods that are on the vehicle and not in the hands.
local TAKES={{"Assemble$","Schrauben"},{"Paint$","Lack"},{"Pack$","Verpackung"},{"Pallet$","Leerpalette"}}
-- How far the vehicle may stand from a station, a little less than operate() of WM02Game allows.
local function reachOf(what,kind)
 what=what or ""
 if TASK[(what:gsub("^Chair",""))] then return 32 end
 if what:find("^HallShelf") and attr("CrewPorter"..what:sub(10)) then return 150 end
 return if kind=="TruckBig" then 66 else 46
end
local function business()
 local plot=map:FindFirstChild(attr("Plot") or "")
 return plot and plot:FindFirstChild("Business"),plot
end
local function bayOf(name)
 local site=map:FindFirstChild(name)
 if not site then return end
 local mine=attr("Bay") or ""
 local pick=if mine:sub(1,-2)==name then tonumber(mine:sub(-1)) else nil
 if not pick then
  for _,i in {2,3,1,4} do
   local bay=site:FindFirstChild("Bay"..i)
   if not bay or not bay:GetAttribute("WMReserved") then pick=i break end
  end
  -- All of them taken: the way to the shop is still the right one.
  pick=pick or 2
 end
 local at=pick and site:GetAttribute("Bay"..pick)
 return at and CFrame.new(at)*site:GetPivot().Rotation
end
local function resolve(root,hum)
 local goal,what,target,dest=attr("Goal"),attr("GoalIcon"),attr("Target"),attr("Destination")
 local own,plot=business()
 if not goal or typeof(target)~="Vector3" or not own then return end
 local kind=attr("Vehicle") or "Quad"
 local rig=own:FindFirstChild(kind)
 local trailer=rig and rig:FindFirstChild("Trailer")
 -- What carries the goods: the trailer of a tractor. Nobody has to climb over it.
 local chassis=rig and (trailer and trailer:FindFirstChild("Bed") or rig:FindFirstChild("Chassis"))
 local front=rig and rig:FindFirstChild("Chassis")
 local seat=hum.SeatPart
 local shop=dest=="Market" or dest=="Dealer"
 local parkedAt=(attr("Bay") or ""):sub(1,-2)
 local quad=kind=="Quad"
 local away=level(target-root.Position)
 local work=goal=="process" or goal=="fill"
 local station=work or goal=="collect" or goal=="working"
 local hint=if PAD[goal] then "hintPad"
  elseif goal=="working" then "hintWait"
  elseif goal=="process" then TASK[what] or TASK[(what or ""):gsub("^Chair","")]
  elseif goal=="fill" then "hintFill"
  elseif goal=="collect" then (if what=="Saw" then "hintBoards" else "hintTake")
  elseif goal=="stow" then "hintLoad" elseif goal=="stowVehicle" then "hintLoadCar"
  elseif goal=="toMarket" then "hintBuy" elseif goal=="buySupply" then "hintSupply"
  elseif goal=="toDealer" then "hintSell" else goal
 local function to(hint,picture,at,extra)
  local r=extra or {}
  r.hint=hint r.icon=picture r.at=at r.dest=dest
  return r
 end
 local function off() return to("hintOff",kind,chassis.Position,{still=true}) end
 if seat and seat:IsA("VehicleSeat") and chassis and seat:IsDescendantOf(rig) then
  if shop then
   local bay=bayOf(dest)
   if not bay then return end
   local field={bay=bay,drive=true}
   if parkedAt==dest then
    if dest=="Market" then return off() end
    return to(hint,what,bay.Position,{bay=bay,still=true})
   end
   return to(if level(bay.Position-root.Position)<70 then "hintPark" else "hintDrive",kind,bay.Position,field)
  end
  if kind=="TruckBig" and (goal=="parkBig" or goal:match("^parkDock")) then
   return to(hint,kind,target,{drive=away>50,still=away<=50,spot=target})
  end
  if goal=="stow" or goal=="stowVehicle" or (if station then level(chassis.Position-target)<reachOf(what,kind) else away<50) then return off() end
  return to("hintDrive",kind,target,{drive=true})
 end
 local function ride()
  if not chassis then return to("hintDrive",what,target,{drive=true}) end
  local at=front or chassis
  return to(if quad then "hintRide" else "hintRideCar",kind,at.Position,{thing=rig,high=4,side=at.CFrame.RightVector})
 end
 if dest=="Market" then
  if away<(if parkedAt==dest then 320 else 150) then return to(hint,what,target,{spot=target}) end
  return ride()
 elseif dest=="Dealer" then
  local bay=bayOf(dest)
  if not bay then return end
  if parkedAt==dest and level(bay.Position-root.Position)<150 then return to(hint,what,bay.Position,{bay=bay}) end
  return ride()
 end
 if goal=="stow" or goal=="stowVehicle" then
  return if chassis then to(hint,kind,chassis.Position,{thing=rig,high=4,side=chassis.CFrame.RightVector}) else nil
 end
 if chassis then
  if kind=="TruckBig" and (goal=="parkBig" or goal:match("^parkDock")) then return ride() end
  if away>200 and level(chassis.Position-root.Position)<away then return ride() end
  -- Goods on the vehicle only count when it stands beside the station.
  local free=(attr("Hand") or 0)==0
  if goal=="fill" and not free then
   for _,row in TAKES do
    if (what or ""):find(row[1]) then free=not (attr("HandItems") or ""):find(row[2],1,true) and (attr("RackItems") or ""):find(row[2],1,true)~=nil end
   end
  end
  if work and free and (attr("Rack") or 0)>0 and level(chassis.Position-target)>reachOf(what,kind) then return ride() end
 end
 if PAD[goal] then
  local pad=own:FindFirstChild((if goal=="buildNext" then what else "Starter").."Pad")
  return to(hint,if goal=="getKit" then "Starter" else what,target,{thing=pad and pad:FindFirstChild("Disc"),high=6,pad=true})
 end
 return to(hint,what,target,{thing=station and own:FindFirstChild(if what=="Saw" then "Starter" else what) or nil,front=station and plot:GetPivot().ZVector or nil,still=goal=="working"})
end

-- The way: points on the ground with their distance from the start.
local way,along,length,place={}, {},0,1
local wayKey,wayTarget,wayRoad
local busy,nextPath=false,0
local function clearWay() way,along,length,place={}, {},0,1 wayKey=nil end
local function add(p)
 local last=way[#way]
 if last then
  local gap=(p-last).Magnitude
  if gap<.3 then return end
  length+=gap
 end
 table.insert(way,p)
 table.insert(along,length)
end
local function straight(from,goal)
 local n=math.clamp(math.ceil((goal-from).Magnitude/9),1,12)
 for i=0,n do add(floor(from:Lerp(goal,i/n))) end
end
local function walkTo(root,step)
 busy=true
 local from,tries=root.Position,{}
 if step.front then table.insert(tries,step.at+step.front*7) end
 if step.side then
  local side=step.side*(if (from-step.at):Dot(step.side)>0 then 6 else -6)
  table.insert(tries,step.at+side) table.insert(tries,step.at-side)
 end
 table.insert(tries,step.at)
 local back=(from-step.at)*flat
 if back.Magnitude>8 then table.insert(tries,step.at+back.Unit*7) end
 local points
 for _,goal in tries do
  local path=pathing:CreatePath({AgentRadius=2,AgentHeight=5,AgentCanJump=false})
  if pcall(path.ComputeAsync,path,from,goal) and path.Status==Enum.PathStatus.Success then points=path:GetWaypoints() break end
 end
 busy=false
 return points
end
local function findWay(root,step)
 local key=if step.drive then "road" else "foot"
 local target=step.at
 local moved=wayTarget and (wayTarget-target).Magnitude>4
 local here=root.Position
 local lost=#way>1 and level(here-(way[place] or here))>(if step.drive then 34 else 13)
 local now=os.clock()
 -- One step away there is nothing left to show.
 if not step.drive and level(target-here)<(if step.pad then 5 else 9) then clearWay() return end
 if key~=wayKey or moved then clearWay() elseif not lost and #way>1 then
  if not step.drive then return end
 elseif now<nextPath then return
 elseif lost then clearWay() end
 if step.drive then
  -- The road is extended ahead of the driver, so only new points need a look at the ground.
  if #way==0 then add(floor(here)) wayRoad=here end
  wayKey=key wayTarget=target nextPath=now+.6
  for _=1,6 do
   if not wayRoad or length-(along[place] or 0)>150 then return end
   local nextOne=route(wayRoad,step.dest,target)
   local ending=(nextOne-target).Magnitude<.5
   local a=wayRoad
   local n=math.max(1,math.ceil(level(nextOne-a)/13))
   for i=1,n do
    local p=a:Lerp(nextOne,i/n)
    add(floor(Vector3.new(p.X,way[#way].Y,p.Z),14))
   end
   if ending or level(nextOne-a)<1 then wayRoad=nil else wayRoad=Vector3.new(nextOne.X,way[#way].Y,nextOne.Z) end
  end
  return
 end
 if busy then return end
 wayKey=key wayTarget=target nextPath=now+1.5
 task.spawn(function()
  local points=walkTo(root,step)
  if wayKey~=key or wayTarget~=target then return end
  clearWay() wayKey=key wayTarget=target
  if points then for _,p in points do add(p.Position) end else straight(here,target) end
 end)
end
local function pointAt(s,from)
 for i=from,#way-1 do
  if along[i+1]>=s then
   local span=along[i+1]-along[i]
   return way[i]:Lerp(way[i+1],(s-along[i])/span),(way[i+1]-way[i]).Unit,i
  end
 end
end
local dim,wide={},1
local drawn=false
local function drawWay(here,driving,hide)
 local on=not hide and #way>1
 if on then
  -- Where on the way the player is: the closest of the next few pieces.
  local best,s=math.huge,0
  for i=math.max(1,place-1),math.min(#way-1,place+6) do
   local a,b=way[i],way[i+1]
   local edge=(b-a)*flat
   local u=math.clamp(((here-a)*flat):Dot(edge)/math.max(.01,edge:Dot(edge)),0,1)
   local d=level(a:Lerp(b,u)-here)
   if d<best-.01 then best=d place=i s=along[i]+(along[i+1]-along[i])*u end
  end
  local gap,k=if driving then 12 else 6.6,if driving then 1.9 else 1.4
  local first=s+(if driving then 13 else 3)
  local flow=(os.clock()*(if driving then 16 else 6))%gap
  local n=math.ceil((first-flow)/gap)
  local piece=place
  for i=1,COUNT do
   local at=(n+i-1)*gap+flow
   local p,dir,found=pointAt(at,piece)
   local l,r=i*2-1,i*2
   -- The last one ends before the target.
   if p and at<length-2 then
    piece=found
    local cf=CFrame.lookAt(p+Vector3.yAxis*(if driving then .3 else .22),p+Vector3.yAxis*(if driving then .3 else .22)+dir)
    frames[l]=cf*CFrame.new(-.62*k,0,.6*k)*CFrame.Angles(0,-math.pi/4,0)
    frames[r]=cf*CFrame.new(.62*k,0,.6*k)*CFrame.Angles(0,math.pi/4,0)
    local edge=math.min(at-first+1,(n+COUNT-1)*gap+flow-at+gap*.4)/gap
    local fade=math.floor((1-math.clamp(edge,0,1))*8)/8
    if dim[i]~=fade then dim[i]=fade bars[l].Transparency=fade bars[r].Transparency=fade end
   else frames[l]=HIDDEN frames[r]=HIDDEN end
  end
  if wide~=k then wide=k for _,b in bars do b.Size=Vector3.new(.7*k,.1,2.2*k) end end
 elseif drawn then
  for i=1,COUNT*2 do frames[i]=HIDDEN end
 end
 if on or drawn then workspace:BulkMoveTo(bars,frames,Enum.BulkMoveMode.FireCFrameChanged) end
 drawn=on
end
local function drawArrow(a,step,camera,phase)
 local top=step.at+Vector3.yAxis*(step.high or 3.5)
 local eye=(camera.CFrame.Position-top)
 local k=math.floor(math.clamp(eye.Magnitude/42,.8,7)*4)/4
 if k~=a.size then
  a.size=k
  a.shaft.Size=Vector3.new(.9,2,1.1)*k
  a.tipL.Size=Vector3.new(.9,1.7,1.5)*k a.tipR.Size=a.tipL.Size
 end
 local bounce=math.abs(math.sin(os.clock()*3.4+(phase or 0)))*1.1*k
 local face=eye*flat
 local cf=CFrame.new(top+Vector3.yAxis*(bounce+.85*k))*(if face.Magnitude>.1 then CFrame.lookAt(Vector3.zero,face).Rotation*CFrame.Angles(0,math.pi/2,0) else CFrame.identity)
 a.tipL.CFrame=cf*CFrame.new(0,0,-.75*k)*CFrame.Angles(0,0,math.pi)
 a.tipR.CFrame=cf*CFrame.new(0,0,.75*k)*CFrame.Angles(0,math.pi,0)*CFrame.Angles(0,0,math.pi)
 a.shaft.CFrame=cf*CFrame.new(0,1.85*k,0)
 a.shown=true
end
local function hideArrow(a)
 if not a.shown then return end
 a.shown=false
 for _,p in {a.shaft,a.tipL,a.tipR} do p.CFrame=HIDDEN end
end
-- After the tutorial: the closest pads that can be paid, an arrow above each one and around the feet a small one towards it.
local spots={}
local function findSpots(at)
 table.clear(spots)
 for pad,e in pads do
  if e.open and e.ready and pad.Parent then table.insert(spots,{at=pad.Position,high=6,far=level(pad.Position-at)}) end
 end
 table.sort(spots,function(a,b) return a.far<b.far end)
 for i=#spots,MOST+1,-1 do spots[i]=nil end
end
local RING=5.4
local function drawRing(root,hum)
 local on=root~=nil and #spots>0 and not hum.SeatPart
 local used={}
 if on then
  local here=root.Position
  local ground=here.Y-root.Size.Y*.5-hum.HipHeight+.2
  local radius=RING+.35*math.sin(os.clock()*4)
  for _,s in spots do
   local d=(s.at-here)*flat
   if d.Magnitude<RING*2 then continue end
   local dir=d.Unit
   -- Only a hint for the three nearest directions, the arrows above the pads show all of them.
   local free=#used<3
   for _,u in used do if u:Dot(dir)>.6 then free=false end end
   if not free then continue end
   table.insert(used,dir)
   local p=Vector3.new(here.X,ground,here.Z)+dir*radius
   local cf=CFrame.lookAt(p,p+dir)
   local i=#used
   frames[i*2-1]=cf*CFrame.new(-.33,0,.32)*CFrame.Angles(0,-math.pi/4,0)
   frames[i*2]=cf*CFrame.new(.33,0,.32)*CFrame.Angles(0,math.pi/4,0)
   if dim[i]~=0 then dim[i]=0 bars[i*2-1].Transparency=0 bars[i*2].Transparency=0 end
  end
  if wide~=.8 then wide=.8 for _,b in bars do b.Size=Vector3.new(.32,.08,1.18) end end
 end
 if #used==0 and not drawn then return end
 for i=#used*2+1,COUNT*2 do frames[i]=HIDDEN end
 workspace:BulkMoveTo(bars,frames,Enum.BulkMoveMode.FireCFrameChanged)
 drawn=#used>0
end
local tint
local function colour(c) if tint~=c then tint=c for _,b in bars do b.Color=c end end end

-- Pop-up in the middle for every sale of the tutorial.
local pop=Instance.new("ScreenGui")
pop.Name="WM02Pop" pop.ResetOnSpawn=false pop.AutoLocalize=false pop.DisplayOrder=6 pop.Enabled=false
local text=Instance.new("TextLabel",pop)
text.AnchorPoint=Vector2.one*.5
text.Position=UDim2.fromScale(.5,.34)
text.Size=UDim2.fromOffset(320,64)
text.BackgroundTransparency=1
text.Font=Enum.Font.GothamBlack
text.TextSize=44
text.TextColor3=hex("FFFCF1")
local edge=Instance.new("UIStroke",text)
edge.Color=GREEN edge.Thickness=4
local grow=Instance.new("UIScale",text)
pop.Parent=player.PlayerGui
local bonus=attr("GuideBonus") or 0
local lastStep=attr("Guide")
local shows=0
player:GetAttributeChangedSignal("WMGuide"):Connect(function()
 local step=attr("Guide")
 local before,won=lastStep,bonus
 lastStep=step bonus=attr("GuideBonus") or 0
 if not before or not step or before<1 or step<=before then return end
 shows+=1
 local current=shows
 text.Text=L.text(attr("Language"),"bonus").." +$ "..won
 pop.Enabled=true
 grow.Scale=.3 text.TextTransparency=0 edge.Transparency=0
 tweens:Create(grow,TweenInfo.new(.45,Enum.EasingStyle.Back,Enum.EasingDirection.Out),{Scale=1}):Play()
 A.once(service,"done",.5)
 local root=body()
 for i=1,3 do
  if root then sparkle(root.Position+Vector3.yAxis*2,({GREEN,AMBER,hex("5AA9FF")})[i],18) end
  task.wait(.18)
 end
 task.wait(1.1)
 if shows~=current then return end
 tweens:Create(text,TweenInfo.new(.35),{TextTransparency=1}):Play()
 tweens:Create(edge,TweenInfo.new(.35),{Transparency=1}):Play()
 task.wait(.4)
 if shows==current then pop.Enabled=false end
end)

local step,nextLook=nil,0
local function think(root,hum)
 local guide=attr("Guide")
 local teaching=attr("Starter")==false or guide~=nil and guide>=1 and guide<=5
 step=if teaching then resolve(root,hum) else nil
 hud:SetAttribute("Hint",if step then step.hint else nil)
 hud:SetAttribute("HintIcon",if step then step.icon else nil)
 hud:SetAttribute("HintAt",if step then step.at else nil)
 -- Switched off in the settings. The card of the tutorial stays.
 local off=attr("ArrowsOff")==true
 if off then step=nil end
 if teaching or off then table.clear(spots) else findSpots(root.Position) end
 near.Enabled=#spots>0
 hud:SetAttribute("Arrows",step~=nil or nil)
 mark.Adornee=step and step.thing or nil
 mark.Enabled=mark.Adornee~=nil
 far.Enabled=step~=nil
 if not step then clearWay() hideArrow(main) zone.CFrame=HIDDEN return end
 look.FilterDescendantsInstances={player.Character,folder,(business())}
 if step.still then clearWay() else findWay(root,step) end
 if step.bay then
  zone.Shape=Enum.PartType.Block
  zone.Size=Vector3.new(5.6/.28,.1,10.6/.28)
  zone.CFrame=step.bay*CFrame.new(0,.12,0)
 elseif step.spot then
  zone.Shape=Enum.PartType.Cylinder
  zone.Size=Vector3.new(.1,6,6)
  zone.CFrame=CFrame.new(floor(step.spot,1)+Vector3.yAxis*.1)*flatten
 else zone.CFrame=HIDDEN end
end
run.PreRender:Connect(function(dt)
 drawPads(dt)
 local root,hum=body()
 local camera=workspace.CurrentCamera
 -- Nothing to show during the opening flight either.
 if not root or not camera or attr("Flight") then
  if step then step=nil clearWay() hideArrow(main) drawWay(Vector3.zero,false,true) far.Enabled=false mark.Enabled=false zone.CFrame=HIDDEN end
  if #spots>0 or near.Enabled then table.clear(spots) near.Enabled=false drawRing() for _,o in padArrows do hideArrow(o) end end
  return
 end
 if os.clock()>=nextLook then nextLook=os.clock()+.2 think(root,hum) end
 for i,o in padArrows do
  local s=spots[i]
  -- On the pad itself the disc says enough.
  if s and level(s.at-root.Position)>=DISC then drawArrow(o,s,camera,i) else hideArrow(o) end
 end
 if step then
  colour(ORANGE)
  drawWay(root.Position,step.drive==true,false)
  drawArrow(main,step,camera)
  if step.pad and level(step.at-root.Position)<DISC then hideArrow(main) end
 else
  colour(GREEN)
  drawRing(root,hum)
 end
end)

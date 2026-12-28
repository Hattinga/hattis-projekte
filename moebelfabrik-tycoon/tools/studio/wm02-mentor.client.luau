-- F1 (C6): Ida, the guide of a new player. StarterPlayerScripts.WM02Mentor with the child module Lines, which decides what
-- she does and says. She only exists on this device: no collision, no physics, the server knows nothing about her.
if game.PlaceId~=79033653140107 then return end
if workspace:GetAttribute("WM02Active")~=true then return end
local run=game:GetService("RunService")
local players=game:GetService("Players")
local pathing=game:GetService("PathfindingService")
local input=game:GetService("UserInputService")
local sounds=game:GetService("SoundService")
local player=players.LocalPlayer
local pg=player:WaitForChild("PlayerGui")
local D=require(script:WaitForChild("Lines"))
local A=require(game.ReplicatedFirst:WaitForChild("WMAudio"))
local L=require(game.ReplicatedFirst:WaitForChild("WMText"))
local map=workspace:WaitForChild("WerkstueckWM02")
local hud=pg:WaitForChild("WM02HUD")
local route=require(player:WaitForChild("PlayerScripts"):WaitForChild("WM02Hud"):WaitForChild("Navigation"))
local function attr(key) return player:GetAttribute("WM"..key) end
local function t(key) return L.text(attr("Language") or L.detect(player.LocaleId),key) end
local hex=Color3.fromHex
local white,text,accent=hex("FFFFFF"),hex("26221E"),hex("E4472F")
local M=.28
local flat=Vector3.new(1,0,1)
local up=Vector3.yAxis
local HIDDEN=CFrame.new(0,-400,0)
local FAR=75      -- further away than this she does not walk, she turns up
local FLOOR=.09   -- the slab of the hall lies this much above the yard
local function level(v) return (v*flat).Magnitude end
local function make(class,parent,set)
 local o=Instance.new(class)
 for key,value in set do o[key]=value end
 o.Parent=parent
 return o
end

-- The figure: the simple R15 of the crew in the clothes of the firm. nil when Roblox does not answer.
local BASE={Head="E0AC86",UpperTorso="142B47",LowerTorso="35557C",Hand="E0AC86",UpperArm="142B47",LowerArm="142B47",UpperLeg="35557C",LowerLeg="35557C",Foot="6B4A32"}
-- limb, size, place, turn, colour, round
local WEAR={
 {"UpperTorso",{1.99,.2,1.05},{0,.12,0},nil,"FFBF50"},{"UpperTorso",{.5,.55,.06},{0,.58,-.5},nil,"FFFCF1"},
 {"UpperTorso",{.05,.34,.34},{-.6,.5,-.52},{0,math.pi/2,0},"FFBF50","Cylinder"},
 {"LeftUpperArm",{1.05,.16,1.05},{0,-.35,0},nil,"FFBF50"},{"RightUpperArm",{1.05,.16,1.05},{0,-.35,0},nil,"FFBF50"},
 {"Head",{1.3,1.25,1.25},{0,.08,.12},nil,"3B2519","Ball"},{"Head",{.38,.85,.38},{0,-.12,.8},{-.25,0,0},"3B2519","Ball"},
 {"Head",{1.42,1,1.46},{0,.5,.02},nil,"FFBF50","Ball"},{"Head",{.08,1.62,1.62},{0,.47,-.08},{0,0,math.pi/2},"FFBF50","Cylinder"},
 {"LeftHand",{.95,.06,1.25},{.15,-.12,-.45},nil,"6B4A32"},{"LeftHand",{.8,.04,1.05},{.15,-.07,-.45},nil,"FFFCF1"},
}
local MOVES={idle="507766388",walk="507777826",run="913376220",sit="2506281703",wave="507770239",point="507770453",cheer="507770677"}
local ida
local function figure()
 local d=Instance.new("HumanoidDescription")
 local model=players:CreateHumanoidModelFromDescription(d,Enum.HumanoidRigType.R15)
 d:Destroy()
 local root,hum=model:FindFirstChild("HumanoidRootPart"),model:FindFirstChildOfClass("Humanoid")
 assert(root and hum and model:FindFirstChild("UpperTorso"),"not R15")
 model.Name="Ida"
 for _,o in model:GetDescendants() do if o:IsA("BaseScript") or o:IsA("BodyColors") then o:Destroy() end end
 for _,o in model:GetChildren() do
  if o:IsA("BasePart") then
   local color=BASE[o.Name] or BASE[(o.Name:gsub("^Left",""):gsub("^Right",""))]
   if color then o.Color=hex(color) end
  end
 end
 for _,row in WEAR do
  local limb=model:FindFirstChild(row[1])
  if not limb then continue end
  local turn=row[4] or {0,0,0}
  local p=Instance.new("Part")
  p.Name="Wear" p.Material=Enum.Material.SmoothPlastic p.Color=hex(row[5]) p.Size=Vector3.new(table.unpack(row[2]))
  if row[6]=="Cylinder" then p.Shape=Enum.PartType.Cylinder elseif row[6]=="Ball" then make("SpecialMesh",p,{MeshType=Enum.MeshType.Sphere}) end
  local at=CFrame.new(table.unpack(row[3]))*CFrame.Angles(table.unpack(turn))
  p.CFrame=limb.CFrame*at
  make("Weld",p,{Part0=limb,Part1=p,C0=at})
  p.Parent=model
 end
 -- The only part a finger or the mouse can find.
 local touch=make("Part",model,{Name="Touch",Transparency=1,Size=Vector3.new(3.4,6,3.4),CFrame=root.CFrame*CFrame.new(0,-.3,0)})
 make("Weld",touch,{Part0=root,Part1=touch,C0=CFrame.new(0,-.3,0)})
 local parts={}
 for _,o in model:GetDescendants() do
  if o:IsA("BasePart") then
   o.CanCollide=false o.CanTouch=false o.CanQuery=o==touch o.Massless=true o.CastShadow=o~=touch and o~=root o.Anchored=o==root
   if o~=touch and o~=root then table.insert(parts,o) end
  elseif o:IsA("Decal") then table.insert(parts,o) end
 end
 hum.EvaluateStateMachine=false hum.RequiresNeck=false
 hum.DisplayDistanceType=Enum.HumanoidDisplayDistanceType.None
 hum.HealthDisplayType=Enum.HumanoidHealthDisplayType.AlwaysOff
 local animator=hum:FindFirstChildOfClass("Animator") or make("Animator",hum,{})
 root.CFrame=HIDDEN
 model.Parent=workspace
 local e={model=model,root=root,head=model.Head,parts=parts,tracks={},rise=hum.HipHeight+root.Size.Y*.5,touch=touch}
 for name,id in MOVES do
  local a=make("Animation",nil,{AnimationId="rbxassetid://"..id})
  local ok,track=pcall(animator.LoadAnimation,animator,a)
  if ok then
   local once=name=="wave" or name=="point" or name=="cheer"
   track.Looped=not once
   track.Priority=if once then Enum.AnimationPriority.Action elseif name=="idle" then Enum.AnimationPriority.Idle else Enum.AnimationPriority.Movement
   e.tracks[name]=track
  end
 end
 -- The right hand shows the work, the left one keeps the clipboard.
 local goal=make("Attachment",root,{Name="Work"})
 local elbow=make("Attachment",root,{Name="Elbow",Position=Vector3.new(3,-4,1)})
 e.goal=goal
 e.ik=make("IKControl",hum,{Name="Work",Type=Enum.IKControlType.Position,ChainRoot=model.RightUpperArm,EndEffector=model.RightHand,Target=goal,Pole=elbow,Weight=0,SmoothTime=.05})
 return e
end
-- Hand positions in front of her, stroke and strokes per second.
local WORK={Saw={Vector3.new(.7,-.1,-1.7),Vector3.new(0,-.1,.6),1.6},Sand={Vector3.new(.6,-.35,-1.7),Vector3.new(.5,0,.3),1.5},
 Assemble={Vector3.new(.5,.1,-1.7),Vector3.new(0,0,.25),2.2},Paint={Vector3.new(.4,.2,-1.7),Vector3.new(.9,.15,0),.8},Pack={Vector3.new(.5,-.1,-1.6),Vector3.new(.8,.3,0),.9}}

-- What the animations and the fading show at the moment.
local shown,alpha=false,1
local moving
local function loop(name,speed)
 local e=ida
 if moving~=name then
  for id,track in e.tracks do if id==moving then track:Stop(.2) end end
  moving=name
  if e.tracks[name] then e.tracks[name]:Play(.2) end
 end
 if speed and e.tracks[name] then e.tracks[name]:AdjustSpeed(speed) end
end
local function gesture(name)
 for _,id in {"wave","point","cheer"} do local track=ida.tracks[id] if track and id~=name then track:Stop(.2) end end
 if ida.tracks[name] then ida.tracks[name]:Play(.2) end
end
local function fade(to)
 if alpha==to then return end
 alpha=to
 for _,o in ida.parts do o.LocalTransparencyModifier=to end
end

-- Where she is. foot is the point on the ground, face the direction she turns to.
local foot,face,turn=Vector3.zero,Vector3.zAxis,Vector3.zAxis
local way,index
local pace,hold,riding=14,false,nil
local aim,aimEnds=nil,0
local work
local ground=RaycastParams.new()
ground.FilterType=Enum.RaycastFilterType.Include
local solid=RaycastParams.new()
solid.FilterType=Enum.RaycastFilterType.Exclude
solid.RespectCanCollide=true
local function grounds()
 local list={}
 for _,name in {"WMGround","OPStreet","WMSolids","Market","Dealer"} do table.insert(list,map:FindFirstChild(name)) end
 ground.FilterDescendantsInstances=list
end
grounds()
-- From just above the feet, so that she never lands on a roof or a machine. nil while the ground is not streamed in.
local function floor(p)
 local hit=workspace:Raycast(p+up*3.5,-up*14,ground)
 return hit and hit.Position+up*FLOOR
end
local function free(a,b)
 local d=(b-a)*flat
 return d.Magnitude<.1 or workspace:Raycast(a+up*2.4,d,solid)==nil
end
local function body()
 local c=player.Character
 local root=c and c:FindFirstChild("HumanoidRootPart")
 local hum=c and c:FindFirstChildOfClass("Humanoid")
 if root and hum and hum.Health>0 then return root,hum end
end
local function put(at)
 foot=at way=nil riding=nil
end
-- She turns up somewhere: gone at once, there again softly.
local function appear(at)
 local spot=floor(at)
 if not spot then return false end
 put(spot)
 shown=true
 fade(1)
 return true
end
local function vanish()
 if not shown then return end
 shown=false way=nil riding=nil work=nil
 ida.ik.Weight=0
 fade(1)
 ida.root.CFrame=HIDDEN
end
-- A free place beside the player.
local function beside(root)
 local look=root.CFrame.LookVector*flat
 look=if look.Magnitude>.1 then look.Unit else Vector3.zAxis
 local right=look:Cross(up)
 local feet=root.Position-up*2.6
 for _,d in {look*7+right*4,look*7-right*4,right*6,-right*6,look*-6} do
  if free(root.Position-up*2,root.Position-up*2+d) and floor(feet+d) then return feet+d end
 end
 return feet+look*5
end

-- Places. Every one lies beside the thing, never in front of the player or in the way of a vehicle.
local function plotOf()
 local plot=map:FindFirstChild(attr("Plot") or "")
 return plot,plot and plot:FindFirstChild("Business")
end
local function waiting(plot)
 local cf=plot:GetPivot()
 return cf*Vector3.new(-9.6/M,0,17.8/M),cf*Vector3.new(-13.6/M,0,16/M)
end
-- On the floor of the player, not on a counter or a shelf.
local function flatAt(p,from)
 local f=floor(p)
 return f~=nil and math.abs(f.Y-from.Y+2.9)<2
end
local function sideOf(at,from)
 local d=(from-at)*flat
 d=if d.Magnitude>1 then d.Unit else Vector3.zAxis
 local side=d:Cross(up)
 local a,b=at+d*2+side*5.6,at+d*2-side*5.6
 if (b-foot).Magnitude<(a-foot).Magnitude then a,b=b,a end
 for _,p in {a,b} do if free(at,p) and flatAt(p,from) then return p end end
 return from+d*-3+side*3
end
-- The spot for her and the point she shows.
local function spotOf(place,root,plot,own)
 local target=attr("Target")
 if typeof(target)~="Vector3" then return end
 if place=="station" then
  local cf=plot:GetPivot()
  return target+cf.ZVector*4+cf.RightVector*5.7,target
 elseif place=="vehicle" then
  local rig=own and own:FindFirstChild(attr("Vehicle") or "Quad")
  local chassis=rig and rig:FindFirstChild("Chassis")
  if not chassis then return end
  local right=chassis.CFrame.RightVector*flat
  right=if right.Magnitude>.1 then right.Unit else Vector3.xAxis
  if (foot-chassis.Position):Dot(right)<0 then right=-right end
  return chassis.Position+right*(chassis.Size.X*.5+6),chassis.Position
 elseif place=="shop" and attr("Destination")=="Dealer" then
  local site=map:FindFirstChild("Dealer")
  local bay=site and site:GetAttribute("Bay"..((attr("Bay") or ""):match("^Dealer(%d)$") or "2"))
  if not bay then return end
  return (CFrame.new(bay)*site:GetPivot().Rotation*CFrame.new(12,0,-5)).Position,bay
 end
 return sideOf(target,root.Position),target
end

-- Walking. One search at a time, the newest goal wins.
local goalSpot,goalKey,searching,nextSearch=nil,nil,false,0
local agent={AgentRadius=1.5,AgentHeight=5,AgentCanJump=false}
local function walkTo(spot)
 if searching or os.clock()<nextSearch then return end
 searching=true nextSearch=os.clock()+1.2
 task.spawn(function()
  local from=foot
  local points
  if level(spot-from)<30 and free(from,spot) then points={spot}
  else
   local path=pathing:CreatePath(agent)
   if pcall(path.ComputeAsync,path,from+up,spot+up) and path.Status==Enum.PathStatus.Success then
    points={}
    for i,p in path:GetWaypoints() do if i>1 then table.insert(points,p.Position) end end
   end
  end
  searching=false
  if goalSpot~=spot or not shown or riding or level(foot-from)>12 then return end
  if points and #points>0 then way=points index=1 else
   -- No way there: she simply stands there next.
   appear(spot)
  end
 end)
end

-- Speech: bubble above the head, and a small line at the bottom while she is out of the picture.
-- A frame that follows her head, like the labels of the HUD. A BillboardGui stayed invisible here.
local bubble=make("ScreenGui",pg,{Name="WM02Mentor",ResetOnSpawn=false,AutoLocalize=false,DisplayOrder=3,Enabled=false,ScreenInsets=Enum.ScreenInsets.None,ZIndexBehavior=Enum.ZIndexBehavior.Sibling})
local function panel(parent,size)
 local f=make("Frame",parent,{Size=size,BackgroundColor3=white,BorderSizePixel=0,Active=false})
 make("UICorner",f,{CornerRadius=UDim.new(0,14)})
 return f
end
local function words(parent,x,w)
 local o=make("TextLabel",parent,{Position=UDim2.fromOffset(x,4),Size=UDim2.new(1,-x-w,1,-8),BackgroundTransparency=1,FontFace=Font.new("rbxasset://fonts/families/Nunito.json",Enum.FontWeight.Heavy),TextColor3=text,TextScaled=true,TextWrapped=true,Text=""})
 make("UITextSizeConstraint",o,{MaxTextSize=20,MinTextSize=12})
 return o
end
local cloud=panel(bubble,UDim2.fromOffset(260,60))
cloud.AnchorPoint=Vector2.new(.5,1)
local cloudText=words(cloud,10,10)
local gui=make("ScreenGui",pg,{Name="WM02MentorLine",ResetOnSpawn=false,AutoLocalize=false,DisplayOrder=4,ZIndexBehavior=Enum.ZIndexBehavior.Sibling})
local strip=panel(gui,UDim2.fromOffset(300,42))
strip.AnchorPoint=Vector2.new(.5,1) strip.Visible=false
local badge=make("TextLabel",strip,{Position=UDim2.fromOffset(6,6),Size=UDim2.fromOffset(30,30),BackgroundColor3=accent,BorderSizePixel=0,FontFace=Font.new("rbxasset://fonts/families/Nunito.json",Enum.FontWeight.Heavy),Text="L",TextColor3=white,TextSize=18})
make("UICorner",badge,{CornerRadius=UDim.new(0,15)})
local stripText=words(strip,42,8)
-- Only a visit can be sent away, the tutorial has its own button.
local away=make("TextButton",strip,{Name="Away",AnchorPoint=Vector2.new(1,.5),Position=UDim2.new(1,0,.5,0),Size=UDim2.fromOffset(44,44),BackgroundTransparency=1,FontFace=Font.new("rbxasset://fonts/families/Nunito.json",Enum.FontWeight.Heavy),Text="×",TextColor3=hex("6F665C"),TextSize=26,Visible=false})
local talk
local last=""
local function show()
 last=talk.parts[talk.i]
 talk.ends=os.clock()+D.seconds(last)
 cloudText.Text=last stripText.Text=last
 A.once(sounds,"click",.22).PlaybackSpeed=1.5+math.random()*.25
end
-- Every frame: over the head, never outside of the picture.
local function follow(camera)
 local p=camera:WorldToViewportPoint(ida.head.Position+up*1.9)
 local size=camera.ViewportSize
 -- Below the task card, never behind it.
 local top=66
 local card=hud:FindFirstChild("Guide")
 if card and card.Visible then
  local inset=game:GetService("GuiService"):GetGuiInset()
  local a,b=card.AbsolutePosition+inset,card.AbsoluteSize
  if p.X+130>a.X and p.X-130<a.X+b.X then top=math.max(top,a.Y+b.Y+68) end
 end
 -- On a small phone the notices of the HUD stand to the left.
 local side=138
 local note=hud:FindFirstChild("Notice")
 if note and note.Visible and size.Y<380 then side=math.max(side,note.AbsolutePosition.X+game:GetService("GuiService"):GetGuiInset().X+note.AbsoluteSize.X+138) end
 local x=math.clamp(p.X,side,math.max(side,size.X-138))
 -- Above the buttons for loading and working, never on them.
 local low=size.Y-8
 local extras,action=hud:FindFirstChild("Extras"),hud:FindFirstChild("Action")
 local function keep(o)
  if not o:IsA("GuiObject") or not o.Visible or o.AbsoluteSize.X==0 then return end
  local a=o.AbsolutePosition+game:GetService("GuiService"):GetGuiInset()
  if x+130>a.X and x-130<a.X+o.AbsoluteSize.X then low=math.min(low,a.Y-8) end
 end
 if extras and extras.Visible then for _,o in extras:GetChildren() do keep(o) end end
 if action then keep(action) end
 cloud.Position=UDim2.fromOffset(x,math.clamp(p.Y,top,math.max(top,low)))
end
local function speak(key)
 local parts=D.parts(t(key))
 if #parts==0 then return end
 talk={key=key,parts=parts,i=1}
 show()
end
player:GetAttributeChangedSignal("WMLanguage"):Connect(function()
 if not talk then return end
 talk.parts=D.parts(t(talk.key))
 talk.i=math.min(talk.i,#talk.parts)
 show()
end)
local function stripPlace(visit)
 local size=gui.AbsoluteSize
 -- Above the action button of the HUD, between thumbstick and jump button. On a narrow phone above the sprint button.
 local w=math.min(320,size.X-16)
 strip.Size=UDim2.fromOffset(w,42)
 local action,extras=hud:FindFirstChild("Action"),hud:FindFirstChild("Extras")
 local moves=false
 for _,o in if extras then extras:GetChildren() else {} do if o:IsA("GuiObject") and o.Visible then moves=true break end end
 strip.Position=UDim2.new(.5,0,1,if size.X<620 then -246 elseif moves then -152 elseif action and action.Visible then -96 else -30)
 stripText.Size=UDim2.new(1,if visit then -90 else -50,1,-8)
 away.Visible=visit
end

-- What the player did since the last look.
local mem=D.new()
local notices={}
player:GetAttributeChangedSignal("WMNotice"):Connect(function() table.insert(notices,attr("NoticeKey") or "") end)
away.Activated:Connect(function() D.dismiss(mem) talk=nil end)
task.spawn(function()
 -- While WMMentor is set, WM02Intro shows no card and she has to say it.
 local say=player:WaitForChild("WMSay",60)
 if say then say.Event:Connect(function(key) if attr("Mentor") then D.say(mem,key) end end) end
end)
local pads,stations,watched,link={},{},nil,nil
local function watchPlot(own)
 if watched==own then return end
 watched=own pads={} stations={}
 if link then link:Disconnect() link=nil end
 if not own then return end
 local function add(o)
  if not o:IsA("BasePart") then return end
  if o.Name:sub(-3)=="Pad" then pads[o]=o.Name:sub(1,-4)
  elseif o.Name:sub(1,4)=="Work" then stations[o]=if o.Name=="Work" then "Saw" else o.Name:sub(5) end
 end
 for _,o in own:GetChildren() do add(o) end
 link=own.ChildAdded:Connect(add)
end
local function busy()
 if attr("LanguageConfirmed")~=true or pg:FindFirstChild("WerkLoading") then return true end
 -- The windows of the HUD are its only active frames.
 for _,o in hud:GetChildren() do if o:IsA("Frame") and o.Active and o.Visible then return true end end
 return false
end
local stoodOn,lastPos,lastTime,speed=nil,nil,0,0
local function look(root,hum,plot,own,now)
 watchPlot(own)
 local s={guide=attr("Guide"),started=attr("Starter"),run=attr("Run"),ready=attr("RestartReady")==true,goal=attr("Goal"),what=attr("GoalIcon"),dest=attr("Destination"),
  hint=hud:GetAttribute("Hint"),running=attr("Running"),input=if input.PreferredInput==Enum.PreferredInput.Touch then "Touch" elseif input.PreferredInput==Enum.PreferredInput.Gamepad then "Pad" else "Key",sale=if attr("SaleStage")=="Holzpaket" then 0 else attr("Sale"),flight=attr("Flight"),busy=busy(),talking=talk~=nil,dead=root==nil}
 local story=pg:FindFirstChild("WM02Story")
 local card=story and story:FindFirstChild("Card")
 s.card=card~=nil and card.Visible
 s.notices=notices notices={}
 s.pad=stoodOn
 if table.find(s.notices,"unlocked") then
  s.workers=0
  for key in player:GetAttributes() do if key:sub(1,6)=="WMCrew" then s.workers+=1 end end
 end
 if not root then lastPos=nil return s end
 local at=root.Position
 speed=if lastPos and now>lastTime then level(at-lastPos)/(now-lastTime) else 0
 lastPos=at lastTime=now
 s.moving=speed>2
 s.fast=hum.SeatPart==nil and hum.WalkSpeed>22 and speed>18
 local seat=hum.SeatPart
 local rig=own and own:FindFirstChild(attr("Vehicle") or "Quad")
 s.hits=rig and rig:GetAttribute("Hit") or 0
 s.driving=seat~=nil and rig~=nil and seat:IsA("VehicleSeat") and seat:IsDescendantOf(rig)
 if s.driving then
  -- The seat beside the driver belongs to friends and to the goods in the driver's hands.
  local mate=rig:FindFirstChild("Mate")
  s.canRide=mate~=nil and mate:IsA("Seat") and mate.Occupant==nil and (attr("Hand") or 0)==0
 end
 local teaching=D.teaching(s)
 local target=attr("Target")
 if teaching and typeof(target)=="Vector3" then
  if s.driving and s.dest then
   local _,metres=route(at,s.dest,target)
   s.way=metres and metres/M
  else
   s.way=level(target-at)
   local chassis=rig and rig:FindFirstChild("Chassis")
   local row=s.hint and D.HINTS[s.hint]
   s.walk=if chassis and row and row.at=="vehicle" then level(chassis.Position-at) else s.way
  end
 end
 -- Which pad is under the feet and which station is close. A purchase needs a moment of standing, so this is never too late.
 stoodOn=nil
 if not seat and speed<6 then
  for pad,id in pads do
   if pad:GetAttribute("WMOpen")==true and level(pad.Position-at)<3.4 then stoodOn=id break end
  end
  if teaching and typeof(target)=="Vector3" and level(target-at)>14 then
   local best=8
   for o,id in stations do
    local d=level(o.Position-at)
    if d<best and attr("St"..id) then best=d s.station=id end
   end
  end
 end
 return s
end

local ARROWS={mentorDriveDealer=true,mentorWrongWay=true}
local prompt
local seen={mode="off"}
local nextWave,nextJump=0,0
local function lead(out,root,plot,own,now)
 local spot,show=spotOf(out.at,root,plot,own)
 if not spot then
  -- Nothing to show yet: she stays with the player.
  spot,show=nil,nil
  if not shown then appear(beside(root)) end
  return
 end
 local at=floor(spot) or spot
 local key=(out.at or "").."|"..tostring(attr("Goal")).."|"..tostring(attr("GoalIcon"))
 -- sideOf turns with the player, so a place only changes with the goal or when the thing itself moves.
 if key~=goalKey or not goalSpot or level(show-(aim or show))>4 then
  goalKey=key goalSpot=at way=nil nextSearch=0
 end
 aim=show
 local mine,theirs=level(goalSpot-foot),level(goalSpot-root.Position)
 local gap=(foot-root.Position).Magnitude
 if not shown or gap>FAR and mine>2 and now>nextJump then
  -- Too far for a walk. At the goal when the player is near it, otherwise at the player's side.
  nextJump=now+4
  if not appear(if theirs<FAR then goalSpot else beside(root)) then return end
  mine=level(goalSpot-foot)
 elseif gap>FAR and mine<=2 and theirs>FAR and now>nextJump and speed<2 then
  -- She waits at the goal, the player got lost: she fetches them.
  nextJump=now+12
  appear(beside(root))
  mine=level(goalSpot-foot)
 end
 if mine>2 then
  if not way then walkTo(goalSpot) end
  -- Ahead, but never out of sight.
  if hold then hold=gap>13 elseif gap>24 and mine<theirs then hold=true end
  pace=if theirs<mine+5 then math.clamp(speed+7,19,30) else math.clamp(speed+1,13,27)
 else hold=false end
 work=if mine<=2 and out.act=="work" and WORK[out.work or ""] then out.work else nil
 if (hold or mine<=2 and gap>30) and now>nextWave and not talk then nextWave=now+7 gesture("wave") end
end
local function act(out,root,hum,plot,own,now)
 if out.mode~=seen.mode then
  if out.mode~="lead" then work=nil hold=false goalKey=nil aim=nil end
  -- From the seat down to the ground beside the vehicle.
  if riding and out.mode~="ride" then
   local chassis=riding.chassis
   riding=nil
   if out.mode~="ahead" and out.mode~="off" and chassis.Parent then appear(chassis.Position-up*1.5+chassis.CFrame.RightVector*(chassis.Size.X*.5+6)) end
  end
 end
 if out.mode=="off" or out.mode=="ahead" or not root then vanish()
 elseif out.mode=="wait" then
  local at,to=waiting(plot)
  if not shown or level(foot-at)>FAR then appear(at) face=(to-at).Unit turn=face end
 elseif out.mode=="ride" then
  local rig=own:FindFirstChild(attr("Vehicle") or "Quad")
  local mate=rig and rig:FindFirstChild("Mate")
  local chassis=rig and rig:FindFirstChild("Chassis")
  if mate and chassis and (not riding or riding.chassis~=chassis) then
   way=nil work=nil ida.ik.Weight=0
   -- On the quad she sits on the front rack, in a cab on the seat. Studs from the chassis.
   local at=if rig.Name=="Quad" then CFrame.new(0,2.42,-2.95) else CFrame.new(chassis.CFrame:PointToObjectSpace(mate.Position)+up*1.6)
   riding={chassis=chassis,at=at}
   shown=true fade(1)
   loop("sit")
  end
 elseif out.mode=="visit" then
  if seen.mode~="visit" and not talk then last="" stripText.Text="" end
  if not shown or level(foot-root.Position)>30 and speed<4 and now>nextJump then nextJump=now+4 appear(beside(root)) end
 else lead(out,root,plot,own,now) end
 -- Without arrows she does not send anybody after them.
 if out.line and not (attr("ArrowsOff") and ARROWS[out.line]) then
  speak(out.line)
  if shown and not riding and out.emote then
   gesture(out.emote)
   if out.emote=="point" and aim then aimEnds=now+2.4 end
  end
 end
end

local function tick(now)
 local root,hum=body()
 local plot,own=plotOf()
 solid.FilterDescendantsInstances={player.Character,ida.model,workspace:FindFirstChild("WMGuideParts")}
 if talk and now>=talk.ends then
  if talk.i<#talk.parts then talk.i+=1 show() else talk=nil end
 end
 if not plot or not own then
  -- Not on a plot (yet), or it is not streamed in.
  vanish() talk=nil player:SetAttribute("WMMentor",nil) bubble.Enabled=false strip.Visible=false
  return
 end
 local s=look(root,hum,plot,own,now)
 local out=D.decide(mem,s,now)
 act(out,root,hum,plot,own,now)
 seen=out
 if out.mode=="off" then talk=nil end
 local here=shown or nil
 if attr("Mentor")~=here then player:SetAttribute("WMMentor",here) end
 -- Bubble or line.
 local camera=workspace.CurrentCamera
 local quiet=s.busy or s.flight or s.card
 local inView=false
 if shown and camera then
  local p,visible=camera:WorldToViewportPoint(ida.head.Position+up*2)
  local size=camera.ViewportSize
  inView=visible and p.Z<100 and p.X>70 and p.X<size.X-70 and p.Y>50 and p.Y<size.Y-40
 end
 bubble.Enabled=talk~=nil and shown and inView and not quiet
 local visit=out.mode=="visit" and mem.visit~=nil
 strip.Visible=not quiet and (talk~=nil and not inView or visit and last~="")
 if strip.Visible then stripPlace(visit) end
 prompt.Enabled=shown and not riding and talk==nil and not quiet and not s.running and input.PreferredInput~=Enum.PreferredInput.Touch
 if prompt.Enabled then prompt.ActionText=t("mentorAsk") end
end

local nextFloor=0
local running=false
local function step(dt,root)
 local e=ida
 if riding then
  if riding.chassis.Parent then
   e.root.CFrame=riding.chassis.CFrame*riding.at
   foot=riding.chassis.Position-up*1.5
  end
  if alpha>0 then fade(math.max(0,alpha-dt*4)) end
  return
 end
 local before=foot
 local want
 if way and not hold then
  -- She turns first and then walks, not backwards.
  local on=(way[index]-foot)*flat
  local left=pace*dt*(if on.Magnitude>.5 then math.clamp((turn:Dot(on.Unit)+.3)/1.1,.1,1) else 1)
  while way and left>0 do
   local d=(way[index]-foot)*flat
   local n=d.Magnitude
   if n<=left then
    foot=Vector3.new(way[index].X,foot.Y,way[index].Z)
    left-=n index+=1
    if index>#way then way=nil end
   else foot+=d/n*left want=d/n left=0 end
  end
 elseif root and not way then
  -- Somebody walks into her: she makes room.
  local d=(foot-root.Position)*flat
  if d.Magnitude<2.6 and math.abs(foot.Y-root.Position.Y)<6 then
   d=if d.Magnitude>.1 then d.Unit else root.CFrame.RightVector
   local p=foot+d*(5*dt)
   if free(foot,foot+d*1.5) then foot=p end
  end
 end
 local gone=level(foot-before)
 if gone>.001 and os.clock()>nextFloor then
  nextFloor=os.clock()+.08
  local f=floor(foot)
  -- A step up is fine, a wall or a machine is not.
  if f and f.Y-foot.Y<2.4 then e.height=f.Y end
 end
 if e.height and gone>.001 then foot=Vector3.new(foot.X,foot.Y+(e.height-foot.Y)*(1-math.exp(-dt*14)),foot.Z) else e.height=nil end
 local v=gone/math.max(dt,.001)
 running=v>(if running then 16 else 19)
 if running then loop("run",v/19) elseif v>1 then loop("walk",v/14) else loop("idle") end
 -- Along the way, to the work or the thing she shows, otherwise to the player.
 if not want then
  local to=if aim and (work or os.clock()<aimEnds) then aim elseif root then root.Position else nil
  local d=to and (to-foot)*flat
  -- Small steps of the player do not make her follow with the whole body.
  want=if d and d.Magnitude>.5 and (aim or d.Unit:Dot(face)<.7) then d.Unit else face
 end
 face=want
 local k=1-math.exp(-dt*9)
 -- The short way round, never through the middle.
 turn=CFrame.Angles(0,math.atan2(turn:Cross(face).Y,turn:Dot(face))*k,0)*turn
 turn=(turn*flat).Unit
 local at=foot+up*e.rise
 e.root.CFrame=CFrame.lookAt(at,at+turn)
 local pose=work and v<1 and WORK[work]
 local weight=math.clamp(e.ik.Weight+(if pose then dt else -dt)*4,0,1)
 if weight~=e.ik.Weight then e.ik.Weight=weight end
 if pose then
  local a=os.clock()*pose[3]*math.pi*2
  local stroke=pose[2]
  e.goal.Position=pose[1]+(if work=="Sand" then Vector3.new(stroke.X*math.cos(a),0,stroke.Z*math.sin(a)) else stroke*math.sin(a))
 end
 if alpha>0 then fade(math.max(0,alpha-dt*4)) end
end

task.spawn(function()
 -- Without the figure nothing happens: the message cards and the line of the HUD work as before.
 for _=1,5 do
  local ok,made=pcall(figure)
  if ok then ida=made break end
  warn("WM mentor:",made) task.wait(8)
 end
 if not ida then return end
 local click=make("ClickDetector",ida.touch,{MaxActivationDistance=45})
 local function ask() if shown and not talk then D.ask(mem) end end
 click.MouseClick:Connect(ask)
 prompt=make("ProximityPrompt",ida.root,{ObjectText="Ida",ActionText="",AutoLocalize=false,RequiresLineOfSight=false,MaxActivationDistance=9,KeyboardKeyCode=Enum.KeyCode.H,GamepadKeyCode=Enum.KeyCode.DPadUp,Enabled=false})
 prompt.Triggered:Connect(ask)
 local nextTick=0
 run.PreRender:Connect(function(dt)
  local now=os.clock()
  if now>=nextTick then nextTick=now+.2 tick(now) end
  if not shown then return end
  local root=body()
  local camera=workspace.CurrentCamera
  if not camera or level(camera.CFrame.Position-(if riding then riding.chassis.Position else foot))>140 then return end
  step(math.min(dt,.1),root)
  if bubble.Enabled then follow(camera) end
 end)
end)

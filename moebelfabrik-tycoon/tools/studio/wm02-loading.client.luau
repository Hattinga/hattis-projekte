-- WM-02C. The screen stays until map, save, plot and controls are there and every model, picture and sound around them is loaded.
local run=game:GetService("RunService")
if game.PlaceId~=79033653140107 then return end
local first=game:GetService("ReplicatedFirst")
local player=game:GetService("Players").LocalPlayer
local pg=player:WaitForChild("PlayerGui")
local L=require(first:WaitForChild("WMText"))
local Icons=require(first:WaitForChild("WMIcons"))
local Audio=require(first:WaitForChild("WMAudio"))
-- Everything that has to be fetched. Parts of the map arrive one after another (streaming), so the map is searched until
-- nothing new turns up. An asset that fails is tried once more and then left out, one broken file must not lock anybody out.
local provider=game:GetService("ContentProvider")
local assets={done=0,total=0,failed=0,moved=os.clock(),ready=false}
local fetched={}
local function fetch(list)
 assets.total+=#list
 local open,at=0,1
 for _=1,8 do
  open+=1
  task.spawn(function()
   while at<=#list do
    local from=at
    at+=20
    local chunk=table.move(list,from,math.min(from+19,#list),1,{})
    local broken={}
    pcall(provider.PreloadAsync,provider,chunk,function(id,state)
     if state==Enum.AssetFetchStatus.Failure or state==Enum.AssetFetchStatus.TimedOut then broken[id]=true end
    end)
    if next(broken) then
     broken={}
     pcall(provider.PreloadAsync,provider,chunk,function(id,state) if state~=Enum.AssetFetchStatus.Success then broken[id]=true end end)
     for id in broken do assets.failed+=1 warn("WM asset missing",id) end
    end
    assets.done+=#chunk
    assets.moved=os.clock()
   end
   open-=1
  end)
 end
 while open>0 do task.wait() end
end
-- The big pictures of this screen start first. The later ones leave the line to the first for a moment.
local pictures={{"121008951493414","loadYard"},{"98485605346980","loadFleet"},{"80079378468397","loadLine"},{"135909283305325","loadStore"}}
-- The yard always opens, the others change their order.
for i=#pictures,3,-1 do
 local j=math.random(2,i)
 pictures[i],pictures[j]=pictures[j],pictures[i]
end
local ready={}
for i,row in pictures do
 row[1]="rbxassetid://"..row[1]
 task.spawn(function()
  local image=Instance.new("ImageLabel")
  image.Image=row[1]
  if i>1 then task.wait(1.5) end
  pcall(provider.PreloadAsync,provider,{image},function(_,state) ready[i]=state==Enum.AssetFetchStatus.Success end)
 end)
end
-- Pictures of the HUD and sounds need no map and start at once.
local interface=false
task.spawn(function()
 local list={}
 for _,id in Icons.sheets do
  local image=Instance.new("ImageLabel")
  image.Image=id
  table.insert(list,image)
 end
 for _,id in Audio.ids do
  local sound=Instance.new("Sound")
  sound.SoundId=id
  table.insert(list,sound)
 end
 fetch(list)
 interface=true
end)
-- Second value: whether something of the map itself is among it. Factories, figures and the goods in front of the camera change
-- all the time.
local function fresh()
 local list,fixed={},false
 local moving={}
 local world=workspace:FindFirstChild("WerkstueckWM02")
 for _,plot in if world then world:GetChildren() else {} do table.insert(moving,plot:FindFirstChild("Business")) end
 for _,p in game:GetService("Players"):GetPlayers() do table.insert(moving,p.Character) end
 table.insert(moving,workspace.CurrentCamera)
 local function moves(o)
  for _,m in moving do if o:IsDescendantOf(m) then return true end end
  return false
 end
 for _,o in workspace:GetDescendants() do
  local key=if o:IsA("MeshPart") then o.MeshId..o.TextureID elseif o:IsA("Decal") then o.Texture elseif o:IsA("SurfaceAppearance") and o.Parent:IsA("MeshPart") then "Surface"..o.Parent.MeshId else ""
  if key~="" and not fetched[key] then
   fetched[key]=true
   table.insert(list,o)
   fixed=fixed or not moves(o)
  end
 end
 return list,fixed
end
local function fetchMap(root)
 pcall(player.RequestStreamAroundAsync,player,root.Position,20)
 local ok,why=pcall(function()
  local quiet=0
  while quiet<8 do -- more than two seconds without anything new, streaming has short gaps
   local list,fixed=fresh()
   if #list>0 then fetch(list) end
   -- A running factory shows a new piece now and then, that is no reason to wait. Every new piece of the map is one.
   if fixed or #list>15 then quiet=0 else quiet+=1 task.wait(.3) end
  end
 end)
 if not ok then warn("WM loading",why) end
 while not interface do task.wait() end
 assets.ready=true
end
local function t(key) return L.text(player:GetAttribute("WMLanguage") or L.detect(player.LocaleId),key) end
-- The picture fills the whole screen, the empty second gui only measures the notch and the rounded corners.
local function screen(name,insets)
 local g=Instance.new("ScreenGui")
 g.AutoLocalize=false
 g.Name=name
 g.ResetOnSpawn=false
 g.ScreenInsets=insets
 g.ClipToDeviceSafeArea=false
 g.DisplayOrder=500
 g.ZIndexBehavior=Enum.ZIndexBehavior.Sibling
 return g
end
local gui=screen("WerkLoading",Enum.ScreenInsets.None)
local safe=screen("WerkLoadingSafe",Enum.ScreenInsets.DeviceSafeInsets)
local rgb=Color3.fromHex
local function make(class,parent,set)
 local o=Instance.new(class)
 for key,value in set do o[key]=value end
 if o:IsA("GuiObject") then o.BorderSizePixel=0 end
 o.Parent=parent
 return o
end
-- Concept "Kino": a big picture of the game fills the screen, title, one line and a thin bar lie at the bottom.
-- Until the first picture is there the sky stands in for it.
local root=make("Frame",gui,{Size=UDim2.fromScale(1,1),BackgroundColor3=Color3.new(1,1,1),ClipsDescendants=true,Active=true})
make("UIGradient",root,{Rotation=90,Color=ColorSequence.new({ColorSequenceKeypoint.new(0,rgb("2F7FC4")),ColorSequenceKeypoint.new(.55,rgb("9CCBE6")),ColorSequenceKeypoint.new(1,rgb("3B4654"))})})
local frames={}
for i=1,2 do frames[i]=make("ImageLabel",root,{AnchorPoint=Vector2.one*.5,Position=UDim2.fromScale(.5,.5),Size=UDim2.fromScale(1,1),BackgroundTransparency=1,ImageTransparency=1,ScaleType=Enum.ScaleType.Crop}) end
local shade=make("Frame",root,{AnchorPoint=Vector2.new(0,1),Position=UDim2.fromScale(0,1),Size=UDim2.fromScale(1,.62),BackgroundColor3=rgb("0B0F16")})
make("UIGradient",shade,{Rotation=90,Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,1),NumberSequenceKeypoint.new(.6,.4),NumberSequenceKeypoint.new(1,.08)})})
local content=make("Frame",root,{BackgroundTransparency=1})
local scale=make("UIScale",content,{})
local function label(y,tall,size,font,align,color)
 return make("TextLabel",content,{Position=UDim2.fromOffset(0,y),Size=UDim2.new(1,0,0,tall),BackgroundTransparency=1,Font=font,TextSize=size,Text="",TextColor3=rgb(color or "FFFFFF"),TextXAlignment=align})
end
local title=label(0,60,52,Enum.Font.GothamBlack,Enum.TextXAlignment.Left)
title.Text="Furniture Factory Tycoon"
title.TextYAlignment=Enum.TextYAlignment.Bottom
local line=label(62,46,22,Enum.Font.GothamBold,Enum.TextXAlignment.Left)
line.TextWrapped=true
line.TextYAlignment=Enum.TextYAlignment.Center
line.Size=UDim2.new(1,-110,0,46)
local percent=label(68,34,24,Enum.Font.GothamBold,Enum.TextXAlignment.Right)
local track=make("Frame",content,{Position=UDim2.fromOffset(0,114),Size=UDim2.new(1,0,0,7),BackgroundColor3=Color3.new(1,1,1),BackgroundTransparency=.65})
make("UICorner",track,{CornerRadius=UDim.new(.5,0)})
local fill=make("Frame",track,{Size=UDim2.fromScale(0,1),BackgroundColor3=rgb("FFC043")})
make("UICorner",fill,{CornerRadius=UDim.new(.5,0)})
-- What it is waiting for, only when it takes long.
local status=label(124,24,16,Enum.Font.GothamMedium,Enum.TextXAlignment.Left,"D5DCE6")
status.Visible=false
local skip=make("TextButton",root,{AnchorPoint=Vector2.new(1,0),Size=UDim2.fromOffset(170,50),BackgroundColor3=rgb("0B0F16"),BackgroundTransparency=.25,Font=Enum.Font.GothamBold,TextSize=18,TextColor3=Color3.new(1,1,1),Text="",Visible=false})
make("UICorner",skip,{CornerRadius=UDim.new(.5,0)})
local skipScale=make("UIScale",skip,{})
local function layout()
 local size=gui.AbsoluteSize
 if size.X<1 or size.Y<1 then return end
 local s=math.clamp(math.min(size.Y/440,size.X/640),.6,2.6)
 local from,to=safe.AbsolutePosition-gui.AbsolutePosition,safe.AbsolutePosition+safe.AbsoluteSize-gui.AbsolutePosition
 local left,right,top,bottom=math.max(0,from.X),math.max(0,size.X-to.X),math.max(0,from.Y),math.max(0,size.Y-to.Y)
 if safe.AbsoluteSize.X<1 then left,right,top,bottom=0,0,0,0 end
 local edge=math.max(math.max(left,right)+12*s,size.X*.06)
 scale.Scale=s skipScale.Scale=s
 content.Size=UDim2.fromOffset((size.X-2*edge)/s,150)
 title.TextSize=math.min(58,(size.X-2*edge)/s/14.2)
 content.Position=UDim2.fromOffset(edge,size.Y-bottom-158*s)
 skip.Position=UDim2.fromOffset(size.X-edge,top+16*s)
end
for _,g in {gui,safe} do
 g:GetPropertyChangedSignal("AbsoluteSize"):Connect(layout)
 g:GetPropertyChangedSignal("AbsolutePosition"):Connect(layout)
end

local start=os.clock()
local tween=game:GetService("TweenService")
local input=game:GetService("UserInputService")
local closed=false
local phase,since,shown=1,start,0
local waited=0
-- Seconds per picture and for the change.
local STAY,CHANGE=4.5,.8
local current,front,since2=0,1,0
local motion=run.PreRender:Connect(function(dt)
 -- Thirty pictures a second are enough, the phone is busy loading.
 waited+=dt
 if waited<.03 then return end
 dt=waited waited=0
 local now=os.clock()-start
 -- The first four steps count a tenth each and creep on, so the bar never looks stuck. The rest is the share of the loaded files.
 local goal=if phase>=6 then 1 elseif phase==5 then math.min(.99,.4+.6*assets.done/math.max(1,assets.total)) else (phase-1+.8*(1-math.exp((since-os.clock())/5)))/10
 goal=math.max(goal,shown)
 shown+=(goal-shown)*math.min(1,dt*(if phase>=6 then 14 else 5))
 fill.Size=UDim2.fromScale(shown,1)
 percent.Text=math.round(shown*100).." %"
 -- The next picture that has arrived. A slow network simply stays with the ones it has.
 if current==0 or now-since2>STAY then
  for step=1,#pictures do
   local i=(current+step-1)%#pictures+1
   if ready[i] and i~=current then
    front=3-front
    frames[front].Image=pictures[i][1]
    frames[front].ZIndex=2 frames[3-front].ZIndex=1
    shade.ZIndex=3 content.ZIndex=3 skip.ZIndex=4
    current,since2=i,now
    break
   end
  end
 end
 if current>0 then
  local part=now-since2
  local seen=math.min(1,part/CHANGE)
  frames[front].ImageTransparency=1-seen
  if seen==1 then frames[3-front].ImageTransparency=1 end
  -- Slowly closer, like a camera.
  frames[front].Size=UDim2.fromScale(1.02+.012*part,1.02+.012*part)
 end
 line.Text=t(pictures[math.max(1,current)][2])
end)
local function close()
 if closed then return end
 closed=true
 root.Active=false
 skip.Interactable=false
 -- The picture fades out and the yard is behind it.
 motion:Disconnect()
 local out=TweenInfo.new(.45,Enum.EasingStyle.Quad,Enum.EasingDirection.Out)
 for _,f in frames do tween:Create(f,out,{ImageTransparency=1}):Play() end
 tween:Create(root,out,{BackgroundTransparency=1}):Play()
 shade.Visible=false content.Visible=false skip.Visible=false
 task.delay(.5,function() gui:Destroy() safe:Destroy() end)
end
skip.Activated:Connect(close)
safe.Parent=pg
gui.Parent=pg
layout()
first:RemoveDefaultLoadingScreen()
local last,limit=0,start+30
local SKIP=20
local function step()
 if not game:IsLoaded() then return 1,t("map") end
 if workspace:GetAttribute("WM02Active")~=true then return 6,"" end
 local world=workspace:FindFirstChild("WerkstueckWM02")
 local name=player:GetAttribute("WMPlot")
 local plot=world and name and world:FindFirstChild(name)
 local folder=plot and plot:FindFirstChild("Business")
 if not folder then
  if player:GetAttribute("WMLoad") then return 2,t("waiting") end
  return 2,t("save")
 end
 local char=player.Character
 local root=char and char:FindFirstChild("HumanoidRootPart")
 local pad=folder:FindFirstChild("StarterPad")
 if not root or not pad or (root.Position-pad.Position).Magnitude>100 then
  return 3,t("lot")
 end
 if not pg:FindFirstChild("WM02HUD") or not (player:GetAttribute("WMStarter") or pad:FindFirstChild("Disc")) then
  return 4,t("controls")
 end
 if not assets.started then
  assets.started=true
  assets.moved=os.clock()
  task.spawn(fetchMap,root)
 end
 if not assets.ready then return 5,t("models") end
 return 6,t("plot").." "..t("plot"..name).." · "..t("Ready")
end
while not closed do
 local now,msg=step()
 if now~=last then last=now phase=now since=os.clock() end
 local elapsed=os.clock()-start
 status.Text=msg..(phase<6 and string.rep(".",1+math.floor(elapsed*2)%3) or "")
 skip.Text=t("skip").."  ›"
 -- Nobody should land in half a map by accident, so the way out only comes when it takes long.
 skip.Visible=elapsed>SKIP
 status.Visible=elapsed>12
 if phase==6 and elapsed>1.6 then task.wait(.25) close() break end
 -- Waiting for the save does not use up the time for the plot and the controls.
 if player:GetAttribute("WMLoad") then limit=os.clock()+30 end
 -- As long as files keep coming in there is no hurry.
 if phase==5 then limit=assets.moved+30 end
 if os.clock()>limit or elapsed>240 then close() break end
 task.wait(.1)
end

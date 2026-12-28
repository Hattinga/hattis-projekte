-- F1: opening flight for a brand-new save and the small messages of the firm.
-- The server decides: WMIntro starts the flight once, WMStory brings a message. This script only draws and never answers.
if game.PlaceId~=79033653140107 then return end
if workspace:GetAttribute("WM02Active")~=true then return end
local run=game:GetService("RunService")
local tweens=game:GetService("TweenService")
local input=game:GetService("UserInputService")
local prompts=game:GetService("ProximityPromptService")
local touch=game:GetService("GuiService")
local player=game:GetService("Players").LocalPlayer
local pg=player:WaitForChild("PlayerGui")
local L=require(game.ReplicatedFirst:WaitForChild("WMText"))
local A=require(game.ReplicatedFirst:WaitForChild("WMAudio"))
local world=workspace:WaitForChild("WerkstueckWM02")
local function attr(key) return player:GetAttribute("WM"..key) end
local function t(key) return L.text(attr("Language") or L.detect(player.LocaleId),key) end
local hex=Color3.fromHex
local ink,line,amber,ivory=hex("26221E"),hex("4A443E"),hex("E4472F"),hex("FFFFFF")
local function make(class,parent,set)
 local o=Instance.new(class)
 for key,value in set do o[key]=value end
 o.Parent=parent
 return o
end
local function round(o,n) make("UICorner",o,{CornerRadius=UDim.new(0,n)}) end

-- Messages: one card at the right edge, one after the other. It lies under the windows of the HUD and a tap closes it.
local cards=make("ScreenGui",pg,{Name="WM02Story",ResetOnSpawn=false,AutoLocalize=false,DisplayOrder=4,ZIndexBehavior=Enum.ZIndexBehavior.Sibling})
local card=make("TextButton",cards,{Name="Card",AnchorPoint=Vector2.new(1,0),Size=UDim2.fromOffset(290,78),BackgroundColor3=ivory,BorderSizePixel=0,AutoButtonColor=false,Text="",Visible=false,Selectable=false})
round(card,14)
make("UIStroke",card,{ApplyStrokeMode=Enum.ApplyStrokeMode.Border,Color=hex("E3DACD"),Thickness=1.5})
local size=make("UIScale",card,{})
local badge=make("TextLabel",card,{Position=UDim2.fromOffset(9,19),Size=UDim2.fromOffset(40,40),BackgroundColor3=amber,BorderSizePixel=0,FontFace=Font.new("rbxasset://fonts/families/Nunito.json",Enum.FontWeight.Heavy),Text="L",TextColor3=ivory,TextSize=24})
round(badge,20)
local from=make("TextLabel",card,{Position=UDim2.fromOffset(58,6),Size=UDim2.fromOffset(222,15),BackgroundTransparency=1,FontFace=Font.new("rbxasset://fonts/families/Nunito.json",Enum.FontWeight.Heavy),TextColor3=hex("C23420"),TextSize=12,TextXAlignment=Enum.TextXAlignment.Left})
local message=make("TextLabel",card,{Position=UDim2.fromOffset(58,22),Size=UDim2.fromOffset(222,50),BackgroundTransparency=1,FontFace=Font.new("rbxasset://fonts/families/Nunito.json",Enum.FontWeight.Heavy),TextColor3=ink,TextScaled=true,TextWrapped=true,TextXAlignment=Enum.TextXAlignment.Left,TextYAlignment=Enum.TextYAlignment.Top})
make("UITextSizeConstraint",message,{MaxTextSize=15,MinTextSize=9})
local queue,talking,closed={},false,false
-- Every message goes through this event. While WMMentor is set, the guide character speaks it and the card stays away.
local say=make("BindableEvent",player,{Name="WMSay"})
card.Activated:Connect(function() closed=true end)
local function place()
 local s=cards.AbsoluteSize
 local low=s.Y<380
 size.Scale=if low then .85 else 1
 -- Below the price card of the HUD, above the jump button. The speedometer keeps its place, the card moves to its left.
 local x,y=s.X-10,if low then 120 elseif s.X<620 then 330 else 292
 local hud=pg:FindFirstChild("WM02HUD")
 local dial=hud and hud:FindFirstChild("Speed")
 if dial and dial.Visible then
  local a,b=dial.AbsolutePosition-cards.AbsolutePosition,dial.AbsoluteSize
  if a.X<x and a.X+b.X>x-290*size.Scale and a.Y<y+78*size.Scale and a.Y+b.Y>y then x=math.max(290*size.Scale+8,a.X-8) end
 end
 return x,y
end
local function talk()
 if talking then return end
 talking=true
 while #queue>0 do
  while attr("Flight") do task.wait(.2) end
  local key=table.remove(queue,1)
  say:Fire(key)
  if attr("Mentor") then task.wait(1) continue end
  local text=t(key)
  from.Text=t("storyFrom") message.Text=text
  local x,y=place()
  local away=cards.AbsoluteSize.X+330
  card.Position=UDim2.fromOffset(away,y)
  card.Visible=true closed=false
  A.once(game:GetService("SoundService"),"done",.25)
  tweens:Create(card,TweenInfo.new(.35,Enum.EasingStyle.Quad,Enum.EasingDirection.Out),{Position=UDim2.fromOffset(x,y)}):Play()
  local limit=os.clock()+math.clamp(3.5+utf8.len(text)/16,5,10)
  while os.clock()<limit and not closed do task.wait(.1) end
  tweens:Create(card,TweenInfo.new(.25,Enum.EasingStyle.Quad,Enum.EasingDirection.In),{Position=UDim2.fromOffset(away,y)}):Play()
  task.wait(.4)
  card.Visible=false
 end
 talking=false
end
local function tell(key) table.insert(queue,key) task.spawn(talk) end
player:GetAttributeChangedSignal("WMStory"):Connect(function()
 for key in ((attr("Story") or ""):match("|(.+)$") or ""):gmatch("[^,]+") do tell(key) end
end)

-- The flight. Shops and plot count from their own middle, the city has fixed places: at the edge of the city, then back over the whole district.
local CITY={Vector3.new(4760,150,-700),Vector3.new(4640,190,-100),Vector3.new(4600,330,700),Vector3.new(4680,260,-1600),Vector3.new(4600,70,-500)}
-- WM02Horizon shrinks the towers on phones, so only their names count.
local function tower()
 local far=world:FindFirstChild("F1Far")
 for _,o in if far then far:GetDescendants() else {} do
  if o:IsA("MeshPart") and o.Name:find("^F1H_CityM_High") then return true end
 end
 return false
end
local function site(name)
 local model=world:FindFirstChild(name)
 local n=0
 for _,o in if model then model:GetDescendants() else {} do if o:IsA("BasePart") then n+=1 end end
 return n>=25
end
-- Start, bend and end of the camera, then what it looks at in the beginning and the end.
local function path(pivot,k,list)
 local out={}
 for i,v in list do out[i]=pivot*(v/k) end
 return out
end
local SHOP={Vector3.new(-190,80,270),Vector3.new(-130,58,250),Vector3.new(-40,50,200),Vector3.new(-10,10,20),Vector3.new(10,16,-20)}
-- The market is built mirrored, from the usual end its big sign hides the bays.
local MARKET=table.clone(SHOP) MARKET[2]=Vector3.new(-60,62,255) MARKET[3]=Vector3.new(40,55,200)
local function shots(plot)
 local own=plot:GetPivot()
 local market,dealer=world:FindFirstChild("Market"),world:FindFirstChild("Dealer")
 -- Metres of the plot. Without the city the flight begins high over the own plot.
 local high=path(own,.28,{Vector3.new(62,70,95),Vector3.new(50,55,90),Vector3.new(34,42,76),Vector3.new(0,0,0),Vector3.new(-6,0,0)})
 return {
  {text="intro1",time=5.2,ready=tower,way=CITY,other=high},
  {text="intro2",time=3.4,ready=function() return site("Market") end,way=market and path(market:GetPivot(),1,MARKET)},
  {text="intro3",time=3.4,ready=function() return site("Dealer") end,way=dealer and path(dealer:GetPivot(),1,SHOP)},
  -- Ends behind the player, where the contact person waits at -9.6, -17.8.
  {text="intro4",time=4.4,way=path(own,.28,{Vector3.new(34,34,62),Vector3.new(4,18,54),Vector3.new(-17,3.4,25),Vector3.new(-10,0,0),Vector3.new(-11.4,1.2,16.6)})}
 }
end
local FADE,WAIT,LONGEST=.25,1.2,24
local function fly(plot)
 local over=false
 local hidden,links={},{}
 local controls
 local gui=make("ScreenGui",pg,{Name="WM02Intro",ResetOnSpawn=false,AutoLocalize=false,DisplayOrder=400,ScreenInsets=Enum.ScreenInsets.None,ZIndexBehavior=Enum.ZIndexBehavior.Sibling})
 local safe=make("ScreenGui",pg,{Name="WM02IntroText",ResetOnSpawn=false,AutoLocalize=false,DisplayOrder=401,ScreenInsets=Enum.ScreenInsets.DeviceSafeInsets,ZIndexBehavior=Enum.ZIndexBehavior.Sibling})
 -- Puts everything back, once, no matter how the flight ends: end, skip, death, leaving the plot, error or time limit.
 local function finish()
  if over then return end
  over=true
  for _,link in links do link:Disconnect() end
  player:SetAttribute("WMFlight",nil)
  touch.TouchControlsEnabled=true
  prompts.Enabled=true
  for other,on in hidden do other.Enabled=on end
  local camera=workspace.CurrentCamera
  local c=player.Character
  local hum=c and c:FindFirstChildOfClass("Humanoid")
  if camera then
   camera.CameraType=Enum.CameraType.Custom
   if hum then camera.CameraSubject=hum end
  end
  if controls then pcall(controls.Enable,controls) end
  gui:Destroy() safe:Destroy()
 end
 local ok,why=xpcall(function()
  local dark=make("Frame",gui,{Size=UDim2.fromScale(1,1),BackgroundColor3=Color3.new(),BorderSizePixel=0,ZIndex=1})
  local top=make("Frame",gui,{Size=UDim2.fromScale(1,0),BackgroundColor3=Color3.new(),BorderSizePixel=0,ZIndex=2})
  local bottom=make("Frame",gui,{AnchorPoint=Vector2.new(0,1),Position=UDim2.fromScale(0,1),Size=UDim2.fromScale(1,0),BackgroundColor3=Color3.new(),BorderSizePixel=0,ZIndex=2})
  local text=make("TextLabel",safe,{AnchorPoint=Vector2.new(.5,1),Position=UDim2.new(.5,0,1,-6),BackgroundTransparency=1,FontFace=Font.new("rbxasset://fonts/families/Nunito.json",Enum.FontWeight.Heavy),Text="",TextColor3=ivory,TextScaled=true,TextWrapped=true})
  make("UITextSizeConstraint",text,{MaxTextSize=26,MinTextSize=12})
  local skip=make("TextButton",safe,{Name="Skip",AnchorPoint=Vector2.new(1,0),BackgroundColor3=ink,BackgroundTransparency=.15,BorderSizePixel=0,FontFace=Font.new("rbxasset://fonts/families/Nunito.json",Enum.FontWeight.Heavy),Text=t("skip").."  ›",TextColor3=ivory,TextSize=17,Size=UDim2.fromOffset(148,46),Position=UDim2.new(1,-14,0,12)})
  round(skip,13)
  make("UIStroke",skip,{ApplyStrokeMode=Enum.ApplyStrokeMode.Border,Color=line,Thickness=1.5})
  local function fit()
   local s=gui.AbsoluteSize
   local bar=math.max(58,s.Y*.12)
   bottom.Size=UDim2.new(1,0,0,bar)
   top.Size=UDim2.new(1,0,0,s.Y*.12)
   text.Size=UDim2.new(1,-40,0,bar-12)
  end
  table.insert(links,gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit))
  fit()
  table.insert(links,skip.Activated:Connect(finish))
  local keys={[Enum.KeyCode.Space]=true,[Enum.KeyCode.Return]=true,[Enum.KeyCode.E]=true,[Enum.KeyCode.Backspace]=true,[Enum.KeyCode.ButtonA]=true,[Enum.KeyCode.ButtonB]=true,[Enum.KeyCode.ButtonX]=true}
  local since=os.clock()
  -- A press on the loading screen must not skip the flight.
  table.insert(links,input.InputBegan:Connect(function(o) if keys[o.KeyCode] and os.clock()-since>.6 then finish() end end))
  table.insert(links,player.CharacterRemoving:Connect(finish))
  table.insert(links,player:GetAttributeChangedSignal("WMStarter"):Connect(function() if attr("Starter") then finish() end end))
  local hum=player.Character and player.Character:FindFirstChildOfClass("Humanoid")
  if hum then table.insert(links,hum.Died:Connect(finish)) end
  task.delay(LONGEST,finish)
  player:SetAttribute("WMFlight",true)
  -- Stick and jump button would lie on the text.
  touch.TouchControlsEnabled=false
  prompts.Enabled=false
  for _,other in pg:GetChildren() do
   if other:IsA("ScreenGui") and other~=gui and other~=safe and other.Name~="TouchGui" and other.Enabled then hidden[other]=true other.Enabled=false end
  end
  local module=player.PlayerScripts:FindFirstChild("PlayerModule")
  if module then
   local fine,found=pcall(function() return require(module):GetControls() end)
   -- Loading the module may take a moment, the flight can be over by then.
   if over then return end
   if fine and found then controls=found pcall(controls.Disable,controls) end
  end
  for _,shot in shots(plot) do
   -- The area may still be on its way. The picture stays dark for a moment, then the next place has its turn.
   dark.BackgroundTransparency=0 text.TextTransparency=1
   local way=shot.way
   if shot.ready then
    local limit=os.clock()+WAIT
    local there=way~=nil and shot.ready()
    while way and not there and os.clock()<limit and not over do task.wait(.3) there=shot.ready() end
    if not there then way=shot.other end
   end
   if over then return end
   if not way then continue end
   text.Text=t(shot.text)
   local at=0
   while at<shot.time do
    local camera=workspace.CurrentCamera
    camera.CameraType=Enum.CameraType.Scriptable
    local a=at/shot.time
    -- Half even, half eased: soft at both ends without standing still.
    a=.4*a+.6*a*a*(3-2*a)
    local eye=way[1]:Lerp(way[2],a):Lerp(way[2]:Lerp(way[3],a),a)
    camera.CFrame=CFrame.lookAt(eye,way[4]:Lerp(way[5],a))
    local seen=math.clamp(math.min(at,shot.time-at)/FADE,0,1)
    dark.BackgroundTransparency=seen
    text.TextTransparency=1-seen
    at+=math.min(run.PreRender:Wait(),.1)
    if over then return end
   end
  end
 end,debug.traceback)
 finish()
 if not ok then warn("WM intro:",why) end
end
local played=false
local function start()
 if played or attr("Intro")~=true then return end
 played=true
 -- The loading screen comes first. A player who is already at work is left alone.
 local limit=os.clock()+20
 local plot
 while os.clock()<limit do
  plot=world:FindFirstChild(attr("Plot") or "")
  if plot and player.Character and not pg:FindFirstChild("WerkLoading") then break end
  task.wait(.1)
 end
 if attr("Starter") or not plot or not player.Character or pg:FindFirstChild("WerkLoading") then return end
 fly(plot)
 if not attr("Starter") then tell("storyStart") end
end
player:GetAttributeChangedSignal("WMIntro"):Connect(start)
task.spawn(start)

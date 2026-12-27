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
local function rect(parent,x,y,w,h,color,radius,kind)
 local f=Instance.new(kind or "Frame")
 f.BorderSizePixel=0
 if color then f.BackgroundColor3=rgb(color) else f.BackgroundTransparency=1 end
 f.Position=UDim2.fromOffset(x,y)
 f.Size=UDim2.fromOffset(w,h)
 if radius then Instance.new("UICorner",f).CornerRadius=UDim.new(0,radius) end
 f.Parent=parent
 return f
end
local function label(parent,x,y,w,h,msg,size,color,align,font)
 local l=rect(parent,x,y,w,h,nil,nil,"TextLabel")
 l.Text=msg
 l.Font=font or Enum.Font.GothamBold
 l.TextSize=size
 l.TextColor3=rgb(color)
 l.TextXAlignment=align or Enum.TextXAlignment.Center
 return l
end
local LEFT,RIGHT=Enum.TextXAlignment.Left,Enum.TextXAlignment.Right
local PANEL=158
local root=rect(gui,0,0,0,0,"FFFFFF")
root.Active=true
local grad=Instance.new("UIGradient",root)
grad.Color=ColorSequence.new({ColorSequenceKeypoint.new(0,rgb("2583E6")),ColorSequenceKeypoint.new(.6,rgb("8FD0FF")),ColorSequenceKeypoint.new(1,rgb("DDF4FF"))})
grad.Rotation=90
local scale=Instance.new("UIScale",root)

-- The factory, drawn entirely with UI. Zero is the middle of the belt, up is negative.
local scene=rect(root,0,0,0,0)
local zoom=Instance.new("UIScale",scene)
local function disc(x,y,d,color,clear)
 local f=rect(scene,x-d/2,y-d/2,d,d,color,d/2)
 f.BackgroundTransparency=clear or 0
 return f
end
disc(360,-250,190,"FFF3C4",.65)
disc(360,-250,130,"FFE08A")
local clouds={}
for i,c in {{-470,-265,1},{560,-185,.8},{-690,-190,.7}} do
 local k=c[3]
 local g=rect(scene,c[1],c[2],0,0)
 for _,p in {{0,0,130,34},{20,-24,56,56},{63,-13,42,42}} do rect(g,p[1]*k,p[2]*k,p[3]*k,p[4]*k,"FFFFFF",math.min(p[3],p[4])*k/2).BackgroundTransparency=.08 end
 clouds[i]={g,c[1],c[2]}
end
disc(-620,330,860,"8CD05F") disc(640,400,960,"8CD05F") disc(-250,480,1160,"6DBE4B") disc(330,560,1300,"5FB145")
for _,c in {{-545,-30,1},{-625,-14,1.25},{-480,-10,.8},{520,-22,1.1},{600,-8,.85},{690,-16,1.2}} do
 local x,y,k=table.unpack(c)
 rect(scene,x-5*k,y-40*k,10*k,70*k,"8A5A38",3)
 disc(x,y-62*k,66*k,"2F8F4E")
 disc(x-12*k,y-72*k,36*k,"47AB5F")
end
local smoke={}
for i=1,4 do smoke[i]=rect(scene,0,0,20,20,"FFFFFF",40) end
rect(scene,-334,-250,32,110,"C9573F",3)
rect(scene,-340,-258,44,14,"A9432F",4)
rect(scene,-334,-222,32,10,"F4EFE2")
-- Sawtooth roof: turned slabs whose lower half lies behind the wall.
local w,h=160*math.cos(math.rad(22)),160*math.sin(math.rad(22))
for i=0,4 do
 local tooth=rect(scene,-320+160*i-w/2,-168-h/2,w,h,"17897B")
 tooth.Rotation=-22
 rect(tooth,w-13,8,8,h-14,"BFE9FF",2)
end
rect(scene,-400,-176,800,176,"F6F0E1")
rect(scene,-410,-178,820,20,"1FA592",4)
rect(scene,-376,-146,752,146,"1D3A58",6)
for i=0,3 do
 rect(scene,-301.5+i*200,-146,3,16,"0D1F35")
 rect(scene,-320+i*200,-131,40,8,"FFD27A",4)
end
for i=0,8 do rect(scene,-362+i*82,-112,66,34,"2C5478",4) end
rect(scene,-1000,0,2000,17,"0D1F35")
rect(scene,-1000,2,2000,5,"3B5A7D")
local tread=rect(scene,0,0,0,0)
for x=-960,960,60 do rect(tread,x,2,5,5,"0D1F35") end
-- Goods on the belt: boards, the piece in wood, the painted piece, the carton. They change inside the machines.
local WOOD,GAP,COUNT,SPEED=rgb("E7B36A"),160,9,70
local paints={rgb("FF5A52"),rgb("19B8A6"),rgb("FFBF50"),rgb("C75BE0")}
local kinds={
 {{-26,-50,52,9},{-22,-41,7,41},{15,-41,7,41},{-15,-22,30,5}},
 {{-24,-34,48,8},{-24,-74,7,74},{17,-26,7,26},{-24,-74,30,8},{-24,-58,24,6}},
 {{-38,-46,76,9},{-32,-37,8,37},{24,-37,8,37},{-24,-34,48,6}},
}
local goods={}
for i=1,COUNT do
 local g=rect(scene,0,0,0,0)
 local boards,piece,box=rect(g,0,0,0,0),rect(g,0,0,0,0),rect(g,0,0,0,0)
 for k=0,2 do rect(boards,-34+k*3,-9-k*9,64,7,if k==1 then "D79C50" else "E7B36A",2) end
 local parts={}
 for _,r in kinds[(i-1)%3+1] do table.insert(parts,rect(piece,r[1],r[2],r[3],r[4],"E7B36A",2)) end
 rect(box,-30,-50,60,50,"D9A066",3)
 rect(box,-6,-50,12,50,"C48747")
 rect(box,8,-22,14,10,"FFFCF1",2)
 goods[i]={at=g,boards=boards,piece=piece,box=box,parts=parts,paint=paints[(i-1)%4+1]}
end
local machines={}
for i,color in {"2B66E0","19B877","F28B19"} do
 local m=rect(scene,0,0,0,0)
 rect(m,-50,-104,100,104,color,10)
 rect(m,-50,-104,100,16,"FFFFFF",8).BackgroundTransparency=.78
 rect(m,-38,-82,76,44,"0D1F35",8)
 rect(m,-58,-12,116,12,"0D1F35",4)
 rect(m,30,-118,14,16,"142B47",3)
 machines[i]={at=m,lamp=rect(m,31,-126,12,12,"FF8A3C",6),parts={}}
end
local saw,paint,pack=machines[1],machines[2],machines[3]
for i=1,3 do saw.parts[i]=rect(saw.at,-17,-77,34,34,"C9D6E4",3) end
rect(saw.at,-5,-65,10,10,"2B66E0",5)
for i=1,4 do
 local p=rect(paint.at,-47.5+i*16.5,-56,12,12,"FFFFFF",3)
 p.BackgroundColor3=paints[i]
 paint.parts[i]=p
end
rect(pack.at,-20,-62,40,18,"D9A066",3)
pack.parts[1]=rect(pack.at,-24,-80,48,7,"C9D6E4",2)
pack.parts[2]=rect(pack.at,-3,-82,6,8,"C9D6E4")

-- Below the belt: state, progress, tip and the way out.
local panel=rect(root,0,0,0,PANEL,"142B47")
local content=rect(panel,0,0,0,PANEL)
local status=label(content,0,10,0,24,"",20,"FFFCF1",LEFT)
local percent=label(content,0,10,90,24,"0 %",20,"FFBF50",RIGHT)
local track=rect(content,0,38,0,14,"0D1F35",7)
local fill=rect(track,2,2,0,10,"FFFFFF",5)
local shine=Instance.new("UIGradient",fill)
shine.Color=ColorSequence.new({ColorSequenceKeypoint.new(0,rgb("FF9A2E")),ColorSequenceKeypoint.new(.5,rgb("FFE2A6")),ColorSequenceKeypoint.new(1,rgb("FF9A2E"))})
local badge=rect(content,0,78,34,34,"FFBF50",17)
label(badge,0,0,34,34,"!",25,"142B47",nil,Enum.Font.GothamBlack)
local tip=label(content,46,62,0,66,"",21,"DCE8F4",LEFT)
tip.TextWrapped=true
local skip=rect(content,0,62,170,66,"24476F",14,"TextButton")
skip.Font=Enum.Font.GothamBold
skip.TextColor3=rgb("FFFCF1")
skip.TextSize=20
local skipEdge=Instance.new("UIStroke",skip)
skipEdge.ApplyStrokeMode=Enum.ApplyStrokeMode.Border
skipEdge.Color=rgb("4A6E9A")
skipEdge.Thickness=2

local title=rect(root,0,0,0,0)
local names,strokes={},{}
for i,color in {"142B47","FFFCF1"} do
 local l=label(title,0,if i==1 then 5 else 0,0,0,"",60,color,nil,Enum.Font.GothamBlack)
 local s=Instance.new("UIStroke",l)
 s.Color=rgb("142B47")
 s.LineJoinMode=Enum.LineJoinMode.Round
 names[i]=l strokes[i]=s
end
local plates={rect(title,-105,0,210,46,"142B47",12),rect(title,-105,0,210,46,"FFBF50",12)}
for _,p in plates do p.Rotation=-3 end
label(plates[2],0,0,210,46,"TYCOON",40,"142B47",nil,Enum.Font.GothamBlack)

-- Everything is laid out in a picture at least 540 high and 600 wide, then scaled to the screen.
local barWidth,spacing=0,260
local function layout()
 local size=gui.AbsoluteSize
 if size.X<1 or size.Y<1 then return end
 local s=math.min(size.Y/540,size.X/600,1.6)
 local W,H=size.X/s,size.Y/s
 local from,to=safe.AbsolutePosition-gui.AbsolutePosition,safe.AbsolutePosition+safe.AbsoluteSize-gui.AbsolutePosition
 local left,right=math.max(0,from.X/s),math.max(0,W-to.X/s)
 local top,bottom=math.max(0,from.Y/s),math.max(0,H-to.Y/s)
 if safe.AbsoluteSize.X<1 then left,right,top,bottom=0,0,0,0 end
 local below=PANEL+bottom
 scale.Scale=s
 root.Size=UDim2.fromOffset(W,H)
 local z=math.clamp(math.min((H-below-160)/240,W/900),1,1.7)
 zoom.Scale=z
 scene.Position=UDim2.fromOffset(W/2,H-below)
 spacing=math.min(260,W/z*.31)
 panel.Position=UDim2.fromOffset(0,H-below+16*z)
 panel.Size=UDim2.fromOffset(W,below)
 local inner=math.min(W-2*math.max(left,right)-48,900)
 content.Position=UDim2.fromOffset((W-inner)/2,0)
 content.Size=UDim2.fromOffset(inner,PANEL)
 status.Size=UDim2.fromOffset(inner-90,24)
 percent.Position=UDim2.fromOffset(inner-90,10)
 track.Size=UDim2.fromOffset(inner,14)
 barWidth=inner-4
 tip.Size=UDim2.fromOffset(inner-236,66)
 skip.Position=UDim2.fromOffset(inner-170,62)
 local two=W<760 and H>640
 local tall,wide=if two then 148 else 72,math.min(W-30,840)
 title.Position=UDim2.fromOffset(W/2,math.max(top+8,(H-below-250*z-tall-44)/2))
 for i,l in names do
  l.Text=if two then "FURNITURE\nFACTORY" else "FURNITURE FACTORY"
  l.TextSize=if two then 84 else wide/11.1
  l.Position=UDim2.fromOffset(-wide/2,if i==1 then 5 else 0)
  l.Size=UDim2.fromOffset(wide,tall)
  -- Strokes are measured in pixels of the screen.
  strokes[i].Thickness=5*s
 end
 plates[1].Position=UDim2.fromOffset(-105,tall+1)
 plates[2].Position=UDim2.fromOffset(-105,tall-3)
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
 fill.Size=UDim2.fromOffset(math.max(10,barWidth*shown),10)
 percent.Text=math.round(shown*100).." %"
 shine.Offset=Vector2.new(now*.7%2-1,0)
 for i,c in clouds do c[1].Position=UDim2.fromOffset(c[2]+30*math.sin(now*.12+i),c[3]) end
 for i,p in smoke do
  local f=(now*.35+i/4)%1
  local d=20+f*34
  p.Size=UDim2.fromOffset(d,d)
  p.Position=UDim2.fromOffset(-318+f*46-d/2,-262-f*62-d/2)
  p.BackgroundTransparency=.15+.85*f
 end
 tread.Position=UDim2.fromOffset(now*SPEED%60,0)
 for i,g in goods do
  local x=(now*SPEED+i*GAP)%(COUNT*GAP)-COUNT*GAP/2
  g.at.Position=UDim2.fromOffset(x,0)
  local stage=if x<-spacing then 1 elseif x<0 then 2 elseif x<spacing then 3 else 4
  if stage~=g.stage then
   g.stage=stage
   g.boards.Visible=stage==1
   g.piece.Visible=stage==2 or stage==3
   g.box.Visible=stage==4
   for _,p in g.parts do p.BackgroundColor3=if stage==3 then g.paint else WOOD end
  end
 end
 for i,m in machines do
  m.at.Position=UDim2.fromOffset((i-2)*spacing,.8*math.sin(now*22+i))
  m.lamp.BackgroundColor3=if math.sin(now*8+i*2)>0 then rgb("FFE08A") else rgb("FF8A3C")
 end
 for i,p in saw.parts do p.Rotation=(i-1)*30+now*400%360 end
 for i,p in paint.parts do
  local tall=12+10*(1+math.sin(now*4+i*1.6))
  p.Size=UDim2.fromOffset(12,tall)
  p.Position=UDim2.fromOffset(-47.5+i*16.5,-44-tall)
 end
 local press=8*(1+math.sin(now*5))
 pack.parts[1].Position=UDim2.fromOffset(-24,-80+press)
 pack.parts[2].Size=UDim2.fromOffset(6,8+press)
end)
local function close()
 if closed then return end
 closed=true
 root.Active=false
 skip.Interactable=false
 -- The picture slides up and shows the yard behind it.
 local out=tween:Create(root,TweenInfo.new(.35,Enum.EasingStyle.Quad,Enum.EasingDirection.In),{Position=UDim2.fromScale(0,-1.05)})
 out.Completed:Once(function()
  motion:Disconnect()
  gui:Destroy()
  safe:Destroy()
 end)
 out:Play()
end
skip.Activated:Connect(close)
safe.Parent=pg
gui.Parent=pg
layout()
first:RemoveDefaultLoadingScreen()
-- Short tips in random order. The names of the keys follow the device.
task.spawn(function()
 local tips={"tipPad","tipSprint","tipLoad","tipDrive","tipRefine","tipMaster","tipFriends"}
 Random.new():Shuffle(tips)
 local index=0
 while not closed do
  index=index%#tips+1
  local key=tips[index]
  if key=="tipSprint" or key=="tipLoad" then
   local kind=input.PreferredInput
   key..=if kind==Enum.PreferredInput.Touch then "Touch" elseif kind==Enum.PreferredInput.Gamepad then "Pad" else "Key"
  end
  tip.Text=t(key)
  tween:Create(tip,TweenInfo.new(.3),{TextTransparency=0}):Play()
  task.wait(5)
  tween:Create(tip,TweenInfo.new(.25),{TextTransparency=1}):Play()
  task.wait(.27)
 end
end)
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
 if phase==6 and elapsed>1.6 then task.wait(.25) close() break end
 -- Waiting for the save does not use up the time for the plot and the controls.
 if player:GetAttribute("WMLoad") then limit=os.clock()+30 end
 -- As long as files keep coming in there is no hurry.
 if phase==5 then limit=assets.moved+30 end
 if os.clock()>limit or elapsed>240 then close() break end
 task.wait(.1)
end

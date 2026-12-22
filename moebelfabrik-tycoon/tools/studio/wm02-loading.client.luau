-- WM-02C. Only local essentials gate entry. The city streams independently.
local run=game:GetService("RunService")
if game.PlaceId~=79033653140107 then return end
local first=game:GetService("ReplicatedFirst")
local player=game:GetService("Players").LocalPlayer
local pg=player:WaitForChild("PlayerGui")
local L=require(first:WaitForChild("WMText"))
local Icons=require(first:WaitForChild("WMIcons"))
-- The HUD icons load while this screen is up. Entry does not wait for them.
task.spawn(function()
 local list={}
 for _,id in Icons.sheets do
  local image=Instance.new("ImageLabel")
  image.Image=id
  table.insert(list,image)
 end
 game:GetService("ContentProvider"):PreloadAsync(list)
end)
local function t(key) return L.text(player:GetAttribute("WMLanguage") or L.detect(player.LocaleId),key) end
local gui=Instance.new("ScreenGui")
gui.AutoLocalize=false
gui.Name="WerkLoading"
gui.ResetOnSpawn=false
gui.IgnoreGuiInset=true
gui.DisplayOrder=500
gui.ZIndexBehavior=Enum.ZIndexBehavior.Sibling
local rgb=Color3.fromHex
local function rect(parent,x,y,w,h,color,kind)
 local f=Instance.new(kind or "Frame")
 f.BorderSizePixel=0
 f.BackgroundColor3=rgb(color)
 f.Position=UDim2.fromOffset(x,y)
 f.Size=UDim2.fromOffset(w,h)
 f.Parent=parent
 return f
end
local function round(f,n)
 local u=Instance.new("UICorner")
 u.CornerRadius=UDim.new(0,n)
 u.Parent=f
end
local bg=rect(gui,0,0,1,1,"102840")
bg.Size=UDim2.fromScale(1,1)
bg.Active=true
local grad=Instance.new("UIGradient")
grad.Color=ColorSequence.new(rgb("FFFFFF"),rgb("6590B8"))
grad.Rotation=75
grad.Parent=bg
local center=rect(bg,0,0,540,470,"102840")
center.BackgroundTransparency=1
center.AnchorPoint=Vector2.one*.5
center.Position=UDim2.fromScale(.5,.5)
local scale=Instance.new("UIScale",center)
local function resize()
 local size=gui.AbsoluteSize
 scale.Scale=math.min(1.25,(size.X-18)/540,(size.Y-28)/470)
end
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(resize)
resize()
local function label(y,h,msg,size,color)
 local l=rect(center,0,y,540,h,"102840","TextLabel")
 l.BackgroundTransparency=1
 l.Text=msg
 l.Font=Enum.Font.GothamBold
 l.TextColor3=rgb(color)
 l.TextSize=size
 return l
end
-- A skyline, sawtooth workshop and a stack of timber drawn entirely with UI.
round(rect(center,316,10,106,106,"FFBD56"),60)
for i,h in {30,56,48,90,68,34,44,72,48,36,55,78,40,67,36} do
 rect(center,25+i*29,145-h,25,h,"2D536E")
end
rect(center,119,38,19,104,"7096AD")
rect(center,116,32,25,9,"A3C9D7")
rect(center,99,94,340,65,"E7F1EB")
for i=0,2 do
 local x=99+i*112
 rect(center,x,77,112,22,"E7F1EB")
 rect(center,x,66,114,13,"4183F8").Rotation=-10
 rect(center,x+9,84,95,13,"284C62")
 for j=1,3 do rect(center,x+9+j*23,84,3,13,"A3C9D7") end
end
for i=0,3 do rect(center,115+38*i,114,30,31,"4183F8") end
rect(center,301,108,116,51,"193852")
for i=0,2 do rect(center,311,146-i*12,95,9,"F4B85A") end
round(rect(center,28,158,484,5,"9EBBC4"),3)
label(178,72,"WERKSTÜCK",62,"FFFAEE")
label(245,30,t("factory"),17,"FFBF50")
local track=rect(center,48,308,444,10,"294A67")
round(track,5)
local fill=rect(track,0,0,10,10,"5195FF")
round(fill,5)
local status=label(326,38,"",19,"E2ECF3")
local skip=rect(center,150,390,240,64,"244D71","TextButton")
round(skip,14)
skip.Font=Enum.Font.GothamBold
skip.TextColor3=rgb("FFFFFF")
skip.TextSize=22
skip.Text=t("skip").."  ›"
local closed=false
local function close()
 if closed then return end
 closed=true
 gui:Destroy()
end
skip.Activated:Connect(close)
gui.Parent=pg
first:RemoveDefaultLoadingScreen()
local start=os.clock()
local tween=game:GetService("TweenService")
local last=0
local function step()
 if not game:IsLoaded() then return 1,t("map") end
 if workspace:GetAttribute("WM02Active")~=true then return 5,"" end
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
 return 5,t("plot").." "..name.." · "..t("Ready")
end
while not closed do
 local phase,msg=step()
 if phase~=last then
  last=phase
  tween:Create(fill,TweenInfo.new(.24),{Size=UDim2.fromScale(phase/5,1)}):Play()
 end
 local elapsed=os.clock()-start
 status.Text=msg..(phase<5 and string.rep(".",1+math.floor(elapsed*2)%3) or "")
 if phase==5 and elapsed>1.6 then task.wait(.25) close() break end
 if elapsed>(if player:GetAttribute("WMLoad") then 130 else 30) then close() break end
 task.wait(.1)
end

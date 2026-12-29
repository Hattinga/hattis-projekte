-- Loading screen. Stays until the save is there and the models around the player are loaded. Nobody gets locked out by a broken file.
local first=game:GetService("ReplicatedFirst")
local provider=game:GetService("ContentProvider")
local player=game:GetService("Players").LocalPlayer
local gui=Instance.new("ScreenGui")
gui.Name="Loading" gui.ScreenInsets=Enum.ScreenInsets.None gui.DisplayOrder=500 gui.ResetOnSpawn=false
local function make(class,parent,set)
 local o=Instance.new(class)
 for k,v in set do o[k]=v end
 if o:IsA("GuiObject") then o.BorderSizePixel=0 end
 o.Parent=parent
 return o
end
local root=make("Frame",gui,{Size=UDim2.fromScale(1,1),BackgroundColor3=Color3.fromHex("1D2B3A"),Active=true})
local function label(y,height,size,text)
 return make("TextLabel",root,{AnchorPoint=Vector2.new(.5,.5),Position=UDim2.fromScale(.5,y),Size=UDim2.fromScale(.86,height),BackgroundTransparency=1,Font=Enum.Font.GothamBlack,TextColor3=Color3.new(1,1,1),TextSize=size,TextWrapped=true,Text=text})
end
local title=label(.42,.3,44,"")
local line=label(.62,.1,20,"")
line.Font=Enum.Font.GothamBold
local track=make("Frame",root,{AnchorPoint=Vector2.new(.5,.5),Position=UDim2.fromScale(.5,.72),Size=UDim2.new(.6,0,0,10),BackgroundColor3=Color3.new(1,1,1),BackgroundTransparency=.7})
make("UICorner",track,{CornerRadius=UDim.new(.5,0)})
local fill=make("Frame",track,{Size=UDim2.fromScale(0,1),BackgroundColor3=Color3.fromHex("FFC043")})
make("UICorner",fill,{CornerRadius=UDim.new(.5,0)})
local skip=make("TextButton",root,{AnchorPoint=Vector2.new(.5,.5),Position=UDim2.fromScale(.5,.86),Size=UDim2.fromOffset(190,48),BackgroundColor3=Color3.new(1,1,1),BackgroundTransparency=.85,Font=Enum.Font.GothamBold,TextSize=18,TextColor3=Color3.new(1,1,1),Text="",Visible=false})
make("UICorner",skip,{CornerRadius=UDim.new(.5,0)})
gui.Parent=player:WaitForChild("PlayerGui")
first:RemoveDefaultLoadingScreen()

local shared=game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Text=require(shared:WaitForChild("Text"))
title.Text=require(shared:WaitForChild("Config")).title
local function t(key) return Text.get(player:GetAttribute("Language") or Text.detect(player.LocaleId),key) end
local SKIP,LIMIT=20,90 -- seconds
local start,closed=os.clock(),false
skip.Activated:Connect(function() closed=true end)
local done,total,loaded=0,0,false
task.spawn(function()
 if not game:IsLoaded() then game.Loaded:Wait() end
 local seen,quiet={},0
 while quiet<4 do -- streaming brings parts one after another, so look until nothing new turns up
  local list={}
  for _,o in workspace:GetDescendants() do
   local id=if o:IsA("MeshPart") then o.MeshId..o.TextureID elseif o:IsA("Decal") then o.Texture else ""
   if id~="" and not seen[id] then seen[id]=true table.insert(list,o) end
  end
  if #list==0 then quiet+=1 task.wait(.3) continue end
  quiet=0
  total+=#list
  for at=1,#list,20 do
   pcall(provider.PreloadAsync,provider,table.move(list,at,math.min(at+19,#list),1,{}))
   done=math.min(total,done+20)
  end
 end
 loaded=true
end)
local shown=0
while not closed do
 local ready=player:GetAttribute("Ready")
 local elapsed=os.clock()-start
 local goal=(if ready then .4 else .3*(1-math.exp(-elapsed/4)))+(if loaded then .6 elseif total>0 then .55*done/total else 0)
 shown=math.max(shown,shown+(goal-shown)*.25)
 fill.Size=UDim2.fromScale(math.min(1,shown),1)
 line.Text=t(if ready then "loading" else "loadingSave")
 skip.Text=t("skip")
 -- Without a save there is nothing to skip to.
 skip.Visible=elapsed>SKIP and ready==true
 if ready and loaded and elapsed>1 or ready and elapsed>LIMIT then break end
 task.wait(.05)
end
fill.Size=UDim2.fromScale(1,1)
root.Active=false
for _,o in root:GetDescendants() do if o:IsA("GuiObject") then o.Visible=false end end
game:GetService("TweenService"):Create(root,TweenInfo.new(.4),{BackgroundTransparency=1}):Play()
task.wait(.45)
gui:Destroy()

-- HUD: money and settings. Built for a small phone first (Galaxy A06, about 705 x 338 left for the game), every button at least 44 high.
local player=game:GetService("Players").LocalPlayer
local storage=game:GetService("ReplicatedStorage")
local Text=require(storage:WaitForChild("Shared"):WaitForChild("Text"))
local setting=storage:WaitForChild("Setting")
local gui=Instance.new("ScreenGui")
gui.Name="Hud" gui.ResetOnSpawn=false gui.ScreenInsets=Enum.ScreenInsets.CoreUISafeInsets gui.AutoLocalize=false
gui.ZIndexBehavior=Enum.ZIndexBehavior.Sibling
local INK=Color3.fromHex("1B2430")
local function make(class,parent,set)
 local o=Instance.new(class)
 for k,v in set do o[k]=v end
 if o:IsA("GuiObject") then o.BorderSizePixel=0 end
 o.Parent=parent
 return o
end
local function button(parent,name,set,color)
 local b=make("TextButton",parent,set)
 b.Name=name b.Font=Enum.Font.GothamBlack b.TextSize=18 b.TextColor3=Color3.new(1,1,1) b.BackgroundColor3=Color3.fromHex(color)
 make("UICorner",b,{CornerRadius=UDim.new(0,12)})
 make("UIStroke",b,{Color=INK,Thickness=3,ApplyStrokeMode=Enum.ApplyStrokeMode.Border})
 make("UIStroke",b,{Color=INK,Thickness=2})
 return b
end
local scale=make("UIScale",gui,{})
local money=make("TextLabel",gui,{Name="Money",AnchorPoint=Vector2.new(.5,0),Position=UDim2.new(.5,0,0,8),Size=UDim2.fromOffset(170,44),BackgroundColor3=Color3.fromHex("2FB25A"),Font=Enum.Font.GothamBlack,TextSize=24,TextColor3=Color3.new(1,1,1)})
make("UICorner",money,{CornerRadius=UDim.new(0,12)})
make("UIStroke",money,{Color=INK,Thickness=3,ApplyStrokeMode=Enum.ApplyStrokeMode.Border})
local open=button(gui,"Settings",{AnchorPoint=Vector2.new(1,0),Position=UDim2.new(1,-10,0,8),Size=UDim2.fromOffset(150,44)},"3D7DD8")
local panel=make("Frame",gui,{Name="Panel",AnchorPoint=Vector2.new(.5,.5),Position=UDim2.fromScale(.5,.55),Size=UDim2.fromOffset(340,190),BackgroundColor3=Color3.fromHex("F4F1E8"),Visible=false,Active=true})
make("UICorner",panel,{CornerRadius=UDim.new(0,16)})
make("UIStroke",panel,{Color=INK,Thickness=3})
local head=make("TextLabel",panel,{Position=UDim2.fromOffset(18,8),Size=UDim2.new(1,-80,0,44),BackgroundTransparency=1,Font=Enum.Font.GothamBlack,TextSize=22,TextColor3=INK,TextXAlignment=Enum.TextXAlignment.Left})
local close=button(panel,"Close",{AnchorPoint=Vector2.new(1,0),Position=UDim2.new(1,-10,0,8),Size=UDim2.fromOffset(44,44),Text="X"},"E2483D")
local language=button(panel,"Language",{Position=UDim2.fromOffset(18,66),Size=UDim2.new(1,-36,0,48)},"3D7DD8")
local music=button(panel,"Music",{Position=UDim2.fromOffset(18,126),Size=UDim2.new(1,-36,0,48)},"3D7DD8")
for _,b in {language,music} do b.TextSize=17 end
local function code() return player:GetAttribute("Language") or "en" end
local function draw()
 local function t(key) return Text.get(code(),key) end
 gui.Enabled=player:GetAttribute("Ready")==true
 money.Text="$ "..tostring(player:GetAttribute("Money") or 0)
 open.Text=t("settings")
 head.Text=t("settings")
 language.Text=t("language")..": "..Text.names[code()]
 music.Text=t("music")..": "..t(if player:GetAttribute("Music")~=false then "on" else "off")
end
player.AttributeChanged:Connect(draw)
open.Activated:Connect(function() panel.Visible=not panel.Visible end)
close.Activated:Connect(function() panel.Visible=false end)
language.Activated:Connect(function() setting:FireServer("language",Text.codes[table.find(Text.codes,code())%#Text.codes+1]) end)
music.Activated:Connect(function() setting:FireServer("music",player:GetAttribute("Music")==false) end)
local function fit() scale.Scale=math.clamp(gui.AbsoluteSize.Y/400,1,1.8) end
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
gui.Parent=player:WaitForChild("PlayerGui")
fit()
draw()

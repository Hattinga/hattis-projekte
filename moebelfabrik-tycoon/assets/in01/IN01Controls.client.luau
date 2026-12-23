-- Studio-only input labels for the private reference bay.
if not game:GetService("RunService"):IsStudio() or game.PlaceId~=79033653140107 then return end
local player=game.Players.LocalPlayer
local prompts=game:GetService("ProximityPromptService")
local de=game:GetService("LocalizationService").RobloxLocaleId:sub(1,2)=="de"
local touch=game:GetService("UserInputService").TouchEnabled
local labels=if de then {A="Klein 1",B="Klein 2",L="Groß",Rack="Quad"} else {A="Small 1",B="Small 2",L="Large",Rack="ATV"}
local messages=if de then {PICKED="Aufgenommen",RETURNED="Im Regal",LOADED="Verladen",FULL="Quad voll",EMPTY="Quad leer",ABSENT="Fach leer",BUSY="Kurz warten"} else {PICKED="Picked up",RETURNED="On shelf",LOADED="Loaded",FULL="ATV full",EMPTY="ATV empty",ABSENT="Slot empty",BUSY="Please wait"}
local ui=Instance.new("ScreenGui")
ui.Name="IN01Controls"
ui.ResetOnSpawn=false
ui.DisplayOrder=100
ui.Parent=player:WaitForChild("PlayerGui")
local panel=Instance.new("Frame")
panel.AnchorPoint=Vector2.new(.5,0)
panel.Position=UDim2.new(.5,0,0,6)
panel.Size=UDim2.new(1,-12,0,46)
panel.BackgroundTransparency=1
panel.Parent=ui
local layout=Instance.new("UIListLayout")
layout.FillDirection=Enum.FillDirection.Horizontal
layout.HorizontalAlignment=Enum.HorizontalAlignment.Center
layout.SortOrder=Enum.SortOrder.LayoutOrder
layout.Padding=UDim.new(0,4)
layout.Parent=panel
local status=Instance.new("TextLabel")
status.Position=UDim2.new(.5,-78,0,56)
status.Size=UDim2.fromOffset(156,28)
status.BackgroundColor3=Color3.fromRGB(28,38,53)
status.TextColor3=Color3.new(1,1,1)
status.Font=Enum.Font.GothamMedium
status.TextSize=14
status.Visible=false
status.Parent=ui
Instance.new("UICorner",status)
local serial=0
player:GetAttributeChangedSignal("IN01Result"):Connect(function()
 local result=player:GetAttribute("IN01Result")
 if not result then return end
 serial+=1
 local n=serial
 status.Text=messages[result] or result
 status.Visible=true
 task.delay(1.2,function() if serial==n then status.Visible=false end end)
end)
local buttons={}
local function show(prompt)
 local id=prompt:GetAttribute("FitId")
 if not labels[id] or buttons[prompt] then return end
 local button=Instance.new("TextButton")
 buttons[prompt]=button
 button.Name=id
 button.Size=UDim2.new(.235,0,0,44)
 local limit=Instance.new("UISizeConstraint")
 limit.MaxSize=Vector2.new(122,44)
 limit.Parent=button
 button.LayoutOrder=({A=1,B=2,L=3,Rack=4})[id]
 button.Text=(if touch then "" else prompt.KeyboardKeyCode.Name.."  ·  ")..labels[id]
 button.TextSize=15
 button.Font=Enum.Font.GothamBold
 button.TextColor3=Color3.new(1,1,1)
 button.BackgroundColor3=if id=="Rack" then Color3.fromRGB(42,72,200) else Color3.fromRGB(28,38,53)
 Instance.new("UICorner",button)
 button.Parent=panel
 button.Activated:Connect(function()
  if not prompt.Parent then return end
  prompt:InputHoldBegin()
  prompt:InputHoldEnd()
 end)
end
prompts.PromptShown:Connect(show)
prompts.PromptHidden:Connect(function(prompt)
 if buttons[prompt] then buttons[prompt]:Destroy();buttons[prompt]=nil end
end)


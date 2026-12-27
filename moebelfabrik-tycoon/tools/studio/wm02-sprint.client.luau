-- F1-A4: sprinting on foot. LeftShift held, left stick pressed or the touch button. Needs StarterPlayer.EnableMouseLockOption=false.
if game.PlaceId~=79033653140107 then return end
if workspace:GetAttribute("WM02Active")~=true then return end
local input=game:GetService("UserInputService")
local player=game:GetService("Players").LocalPlayer
local WALK,SPRINT,WIDER=game:GetService("StarterPlayer").CharacterWalkSpeed,26,6
local RAMP=.28
local hex=Color3.fromHex
local white,text,accent=hex("FFFFFF"),hex("26221E"),hex("E4472F")

-- Below the HUD, so its windows cover the button.
local gui=Instance.new("ScreenGui")
gui.Name="WMSprint"
gui.AutoLocalize=false
gui.ResetOnSpawn=false
gui.DisplayOrder=4
gui.Parent=player:WaitForChild("PlayerGui")
local button=Instance.new("TextButton")
button.Name="Sprint"
button.AnchorPoint=Vector2.one
button.BorderSizePixel=0
button.BackgroundColor3=white
button.BackgroundTransparency=.15
button.FontFace=Font.new("rbxasset://fonts/families/Nunito.json",Enum.FontWeight.Heavy)
button.Text="»"
button.TextColor3=text
button.Visible=false
Instance.new("UICorner",button).CornerRadius=UDim.new(.5,0)
local edge=Instance.new("UIStroke",button)
edge.ApplyStrokeMode=Enum.ApplyStrokeMode.Border
edge.Thickness=3
edge.Color=text
edge.Enabled=false
button.Parent=gui

local held,latched=false,false
local function latch(on)
 latched=on
 button.BackgroundColor3=if on then accent else white
 button.TextColor3=if on then white else text
 edge.Enabled=on
end
button.Activated:Connect(function() latch(not latched) end)
input.InputBegan:Connect(function(o,processed)
 if processed then return end
 if o.KeyCode==Enum.KeyCode.LeftShift then held=true
 elseif o.KeyCode==Enum.KeyCode.ButtonL3 then latch(not latched) end
end)
-- The release counts even when a text box or menu took the key.
input.InputEnded:Connect(function(o) if o.KeyCode==Enum.KeyCode.LeftShift then held=false end end)
input.WindowFocusReleased:Connect(function() held=false end)

-- Left of the jump button, above it on a narrow phone.
local function place()
 local touch=player.PlayerGui:FindFirstChild("TouchGui")
 local jump=touch and touch:FindFirstChild("JumpButton",true)
 local size=gui.AbsoluteSize
 local small=math.min(size.X,size.Y)<=500
 local s=if small then 70 else 120
 local at=Vector2.new(size.X-(if small then 95 else 170),size.Y-(if small then 90 else 210))
 if jump and jump.AbsoluteSize.X>0 then s=jump.AbsoluteSize.X at=jump.AbsolutePosition-gui.AbsolutePosition end
 local own=math.clamp(s*.78,54,84)
 button.Size=UDim2.fromOffset(own,own)
 button.TextSize=own*.62
 button.Position=if size.X>=620 then UDim2.fromOffset(at.X-12,at.Y+s-4)
  else UDim2.fromOffset(at.X+(s+own)*.5,math.min(at.Y-10,if size.X<560 then size.Y-152 else math.huge))
end

-- k runs from 0 (walking) to 1. The script only touches speed and view while k is above 0
-- and lets go as soon as somebody else has written another value.
local k,speed,view,wide=0,nil,nil,nil
local body
local clock=1
local function reset(c)
 body=c k=0 speed=nil
 latch(false)
end
game:GetService("RunService").Heartbeat:Connect(function(dt)
 local c=player.Character
 if c~=body then reset(c) end
 local hum=c and c:FindFirstChildOfClass("Humanoid")
 local root=c and c:FindFirstChild("HumanoidRootPart")
 local free=hum~=nil and root~=nil and hum.Health>0 and not hum.SeatPart and not root.Anchored and player:GetAttribute("WMRunning")==nil
 if not free and latched then latch(false) end
 clock+=dt
 if clock>.25 then
  clock=0
  button.Visible=free and input.PreferredInput==Enum.PreferredInput.Touch and player:GetAttribute("WMPlot")~=nil
  if button.Visible then place() end
 end
 if hum and speed and math.abs(hum.WalkSpeed-speed)>.05 then
  -- Foreign speed: leave it alone, only the view goes back.
  speed=nil
  latch(false) held=false
 end
 local want=free and (held or latched) and hum.MoveDirection.Magnitude>.1 and (speed~=nil or math.abs(hum.WalkSpeed-WALK)<.05)
 local goal=if want then 1 else 0
 if k==goal then return end
 k=if goal>k then math.min(1,k+dt/RAMP) else math.max(0,k-dt/RAMP)
 local smooth=k*k*(3-2*k)
 if hum and (speed or want) then
  speed=WALK+(SPRINT-WALK)*smooth
  hum.WalkSpeed=speed
  if k==0 then speed=nil end
 end
end)
-- The view follows on its own, so that a camera ride can take over at any time.
game:GetService("RunService").PreRender:Connect(function()
 local camera=workspace.CurrentCamera
 if not camera then return end
 if view and math.abs(camera.FieldOfView-wide)>.05 then view=nil end
 local smooth=if camera.CameraType==Enum.CameraType.Custom then k*k*(3-2*k) else 0
 if smooth==0 then
  if view then camera.FieldOfView=view view=nil end
  return
 end
 if not view then
  if k==1 then return end
  view=camera.FieldOfView
 end
 wide=view+WIDER*smooth
 camera.FieldOfView=wide
end)

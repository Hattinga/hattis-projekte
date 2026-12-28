-- Music, LocalScript StarterPlayerScripts.WM02Music. One quiet track at a time: the opening while the game loads, a calm one on
-- foot and a livelier one behind the wheel. Own work made with SYNTRA (assets/audio/music). WMMusicOff on the player turns it off, the server saves it.
local tracks={menu={id=85535876187565,volume=.3},day={id=95251767952604,volume=.2},drive={id=102477758132702,volume=.24}}
local FADE,HOLD=2.5,4 -- seconds: change of the track, time a new place has to last
local player=game:GetService("Players").LocalPlayer
local service=game:GetService("SoundService")
local tweens=game:GetService("TweenService")
local pg=player:WaitForChild("PlayerGui")
local sounds={}
for name,track in tracks do
 if track.id==0 then continue end
 local s=Instance.new("Sound")
 s.Name="WM_Music_"..name s.SoundId="rbxassetid://"..track.id
 s.Looped=true s.Volume=0
 s.Parent=service
 sounds[name]=s
end
local current
local function change(name)
 if name==current then return end
 current=name
 for id,s in sounds do
  if id==name then
   -- A track goes on where it stopped, so the start is not heard again and again.
   if s.TimePosition>0 then s:Resume() else s:Play() end
  end
  local out=tweens:Create(s,TweenInfo.new(FADE),{Volume=if id==name then tracks[id].volume else 0})
  if id~=name then out.Completed:Once(function(state) if state==Enum.PlaybackState.Completed and current~=id then s:Pause() end end) end
  out:Play()
 end
end
local function wanted()
 if player:GetAttribute("WMMusicOff") then return "" end
 if pg:FindFirstChild("WerkLoading") then return "menu" end
 local hum=player.Character and player.Character:FindFirstChildOfClass("Humanoid")
 return if hum and hum.SeatPart then "drive" else "day"
end
player:GetAttributeChangedSignal("WMMusicOff"):Connect(function() change(wanted()) end)
local next,since="",0
while true do
 local name=wanted()
 if name~=next then next,since=name,os.clock() end
 -- Getting in and out quickly does not change the music each time.
 if not current or current=="menu" or current=="" or name=="" or os.clock()-since>HOLD then change(name) end
 task.wait(.5)
end

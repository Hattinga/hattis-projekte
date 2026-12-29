-- Background music from Config.music, one track after another. The player turns it off in the settings, the server saves that.
local player=game:GetService("Players").LocalPlayer
local Config=require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Config"))
if #Config.music==0 then return end
local sound=Instance.new("Sound")
sound.Name="Music" sound.Volume=0 sound.Parent=game:GetService("SoundService")
local at=0
local function play()
 at=at%#Config.music+1
 sound.SoundId="rbxassetid://"..Config.music[at]
 sound:Play()
end
sound.Ended:Connect(play)
local function volume()
 local goal=if player:GetAttribute("Music")==false then 0 else Config.musicVolume
 game:GetService("TweenService"):Create(sound,TweenInfo.new(1.5),{Volume=goal}):Play()
end
player:GetAttributeChangedSignal("Music"):Connect(volume)
play()
volume()

-- ReplicatedFirst.WMAudio: every sound of the game. Own sounds share one sheet (assets/opus/audio/make.py), the others are licensed Roblox library sounds.
local SHEET="rbxassetid://84975890414464"
local own={sand={.65,4.65,true},hum={5.7,9.7,true},engine={10.75,14.75,true},lift={15.8,19.8,true},
 tape={20.45,21.3},sale={21.55,22.55},done={22.8,23.5},buy={23.75,24.35},click={24.6,24.67}}
local library={saw={"9114769852",true},drill={"9114242640",true},spray={"9119525650",true},drop={"9113466745"},birds={"9112831284",true}}
local A={ids={SHEET}}
for _,row in library do table.insert(A.ids,"rbxassetid://"..row[1]) end
-- far is the distance in studs where it fades out. Without far the sound is not placed in the world.
function A.new(parent,name,volume,far)
 local s=Instance.new("Sound")
 s.Name="WM_"..name s.Volume=volume
 local r=own[name]
 if r then
  s.SoundId=SHEET s.Looped=r[3]==true
  s.PlaybackRegionsEnabled=true s.PlaybackRegion=NumberRange.new(r[1],r[2]) s.LoopRegion=NumberRange.new(r[1],r[2])
 else s.SoundId="rbxassetid://"..library[name][1] s.Looped=library[name][2]==true end
 if far then s.RollOffMode=Enum.RollOffMode.InverseTapered s.RollOffMinDistance=8 s.RollOffMaxDistance=far end
 s.Parent=parent
 return s
end
function A.once(parent,name,volume,far)
 local s=A.new(parent,name,volume,far)
 s:Play()
 game:GetService("Debris"):AddItem(s,3)
 return s
end
function A.set(s,on) if on and not s.Playing then s:Play() elseif not on and s.Playing then s:Stop() end end
return table.freeze(A)

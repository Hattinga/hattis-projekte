-- F1 D3, Studio Edit only: late afternoon light, haze that grows with distance, clouds. Repeatable, saved with the place.
-- Values before F1: Soft, ClockTime 14.5, Latitude 0, Brightness 2.6, Atmosphere .24/.1/.15/.9, SunRays .01/.1, Bloom 1/24/2, no clouds.
assert(game.PlaceId==79033653140107 and not game:GetService("RunService"):IsRunning())
local L=game:GetService("Lighting")
local rgb=Color3.fromRGB
local function set(o,t) for k,v in t do o[k]=v end end
local function get(parent,class) local o=parent:FindFirstChildOfClass(class) if not o then o=Instance.new(class) o.Parent=parent end return o end
set(L,{LightingStyle=Enum.LightingStyle.Realistic,ClockTime=16.1,GeographicLatitude=28,Brightness=3,ExposureCompensation=.05,
 Ambient=rgb(104,104,116),OutdoorAmbient=rgb(138,140,154),ColorShift_Top=rgb(255,226,186),EnvironmentDiffuseScale=.6,EnvironmentSpecularScale=.5,ShadowSoftness=.25})
set(get(L,"Atmosphere"),{Density=.29,Offset=.14,Color=rgb(222,224,226),Decay=rgb(150,164,190),Glare=.3,Haze=1.25})
set(get(L,"SunRaysEffect"),{Intensity=.09,Spread=.7})
set(get(L,"BloomEffect"),{Intensity=.55,Size=30,Threshold=1.6})
set(get(L,"ColorCorrectionEffect"),{Brightness=.01,Contrast=.09,Saturation=.05,TintColor=rgb(255,249,240)})
set(get(workspace.Terrain,"Clouds"),{Cover=.56,Density=.42,Color=rgb(255,252,246)})
game:GetService("ChangeHistoryService"):SetWaypoint("F1 sky")
return "sun "..tostring(L:GetSunDirection())

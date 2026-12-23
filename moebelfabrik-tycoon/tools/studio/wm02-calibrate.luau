-- Edit only. Inject key, assetId, rows (from wm02-source.py) and apply before this block.
assert(game.PlaceId==79033653140107 and not game:GetService("RunService"):IsRunning())
local m=assert(workspace:FindFirstChild("WM01_"..key))
local target=Vector3.new(4600,0,0)
local yaw=CFrame.Angles(0,math.pi,0)
local n,missing,texture,ds,dp=0,0,0,0,0
local bad={}
local raw,src
local parts={}
for _,o in m:GetDescendants() do
 assert(not o:IsA("LuaSourceContainer"))
 if not o:IsA("MeshPart") then continue end
 n+=1
 local t=rows[o.Name]
 if not t or parts[o.Name] then
  missing+=1
  if #bad<4 then table.insert(bad,o.Name) end
  continue
 end
 parts[o.Name]=o
 local pos=Vector3.new(t[2],t[3],t[4])
 if not raw then raw=o.CFrame src=pos end
 dp=math.max(dp,(raw:PointToObjectSpace(o.Position)-yaw:VectorToWorldSpace(pos-src)).Magnitude)
 ds=math.max(ds,(o.Size-Vector3.new(t[5],t[6],t[7])).Magnitude)
 local sa=o:FindFirstChildWhichIsA("SurfaceAppearance")
 if t[12]==1 and o.TextureID=="" and not(sa and sa.ColorMap~="") then texture+=1 end
end
local expected=0
for name,t in rows do expected+=1 end
local stats={count=n,expected=expected,missing=missing,bad=bad,maxSize=ds,maxPos=dp,missingTex=texture}
if not apply then return stats end
assert(missing==0 and n==expected and ds<.015 and dp<.015 and texture==0)
local worst=0
for name,o in parts do
 local t=rows[name]
 local pos=Vector3.new(t[2],t[3],t[4])
 local size=Vector3.new(t[5],t[6],t[7])
 o.Anchored=true
 o.CanTouch=false
 o.CanCollide=false
 o.CanQuery=false
 o.Size=size:Max(Vector3.one*.00028)/.28
 o.CFrame=CFrame.new(target+pos/.28)*yaw
 o.Color=if t[12]==1 then Color3.new(1,1,1) else Color3.fromRGB(t[8],t[9],t[10])
 o.Transparency=t[11]
 o.DoubleSided=true
 o.Name=t[1]
 worst=math.max(worst,((o.Position-target)*.28-pos).Magnitude,(o.Size*.28-size).Magnitude)
end
m.WorldPivot=CFrame.new(target)
m:SetAttribute("WM02Asset",assetId)
stats.maxMm=worst*1000
game:GetService("ChangeHistoryService"):SetWaypoint("WM-02 "..key)
return stats

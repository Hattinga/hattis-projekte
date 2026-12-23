-- Inject data (ground triangles in metres in batches) and index.
assert(game.PlaceId==79033653140107 and not game:GetService("RunService"):IsRunning())
local world=workspace.WerkstueckWM02
local folder=world:FindFirstChild("WMGround") or Instance.new("Folder")
folder.Name="WMGround"
folder.Parent=world
local zone=Instance.new("Folder")
zone.Name="Cell"..index
assert(not folder:FindFirstChild(zone.Name))
local origin=world:GetAttribute("WM02Origin")
local function vertex(t,i)
 return Vector3.new(t[i],t[i+2],-t[i+1])/.28
end
local function half(a,b,h)
 local u=a-h
 local v=h-b
 if u.Magnitude<.002 or v.Magnitude<.002 then return end
 local right=u:Cross(v).Unit
 local p=Instance.new("WedgePart")
 p.Name="Surface"
 p.Size=Vector3.new(.42,u.Magnitude,v.Magnitude)
 p.CFrame=CFrame.fromMatrix(origin+(a+b)*.5-right*(if right.Y>0 then .21 else -.21),right,u.Unit,v.Unit)
 p.Anchored=true
 p.CastShadow=false
 p.CanTouch=false
 p.Transparency=1
 p.Parent=zone
end
for _,t in data do
 local a,b,c=vertex(t,1),vertex(t,4),vertex(t,7)
 if (a-b).Magnitude>(b-c).Magnitude then a,c=c,a end
 if (a-c).Magnitude>(b-c).Magnitude then a,b=b,a end
 local d=(c-b).Unit
 local h=b+d*(a-b):Dot(d)
 half(a,b,h)
 half(a,c,h)
end
zone.Parent=folder
return #zone:GetChildren()

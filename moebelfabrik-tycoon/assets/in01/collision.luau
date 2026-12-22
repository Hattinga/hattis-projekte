-- Invisible walk and load envelopes for the calibrated IN-01 package only.
assert(game.PlaceId==79033653140107 and not game:GetService("RunService"):IsRunning())
local bay=workspace.WerkstueckIN01
local origin=assert(bay:GetAttribute("IN01Origin"))
local old=workspace:FindFirstChild("IN01Collision")
if old then assert(old:GetAttribute("IN01"));old:Destroy() end
local group=Instance.new("Model")
group.Name="IN01Collision"
group:SetAttribute("IN01",true)
local function hull(name,x,y,z,w,d,h)
 local p=Instance.new("Part")
 p.Name=name
 p.Transparency=1
 p.Anchored=true
 p.CanTouch=false
 p.CastShadow=false
 p.Size=Vector3.new(w,h,d)/.28
 p.Position=origin+Vector3.new(x,z+h*.5,-y)/.28
 p.Parent=group
end
hull("Floor",0,0,-.2,10,8,.2)
hull("Quad",-3,-.55,0,1.08,1.96,.73)
hull("Rack",-3,.185,.73,.73,.477,.106)
hull("Bars",-3,-.8,.73,.86,.27,.39)
for i=0,3 do hull("Shelf"..i,-3,2,.128+.53*i,1.52,.68,.062) end
for _,s in {-1,1} do hull("Post"..s,-3+s*.8,2,0,.08,.68,2.12) end
for _,a in {{"Saw",-.81,2,.90},{"Join",.80,-.95,2.06}} do
 hull(a[1],a[2],a[3],0,1.68,.94,a[4])
 hull(a[1].."Out",a[2]+1.81,a[3],0,1.86,.58,.74)
end
group.Parent=workspace
game:GetService("ChangeHistoryService"):SetWaypoint("IN-01 collision envelopes")
return #group:GetChildren()

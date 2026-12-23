-- Server Play, fully built West site. No movement or simulated driving.
local site=workspace.WerkstueckWM02.West local b=site.Business local c=site:GetPivot()
local filter=RaycastParams.new() filter.FilterType=Enum.RaycastFilterType.Include filter.FilterDescendantsInstances={b}
local function probe(x,y,z,dx,dy,dz,want)
 local ray=workspace:Raycast(c:PointToWorldSpace(Vector3.new(x,z,-y)/.28),c:VectorToWorldSpace(Vector3.new(dx,dz,-dy)/.28),filter)
 local actual=ray and ray.Instance.Parent.Name or "Clear"
 assert(actual==want,actual.." vs "..want)
end
probe(-23,2,2,20,0,0,"Right")
probe(-23,2,2,-20,0,0,"Left")
probe(-23,2,2,0,20,0,"Back")
probe(-23,2,2,0,-20,0,"Front")
probe(-12,-16,2,0,12,0,"Clear")
probe(-23,2,2,0,0,8,"Roof")
probe(-23,2,2,0,0,-4,"Base")
probe(24,-40,1,0,-9,0,"Clear")
probe(0,-40,1,0,-9,0,"Fence")
probe(-14.7,-13,.8,0,2,0,"Safety")
probe(45,0,1,2,0,0,"Posts")
probe(-47,0,1,-2,0,0,"Plants")
assert(not b:FindFirstChild("Disc",true))
local n=0 for _,o in b:GetDescendants() do if o:IsA("MeshPart") and o.Name:find("_[%x]+$") then n+=1 end end
return {n,b.Quad.Chassis.Anchored,b.Quad.Seat.Occupant==nil,tostring(b.Quad:GetPivot().Position)}

-- Edit only, runs after plot-base.luau: the earth of an empty plot fills the bigger yard (y -55 to 57), driveway cutout included
local world=workspace.WerkstueckWM02 local M,out=.28,{}
for _,n in {"West","Heide","Hang","Au","Muehle","Sued"} do local w=world[n] local P=w:GetPivot() local k=0
 local grass=w.OPSite:FindFirstChild("LifeGround_8BAC56",true) assert(grass and grass.Size.Z*M<91,"already done "..n)
 for _,p in w.OPSite:GetDescendants() do
  if p:IsA("MeshPart") and (p.Name:find("^LifeGround_") or p.Name:find("^LifeTrack_")) then
   local r=P:ToObjectSpace(p.CFrame) local y=-r.Z*M local f=112/89.8
   p.Size=Vector3.new(p.Size.X*(if p==grass then 1.005 else 1),p.Size.Y,p.Size.Z*f*(if p==grass then 1.004 else 1)) -- the grass hides the edge
   p.CFrame=P*CFrame.new(r.X,r.Y,-(1+y*f)/M)*r.Rotation k+=1
  end
 end
 local earth=Instance.new("Folder") earth.Name="OPEarth" earth.Parent=w
 for _,p in w.OPSite:GetDescendants() do if p:IsA("MeshPart") and (p.Name:find("^LifeGround_") or p.Name:find("^LifeTrack_")) then p.Parent=earth end end
 table.insert(out,n.." "..k) end return table.concat(out,", ")

-- Client with a held package. Negative values indicate overlap with the oriented hand bounds in mm.
local c=game.Players.LocalPlayer.Character
local r={}
for _,side in {"Left","Right"} do
 local hand=c[side.."Hand"]
 local target=c.Humanoid["IN01"..side].Target
 local box=target.Parent
 local edge=box.CFrame:PointToWorldSpace(Vector3.new((side=="Left" and -1 or 1)*(if box.Name=="L" then .29 else .14)/.28,target.Position.Y,target.Position.Z))
 local visible=select(2,workspace.CurrentCamera:WorldToViewportPoint(edge))
 local best=math.huge
 for y=-75,75,5 do for z=-180,180,5 do
 local pos=box.CFrame:PointToWorldSpace(Vector3.new((side=="Left" and -1 or 1)*(if box.Name=="L" then .29 else .14)/.28,y/280,z/280))
 local dist=(hand.CFrame:PointToObjectSpace(pos):Abs()-hand.Size*.5)*280
 best=math.min(best,math.max(dist.X,dist.Y,dist.Z))
 end end
 r[side]={box.Name,best,visible}
end
return r

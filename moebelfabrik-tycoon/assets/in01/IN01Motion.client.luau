-- Preview the AS-03 reference pose and stroke locally. Originals stay on the server.
local run=game:GetService("RunService")
if not run:IsStudio() or game.PlaceId~=79033653140107 then return end
local source=workspace:WaitForChild("WerkstueckIN01")
local parts={}
local function register(o)
 if not o:IsA("MeshPart") or parts[o] then return end
 local role=if o.Name:match("^Join2Flex") then "hose"
  elseif o.Name:match("^Join2Ram") or o.Name:match("^Join2Tool") then "head"
  elseif o.Name:match("^Cut0Tool") then "saw" else nil
 if role then parts[o]={role=role,frame=o.CFrame,size=o.Size} end
end
source.DescendantAdded:Connect(register)
source.DescendantRemoving:Connect(function(o) parts[o]=nil end)
for _,o in source:GetDescendants() do register(o) end
run.PreRender:Connect(function()
 local camera=workspace.CurrentCamera
 if not camera or (camera.CFrame.Position-source:GetPivot().Position).Magnitude>125 then return end
 local phase=workspace:GetServerTimeNow()*math.pi
 local rise=.083/.28*(1-math.cos(phase))*.5
 local stroke=.068/.28*math.sin(phase*2)
 for o,d in parts do
  if d.role=="hose" then
   -- Keep the top fitting fixed while shortening the span to the moving joint.
   o.Size=d.size-Vector3.yAxis*rise
   o.CFrame=d.frame+Vector3.yAxis*(rise*.5)
  elseif d.role=="head" then
   o.CFrame=d.frame+Vector3.yAxis*rise
  else
   o.CFrame=d.frame+Vector3.xAxis*stroke
  end
 end
end)

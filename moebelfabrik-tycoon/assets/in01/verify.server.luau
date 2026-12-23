-- Fresh Studio playtest, server console. No manual preload required.
local run=game:GetService("RunService")
assert(run:IsStudio() and run:IsServer() and run:IsRunning() and game.PlaceId==79033653140107)
local players=game.Players:GetPlayers()
assert(#players==1,"Start a solo test")
local p=players[1]
local c=assert(p.Character)
local fit=game.ServerScriptService.IN01Test.Fit
local function walk(x,z,rot)
 c:PivotTo(CFrame.new(x,3.15,z)*CFrame.Angles(0,rot or 0,0))
 c.HumanoidRootPart.AssemblyLinearVelocity=Vector3.zero
end
local r={}
local function check(id,expected)
 local value=fit:Invoke(p,id)
 table.insert(r,value)
 assert(value==expected,id..": "..value.." expected "..expected)
end
local function shelf() walk(122,409.18) task.wait(.38) end
local function rack() walk(125.1,412.35,math.pi/2) task.wait(.38) end
local rp=RaycastParams.new()
rp.FilterType=Enum.RaycastFilterType.Include
rp.FilterDescendantsInstances={workspace.IN01Collision}
local gaps={}
local function support(id,name)
 local root=workspace.IN01Test[id.."Goods"][id]
 local hit=assert(workspace:Raycast(root.Position,Vector3.new(0,-1,0),rp),id)
 assert(hit.Instance.Name==name,id.." on "..hit.Instance.Name)
 local gap=math.abs(hit.Distance*.28-.084)
 assert(gap<.001,id.." gap "..gap)
 gaps[id..name]=gap*1000
end
support("A","Shelf1")
support("B","Shelf1")
support("L","Shelf2")
walk(132,410)
task.wait(.4)
check("Rack","FAR")
check("A","FAR")
check("Invalid","UNKNOWN")
shelf()
check("L","PICKED")
rack()
check("Rack","LOADED")
support("L","Rack")
shelf()
check("L","ABSENT")
check("A","PICKED")
check("B","BUSY")
rack()
check("Rack","FULL")
shelf()
check("A","RETURNED")
rack()
check("Rack","PICKED")
shelf()
check("L","RETURNED")
rack()
check("Rack","EMPTY")
for _,id in {"A","B"} do
 shelf()
 check(id,"PICKED")
 rack()
 check("Rack","LOADED")
 check("Rack","BUSY")
end
shelf()
check("L","PICKED")
rack()
check("Rack","FULL")
shelf()
check("L","RETURNED")
task.wait(.4)
walk(127,410)
for _,id in {"A","B","L"} do
 local root=workspace.IN01Test[id.."Goods"][id]
 assert(root:GetAttribute("Location")==(if id=="L" then "Shelf" else "Rack"),id)
 support(id,if id=="L" then "Shelf2" else "Rack")
end
assert(#r==22)
local hulls=workspace.IN01Collision:GetChildren()
assert(#hulls==14)
for _,o in hulls do
 assert(o.CanCollide and o.Anchored and o.Transparency==1,o.Name)
end
return {actions=r,gapsMm=gaps,hulls=#hulls}

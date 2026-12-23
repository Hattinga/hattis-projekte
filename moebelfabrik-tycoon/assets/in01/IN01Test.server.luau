-- Isolated IN-01 fit test. Never touches profiles or the live inventory.
local RunService=game:GetService("RunService")
if not RunService:IsStudio() or game.PlaceId~=79033653140107 then return end
local Players=game:GetService("Players")
local bay=workspace:WaitForChild("WerkstueckIN01")
local base=bay:GetAttribute("IN01Origin")
local function at(x,y,z) return CFrame.new(base+Vector3.new(x,z,-y)/.28) end
local fixtures=Instance.new("Folder")
fixtures.Name="IN01Test"
fixtures.Parent=workspace
local held={}
local boxes={}
local loaded={}
local function anchor(name,cf)
 local part=Instance.new("Part")
 part.Name=name
 part.Anchored=true
 part.CanCollide=false
 part.CanQuery=false
 part.CanTouch=false
 part.Transparency=1
 part.Size=Vector3.one*.05
 part.CFrame=cf
 part.Parent=fixtures
 return part
end
local function package(id,kind,x,z,clone)
 local home=at(x,2,z+.084)
 local root=anchor(id,home)
 local container=Instance.new("Model")
 container.Name=id.."Goods"
 container.Parent=fixtures
 root.Parent=container
 container.PrimaryPart=root
 local reference=bay:FindFirstChild(kind.."_Oak",true)
 local parts={}
 for _,suffix in {"Oak","OakDark","Steel"} do
  local p=assert(bay:FindFirstChild(kind.."_"..suffix,true))
  if clone then p=p:Clone() end
  table.insert(parts,{p,p.Position-reference.Position})
 end
 for _,pair in parts do
  local p=pair[1]
  p.Position=home.Position+pair[2]
  p.Parent=container
  p.Massless=true
  p.Anchored=false
  local w=Instance.new("WeldConstraint")
  w.Part0=root
  w.Part1=p
  w.Parent=root
 end
 boxes[id]={root=root,model=container,kind=kind,home=home,state="Shelf",id=id}
end
package("B","Small",-3.37,.72,true)
package("A","Small",-2.63,.72,false)
package("L","Large",-2.63,1.25,false)
local function set(box,state,cf)
 if box.weld then box.weld:Destroy();box.weld=nil end
 if box.ik then for _,ik in box.ik do ik:Destroy() end;box.ik=nil end
 box.root.Anchored=true
 box.model:PivotTo(cf)
 box.state=state
 box.root:SetAttribute("Location",state)
end
local function grab(box,player,root,hum)
 set(box,"Hand",root.CFrame*CFrame.new(0,-.10,-1.47))
 held[player]=box
 local w=Instance.new("WeldConstraint")
 w.Part0=root
 w.Part1=box.root
 w.Parent=box.root
 box.weld=w
 box.root.Massless=true
 box.root.Anchored=false
 box.ik={}
 for _,side in {"Left","Right"} do
  local hand=hum.Parent:FindFirstChild(side.."Hand")
  local arm=hum.Parent:FindFirstChild(side.."UpperArm")
  if not (hand and arm) then continue end
  local target=Instance.new("Attachment")
  target.Name="Grip"..side
  target.Position=Vector3.new((side=="Left" and -1 or 1)*((box.kind=="Small" and .14 or .29)/.28+hand.Size.X*.51),.105,.18)
  target.Parent=box.root
  local ik=Instance.new("IKControl")
  ik.Name="IN01"..side
  ik.Type=Enum.IKControlType.Position
  ik.ChainRoot=arm
  ik.EndEffector=hand
  ik.Target=target
  ik.SmoothTime=.05
  ik.Parent=hum
  table.insert(box.ik,ik)
  table.insert(box.ik,target)
 end
end
local rack=at(-3,.185,.920)
local function transfer(player,id)
 local char=player.Character
 local root=char and char:FindFirstChild("HumanoidRootPart")
 local hum=char and char:FindFirstChildOfClass("Humanoid")
 if not root or not hum or hum.Health<=0 then return "NO_AVATAR" end
 local box=held[player]
 if id=="Rack" then
  if (root.Position-rack.Position).Magnitude>5.5 then return "FAR" end
  if not box then
   if #loaded==0 then return "EMPTY" end
   grab(table.remove(loaded),player,root,hum)
   return "PICKED"
  end
  if #loaded>=2 or (#loaded>0 and (loaded[1].kind=="Large" or box.kind=="Large")) then return "FULL" end
  local dx=box.kind=="Large" and 0 or (#loaded==0 and -.15 or .15)
  set(box,"Rack",rack*CFrame.new(dx/.28,0,0))
  table.insert(loaded,box)
  held[player]=nil
  return "LOADED"
 end
 local item=boxes[id]
 if not item then return "UNKNOWN" end
 if (root.Position-item.home.Position).Magnitude>5.5 then return "FAR" end
 if box then
  set(box,"Shelf",box.home)
  held[player]=nil
  return "RETURNED"
 end
 if item.state~="Shelf" then return "ABSENT" end
 grab(item,player,root,hum)
 return "PICKED"
end
local nextUse={}
local function act(player,id)
 local now=os.clock()
 if now<(nextUse[player] or 0) then return "BUSY" end
 local result=transfer(player,id)
 if result=="PICKED" or result=="LOADED" or result=="RETURNED" then nextUse[player]=now+.3 end
 return result
end
local function bind(id,cf,key,label)
 local pad=anchor("Pad"..id,cf)
 local prompt=Instance.new("ProximityPrompt")
 prompt.KeyboardKeyCode=key
 prompt.ObjectText=label
 prompt.ActionText="Nehmen / Ablegen"
 prompt.Style=Enum.ProximityPromptStyle.Custom
 prompt:SetAttribute("FitId",id)
 prompt.RequiresLineOfSight=false
 prompt.MaxActivationDistance=4.8
 prompt.Parent=pad
 prompt.Triggered:Connect(function(player)
  player:SetAttribute("IN01Result",nil)
  player:SetAttribute("IN01Result",act(player,id))
 end)
end
bind("A",boxes.A.home,Enum.KeyCode.F,"S 1")
bind("B",boxes.B.home,Enum.KeyCode.G,"S 2")
bind("L",boxes.L.home,Enum.KeyCode.R,"L")
bind("Rack",rack,Enum.KeyCode.T,"Quad")
local function release(player)
 nextUse[player]=nil
 local item=held[player]
 if item then set(item,"Shelf",item.home);held[player]=nil end
end
local function watch(player)
 player.CharacterRemoving:Connect(function() release(player) end)
end
Players.PlayerRemoving:Connect(release)
Players.PlayerAdded:Connect(watch)
for _,player in Players:GetPlayers() do watch(player) end
local probe=Instance.new("BindableFunction")
probe.Name="Fit"
probe.OnInvoke=act
probe.Parent=script


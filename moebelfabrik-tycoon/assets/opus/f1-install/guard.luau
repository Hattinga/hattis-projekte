-- Edit, run once: the guards of the ATV (WMRigs) meet obstacles but never the ground. Also lifts the flat pallet hulls of the
-- building sites, a wheel climbed on them. Safe to run again.
local PS=game:GetService('PhysicsService')
for _,n in {'WMGuard','WMFloor'} do if not PS:IsCollisionGroupRegistered(n) then PS:RegisterCollisionGroup(n) end end
PS:CollisionGroupSetCollidable('WMGuard','WMFloor',false)
local world=workspace.WerkstueckWM02
local floor,pallets,other=0,0,0
for _,o in world.WMGround:GetDescendants() do
 if o:IsA('BasePart') then
  if o.CollisionGroup~='Default' and o.CollisionGroup~='WMFloor' then other+=1 else o.CollisionGroup='WMFloor' floor+=1 end
 end
end
for _,plot in world:GetChildren() do
 local site=plot:FindFirstChild('OPSite')
 for _,o in if site then site:GetChildren() else {} do
  if o.Name=='Pallet' and o:IsA('Part') and o.CanCollide and o.Size.Y<.7 then
   local grow=1-o.Size.Y
   o.Size+=Vector3.new(0,grow,0) o.CFrame*=CFrame.new(0,grow/2,0) pallets+=1
  end
 end
end
local g={} for _,x in PS:GetRegisteredCollisionGroups() do table.insert(g,x.name) end
return ('floor %d other %d pallets %d groups %s'):format(floor,other,pallets,table.concat(g,','))

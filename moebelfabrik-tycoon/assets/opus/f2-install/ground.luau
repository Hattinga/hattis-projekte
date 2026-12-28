-- F2, Edit only: rough materials for every visible ground surface. Safe to run again.
-- A mesh carries its kind and original colour in its name. Colour = original x gain of the material, so repeated runs do not add up.
assert(game.PlaceId==79033653140107 and not game:GetService("RunService"):IsRunning())
local M=Enum.Material
local world,bank=workspace.WerkstueckWM02,game.ServerStorage
-- The materials darken or tint the part colour. The gains bring the picture back to the colours from ART.
local GAIN={
 [M.Asphalt]={0.658,0.754,0.829},[M.Concrete]={1.172,1.16,1.169},[M.Grass]={1.219,1.283,1.116},[M.Sand]={1.154,1.167,1.191},[M.Pebble]={1.197,1.187,1.123},
}
-- {root, name pattern, material}
local RULES={
 -- streets and town (F2-2)
 {world,"^Ground_%d%d_%d%d_Asphalt_",M.Asphalt},{world,"^F1H_Road%u_",M.Asphalt},{world,"^F1H_Site%u_505961$",M.Asphalt},
 {world,"^Ground_%d%d_%d%d_Walk_",M.Concrete},{world,"^Ground_%d%d_%d%d_Curb_",M.Concrete},
 {world,"^Ground_%d%d_%d%d_Paving_",M.Concrete},{world,"^Ground_%d%d_%d%d_Yard_",M.Concrete},
 {world,"^F1H_Site%u_ADAFA9$",M.Concrete},{world,"^F1H_Site%u_E2DDC9$",M.Concrete},{world,"^F1H_Site%u_BBB8AE$",M.Concrete},
 {world.OPTown,"^Houses%u_%d%d_%d%d_B9B4A6$",M.Concrete},{world.OPTown,"^Factory%d%d_.*B9B4A6$",M.Concrete},{world.OPTown,"^Church%d%d_.*B9B4A6$",M.Concrete},
 {world,"^Life_.*B9B4A6$",M.Concrete},
 -- plots (F2-3)
 {world,"^LifeGround_AD9A79$",M.Sand},{world,"^LifeGround_BBA887$",M.Sand},{world,"^LifeGround_C8BA9A$",M.Sand},{world,"^LifeTrack_",M.Sand},
 {world,"^Ground_C6C9C3$",M.Concrete},{world,"^Site_A9A392$",M.Concrete},{world,"^Site_B7BBB6$",M.Concrete},
 {bank.OP_Plot,"^%u?%d?Base_7E888C$",M.Concrete},{bank.OP_Plot,"^%u?%d?Base_B9C0C2$",M.Concrete},
 {bank.OP_Plot,"^Yard_93989A$",M.Concrete},{bank.OP_Plot,"^Yard_CBCCC5$",M.Concrete},
 {bank.OP_Plot,"^KPath_7E888C$",M.Concrete},{bank.OP_Plot,"^KPath_CDBF9F$",M.Concrete},
 {bank.OP_Plot,"^VBase_84AB52$",M.Grass},{bank.OP_Plot,"^VCar_CBCCC5$",M.Concrete},{bank.OP_Plot,"^VCar_7E888C$",M.Concrete},
 {bank.OP_Plot,"^VGarden_CBCCC5$",M.Concrete},
 -- meadows, hills, banks (F2-4)
 {world,"^Ground_%d%d_%d%d_Meadow_",M.Grass},{world,"^F1H_Edge_",M.Grass},{world,"^F1H_Land_",M.Grass},
 {world,"^Grass_5F8A3C$",M.Grass},{world,"^LifeGround_8BAC56$",M.Grass},{world,"^LifeRim$",M.Grass},{world,"^Site_5F8A3C$",M.Grass},
 {world.OPTown,"^Houses%u_%d%d_%d%d_84AB52$",M.Grass},
 {world,"^Ground_%d%d_%d%d_Shingle_",M.Pebble},
}
local hits,parts,solid={},0,{}
for _,r in RULES do
 local n=0
 for _,o in r[1]:GetDescendants() do
  if o:IsA("BasePart") and o.Name:find(r[2]) then
   local hex=o.Name:match("_(%x%x%x%x%x%x)$") or o:GetAttribute("F2Color") or o.Color:ToHex()
   if not o.Name:match("_(%x%x%x%x%x%x)$") then o:SetAttribute("F2Color",hex) end
   local c,g=Color3.fromHex(hex),GAIN[r[3]]
   o.Material=r[3]
   o.Color=Color3.new(math.min(1,c.R*g[1]),math.min(1,c.G*g[2]),math.min(1,c.B*g[3]))
   if o.CanCollide then table.insert(solid,o.Name) end
   n+=1
  end
 end
 parts+=n table.insert(hits,n.." "..r[2])
 task.wait()
end
-- Lawns at the store and the dealer share one mesh with bushes and tree crowns, so the mesh stays smooth.
-- Thin slabs cover the six flat octagons per yard. {x0,x1,z0,z1,corner}, measured from the mesh in studs.
local LAWNS={
 Market={y=-4.71,{3244.7,3562.4,362.9,373.5,1.7},{3507.9,3549.2,336.5,357.8,3.4},{3545.8,3562.4,230.1,306.4,2.8},{3549.4,3562.4,46.5,158.1,1.7},{3500.8,3562.4,19.4,42.1,3.4},{3244.7,3492.1,19.4,24.6,1.4}},
 Dealer={y=16.39,{5866.5,5877.1,-716,-398.3,1.7},{5840.1,5861.4,-452.8,-411.5,3.4},{5733.6,5809.9,-414.9,-398.3,2.8},{5550.1,5661.7,-411.4,-398.3,1.7},{5522.9,5545.6,-459.9,-398.3,3.4},{5522.9,5528.1,-716,-468.6,1.4}},
}
local T,g=.05,GAIN[M.Grass]
local base=Color3.fromHex("4F8246")
local green=Color3.new(math.min(1,base.R*g[1]),math.min(1,base.G*g[2]),math.min(1,base.B*g[3]))
local slabs=0
for name,list in LAWNS do
 local old=world[name]:FindFirstChild("F2Lawn") if old then old:Destroy() end
 local folder=Instance.new("Folder") folder.Name="F2Lawn"
 local function put(class,size,cf)
  local p=Instance.new(class) p.Name="F2Lawn" p.Anchored=true p.CanCollide=false p.CanQuery=false p.CanTouch=false p.CastShadow=false
  p.Material=M.Grass p.Color=green p.Size=size p.CFrame=cf p.Parent=folder slabs+=1
 end
 local y=list.y+T/2
 for _,l in ipairs(list) do
  local x0,x1,z0,z1,c=table.unpack(l)
  local xm,zm=(x0+x1)/2,(z0+z1)/2
  put("Part",Vector3.new(x1-x0,T,z1-z0-2*c),CFrame.new(xm,y,zm))
  for _,sz in {-1,1} do
   local ze=if sz<0 then z0+c/2 else z1-c/2
   put("Part",Vector3.new(x1-x0-2*c,T,c),CFrame.new(xm,y,ze))
   for _,sx in {-1,1} do
    local a,b=Vector3.new(sx,0,0),Vector3.new(0,0,sz)
    put("WedgePart",Vector3.new(T,c,c),CFrame.fromMatrix(Vector3.new(if sx<0 then x0+c/2 else x1-c/2,y,ze),a:Cross(-b),a,-b))
   end
  end
 end
 folder.Parent=world[name]
end
return "slabs "..slabs.." parts "..parts.."\ncollidable "..#solid.." "..table.concat(solid," ",1,math.min(#solid,20)).."\n"..table.concat(hits,"\n")

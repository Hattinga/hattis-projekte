assert(game.PlaceId==79033653140107 and not game:GetService("RunService"):IsRunning())
local market=workspace.WerkstueckWM02.Market
local cf=market:GetPivot()
local moved=0
for _,o in market.TimberStore:GetChildren() do
 if o:IsA("BasePart") and (o.Name=="Roof_F8F3DE" or o.Name=="StoreHull") and math.abs(o.Size.Z*.28-35)<.001 then
  -- Start behind the front emblem while retaining the rear overhang.
  o.Size-=Vector3.new(0,0,.8/.28)
  o.CFrame+=cf:VectorToWorldSpace(Vector3.new(0,0,-.4/.28))
  moved+=1
 end
end
return moved

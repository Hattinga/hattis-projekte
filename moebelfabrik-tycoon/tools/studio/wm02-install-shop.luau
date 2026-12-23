-- Inject rows from assets/wm02/shop/collisions.json. Edit once after calibration.
assert(game.PlaceId==79033653140107 and not game:GetService("RunService"):IsRunning())
local w=workspace.WerkstueckWM02
local shop=w.Market
local cf=shop:GetPivot()
local bank=game.ServerStorage
local src=bank.WM02_Shop
assert(not bank:FindFirstChild("WM02ShopBackup"))
local backup=Instance.new("Folder")
backup.Name="WM02ShopBackup" backup.Parent=bank
for _,o in shop:GetDescendants() do
 if o:IsA("MeshPart") and o.Name:find("Market_MarketShop_") then o.Parent=backup end
end
for _,o in w.WMSolids:GetChildren() do
 if o.Name=="Shop" and (o.Position-cf.Position).Magnitude<200 then o.Parent=backup end
end
assert(#backup:GetChildren()==8)
local store=Instance.new("Model")
store.Name="TimberStore"
for _,o in src:GetDescendants() do
 if not o:IsA("MeshPart") then continue end
 local m=o:Clone() m.CFrame=cf*o.CFrame
 if o.Name=="Glass_56849A" then m.Transparency=.68 m.CastShadow=false end
 if o.Name=="Lights_FFF6CC" then m.Material=Enum.Material.Neon end
 m.Parent=store
end
for _,r in rows do
 local x,y,width,depth,h,bottom=table.unpack(r)
 local p=Instance.new("Part")
 p.Name="StoreHull" p.Anchored=true p.CanTouch=false p.Transparency=1 p.CastShadow=false
 p.CFrame=cf*CFrame.new(x/.28,(h/2+bottom)/.28,-y/.28)
 p.Size=Vector3.new(width,h,depth)/.28 p.Parent=store
end
for _,y in {9,17,25,32} do
 local a=Instance.new("Part") a.Anchored=true a.CanCollide=false a.CanQuery=false a.CanTouch=false a.Transparency=1
 a.CFrame=cf*CFrame.new(25/.28,5.3/.28,-y/.28) a.Parent=store
 local l=Instance.new("PointLight") l.Range=46 l.Brightness=1.3 l.Color=Color3.fromRGB(255,244,218) l.Parent=a
end
store.Parent=shop
game:GetService("ChangeHistoryService"):SetWaypoint("WM-02D shop")
return #store:GetChildren()

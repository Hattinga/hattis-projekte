assert(game.PlaceId==79033653140107 and not game:GetService("RunService"):IsRunning())
local w=workspace.WerkstueckWM02
local bank=game.ServerStorage
local shop=w.Market.TimberStore
local backup=Instance.new("Folder")
assert(not bank:FindFirstChild("WM02FinishBackup"))
local swaps={}
for _,o in bank.WM02_Finish:GetDescendants() do
 if o:IsA("MeshPart") and o.Name:match("^Shop") then
  local m=o:Clone()
  m.Name=o.Name:sub(5)
  local old=assert(shop:FindFirstChild(m.Name))
  m.CFrame=w.Market:GetPivot()*o.CFrame
  m.Transparency=old.Transparency m.CastShadow=old.CastShadow
  table.insert(swaps,{m,old})
 end
end
assert(#swaps==6)
backup.Name="WM02FinishBackup" backup.Parent=bank
for _,pair in swaps do pair[2].Parent=backup pair[1].Parent=shop end
for _,o in shop:GetChildren() do
 if o.Name=="Lights_FFF6CC" then o.Color=Color3.fromRGB(193,184,158) end
end
return #swaps

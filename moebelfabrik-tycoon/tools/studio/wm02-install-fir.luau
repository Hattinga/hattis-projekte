assert(game.PlaceId==79033653140107 and not game:GetService("RunService"):IsRunning())
local w=workspace.WerkstueckWM02
local bank=game.ServerStorage
assert(not bank:FindFirstChild("WM02FirBackup"))
local swaps={}
for _,o in bank.WM02_Fir:GetDescendants() do
 if not o:IsA("MeshPart") then continue end
 local name="Flora_05_06_"..o.Name
 local model=w.NE[name]
 local old=model[name]
 assert((old.Position-o.Position).Magnitude<7)
 local m=o:Clone()
 m.Name=name m.Color=old.Color m.Material=old.Material
 table.insert(swaps,{m,old,model})
end
assert(#swaps==4)
local backup=Instance.new("Folder")
backup.Name="WM02FirBackup" backup.Parent=bank
for _,row in swaps do row[2].Parent=backup row[1].Parent=row[3] end
for _,o in w.WMSolids:GetChildren() do
 if o.Name=="Trunk" and math.abs(o.Position.X-4600-9.40259/.28)<.1 and math.abs(o.Position.Z+363.60316/.28)<.1 then
  o.CFrame+=Vector3.new(0,0,1.5/.28)
 end
end
return #swaps

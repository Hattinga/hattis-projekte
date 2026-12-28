-- Server des Spieltests: legt Figuren und Moebel als Kopiervorlagen in ReplicatedStorage.TTFundus. Nur im Spieltest, nichts davon wird gespeichert.
local alt=game.ReplicatedStorage:FindFirstChild("TTFundus") if alt then alt:Destroy() end
local lib=Instance.new("Folder") lib.Name="TTFundus"
local looks={{"F2C9A5","E2574C","3B4A5A"},{"8D5A3B","4CAF7A","2E3640"},{"D7A47C","F0B93A","4A5D78"},{"C68B62","8A63C9","32404E"},{"F0D0B4","3FA3C8","5B4636"},{"6F4630","EDE6D6","2B3A55"},{"F0D0B4","B07AA8","5C4A6B"}}
local function putz(m,name)
 for _,o in m:GetDescendants() do
  if o:IsA("LuaSourceContainer") or o:IsA("BodyMover") then o:Destroy()
  elseif o:IsA("AnimationConstraint") or o:IsA("BallSocketConstraint") or o:IsA("Motor6D") then o:Destroy()
  elseif o:IsA("Humanoid") then o.DisplayDistanceType=Enum.HumanoidDisplayDistanceType.None o.HealthDisplayType=Enum.HumanoidHealthDisplayType.AlwaysOff o.EvaluateStateMachine=false o.RequiresNeck=false o.BreakJointsOnDeath=false end
 end
 for _,o in m:GetDescendants() do if o:IsA("BasePart") then o.Anchored=o.Parent==m o.CanCollide=false o.CanQuery=false o.CanTouch=false end end
 m.Name=name m.Parent=lib
end
for n,l in looks do
 local d=Instance.new("HumanoidDescription")
 local haut,hemd,hose=Color3.fromHex(l[1]),Color3.fromHex(l[2]),Color3.fromHex(l[3])
 d.HeadColor=haut d.LeftArmColor=haut d.RightArmColor=haut d.TorsoColor=hemd d.LeftLegColor=hose d.RightLegColor=hose
 putz(game.Players:CreateHumanoidModelFromDescription(d,Enum.HumanoidRigType.R15),"P"..n)
end
local p=game.Players:GetPlayers()[1]
p.Character.Archivable=true
local held=p.Character:Clone()
for _,o in held:GetChildren() do
 if o:IsA("BodyColors") or o:IsA("Clothing") or o:IsA("ShirtGraphic") then o:Destroy()
 elseif o:IsA("BasePart") and (o.Name:find("Torso") or o.Name:find("Arm") or o.Name:find("Leg") or o.Name:find("Foot")) then o.Color=if o.Name:find("LowerArm") then o.Color elseif o.Name:find("Arm") then Color3.fromHex("26221E") else Color3.fromHex("3855FA") end
end
putz(held,"Held")
local cargo=game.ServerStorage.WM02Templates.Cargo
local out={}
for _,kind in {"Chair","Stool","Table","Bed","Sofa","SofaLux"} do
 local m=Instance.new("Model") m.Name=kind
 local o=cargo:GetAttribute(kind)
 for _,src in cargo:GetChildren() do if src.Name:match("^"..kind.."_") then local q=src:Clone() q.Anchored=true q.CanCollide=false q.CanQuery=false q.CanTouch=false q.CFrame=CFrame.new(src.Position-o)*src.CFrame.Rotation q.Parent=m end end
 local cf,s=m:GetBoundingBox() table.insert(out,kind.." "..tostring(s).." mitte "..tostring(cf.Position)) m.WorldPivot=CFrame.new(cf.X,cf.Y-s.Y/2,cf.Z) m.Parent=lib
end
lib.Parent=game.ReplicatedStorage
for _,m in {lib.P1,lib.Held} do local t={} for _,o in m:GetChildren() do table.insert(t,o.Name..":"..o.ClassName) end table.insert(out,table.concat(t," ")) end
return table.concat(out,"\n")

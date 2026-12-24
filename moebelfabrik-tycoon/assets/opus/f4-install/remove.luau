-- Undo of fixes.luau.
local world=workspace.WerkstueckWM02
for _,o in world:GetDescendants() do if o:GetAttribute("F4") then o:Destroy() end end
for _,o in world.WMGround:GetDescendants() do if o:GetAttribute("F4Off") then o.CanCollide=true o.CanQuery=true o:SetAttribute("F4Off",nil) end end
local ramp=world.F1Life.Hulls.SlideRamp ramp.CanCollide=true ramp.CanQuery=true
for _,k in {"Market","Dealer"} do for _,o in world[k]:GetDescendants() do if o:IsA("MeshPart") then if o.Name:find("House_") then o.DoubleSided=false elseif o.Name:find("Inside_") then o.CastShadow=true end end end end
for _,k in {"West","Heide","Hang","Au","Muehle","Sued"} do for _,o in world[k].OPBase:GetChildren() do if o.Name=="LifeRim" then o.Transparency=0 end end end
return "F4 removed"

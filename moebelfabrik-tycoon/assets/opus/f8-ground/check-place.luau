-- Edit: feels every yard and driveway with rays: holes, steps, wrong height, things in the way
local world=workspace.WerkstueckWM02 local M,out=.28,{}
local len={West=88,Heide=83,Hang=102,Au=93,Muehle=86,Sued=65}
local floor=RaycastParams.new() floor.FilterType=Enum.RaycastFilterType.Include floor.FilterDescendantsInstances={world.WMGround}
local any=OverlapParams.new() any.FilterType=Enum.RaycastFilterType.Exclude any.FilterDescendantsInstances={world.WMGround}
for name,far in len do local P=world[name]:GetPivot()
 local function h(x,y) local r=workspace:Raycast(P*Vector3.new(x/M,30,-y/M),Vector3.new(0,-100,0),floor) return r and P:PointToObjectSpace(r.Position).Y*M end
 local hole,worst,step,at=0,0,0,""
 for x=-49.5,49.5,1.5 do for y=-54.5,56.5,1.5 do local v=h(x,y) if not v then hole+=1 elseif math.abs(v)>worst then worst=math.abs(v) at=x.."/"..y end end end
 for x=20,28,1 do local last for y=-50,-far+3,-.25 do local v=h(x,y) if not v then hole+=1 elseif last and math.abs(v-last)>step then step=math.abs(v-last) end last=v or last end end
 local things={} for y=-56,-far+3,-2 do local g=h(24,y) or 0 for _,p in workspace:GetPartBoundsInBox(P*CFrame.new(24/M,(g+1.8)/M,-y/M),Vector3.new(8,3,2)/M,any) do if p.CanCollide then things[p:GetFullName():gsub("Workspace.WerkstueckWM02.","")]=true end end end
 local bad={} for _,p in workspace:GetPartBoundsInBox(P*CFrame.new(0,2.1/M,-1/M),Vector3.new(99,3,110)/M,any) do if p.CanCollide and not p:IsDescendantOf(world[name]) then bad[p:GetFullName():gsub("Workspace.WerkstueckWM02.","")]=true end end
 local function l(t) local r={} for k in t do table.insert(r,k) end return #r.." "..table.concat(r,","):sub(1,200) end
 table.insert(out,("%s holes %d, yard worst %.3f at %s, driveway step %.3f per 25 cm, driveway %s, yard foreign %s"):format(name,hole,worst,at,step,l(things),l(bad))) end
return table.concat(out,"\n")

-- F4: repairs after the map sweep of 24.12.2026. Run in Edit mode, safe to repeat. remove.luau undoes it.
local world=workspace.WerkstueckWM02 local M=.28 local SHOW=false
for _,o in world:GetDescendants() do if o:GetAttribute("F4") then o:Destroy() end end
local count={}
local function part(class,parent,name,size,cf)
 local p=Instance.new(class) p.Name=name p.Anchored=true p.Size=size p.CFrame=cf p.Transparency=if SHOW then .4 else 1 p.CanTouch=false p.CastShadow=false
 if SHOW then p.Color=Color3.new(1,.4,0) end
 p.TopSurface=Enum.SurfaceType.Smooth p.BottomSurface=Enum.SurfaceType.Smooth p:SetAttribute("F4",true) p.Parent=parent count[name]=(count[name] or 0)+1 return p
end

-- 1. Floor between the old ground and the south fence. Heights of the visible meadow from f1-horizon/Horizon.blend,
-- every 12 m from x -396, at 274, 278, 282 and 287 m south. The first row takes the height of the old ground.
local H={{-31.03,-31.23,-31.2,-30.95},{-31.08,-31.27,-31.26,-31.01},{-31.03,-31.18,-31.12,-30.8},{-31.0,-31.12,-31.0,-30.54},{-30.98,-31.09,-30.88,-30.27},{-30.99,-31.1,-30.83,-30.02},{-31.03,-31.16,-30.76,-29.72},{-31.09,-31.28,-30.82,-29.44},{-31.25,-31.5,-30.9,-29.23},{-31.44,-31.76,-31.14,-29.18},{-31.69,-32.08,-31.36,-29.19},{-31.9,-32.34,-31.59,-29.17},{-31.98,-32.44,-31.56,-28.88},{-31.91,-32.36,-31.41,-28.49},{-31.77,-32.19,-31.14,-28.04},{-31.64,-32.02,-30.94,-27.74},{-31.53,-31.89,-30.85,-27.72},{-31.47,-31.82,-30.82,-27.91},{-31.45,-31.79,-30.99,-28.4},{-31.45,-31.79,-31.11,-28.99},{-31.45,-31.79,-31.37,-29.72},{-31.42,-31.74,-31.44,-30.28},{-31.31,-31.6,-31.44,-30.58},{-31.19,-31.43,-31.26,-30.56},{-31.06,-31.24,-31.07,-30.4},{-30.99,-31.11,-30.91,-30.25},{-30.95,-31.04,-30.82,-30.18},{-30.93,-31.0,-30.78,-30.13},{-30.94,-31.01,-30.76,-30.06},{-30.98,-31.07,-30.79,-29.97},{-31.05,-31.2,-30.86,-29.92},{-31.15,-31.36,-31.05,-30.0},{-31.33,-31.61,-31.29,-30.19},{-31.49,-31.84,-31.53,-30.33},{-31.62,-32.0,-31.56,-30.13},{-31.65,-32.04,-31.51,-29.67},{-31.62,-32.01,-31.22,-28.95},{-31.59,-31.97,-31.05,-28.3},{-31.58,-31.95,-30.86,-27.78},{-31.6,-31.98,-30.84,-27.53},{-31.66,-32.06,-30.93,-27.59},{-31.74,-32.16,-31.09,-27.9},{-31.82,-32.25,-31.37,-28.49},{-31.82,-32.26,-31.5,-29.08},{-31.69,-32.08,-31.56,-29.56},{-31.49,-31.82,-31.35,-29.74},{-31.27,-31.53,-31.15,-29.76},{-31.11,-31.31,-30.93,-29.76},{-31.01,-31.14,-30.85,-29.87},{-30.97,-31.06,-30.79,-30.0},{-30.95,-31.03,-30.81,-30.13},{-30.96,-31.04,-30.84,-30.24},{-30.99,-31.1,-30.94,-30.39},{-31.04,-31.19,-31.07,-30.59},{-31.12,-31.33,-31.25,-30.83},{-31.2,-31.44,-31.39,-30.94},{-31.25,-31.53,-31.35,-30.71},{-31.27,-31.55,-31.27,-30.22},{-31.27,-31.55,-31.0,-29.47},{-31.28,-31.57,-30.86,-28.76},{-31.33,-31.62,-30.64,-28.03},{-31.4,-31.72,-30.63,-27.49},{-31.54,-31.9,-30.63,-27.15},{-31.71,-32.11,-30.83,-27.15},{-31.91,-32.35,-31.14,-27.52},{-32.06,-32.53,-31.43,-28.09},{-31.64,-32.12,-29.79,-28.38}}
local cell=Instance.new("Folder") cell.Name="CellF4South" cell:SetAttribute("F4",true) cell.Parent=world.WMGround
local function wedge(a,b,c)
 local ab,ac,bc=b-a,c-a,c-b local abd,acd,bcd=ab:Dot(ab),ac:Dot(ac),bc:Dot(bc)
 if abd>acd and abd>bcd then c,a=a,c elseif acd>bcd and acd>abd then a,b=b,a end
 ab,ac,bc=b-a,c-a,c-b
 local right=ac:Cross(ab).Unit local up=bc:Cross(right).Unit local back=bc.Unit local height=math.abs(ab:Dot(up))
 local down=if right.Y>0 then -right else right
 for i,cf in {CFrame.fromMatrix((a+b)/2,right,up,back),CFrame.fromMatrix((a+c)/2,-right,up,-back)} do
  local p=part("WedgePart",cell,"Surface",Vector3.new(.42,height,math.abs(if i==1 then ab:Dot(back) else ac:Dot(back))),cf+down*.21) p.CollisionGroup="WMFloor"
 end
end
-- Two slivers of the old ground stand upright here: a hidden wall 671 studs long and a ridge of 1156.
for _,o in world.WMGround:GetDescendants() do
 if o:IsA("BasePart") and not o:GetAttribute("F4") and o.Size.Z>600 and math.abs(o.CFrame.RightVector.Y)<.4 and math.abs(o.Position.Z-974)<4 then o.CanCollide=false o.CanQuery=false o:SetAttribute("F4Off",true) count.Off=(count.Off or 0)+1 end
end
local q=RaycastParams.new() q.RespectCanCollide=true q.FilterType=Enum.RaycastFilterType.Include q.FilterDescendantsInstances={world.WMGround}
local rows={}
for i,h in H do
 local x=4600+(-396+12*(i-1))/M
 local hit=workspace:Raycast(Vector3.new(math.clamp(x,3209,5991),200,970),Vector3.new(0,-400,0),q)
 rows[i]={Vector3.new(x,if hit then hit.Position.Y else h[1],970)}
 for j,z in {274,278,282,287} do rows[i][j+1]=Vector3.new(x,h[j],z/M) end
end
for i=1,#rows-1 do for j=1,4 do local a,b,c,e=rows[i][j],rows[i+1][j],rows[i][j+1],rows[i+1][j+1] wedge(a,b,c) wedge(b,e,c) end end

-- 2. The free side wall of both shops is a plate with one side only (trade/site_plan.py), show it from inside too.
for _,k in {"Market","Dealer"} do for _,o in world[k]:GetDescendants() do if o:IsA("MeshPart") and o.Name:find("House_") then o.DoubleSided=o.Name:find("C6CDC9")~=nil end end end

-- 3. Modern houses: the upper floor has no underside (houses/homes.py).
local town=world.OPTown.Hulls
for _,o in town:GetChildren() do
 if o.Name:find("_modern$") and math.abs(o.Size.X-8/M)<.2 and math.abs(o.Size.Z-9.6/M)<.2 then
  local p=part("Part",world.OPTown,"FloorPlate",Vector3.new(o.Size.X-.1,.1,o.Size.Z-.1),o.CFrame*CFrame.new(0,-o.Size.Y/2+.22/M+.08,0))
  p.CanCollide=false p.CanQuery=false p.Transparency=0 p.Color=Color3.fromHex("DAD6C8") p.Material=Enum.Material.SmoothPlastic
 end
end

-- 4. Solid boxes for things that look solid. Metres of the building, y to the back as in Blender.
local function box(hull,cx,cy,x,y,z,w,d,h,yaw,name)
 local ground=hull.CFrame*CFrame.new(0,-hull.Size.Y/2,0)
 part("Part",town,name,Vector3.new(w,h,d)/M,ground*CFrame.new((x-cx)/M,(z+h/2)/M,-(y-cy)/M)*CFrame.Angles(0,math.rad(yaw or 0),0))
end
for _,o in town:GetChildren() do
 local n=tonumber(o.Name:match("^House(%d+)_garage"))
 if n and math.abs(o.Size.X-15/M)<.2 then local s=if n%3==1 then -1 else 1 box(o,0,2.6,s*6.6,-5.6,.06,4,1.6,1.42,s*72,"GarageCar") end
end
for _,o in town:GetChildren() do
 if o.Name:find("^Factory") and math.abs(o.Size.X-36.2/M)<.2 and math.abs(o.Size.Z-26.2/M)<.2 then
  for j=0,2 do box(o,0,0,-14+8.5*j,-13.75,0,5.2,1.5,.98,0,"Dock") end
  for _,c in {{-24.5,-3,3},{-26.3,-3,2},{-24.5,-5,1}} do box(o,-3,4,c[1],c[2],0,1.3,1.1,1.02*c[3],0,"Crates") end
  box(o,-3,4,-25,3.7,.1,1.6,4.8,1.27,0,"Bins")
  box(o,-3,4,19,-15.3,0,5,2.6,.27,0,"Step")
  for s=-1,1,2 do box(o,-3,4,19+s*4.6,-15,0,3,1.1,.95,0,"Planter") end
 end
end

-- 5. Slide on the playground: the body follows the visible bed, a hidden ladder leads up.
local life=world.F1Life.Hulls local old=life.SlideRamp
local base=old.CFrame*CFrame.new(0,-old.Size.Y/2,0)
local function bed(y1,z1,y2,z2)
 local a,b=(base*CFrame.new(0,z1/M,-(y1+2.1)/M)).Position,(base*CFrame.new(0,z2/M,-(y2+2.1)/M)).Position
 local cf=CFrame.lookAt((a+b)/2,b)
 local p=part("Part",life,"SlideBed",Vector3.new(.7/M,.3,(b-a).Magnitude),cf*CFrame.new(0,-.15,0)) p.CustomPhysicalProperties=PhysicalProperties.new(1,0,0,100,1)
end
bed(-.7,1.36,-3,.2) bed(-3,.2,-3.5,.18)
old.CanCollide=false old.CanQuery=false
local ladder=part("TrussPart",life,"SlideLadder",Vector3.new(2,4,2),base*CFrame.new(0,2,-(2.1+.75)/M-1)) ladder.Transparency=if SHOW then .4 else 1

-- 6. Grass rim of the six lots. The flat strip showed its dark side, lower down the concrete slab came through.
-- Now two shallow slopes like a roof: the ridge covers the slab, the inner foot ends below the lawn, the outer one deeper because the meadow sags a little.
for _,k in {"West","Heide","Hang","Au","Muehle","Sued"} do
 local lot=world[k]
 for _,o in lot.OPBase:GetChildren() do if o.Name=="LifeRim" and not o:GetAttribute("F4") then
  o.Transparency=1
  local l=lot:GetPivot():ToObjectSpace(o.CFrame) local alongX=o.Size.X>o.Size.Z
  local long=math.max(o.Size.X,o.Size.Z) local sign=math.sign(if alongX then l.Z else l.X)
  local frame=lot:GetPivot()*CFrame.new(l.X,0,l.Z)*CFrame.Angles(0,if alongX then (if sign>0 then 0 else math.pi) else sign*math.pi/2,0)
  for _,out in {-1,1} do
   local p1,p2=Vector3.new(0,.14,0),Vector3.new(0,if out>0 then -.35 else -.05,out*3.4)
   local p=part("Part",lot.OPBase,"LifeRim",Vector3.new(long,.06,(p2-p1).Magnitude),frame*CFrame.lookAt((p1+p2)/2,p2)*CFrame.new(0,-.03,0))
   p.CanCollide=false p.CanQuery=false p.Transparency=0 p.Material=o.Material p.Color=o.Color p:SetAttribute("F2Color",o:GetAttribute("F2Color"))
  end
 end end
end

-- 7. Furniture and shelves inside the shops stand in the shade of the roof anyway.
for _,k in {"Market","Dealer"} do for _,o in world[k]:GetDescendants() do if o:IsA("MeshPart") and o.Name:find("Inside_") then o.CastShadow=false end end end
local out={} for k,v in count do table.insert(out,k.." "..v) end table.sort(out) return table.concat(out,", ")

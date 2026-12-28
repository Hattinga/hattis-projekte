-- F8 ground, Edit only. Swaps the world ground, plants, houses and hidden bodies around the six bigger yards.
-- Written by make_install.mjs, do not edit the data. Upload F8_Ground.glb and F8_Objects.glb first and put the ids here.
local ASSETS={F8_Ground=0,F8_Objects=0} -- 0 takes a model of that name in ServerStorage
local DRY=false        -- true: check everything, change nothing
local PLOT_GROUND=true -- old ground, grass and site litter of the six plot models go, they would show through the new roads
-- The plot models themselves are not moved here. Everything is checked first. If a step fails later, all steps are taken back.
local DATA=[==[@DATA@]==]
assert(game.PlaceId==79033653140107,"wrong place")
assert(not game:GetService("RunService"):IsRunning(),"stop the play test first")
local Http,Insert,Tags,History=game:GetService("HttpService"),game:GetService("InsertService"),game:GetService("CollectionService"),game:GetService("ChangeHistoryService")
local world=assert(workspace:FindFirstChild("WerkstueckWM02"),"WerkstueckWM02 is missing")
local S,origin=.28,Vector3.new(4600,0,0)
assert(world:GetAttribute("WM02Origin")==origin,"WM02Origin is not 4600, 0, 0")
local solids=assert(world:FindFirstChild("WMSolids"),"WMSolids is missing")
local floor=assert(world:FindFirstChild("WMGround"),"WMGround is missing")
assert(not floor:FindFirstChild("F8"),"F8 ground is already installed")
assert(game:GetService("PhysicsService"):IsCollisionGroupRegistered("WMFloor"),"collision group WMFloor is missing")
local D=Http:JSONDecode(DATA)
local errors={}
local function bad(text) table.insert(errors,text) end
local function stop(what)
 if #errors==0 then return end
 local n=#errors
 error(("F8 ground, nothing changed. %s: %d problems\n%s"):format(what,n,table.concat(errors,"\n",1,math.min(n,40))),0)
end
-- Blender metres (x, y, z up) to studs
local function at(x,y,z) return origin+Vector3.new(x,z,-y)/S end
local function flat(p) return (p.X-origin.X)*S,-p.Z*S end

-- 1. New meshes. The importer may turn everything by 180 degrees, only one of both turns puts all meshes at their place.
local new,turn,models={},{},{}
local function done() for _,m in models do m:Destroy() end end
for asset,id in ASSETS do
 local rows=D.meshes[asset]
 local model
 if id>0 then model=Insert:LoadAsset(id)
 else model=assert(game.ServerStorage:FindFirstChild(asset),asset.." has no id and is not in ServerStorage"):Clone() end
 table.insert(models,model)
 local info,n,want,first={},0,0,nil
 for name,r in rows do if r[2] then info[name]={at=Vector3.new(r[2][1],r[2][3],-r[2][2]),size=Vector3.new(r[2][4],r[2][6],r[2][5])} want+=1 end end
 local mine={}
 for _,o in model:GetDescendants() do
  if o:IsA("LuaSourceContainer") then bad("script in "..asset) end
  if o:IsA("MeshPart") then
   if not info[o.Name] then bad("unexpected mesh "..o.Name) elseif mine[o.Name] then bad("mesh twice "..o.Name) else mine[o.Name]=o n+=1 first=first or o end
  end
 end
 for name in info do if not mine[name] then bad(asset.." lacks "..name) end end
 if #errors>0 then done() stop("Assets") end
 local fits,seen=nil,{}
 for _,yaw in {CFrame.Angles(0,math.pi,0),CFrame.identity} do
  local try,worst={},0
  for name,o in mine do
   local rel=first.CFrame:ToObjectSpace(o.CFrame)
   local p=info[first.Name].at+yaw:VectorToWorldSpace(rel.Position)
   worst=math.max(worst,(p-info[name].at).Magnitude/5,(o.Size-info[name].size).Magnitude)
   try[name]=(yaw*rel.Rotation).Rotation
  end
  table.insert(seen,("%.5f"):format(worst))
  if worst<=.0025 then if fits then bad(asset..": both turns fit") end fits=try end
 end
 if not fits then bad(asset..": layout of the import does not fit, "..table.concat(seen," ")) end
 if #errors>0 then done() stop("Assets") end
 for name,o in mine do new[name]=o turn[name]=fits[name] end
end

-- 2. Old meshes: exactly one of each name, at its old place, in its old size
local rows,old={},{}
for _,list in D.meshes do for name,r in list do rows[name]=r end end
for _,o in world:GetDescendants() do
 if o:IsA("MeshPart") and rows[o.Name] then
  if old[o.Name] then bad("twice in the world "..o.Name) end
  old[o.Name]=o
 end
end
for name,r in rows do
 local o,w=old[name],r[1]
 if not o then bad("missing "..name) continue end
 local off=(o.Position-at(w[1],w[2],w[3])).Magnitude
 local size=(o.Size-Vector3.new(w[4],w[6],w[5])/S).Magnitude
 if off>.05 then bad(("%s is %.2f studs off, it was changed after F7"):format(name,off)) end
 if size>.05 then bad(("%s has another size by %.2f studs"):format(name,size)) end
 if math.abs(o.CFrame.UpVector.Y)<.9999 or math.abs(o.CFrame.RightVector.X)<.9999 then bad(name.." is turned") end
end

-- 3. Ground wedges: the middle of the drivable triangle lies in one of the outlines
local remove,move={},{}
local taken={}
local function drop(o) if not taken[o] then taken[o]=true table.insert(remove,o) end end
local function inside(loops,x,y)
 local inn=false
 for _,l in loops do
  local n=#l/2
  local bx,by=l[2*n-1],l[2*n]
  for i=1,2*n,2 do
   local ax,ay=l[i],l[i+1]
   if (by>y)~=(ay>y) and x<(ax-bx)*(y-by)/(ay-by)+bx then inn=not inn end
   bx,by=ax,ay
  end
 end
 return inn
end
local wedges={}
for _,o in floor:GetDescendants() do
 if not o:IsA("BasePart") then continue end
 local c=o.CFrame
 local p=c.Position
 if o:IsA("WedgePart") then
  p+=c.RightVector*(if c.RightVector.Y>0 then .21 else -.21)+(c.ZVector*o.Size.Z-c.UpVector*o.Size.Y)/6
 end
 local x,y=flat(p)
 table.insert(wedges,{o,x,y})
end
local report={}
for name,g in D.ground do
 local box={math.huge,math.huge,-math.huge,-math.huge}
 for _,l in g.loops do for i=1,#l,2 do box[1]=math.min(box[1],l[i]) box[2]=math.min(box[2],l[i+1]) box[3]=math.max(box[3],l[i]) box[4]=math.max(box[4],l[i+1]) end end
 local n=0
 for _,w in wedges do
  if w[2]>box[1] and w[3]>box[2] and w[2]<box[3] and w[3]<box[4] and inside(g.loops,w[2],w[3]) then
   n+=1 drop(w[1])
   if not w[1]:IsA("WedgePart") or w[1].Name~="Surface" then bad(("unknown ground part %s at %.1f %.1f"):format(w[1]:GetFullName(),w[2],w[3])) end
  end
 end
 -- F1 took wedges beyond the old fence out, so some may be missing at the north edge
 if n>g.remove+4 or n<g.remove-g.gone-4 then bad(("ground %s: %d old wedges found, expected %d to %d"):format(name,n,g.remove-g.gone,g.remove)) end
 table.insert(report,("%s -%d"):format(name,n))
end

-- 4. Hidden bodies: trunks, logs, house blocks, fence
local function near(list,x,y,z,r,fits)
 local best,dist=nil,r
 for _,o in list do
  if o:IsA("BasePart") and fits(o) then
   local ox,oy=flat(o.Position)
   local d=math.sqrt((ox-x)^2+(oy-y)^2+(if z then (o.Position.Y*S-z)^2 else 0))
   if d<dist then best,dist=o,d end
  end
 end
 return best
end
local bare=0
local all=solids:GetChildren()
for _,t in D.trunks do
 local o=near(all,t[1],t[2],nil,.5,function(p) return p.Name=="Trunk" end)
 if o then if t[3]==0 then drop(o) else table.insert(move,{o,t[4]/S}) end
 elseif t[3]==0 then bad(("no trunk at %.1f %.1f"):format(t[1],t[2]))
 else bare+=1 end -- some trees by the river never had a trunk body
end
for _,h in D.hulls do
 local home=world:FindFirstChild(h[1])
 local list=if home and h[2]~="FloorPlate" then home:FindFirstChild("Hulls") else home
 local o=list and near(list:GetChildren(),h[3],h[4],h[5],.3,function(p) return h[2]:sub(1,#p.Name)==p.Name end)
 if not o then bad(("no %s at %.1f %.1f %.1f in %s"):format(h[2],h[3],h[4],h[5],h[1])) elseif h[6]==0 then drop(o) else table.insert(move,{o,h[7]/S}) end
end
-- Older blocks of the two houses, and nothing else hidden may be left on a yard or a driveway
local plots={}
for name,y in D.yards do
 local plot=world:FindFirstChild(name)
 if plot then plots[plot]=name else bad("plot model "..name.." is missing") end
end
local strays={}
local function stray(o)
 if not o:IsA("BasePart") or taken[o] then return end
 local x,y=flat(o.Position)
 for _,h in D.sites do if inside({h},x,y) then if o.Parent==solids and o.Name=="home" then drop(o) else table.insert(strays,("%s at %.1f %.1f, house plot"):format(o:GetFullName(),x,y)) end return end end
 for name,a in D.yards do if inside(a,x,y) then table.insert(strays,("%s at %.1f %.1f, yard or driveway %s"):format(o:GetFullName(),x,y,name)) return end end
end
for _,o in all do stray(o) end
for _,g in world:GetChildren() do
 if not plots[g] and g~=solids and g~=floor then
  local h=g:FindFirstChild("Hulls")
  if h then for _,o in h:GetDescendants() do stray(o) end end
 end
end
for _,text in strays do bad("left over: "..text) end
-- 5. Old ground of the plot models. Only these names, the models stay.
local plotted=0
if PLOT_GROUND then
 for plot in plots do
  local pivot=plot:GetPivot()
  for _,box in {"OPBase","OPSite"} do
   local b=plot:FindFirstChild(box)
   if not b then if box=="OPBase" then bad(plot.Name.." has no OPBase") end continue end
   for _,o in b:GetDescendants() do
    if not o:IsA("BasePart") then continue end
    local n=o.Name
    local p=pivot:PointToObjectSpace(o.Position)*S
    if n=="Grass_5F8A3C" or n=="Grass_8BAC56" or n=="LifeRim" or n=="WestEdge" or n:find("^Ground_%x%x%x%x%x%x$") or n:find("^LifeGround_") or n:find("^LifeTrack_")
     or n:find("^Site_%x%x%x%x%x%x$") or n=="Pallet" or n=="SiteFence" or n=="SiteBoard" or n=="Heap" and math.abs(p.X-36.5)<1 and math.abs(p.Z+38.2)<1 then drop(o) plotted+=1 end
   end
  end
 end
end

-- 6. Look of the parts, rehearsal on copies
local KEEP={"Parent","Color","Material","MaterialVariant","Transparency","Reflectance","CollisionFidelity","RenderFidelity","CollisionGroup","CanCollide","CanQuery","CanTouch","CastShadow","DoubleSided","Anchored","Locked","TextureID"}
local function look(o)
 local r={} for _,k in KEEP do r[k]=o[k] end
 local t=Tags:GetTags(o) table.sort(t)
 r.children=#o:GetChildren() r.tags=table.concat(t,",") r.attributes=Http:JSONEncode(o:GetAttributes())
 return r
end
local function swap(o,name)
 local r=rows[name][2]
 o:ApplyMesh(new[name])
 o.Size=Vector3.new(r[4],r[6],r[5]):Max(Vector3.one*.00028)/S
 o.CFrame=CFrame.new(at(r[1],r[2],r[3]))*turn[name]
end
local function same(a,o,name,parent)
 local b=look(o) if parent then b.Parent=parent end -- a copy has no parent
 for k,v in a do if b[k]~=v then return ("%s: %s %s -> %s"):format(name,k,tostring(v),tostring(b[k])) end end
 if o.MeshId~=new[name].MeshId then return name..": mesh was not taken" end
 return nil
end
if #errors>0 then done() stop("World") end
local before,copy={},{}
for name,r in rows do
 local o=old[name]
 if not r[2] then drop(o) continue end
 local ok,text=pcall(function()
  new[name].CollisionFidelity=o.CollisionFidelity new[name].RenderFidelity=o.RenderFidelity
  before[name]=look(o)
  copy[name]=o:Clone() -- stays as the way back
  local c=o:Clone() swap(c,name)
  local wrong=same(before[name],c,name,o.Parent) c:Destroy()
  return wrong
 end)
 if text then bad(tostring(text)) end
end

-- 7. New ground, not in the world yet. Two numbers in base 90 per corner number, three per coordinate (mm).
local function digits(s,i,n) local v=0 for k=i,i+n-1 do local b=s:byte(k) v=v*90+(if b>92 then b-37 elseif b>61 then b-36 else b-35) end return v end
local f8=Instance.new("Folder") f8.Name="F8"
local made,wrong=0,0
local function half(zone,a,b,h)
 local u,v=a-h,h-b
 if u.Magnitude<.002 or v.Magnitude<.002 then return end
 local right=u:Cross(v).Unit
 local p=Instance.new("WedgePart")
 p.Name="Surface" p.Size=Vector3.new(.42,u.Magnitude,v.Magnitude)
 p.CFrame=CFrame.fromMatrix((a+b)*.5-right*(if right.Y>0 then .21 else -.21),right,u.Unit,v.Unit)
 p.Anchored=true p.CastShadow=false p.CanTouch=false p.Transparency=1 p.CollisionGroup="WMFloor" p.Parent=zone
 made+=1
end
for name,g in D.ground do
 local zone=Instance.new("Folder") zone.Name="Cell"..name zone.Parent=f8
 local was=made
 local V={}
 for i=1,#g.v,9 do table.insert(V,at(g.min[1]+digits(g.v,i,3)/1000,g.min[2]+digits(g.v,i+3,3)/1000,g.min[3]+digits(g.v,i+6,3)/1000)) end
 for i=1,#g.f,6 do
  local a,b,c=V[digits(g.f,i,2)+1],V[digits(g.f,i+2,2)+1],V[digits(g.f,i+4,2)+1]
  if not(a and b and c) then wrong+=1 continue end
  if (a-b).Magnitude>(b-c).Magnitude then a,c=c,a end
  if (a-c).Magnitude>(b-c).Magnitude then a,b=b,a end
  local d=(c-b).Unit
  local h=b+d*(a-b):Dot(d)
  half(zone,a,b,h) half(zone,a,c,h)
 end
 if #V~=g.corners or math.abs(made-was-g.add)>4 or wrong>0 then bad(("new ground %s: %d wedges, expected %d"):format(name,made-was,g.add)) end
 table.insert(report,("%s +%d"):format(name,made-was))
end
if #errors>0 or DRY then f8:Destroy() done() end
stop("Rehearsal")
local text=("%d meshes, %d parts out, %d moved, %d plot parts, %d trees without a trunk body, %s"):format(D.count,#remove,#move,plotted,bare,table.concat(report,", "))
if DRY then return "DRY, nothing changed: "..text end

-- 8. The change. Every step leaves a way back.
History:SetWaypoint("Before F8 ground")
local undo={}
local ok,why=pcall(function()
 local fence=assert(world:FindFirstChild("F1Near") and world.F1Near:FindFirstChild("Hulls"),"F1Near.Hulls is missing")
 local edge=near(fence:GetChildren(),D.walls[1][2],D.walls[1][3],nil,1e9,function(p) return p.Name=="Edge" end)
 for _,w in D.walls do
  local p=assert(edge,"no Edge to copy"):Clone()
  p.Size=Vector3.new(w[5],w[7],w[6])/S p.CFrame=CFrame.new(at(w[2],w[3],w[4]))*CFrame.Angles(0,math.rad(w[8]),0) p.Parent=fence
  table.insert(undo,function() p:Destroy() end)
 end
 for _,o in remove do local home=o.Parent o.Parent=nil table.insert(undo,function() o.Parent=home end) end
 for _,m in move do local o,cf=m[1],m[1].CFrame o.CFrame=cf+Vector3.new(0,m[2],0) table.insert(undo,function() o.CFrame=cf end) end
 for name in before do
  local o,c=old[name],copy[name]
  table.insert(undo,function() o:ApplyMesh(c) o.Size=c.Size o.CFrame=c.CFrame end)
  swap(o,name)
  local wrongs=same(before[name],o,name) assert(not wrongs,wrongs)
 end
 table.insert(undo,function() f8:Destroy() end)
 f8.Parent=floor
end)
if not ok then
 local stuck=0
 for i=#undo,1,-1 do if not pcall(undo[i]) then stuck+=1 end end
 done()
 History:SetWaypoint("F8 ground taken back")
 error(("F8 ground failed and was taken back, %d steps could not be taken back: %s"):format(stuck,tostring(why)),0)
end
done()
for _,c in copy do c:Destroy() end
History:SetWaypoint("F8 ground")
return "OK "..text

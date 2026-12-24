-- F5, Edit only. SIGNS and STREET are manifest.json and street.json, joined in front by install.mjs with the asset ids. Safe to run again.
-- Every part is checked on its own against the manifest: size within 1.5 mm, place within 7.5 mm.
assert(game.PlaceId==79033653140107 and not game:GetService("RunService"):IsRunning())
local Http,Insert=game:GetService("HttpService"),game:GetService("InsertService")
local world=workspace.WerkstueckWM02
local signs,street=Http:JSONDecode(SIGNS),Http:JSONDecode(STREET)
local S=.28
local origin=CFrame.new(4600,0,0)
local function vec(a) return Vector3.new(a[1],a[3],-a[2]) end
local function size(a) return Vector3.new(a[1],a[3],a[2]) end
local out={}
-- Loads an asset and returns its parts by name, already in studs and at their place in the world.
local function load(id,info)
 local model=Insert:LoadAsset(id)
 local parts,n,first={},0,nil
 for _,o in model:GetDescendants() do
  assert(not o:IsA("LuaSourceContainer"),"script in asset")
  -- The importer takes the mesh name, street.py adds an x there.
  if o:IsA("MeshPart") then o.Name=o.Name:gsub("x$","") assert(info[o.Name] and not parts[o.Name],o.Name) parts[o.Name]=o n+=1 first=first or o end
 end
 for name,i in info do if i.center then assert(parts[name],"missing "..name) end end
 local place
 for _,yaw in {CFrame.Angles(0,math.pi,0),CFrame.identity} do
  local try,worst={},0
  for name,o in parts do
   local rel=first.CFrame:ToObjectSpace(o.CFrame)
   local pos=vec(info[first.Name].center)+yaw:VectorToWorldSpace(rel.Position)
   worst=math.max(worst,(pos-vec(info[name].center)).Magnitude/5,(o.Size-size(info[name].size)).Magnitude)
   try[name]=yaw*rel.Rotation
  end
  table.insert(out,("%d parts, worst %.5f"):format(n,worst))
  if worst<=.0015 then -- flat parts get at least 1 mm
   place=try break end
 end
 assert(place,"layout: "..table.concat(out," "))
 for name,o in parts do
  o.Anchored=true o.CanCollide=false o.CanQuery=false o.CanTouch=false o.CastShadow=false
  o.Size=(o.Size:Max(Vector3.one*.00028))/S
  -- Roblox cuts parts at 2048 studs.
  assert((o.Size-size(info[name].size)/S).Magnitude<.02,"cut "..name)
  o.CFrame=origin*CFrame.new(vec(info[name].center)/S)*place[name]
  o.Color=Color3.fromHex(name:match("_(%x+)$")) o.Material=Enum.Material.SmoothPlastic
 end
 return parts
end
local function like(new,old) new.Material=old.Material new.Color=old.Color new.CastShadow=old.CastShadow new.Transparency=old.Transparency end
local a,b=load(SIGNSID,signs.objects),load(STREETID,street.objects)
-- 1. Street props without the empty plates
for name,i in street.objects do
 local old=world.OPStreet:FindFirstChild(name)
 if not old then assert(i.center==nil,name) continue end
 if not old:GetAttribute("F5") then
  assert((old.Size-size(i.old.size)/S).Magnitude<.05 and (old.Position-(origin.Position+vec(i.old.center)/S)).Magnitude<.05,"moved "..name)
 end
 local new=b[name]
 if new then like(new,old) new:SetAttribute("F5",true) new.Parent=world.OPStreet end
 old:Destroy()
end
-- 2. Arrows of the dealer
local yard=world.Dealer.DealerYard_DAD6C8
-- This part counts from the middle of the dealer's plot, which is not turned.
local at=vec(signs.objects.DealerYard_DAD6C8.center)/S
a.DealerYard_DAD6C8.CFrame+=Vector3.new(5700,yard.Position.Y,-557.142)+Vector3.new(at.X,0,at.Z)-a.DealerYard_DAD6C8.Position
assert((yard.Position-a.DealerYard_DAD6C8.Position).Magnitude<.2 and (yard.Size-a.DealerYard_DAD6C8.Size).Magnitude<.2,"dealer")
like(a.DealerYard_DAD6C8,yard) a.DealerYard_DAD6C8.Parent=yard.Parent yard:Destroy()
-- 3. Signs, footpaths, detour boards
if world:FindFirstChild("F5Signs") then world.F5Signs:Destroy() end
local folder=Instance.new("Folder") folder.Name="F5Signs"
for name,o in a do
 local site,hex=name:match("^Turn(%u)_(%x+)$")
 if site then
  local old for _,q in world:GetDescendants() do if q.Name=="F1H_Site"..site.."_"..hex then old=q break end end
  assert(old,"no F1H_Site"..site.."_"..hex) like(o,old) o.Parent=folder
 elseif name:find("^Detour") then o.Parent=folder end
end
local first=signs.posts[1]
local base=origin*CFrame.new(Vector3.new(first.p[1],first.z,-first.p[2])/S)
for n,post in signs.posts do
 local model=Instance.new("Model") model.Name="Wegweiser"..n
 local at=origin*CFrame.new(Vector3.new(post.p[1],post.z,-post.p[2])/S)
 for name,o in a do
  local kind=name:match("^Sign(%a+)_")
  if kind then
   local c=o:Clone()
   c.CFrame=at*CFrame.Angles(0,math.rad(if kind=="Pole" then 0 else post[kind]),0)*base:ToObjectSpace(o.CFrame)
   c.Parent=model
  end
 end
 model.Parent=folder
end
folder.Parent=world
table.insert(out,"signs "..#signs.posts.." parts "..#folder:GetDescendants())
return "OK "..table.concat(out,", ")

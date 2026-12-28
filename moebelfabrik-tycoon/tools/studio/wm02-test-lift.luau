-- Server Play with a fully built West yard (dev seed): every way of both forklifts between two places, empty and loaded, without
-- driving it. It never turns on the spot, never slides sideways, keeps its speed and hits nothing.
assert(game:GetService("RunService"):IsRunning() and game.PlaceId==79033653140107)
local V=require(game.ServerScriptService.WM02Game.Quad)
local L=L or require(game.ServerScriptService.WM02Game.Lift)
local plot=workspace.WerkstueckWM02.West
local AXLE,LOAD=.62,2.09
local out,bad,count,longest={},0,0,0
local hits={}
local ignore={plot.Business:FindFirstChild("Goods"),plot.Business:FindFirstChild("Lift"),plot.Business:FindFirstChild("Lift2"),workspace.Terrain,workspace:FindFirstChild("FeelTest")}
for _,p in game.Players:GetPlayers() do table.insert(ignore,p.Character) end
for _,name in {"Quad","Pickup","Van","Truck","TruckBig","SupplyDeliver","SupplyFetch"} do table.insert(ignore,plot.Business:FindFirstChild(name)) end
local look=OverlapParams.new() look.FilterType=Enum.RaycastFilterType.Exclude look.FilterDescendantsInstances=ignore look.MaxParts=40
local function touch(cf,size,way,what)
 for _,p in workspace:GetPartBoundsInBox(cf,size/.28,look) do
  if p.Transparency<1 or p.CanCollide then
   local model=p:FindFirstAncestorWhichIsA("Model")
   -- Bounds are coarse for large meshes, only the shape counts.
   local key=("%s / %s%s"):format(what,p.Name,if model then " in "..model.Name else "")
   hits[key]=hits[key] or {n=0,way=way,at=plot:GetPivot():PointToObjectSpace(cf.Position)*.28,ways={}}
   hits[key].n+=1 hits[key].ways[way]=true
  end
 end
end
local boxes=workspace:FindFirstChild("LiftBoxes") if boxes then boxes:Destroy() end
local function check(name,from,to,loaded)
 count+=1
 local ok,rows,t=pcall(L.path,from,to,loaded)
 if not ok then bad+=1 table.insert(out,name.." ERROR "..tostring(rows)) return end
 longest=math.max(longest,t)
 local faults={}
 local spin,slide,quick,twist=0,0,0,0
 for i=2,#rows do
  local a,b=rows[i-1],rows[i]
  local dt=b[1]-a[1]
  if dt<=0 then faults.time=true continue end
  local function axle(r) return r[2]-math.sin(r[4])*AXLE,r[3]+math.cos(r[4])*AXLE end
  local x0,y0=axle(a) local x1,y1=axle(b)
  local way=math.sqrt((x1-x0)^2+(y1-y0)^2)
  local turn=math.abs(b[4]-a[4])
  if turn>.02 and way<turn*.2 then spin=math.max(spin,turn) end
  local mid=(a[4]+b[4])/2
  if way>.05 then slide=math.max(slide,math.abs((x1-x0)*math.cos(mid)+(y1-y0)*math.sin(mid))/way) end
  quick=math.max(quick,way/dt) twist=math.max(twist,turn/dt)
  if i%2==0 or i==#rows then
   local cf=plot:GetPivot()*CFrame.new(b[2]/.28,.02/.28,-b[3]/.28)*CFrame.Angles(0,b[4],0)
   touch(cf*CFrame.new(0,1.35/.28,.05/.28),Vector3.new(1.05,2.3,1.7),name,"body")
   if loaded then touch(cf*CFrame.new(0,(b[5]+.75)/.28,-LOAD/.28),Vector3.new(.78,1.1,1.16),name,"load") end
  end
 end
 local e=rows[#rows]
 if math.abs(e[2]-to.x)+math.abs(e[3]-to.y)>.02 or math.abs((e[4]-to.a+math.pi)%(2*math.pi)-math.pi)>.01 then faults.goal=("%.2f %.2f %.2f"):format(e[2]-to.x,e[3]-to.y,e[4]-to.a) end
 if spin>0 then faults.spin=("%.2f"):format(spin) end
 if slide>.12 then faults.slide=("%.2f"):format(slide) end
 if quick>3.3 then faults.speed=("%.1f"):format(quick) end
 if twist>1.6 then faults.twist=("%.1f"):format(twist) end
 if next(faults) then bad+=1 local text={} for k,v in faults do table.insert(text,k.." "..tostring(v)) end table.insert(out,name.." FAIL "..table.concat(text,", ")) end
end
local function group(list,home)
 local spots={home=home}
 for _,row in list do spots[row[1]..row[2]..(row[3] and "@"..tostring(row[3])..tostring(row[4]) or "")]=L.dockAt(row[1],row[2],row[3],row[4]) end
 for a,from in spots do for b,to in spots do if a~=b then
  local start=table.clone(from) start.h=if from.home then .12 else from.z+.03
  check(a.." > "..b,start,to,false)
  if not from.home and not to.home then check(a.." > "..b.." loaded",start,to,true) end
 end end end
end
local one,two={},{}
for n=1,3 do table.insert(one,{"TruckBig",n,true,false}) table.insert(one,{"WoodRack",n}) end
table.insert(one,{"ClosetIn",1}) table.insert(one,{"ClosetOut",1})
group(one,L.homes.lift)
for n=1,#V.stacks.Store.at do table.insert(two,{"Store",n}) end
for _,place in {"SofaIn","SofaOut","VitrineIn","VitrineOut","MixOut","BedIn","BedOut","DresserIn","DresserOut"} do if V.stacks[place] then table.insert(two,{place,1}) end end
for n=1,3 do table.insert(two,{"TruckBig",n,1,false}) table.insert(two,{"TruckBig",n,2,true}) table.insert(two,{"Deliver",n,1}) end
group(two,L.homes.lift2)
table.insert(out,("%d ways, longest %.1f s"):format(count,longest))
local list={} for key,h in hits do local ways=0 for _ in h.ways do ways+=1 end table.insert(list,{h.n,("%s: %d times on %d ways, at %.1f %.1f height %.1f, e.g. %s"):format(key,h.n,ways,h.at.X,-h.at.Z,h.at.Y,h.way)}) end
table.sort(list,function(a,b) return a[1]>b[1] end)
for i,h in list do if i<=45 then table.insert(out,h[2]) end end
return table.concat(out,"\n").."\n"..(if bad==0 then "PASS" else bad.." FAILED")..", touching "..#list

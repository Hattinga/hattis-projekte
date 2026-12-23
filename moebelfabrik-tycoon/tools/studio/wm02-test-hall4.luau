-- Studio Edit: fourth hall, bed and dresser (R4-01A). No world or datastore changes.
assert(game:GetService("RunService"):IsStudio() and not game:GetService("RunService"):IsRunning())
local function fresher(o) local c=o:Clone() c.Name="QA_"..o.Name c.Parent=o.Parent local ok,m=pcall(require,c) c:Destroy() assert(ok,m) return m end
local M=fresher(game.ServerScriptService.WM02Game.Economy)
local Profiles=fresher(game.ServerScriptService.Factory.Profiles)
local State=require(game.ServerScriptService.Factory.State)
local http=game:GetService("HttpService")
local out={}
local n=0
local s,now
local function check(name,ok) assert(ok,name) n+=1 end
local function act(id,want)
 local p=s.profile
 local ok,reason=M.act(s,123,id,now)
 assert(ok==(want==true) and (want==true or reason==want),id..": "..tostring(reason))
 if not ok then assert(p==s.profile) end
 n+=1
end
local function reload()
 local saved=http:JSONEncode(M.pack(s))
 local r=Profiles.load(123,function() return http:JSONDecode(saved) end)
 assert(r.ok,r.code)
 local vehicle=s.vehicle
 s=assert(M.unpack(r.data,now),"unpack") s.vehicle=vehicle
end
local function setup(run,rows)
 now=0 s=M.new(123)
 if run>0 then s.progress.rebirth={run=run,gems=0,perks={},goals={}} end
 act("Starter",true) s.profile.batches={} if run==0 then act("SkipGuide",true) end
 s.profile.money=900000
 for _,id in rows do act(id,true) end s.profile.money=90000
end
local first={"Base","Left","Right","Front","Back","Roof","Yard","Shelf","Pickup","Van"}
local shell={"H2Base","H2Left","H2Right","H2Front","H2Back","H2Roof","H3Base","H3Left","H3Right","H3Front","H3Back","H3Roof","H4Base","H4Left","H4Right","H4Front","H4Back","H4Roof"}
local hall=table.clone(first) table.move(shell,1,#shell,#hall+1,hall)
local lines=table.clone(hall) table.move(M.bed,1,5,#lines+1,lines) table.move(M.dresser,1,5,#lines+1,lines)
local all=table.clone(lines) for _,list in {M.closet,M.sofa,M.vitrine} do table.move(list,1,5,#all+1,all) end
for _,id in {"ClosetIn","HallShelf","WoodRack","Truck","Lift","TruckBig","SofaIn","VitrineIn","Palletizer","BedIn","DresserIn","HallShelfC","HirePorterC","ZBase","ZWalls","ZRoof","ZRack","Dock1","Dock2","Lift2"} do table.insert(all,id) end
local function run(seconds,each) for _=1,seconds do now+=1 M.line(s,now) if each then each() end end end
local function fill() for id,f in M.fills do if s.built[f.part] then s.stock[id]=f.limit end end s.profile.revision+=20 end
local function units() local k=0 for _,b in s.profile.batches do k+=M.units(b) end return k end
local function trip(dock) local plan=M.storePlan(s,dock) if plan then check("trip",M.storeAct(s,plan,dock)) end return plan end
-- A finished package straight into a place, to build a certain order.
local serial=0
local function put(kind,size,place)
 serial+=1
 local wood=kind=="Wood"
 local id=size..(if wood then "" else kind.."sanded")..tostring(500000+serial)
 local b=State.newBatch(id,123,if wood then "Holzpaket" else "Karton",place)
 s.profile.batches[id]=b
 return id
end
-- Only from the fifth run on.
setup(3,first) for _,id in {"H4Base","BedSaw","DresserSaw","BedIn","HallShelfC","HirePorterC"} do act(id,"Locked") end
s.built.H2Base=true s.built.H3Base=true s.built.H4Base=true check("fourth hall in the fourth run is refused",M.unpack(M.pack(s),0)==nil)
setup(4,hall) act("BedSand","Locked") act("BedIn","Locked") act("HirePorterC","Locked")
-- Both lines alone: own pallets, own switches, supplies per unit.
setup(4,lines) check("first pallets included",s.stock.BedPallet==1 and s.stock.DresserPallet==1) fill()
act("LargeHand",true) act("BedFeedPut",true) act("LargeHand",true) act("DresserFeedPut",true) act("BedLineSwitch",true) run(200)
check("only the dresser runs",M.used(s,"DresserOut")==2 and M.used(s,"BedOut")==0 and M.used(s,"BedFeed")==2) reload() check("switch saved",s.off5==true and s.off6==nil)
act("BedLineSwitch",true) local a,b,c=s.stock.BedAssemble,s.stock.BedPaint,s.stock.BedPack run(200)
check("bed",M.used(s,"BedOut")==2 and M.stage(M.find(s,"BedOut"))=="BettKarton" and a-s.stock.BedAssemble==16 and b-s.stock.BedPaint==16 and c-s.stock.BedPack==16) reload()
for _,row in {{"Bed","BettKarton",900},{"Dresser","KommodeKarton",730}} do
 act(row[1].."PalletTake",true) act("Stow",true) local before=s.profile.money act("Dealer",true)
 check("price "..row[1],s.profile.money-before==row[3] and s.progress.rebirth.goals[row[2]]==true and s.progress.stats[row[1].."Sold"]==1) reload()
end
for _,kind in {"Bed","Dresser"} do local last=0 for _,row in {{"","Bausatz"},{"sanded","Bausatz"},{"","Rohhocker"},{"","Fertig"},{"","Karton"}} do
 local q=M.quote({id="Normal"..kind..row[1].."1",stage=row[2]}) check(kind..row[2],q.value-q.material>last) last=q.value-q.material end end
-- The upgrade makes every machine faster.
for _,list in {M.bed,M.dresser} do for _,id in list do check(id,M.stations[id].fast<M.stations[id].seconds) act(id.."2",true) end end reload()
-- Second forklift: wood to all four infeeds, full pallets of both lines into the storage, never half full ones.
setup(4,all) s.vehicle="TruckBig" act("WoodPallets",true) local k=units() while trip(1) do end
check("one truck fills three infeeds",M.used(s,"SofaIn")+M.used(s,"VitrineIn")+M.used(s,"BedIn")+M.used(s,"DresserIn")==72 and units()==k) reload()
act("WoodPallets",true) while trip(1) do end check("all four",M.used(s,"SofaIn")==24 and M.used(s,"VitrineIn")==24 and M.used(s,"BedIn")==24 and M.used(s,"DresserIn")==24 and M.used(s,"Store")==48) reload()
setup(4,all) for i=1,11 do put("Bed","Large","BedOut"..i.."_1") end check("half full stays",M.storePlan(s,nil)==nil) put("Bed","Large","BedOut12_1")
local plan=M.storePlan(s,nil) check("full pallet leaves",plan.from=="BedOut" and plan.to=="Store") trip(nil) check("stored",M.used(s,"BedOut")==0 and M.used(s,"Store")==24) reload()
s.vehicle="TruckBig" check("loaded at dock 2",trip(2).to=="TruckBig") local sold=0 local before=s.profile.money while M.act(s,123,"Dealer",now) do sold+=1 end check("sold",sold==12 and s.profile.money-before==12*900)
-- Supply worker of the hall.
setup(4,all) s.vehicle="Van" for _,kind in {"Screws","Paint","Wrap"} do act(kind.."Market",true) act(kind.."Market",true) end act("HallCUnload",true)
check("shelf",M.used(s,"HallShelfC")==12 and M.used(s,"HallShelf")==0) reload() act("HallCTake",true) act("HallCPut",true)
for _=1,12 do plan=M.porterPlan(s,"PorterC") check(plan.action,M.porterAct(s,plan,"PorterC")) reload() end
check("machines of both lines",M.used(s,"HallShelfC")==0 and s.stock.BedAssemble>0 and s.stock.DresserAssemble>0 and s.stock.BedPack>0 and s.stock.DresserPack>0)
-- Six lines at once for half an hour: nothing lost.
setup(4,all) s.vehicle="TruckBig" for i=1,120 do put("Wood","Large","Store"..i.."_1") end k=units()
run(1800,function() fill() if now%20==0 then trip(nil) end end) check("nothing lost",units()==k)
local made={} for _,b in s.profile.batches do local stage=M.stage(b) made[stage]=(made[stage] or 0)+M.units(b) end
check("all lines worked",(made.BettKarton or 0)>20 and (made.KommodeKarton or 0)>20 and (made.SofaKarton or 0)>20 and (made.VitrineKarton or 0)>20) reload()
-- Broken data and an older profile without the new places.
local function broken(change) local d=http:JSONDecode(http:JSONEncode(M.pack(s))) change(d) return not Profiles.load(123,function() return d end).ok or M.unpack(d,0)==nil end
check("too many pallets",broken(function(d) d.progress.yard.built["Stock.BedPallet.11"]=true end))
setup(3,first) do local d=http:JSONDecode(http:JSONEncode(M.pack(s))) for id in d.state.locations do if id:find("^Bed") or id:find("^Dresser") or id=="CrewPorterC" then d.state.locations[id]=nil end end check("older profile",M.unpack(d,0)~=nil) end
-- Restart 4 to 5.
setup(4,{})
repeat local bought=false for id in M.prices do if M.available(s,id) then s.profile.money=90000 if M.act(s,123,id,now) then bought=true end end end until not bought
check("every purchase",s.count==M.totalOf(s)) local sum=0 for id,price in M.prices do if s.built[id] then sum+=price end end table.insert(out,"purchases in the fifth run "..s.count..", $"..sum)
s.profile.money=M.runs[4].money for _,stage in M.runs[4].goals do check("goal missing",not M.restart(s).ready) s.progress.rebirth.goals[stage]=true end s.off6=true
check("run 5",M.restart(s).ready and M.rebirth(s,123,4) and M.legacy(s).run==5 and M.legacy(s).gems==50 and s.off6==nil and next(s.profile.batches)==nil) reload()
-- Random play in the fifth run.
local ids={"Dealer","Dealer","Take","Stow","ShelfPut","ShelfWood","ShelfBedPacked","ShelfDresserPacked","LargeHand","Market","WoodPallet","WoodPallets","WoodPallets","StoreTake","HallCPut","HallCUnload","HallCTake"}
for _,name in {"Bed","Dresser"} do for _,verb in {"FeedPut","Unload","PalletLoad","PalletTake","LineSwitch"} do table.insert(ids,name..verb) end end
for _,id in M.fillers do table.insert(ids,id.."Fill") end
for _,kind in {"Screws","Paint","Wrap","Pallet"} do table.insert(ids,kind.."Market") table.insert(ids,kind.."LargeHand") end
local random=Random.new(20261225)
local function goods() local n=0 for _,b in s.profile.batches do if M.quote(b) then n+=1 end end return n end
local trips,carried,sales,steps=0,0,0,0
for round=1,30 do
 setup(4,all) if round%2==0 then fill() end for i=1,12 do put("Bed","Large","BedOut"..i.."_1") put("Dresser","Large","Store"..i.."_1") end
 s.profile.money=random:NextInteger(60,if round%3==0 then 300 else 9000)
 for step=1,300 do
  now+=random:NextInteger(0,9) steps+=1
  if random:NextInteger(1,8)==1 then s.vehicle=M.vehicles[random:NextInteger(1,5)] end
  local cash,n0=s.profile.money,goods()
  M.line(s,now) if trip(if s.vehicle=="TruckBig" then random:NextInteger(1,2) else nil) then trips+=1 end
  plan=M.porterPlan(s,"PorterC") if plan and plan.batch then assert(M.porterAct(s,plan,"PorterC"),"porter "..plan.action) carried+=1 end
  assert(s.profile.money==cash and goods()==n0,"goods or money changed without the owner")
  local id=ids[random:NextInteger(1,#ids)]
  local ok,_,paid=M.act(s,123,id,now)
  local order=M.orders[id]
  if ok then
   if id=="Dealer" then sales+=1 end
   assert(s.profile.money==cash+(paid or 0)-(order and order.price or 0),"ledger "..id)
   assert(goods()==n0+(if id=="Dealer" then -1 elseif order and not order.supply then order.count or 1 else 0),"goods "..id)
  else assert(s.profile.money==cash) end
  for station,v in s.stock do assert(v>=0 and v<=M.fills[station].limit,"stock "..station) end
  if step%50==0 then local old=s.profile.batches reload()
   for key,b in old do local c=s.profile.batches[key] assert(c and M.stage(c)==M.stage(b) and c.locationId==b.locationId,"batches after loading") end end
 end
 if round%4==0 then task.wait() end
end
check(("random play used everything %d %d %d"):format(trips,carried,sales),trips>20 and carried>30 and sales>50)
table.insert(out,("random: steps %d, fork trips %d, porter steps %d, sales %d"):format(steps,trips,carried,sales))
table.insert(out,"checks "..n)
return table.concat(out,"\n").."\nPASS"

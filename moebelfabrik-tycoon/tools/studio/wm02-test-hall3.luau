-- Studio Edit: third hall, sofa, glass cabinet, palletizer, central storage and docks (R3-01, T10). No world or datastore changes.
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
local shell={"H2Base","H2Left","H2Right","H2Front","H2Back","H2Roof","H3Base","H3Left","H3Right","H3Front","H3Back","H3Roof"}
local hall=table.clone(first) table.move(shell,1,#shell,#hall+1,hall)
local lines=table.clone(hall) table.move(M.sofa,1,5,#lines+1,lines) table.move(M.vitrine,1,5,#lines+1,lines)
local mixed=table.clone(lines) table.insert(mixed,"Palletizer")
local all=table.clone(mixed) table.move(M.closet,1,5,#all+1,all)
for _,id in {"ClosetIn","HallShelf","WoodRack","Truck","Lift","TruckBig","SofaIn","VitrineIn","HallShelfB","HirePorterB","ZBase","ZWalls","ZRoof","ZRack","Dock1","Dock2","Lift2"} do table.insert(all,id) end
local function run(seconds,each) for _=1,seconds do now+=1 M.line(s,now) if each then each() end end end
local function fill() for _,id in M.porters.PorterB.ids do local f=M.fills[id] if f then s.stock[id]=f.limit end end end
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
-- Only from the fourth run on.
setup(2,first) for _,id in {"H3Base","SofaSaw","VitrineSaw","ZBase","Palletizer","Lift2","Dock1"} do act(id,"Locked") end
s.built.H2Base=true s.built.H3Base=true check("third hall in the third run is refused",M.unpack(M.pack(s),0)==nil)
setup(3,hall) act("SofaSand","Locked") act("Palletizer","Locked") act("ZBase","Locked") act("HirePorterB","Locked")
-- Both lines without the palletizer: own pallets, own switches.
setup(3,lines) check("first pallets included",s.stock.SofaPallet==1 and s.stock.VitrinePallet==1) fill()
act("LargeHand",true) act("SofaFeedPut",true) act("LargeHand",true) act("VitrineFeedPut",true) act("SofaLineSwitch",true) run(200)
check("only the cabinet runs",M.used(s,"VitrineOut")==2 and M.used(s,"SofaOut")==0 and M.used(s,"SofaFeed")==2) reload() check("switch saved",s.off3==true and s.off4==nil)
act("SofaLineSwitch",true) local screws,paint,wrap=s.stock.SofaAssemble,s.stock.SofaPaint,s.stock.SofaPack run(200)
check("sofa",M.used(s,"SofaOut")==2 and M.stage(M.find(s,"SofaOut"))=="SofaKarton" and screws-s.stock.SofaAssemble==16 and paint-s.stock.SofaPaint==16 and wrap-s.stock.SofaPack==16) reload()
for _,row in {{"Sofa","SofaKarton",680},{"Vitrine","VitrineKarton",550}} do
 act(row[1].."PalletTake",true) act("Stow",true) local before=s.profile.money act("Dealer",true)
 check("price "..row[1],s.profile.money-before==row[3] and s.progress.rebirth.goals[row[2]]==true and s.progress.stats[row[1].."Sold"]==1 and s.stock[row[1].."Pallet"]==1) reload()
end
for _,kind in {"Sofa","Vitrine"} do local last=0 for _,row in {{"","Bausatz"},{"sanded","Bausatz"},{"","Rohhocker"},{"","Fertig"},{"","Karton"}} do
 local q=M.quote({id="Normal"..kind..row[1].."1",stage=row[2]}) check(kind..row[2],q.value-q.material>last) last=q.value-q.material end end
-- T10: weight limit. Ten large sofas are 600 kg, the next carton waits and closes the pallet.
setup(3,mixed) for i=1,10 do put("Sofa","Large","MixOut"..i.."_1") end
do local u,kg=M.mixed(s) check("600 kg",u==20 and kg==600 and M.mixClosed(s)) end
put("Vitrine","Normal","MixGate") run(30) check("nothing over the limit",M.used(s,"MixOut")==20 and M.at(s,"MixGate")~=nil)
-- The pallet closes before the first package that does not fit. A lighter one behind it does not overtake.
setup(3,mixed) for i=1,9 do put("Sofa","Large","MixOut"..i.."_1") end put("Vitrine","Normal","MixOut10_1")
check("room for lighter goods",not M.mixClosed(s)) local waiting=put("Sofa","Large","MixGate") local light=put("Vitrine","Normal","VitrineBelt2")
check("closed by the next carton",M.mixClosed(s)) run(60)
check("no overtaking",s.profile.batches[waiting].locationId=="MixGate" and s.profile.batches[light].locationId=="VitrineBelt2" and M.used(s,"MixOut")==19) reload() check("closed after loading",M.mixClosed(s))
local k=units() while M.act(s,123,"MixPalletLoad",now) do while M.act(s,123,"Dealer",now) do end end s.stock.SofaPallet=0 s.stock.VitrinePallet=0
run(30) check("no pallet, controlled jam",M.used(s,"MixOut")==0 and s.profile.batches[waiting].locationId=="MixGate" and M.lineStation(s,"MixOut",now).state=="NeedPallet")
s.stock.SofaPallet=1 run(30) check("new pallet starts with it",s.profile.batches[waiting].locationId=="MixOut1_1" and M.used(s,"MixOut")==3 and s.stock.SofaPallet==0) reload()
-- Order of arrival over both belts.
setup(3,mixed) local late=put("Sofa","Large","SofaBelt2") local early=put("Vitrine","Large","VitrineBelt2") s.due.SofaBelt2=9 s.due.VitrineBelt2=4
run(5) check("first come",s.profile.batches[early].locationId=="MixGate" and s.profile.batches[late].locationId=="SofaBelt2") run(20) check("both",M.used(s,"MixOut")==4)
-- Jam grows back through both lines and dissolves without loss.
setup(3,mixed) s.stock.SofaPallet=0 s.stock.VitrinePallet=0
for _=1,1500 do now+=1 fill() s.profile.money=9000 for _,n in {"Sofa","Vitrine"} do if not M.at(s,n.."Feed4") and M.free(s,"Hand",2) then act("LargeHand",true) act(n.."FeedPut",true) end end M.line(s,now) end
k=units() check("jammed",M.machine(s,"SofaSaw",now)=="Blocked" and M.machine(s,"VitrineSaw",now)=="Blocked" and M.used(s,"MixOut")==0) run(200) check("nothing lost",units()==k)
s.stock.SofaPallet=1 run(400) check("runs again",M.used(s,"MixOut")>10 and units()==k)
-- Central storage and docks.
setup(3,all) s.vehicle="TruckBig" act("WoodPallets",true) k=units()
check("no dock, no trip",M.storePlan(s,nil)==nil and M.storePlan(s,2)==nil)
local plan=M.storePlan(s,1) check("wood into the storage",plan.from=="TruckBig" and plan.to=="Store") check("truck gone",not M.storeAct(s,plan,nil) and not M.storeAct(s,plan,2) and units()==k)
trip(1) check("both infeeds first",trip(1).to=="SofaIn" and trip(1)~=nil) for _=1,4 do trip(1) end
check("spread",M.used(s,"Rack")==0 and M.used(s,"SofaIn")==24 and M.used(s,"VitrineIn")==24 and M.used(s,"Store")==24 and units()==k and M.storePlan(s,1)==nil) reload()
act("StoreTake",true) check("taken by hand",M.used(s,"Store")==22) act("SofaFeedPut",true)
-- Wood never fills the storage alone.
for _=1,4 do if M.used(s,"Rack")==0 then s.profile.money=9000 act("WoodPallets",true) end while trip(1) do end end
check("wood limit",M.used(s,"Store")<=8*24 and M.used(s,"Rack")>0) reload()
setup(3,all) s.vehicle="TruckBig" for i=1,120 do put("Sofa","Large","Store"..i.."_1") end put("Vitrine","Large","MixOut1_1") for i=2,12 do put("Vitrine","Large","MixOut"..i.."_1") end
check("goods limit",M.mixClosed(s) and M.storePlan(s,nil)==nil) act("WoodPallets",true) check("room for wood",M.storePlan(s,1).to=="Store")
-- The whole way: wood in at dock 1, both lines, mixed pallets out at dock 2, sold.
setup(3,all) s.vehicle="TruckBig" act("WoodPallets",true) for _=1,6 do trip(1) end k=units() check("72 units",k==72)
local closed=0
run(6000,function() fill() local p=trip(2) if p and p.from=="MixOut" then closed+=1 end end)
check("all wood used",M.used(s,"SofaIn")+M.used(s,"VitrineIn")+M.used(s,"SofaFeed")+M.used(s,"VitrineFeed")==0 and units()==k)
check("mixed pallets left "..closed,closed>=2 and M.used(s,"Rack")+M.used(s,"MixOut")+M.used(s,"Store")==k) reload()
local before,sold=s.profile.money,0 while M.act(s,123,"Dealer",now) do sold+=1 end check("sold",sold>20 and s.profile.money-before>sold*500)
-- Supply worker of the third hall.
setup(3,all) s.vehicle="Van" for _,kind in {"Screws","Paint","Wrap"} do act(kind.."Market",true) act(kind.."Market",true) end act("HallBUnload",true)
check("shelf",M.used(s,"HallShelfB")==12 and M.used(s,"HallShelf")==0) reload() act("HallBTake",true) act("HallBPut",true)
for _=1,12 do plan=M.porterPlan(s,"PorterB") check(plan.action,M.porterAct(s,plan,"PorterB")) reload() end
check("machines of both lines",M.used(s,"HallShelfB")==0 and s.stock.SofaAssemble>0 and s.stock.VitrineAssemble>0 and s.stock.SofaPack>0 and s.stock.VitrinePack>0)
-- Forklift before the lines (F6): the empty pallet of the storage needs a finished line, and older saves with it still load.
do
 setup(3,hall) s.built.Lift2=true put("Wood","Large","Store1_1") act("StoreTake",true) check("no line, no pallet",(s.stock.SofaPallet or 0)==0 and (s.stock.VitrinePallet or 0)==0)
 setup(3,all) s.built.SofaPack=nil s.stock.SofaPallet=nil local v=s.stock.VitrinePallet put("Wood","Large","Store1_1") act("StoreTake",true) check("the other line gets it",(s.stock.SofaPallet or 0)==0 and s.stock.VitrinePallet==v+1)
 setup(3,hall) local d=http:JSONDecode(http:JSONEncode(M.pack(s))) d.progress.yard.built["Stock.SofaPallet.1"]=true d.state.revision+=1 local r=Profiles.load(123,function() return d end)
 local back=r.ok and M.unpack(r.data,0) check("older save with the stray pallet",back and back.stock.SofaPallet==nil and back.profile.revision==d.state.revision+1)
 setup(3,all) s.vehicle="Van"
end
-- Broken data.
local function broken(change) local d=http:JSONDecode(http:JSONEncode(M.pack(s))) change(d) return not Profiles.load(123,function() return d end).ok or M.unpack(d,0)==nil end
check("storage without the forklift",(function() put("Wood","Large","Store1_1") return broken(function(d) d.progress.yard.built.Lift2=nil end) end)())
check("too many pallets",broken(function(d) d.progress.yard.built["Stock.SofaPallet.11"]=true end))
-- Older profile without the places of R3-01.
setup(2,first) do local d=http:JSONDecode(http:JSONEncode(M.pack(s))) for id in d.state.locations do if id:find("^Store") or id:find("^Sofa") or id:find("^Vitrine") or id:find("^Mix") or id=="CrewPorterB" then d.state.locations[id]=nil end end
 check("older profile",M.unpack(d,0)~=nil) end
-- Restart 3 to 4.
setup(3,{})
repeat local bought=false for id in M.prices do if M.available(s,id) then s.profile.money=90000 if M.act(s,123,id,now) then bought=true end end end until not bought
check("every purchase",s.count==M.totalOf(s)) local sum=0 for id,price in M.prices do if s.built[id] then sum+=price end end table.insert(out,"purchases in the fourth run "..s.count..", $"..sum)
s.profile.money=400000 s.progress.rebirth.goals.SofaKarton=true check("cabinet missing",not M.restart(s).ready) s.progress.rebirth.goals.VitrineKarton=true s.off4=true
check("run 4",M.restart(s).ready and M.rebirth(s,123,3) and M.legacy(s).run==4 and M.legacy(s).gems==25 and s.off4==nil and next(s.profile.batches)==nil) reload()
-- Cost with a full storage.
setup(3,all) s.vehicle="TruckBig" for i=1,96 do put("Wood","Large","Store"..i.."_1") end act("WoodPallets",true) act("LargeHand",true)
local t=os.clock() for _=1,300 do M.storePlan(s,1) end table.insert(out,("storePlan %.3f ms"):format((os.clock()-t)/300*1000))
t=os.clock() for i=1,300 do M.line(s,now) end table.insert(out,("line idle %.3f ms"):format((os.clock()-t)/300*1000))
t=os.clock() for i=1,100 do M.act(s,123,if i%2==1 then "Stow" else "Take",now) M.act(s,123,"Finish",now) M.act(s,123,if i%2==1 then "StoreTake" else "SofaFeedPut",now) end table.insert(out,("action %.3f ms"):format((os.clock()-t)/300*1000))
table.insert(out,"profile bytes "..#http:JSONEncode(M.pack(s)))
-- Random play in the fourth run.
local ids={"Dealer","Dealer","Take","Stow","ShelfPut","ShelfWood","ShelfSofaPacked","ShelfVitrinePacked","LargeHand","Market","WoodPallet","WoodPallets","WoodPallets","StoreTake",
 "HallBPut","HallBUnload","HallBTake","MixPalletLoad","MixPalletTake"}
for _,name in {"Sofa","Vitrine","Closet"} do for _,verb in {"FeedPut","Unload","PalletLoad","PalletTake","LineSwitch"} do table.insert(ids,name..verb) end end
for _,id in M.fillers do table.insert(ids,id.."Fill") end
for _,kind in {"Screws","Paint","Wrap","Pallet"} do table.insert(ids,kind.."Market") table.insert(ids,kind.."LargeHand") end
local random=Random.new(20261224)
local function goods() local n=0 for _,b in s.profile.batches do if M.quote(b) then n+=1 end end return n end
local trips,carried,sales,steps=0,0,0,0
for round=1,40 do
 setup(3,all) if round%2==0 then fill() s.profile.revision+=6 end for i=1,10 do put("Sofa","Large","MixOut"..i.."_1") put("Vitrine","Large","Store"..i.."_1") end
 s.profile.money=random:NextInteger(60,if round%3==0 then 300 else 9000)
 for step=1,350 do
  now+=random:NextInteger(0,9) steps+=1
  if random:NextInteger(1,8)==1 then s.vehicle=M.vehicles[random:NextInteger(1,5)] end
  local cash,n0=s.profile.money,goods()
  M.line(s,now) if trip(if s.vehicle=="TruckBig" then random:NextInteger(1,2) else nil) then trips+=1 end
  plan=M.liftPlan(s,s.vehicle=="TruckBig" and step%3==0) if plan then assert(M.liftAct(s,plan,true)) end
  plan=M.porterPlan(s,"PorterB") if plan and plan.batch then assert(M.porterAct(s,plan,"PorterB"),"porter "..plan.action) carried+=1 end
  local _,kg=M.mixed(s) assert(kg<=M.MIX_KG,"weight")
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
  if step%35==0 then local old=s.profile.batches reload()
   for key,b in old do local c=s.profile.batches[key] assert(c and M.stage(c)==M.stage(b) and c.locationId==b.locationId,"batches after loading") end end
 end
 if round%4==0 then task.wait() end
end
check(("random play used everything %d %d %d"):format(trips,carried,sales),trips>20 and carried>50 and sales>50)
table.insert(out,("random: steps %d, fork trips %d, porter steps %d, sales %d"):format(steps,trips,carried,sales))
table.insert(out,"checks "..n)
return table.concat(out,"\n").."\nPASS"

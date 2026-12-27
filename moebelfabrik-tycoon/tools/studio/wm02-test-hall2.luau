-- Studio Edit: second hall, closets, forklift, supply worker and big truck (R2-01). No world or datastore changes.
assert(game:GetService("RunService"):IsStudio() and not game:GetService("RunService"):IsRunning())
local function fresher(o) local c=o:Clone() c.Name="QA_"..o.Name c.Parent=o.Parent local ok,m=pcall(require,c) c:Destroy() assert(ok,m) return m end
local M=fresher(game.ServerScriptService.WM02Game.Economy)
local Profiles=fresher(game.ServerScriptService.Factory.Profiles)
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
 s.profile.money=90000
 for _,id in rows do act(id,true) end
end
local first={"Base","Left","Right","Front","Back","Roof","Yard","Shelf","Pickup","Van"}
local shell={"H2Base","H2Left","H2Right","H2Front","H2Back","H2Roof"}
local hall=table.clone(first) table.move(shell,1,#shell,#hall+1,hall)
local line=table.clone(hall) table.move(M.closet,1,5,#line+1,line)
local all=table.clone(line) for _,id in {"ClosetIn","HallShelf","HirePorter","WoodRack","Truck","Lift","TruckBig"} do table.insert(all,id) end
local function run(seconds,each) for _=1,seconds do now+=1 M.line(s,now) if each then each() end end end
local function fill() s.stock.ClosetAssemble=240 s.stock.ClosetPaint=192 s.stock.ClosetPack=120 end
local function units() local k=0 for _,b in s.profile.batches do k+=M.units(b) end return k end
local function trip(docked) local plan=M.liftPlan(s,docked) if plan then check("trip",M.liftAct(s,plan,docked)) end return plan end
-- Only from the third run on.
setup(1,first) act("H2Base","Locked") act("ClosetSaw","Locked") act("TruckBig","Locked") act("Office2","Locked") act("WoodPallets","Locked")
s.built.H2Base=true check("hall in the second run is refused",M.unpack(M.pack(s),0)==nil)
setup(2,hall) act("ClosetSand","Locked") act("Lift","Locked") act("HirePorter","Locked") act("ClosetSaw2","Locked")
-- One large closet through the line, supplies by hand.
setup(2,line) check("first pallet included",s.stock.ClosetPallet==1)
act("LargeHand",true) act("ClosetFeedPut",true) run(30)
check("screws missing",M.machine(s,"ClosetAssemble",now)=="NeedSupply" and M.at(s,"ClosetSandOut")~=nil)
act("ScrewsLargeHand",true) act("ClosetAssembleFill",true) local screws=s.stock.ClosetAssemble
act("PaintLargeHand",true) act("ClosetPaintFill",true) act("WrapLargeHand",true) act("ClosetPackFill",true)
run(1) check("screws used",s.stock.ClosetAssemble==screws-12)
run(100) check("carton",M.used(s,"ClosetOut")==2 and M.stage(M.find(s,"ClosetOut"))=="SchrankKarton" and s.stock.ClosetPallet==0) reload()
act("ClosetPalletTake",true) check("pallet returns",s.stock.ClosetPallet==1) act("Stow",true)
local before=s.profile.money act("Dealer",true) check("price",s.profile.money-before==460 and s.progress.rebirth.goals.SchrankKarton==true)
check("office per product",s.progress.stats.Closet==460 and s.progress.stats.ClosetSold==1) reload()
do local last=0 for _,row in {{"Closet","Bausatz",75},{"Closetsanded","Bausatz",95},{"Closetsanded","Rohhocker",130},{"Closetsanded","Fertig",180},{"Closetsanded","Karton",230}} do
 local q=M.quote({id="Normal"..row[1].."1",stage=row[2]}) check(row[2],q.value==row[3] and q.value-q.material>last) last=q.value-q.material end end
-- T09: both halls have their own switch, stocks and jam.
local both=table.clone(line) table.move(M.auto,1,5,#both+1,both)
setup(2,both) fill() s.stock.TableAssemble=240 s.stock.TablePaint=192 s.stock.TablePack=120
act("LargeHand",true) act("FeedPut",true) act("LargeHand",true) act("ClosetFeedPut",true) act("LineSwitch",true) run(150)
check("table hall off, closet hall runs",M.used(s,"ClosetOut")==2 and M.used(s,"PalletOut")==0 and M.used(s,"Feed")==2) reload() check("switch saved",s.off==true and s.off2==nil)
act("LineSwitch",true) act("ClosetLineSwitch",true) act("LargeHand",true) act("ClosetFeedPut",true) run(150)
check("the other way round",M.used(s,"PalletOut")==2 and M.used(s,"ClosetOut")==2 and M.used(s,"ClosetFeed")==2) reload() check("second switch saved",s.off==nil and s.off2==true)
-- Big truck: three pallets at once, forklift takes them, truck gets full pallets back.
setup(2,all) act("WoodPallets","NeedTruckBig") s.vehicle="TruckBig" act("WoodPallet","NeedTruck") before=s.profile.money
act("WoodPallets",true) check("three pallets",before-s.profile.money==1640 and M.used(s,"Rack")==72 and M.capacity(s,"Rack")==72) act("WoodPallets","Full") reload()
check("truck away",M.liftPlan(s,false)==nil)
local plan=trip(true) check("line first",plan.from=="TruckBig" and plan.to=="ClosetIn" and M.used(s,"ClosetIn")==24)
trip(true) trip(true) check("truck empty",M.used(s,"Rack")==0 and M.used(s,"WoodRack")==48 and units()==72 and M.liftPlan(s,true)==nil) reload()
fill() local sold=0
run(3200,function() fill() trip(true) end) check("wood used up",M.used(s,"ClosetIn")+M.used(s,"WoodRack")+M.used(s,"ClosetFeed")==0 and units()==72)
check("full pallets on the truck",M.used(s,"Rack")==72) reload()
-- Every twentieth carton is a masterpiece and brings 230 more.
local stars=0 for _,b in s.profile.batches do if M.master(b) then stars+=1 end end
before=s.profile.money while M.act(s,123,"Dealer",now) do sold+=1 end check("sold",sold==36 and (stars==1 or stars==2) and s.profile.money-before==36*460+stars*230)
-- A plan that no longer fits is not carried out. Goods are never doubled.
act("WoodPallets",true) plan=M.liftPlan(s,true) check("load list",(function() local k=0 for _ in M.liftLoad(s,plan) do k+=1 end return k end)()==12)
act("ClosetUnload",true) check("stale plan",not M.liftAct(s,plan,true) and units()==72)
s.profile.money=50 check("reserve",(M.liftPlan(s,true) or {from=""}).from~="TruckBig")
-- Hall shelf and supply worker.
setup(2,all) check("nothing to do",M.porterPlan(s).reason=="needSupply")
s.vehicle="Van" act("LargeHand",true) act("HallPut","Empty") act("ClosetFeedPut",true)
for _,k in {"Screws","Paint","Wrap"} do act(k.."Market",true) end act("HallUnload",true) check("shelf",M.used(s,"HallShelf")==6 and M.used(s,"Rack")==0) reload()
act("HallTake",true) act("HallPut",true)
for _=1,6 do plan=M.porterPlan(s) check(plan.action,M.porterAct(s,plan)) reload() end
check("machines filled",M.used(s,"HallShelf")==0 and s.stock.ClosetAssemble>0 and s.stock.ClosetPaint>0 and s.stock.ClosetPack>0 and M.at(s,"CrewPorter")==nil)
run(200) check("closet without the owner",M.used(s,"ClosetOut")==2)
-- Never stuck with a package the machines cannot take.
s.stock.ClosetAssemble=0 act("ScrewsMarket",true) act("HallUnload",true) plan=M.porterPlan(s) M.porterAct(s,plan) fill()
plan=M.porterPlan(s) check("puts it back",plan.action=="Store" and M.porterAct(s,plan) and M.used(s,"HallShelf")==2)
-- Broken data.
local function broken(change) local d=http:JSONDecode(http:JSONEncode(M.pack(s))) change(d) return not Profiles.load(123,function() return d end).ok or M.unpack(d,0)==nil end
check("too many pallets",broken(function(d) d.progress.yard.built["Stock.ClosetPallet.11"]=true end))
check("supplies without the hall shelf",broken(function(d) d.progress.yard.built.HallShelf=nil d.progress.yard.built.HirePorter=nil end))
-- Bottleneck: the assembly.
local function rate(extra)
 setup(2,line) for _,id in extra do act(id,true) end local k=0
 run(3000,function() fill() s.stock.ClosetPallet=10
  if not M.at(s,"ClosetFeed4") and M.free(s,"Hand",2) then s.profile.money=9000 M.act(s,123,"LargeHand",now) M.act(s,123,"ClosetFeedPut",now) end
  if M.find(s,"ClosetOut") then M.act(s,123,"ClosetPalletLoad",now) while M.act(s,123,"Dealer",now) do k+=1 end end end)
 task.wait() return k
end
local base,saw,assemble,every=rate({}),rate({"ClosetSaw2"}),rate({"ClosetAssemble2"}),rate({"ClosetSaw2","ClosetSand2","ClosetAssemble2","ClosetPaint2","ClosetPack2"})
check(("bottleneck %d %d %d %d"):format(base,saw,assemble,every),math.abs(saw-base)<=2 and assemble>base*1.2 and every>assemble*1.1)
table.insert(out,("large closets in 50 minutes: %d, saw upgrade %d, assembly upgrade %d, all %d"):format(base,saw,assemble,every))
-- Restart 2 to 3.
setup(2,{})
repeat local bought=false for id in M.prices do if M.available(s,id) then s.profile.money=90000 if M.act(s,123,id,now) then bought=true end end end until not bought
check("every purchase",s.count==M.totalOf(s)) table.insert(out,"purchases in the third run "..s.count)
s.profile.money=100000 check("closet missing",not M.restart(s).ready) s.progress.rebirth.goals.SchrankKarton=true s.off2=true
check("run 3",M.restart(s).ready and M.rebirth(s,123,2) and M.legacy(s).run==3 and M.legacy(s).gems==20 and s.off2==nil and next(s.profile.batches)==nil) reload()
-- Cost of one look at all places with a full truck.
setup(2,all) s.vehicle="TruckBig" act("WoodPallets",true) local t=os.clock() for _=1,1000 do M.liftPlan(s,true) end table.insert(out,("liftPlan %.3f ms"):format(os.clock()-t))
-- Random play in the third run with forklift and supply worker. Machines, fork and worker keep goods and money.
local ids={"Starter","Dealer","Dealer","Take","Stow","ShelfPut","ShelfWood","ShelfClosetPacked","LargeHand","Market","WoodPallet","WoodPallets","WoodPallets",
 "ClosetFeedPut","ClosetUnload","ClosetPalletLoad","ClosetPalletTake","ClosetLineSwitch","FeedPut","Unload","PalletLoad","PalletTake","LineSwitch","HallPut","HallUnload","HallTake"}
for _,id in M.fillers do if id:find("^Table") or id:find("^Closet") then table.insert(ids,id.."Fill") end end
for _,kind in {"Screws","Paint","Wrap","Pallet"} do table.insert(ids,kind.."Market") table.insert(ids,kind.."LargeHand") end
local random=Random.new(20261223)
local function goods() local k=0 for _,b in s.profile.batches do if M.quote(b) then k+=1 end end return k end
local trips,carried,sales,steps=0,0,0,0
for round=1,60 do
 setup(2,all) for _,id in M.auto do act(id,true) end act("PalletIn",true)
 if round%2==0 then act("PorterJack",true) end
 s.profile.money=random:NextInteger(60,if round%3==0 then 300 else 9000)
 for step=1,400 do
  now+=random:NextInteger(0,9) steps+=1
  if random:NextInteger(1,8)==1 then s.vehicle=M.vehicles[random:NextInteger(1,5)] end
  local cash,k=s.profile.money,goods()
  M.line(s,now) if trip(s.vehicle=="TruckBig") then trips+=1 end
  plan=M.porterPlan(s) if plan and plan.batch then assert(M.porterAct(s,plan),"porter "..plan.action) carried+=1 end
  assert(s.profile.money==cash and goods()==k,"goods or money changed without the owner")
  local id=ids[random:NextInteger(1,#ids)]
  local ok,_,paid=M.act(s,123,id,now)
  local order=M.orders[id]
  if ok then
   if id=="Dealer" then sales+=1 end
   assert(s.profile.money==cash+(paid or 0)-(order and order.price or 0),"ledger "..id)
   assert(goods()==k+(if id=="Dealer" then -1 elseif order and not order.supply then order.count or 1 else 0),"goods "..id)
  else assert(s.profile.money==cash) end
  for station,v in s.stock do assert(v>=0 and v<=M.fills[station].limit,"stock "..station) end
  if step%25==0 then local old=s.profile.batches reload()
   for key,b in old do local c=s.profile.batches[key] assert(c and M.stage(c)==M.stage(b) and c.locationId==b.locationId,"batches after loading") end end
 end
 if round%5==0 then task.wait() end
end
check("random play used everything",trips>20 and carried>50 and sales>50)
table.insert(out,("random: steps %d, fork trips %d, porter steps %d, sales %d"):format(steps,trips,carried,sales))
table.insert(out,"checks "..n)
return table.concat(out,"\n").."\nPASS"

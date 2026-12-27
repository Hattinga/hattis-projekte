-- Studio Edit: furniture market, orders and supply trucks (R4-01B, R4-01C, T11). No world or datastore changes.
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
for _,id in {"ClosetIn","HallShelf","WoodRack","Truck","Lift","TruckBig","SofaIn","VitrineIn","Palletizer","BedIn","DresserIn","HallShelfC","HirePorterC","ZBase","ZWalls","ZRoof","ZRack","Dock1","Dock2","Lift2",
 "Office","Office2","KBase","KWalls","KRoof","KShelf","KTill","KDesk"} do table.insert(all,id) end
local market=table.clone(all) for i=1,8 do table.insert(market,"KShow"..i) end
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
-- Order of the purchases.
setup(3,first) for _,id in {"KBase","OrderDesk","DriverTruck"} do act(id,"Locked") end
setup(4,all) act("KShow2","Locked") act("HireCashier","Locked") act("DriverTruck","Locked") act("KShow1",true) act("HireStocker",true) act("OrderDesk",true) act("DriverTruck",true) reload()
-- Only packed furniture gets into the market.
setup(4,market) for _,stage in {"BedKit"} do local id="LargeBedsanded900001" s.profile.batches[id]=State.newBatch(id,123,"Fertig","Hand") end act("KShelfPut","NeedPacked")
s.profile.batches={} act("LargeHand",true) act("KShelfPut","NeedPacked") s.profile.batches={} act("ScrewsLargeHand",true) act("KShelfPut","NeedPacked") s.profile.batches={}
put("Sofa","Large","Hand") act("KShelfPut",true) check("in the shelf",M.marketStock(s,"SofaKarton")==2 and M.used(s,"Hand")==0) reload()
act("Dealer","NeedCut") check("not for the dealer",M.sale(s)==nil)
-- Two pieces, three customers: the third one finds nothing. The sample is no stock.
check("price",M.marketPrice(s,"Sofa")==391 and M.priceLevel(s,"Sofa")==2)
check("first two",M.marketDecide(s,1,0)=="Buy" and M.marketDecide(s,1,94)=="Buy") check("third",M.marketDecide(s,1,0)=="Empty" and M.marketFree(s,"SofaKarton")==0)
act("KShelfTake","Reserved") act("MarketPay","NoCustomer") M.marketCall(s,"KTill","SofaKarton") check("till",M.station(s,"KTill",now).action=="MarketPay")
local cash=s.profile.money act("MarketPay",true) check("one unit sold",s.profile.money==cash+391 and M.marketStock(s,"SofaKarton")==1 and s.waiting.KTill==nil and s.progress.rebirth.goals.MarketSale==true)
act("MarketPay","NoCustomer") check("not paid twice",s.profile.money==cash+391)
M.marketCancel(s,"SofaKarton") check("free again",M.marketFree(s,"SofaKarton")==1) check("last one",M.marketDecide(s,1,0)=="Buy" and M.marketDecide(s,1,0)=="Empty")
-- The pass doubles the money of a sale in the own market, too. The figures of the office below stay the normal ones.
cash=s.profile.money s.double=true M.marketCall(s,"KTill","SofaKarton") act("MarketPay",true) s.double=nil check("pass in the market",s.profile.money==cash+782)
check("sold out, sample stays",M.marketStock(s,"SofaKarton")==0 and s.built.KShow1==true and next(s.profile.batches)==nil)
check("numbers",s.progress.stats.MarketSold==2 and s.progress.stats.Market==782 and s.progress.stats.SofaSold==2)
M.marketCall(s,"KDesk","SofaKarton") check("desk",M.station(s,"KDesk",now).action=="MarketHand") cash=s.profile.money act("MarketHand",true) act("MarketHand","NoCustomer") check("no money at the desk",s.profile.money==cash) reload()
-- Reservations end with the session, goods and money stay.
put("Bed","Large","KShelf1_1") check("reserved",M.marketDecide(s,5,0)=="Buy") reload() check("free after loading",M.marketFree(s,"BettKarton")==2) act("KShelfTake",true)
-- Prices.
act("PriceSofa5",true) check("175 percent",M.marketPrice(s,"Sofa")==595) reload() check("price saved",s.prices.Sofa==5) act("PriceSofa2",true) check("normal price is not saved",s.prices.Sofa==nil) reload() act("PriceWood2","Locked")
local best,top=0,nil
for level=1,5 do s.prices.Sofa=level local income=0 for roll=0,99 do s.reserved={} put("Sofa","Normal","KShelf1_1") if M.marketDecide(s,1,roll)=="Buy" then income+=M.marketPrice(s,"Sofa") end s.profile.batches={} end
 table.insert(out,("sofa at %d %%: $%d per 100 customers"):format(M.LEVELS[level],income)) if income>best then best,top=income,level end end
check("130 percent earns the most",top==3 and best>34000*1.08) s.prices={} s.reserved={}
local function broken(change) local d=http:JSONDecode(http:JSONEncode(M.pack(s))) change(d) return not Profiles.load(123,function() return d end).ok or M.unpack(d,0)==nil end
check("two prices",broken(function(d) d.progress.yard.built["Price.Sofa.3"]=true d.progress.yard.built["Price.Sofa.4"]=true end)) check("unknown furniture",broken(function(d) d.progress.yard.built["Price.Wood.3"]=true end))
put("Wood","Large","KShelf1_1") check("wood in the market",M.unpack(M.pack(s),0)==nil)
-- Market helper: evenly over the furniture on show, from the storage, the empty pallet goes back.
setup(4,market) act("HireStocker",true) for i=1,24 do put("Sofa","Large","Store"..i.."_1") put("Bed","Large","Store"..24+i.."_1") end
local k=units() local steps0=0 while true do local plan=M.staffPlan(s,"Stocker") if not plan.batch then break end steps0+=1 check("helper",M.staffAct(s,plan,"Stocker")) if steps0%5==0 then reload() end end
check("shares",M.marketStock(s,"SofaKarton")==4 and M.marketStock(s,"BettKarton")==4 and units()==k) check("cashier has nothing to carry",M.staffPlan(s,"Cashier")==nil)
s.profile.batches={} put("Sofa","Large","Store1_1") s.stock.SofaPallet=0 s.profile.revision+=20 check("last one from the pallet",M.staffAct(s,M.staffPlan(s,"Stocker"),"Stocker") and s.stock.SofaPallet==1) reload() check("in the hands",M.at(s,"CrewStocker")~=nil)
-- Orders: fee, own truck without fee, one order per truck.
setup(4,all) act("OrderDeliverWood3","Locked") act("OrderDesk",true) act("OrderFetchWood3","Locked") act("DriverTruck",true)
cash=s.profile.money act("OrderDeliverWood3",true) check("fee",cash-s.profile.money==1886 and M.used(s,"Deliver")==72) act("OrderDeliverWood1","OnTheWay")
cash=s.profile.money act("OrderFetchWood1",true) check("own truck",cash-s.profile.money==576 and M.used(s,"Fetch")==24 and M.sale(s)==nil) reload() check("both on the way after loading",s.trips.Deliver.state=="way" and s.trips.Fetch.state=="way")
k=units()
local function pass(seconds,clear) for _=1,seconds do now+=1 M.tripStep(s,now,clear) if now%8==0 then trip(nil) end end end
local start=now pass(59,true) check("still on the way",s.visitor==nil and M.used(s,"Store")==0) pass(12,false) check("waits for the dock",s.trips.Deliver.state=="wait" and s.visitor==nil)
pass(300,true) check("both unloaded",M.used(s,"Deliver")+M.used(s,"Fetch")==0 and next(s.trips)==nil and s.visitor==nil and units()==k) check("infeeds and storage",M.used(s,"SofaIn")==24 and M.used(s,"Store")+M.used(s,"SofaIn")+M.used(s,"VitrineIn")+M.used(s,"BedIn")+M.used(s,"DresserIn")==96) reload()
-- Supplies go to the hall shelf, only as much as fits.
setup(4,all) act("OrderDesk",true) act("DriverTruck",true) cash=s.profile.money act("OrderDeliverSet",true) check("set",cash-s.profile.money==663) act("OrderFetchSet",true) check("576 without the fee",cash-s.profile.money==663+576)
pass(300,true) check("shelves",M.used(s,"HallShelf")+M.used(s,"HallShelfC")==48 and M.used(s,"HallShelf")==24) act("OrderDeliverSet","ShelfFull") reload()
-- A full storage refuses the order before anything is paid.
setup(4,all) act("OrderDesk",true) for i=1,72 do put("Wood","Large","Store"..i.."_1") end cash=s.profile.money act("OrderDeliverWood3","StoreFull") check("nothing paid",s.profile.money==cash) act("OrderDeliverWood1",true)
s.profile.money=100 setup(4,all) act("OrderDesk",true) s.profile.money=100 act("OrderDeliverWood1","Cash") s.profile.money=700 act("OrderDeliverWood1","Reserve")
-- No truck ever sells: the own truck only holds what was ordered.
act("Dealer","NeedCut")
-- Random play: customers, staff, both trucks, forklift and owner at once.
local ids={"KShelfPut","KShelfUnload","KShelfTake","MarketPay","MarketHand","OrderDeliverWood1","OrderDeliverWood3","OrderDeliverSet","OrderFetchWood3","OrderFetchSet","Stow","Take","StoreTake","Dealer","LargeHand","WoodPallets","BedPalletTake","DresserPalletLoad"}
for _,kind in M.shows do for i=1,5 do table.insert(ids,"Price"..kind..i) end end
local random=Random.new(20261226)
local sales,buys,orders,carried,steps=0,0,0,0,0
for round=1,12 do
 setup(4,market) for _,id in {"HireStocker","OrderDesk","DriverTruck"} do act(id,true) end s.vehicle="TruckBig"
 for i=1,12 do put("Bed","Large","Store"..i.."_1") put("Sofa","Large","Store"..12+i.."_1") put("Dresser","Normal","BedOut"..i.."_1") end
 s.profile.money=random:NextInteger(500,9000)
 local queue={}
 for step=1,300 do
  now+=random:NextInteger(0,6) steps+=1
  local cash,n0=s.profile.money,units()
  if random:NextInteger(1,3)==1 then local what,stage=M.marketDecide(s,random:NextInteger(1,8),random:NextInteger(0,99)) if what=="Buy" then table.insert(queue,stage) end end
  if #queue>0 and not s.waiting.KTill then if random:NextInteger(1,6)==1 then M.marketCancel(s,table.remove(queue,1)) else M.marketCall(s,"KTill",queue[1]) end end
  if not s.waiting.KDesk and random:NextInteger(1,4)==1 then M.marketCall(s,"KDesk","BettKarton") end
  M.tripStep(s,now,step%4>0) trip(if random:NextInteger(1,4)==1 then 2 else nil)
  local plan=M.staffPlan(s,"Stocker") if plan.batch then assert(M.staffAct(s,plan,"Stocker")) carried+=1 end
  assert(s.profile.money==cash and units()==n0,"goods or money changed without the owner")
  for stage,n in s.reserved do assert(n>0 and M.marketStock(s,stage)>=n,"reserved without goods") end
  local id=ids[random:NextInteger(1,#ids)]
  local before=table.clone(s.stock)
  local sale=select(1,M.sale(s))
  local ok,_,paid=M.act(s,123,id,now)
  if not ok then assert(s.profile.money==cash and units()==n0,"refused "..id)
  elseif id=="MarketPay" then buys+=1 table.remove(queue,1) assert(s.profile.money==cash+paid and units()==n0-1,"market sale")
  elseif id=="Dealer" then sales+=1 assert(units()==n0-M.units(sale) and s.profile.money==cash+paid)
  elseif id:find("^Order") then orders+=1 local way,what=id:match("^Order(%u%l+)(%u%l+%d?)$") assert(s.profile.money==cash-M.orderPrice(way,what) and units()>n0)
  elseif M.orders[id] then assert(units()>n0)
  else assert(s.profile.money==cash and units()==n0,"free action "..id) end
  if step%60==0 then queue={} local old=s.profile.batches local w=s.built reload() s.vehicle="TruckBig" for key,b in old do local c=s.profile.batches[key] assert(c and c.locationId==b.locationId and M.stage(c)==M.stage(b),"after loading") end end
 end
 if round%4==0 then task.wait() end
end
check(("random play used everything %d %d %d %d"):format(buys,sales,orders,carried),buys>25 and sales>10 and orders>20 and carried>30)
table.insert(out,("random: steps %d, market sales %d, dealer sales %d, orders %d, helper steps %d"):format(steps,buys,sales,orders,carried))
setup(4,market) act("HireStocker",true) for i=1,144 do put("Wood","Large","Store"..i.."_1") end local t=os.clock() for _=1,300 do M.marketDecide(s,1,0) M.staffPlan(s,"Stocker") M.tripStep(s,now,true) end table.insert(out,("market tick %.3f ms"):format((os.clock()-t)/300*1000))
table.insert(out,"checks "..n)
return table.concat(out,"\n").."\nPASS"

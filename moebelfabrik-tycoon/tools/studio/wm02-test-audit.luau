-- Studio Edit: faults found by the audit of the whole game (F6). No world or datastore changes.
assert(game:GetService("RunService"):IsStudio() and not game:GetService("RunService"):IsRunning())
local function fresher(o) local c=o:Clone() c.Name="QA_"..o.Name c.Parent=o.Parent local ok,m=pcall(require,c) c:Destroy() assert(ok,m) return m end
local M=fresher(game.ServerScriptService.WM02Game.Economy)
local State=require(game.ServerScriptService.Factory.State)
local n=0
local s,now
local function check(name,ok) assert(ok,name) n+=1 end
local function act(id,want)
 local ok,reason=M.act(s,123,id,now)
 assert(ok==(want==true) and (want==true or reason==want),id..": "..tostring(reason))
 n+=1
end
local function full(run,leave)
 now=0 s=M.new(123) s.progress.rebirth={run=run,gems=0,perks={},goals={}}
 act("Starter",true) s.profile.batches={} s.profile.money=50000000
 local left=true
 while left do left=false for id in M.prices do if not (leave and leave[id]) and M.available(s,id) then local ok,why=M.act(s,123,id,now) assert(ok,id.." "..tostring(why)) left=true end end end
 s.profile.batches={}
end
local serial=0
-- place is a slot or "Name#n", the n-th pair of a place.
local function put(kind,size,place)
 local name,pair=place:match("^(%a+)#(%d+)$")
 if name then place=M.slots(s,name)[tonumber(pair)*2-1] end
 serial+=1
 local wood=kind=="Wood"
 local id=size..(if wood then "" else kind.."sanded")..tostring(700000+serial)
 s.profile.batches[id]=State.newBatch(id,123,if wood then "Holzpaket" else "Karton",place)
 return id
end
local function fill() for id,f in M.fills do if s.built[f.part] then s.stock[id]=f.limit end end end
-- Wood never earns money, wherever it was bought, and does not count as a sale.
full(3,{ChairSaw=true})
local cheapest=math.huge
for id,order in M.orders do if id:find("^Wood") then cheapest=math.min(cheapest,order.price/(order.count or 1)) end end
for way,truck in M.trucks do for _,what in M.orderList do if what:find("^Wood") then cheapest=math.min(cheapest,M.orderPrice(way,what)/(12*tonumber(what:match("%d$")))) end end end
s.vehicle="Quad"
for _,row in {{"Normal",2},{"Large",1}} do
 s.profile.batches={} s.profile.money=100000 put("Wood",row[1],"Rack#1")
 local sold=(s.progress.stats or {}).sold or 0 local cash=s.profile.money
 local _,value=M.sale(s)
 check("refund "..row[1],value*row[2]<=cheapest) act("Dealer",true) check("no sale",((s.progress.stats or {}).sold or 0)==sold and s.profile.money==cash+value)
end
check("cheapest wood",cheapest>45 and cheapest<46)
-- The label at the dealer names the whole load.
full(3) s.vehicle="Van" put("Sofa","Large","Rack#1") put("Bed","Large","Rack#2") put("Wood","Large","Rack#3")
do local sum=0 for _,b in s.profile.batches do if M.stage(b)~="Holzpaket" then sum+=M.quote(b,s).value end end check("whole load",sum>0 and M.saleTotal(s)==sum) end
-- Wood in the storage is no money: the last coins stay.
full(3) put("Wood","Large","Store1_1") s.profile.money=25 check("wood in the storage",not M.affordable(s,20))
-- A small package behind a large one can still be taken.
s.profile.batches={} s.vehicle="Pickup" put("Wood","Normal","Hand#1") put("Wood","Large","Rack#1") local small=put("Wood","Normal","Rack#2") act("Take",true) check("small one in the hands",s.profile.batches[small].locationId:sub(1,4)=="Hand")
-- Finished targets pay before the restart.
full(4) s.progress.life={sold=0,produced=0,revenue=0} s.progress.targets=nil M.targetStep(s,20444*86400)
s.progress.life={sold=M.target(s,"Day",1).want,produced=0,revenue=0}
do
 local goals={} for _,g in M.restart(s).goals do goals[g.stage]=true end s.progress.rebirth.goals=goals
 local due=M.restart(s).gems check("restart",M.rebirth(s,123,4)) check("target paid",M.legacy(s).gems==due+1)
 check("only once",M.target(s,"Day",1).done and not M.act(s,123,"ClaimDay1",now) and M.legacy(s).gems==due+1)
end
-- Customers pay what they saw.
full(4) s.profile.batches={} for _,id in {"KShelf1_1","KShelf2_1"} do put("Sofa","Large",id) end
do
 local i=table.find(M.shows,"Sofa") s.prices.Sofa=1 local what,stage,price=M.marketDecide(s,i,0) check("bought",what=="Buy" and price==M.marketPrice(s,"Sofa"))
 s.prices.Sofa=5 M.marketCall(s,"KTill",stage,price) local cash=s.profile.money act("MarketPay",true) local paid=s.profile.money-cash
 check("agreed price "..paid,paid<M.marketPrice(s,"Sofa") and paid>=price and s.offer==nil)
end
-- Full hand stations say nothing about the halls.
full(5) for id,f in M.fills do s.stock[id]=0 end
for _,id in M.fillers do if M.fills[id].part and not (id:find("^Closet") or id:find("^Sofa") or id:find("^Vitrine") or id:find("^Bed") or id:find("^Dresser")) then s.stock[id]=M.fills[id].limit end end
act("AutoSet1",true) check("halls are empty",M.autoPlan(s,"Set")~=nil)
-- The page of the orders hears about every step of a truck.
full(4) s.trips.Deliver={state="way",due=0,wood=0}
check("waits",M.tripStep(s,1,false) and s.trips.Deliver.state=="wait") check("still waits",not M.tripStep(s,2,false)) check("comes",M.tripStep(s,3,true) and s.trips.Deliver.state=="come")
-- Belts: both flows of the table line get through, and the gripper keeps up with two lines of the top level.
full(3,{Palletizer=true}) local link,line=0,0
fill() for t=1,1200 do now=t fill()
 if not M.at(s,"TableLink") then put("Stool","Large","TableLink") s.due.TableLink=now+4.4 end
 if not M.at(s,"TableBelt1") and t%12==0 then put("Table","Large","TableBelt1") s.due.TableBelt1=now+5 end
 M.line(s,now)
 for key,b in s.profile.batches do if b.locationId:find("^PalletOut") then if M.stage(b)=="TischKarton" then line+=1 else link+=1 end s.profile.batches[key]=nil end end
end
check(("both flows %d %d"):format(link,line),link>=60 and line>=60)
full(5) local mixed=0
for t=1,1200 do now=t fill()
 for _,name in {"Sofa","Vitrine"} do if not M.at(s,name.."Belt1") then put(name,"Large",name.."Belt1") s.due[name.."Belt1"]=now+6 end end
 M.line(s,now)
 for key,b in s.profile.batches do if b.locationId:find("^MixOut") then mixed+=1 s.profile.batches[key]=nil end end
end
check("gripper "..mixed,mixed>=336)
-- One small carton leaves a gap that no large one fits in. The forklift takes the pallet all the same.
full(3,{Palletizer=true}) fill() put("Bed","Normal","BedOut1_1") for pair=2,12 do put("Bed","Large","BedOut"..pair.."_1") end check("gap",M.used(s,"BedOut")==23) check("not yet",(M.storePlan(s,nil) or {}).from~="BedOut")
put("Bed","Large","BedBelt2") check("collected",(M.storePlan(s,nil) or {}).from=="BedOut")
-- The supply worker unloads where he stands, even when the other machine is emptier by now.
full(3) fill() s.stock.SofaAssemble=0 put("Wood","Large","Store1_1")
do
 s.profile.batches={} act("ScrewsLargeHand",true) local b=next(s.profile.batches) s.profile.batches[b].locationId="CrewPorterB"
 local plan=M.porterPlan(s,"PorterB") check("plans "..tostring(plan.station),plan.action=="Fill" and plan.station=="SofaAssemble")
 s.stock.SofaAssemble=5 s.stock.VitrineAssemble=0 check("still unloads",M.porterAct(s,plan,"PorterB") and s.stock.SofaAssemble>5)
end
return "checks "..n.."\nPASS"

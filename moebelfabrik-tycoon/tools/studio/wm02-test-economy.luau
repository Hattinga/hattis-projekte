-- Studio Edit, pure profile assertions. No world, vehicle or datastore changes.
assert(game:GetService("RunService"):IsStudio() and not game:GetService("RunService"):IsRunning())
-- Fresh copies, Edit keeps old modules cached.
local function fresher(o) local c=o:Clone() c.Name="QA_"..o.Name c.Parent=o.Parent local ok,m=pcall(require,c) c:Destroy() assert(ok,m) return m end
local M=fresher(game.ServerScriptService.WM02Game.Economy)
local Profiles=fresher(game.ServerScriptService.Factory.Profiles)
local out={}
local s,count=nil,0
local function act(id,expected,now)
 local p,stock=s.profile,s.stock
 local ok,reason=M.act(s,123,id,now or 0)
 assert(ok==(expected==true),id..": "..tostring(reason))
 if not ok then
  assert(p==s.profile and stock==s.stock)
  if expected then assert(reason==expected,id..": "..reason) end
 end
 count+=1
end
local function fresh(money)
 -- The tutorial bonuses have their own block, prices are checked without them.
 s=M.new(123) act("Starter",true) s.profile.batches={} act("SkipGuide",true)
 if money then s.profile.money=money end
end
local function only() local b=select(2,next(s.profile.batches)) return b end
local function total(b) local q=M.quote(b) assert(q.material+q.work==q.value and q.work>0 and q.value%1==0 and q.material%1==0) return q.value end
-- Order of purchases, prices and the reserve.
fresh()
for _,id in {"Assemble","Paint","Pack"} do act(id,"Locked") end
act("SandWork","Locked") act("ScrewsNormalHand","Locked") act("AssembleFill","Locked")
act("Sand",true) act("Sand","Locked")
assert(s.profile.money==75 and M.total==44 and next(s.built)=="Sand")
act("Assemble","Reserve")
-- Whole chain with both sizes. Every stage sells for exactly its quote and beats the stage before.
local names={"Bausatz","Geschliffen","Rohhocker","Fertig","Karton"}
local dealer={Normal={42,50,62,80,97},Large={85,100,125,160,195}}
for size,want in dealer do
 local last=0
 for stop=1,5 do
  fresh(1000)
  for i=2,5 do act(M.order[i],true) end
  for _,kind in {"Screws","Paint","Wrap"} do
   act(kind.."LargeRack","Invalid") act(kind.."Market",true) act("Dealer","NeedCut")
   act(({Screws="Assemble",Paint="Paint",Wrap="Pack"})[kind].."Fill",true)
  end
  act(size.."Hand",true)
  local units=M.units(only())
  assert(M.quote(only()).value==want[1])
  for i=1,stop do
   local id=M.order[i]
   assert(M.station(s,id).state=="Work")
   act(M.station(s,id).action,true,10*i)
   act("SandWork","Busy",10*i)
   assert(M.running(s)==id and M.station(s,id).state=="Busy")
   act("Finish","Wait",10*i+M.stations[id].seconds-1)
   act("Finish",true,10*i+M.stations[id].seconds)
   act("Finish","Wait",10*i+99)
   act("Dealer","NeedCut")
   act(M.station(s,id).action,true)
   assert(M.stage(only())==names[i] and M.units(only())==units and M.find(s,"Hand",names[i]))
   for j=1,5 do if j~=i+1 then act(if j==1 then "Saw" else M.order[j].."Work",false) end end
  end
  assert(total(only())==want[stop] and M.load(s)=="Cut")
  act("Stow",true)
  local b,value=M.sale(s)
  local money=s.profile.money
  local _,_,paid=M.act(s,123,"Dealer",0)
  assert(paid==want[stop] and paid==value and s.profile.money==money+paid and not next(s.profile.batches))
  act("Dealer","NeedCut")
  -- Small supply packages are the expensive case.
  local cost=0
  for i=2,stop do
   local st=M.stations[M.order[i]]
   local supply=M.supplies[st.supply]
   if supply then cost+=units*st.uses*supply.price[1]/supply.uses[1] end
  end
  local profit=paid-30*units-cost
  assert(profit>last) last=profit
  table.insert(out,size.." "..names[stop].." "..paid.." profit "..profit)
 end
end
-- Supplies: missing, partly enough, leftovers, limit including unopened packages, hands and ATV.
fresh(5000)
for i=2,5 do act(M.order[i],true) end
local function wood(id,to)
 act(id,true)
 for i=1,to do
  act(if i==1 then "Saw" else M.order[i].."Work",true) act("Finish",true,99)
  act(if i==1 then "Collect" else M.order[i].."Collect",true)
 end
end
wood("LargeHand",2)
act("AssembleWork","NeedSupply") act("AssembleFill","NeedSupply")
assert(M.station(s,"Assemble").state=="NeedSupply" and M.station(s,"Assemble").need==4)
act("ScrewsNormalHand","Full") act("ScrewsNormalRack",true)
assert(M.station(s,"Assemble").action=="AssembleFill" and M.station(s,"Assemble").source=="Rack")
act("AssembleFill",true) assert(s.stock.Assemble==10)
act("AssembleWork",true) assert(s.stock.Assemble==6) act("Finish",true,99) act("AssembleCollect",true)
act("ScrewsMarket",true) act("ScrewsMarket","Full") act("AssembleFill",true)
act("ScrewsNormalRack",true) act("ScrewsNormalRack",true) act("AssembleFill",true) act("AssembleFill",true)
assert(s.stock.Assemble==66)
act("ScrewsNormalRack",true) act("ScrewsNormalRack","Stocked") act("AssembleFill",true)
act("ScrewsNormalRack","Stocked")
act("WrapNormalRack",true) act("PackFill",true) s.stock.Pack=3 s.stock.Paint=4
act("PaintWork",true) act("Finish",true,99) act("PaintCollect",true) act("Stow",true)
act("PackWork","NeedSupply")
-- A small package may go first when the rest is too little for the large one.
fresh(1000) for i=2,5 do act(M.order[i],true) end
wood("LargeHand",2) act("Stow",true) wood("NormalHand",2)
s.stock.Assemble=2 act("AssembleWork",true) assert(M.units(M.find(s,"Rack"))==2 and s.stock.Assemble==0)
-- Shelf: every stage in and out, old choice first.
fresh(5000)
for _,id in {"Base","Shelf","Sand","Assemble","Paint","Pack"} do act(id,true) end
s.stock={Assemble=80,Paint=64,Pack=40}
for i=0,5 do wood("LargeHand",i) act("ShelfPut",true) end
local main,alt,list=M.shelf(s)
assert(main=="ShelfWood" and alt=="ShelfCut" and #list==6)
for _,id in list do act(id,true) act("ShelfPut",true) end
s.stock={} act("ScrewsNormalHand",true) act("ShelfPut",true)
assert(#select(3,M.shelf(s))==7) act("ShelfScrews",true) act("AssembleFill",true)
-- Hands, ATV and saw full: the dealer refunds uncut wood, otherwise nothing could move.
fresh(180)
act("Market",true) act("Dealer","NeedCut") act("Saw",true) act("Market",true) act("LargeHand",true)
act("Finish",true,6) act("Collect","Full") assert(s.profile.money==0)
act("Dealer",true) assert(s.profile.money==60) act("Collect",true) act("Dealer",true) assert(s.profile.money==145)
table.insert(out,"checks "..count)
-- Normal play without any other purchase: rounds until the first packed stool is sold.
fresh()
local rounds,sold,log=0,nil,{}
repeat
 rounds+=1
 for i=2,5 do if not s.built[M.order[i]] then M.act(s,123,M.order[i],0) end end
 local size=if s.profile.money>=60 then 2 else 1
 act(size==2 and "Market" or "NormalRack",true)
 for i=1,5 do
  local st=M.station(s,M.order[i])
  if not st then break end
  if st.state=="NeedSupply" then
   if not M.act(s,123,M.stations[M.order[i]].supply.."NormalHand",0) and not M.act(s,123,M.stations[M.order[i]].supply.."NormalRack",0) then break end
   act(M.order[i].."Fill",true) st=M.station(s,M.order[i])
  end
  act(st.action,true) act("Finish",true,99) act(M.station(s,M.order[i]).action,true)
 end
 if M.find(s,"Hand") then act("Stow",true) end
 sold=M.stage(M.sale(s)) act("Dealer",true)
 table.insert(log,sold.." "..s.profile.money)
until sold=="Karton" or rounds>20
assert(sold=="Karton") table.insert(out,"rounds "..rounds..": "..table.concat(log,", "))
-- Tutorial with the smallest packages: every sale pays its bonus once and the next station is affordable.
local function reload()
 local saved=game:GetService("HttpService"):JSONEncode(M.pack(s))
 local r=Profiles.load(123,function() return game:GetService("HttpService"):JSONDecode(saved) end)
 assert(r.ok,r.code) s=assert(M.unpack(r.data,0))
end
local function sell(bonus)
 act("Stow",true)
 local money=s.profile.money
 local ok,_,paid,extra=M.act(s,123,"Dealer",0)
 assert(ok and extra==bonus and s.profile.money==money+paid+(bonus or 0))
end
-- The kit brings a large wood package. Its boards pay for the next station without a trip for wood.
s=M.new(123) act("Starter",true) reload() assert(M.stage(only())=="Holzpaket" and M.units(only())==2 and M.used(s,"Hand")==2 and s.profile.money==100)
-- The foundation is the first pad, before the first trip. Nothing else is open until the first sale.
assert(M.lesson(s)=="Base") act("Base",true) assert(M.lesson(s)==nil and select(2,M.lesson(s)))
act("Saw",true) act("Finish",true,99) act("Collect",true) act("Stow",true) reload()
do local before=s.profile.money local paid=M.quote(only(),s).value act("Dealer",true) assert(s.profile.money==before+paid+M.bonus[1] and s.progress.guide==2 and M.affordable(s,M.prices.Sand)) table.insert(out,"first sale "..s.profile.money) end
-- A trip without a hard hit brings five percent more, but not for uncut wood.
do
 fresh(1000) act("Sand",true) act("LargeHand",true) act("Saw",true) act("Finish",true,99) act("Collect",true) act("Stow",true)
 local worth=M.quote(only(),s).value local ok,_,paid=nil,nil,nil s.smooth=true ok,_,paid=M.act(s,123,"Dealer",0) assert(ok and paid==worth+worth*5//100,"careful "..tostring(paid))
 act("LargeHand",true) act("Stow",true) worth=M.quote(only(),s).material act("NormalHand",true) act("Saw",true)
 ok,_,paid=M.act(s,123,"Dealer",0) assert(ok and paid==worth,"wood "..tostring(paid)) s.smooth=nil
end
-- The gift of the firm lies on the ATV after the first sales and never replaces other goods.
local function gifted(step)
 local b=M.find(s,"Rack","Holzpaket")
 assert((b~=nil)==(step<=M.GIFTS) and s.gift==(if b then true else nil),"gift "..step) s.gift=nil
 return b
end
-- greedy buys every pad of the lesson, small wood packages only. Otherwise only the stations and the gifts.
for _,greedy in {false,true} do
 s=M.new(123) act("SkipGuide","Invalid") act("Starter",true) assert(s.progress.guide==1)
 if greedy then s.profile.batches={} end
 local trail,parts={},0
 for step=1,5 do
  if step>1 then assert(M.lesson(s)==M.order[step] and M.affordable(s,M.prices[M.order[step]])) act(M.order[step],true)
   if M.stations[M.order[step]].supply then assert(s.stock[M.order[step]]==2*2*2) end
  end
  while greedy and M.lesson(s) do local id=M.lesson(s) act(id,true) parts+=1 assert(s.profile.money>=M.KEEP) end
  if greedy then
   s.profile.batches={}
   wood("NormalHand",step)
  else
   if step==5 then for _,id in {"Assemble","Paint"} do if (s.stock[id] or 0)<4 then act(M.stations[id].supply.."NormalHand",true) act(id.."Fill",true) end end end
   for i=1,step do act(if i==1 then "Saw" else M.order[i].."Work",true) act("Finish",true,99) act(if i==1 then "Collect" else M.order[i].."Collect",true) end
  end
  reload() sell(M.bonus[step]) gifted(step) reload()
  assert(s.progress.guide==step+1)
  table.insert(trail,s.profile.money)
 end
 assert(not greedy or parts>=5,"parts "..parts) assert(M.lesson(s)==nil and not select(2,M.lesson(s)))
 table.insert(out,(if greedy then "tutorial, small packages and "..parts.." parts " else "tutorial, stations only ")..table.concat(trail,", "))
end
-- A full ATV gets no gift, and a second run knows neither gifts nor fillings.
s=M.new(123) act("Starter",true) s.profile.batches={} for _=1,2 do wood("NormalHand",1) act("Stow",true) end
do local _,_,_,extra=M.act(s,123,"Dealer",0) assert(extra==M.bonus[1] and s.gift==nil and M.used(s,"Rack")==1) end
s=M.new(123) s.progress.rebirth={run=1,gems=0,perks={},goals={}} act("Starter",true) s.profile.money=1000 assert(s.progress.guide==nil and M.lesson(s)==nil)
act("Sand",true) act("Assemble",true) assert(not s.stock.Assemble) wood("NormalHand",1) sell(nil) assert(s.gift==nil and M.used(s,"Rack")==0)
-- A save from the old tutorial: stations bought at the old prices, no part of the hall. It goes on with the lesson.
s=M.new(123) act("Starter",true) s.profile.batches={} s.profile.money=1000 act("Sand",true) s.progress.guide=3 s.profile.money=80 reload()
assert(M.lesson(s)=="Assemble" and s.built.Sand) act("Assemble","Reserve") wood("NormalHand",1) act("Assemble",true) assert(M.lesson(s)==nil)
s=M.new(123) act("Starter",true) s.profile.batches={} s.progress.guide=6 wood("NormalHand",1) sell(nil) assert(s.progress.guide==6)
-- Skipped: no bonus now or after loading. A later stage first: only its own bonus.
s=M.new(123) act("Starter",true) s.profile.batches={} act("SkipGuide",true) act("SkipGuide","Invalid") reload()
assert(s.progress.guide==0) wood("NormalHand",1) sell(nil) assert(s.progress.guide==0)
s=M.new(123) act("Starter",true) s.profile.batches={} s.profile.money=1000 act("Sand",true)
wood("NormalHand",2) sell(M.bonus[2]) gifted(2) s.profile.batches={} wood("NormalHand",1) sell(nil) assert(s.progress.guide==3)
-- Saves from before the tutorial stay without it.
s=M.new(123) act("Starter",true) s.profile.batches={} s.progress.guide=nil reload() wood("NormalHand",1) sell(nil) assert(s.progress.guide==nil)
-- Second line: chairs, larger profit per package than the finished stool, own ids survive saving.
local function line2() fresh(9000) for _,id in {"Base","Shelf","Sand","Assemble","Paint","Pack"} do act(id,true) end end
line2() act("ChairSand","Locked") for _,id in M.chairs do act(id,true) end
for size,want in {Normal={46,58,78,104,130},Large={93,117,157,209,261}} do
 local last=0
 for stop=1,5 do
  s.stock={ChairAssemble=80,ChairPaint=64,ChairPack=40}
  act(size.."Hand",true)
  for i=1,stop do act(M.chairs[i].."Work",true) act("Finish",true,99) act(M.chairs[i].."Collect",true) act("SawWork",false) end
  local b=only() local q=M.quote(b) reload()
  assert(q.value==want[stop] and q.material+q.work==q.value and q.value-q.material>last) last=q.value-q.material
  sell(nil)
 end
end
-- Crew: needs a shelf, blocks the owner's start, works the whole line and stores the result.
fresh(9000) act("HireSaw","Locked") act("Base",true) act("Shelf",true)
act("NormalHand",true) act("Saw",true) act("HireSaw","Busy") act("Finish",true,99) act("HireSaw",true)
act("Collect",true) act("Stow",true) act("NormalHand",true) act("Saw","Crew") assert(M.station(s,"Saw").state=="Crew") act("ShelfPut",true)
local now=1000
-- One round: every crew member takes its next step. Work ends after the station time.
local function crew(rounds)
 local moved=0
 for _=1,rounds do
  for _,id in M.all do
   local plan=M.crewPlan(s,id)
   if not plan then continue end
   if plan.action=="Work" then M.finish(s,id,now)
   elseif plan.batch then assert(M.crewAct(s,id,plan,now),id..plan.action) moved+=1 end
  end
  now+=3
 end
 return moved
end
crew(40) assert(M.find(s,"Shelf","Bausatz") and not M.find(s,"Shelf","Holzpaket"))
fresh(9000) for _,id in {"Base","Shelf","Sand","Assemble","Paint","Pack"} do act(id,true) end
for _,id in M.order do act("Hire"..id,true) end
for _=1,3 do act("LargeHand",true) act("ShelfPut",true) end
for _,kind in {"Screws","Paint","Wrap"} do act(kind.."LargeHand",true) act("ShelfPut",true) end
assert(M.crewPlan(s,"Pack").action=="Take" and M.crewPlan(s,"Sand").reason=="needInput")
crew(400)
local cartons,large=0,0
for _,b in s.profile.batches do if M.stage(b)=="Karton" then cartons+=1 if b.locationId:find("^Shelf") then large+=M.units(b) end end end
assert(cartons==3 and large==6 and s.stock.Assemble==28 and s.stock.Paint==20 and s.stock.Pack==8 and crew(20)==0)
reload() table.insert(out,"crew packed 3 large packages, stock 28 20 8")
-- Two stations share a supply: a large package that fits neither fills both.
line2() for _,id in M.chairs do act(id,true) end s.stock={Pack=30,ChairPack=30}
act("WrapLargeHand",true) act("WrapNormalRack","Stocked") act("PackFill",true) assert(s.stock.Pack==40 and s.stock.ChairPack==40) act("PackFill",false)
-- Two crews for the last package: the first gets it, the second plan is refused.
line2() act("ChairSaw",true) act("HireSaw",true) act("HireChairSaw",true) act("NormalHand",true) act("ShelfPut",true)
local a,b=M.crewPlan(s,"Saw"),M.crewPlan(s,"ChairSaw")
assert(a.batch==b.batch and M.crewAct(s,"ChairSaw",b,0) and not M.crewAct(s,"Saw",a,0) and M.crewPlan(s,"Saw").reason=="needWood")
-- Full shelf: the output waits, after a removal the crew goes on.
fresh(9000) for _,id in {"Base","Shelf","HireSaw"} do act(id,true) end
act("LargeHand",true) act("ShelfPut",true) assert(M.crewAct(s,"Saw",M.crewPlan(s,"Saw"),0) and M.crewAct(s,"Saw",M.crewPlan(s,"Saw"),0))
for _=1,8 do act("LargeHand",true) act("ShelfPut",true) end
assert(M.finish(s,"Saw",99) and M.crewPlan(s,"Saw").reason=="shelfFull")
act("ShelfWood",true) assert(M.crewPlan(s,"Saw").action=="Take") M.crewAct(s,"Saw",M.crewPlan(s,"Saw"),0)
act("ShelfPut",true) assert(M.crewPlan(s,"Saw").action=="Return") M.crewAct(s,"Saw",M.crewPlan(s,"Saw"),0)
act("Shelf2",true) assert(M.crewPlan(s,"Saw").action=="Take" and M.capacity(s,"Shelf")==32) reload()
-- Vehicles: capacity 2, 6 and 12 units, each keeps its own load.
fresh(9000) act("Pickup","Locked") act("Yard",true) act("Pickup",true) act("Van",true)
for name,n in {Quad=1,Pickup=3,Van=6} do
 s.vehicle=name for _=1,n do act("Market",true) end act("Market","Full") act("NormalRack","Full")
 assert(M.used(s,"Rack")==2*n)
end
reload() s.vehicle="Pickup" assert(M.used(s,"Rack")==6) act("Take",true) assert(M.used(s,"Rack")==4)
table.insert(out,"crew, race, full shelf, vehicles ok")
-- Random play. After every step the owner can pay for wood or owns goods, and all of it can be sold.
local ids={"Starter","Finish","Finish","Finish","Stow","Take","Dealer","Dealer","ShelfPut","Saw","Collect","ChairSawCollect","ChairSawWork","Nope"}
for id in M.prices do table.insert(ids,id) end
for id in M.orders do table.insert(ids,id) end
for _,id in {"Wood","Cut","Sanded","Raw","Painted","Packed","ChairCut","ChairSanded","ChairRaw","ChairPainted","ChairPacked","TablePacked","Screws","Paint","Wrap","Pallet"} do table.insert(ids,"Shelf"..id) end
for _,id in {"FeedPut","Unload","PalletLoad","PalletTake","LineSwitch"} do table.insert(ids,id) end
for _,id in M.fillers do table.insert(ids,id.."Fill") end
for i=2,10 do for _,verb in {"Work","Collect","Fill"} do table.insert(ids,M.all[i]..verb) end end
local free={"Finish","AssembleFill","PaintFill","PackFill","Dealer","Collect","SandCollect","AssembleCollect","PaintCollect","PackCollect","Saw","Stow"}
for _,id in M.chairs do for _,verb in {"Collect","Fill"} do table.insert(free,id..verb) end end
for _,id in {"PalletTake","PalletLoad"} do table.insert(free,id) end
for _,id in M.fillers do table.insert(free,id.."Fill") end
for _,id in ids do if id:sub(1,5)=="Shelf" and id~="Shelf" and id~="Shelf2" and id~="ShelfPut" then table.insert(free,id) end end
local function goods(p) local n=0 for _,b in p.batches do if M.quote(b) then n+=1 end end return n end
local function liquidate(from)
 local c=table.clone(from) c.progress=table.clone(from.progress) c.built=table.clone(from.built) c.due=table.clone(from.due)
 for _=1,1500 do
  if not next(c.profile.batches) then break end
  local moved=false
  for _,name in M.vehicles do
   c.vehicle=if name=="Quad" or c.built[name] then name else c.vehicle
   if moved then break end
   for _,id in free do if M.act(c,123,id,math.huge) then moved=true break end end
  end
  moved=M.line(c,math.huge) or moved
  for _,id in M.all do
   local plan=M.crewPlan(c,id)
   if plan and plan.action=="Work" then moved=M.finish(c,id,math.huge) or moved
   elseif plan and plan.batch then moved=M.crewAct(c,id,plan,0) or moved end
  end
  if not moved then break end
 end
 -- What may stay: goods waiting in the line and packed pallets for a full magazine.
 for _,b in c.profile.batches do
  assert(M.stage(b)=="Leerpalette" or b.locationId:find("^Table") or b.locationId:find("^Feed") or b.locationId:find("^PalletIn"),"stuck "..b.id.." "..b.locationId)
 end
 assert(c.profile.money>=30 and (M.act(c,123,"NormalHand",0) or M.act(c,123,"NormalRack",0)),"broke")
end
local random=Random.new(20261222)
local steps,done,low,rescues,packed,crewed,lines=0,0,math.huge,0,0,0,0
local http=game:GetService("HttpService")
for run=1,240 do
 s=M.new(123)
 -- Every third run has permanent perks from an earlier restart.
 if run%3==0 then
  local perks={} for id in M.perks do perks[id]=random:NextInteger(1,3) end
  s.progress.rebirth={run=1,gems=0,perks=perks,goals={}}
 end
 M.act(s,123,"Starter",0)
 -- Every second run starts with all stations and little or much money left.
 if run%2==0 then
  s.profile.money=5000
  for _,id in {"Sand","Assemble","Paint","Pack","Base","Shelf"} do M.act(s,123,id,0) end
  if run%6==0 then for _,id in M.chairs do M.act(s,123,id,0) end for _,id in M.all do M.act(s,123,"Hire"..id,0) end end
  s.profile.money=random:NextInteger(60,if run%4==0 then 120 else 1500)
 end
 -- Every sixth run owns the automatic line and the truck.
 local lined=run%6==3
 if lined then
  s.profile.money=20000
  for _,id in {"Base","Left","Right","Front","Back","Roof","Shelf","Yard","Pickup","Van","Truck"} do M.act(s,123,id,0) end
  for _,id in M.auto do M.act(s,123,id,0) end
  if run%12==3 then
   for _,id in {"PalletIn","Sand","Assemble","Paint","Pack"} do M.act(s,123,id,0) end
   for _,id in M.chairs do M.act(s,123,id,0) end
   for _,id in {"TableLink","HireSaw","HireSand","HireAssemble","HirePaint","HirePack"} do assert(M.act(s,123,id,0)) end
  end
  s.profile.money=random:NextInteger(60,1500)
 end
 local now=0
 for step=1,400 do
  if lined then
   s.vehicle=M.vehicles[random:NextInteger(1,4)]
   local cash,count2=s.profile.money,goods(s.profile)
   if M.line(s,now) then lines+=1 end
   assert(s.profile.money==cash and goods(s.profile)==count2,"line keeps goods")
  end
  now+=random:NextInteger(0,9)
  -- Two of three runs mostly follow the stations, so late stages occur often enough.
  local id=ids[random:NextInteger(1,#ids)]
  if lined and random:NextInteger(1,3)==1 then id=({"LargeHand","FeedPut","FeedPut","Unload","WoodPallet","PalletLoad","PalletTake","ScrewsMarket","PaintMarket","WrapMarket","TableAssembleFill","TablePaintFill","TablePackFill","Dealer"})[random:NextInteger(1,14)] end
  if run%3>0 and random:NextInteger(1,4)>1 then
   local at=M.all[random:NextInteger(1,if s.built.ChairPack then 10 else 5)]
   local st=M.station(s,at)
   if M.running(s) then id="Finish"
   elseif st and st.action then id=st.action
   elseif st and st.state=="NeedSupply" then id=M.stations[at].supply..(if random:NextInteger(1,2)==1 then "NormalHand" else "NormalRack") end
  end
  local p,stock,money=s.profile,s.stock,s.profile.money
  local n=goods(p)
  local learning=select(2,M.lesson(s))
  s.gift=nil
  local ok,_,paid,extra=M.act(s,123,id,now)
  steps+=1
  -- The crew acts between the steps of the owner.
  local member=M.all[random:NextInteger(1,10)]
  if ok then
   done+=1
   assert(s.profile.revision==p.revision+(if id=="WoodPallet" then 12 elseif id=="TablePack" or learning and (id=="Assemble" or id=="Paint" or id=="Pack") then 2 else 1))
   local delta=if M.prices[id] then -M.prices[id] elseif M.orders[id] then -M.orders[id].price else (paid or 0)+(extra or 0)
   assert(s.profile.money==money+delta,"ledger "..id)
   local change=if id=="Dealer" then (if s.gift then 0 else -1) elseif M.orders[id] and not M.orders[id].supply then M.orders[id].count or 1 else 0
   assert(goods(s.profile)==n+change,"goods "..id)
   if paid==97 or paid==195 or paid==130 or paid==261 then packed+=1 end
  else assert(p==s.profile and stock==s.stock) end
  for _=1,2 do
   local plan=M.crewPlan(s,member)
   if plan and plan.action=="Work" then M.finish(s,member,now)
   elseif plan and plan.batch then
    local cash,count2=s.profile.money,goods(s.profile)
    assert(M.crewAct(s,member,plan,now),"crew "..member..plan.action) crewed+=1
    assert(s.profile.money==cash and goods(s.profile)==count2)
   end
  end
  assert(s.profile.money>=30 or goods(s.profile)>0,"insolvent after "..id)
  for station,k in s.stock do assert(k>=0 and k<=M.fills[station].limit) end
  low=math.min(low,s.profile.money)
  if step%20==0 then
   liquidate(s) rescues+=1
   local saved=http:JSONEncode(M.pack(s))
   local loaded=Profiles.load(123,function() return http:JSONDecode(saved) end)
   assert(loaded.ok,loaded.code)
   local again=assert(M.unpack(loaded.data,now))
   assert(again.count==s.count and M.running(again)==M.running(s) and again.profile.money==s.profile.money)
   for station,k in s.stock do assert((again.stock[station] or 0)==k) end
   for key,b in s.profile.batches do assert(M.stage(again.profile.batches[key])==M.stage(b) and again.profile.batches[key].locationId==b.locationId) end
   s=again
  end
 end
 if run%4==0 then task.wait() end
end
assert(packed>0)
table.insert(out,("random runs 240, steps %d, successful %d, lowest money %d, liquidations %d, packed sales %d, crew steps %d, line steps %d"):format(steps,done,low,rescues,packed,crewed,lines))
return table.concat(out,"\n").."\nPASS"

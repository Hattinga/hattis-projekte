-- Studio Edit: estimated playtime of every run (QA-01). Prices, needs, values and speeds come from the game code, trips from measured drives (WM02H, R001).
-- A model, no recording: the player buys the cheapest open purchase first, drives all the time and loses SLACK on looking around.
assert(game:GetService("RunService"):IsStudio() and not game:GetService("RunService"):IsRunning())
local function fresher(o) local c=o:Clone() c.Name="QA_"..o.Name c.Parent=o.Parent local ok,m=pcall(require,c) c:Destroy() assert(ok,m) return m end
local M=fresher(game.ServerScriptService.WM02Game.Economy)
local SLACK=1.35
local LOOP,DEALER=165,105 -- seconds: dealer and hardware store in one tour, dealer only (goods come by truck)
-- Assumption since F1, not measured: the quad runs 70 instead of 48 studs/s, so light vehicles need 30 % less time than in WM02H, trucks 20 % less.
local LIGHT,HEAVY=.7,.8
local HAND,PALLET=6,18 -- one large package by hand, one pallet by truck
local CARRY={Quad=2,Pickup=6,Van=12,Truck=24,TruckBig=72}
local names={"Table","Closet","Vitrine","Dresser","Sofa","Bed"}
local function rate(s) -- dollars per second, and what limits it
 local cars={"Quad"} for _,v in {"Pickup","Van","Truck","TruckBig"} do if s.built[v] then table.insert(cars,v) end end
 local car=cars[#cars] local cap=CARRY[car]
 local pallets=car=="Truck" or car=="TruckBig"
 local trip=((s.built.DriverTruck or s.built.OrderDesk) and DEALER or LOOP)*(if pallets then HEAVY else LIGHT)+(if pallets then 2*PALLET*cap/24 else 2*HAND*cap/2)
 local offers={}
 local function offer(id,stage,seconds) local q=M.quote({id=id,stage=stage},s) table.insert(offers,{gain=q.work/2,speed=2/seconds}) end
 for _,n in names do
  if s.built[n.."Pack"] then
   local slow=0 for _,p in {"Saw","Sand","Assemble","Paint","Pack"} do slow=math.max(slow,M.seconds(s,n..p)) end
   local fine=s.built[n.."Lux"] offer("Large"..n..(if fine then "luxe1" else "sanded1"),if fine then "Karton" else "Karton",slow)
  end
 end
 local own=0 -- hand work costs the time of the player
 local function hand(list,kind,last)
  local all,time,step=true,0,0 local done
  for i,id in list do if id=="Saw" or s.built[id] then done=i time+=M.seconds(s,id)+3 step=math.max(step,M.seconds(s,id)+6) if not M.hired(s,id) then all=false end else break end end
  if not done then return end
  local stage=M.stations[list[done]].to local id="Large"..kind.."1"
  if stage=="StuhlGeschliffen" then id="LargeChairsanded1" elseif stage=="Geschliffen" then id="LargeSanded1" end
  local raw=({Bausatz="Bausatz",Geschliffen="Bausatz",Rohhocker="Rohhocker",Fertig="Fertig",Karton="Karton",StuhlBausatz="Bausatz",StuhlGeschliffen="Bausatz",Rohstuhl="Rohhocker",StuhlFertig="Fertig",StuhlKarton="Karton"})[stage]
  local q=M.quote({id=id,stage=raw},s)
  if all then table.insert(offers,{gain=q.work/2,speed=2/step}) else table.insert(offers,{gain=q.work/2,speed=2/time,own=time/2}) end
 end
 hand(M.order,"","Pack") hand(M.chairs,"Chair","ChairPack")
 table.sort(offers,function(a,b) return a.gain>b.gain end)
 local units,profit,time=0,0,trip
 for _,o in offers do
  if units>=cap then break end
  local n=if o.own then cap-units else math.min(cap-units,o.speed*trip)
  if o.own then own+=n*o.own end
  units+=n profit+=n*o.gain
 end
 local r=profit/(trip+own)/SLACK
 if s.built.HireCashier and s.built.HireHandout and s.built.HireStocker then
  local sum,n=0,0
  for i,kind in M.shows do if s.built["KShow"..i] then n+=1 s.prices[kind]=3 local fine=M.luxuryOf[kind] and s.built[kind.."Lux"] local stage=if fine then M.luxuryOf[kind] else M.cartons[kind]
   sum+=M.marketPrice(s,kind,stage)-M.quote({id="Normal"..(if fine then kind.."luxe1" else (if kind=="Stool" then "" else kind).."1"),stage="Karton"},s).material end end
  r+=sum/n*.85/12
 end
 return r,car,units/cap
end
local out={}
-- First purchases of a new player, played with the real rules (F1): the tutorial with its single pad, the starter wood and the bonuses, then the cheapest pad first.
-- Driving is the mean of the six plots in WM02H. D: plot to dealer, K: plot to hardware store, DK: between the shops (the old tour minus the other two).
local function opening(f,want)
 local D,K,DK=51.2*f,45.7*f,68*f
 local WALK,BUY,LOAD,SHOP=3,4,6,14
 local s=M.new(1) local t,log,sales=0,{},{}
 local function wait(n) t+=n*SLACK end
 local function act(id,now) local ok,why=M.act(s,1,id,now or 0) return ok,why end
 local function money() return s.profile.money end
 local function wood() return M.find(s,"Hand","Holzpaket") or M.find(s,"Rack","Holzpaket") end
 local function buy()
  while #log<want do
   local id,teaching=M.lesson(s)
   if not teaching then for k in M.prices do if M.available(s,k) and (not id or M.prices[k]<M.prices[id] or M.prices[k]==M.prices[id] and k<id) then id=k end end end
   if not id or not M.affordable(s,M.prices[id]) or not teaching and money()-M.prices[id]<80 then return end
   assert(act(id)) wait(BUY) table.insert(log,{id=id,at=t,left=money(),price=M.prices[id]})
  end
 end
 local function shop()
  for i=2,5 do local id=M.order[i] local kind=M.stations[id].supply
   if kind and s.built[id] and M.supplied(s,kind)<4 and money()>=M.supplies[kind].price[1]+30 then act(kind.."NormalHand") end end
  if not wood() then if not act("Market") then assert(act("NormalRack")) end end
  wait(SHOP)
 end
 assert(act("Starter")) wait(3)
 local chain={"Saw","Sand","Assemble","Paint","Pack"}
 for round=1,40 do
  buy() if #log>=want then break end
  if not wood() then wait(K) shop() wait(K) end
  for _,id in chain do
   if id~="Saw" and not s.built[id] then break end
   for _=1,3 do local r=M.station(s,id) if r and r.state=="Fill" then act(id.."Fill") end end
   local r=M.station(s,id)
   if r.state=="NeedSupply" then
    wait(K) act(M.stations[id].supply.."NormalHand") if not M.find(s,"Hand",M.supplies[M.stations[id].supply].stage) then act(M.stations[id].supply.."NormalRack") end
    wait(SHOP+K) act(id.."Fill") r=M.station(s,id)
   end
   if r.state~="Work" then break end
   assert(act(r.action)) wait(WALK) t+=M.seconds(s,id) assert(act("Finish",1e9)) assert(act(id=="Saw" and "Collect" or id.."Collect"))
  end
  while M.find(s,"Hand") and act("Stow") do end wait(LOAD)
  wait(D)
  while true do local b=M.sale(s) if not b or M.stage(b)=="Holzpaket" then break end assert(act("Dealer")) end
  table.insert(sales,t)
  if wood() then wait(D) else wait(DK) shop() wait(K) end
 end
 return log,sales
end
do
 local log,sales=opening(LIGHT,15)
 table.insert(out,"first purchases: time, wait, price, money left")
 local last=0
 for i,r in log do table.insert(out,("%2d %-9s %2d:%02d +%d:%02d $%d ($%d)"):format(i,r.id,r.at//60,r.at%60,(r.at-last)//60,(r.at-last)%60,r.price,r.left)) last=r.at end
 for i,v in sales do sales[i]=("%d:%02d"):format(v//60,v%60) end
 table.insert(out,"sales at "..table.concat(sales,", "))
end
-- Second pass: two hours a day, every daily and weekly target claimed, every twentieth carton a masterpiece.
for _,extra in {false,true} do
table.insert(out,if extra then "with target gems and masterpieces" else "restart gems only")
local s=M.new(123) s.started=true
local total=0
for run=0,5 do
 local time,log=0,{} s.started=true s.profile.money=100
 local longest,what=0,""
 while true do
  local pick for id in M.prices do if M.available(s,id) and (not pick or M.prices[id]<M.prices[pick] or M.prices[id]==M.prices[pick] and id<pick) then pick=id end end
  if not pick then break end
  local r=rate(s)*(if extra then 1.025 else 1) local wait=math.max(0,M.prices[pick]-s.profile.money)/r
  if wait>longest then longest,what=wait,pick end
  time+=wait s.profile.money=math.max(s.profile.money,M.prices[pick])-M.prices[pick] s.built[pick]=true s.count+=1
 end
 local r,car,full=rate(s) local built=time local need=M.runs[run]
 if need then time+=math.max(0,need.money-s.profile.money)/r end
 total+=time
 table.insert(out,("run %d: built %.1f h, restart %.1f h, sum %.1f h | $%d/h with %s %d%% full | longest wait %.0f min %s"):format(run,built/3600,time/3600,total/3600,r*3600,car,full*100,longest/60,what))
 if need then
  local rb=table.clone(M.legacy(s)) rb.run=run+1 rb.gems+=need.gems+(if extra and run>0 then math.floor(time/7200)*3*M.targetGems.Day[run]+math.floor(time/50400)*3*M.targetGems.Week[run] else 0) rb.goals={} s=M.new(123) s.progress.rebirth=rb s.started=true
  local more=true while more do more=false for _,id in {"Sale","Crew","Hands","Start"} do local lv=(M.legacy(s).perks[id] or 0)+1 if M.perks[id].cost[lv] and M.perk(s,123,id,lv) then more=true end end end
 end
 task.wait()
end
end
return table.concat(out,"\n")

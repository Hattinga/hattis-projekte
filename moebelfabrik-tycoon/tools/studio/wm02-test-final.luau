-- Studio Edit: reorders, top level, luxury finish, villa, targets and ranking figures (R5-01, T12). No world or datastore changes.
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
-- Everything the run offers, bought in the order the needs allow. leave keeps some purchases closed.
local function full(run,leave)
 now=0 s=M.new(123) s.progress.rebirth={run=run,gems=0,perks={},goals={}}
 act("Starter",true) s.profile.batches={} s.profile.money=50000000
 local left=true
 while left do left=false for id in M.prices do if not (leave and leave[id]) and M.available(s,id) then local ok,why=M.act(s,123,id,now) assert(ok,id.." "..tostring(why)) left=true end end end
end
local function fill() for id,f in M.fills do if s.built[f.part] then s.stock[id]=f.limit end end s.profile.revision+=100 end
local function units() local k=0 for _,b in s.profile.batches do k+=M.units(b) end return k end
local serial=0
local function put(kind,size,place,luxury)
 serial+=1
 local wood=kind=="Wood"
 local id=size..(if wood then "" else kind..(if luxury then "luxe" else "sanded"))..tostring(500000+serial)
 s.profile.batches[id]=State.newBatch(id,123,if wood then "Holzpaket" else "Karton",place)
 return id
end
local function broken(change) local d=http:JSONDecode(http:JSONEncode(M.pack(s))) change(d) local r=Profiles.load(123,function() return d end) return not r.ok or M.unpack(r.data,0)==nil end
-- Purchases: closed in the fourth run, all reachable in the last one, no further restart.
full(4) for _,id in {"AutoOrder","TableMax","TableLux","VBase","Statue"} do act(id,"Locked") end check("complete fourth run",s.count==M.totalOf(s))
local old=s.count s.built.AutoOrder=true check("too early is refused",M.unpack(M.pack(s),0)==nil)
full(5) local cost=0 for id in s.built do cost+=M.prices[id] end check("complete last run",s.count==M.totalOf(s) and s.count==old+19)
check("no restart",M.restart(s)==nil and select(2,M.rebirth(s,123,5))=="Missing") reload()
table.insert(out,("last run: %d purchases, $%d"):format(s.count,cost))
-- Top level and finish of every line: time, packaging, value, statistics.
for _,L in M.lines do
 for _,id in L.ids do check(id,math.abs(M.seconds(s,id)-M.stations[id].fast*.65)<1e-6) end
 check("half the supplies, twice the packaging",M.uses(s,L.last)==M.stations[L.last].uses and M.uses(s,L.ids[3])==M.stations[L.ids[3]].uses/2)
end
s.vehicle="Quad" s.profile.batches={} fill()
local life=(s.progress.life or {}).produced or 0
local wraps={} for _,L in M.lines do wraps[L.kind]=s.stock[L.last] act("LargeHand",true) act(L.name.."FeedPut",true) end
for _=1,150 do now+=1 M.line(s,now) if now%50==0 then reload() end end
local fine=0
for _,L in M.lines do
 check("packaging "..L.kind,wraps[L.kind]-s.stock[L.last]==2*M.stations[L.last].uses)
 for _,b in s.profile.batches do if M.stage(b)==M.luxuryOf[L.kind] then fine+=1 end end
end
check("six luxury cartons",fine==6 and units()==12 and s.progress.life.produced==life+12) reload()
for kind,stage in M.luxuryOf do
 local plain=M.quote({id="Large"..kind.."sanded1",stage="Karton"}) local best=M.quote({id="Large"..kind.."luxe1",stage="Karton"})
 check("worth it "..kind,best.value>=plain.value*1.59 and best.work>plain.work and M.stage({id="Large"..kind.."luxe1",stage="Karton"})==stage)
end
check("luxury only as carton",broken(function(d) for _,b in d.state.batches do if b.id:find("luxe") then b.stage="Fertig" end end end))
-- Dealer, hand shelf and market take luxury furniture.
s.profile.batches={} put("Sofa","Large","Hand",true) act("ShelfPut",true) check("shelf",table.find(select(3,M.shelf(s)),"ShelfSofaLux")~=nil) act("ShelfSofaLux",true) act("Stow",true)
local cash,sold=s.profile.money,s.progress.stats.SofaSold or 0 local before=s.progress.life.sold or 0 act("Dealer",true) check("dealer",s.profile.money-cash==1088 and s.progress.stats.SofaSold==sold+1 and s.progress.life.sold==before+1)
put("Sofa","Normal","KShelf1_1") put("Sofa","Normal","KShelf1_2",true) local what,stage=M.marketDecide(s,1,0) check("luxury first",what=="Buy" and stage=="SofaLuxusKarton")
what,stage=M.marketDecide(s,1,0) check("then the normal one",what=="Buy" and stage=="SofaKarton") check("then nothing",M.marketDecide(s,1,0)=="Empty")
M.marketCall(s,"KTill","SofaLuxusKarton") cash=s.profile.money act("MarketPay",true) check("luxury price",s.profile.money-cash==math.floor(544*1.15+.5) and M.marketStock(s,"SofaLuxusKarton")==0 and M.marketStock(s,"SofaKarton")==1) M.marketCancel(s,"SofaKarton")
s.profile.batches={} put("Vitrine","Large","Store1_1",true) local plan=M.staffPlan(s,"Stocker") check("helper takes luxury",plan.batch~=nil and M.staffAct(s,plan,"Stocker")) reload()
s.profile.batches={} put("Sofa","Large","SofaBelt2",true) put("Vitrine","Large","VitrineBelt2",true) fill() for _=1,60 do now+=1 M.line(s,now) end check("palletizer",M.used(s,"MixOut")==4 and select(2,M.mixed(s))==100) reload()
-- Masterpieces: every twentieth carton, only when packed, half as much again, counted on sale, a gem for the first of a kind.
do
 local first,other="07",7
 check("the mark decides",M.master({id="Normal"..first,stage="Karton"}) and not M.master({id="Normal"..other,stage="Karton"}) and not M.master({id="Normal100",stage="Karton"}))
 check("only packed",not M.master({id="Normal"..first,stage="Fertig"}) and not M.master({id="Normal"..first,stage="Holzpaket"}))
 -- 60 cartons, by hand, on a line with luxury finish and with a new join after every one: exactly number 20, 40 and 60.
 full(5)
 local hits={}
 s.progress.life=nil
 for k=1,60 do
  s.profile.batches={} fill()
  local size=if k%3==0 then "Large" else "Normal"
  local slot
  if k%2==1 then
   local id=size.."Sanded"..700000+k
   s.profile.batches[id]=State.newBatch(id,123,"Fertig","PackWork") s.due.Pack=now
   check("pack by hand",M.finish(s,"Pack",now)) slot="PackOut"
  else
   local id=size.."Sofasanded"..700000+k
   s.profile.batches[id]=State.newBatch(id,123,"Fertig","SofaPackWork") s.due.SofaPackWork=now
   check("pack on the line",M.line(s,now)) slot="SofaPackOut"
  end
  local b=M.at(s,slot) check("carton "..k,b~=nil and M.cartonKind[M.stage(b)]~=nil and M.units(b)==(if size=="Large" then 2 else 1))
  if M.master(b) then table.insert(hits,k) end
  check("count "..k,s.progress.life.packed==k and M.toMaster(s)==k%20)
  local was=M.master(b) reload() check("same after join "..k,M.master(M.at(s,slot))==was)
 end
 check("exactly every twentieth",table.concat(hits,",")=="20,40,60") table.insert(out,"masterpieces at carton "..table.concat(hits,","))
 -- A save from before the count: cartons keep the old result, once.
 do
  s.profile.batches={} local old={}
  for n=1,16 do local id="NormalSanded"..n+300 old[n]=Random.new(n+300):NextInteger(1,20)==1 s.profile.batches[id]=State.newBatch(id,123,"Karton","Shelf"..(n+1)//2 .."_"..2-n%2) end
  local lucky=1 while Random.new(lucky):NextInteger(1,20)~=1 do lucky+=1 end
  s.profile.batches.NormalSanded301=nil local id="NormalSanded"..lucky s.profile.batches[id]=State.newBatch(id,123,"Karton","Shelf1_1")
  s.progress.life={produced=500,sold=3} reload()
  check("old result kept",M.master(M.at(s,"Shelf1_1")) and s.progress.life.packed==1 and s.progress.life.produced==500)
  for n=2,16 do check("old carton "..n,M.master(M.at(s,"Shelf"..(n+1)//2 .."_"..2-n%2))==old[n]) end
  local ids={} for i in s.profile.batches do ids[i]=true end reload() for i in s.profile.batches do check("only once",ids[i]) end
 end
 full(5) s.profile.batches={}
 local function lay(id,place) s.profile.batches[id]=State.newBatch(id,123,"Karton",place) end
 local plain=M.quote({id="LargeSofaluxe"..other,stage="Karton"},s).value
 lay("LargeSofaluxe"..first,"Hand") local gems,cash=M.legacy(s).gems,s.profile.money
 act("Stow",true) act("Dealer",true) check("dealer pays half more",s.profile.money-cash==math.floor(plain*1.5+.5))
 check("first one brings a gem",M.legacy(s).gems==gems+1 and s.progress.life.MasterSofa==1 and s.found=="Sofa") s.found=nil reload()
 check("saved",s.progress.life.MasterSofa==1 and M.legacy(s).gems==gems+1)
 lay("LargeSofasanded"..first,"KShelf1_1")
 for i=1,2 do
  M.marketCall(s,"KTill","SofaKarton") cash=s.profile.money act("MarketPay",true)
  check("market pays half more",s.profile.money-cash==math.floor(M.marketPrice(s,"Sofa","SofaKarton")*1.5+.5) and s.progress.life.MasterSofa==1+i)
 end
 check("no second gem",M.legacy(s).gems==gems+1)
 lay("LargeSofaluxe"..other,"Hand") act("Stow",true) s.found=nil act("Dealer",true) check("plain one",s.found==nil and s.progress.life.MasterSofa==3)
 check("bad count",broken(function(d) d.progress.life.MasterNope=1 end)) reload()
end
-- Friends on the server: five percent each, three at most, on top of the perk, never saved.
do
 full(5) local b={id="LargeSofaluxe9",stage="Karton"} local plain=M.quote(b).value
 for n,want in {[0]=0,5,10,15,15,15} do s.mates=n local q=M.quote(b,s) check("friends "..n,q.value==math.floor(plain*(100+want)/100+.5) and q.material+q.work==q.value) end
 local rb=table.clone(M.legacy(s)) rb.perks={Sale=2} s.progress.rebirth=rb s.mates=1 check("adds to the perk",M.quote(b,s).value==math.floor(plain*1.15+.5))
 reload() check("not saved",s.mates==nil)
end
-- First steps for the funnel: every step is reached once and in order.
do
 now=0 s=M.new(123) check("step joined",M.step(s)==1) act("Starter",true) check("step kit",M.step(s)==2)
 check("kit holds wood",M.used(s,"Hand")==2 and s.profile.money==100)
 act("Saw",true) check("step still kit",M.step(s)==2) now+=60 assert(M.act(s,123,"Finish",now)) check("step boards",M.step(s)==3)
 s.profile.batches={} s.progress.life={sold=1} check("step sale",M.step(s)==4) s.built.Sand=true check("step sanding",M.step(s)==5) s.progress.life=nil
 full(0,{ChairSaw=true}) check("step stations",M.step(s)==6) full(0) check("step complete",M.step(s)==8) full(1) check("step restart",M.step(s)==9 and #M.steps==9)
end
-- Reorders: below the minimum, never twice, nothing without room or money.
full(5) s.profile.batches={} fill() act("AutoWood7","Invalid") act("AutoSet4","Invalid") act("AutoNope1","Invalid")
check("off",select(2,M.autoPlan(s,"Wood"))=="Off" and not M.autoStep(s,now)) act("AutoWood2",true) reload() check("saved",s.auto.Wood==2)
check("own truck first",M.autoPlan(s,"Wood")=="Fetch") cash=s.profile.money check("ordered",M.autoStep(s,now) and M.used(s,"Fetch")==72 and cash-s.profile.money==1640)
for _=1,20 do check("no second order",not M.autoStep(s,now) and select(2,M.autoPlan(s,"Wood"))=="OnTheWay") end reload() check("not after loading",not M.autoStep(s,now) and units()==72)
s.profile.batches={} s.trips={} for i=1,24 do put("Wood","Large","Store"..i.."_1") end check("enough",select(2,M.autoPlan(s,"Wood"))=="Enough" and not M.autoStep(s,now))
s.profile.batches[next(s.profile.batches)]=nil check("a started pallet still counts",select(2,M.autoPlan(s,"Wood"))=="Enough")
s.profile.batches={} for i=1,144 do put("Sofa","Large","Store"..i.."_1") end cash=s.profile.money local k=units() check("full storage",select(2,M.autoPlan(s,"Wood"))=="StoreFull" and not M.autoStep(s,now) and s.profile.money==cash and units()==k)
for i=1,12 do for key,b in s.profile.batches do if b.locationId=="Store"..i.."_1" then s.profile.batches[key]=nil end end end local way,order=M.autoPlan(s,"Wood") check("one place, one pallet",way=="Fetch" and order=="Wood1")
s.profile.batches={} s.profile.money=5575 check("no money",select(2,M.autoPlan(s,"Wood"))=="Cash" and not M.autoStep(s,now) and s.profile.money==5575 and units()==0) s.profile.money=5576 check("one pallet leaves the rest",M.autoStep(s,now) and s.profile.money==5000)
s.trips={} s.profile.batches={} s.stock={} s.profile.money=900000 check("order by hand",select(1,M.act(s,123,"OrderFetchSet",now))) way,order=M.autoPlan(s,"Wood") check("store steps in",way=="Deliver" and order=="Wood3")
act("AutoWood0",true) check("switched off",s.auto.Wood==nil) reload()
s.trips={} s.profile.batches={} fill() act("AutoSet2",true) check("supplies enough",select(2,M.autoPlan(s,"Set"))=="Enough")
for id,f in M.fills do if f.supply=="Wrap" then s.stock[id]=0 end end way,order=M.autoPlan(s,"Set") check("the scarce one only",way=="Fetch" and order=="Wrap") cash=s.profile.money check("wrap",M.autoStep(s,now) and cash-s.profile.money==432 and not M.autoStep(s,now) and select(2,M.autoPlan(s,"Set"))=="OnTheWay") reload()
check("two entries",broken(function(d) d.progress.yard.built["Auto.Set.1"]=true end)) check("too high",broken(function(d) d.progress.yard.built["Auto.Wood.9"]=true end)) check("without the purchase",broken(function(d) d.progress.yard.built.AutoOrder=nil end))
-- The whole circle: reorder, delivery, forklift, line and stock again. Goods only appear against money.
full(5,{Palletizer=true}) s.profile.batches={} s.profile.money=300000 for id,f in M.fills do s.stock[id]=if f.supply=="Pallet" then 5 else 0 end act("AutoWood3",true) act("AutoSet3",true)
local paid,orders,most=0,0,0
for _=1,1800 do
 now+=1 cash=s.profile.money k=units()
 if now%5==0 then
  local a,b=M.autoPlan(s,"Wood") local first=if a then M.orderPrice(a,b) else 0
  if M.autoStep(s,now) then orders+=1 paid+=cash-s.profile.money check("paid goods",units()>k and s.profile.money<=cash-first and s.profile.money>=M.AUTO_CASH) else check("free of charge",s.profile.money==cash and units()==k) end
 end
 for id,f in M.fills do if f.supply=="Pallet" then s.stock[id]=5 end end -- goods leave at once below, so every carton would use up a pallet
 M.tripStep(s,now,true) M.line(s,now)
 if now%8==0 then local p=M.storePlan(s,nil) if p then M.storeAct(s,p,nil) end end
 for id in M.porters do if now%6==0 and M.hired(s,id) then local p=M.porterPlan(s,id) if p and p.batch then M.porterAct(s,p,id) end end end
 for key,b in s.profile.batches do if b.locationId:find("Out%d") or b.locationId:find("^Store") and M.stage(b)~="Holzpaket" then s.profile.batches[key]=nil end end
 most=math.max(most,M.woodPallets(s)) if now%300==0 then reload() task.wait() end
end
check(("circle ran %d orders, %d made"):format(orders,s.progress.life.produced or 0),orders>=8 and (s.progress.life.produced or 0)>150 and most<=8)
table.insert(out,("30 minutes alone: %d orders for $%d, %d pieces made"):format(orders,paid,s.progress.life.produced))
-- Targets: start values, once each, new day and week, clock backwards.
full(5) s.progress.life={sold=40,produced=9,revenue=1000} local day=20444*86400+100
check("starts",M.targetStep(s,day) and not M.targetStep(s,day+500)) local r=M.target(s,"Day",1) check("from zero",r.have==0 and r.want==100 and not r.done) act("ClaimDay1","Wait") act("ClaimDay4","Invalid") act("ClaimYear1","Invalid")
s.progress.life={sold=139,produced=9,revenue=1000} act("ClaimDay1","Wait") s.progress.life={sold=140,produced=2509,revenue=1000} act("ClaimDay1",true) act("ClaimDay1","Repeated") check("one gem",M.legacy(s).gems==1) reload() act("ClaimDay1","Repeated")
act("ClaimDay2",true) act("ClaimWeek2",true) act("ClaimWeek2","Repeated") act("ClaimWeek1","Wait") check("seven gems",M.legacy(s).gems==7)
check("clock back",not M.targetStep(s,day-90000)) check("next day",M.targetStep(s,day+86400)) check("day new, week kept",not M.target(s,"Day",1).done and M.target(s,"Day",1).have==0 and M.target(s,"Week",2).done) reload()
local monday=0 for d=1,8 do if M.targetStep(s,day+86400*(d+1)) and not M.target(s,"Week",2).done and monday==0 then monday=(day//86400+d+1+3)%7 check("week starts on Monday",monday==0) monday=1 end end check("a new week",monday==1)
full(0) check("not in the first run",not M.targetStep(s,day) and M.target(s,"Day",1)==nil) act("ClaimDay1","Locked")
local last={0,0,0} for run=1,5 do
 full(run) s.progress.life={sold=5,produced=5,revenue=5} s.progress.targets=nil check("targets of run "..run,M.targetStep(s,day))
 for i=1,3 do local d,w=M.target(s,"Day",i),M.target(s,"Week",i) check("goal grows",d.want>last[i] and w.want==d.want*5 and d.gems==1 and w.gems==(if run==5 then 5 else 2)) last[i]=d.want end
 if run<5 then s.progress.life={sold=5+last[1],produced=5,revenue=5} local gems=M.legacy(s).gems act("ClaimDay1",true) act("ClaimDay1","Repeated") act("ClaimWeek1","Wait") check("gem in run "..run,M.legacy(s).gems==gems+1) end
 reload()
end
full(5) M.targetStep(s,day) check("bad bits",broken(function(d) d.progress.targets.dDone=8 end)) check("bad field",broken(function(d) d.progress.targets.x=1 end)) check("bad life",broken(function(d) d.progress.life={sold=-1} end)) check("half a period",broken(function(d) d.progress.targets.w=nil end))
-- Ranking figures survive a restart where they should.
local w=M.scores(s) check("wealth",w.Wealth==50000000) full(4) s.progress.life={revenue=77,produced=5,sold=2} s.progress.rebirth.goals={BettKarton=true,KommodeKarton=true,MarketSale=true} s.profile.batches={}
check("last restart",M.rebirth(s,123,4)) w=M.scores(s) check("after it",w.Revenue==77 and w.Produced==5 and w.Wealth==100 and M.legacy(s).run==5) reload() check("saved totals",M.scores(s).Revenue==77)
-- The perks go up to level five.
s.progress.rebirth.gems=500 for id,perk in M.perks do if id=="Start" then check("no more start, no starting money",select(2,M.perk(s,123,id,1))=="Invalid") continue end for level=1,5 do check(id..level,M.perk(s,123,id,level)) end check("top",select(2,M.perk(s,123,id,6))=="Invalid") end check("gems left",M.legacy(s).gems==500-129) reload()
table.insert(out,"checks "..n)
return table.concat(out,"\n").."\nPASS"

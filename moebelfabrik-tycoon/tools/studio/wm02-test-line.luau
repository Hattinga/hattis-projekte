-- Studio Edit: automatic line, pallets and truck (R1-01). No world, vehicle or datastore changes.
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
local hall={"Base","Left","Right","Front","Back","Roof","Yard","Shelf","Pickup","Van"}
local line=table.clone(hall) for _,id in M.auto do table.insert(line,id) end
local function run(seconds,each) for _=1,seconds do now+=1 M.line(s,now) if each then each() end end end
local function fill() s.stock.TableAssemble=240 s.stock.TablePaint=192 s.stock.TablePack=120 end
-- First run: nothing of the line exists.
setup(0,hall) act("TableSaw","Locked") act("Truck","Locked") act("Office","Locked") act("FeedPut","Locked") act("WoodPallet","Locked")
check("44 purchases in the first run",M.totalOf(s)==44 and M.total==44)
s.built.TableSaw=true check("table machine in the first run is refused",M.unpack(M.pack(s),0)==nil)
-- One large package through the whole line. Stock drops, value rises, id stays unique.
setup(1,line) check("purchases of the second run",M.totalOf(s)==58)
act("TableLink","Locked") check("first pallet included",s.stock.TablePallet==1)
act("LargeHand",true) act("FeedPut",true) run(20)
check("screws missing",M.machine(s,"TableAssemble",now)=="NeedSupply" and M.at(s,"TableSandOut")~=nil)
act("ScrewsLargeHand",true) act("TableAssembleFill",true) check("screws filled",s.stock.TableAssemble==40)
run(1) check("screws used at the start",s.stock.TableAssemble==32 and M.machine(s,"TableAssemble",now)=="Run")
act("PaintLargeHand",true) act("TablePaintFill",true) act("WrapLargeHand",true) act("TablePackFill",true)
run(70) check("carton on the pallet",M.used(s,"PalletOut")==2 and M.stage(M.find(s,"PalletOut"))=="TischKarton" and s.stock.TablePallet==0)
check("stocks",s.stock.TablePaint==24 and s.stock.TablePack==12) reload() check("reload",M.used(s,"PalletOut")==2)
act("PalletTake",true) check("empty pallet returns",s.stock.TablePallet==1) act("Stow",true)
local before=s.profile.money act("Dealer",true) check("price",s.profile.money-before==336 and s.progress.rebirth.goals.TischKarton==true)
check("office totals",s.progress.stats.sold==1 and s.progress.stats.income>=336)
-- Every stage sells for more than the one before.
do local last=0 for _,stage in {"TischBausatz","TischGeschliffen","Rohtisch","TischFertig","TischKarton"} do
 local kind=if stage=="TischBausatz" then "Table" else "Tablesanded"
 local q=M.quote({id="Normal"..kind.."1",stage=({TischBausatz="Bausatz",TischGeschliffen="Bausatz",Rohtisch="Rohhocker",TischFertig="Fertig",TischKarton="Karton"})[stage]})
 check(stage,q.value-q.material>last) last=q.value-q.material end end
-- Off switch: started work ends, nothing new starts.
setup(1,line) fill() act("LargeHand",true) act("FeedPut",true) run(3) act("LineSwitch",true) run(60)
check("off keeps the kit",M.at(s,"TableSawOut")~=nil and M.machine(s,"TableSand",now)=="Off") reload() check("off is saved",s.off==true)
act("LineSwitch",true) run(80) check("on again",M.used(s,"PalletOut")==2)
-- T08: pallet by truck, unloading at once, vehicle free again.
setup(1,line) act("WoodPallet","Locked") act("Truck",true) act("PalletIn",true) act("WoodPallet","NeedTruck")
s.vehicle="Truck" act("Market",true) act("WoodPallet","Full") act("Take",true) act("ShelfPut",true) before=s.profile.money
act("WoodPallet",true) check("pallet price",before-s.profile.money==576 and M.used(s,"Rack")==24) act("LargeRack","Invalid") act("Market","Full")
reload() act("Unload",true) check("truck free",M.used(s,"Rack")==0 and M.used(s,"PalletIn")+M.used(s,"Feed")==24) reload()
fill() run(20) check("infeed runs from the pallet",M.used(s,"Feed")>=6)
run(1200) check("pallet done",M.used(s,"PalletOut")==24 and M.used(s,"PalletIn")==0 and M.used(s,"Feed")==0)
check("wood pallet kept",s.stock.TablePallet==1) check("no wood",M.machine(s,"TableSaw",now)=="NeedWood")
act("PalletLoad",true) check("whole pallet on the truck",M.used(s,"Rack")==24 and M.used(s,"PalletOut")==0 and s.stock.TablePallet==1)
before=s.profile.money for _=1,12 do act("Dealer",true) end check("pallet sold",s.profile.money-before==12*336)
-- Without the truck single packages go to the infeed, the pallet place stays empty.
s.vehicle="Van" act("Market",true) act("Unload",true) check("van unloads to the infeed",M.used(s,"Feed")==2 and M.used(s,"PalletIn")==0)
-- Full target: the jam grows to the infeed, nothing gets lost, then it clears.
setup(1,line) fill() s.stock.TablePallet=0 for i=1,18 do act("LargeHand",i<=18) if not M.act(s,123,"FeedPut",now) then act("ShelfPut",true) end run(20) end
run(100) local jam=0 for _,b in s.profile.batches do if not b.locationId:find("^Shelf") then jam+=1 end end
check("no pallet stops the belt",M.used(s,"PalletOut")==0 and M.at(s,"TableBelt2")~=nil and M.machine(s,"TablePack",now)=="Blocked" and M.machine(s,"TableSaw",now)=="Blocked" and jam==16)
check("infeed full",M.lineStation(s,"Feed",now).stock==8) reload() run(30) check("jam survives loading",M.machine(s,"TableSaw",now)=="Blocked")
act("PalletNormalHand",true) act("TablePalletFill",true) run(400) check("jam clears",M.used(s,"PalletOut")==24 and M.at(s,"TableBelt2")~=nil)
-- Throughput: the assembly is the slowest machine. Its upgrade is measurable, another upgrade is not.
local function rate(extra)
 setup(1,line) for _,id in extra do act(id,true) end local sold=0
 run(3000,function() fill() s.stock.TablePallet=10
  if not M.at(s,"Feed4") and M.free(s,"Hand",2) then s.profile.money=9000 M.act(s,123,"LargeHand",now) M.act(s,123,"FeedPut",now) end
  local b=M.find(s,"PalletOut") if b then M.act(s,123,"PalletLoad",now) while M.act(s,123,"Dealer",now) do sold+=1 end end end)
 task.wait() return sold
end
local base,saw,assemble,every=rate({}),rate({"TableSaw2"}),rate({"TableAssemble2"}),rate({"TableSaw2","TableSand2","TableAssemble2","TablePaint2","TablePack2"})
check(("bottleneck %d %d %d %d"):format(base,saw,assemble,every),math.abs(saw-base)<=2 and assemble>base*1.2 and every>assemble*1.1)
table.insert(out,("large packages in 50 minutes: %d, saw upgrade %d, assembly upgrade %d, all %d"):format(base,saw,assemble,every))
-- The last goods cannot vanish in the line while there is no money for supplies.
setup(1,line) s.profile.money=60 act("LargeHand",true) act("FeedPut","Reserve") act("ShelfPut",true)
act("ShelfWood",true) s.profile.money=60 act("FeedPut",true) act("ScrewsNormalHand","Reserve")
-- Crew cartons use the belt.
setup(1,line) for _,id in {"Sand","Assemble","Paint","Pack"} do act(id,true) end for _,id in M.chairs do act(id,true) end
act("TableLink",true) for _,id in M.all do act("Hire"..id,true) end
s.stock.Assemble=80 s.stock.ChairAssemble=80 s.stock.Paint=64 s.stock.ChairPaint=64 s.stock.Pack=40 s.stock.ChairPack=40
for _=1,4 do act("LargeHand",true) act("ShelfPut",true) end
run(900,function() if now%3==0 then for _,id in M.all do local plan=M.crewPlan(s,id)
 if plan and plan.action=="Work" then M.finish(s,id,now) elseif plan and plan.batch then assert(M.crewAct(s,id,plan,now)) end end end end)
check("hand lines feed the pallet",M.used(s,"PalletOut")==8 and M.used(s,"Shelf")==0) reload()
-- Broken data.
local function broken(change) local d=http:JSONDecode(http:JSONEncode(M.pack(s))) change(d) return not Profiles.load(123,function() return d end).ok or M.unpack(d,0)==nil end
check("too many pallets",broken(function(d) d.progress.yard.built["Stock.TablePallet.11"]=true end))
check("statistics",broken(function(d) d.progress.stats={income=-1} end)) check("unknown statistics",broken(function(d) d.progress.stats={x=1} end))
check("goods without the machine",broken(function(d) d.progress.yard.built.TableLink=nil d.progress.yard.built.TablePack=nil end))
-- Restart: every purchase, $20,000 and one table. Then the line is gone.
setup(1,{}) s.profile.money=90000
repeat local bought=false for id in M.prices do if M.available(s,id) and M.act(s,123,id,now) then bought=true end end until not bought
check("all 58",s.count==58) s.profile.money=20000 check("table missing",not M.restart(s).ready)
s.progress.rebirth.goals.TischKarton=true check("ready",M.restart(s).ready and M.rebirth(s,123,1)) check("run 2",M.legacy(s).run==2 and M.legacy(s).gems==15 and s.off==nil and s.progress.stats==nil)
table.insert(out,"checks "..n)
return table.concat(out,"\n").."\nPASS"

-- Developer panel, server side: ModuleScript ServerScriptService.WM02Game.Dev. WM02Dev is the panel itself.
-- Only the creator of the place may use it, and everybody in Studio. Every call is checked here, others get no answer.
-- Test mode: the first cheat freezes the save. Everything after it lives in the session only, so leaving restores the state before.
local State=require(game.ServerScriptService.Factory.State)
local Profiles=require(game.ServerScriptService.Factory.Profiles)
local D={}
local MOST=1e12 -- dollars, far below what a save can hold
local function set(...) local t={} for _,v in {...} do t[v]=true end return t end
local function whole(v,low,high) return type(v)=="number" and v%1==0 and v>=low and v<=high end
local function copy(v)
 if type(v)~="table" then return v end
 local t={}
 for k,x in v do t[k]=copy(x) end
 return t
end

-- What a cheat does to the data of a session. No services in here, wm02-test-dev checks it against the real economy.
function D.rules(M)
 local R={}
 local products=set("Stool","Chair","Table","Closet","Sofa","Vitrine","Bed","Dresser")
 local raw={Wood="Holzpaket",Cut="Bausatz",Sanded="Bausatz",Raw="Rohhocker",Painted="Fertig",Packed="Karton",Luxury="Karton"}
 local places={Hand=true,Rack=true,Shelf="Shelf",KShelf="KShelf"}
 -- Kind in the id of a package, as M.act writes it. Nil for goods that do not exist.
 local function kind(product,step)
  if step=="Wood" then return "" end
  if step=="Luxury" then return if M.luxuryOf[product] then product.."luxe" else nil end
  local own=if product=="Stool" then "" else product
  if step=="Cut" then return own end
  return if own=="" then "Sanded" else own.."sanded"
 end
 -- The run a purchase belongs to, and what it needs. The economy keeps both to itself, so it is asked.
 local function runOf(id)
  for run=0,5 do if M.unlocked({progress={rebirth={run=run}}},id) then return run end end
  error(id)
 end
 local function needsOf(id)
  local list,built={},{}
  for other in M.prices do built[other]=true end
  built[id]=nil
  local all={started=true,built=built,progress={rebirth={run=5}}}
  for other in M.prices do
   if other==id then continue end
   built[other]=nil
   if not M.available(all,id) then table.insert(list,other) end
   built[other]=true
  end
  return list
 end
 local function edit(d)
  local p=table.clone(d.profile)
  p.batches={}
  for id,b in d.profile.batches do p.batches[id]=table.clone(b) end
  return p
 end
 -- Free of charge: the normal purchase with borrowed money. The totals of the office do not count it.
 local function buy(d,id,now)
  local money,stats=d.profile.money,d.progress.stats
  d.profile.money=money+(M.prices[id] or 0)+M.RESERVE
  local ok,why=M.act(d,d.profile.ownerUserId,id,now)
  d.profile.money=money d.progress.stats=stats
  assert(ok,id.." "..tostring(why))
 end
 local function build(d,want,now)
  local done={}
  if not d.started then buy(d,"Starter",now) table.insert(done,"Starter") end
  local list={}
  for id in want do table.insert(list,id) end
  table.sort(list,function(a,b) return M.prices[a]<M.prices[b] or M.prices[a]==M.prices[b] and a<b end)
  local found
  repeat
   found=false
   for _,id in list do if M.available(d,id) then buy(d,id,now) table.insert(done,id) found=true end end
  until not found
  for _,id in list do assert(d.built[id],id) end
  return done
 end
 local function guideDone(d)
  local step=d.progress.guide
  if step and step>=1 and step<=5 then d.progress.guide=6 d.profile.revision+=1 end
 end
 local function raise(d,run)
  if M.legacy(d).run>=run then return end
  local past=table.clone(M.legacy(d))
  past.run=run past.goals={}
  d.progress.rebirth=past
  d.profile.revision+=1
 end
 -- Empty site at the start of a run. The restart of the game does it, so nothing of the old run is forgotten here.
 local function wipe(d,run)
  local past,goals=M.legacy(d),{}
  for _,stage in M.runs[0].goals do goals[stage]=true end
  d.progress.rebirth={run=0,gems=past.gems,perks=table.clone(past.perks),goals=goals}
  d.profile=edit(d)
  d.profile.money=M.runs[0].money
  d.started=true d.count=M.totalOf(d)
  assert(M.rebirth(d,d.profile.ownerUserId,0))
  d.progress.rebirth={run=run,gems=past.gems,perks=table.clone(past.perks),goals={}}
  if run==0 then d.progress.guide=nil end
 end
 -- check: are the arguments known values. run: changes the session, returns what the world has to show, or nil and a reason.
 -- idle: not while the owner stands at a machine.
 R.acts={
  Money={check=function(n) return n==0 or n==1e3 or n==1e4 or n==1e5 or n==1e6 end,run=function(d,_,n)
   local p=d.profile
   p.money=if n==0 then 0 else math.max(p.money,math.min(p.money+n,MOST))
   p.revision+=1
   return {}
  end},
  Gems={check=function(n) return n==0 or n==10 or n==100 end,run=function(d,_,n)
   local past=table.clone(M.legacy(d))
   past.gems=if n==0 then 0 else math.max(past.gems,math.min(past.gems+n,1e6))
   d.progress.rebirth=past
   d.profile.revision+=1
   return {}
  end},
  Next={idle=true,run=function(d,now)
   if not d.started then buy(d,"Starter",now) return {built={"Starter"}} end
   local best=M.lesson(d)
   if not best then
    for id,price in M.prices do
     if M.available(d,id) and (not best or price<M.prices[best] or price==M.prices[best] and id<best) then best=id end
    end
   end
   if not best then return nil,"AllBuilt" end
   buy(d,best,now)
   return {built={best}}
  end},
  Build={idle=true,check=function(n) return whole(n,0,5) end,run=function(d,now,run)
   raise(d,run)
   local want={}
   for id in M.prices do if runOf(id)<=run then want[id]=true end end
   local done=build(d,want,now)
   guideDone(d)
   return {built=done}
  end},
  Vehicles={idle=true,run=function(d,now)
   local want,run={},0
   local function add(id)
    if want[id] then return end
    want[id]=true run=math.max(run,runOf(id))
    for _,other in needsOf(id) do add(other) end
   end
   for _,id in M.vehicles do if M.prices[id] then add(id) end end
   raise(d,run)
   local done=build(d,want,now)
   guideDone(d)
   return {built=done}
  end},
  -- Tops up a place with the largest packages that fit.
  Fill={check=function(place,product,step) return type(place)=="string" and places[place]~=nil and type(product)=="string" and products[product]==true
    and type(step)=="string" and raw[step]~=nil end,run=function(d,_,place,product,step)
   if not d.started then return nil,"NoKit" end
   if places[place]~=true and not d.built[places[place]] then return nil,"NoPlace" end
   if place=="KShelf" and step~="Packed" and step~="Luxury" then return nil,"OnlyPacked" end
   local name=kind(product,step)
   if not name then return nil,"NoLuxury" end
   local p,taken,slots,n=edit(d),{},M.slots(d,place),0
   for _,b in p.batches do taken[b.locationId]=M.units(b) end
   local function put(size,slot)
    n+=1
    local id=size..name..p.revision+n
    p.batches[id]=State.newBatch(id,p.ownerUserId,raw[step],slot)
   end
   for i=1,#slots,2 do
    local a,b=taken[slots[i]],taken[slots[i+1]]
    if not a and not b then put("Large",slots[i])
    elseif a==1 and not b then put("Normal",slots[i+1])
    elseif b==1 and not a then put("Normal",slots[i]) end
   end
   if n==0 then return nil,"Full" end
   p.revision+=n
   d.profile=p
   return {}
  end},
  Empty={check=function(place) return type(place)=="string" and places[place]~=nil end,run=function(d,_,place)
   local p,inside,free,n=edit(d),{},{},0
   for _,slot in M.slots(d,place) do inside[slot]=true end
   for id,b in d.profile.batches do
    if not inside[b.locationId] then continue end
    if place=="KShelf" then
     -- What a customer has already chosen stays.
     local stage=M.stage(b)
     free[stage]=free[stage] or M.marketFree(d,stage)
     if M.units(b)>free[stage] then continue end
     free[stage]-=M.units(b)
    end
    p.batches[id]=nil n+=1
   end
   if n==0 then return nil,"Nothing" end
   p.revision+=1
   d.profile=p
   return {}
  end},
  Supplies={run=function(d)
   local stock,n=table.clone(d.stock),0
   for id,fill in M.fills do if d.built[fill.part] and stock[id]~=fill.limit then stock[id]=fill.limit n+=1 end end
   if n==0 then return nil,"Stocked" end
   d.stock=stock
   d.profile.revision+=n
   return {}
  end},
  Guide={idle=true,check=function(what) return what=="Finish" or what=="Restart" end,run=function(d,now,what)
   if what=="Restart" then wipe(d,0) return {wipe=true} end
   local step=d.progress.guide
   if d.started and not (step and step>=1 and step<=5) then return nil,"NoGuide" end
   local done=build(d,{},now)
   guideDone(d)
   return {built=done}
  end},
  -- Sales for the restart are done, targets of the day and week are reached. The owner still collects them himself.
  Goals={run=function(d)
   local past=table.clone(M.legacy(d))
   local need=M.runs[past.run]
   if need then
    past.goals={}
    for _,stage in need.goals do past.goals[stage]=true end
    d.progress.rebirth=past
   end
   M.targetStep(d,os.time())
   local life=table.clone(d.progress.life or {})
   for span,f in {Day="d",Week="w"} do
    for i,key in M.targetKeys do
     local r=M.target(d,span,i)
     if r then life[key]=math.max(life[key] or 0,(d.progress.targets[f..i] or 0)+r.want) end
    end
   end
   if next(life) then d.progress.life=life end
   d.profile.revision+=1
   return {}
  end},
  -- More restarts keep the factory. Fewer would leave buildings that are not known yet in that run, so the site is empty then.
  Run={idle=true,check=function(n) return whole(n,0,5) end,run=function(d,_,run)
   local now=M.legacy(d).run
   if run==now then return nil,"Same" end
   if run<now then wipe(d,run) return {wipe=true} end
   raise(d,run)
   guideDone(d)
   return {}
  end}
 }
 -- What storage and the next visit will say about this session. Nil when it loads.
 function R.problem(d,now)
  local data=copy(M.pack(d))
  local n=1
  for _ in if data.progress.yard then data.progress.yard.built else {} do n+=1 end
  -- Profiles wants one revision per saved entry.
  if d.profile.revision<n then d.profile.revision=n data.state.revision=n end
  local r=Profiles.load(d.profile.ownerUserId,function() return data end)
  if not r.ok then return r.code end
  return if M.unpack(r.data,now) then nil else "INVALID_YARD"
 end
 -- One cheat. Whatever would not load again is taken back completely.
 function R.apply(d,name,now,...)
  local act=R.acts[name]
  if act.idle and M.running(d) then return nil,"Busy" end
  local before={}
  for k,v in d do before[k]=if type(v)=="table" then table.clone(v) else v end
  before.profile=edit(d)
  local ok,result,why=pcall(act.run,d,now,...)
  local bad=if ok then result and R.problem(d,now) else result
  if ok and result and not bad then return result end
  for k in d do if before[k]==nil then d[k]=nil end end
  for k,v in before do d[k]=v end
  if bad then warn("WM dev refused:",name,bad) return nil,"Broken" end
  return nil,why
 end
 return R
end

local texts={
 Busy="Erst die Arbeit an der Station beenden.",AllBuilt="In diesem Durchgang ist alles gebaut.",NoKit="Erst das Startpaket holen (Bauen, Nächster Kauf).",
 NoPlace="Dieses Regal ist noch nicht gebaut.",OnlyPacked="Dort passt nur Verpacktes oder Luxus hinein.",NoLuxury="Davon gibt es keine Luxusausführung.",
 Full="Da ist schon alles voll.",Nothing="Da ist nichts, was weg kann.",Stocked="Alle Maschinen sind schon voll.",NoGuide="Das Tutorial läuft gerade nicht.",
 Same="Steht schon so.",Broken="Abgebrochen und zurückgenommen, der Stand wäre nicht ladbar.",Closed="Der Spielstand wird gerade geschlossen.",
 OnlyTest="Premium lässt sich nur im Testmodus testen.",Owned="Der Pass ist schon aktiv.",Off="Erst absteigen.",NoRig="Noch kein Fahrzeug.",
 NoRoom="Hier ist kein Platz für das Fahrzeug.",NoBody="Die Figur ist gerade nicht da."
}
-- Landing places, plot metres in the first plan like the pads, and away from every pad.
local halls={Yard={-13.6,-16},H1={-21.1,-2.9},H2={24,24.5},H3={-19.3,20.8},H4={23.7,-6.2}}
local sizes={Quad={6,7,10,0},Truck={9,10,31,2.4},TruckBig={10,12,42,9.7}}
local GAP=.2
-- o: sessions, M, V, Ranks, sync, construct, clearPlot, pos, world. game is only given by the test.
function D.open(o)
 local game=o.game or game
 local players=game:GetService("Players")
 local studio=game:GetService("RunService"):IsStudio()
 local M,V,sessions=o.M,o.V,o.sessions
 local R=D.rules(M)
 local states=setmetatable({},{__mode="k"})
 -- The place belongs to a user or to a group. Of a group only the owner counts, rank 255. Asked once when a player joins.
 local owners=setmetatable({},{__mode="k"})
 local function ask(p)
  if studio or game.CreatorType.Name~="Group" or not (game.CreatorId>0) then return end
  for _=1,3 do
   local ok,rank=pcall(function() return p:GetRankInGroup(game.CreatorId) end)
   if ok then owners[p]=rank==255 return end
   task.wait(2)
  end
 end
 local function allowed(p)
  return studio or game.CreatorType.Name=="User" and game.CreatorId>0 and p.UserId==game.CreatorId or owners[p]==true
 end
 local function stateOf(p,s)
  local st=states[p]
  if not st or st.s~=s then st={s=s,test=true,walk=1,fast=1,boost=0,next=0} states[p]=st end
  return st
 end
 -- Rankings: the save has no field for "cheated", so the creator is never listed on a live server. In Studio only after a cheat.
 local write=o.Ranks.write
 o.Ranks.write=function(p,scores)
  local st=states[p]
  if allowed(p) and (not studio or st and (st.touched or st.frozen)) then return end
  return write(p,scores)
 end
 -- The save keeps giving this one state away. The new revision makes sure that storage takes it, and it stays below the running one:
 -- a real purchase in the meantime is never confirmed and comes back with the next visit.
 local function shot(d)
  d.profile.revision+=1
  return copy(M.pack(d))
 end
 local function freeze(st,data)
  if st.frozen then return end
  st.frozen=data st.at=os.time()
  st.read=st.s.save.read
  st.s.save.read=function() return data end
 end
 local function double(st,on)
  local d=st.s.data
  if on then st.double=true d.double=true elseif st.double then st.double=nil d.double=nil end
 end
 local function boost(st,on)
  local d=st.s.data
  if not on and st.boost==0 then return end
  local shop=table.clone(d.progress.shop or {})
  local left=(shop.boost or 0)+(if on then M.BOOST else -st.boost)
  shop.boost=if left>0 then left else nil
  st.boost=if on then M.BOOST else 0
  d.progress.shop=if next(shop) then shop else nil
  d.profile.revision+=1
 end
 -- Sales during a premium test are booked as bought dollars. Without a real purchase that note goes away with the test.
 local function unbook(st)
  local shop,past=st.s.data.progress.shop,st.frozen.progress.shop or {}
  if not st.premium or not shop then return end
  st.premium=nil
  if #(shop.receipts or {})~=#(past.receipts or {}) then return end
  shop=table.clone(shop)
  local extra=math.min(shop.extra or 0,past.extra or 0)
  shop.extra=if extra>0 then extra else nil
  st.s.data.progress.shop=if next(shop) then shop else nil
 end
 local function body(p)
  local c=p.Character
  local hum=c and c:FindFirstChildOfClass("Humanoid")
  local root=c and c:FindFirstChild("HumanoidRootPart")
  if hum and root and hum.Health>0 then return c,hum,root end
 end
 local function land(p,s,at)
  local c,hum=body(p)
  if not c then return "NoBody" end
  hum.Sit=false
  local limit=os.clock()+1
  while hum.SeatPart and os.clock()<limit do task.wait() end
  pcall(p.RequestStreamAroundAsync,p,at.Position,5)
  task.wait(.1)
  if sessions[p]~=s or p.Character~=c or M.running(s.data) then return "Busy" end
  c:PivotTo(at)
  -- A pad under the feet waits until he has stepped off.
  s.fresh=true
 end
 local function home(s) return o.pos(s.plot,halls.Yard[1],halls.Yard[2],1.2) end
 -- Puts the vehicle in use beside the owner, where nothing stands in its way.
 local function bring(s,root)
  local w,h,l,behind=table.unpack(sizes[s.data.vehicle] or {8,8,22,0})
  local ray=RaycastParams.new()
  ray.FilterDescendantsInstances={s.rig,s.player.Character}
  ray.RespectCanCollide=true
  local box=OverlapParams.new()
  box.FilterDescendantsInstances={o.world.WMGround,s.rig}
  box.RespectCanCollide=true
  local _,yaw=root.CFrame:ToEulerAnglesYXZ()
  for _,turn in {0,45,-45,90,-90,135,-135,180} do
   local way=CFrame.Angles(0,yaw+math.rad(turn),0)
   local spot=(CFrame.new(root.Position)*way*CFrame.new(0,0,-behind-l*.5-5)).Position
   local hit=workspace:Raycast(spot+Vector3.yAxis*6,-Vector3.yAxis*16,ray)
   if not hit or hit.Normal.Y<.97 then continue end
   local at=CFrame.new(hit.Position)*way
   if #workspace:GetPartBoundsInBox(at*CFrame.new(0,h*.5+.7,behind),Vector3.new(w,h,l),box)>0 then continue end
   V.put(s.rig,at*CFrame.new(0,.3+(s.rig:GetAttribute("Height") or 1.785714),0))
   V.display(s,true)
   return nil
  end
  return "NoRoom"
 end
 local function walk(p,n)
  local _,hum=body(p)
  if hum then hum.WalkSpeed=game:GetService("StarterPlayer").CharacterWalkSpeed*n end
 end
 -- Every waiting time of the lines and the crew runs down faster. Ways on foot and the own hand work stay as they are.
 local function hurry(p,s,st)
  if st.loop then return end
  st.loop=true
  task.spawn(function()
   while sessions[p]==s and st.fast>1 do
    local passed=task.wait(.1)
    local now=time()
    for key,due in s.data.due do if due>now then s.data.due[key]=due-passed*(st.fast-1) end end
   end
   st.loop=nil
  end)
 end
 local function none() return true end
 -- Going back to normal is no cheat.
 local function more(v) return v~=1 and v~=false end
 -- Without the save: view, places and switches. cheat tells whether it changes what the session earns, so it freezes, too.
 local tools={
  Open={run=function() end},
  Test={check=function(on) return type(on)=="boolean" end,run=function(p,s,st,on)
   if on==st.test then return end
   if s.save.done or s.save.closing then return "Closed" end
   if on then st.test=true freeze(st,shot(s.data)) return end
   if st.frozen then
    double(st,false) boost(st,false) unbook(st)
    s.data.profile.revision+=1
    if R.problem(s.data,time()) then return "Broken" end
    s.save.read=st.read
    st.frozen=nil st.read=nil st.at=nil
   end
   st.test=false
   o.sync(s)
  end},
  Walk={check=function(n) return n==1 or n==2 or n==4 end,run=function(p,s,st,n)
   st.walk=n
   walk(p,n)
   if not st.spawn then
    st.spawn=p.CharacterAdded:Connect(function(c)
     if st.walk>1 and sessions[p]==s and c:WaitForChild("Humanoid",10) then walk(p,st.walk) end
    end)
   end
  end},
  Fast={cheat=more,check=function(n) return n==1 or n==5 or n==20 end,run=function(p,s,st,n)
   st.fast=n
   if n>1 then hurry(p,s,st) end
  end},
  Go={check=function(to) return type(to)=="string" and (halls[to]~=nil or to=="Market" or to=="Dealer") end,run=function(p,s,_,to)
   if M.running(s.data) then return "Busy" end
   local at
   if halls[to] then at=o.pos(s.plot,halls[to][1],halls[to][2],1.2)
   elseif to=="Market" then at=CFrame.new(o.world.Market.Checkout.Position-o.world.Market:GetPivot().LookVector*5+Vector3.yAxis*2)
   else at=CFrame.new((o.world.Dealer:GetAttribute("Bay1")+o.world.Dealer:GetAttribute("Bay2"))*.5+Vector3.yAxis*4) end
   return land(p,s,at)
  end},
  Bring={run=function(p,s)
   if not s.rig then return "NoRig" end
   if s.rig.Seat.Occupant then return "Off" end
   local _,_,root=body(p)
   if not root then return "NoBody" end
   return bring(s,root)
  end},
  Park={run=function(_,s)
   if not s.rig then return "NoRig" end
   if s.rig.Seat.Occupant then return "Off" end
   V.home(s.plot,s.rigs,s.data.vehicle)
   V.display(s,true)
  end},
  -- A test, no purchase: no receipt, nothing that could be saved. Only while the save is frozen.
  Double={cheat=more,check=function(on) return type(on)=="boolean" end,run=function(_,s,st,on)
   if not st.test then return "OnlyTest" end
   if on and s.data.double and not st.double then return "Owned" end
   double(st,on)
   if on then st.premium=true end
   o.sync(s)
  end},
  Order={cheat=more,check=function(on) return type(on)=="boolean" end,run=function(_,s,st,on)
   if not st.test then return "OnlyTest" end
   if on==(st.boost>0) then return end
   boost(st,on)
   if on then st.premium=true end
   o.sync(s)
  end}
 }
 -- Shows in the world what a cheat has built or cleared, in the same step as the change of the data.
 local function show(p,s,result)
  -- An old tap on a button of the HUD must not count any more. The funnel for new players leaves this session out.
  s.transfer+=1
  s.step=math.huge
  if result.wipe then
   local _,hum=body(p)
   if hum then hum.Sit=false end
   o.clearPlot(s)
  end
  for _,id in result.built or {} do
   local ok,why=pcall(o.construct,s,id)
   if not ok then warn("WM dev not drawn:",id,why) end
  end
  o.sync(s)
  if result.wipe or #(result.built or {})>1 then land(p,s,home(s)) end
 end
 local remote
 local function handle(p,name,...)
  local s=sessions[p]
  if not s or type(name)~="string" then return end
  local act,tool=R.acts[name],tools[name]
  if not act and not tool or not ((act or tool).check or none)(...) then return end
  local st=stateOf(p,s)
  if st.busy or os.clock()<st.next then return end
  st.next=os.clock()+GAP st.busy=true
  local ok,why=pcall(function(...)
   local cheats=act or tool.cheat and tool.cheat(...)
   if cheats and (s.save.done or s.save.closing) then return "Closed" end
   local data=if cheats and st.test and not st.frozen then shot(s.data) else nil
   -- No waiting between here and the frozen save.
   if act then
    local result,reason=R.apply(s.data,name,time(),...)
    if not result then return reason end
    if data then freeze(st,data) end
    st.touched=true
    show(p,s,result)
    return nil
   end
   if data then freeze(st,data) end
   if cheats then st.touched=true end
   return tool.run(p,s,st,...)
  end,...)
  st.busy=nil
  if not ok then warn("WM dev:",name,why) end
  if sessions[p]~=s then return end
  remote:FireClient(p,{note=if not ok then "Fehler, siehe Konsole." elseif why then texts[why] or why elseif name=="Open" then nil else "Erledigt.",
   good=ok and not why,test=st.test,at=st.at,walk=st.walk,fast=st.fast,double=st.double==true,order=st.boost>0,
   run=M.legacy(s.data).run,gems=M.legacy(s.data).gems})
 end
 local function admit(p)
  ask(p)
  if remote or not allowed(p) then return end
  remote=Instance.new("RemoteEvent")
  remote.Name="WMDev"
  remote.OnServerEvent:Connect(function(who,...) if allowed(who) then handle(who,...) end end)
  remote.Parent=game:GetService("ReplicatedStorage")
 end
 players.PlayerAdded:Connect(admit)
 for _,p in players:GetPlayers() do task.spawn(admit,p) end
end
return D

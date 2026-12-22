-- WM-02 economy with the R0-02 line, wood to packed stool. One Factory.State profile per owner.
local State=require(game.ServerScriptService.Factory.State)
local M={}
M.prices=table.freeze({
 Base=15,Left=10,Right=10,Back=12,Front=18,Roof=25,Fence=12,Yard=15,
 LeftGlass=6,RightGlass=6,FrontGlass=6,BackGlass=6,Trim=8,Safety=5,
 Lights=10,Skylights=12,Fans=9,Gate=15,Posts=10,Plants=8,Lines=5,Shelf=12,
 Sand=30,Assemble=45,Paint=60,Pack=75
})
local needs={
 Base={},Fence={},Yard={},Left={"Base"},Right={"Base"},Front={"Base"},Back={"Base"},
 Roof={"Left","Right","Front","Back"},LeftGlass={"Left"},RightGlass={"Right"},
 FrontGlass={"Front"},BackGlass={"Back"},Trim={"Front"},Safety={"Front"},
 Gate={"Roof"},Lights={"Roof"},Skylights={"Roof"},Fans={"Roof"},
 Posts={"Yard"},Plants={"Yard"},Lines={"Yard"},Shelf={"Base"},
 Sand={},Assemble={"Sand"},Paint={"Assemble"},Pack={"Paint"}
}
M.total=0
for id in M.prices do assert(needs[id]) M.total+=1 end
M.RESERVE=60
-- A normal package makes two stools, a large one four.
M.STOOLS=2
-- Supplies: price and stools per normal and large package. limit covers stock plus unopened packages.
M.supplies=table.freeze({
 Screws={station="Assemble",stage="Schrauben",price={10,36},uses={10,40},limit=80},
 Paint={station="Paint",stage="Lack",price={20,72},uses={8,32},limit=64},
 Wrap={station="Pack",stage="Verpackung",price={10,36},uses={5,20},limit=40}
})
M.order=table.freeze({"Saw","Sand","Assemble","Paint","Pack"})
-- Every station has one work place and one output. from and to are the stages of M.stage.
M.stations=table.freeze({
 Saw={work="Bench",out="Output",from="Holzpaket",to="Bausatz",seconds=State.SAW.durationSeconds},
 Sand={work="SandWork",out="SandOut",from="Bausatz",to="Geschliffen",seconds=6},
 Assemble={work="AssembleWork",out="AssembleOut",from="Geschliffen",to="Rohhocker",seconds=8,supply="Screws"},
 Paint={work="PaintWork",out="PaintOut",from="Rohhocker",to="Fertig",seconds=6,supply="Paint"},
 Pack={work="PackWork",out="PackOut",from="Fertig",to="Karton",seconds=4,supply="Wrap"}
})
-- Dealer value per stage for a normal and a large package.
local values={Bausatz={42,85},Geschliffen={50,100},Rohhocker={62,125},Fertig={80,160},Karton={97,195}}
-- One-time help for the first sale of each stage in the tutorial. It pays for the next station as long as nothing else is bought.
M.bonus=table.freeze({10,15,40,35,50})
local ranks={Holzpaket=1}
for i,id in M.order do ranks[M.stations[id].to]=i+1 end
-- State knows no sanded stage and no supplies. The package id carries both: LargeSanded12, NormalScrews7.
local function raw(stage) return if stage=="Geschliffen" then "Bausatz" else stage end
function M.stage(b)
 local kind=b.id:match("^%u%l+(%u%l+)%d+$")
 if kind=="Sanded" and b.stage=="Bausatz" then return "Geschliffen" end
 return if M.supplies[kind] then M.supplies[kind].stage else b.stage
end
local function known(b)
 local size,kind=b.id:match("^(%u%l+)(%u?%l*)%d+$")
 if size~="Normal" and size~="Large" or b.recipeId~="Hocker01" then return false end
 if kind=="" then return b.stage=="Holzpaket" or b.stage=="Bausatz" end
 if kind=="Sanded" then return b.stage~="Holzpaket" end
 return M.supplies[kind]~=nil and b.stage=="Holzpaket"
end
local before={"Holzpaket","Bausatz"}
local all={"Holzpaket","Bausatz","Rohhocker","Fertig","Karton"}
local places={}
for _,id in {"Hand","Hand2"} do places[id]={"Carrier",all} end
for _,id in {"Rack","Rack2"} do places[id]={"VehicleSlot",all} end
-- A compartment holds two units: one large package or two normal ones, each in its own slot.
local slots={Hand={{"Hand","Hand2"}},Rack={{"Rack","Rack2"}},Shelf={}}
for i=1,8 do
 local pair={"Shelf"..i.."_1","Shelf"..i.."_2"}
 slots.Shelf[i]=pair
 for _,id in pair do places[id]={"RawStore",all} end
end
M.shelfUnits=#slots.Shelf*2
-- Station places: which station owns them and which stage may lie there.
local spots={}
for id,st in M.stations do
 local saw=id=="Saw"
 places[st.work]={"StationProcess",if saw then before else {raw(st.from)}}
 places[st.out]={"StationOutput",if saw then before else {raw(st.to)}}
 spots[st.work]={id,st.from}
 spots[st.out]={id,st.to}
end
local function location(id)
 return State.newLocation(id,places[id][1],1,places[id][2])
end
local function same(a,b)
 if #a~=#b then return false end
 for i,v in a do if b[i]~=v then return false end end
 return true
end
function M.new(owner)
 local p=State.newProfile(owner)
 p.money=100
 for id in places do p.locations[id]=location(id) end
 assert(State.validate(p))
 return {profile=p,started=false,built={},stock={},count=0,
  progress={version=1,selectedRecipeId="Hocker01",selectedRecipeVersion=1}}
end
-- Saved form for Factory.Profiles. progress.yard exists once the starter kit is collected.
-- Profiles only allows names in yard.built, so opened supplies are saved there as Stock.Paint.12.
function M.pack(s)
 local progress=table.clone(s.progress)
 progress.yard=nil
 if s.started then
  local built=table.clone(s.built)
  for id,n in s.stock do if n>0 then built["Stock."..id.."."..n]=true end end
  progress.yard={built=built}
 end
 return {profileVersion=1,state=s.profile,progress=progress}
end
-- The station whose work place is taken. The owner works at one station at a time.
function M.running(s)
 for _,id in M.order do
  for _,b in s.profile.batches do if b.locationId==M.stations[id].work then return id end end
 end
end
-- Returns nil for anything unknown or without its foundation. The caller must not save then.
function M.unpack(data,now)
 local p=data.state
 for id in p.locations do if not places[id] then return nil end end
 for id,place in places do
  local l=p.locations[id]
  if not l then
   -- Older saves only lack the empty places of the shelf and the new stations.
   local spot=spots[id]
   if id:sub(1,5)~="Shelf" and (not spot or spot[1]=="Saw") then return nil end
   p.locations[id]=location(id)
  elseif l.kind~=place[1] then return nil
  elseif not same(l.acceptedStages,place[2]) then
   if not same(l.acceptedStages,before) then return nil end
   l.acceptedStages=table.clone(place[2])
  end
 end
 local yard=data.progress.yard
 local s={profile=p,started=yard~=nil,built={},stock={},count=0,progress=data.progress}
 for id in if yard then yard.built else {} do
  local station,n=id:match("^Stock%.(%a+)%.([1-9]%d*)$")
  if station then
   local st=M.stations[station]
   n=tonumber(n)
   if not st or not st.supply or s.stock[station] or n>M.supplies[st.supply].limit then return nil end
   s.stock[station]=n
  elseif M.prices[id] then
   s.built[id]=true
   s.count+=1
  else return nil end
 end
 for id in s.built do
  for _,part in needs[id] do if not s.built[part] then return nil end end
 end
 for id in s.stock do if not s.built[id] then return nil end end
 if not s.started and next(p.batches) then return nil end
 local busy=0
 for _,b in p.batches do
  if not known(b) then return nil end
  local spot=spots[b.locationId]
  if spot then
   if M.stage(b)~=spot[2] or (spot[1]~="Saw" and not s.built[spot[1]]) then return nil end
   if b.locationId==M.stations[spot[1]].work then busy+=1 end
  end
  if b.locationId:sub(1,5)=="Shelf" and not s.built.Shelf then return nil end
  local kind=b.id:match("^%u%l+(%u%l+)%d+$")
  if M.supplies[kind] and not s.built[M.supplies[kind].station] then return nil end
 end
 if busy>1 then return nil end
 -- Interrupted work starts again. The package is still on the station, its supplies are paid.
 local id=M.running(s)
 if id then s.due=now+M.stations[id].seconds end
 return s
end
-- Each physical package has one id and exactly one State location.
local function at(p,slot)
 for _,b in p.batches do if b.locationId==slot then return b end end
end
function M.units(b)
 return if b.id:sub(1,6)=="Normal" then 1 else 2
end
-- What the package costs, what the finished steps add and what the dealer pays. Wood shows the
-- value it will have after the cut. Supplies have no quote, the dealer does not take them.
function M.quote(b)
 local units,rank=M.units(b),ranks[M.stage(b)]
 if not rank then return nil end
 local material=30*units
 for i=2,rank-1 do
  local supply=M.supplies[M.stations[M.order[i]].supply]
  if supply then material+=supply.price[1]*M.STOOLS*units/supply.uses[1] end
 end
 local value=(values[M.stage(b)] or values.Bausatz)[units]
 return {material=material,work=value-material,value=value}
end
local function filled(p,pair)
 local used=0
 for _,slot in pair do
  local b=at(p,slot)
  if b then used+=M.units(b) end
 end
 return used
end
function M.used(p,place)
 local used=0
 for _,pair in slots[place] do used+=filled(p,pair) end
 return used
end
local function free(p,place,units)
 for _,pair in slots[place] do
  if filled(p,pair)+units>2 then continue end
  for _,slot in pair do if not at(p,slot) then return slot end end
 end
end
function M.find(p,place,stage,limit)
 for _,pair in slots[place] do
  for _,slot in pair do
   local b=at(p,slot)
   if b and (not stage or M.stage(b)==stage) and M.units(b)<=(limit or 2) then return b end
  end
 end
end
-- Most processed goods first. Supplies are no goods.
local function best(p,place)
 for i=#M.order,1,-1 do
  local b=M.find(p,place,M.stations[M.order[i]].to)
  if b then return b end
 end
 return M.find(p,place,"Holzpaket")
end
local function goods(p)
 for _,b in p.batches do if ranks[M.stage(b)] then return true end end
 return false
end
-- Same rule as in M.act: without goods the reserve stays untouched.
function M.affordable(s,price)
 local p=s.profile
 return p.money>=price and (goods(p) or p.money-price>=M.RESERVE)
end
function M.hasGoods(s) return goods(s.profile) end
-- The package the owner is dealing with: at a station, in the hand, or wood for the next cut.
function M.info(p)
 local b
 for _,id in M.order do b=b or at(p,M.stations[id].work) end
 for _,id in M.order do b=b or at(p,M.stations[id].out) end
 b=b or best(p,"Hand") or M.find(p,"Rack","Holzpaket")
 if b then return M.stage(b),M.quote(b) end
end
-- State of the first bench. Cut stands for any goods the dealer takes.
function M.load(s)
 local p=s.profile
 if at(p,"Bench") then return "Busy" end
 if at(p,"Output") then return "Ready" end
 if M.find(p,"Hand","Holzpaket") or M.find(p,"Rack","Holzpaket") then return "Wood" end
 return if best(p,"Hand") or best(p,"Rack") then "Cut" else "Empty"
end
local takes={ShelfWood="Holzpaket",ShelfCut="Bausatz",ShelfSanded="Geschliffen",ShelfRaw="Rohhocker",
 ShelfPainted="Fertig",ShelfPacked="Karton",ShelfScrews="Schrauben",ShelfPaint="Lack",ShelfWrap="Verpackung"}
local shelfOrder={"ShelfWood","ShelfCut","ShelfSanded","ShelfRaw","ShelfPainted","ShelfPacked","ShelfScrews","ShelfPaint","ShelfWrap"}
-- First and second action at the shelf, then every possible removal.
-- Full hands store, a free hand can still take what fits.
function M.shelf(s)
 if not s.built.Shelf then return nil,nil,{} end
 local p=s.profile
 local room=2-M.used(p,"Hand")
 local list={}
 for _,id in shelfOrder do
  if room>0 and M.find(p,"Shelf",takes[id],room) then table.insert(list,id) end
 end
 if list[1]=="ShelfWood" and list[2]=="ShelfCut" and (at(p,"Bench") or at(p,"Output")) then
  list[1],list[2]=list[2],list[1]
 end
 if room<2 then return "ShelfPut",list[1],list end
 return list[1],list[2],list
end
function M.available(s,id)
 if s.built[id] then return false end
 if not s.started then return id=="Starter" end
 if not needs[id] then return false end
 for _,part in needs[id] do if not s.built[part] then return false end end
 return true
end
-- What the dealer takes next from the parked ATV and what he pays. While the saw is taken he
-- refunds uncut wood, otherwise full hands and a full ATV could block the owner for good.
function M.sale(s)
 local p=s.profile
 local b=best(p,"Rack")
 if not b then return nil end
 if M.stage(b)~="Holzpaket" then return b,M.quote(b).value end
 if at(p,"Bench") or at(p,"Output") then return b,M.quote(b).material end
end
M.orders={}
for id,row in {Market={"Rack",2},NormalRack={"Rack",1},LargeHand={"Hand",2},NormalHand={"Hand",1}} do
 M.orders[id]=table.freeze({place=row[1],units=row[2],price=30*row[2]})
 for kind,supply in M.supplies do
  M.orders[kind..id]=table.freeze({place=row[1],units=row[2],price=supply.price[row[2]],supply=kind})
 end
end
table.freeze(M.orders)
-- Station actions: Saw and Collect as before, then SandWork, SandCollect, PaintFill and so on.
local jobs={Saw={"Saw","Work"},Collect={"Saw","Collect"}}
for id,st in M.stations do
 if id=="Saw" then continue end
 jobs[id.."Work"]={id,"Work"}
 jobs[id.."Collect"]={id,"Collect"}
 if st.supply then jobs[id.."Fill"]={id,"Fill"} end
end
local function held(p,stage,limit)
 local b=M.find(p,"Hand",stage,limit)
 if b then return b,"Hand" end
 b=M.find(p,"Rack",stage,limit)
 if b then return b,"Rack" end
end
-- Stock plus everything still packed.
local function supplied(s,kind)
 local supply=M.supplies[kind]
 local n=s.stock[supply.station] or 0
 for _,b in s.profile.batches do
  if M.stage(b)==supply.stage then n+=supply.uses[M.units(b)] end
 end
 return n
end
function M.supplied(s,kind) return supplied(s,kind) end
-- What the owner can do at a station. action is the id for M.act, source tells whether the ATV must be near.
function M.station(s,id)
 local st=M.stations[id]
 if not s.started or not st or (id~="Saw" and not s.built[id]) then return nil end
 local p,supply=s.profile,M.supplies[st.supply]
 local stock=s.stock[id] or 0
 local r={state="Empty",stock=stock,limit=supply and supply.limit}
 local prefix=if id=="Saw" then "" else id
 local b,source=held(p,st.from)
 local fit,from=b,source
 if supply and b then
  r.need=M.STOOLS*M.units(b)
  fit,from=held(p,st.from,stock//M.STOOLS)
 end
 local pack,place
 if supply then pack,place=held(p,supply.stage) end
 if at(p,st.work) then r.state="Busy"
 elseif place=="Hand" then r.state,r.action,r.source="Fill",id.."Fill",place
 elseif at(p,st.out) then r.state,r.action="Ready",prefix.."Collect"
 elseif fit then r.state,r.action,r.source="Work",if id=="Saw" then "Saw" else id.."Work",from
 elseif pack then r.state,r.action,r.source="Fill",id.."Fill",place
 elseif b then r.state="NeedSupply" end
 return r
end
function M.act(s,owner,id,now)
 if owner~=s.profile.ownerUserId then return false,"Owner" end
 local p=table.clone(s.profile)
 p.batches={}
 for key,b in s.profile.batches do p.batches[key]=table.clone(b) end
 local stock=table.clone(s.stock)
 local order,job=M.orders[id],jobs[id]
 local payout,due,bonus
 local guide=s.progress.guide
 -- Without goods the money for a large wood package stays untouched.
 local function pay(price)
  if p.money<price then return "Cash" end
  if not goods(p) and p.money-price<M.RESERVE then return "Reserve" end
  p.money-=price
 end
 if id=="Starter" then
  if s.started then return false,"Owned" end
  guide=1
 elseif id=="SkipGuide" then
  if not guide or guide<1 or guide>5 then return false,"Invalid" end
  guide=0
 elseif not s.started then return false,"Start"
 elseif M.prices[id] then
  if not M.available(s,id) then return false,"Locked" end
  local reason=pay(M.prices[id])
  if reason then return false,reason end
 elseif order then
  local supply=M.supplies[order.supply]
  if supply and not s.built[supply.station] then return false,"Locked" end
  local slot=free(p,order.place,order.units)
  if not slot then return false,"Full" end
  if supply then
   if supplied(s,order.supply)+supply.uses[order.units]>supply.limit then return false,"Stocked" end
   local reason=pay(order.price)
   if reason then return false,reason end
  else
   if p.money<order.price then return false,"Cash" end
   p.money-=order.price
  end
  local uid=(if order.units==1 then "Normal" else "Large")..(order.supply or "")..tostring(p.revision+1)
  p.batches[uid]=State.newBatch(uid,owner,"Holzpaket",slot)
 elseif id=="Stow" or id=="Take" then
  local source=if id=="Stow" then "Hand" else "Rack"
  local target=if source=="Hand" then "Rack" else "Hand"
  local b=M.find(p,source)
  if not b then return false,"Empty" end
  local slot=free(p,target,M.units(b))
  if not slot then return false,"Full" end
  b.locationId=slot
 elseif id=="ShelfPut" or takes[id] then
  if not s.built.Shelf then return false,"Locked" end
  local put=id=="ShelfPut"
  local b=if put then M.find(p,"Hand") else M.find(p,"Shelf",takes[id],2-M.used(p,"Hand")) or M.find(p,"Shelf",takes[id])
  if not b then return false,"Empty" end
  local slot=free(p,if put then "Shelf" else "Hand",M.units(b))
  if not slot then return false,if put then "ShelfFull" else "Full" end
  b.locationId=slot
 elseif job then
  local st=M.stations[job[1]]
  local supply=M.supplies[st.supply]
  if job[1]~="Saw" and not s.built[job[1]] then return false,"Locked" end
  if job[2]=="Work" then
   if M.running(s) then return false,"Busy" end
   if at(p,st.out) then return false,"OutputFull" end
   if not held(p,st.from) then return false,if id=="Saw" then "NeedWood" else "NeedInput" end
   local have=stock[job[1]] or 0
   local b=held(p,st.from,if supply then have//M.STOOLS else 2)
   if not b then return false,"NeedSupply" end
   -- Supplies are used in the same step that puts the package on the station. Nothing aborts work.
   if supply then stock[job[1]]=have-M.STOOLS*M.units(b) end
   b.locationId=st.work
   due=now+st.seconds
  elseif job[2]=="Collect" then
   local b=at(p,st.out)
   if not b then return false,"Wait" end
   local slot=free(p,"Hand",M.units(b)) or free(p,"Rack",M.units(b))
   if not slot then return false,"Full" end
   b.locationId=slot
  else
   -- The limit was checked at the purchase, so a paid package always fits.
   local b=held(p,supply.stage)
   if not b then return false,"NeedSupply" end
   p.batches[b.id]=nil
   stock[job[1]]=(stock[job[1]] or 0)+supply.uses[M.units(b)]
  end
 elseif id=="Finish" then
  local station=M.running(s)
  if not station or now<s.due then return false,"Wait" end
  local st=M.stations[station]
  local b=at(p,st.work)
  if st.to=="Geschliffen" then
   -- The only change of an id. Size and number stay.
   p.batches[b.id]=nil
   b.id=b.id:gsub("%d+$","Sanded%0")
   p.batches[b.id]=b
  end
  b.stage=raw(st.to) b.locationId=st.out
 elseif id=="Dealer" then
  local b,value=M.sale(s)
  if not b then return false,"NeedCut" end
  p.batches[b.id]=nil
  payout=value
  -- A sale further down the line completes the sales before it. Their bonuses are not paid.
  local n=ranks[M.stage(b)]-1
  if guide and guide>=1 and n>=guide then
   bonus=M.bonus[n]
   guide=n+1
  end
  p.money+=payout+(bonus or 0)
 else return false,"Invalid" end
 p.revision+=1
 local ok,reason=State.validate(p)
 assert(ok,reason)
 s.profile=p
 s.stock=stock
 s.progress.guide=guide
 if due then s.due=due end
 if id=="Starter" then s.started=true end
 if M.prices[id] then s.built[id]=true s.count+=1 end
 return true,id,payout,bonus
end
return table.freeze(M)

-- R4-01: own furniture market and paid deliveries. Added to the economy module like the lines, with the same private helpers.
-- Customers and trucks live in the session only, goods and money always change in one commit.
return function(M,h)
 local at,free=h.at,h.free
 local cartons={Stool="Karton",Chair="StuhlKarton",Table="TischKarton",Closet="SchrankKarton",Sofa="SofaKarton",Vitrine="VitrineKarton",Bed="BettKarton",Dresser="KommodeKarton"}
 local kinds={}
 for kind,stage in cartons do kinds[stage]=kind end
 for kind,stage in M.luxuryOf do kinds[stage]=kind end
 M.cartons,M.cartonKind=table.freeze(cartons),table.freeze(kinds)
 -- Furniture on the display places KShow1 to KShow8.
 M.shows=table.freeze({"Sofa","Vitrine","Closet","Table","Bed","Dresser","Chair","Stool"})
 -- Price levels in percent of the dealer price, and how many customers of a hundred accept them.
 M.LEVELS=table.freeze({100,115,130,150,175})
 M.ACCEPT=table.freeze({100,95,85,55,25})
 M.LEVEL=2
 M.staff=table.freeze({Cashier=true,Handout=true,Stocker=true})
 function M.marketOpen(s) return s.built.KShow1==true end
 function M.priceLevel(s,kind) return s.prices[kind] or M.LEVEL end
 -- Luxury furniture sells at the same level of its own dealer price.
 function M.marketPrice(s,kind,stage)
  return math.floor(M.quote({id=if M.basicOf[stage] then "Normal"..kind.."luxe1" else "Normal1",stage=if M.basicOf[stage] then "Karton" else cartons[kind]},s).value*M.LEVELS[M.priceLevel(s,kind)]/100+.5)
 end
 function M.marketStock(s,stage)
  local n=0
  for _,b in s.profile.batches do if h.placeOf[b.locationId]=="KShelf" and M.stage(b)==stage then n+=M.units(b) end end
  return n
 end
 -- Units nobody has decided for yet.
 function M.marketFree(s,stage) return M.marketStock(s,stage)-(s.reserved[stage] or 0) end
 local function reserve(s,stage,n) s.reserved[stage]=math.max(0,(s.reserved[stage] or 0)+n) if s.reserved[stage]==0 then s.reserved[stage]=nil end end
 -- A customer in front of sample i decides. roll is 0 to 100. Buy keeps one unit for them and the price they saw.
 function M.marketDecide(s,i,roll)
  local kind=M.shows[i]
  if not kind or not s.built["KShow"..i] then return "Empty" end
  local stage=cartons[kind]
  if roll>=M.ACCEPT[M.priceLevel(s,kind)] then return "Price",stage end
  local fine=M.luxuryOf[kind]
  if fine and M.marketFree(s,fine)>0 then stage=fine end
  if M.marketFree(s,stage)<1 then return "Empty",stage end
  reserve(s,stage,1)
  return "Buy",stage,M.marketPrice(s,kind,stage)
 end
 function M.marketCancel(s,stage) reserve(s,stage,-1) end
 -- The next customer at the till or the desk. The counters serve one at a time.
 function M.marketCall(s,counter,stage,price)
  s.waiting[counter]=stage
  if counter=="KTill" then s.offer=price end
 end
 -- One pass over all packages: the furniture of a place, single pieces first, then by its slot.
 local function find(s,place,stage,limit)
  if place=="Rack" then place=s.vehicle or "Quad" end
  local best,n
  for _,b in s.profile.batches do
   if h.placeOf[b.locationId]~=place then continue end
   local own,units=M.stage(b),M.units(b)
   if units>limit or (if stage then own~=stage else not kinds[own]) then continue end
   if not best or units<n or units==n and b.locationId<best.locationId then best,n=b,units end
  end
  return best
 end
 local function packed(s,place) return find(s,place,nil,2) end
 -- What the owner takes back: never a unit a customer waits for.
 local function takeable(s)
  local space=2-M.used(s,"Hand")
  for _,kind in M.shows do
   for _,stage in {cartons[kind],M.luxuryOf[kind]} do
    local b=find(s,"KShelf",stage,space)
    if space>0 and b and M.units(b)<=M.marketFree(s,stage) then return b end
   end
  end
 end
 M.marketIds={KShelf=true,KTill=true,KDesk=true}
 function M.marketStation(s,id)
  if not s.built[id] then return nil end
  if id=="KShelf" then
   local r={state="Idle",stock=M.used(s,id),limit=M.capacity(s,id)}
   for _,row in {{"Hand","KShelfPut"},{"Rack","KShelfUnload"}} do
    local b=packed(s,row[1])
    if b and M.free(s,id,M.units(b)) then r.state,r.action,r.source="Fill",row[2],row[1] break end
   end
   if takeable(s) then
    if r.action then r.other="KShelfTake" else r.state,r.action="Ready","KShelfTake" end
   end
   return r
  end
  local till=id=="KTill"
  local r={state=if M.hired(s,if till then "Cashier" else "Handout") then "Crew" else "Idle",stock=0}
  if r.state=="Idle" and s.waiting[id] then r.state,r.action="Work",if till then "MarketPay" else "MarketHand" end
  return r
 end
 -- Deliveries: Deliver is the truck of the hardware store, Fetch the own one with its driver.
 M.trucks=table.freeze({Deliver={part="OrderDesk",seconds=60,fee=15},Fetch={part="DriverTruck",seconds=120,fee=0}})
 -- The single supplies are only ordered by the office itself.
 local set={"Screws","Paint","Wrap"}
 M.goods=table.freeze({Wood1={pallets=1,price=576},Wood3={pallets=3,price=1640},Set={packs=4,price=0,kinds=set},
  Screws={packs=12,price=0,kinds={"Screws"}},Paint={packs=12,price=0,kinds={"Paint"}},Wrap={packs=12,price=0,kinds={"Wrap"}}})
 local shelves={"HallShelf","HallShelfB","HallShelfC"}
 M.orderList=table.freeze({"Wood1","Wood3","Set"})
 function M.orderPrice(way,what)
  local row=M.goods[what]
  local price=row.price
  if row.packs then for _,kind in row.kinds do price+=M.supplies[kind].price[2]*row.packs end end
  return price+math.ceil(price*M.trucks[way].fee/100)
 end
 local function shelfRoom(s)
  local n=0
  for _,shelf in shelves do if s.built[shelf] then n+=M.capacity(s,shelf)-M.used(s,shelf) end end
  return n
 end
 -- Reason why an order cannot be placed now, nil when it can.
 function M.orderBlock(s,way,what)
  local truck,row=M.trucks[way],M.goods[what]
  if not truck or not row or not s.built[truck.part] then return "Locked" end
  if s.trips[way] or M.used(s,way)>0 then return "OnTheWay" end
  local wood,supplies=0,0
  for other in M.trucks do for _,b in s.profile.batches do if h.placeOf[b.locationId]==other then
   if M.stage(b)=="Holzpaket" then wood+=M.units(b) else supplies+=M.units(b) end end end end
  if row.pallets then
   if not s.built.Lift2 then return "Locked" end
   -- The storage must have a place for every pallet on the way.
   if wood//24+row.pallets>M.storeRoom(s) then return "StoreFull" end
  else
   local any=false
   for _,shelf in shelves do any=any or s.built[shelf]==true end
   if not any then return "NoShelf" end
   if shelfRoom(s)<supplies+row.packs*#row.kinds*2 then return "ShelfFull" end
   for _,kind in row.kinds do
    local open=M.open(s,kind)
    if not open or M.supplied(s,kind)+M.supplies[kind].uses[2]*row.packs>open then return "Stocked" end
   end
  end
 end
 -- Part of M.act: whether the id belongs here, the reason of a refusal, payout and the furniture sold.
 function M.marketAct(s,c,id,pay,now)
  local p=c.profile
  if id=="KShelfPut" or id=="KShelfUnload" then
   if not s.built.KShelf then return true,"Locked" end
   local from=if id=="KShelfPut" then "Hand" else "Rack"
   local moved=0
   while true do
    local b=packed(c,from)
    local slot=b and free(c,"KShelf",M.units(b))
    if not slot then break end
    b.locationId=slot moved+=1
   end
   if moved==0 then return true,if packed(c,from) then "ShelfFull" else "NeedPacked" end
   return true
  elseif id=="KShelfTake" then
   if not s.built.KShelf then return true,"Locked" end
   local b=takeable(s)
   if not b then return true,if M.used(s,"KShelf")==0 then "Empty" elseif M.used(s,"Hand")>=2 then "Full" else "Reserved" end
   p.batches[b.id].locationId=free(c,"Hand",M.units(b))
   return true
  elseif id=="MarketPay" then
   local stage=s.waiting.KTill
   if not stage then return true,"NoCustomer" end
   local b=find(c,"KShelf",stage,2)
   if not b then return true,"Empty" end
   local master=M.master(b)
   local value=math.floor((s.offer or M.marketPrice(s,kinds[stage],stage))*(if master then M.MASTER else 1)+.5)
   p.batches[b.id]=nil
   if M.units(b)==2 then
    -- One of two pieces leaves, the other one stays under the same number.
    b.id="Normal"..b.id:sub(6)
    p.batches[b.id]=b
   end
   p.money+=value
   return true,nil,value,stage,function() s.waiting.KTill=nil s.offer=nil reserve(s,stage,-1) end,master
  elseif id=="MarketHand" then
   if not s.waiting.KDesk then return true,"NoCustomer" end
   return true,nil,nil,nil,function() s.waiting.KDesk=nil end
  end
  local kind,level=id:match("^Price(%u%l+)([1-5])$")
  if kind then
   level=tonumber(level)
   if not cartons[kind] or not s.built.KShelf then return true,"Locked" end
   return true,nil,nil,nil,function() s.prices[kind]=if level==M.LEVEL then nil else level end
  end
  local way,what=id:match("^Order(%u%l+)(%u%l+%d?)$")
  if not way then return false end
  local reason=M.orderBlock(s,way,what) or pay(M.orderPrice(way,what))
  if reason then return true,reason end
  local row,n=M.goods[what],0
  local function add(supply)
   n+=1
   local uid="Large"..supply..p.revision+n
   p.batches[uid]=h.batch(uid,p.ownerUserId,free(c,way,2))
  end
  if row.pallets then for _=1,row.pallets*12 do add("") end
  else for _,supply in row.kinds do for _=1,row.packs do add(supply) end end end
  p.revision+=n-1
  return true,nil,nil,nil,function() s.trips[way]={state="way",due=now+M.trucks[way].seconds} end
 end
 -- Trucks after loading the profile: what is on board starts the trip again.
 function M.resumeTrips(s,now)
  for way,truck in M.trucks do if M.used(s,way)>0 then s.trips[way]={state="way",due=now+truck.seconds} end end
 end
 local UNLOAD,LEAVE=4,9
 -- One tick of both trucks. clear says whether dock 1 is free of the owner's truck. True when goods moved or a truck got on.
 -- States: way, wait (in front of the dock), come, dock and leave. Only one truck uses the dock at a time.
 function M.tripStep(s,now,clear)
  local moved=false
  for _,way in {"Deliver","Fetch"} do
   local t=s.trips[way]
   if not t or now<t.due then continue end
   if t.state=="way" or t.state=="wait" then
    if clear and not s.visitor then s.visitor=way t.state="come" t.due=now+LEAVE moved=true
    elseif t.state=="way" then t.state="wait" moved=true end
   elseif t.state=="come" then t.state="dock" t.due=now+UNLOAD moved=true
   elseif t.state=="dock" then
    if M.used(s,way)==0 then t.state="leave" t.due=now+LEAVE moved=true continue end
    -- Wood waits for the forklift, supplies go to the emptiest hall shelf.
    local b
    for _,own in s.profile.batches do if h.placeOf[own.locationId]==way then b=own break end end
    if M.stage(b)=="Holzpaket" then continue end
    local to,most
    for _,shelf in shelves do
     local room=if s.built[shelf] then M.capacity(s,shelf)-M.used(s,shelf) else 0
     if room>(most or 0) and M.free(s,shelf,2) then to,most=shelf,room end
    end
    if to then
     local c,p=h.copy(s)
     p.batches[b.id].locationId=free(c,to,2)
     h.commit(s,c)
     moved=true t.due=now+1
    end
   else s.trips[way]=nil s.visitor=nil moved=true end
  end
  return moved
 end
 -- Market helper: finished packages from the central storage to the market shelf, the scarcest furniture first.
 function M.staffPlan(s,id)
  if not M.hired(s,id) then return nil end
  if id~="Stocker" then
   local counter=if id=="Cashier" then "KTill" else "KDesk"
   return {action="Wait",reason=if s.waiting[counter] then "working" else "waitNext",spot=counter}
  end
  local c=at(s.profile,"CrewStocker")
  if c then
   local slot=free(s,"KShelf",M.units(c))
   if slot then return {action="Store",batch=c.id,spot=slot} end
   return {action="Wait",reason="shelfFull",spot="KShelf1_1"}
  end
  local shown=0
  for i in M.shows do if s.built["KShow"..i] then shown+=1 end end
  local limit=M.capacity(s,"KShelf")//math.max(shown,1)
  local have,stored={},{}
  for _,b in s.profile.batches do
   local place,stage=h.placeOf[b.locationId],M.stage(b)
   if place=="KShelf" then have[kinds[stage]]=(have[kinds[stage]] or 0)+M.units(b)
   elseif place=="Store" and kinds[stage] and (not stored[kinds[stage]] or b.locationId<stored[kinds[stage]].locationId) then stored[kinds[stage]]=b end
  end
  local best,least
  for i,kind in M.shows do
   if not s.built["KShow"..i] then continue end
   local n=have[kind] or 0
   local b=n<limit and (not least or n<least) and stored[kind]
   if b and free(s,"KShelf",M.units(b)) then best,least=b,n end
  end
  if best then return {action="Take",batch=best.id,spot=best.locationId} end
  return {action="Wait",reason="waitNext",spot="KShelf1_1"}
 end
 function M.staffAct(s,plan,id)
  local fresh=M.staffPlan(s,id)
  if not fresh or not plan.batch or fresh.action~=plan.action or fresh.batch~=plan.batch then return false end
  local c,p=h.copy(s)
  local b=p.batches[plan.batch]
  local from=b.locationId
  b.locationId=if plan.action=="Take" then "CrewStocker" else free(s,"KShelf",M.units(b))
  if plan.action=="Take" then h.lastOff(c,from) end
  h.commit(s,c)
  return true
 end
end

-- R1-01 and R2-01: automatic lines, forklift and supply worker. Added to the economy module, which hands over its
-- private helpers. Every place holds one package. A machine that cannot pass its package on keeps it, so a jam
-- grows backwards. Both lines run the same rules with their own places, stocks and switch.
return function(M,h)
 local at,free=h.at,h.free
 local TRAVEL,BELT=1.5,6
 local WOOD="Holzpaket"
 M.PALLETS=10
 -- name starts the action ids, off is the switch in the session, saved its name in the profile.
 M.lines=table.freeze({
  {name="",ids=M.auto,feed="Feed",inn="PalletIn",out="PalletOut",belt="TableBelt",pallet="TablePallet",off="off",saved="Line.Off",link=true},
  {name="Closet",ids=M.closet,feed="ClosetFeed",inn="ClosetIn",out="ClosetOut",belt="ClosetBelt",pallet="ClosetPallet",off="off2",saved="Line2.Off",rack="WoodRack"}
 })
 local lineOf,acts={},{}
 M.lineIds={HallShelf=true}
 for _,L in M.lines do
  L.first,L.last=L.ids[1],L.ids[5]
  for _,id in L.ids do lineOf[id]=L end
  for _,id in {L.feed,L.out,L.pallet} do lineOf[id]=L M.lineIds[id]=true end
  for verb,part in {FeedPut=L.first,Unload=L.first,PalletLoad=L.last,PalletTake=L.last,LineSwitch=L.last} do acts[L.name..verb]={verb,part,L} end
 end
 for _,verb in {"HallPut","HallUnload","HallTake"} do acts[verb]={verb,"HallShelf"} end
 -- The package that machine number i takes next.
 local function source(L,i) return if i==1 then L.feed.."1" else M.stations[L.ids[i-1]].out end
 local function pallets(c,L,n) c.stock[L.pallet]=math.clamp((c.stock[L.pallet] or 0)+n,0,M.PALLETS) end
 local function empty(s,place) return M.used(s,place)==0 end
 -- Both trucks have a tail lift and take whole pallets.
 local function truck(s) return s.vehicle=="Truck" or s.vehicle=="TruckBig" end
 -- One look at the whole line, from the pallet back to the wood. True when something moved.
 local function run(s,L,now)
  if not s.built[L.last] then return false end
  local cur,c,p=s,nil,nil
  local dues={}
  local function due(slot)
   local d=dues[slot]
   if d==nil then d=s.due[slot] end
   return d or 0
  end
  local function ready(slot)
   local b=at(cur.profile,slot)
   return if b and now>=due(slot) then b else nil
  end
  local function edit()
   if not c then c,p=h.copy(s) cur=c end
  end
  local function move(b,slot,wait)
   edit()
   b=p.batches[b.id]
   dues[b.locationId]=false
   b.locationId=slot
   dues[slot]=now+wait
  end
  local belt1,belt2=L.belt.."1",L.belt.."2"
  local last=ready(belt2)
  local slot=last and free(cur,L.out,M.units(last))
  if slot then
   local fresh=empty(cur,L.out)
   if not fresh or (cur.stock[L.pallet] or 0)>0 then
    edit()
    if fresh then pallets(c,L,-1) end
    move(last,slot,0)
    dues[slot]=false
   end
  end
  local hops={{belt1,belt2},{M.stations[L.last].out,belt1}}
  if L.link then table.insert(hops,1,{"TableLink",belt2}) end
  for _,hop in hops do
   local b=ready(hop[1])
   if b and not at(cur.profile,hop[2]) then move(b,hop[2],BELT) end
  end
  -- Cartons only leave the crew while a pallet waits for them. So goods never get stuck behind an empty wallet.
  if L.link and s.built.TableLink and ((s.stock[L.pallet] or 0)>0 or not empty(s,L.out)) then
   for _,id in {"Pack","ChairPack"} do
    local b=M.hired(s,id) and at(cur.profile,M.stations[id].out)
    if b and not at(cur.profile,"TableLink") then move(b,"TableLink",BELT) end
   end
  end
  for i=#L.ids,1,-1 do
   local id=L.ids[i]
   local st=M.stations[id]
   local b=ready(st.work)
   if b and not at(cur.profile,st.out) then
    edit()
    h.convert(p,p.batches[b.id],st)
    dues[st.work]=false
    dues[st.out]=now+TRAVEL
   end
   b=not s[L.off] and ready(source(L,i))
   if b and not at(cur.profile,st.work) then
    local use=(st.uses or 0)*M.units(b)
    if (cur.stock[id] or 0)>=use then
     move(b,st.work,M.seconds(s,id))
     if use>0 then c.stock[id]-=use end
    end
   end
  end
  for i=1,3 do
   local b=at(cur.profile,L.feed..i+1)
   if b and not at(cur.profile,L.feed..i) then move(b,L.feed..i,1) end
  end
  if not at(cur.profile,L.feed.."4") and not empty(cur,L.inn) then
   -- The top layer goes first.
   local list=M.slots(cur,L.inn)
   for i=#list,1,-1 do
    local b=at(cur.profile,list[i])
    if b then move(b,L.feed.."4",1) break end
   end
   if empty(cur,L.inn) then pallets(c,L,1) end
  end
  if not c then return false end
  h.commit(s,c)
  for key,d in dues do s.due[key]=d or nil end
  return true
 end
 function M.line(s,now)
  local moved=false
  for _,L in M.lines do moved=run(s,L,now) or moved end
  return moved
 end
 -- Run, Blocked, NeedSupply, NeedWood, Idle, Off, or Incomplete while machines are missing.
 function M.machine(s,id,now)
  local L=lineOf[id]
  if not s.built[L.last] then return "Incomplete" end
  local st=M.stations[id]
  if at(s.profile,st.work) then return if now<(s.due[st.work] or 0) then "Run" else "Blocked" end
  if s[L.off] then return "Off" end
  local i=table.find(L.ids,id)
  local b=at(s.profile,source(L,i))
  if b and (s.stock[id] or 0)<(st.uses or 0)*M.units(b) then return "NeedSupply" end
  return if not b and i==1 then "NeedWood" else "Idle"
 end
 -- Any supply package in a place. The shelf of the second hall takes nothing else.
 local kinds={"Screws","Paint","Wrap"}
 local function supplies(s,place,limit)
  for _,kind in kinds do
   local b=M.find(s,place,M.supplies[kind].stage,limit)
   if b then return b end
  end
 end
 -- What the owner can do at a line: machines, wood infeed, finished pallet and pallet magazine.
 function M.lineStation(s,id,now)
  if id=="HallShelf" then
   if not s.built.HallShelf then return nil end
   local r={state="Idle",stock=M.used(s,"HallShelf"),limit=M.capacity(s,"HallShelf")}
   local b=supplies(s,"Hand")
   if b and free(s,"HallShelf",M.units(b)) then r.state,r.action,r.source="Fill","HallPut","Hand" return r end
   b=supplies(s,"Rack")
   if b and free(s,"HallShelf",M.units(b)) then r.state,r.action,r.source="Fill","HallUnload","Rack" end
   if supplies(s,"HallShelf",2-M.used(s,"Hand")) then
    if r.action then r.other="HallTake" else r.state,r.action="Ready","HallTake" end
   end
   return r
  end
  local L=lineOf[id]
  if id==L.feed then
   if not s.built[L.first] then return nil end
   local r={state="NeedWood",stock=M.used(s,L.feed)+M.used(s,L.inn),limit=8+(if s.built[L.inn] then 24 else 0)}
   if L.rack and s.built[L.rack] then r.stock+=M.used(s,L.rack) r.limit+=M.capacity(s,L.rack) end
   if r.stock>0 then r.state="Idle" end
   local b=M.find(s,"Hand",WOOD)
   if b and free(s,L.feed,M.units(b)) then r.state,r.action,r.source="Fill",L.name.."FeedPut","Hand" return r end
   b=M.find(s,"Rack",WOOD)
   if b and (free(s,L.feed,M.units(b)) or s.built[L.inn] and truck(s) and free(s,L.inn,M.units(b))) then
    r.state,r.action,r.source="Fill",L.name.."Unload","Rack"
   end
   return r
  elseif id==L.out then
   if not s.built[L.last] then return nil end
   local r={state="Idle",stock=M.used(s,L.out),limit=24}
   local b=M.find(s,L.out)
   if b then
    r.state="Ready"
    if free(s,"Rack",M.units(b)) then r.action,r.source=L.name.."PalletLoad","Rack" end
    if free(s,"Hand",M.units(b)) then r.other=L.name.."PalletTake" end
   elseif (s.stock[L.pallet] or 0)==0 then r.state="NeedPallet" end
   return r
  end
  local fill=M.fills[id]
  local part=fill and fill.part or id
  if not s.built[part] then return nil end
  local r={state=if id==L.pallet then "Idle" else M.machine(s,id,now),stock=s.stock[id] or 0,limit=fill and fill.limit}
  if fill then
   local pack,place=h.refill(s,id,h.held)
   if pack then r.state,r.action,r.source="Fill",id.."Fill",place return r end
   if id==L.pallet and r.stock==0 then r.state="NeedPallet" end
  end
  if id==L.first and s.built[L.last] then r.action=L.name.."LineSwitch" end
  return r
 end
 -- Part of M.act. Returns whether the id belongs here and the reason of a refusal.
 function M.lineAct(s,c,id)
  local row=acts[id]
  if not row then return false end
  local verb,L=row[1],row[3]
  if not s.built[row[2]] then return true,"Locked" end
  if verb=="LineSwitch" then return true,nil,L.off end
  local hall=L==nil
  local put=verb=="FeedPut" or verb=="Unload" or verb=="HallPut" or verb=="HallUnload"
  local from=if verb=="FeedPut" or verb=="HallPut" then "Hand" elseif put then "Rack" elseif hall then "HallShelf" else L.out
  local function next(limit)
   if hall then return supplies(c,from,limit) end
   return M.find(c,from,if put then WOOD else nil)
  end
  local moved=0
  repeat
   local b=next(if verb=="HallTake" then 2-M.used(c,"Hand") else nil)
   if not b then break end
   local n=M.units(b)
   local slot
   if not put then slot=free(c,if verb=="PalletLoad" then "Rack" else "Hand",n)
   elseif hall then slot=free(c,"HallShelf",n)
   else
    slot=free(c,L.feed,n)
    -- A whole pallet needs the tail lift of a truck.
    if verb=="Unload" and s.built[L.inn] and truck(c) then slot=free(c,L.inn,n) or slot end
   end
   if not slot then break end
   b.locationId=slot
   moved+=1
  until verb=="PalletTake" or verb=="HallTake"
  if moved==0 then return true,if next() then "Full" else "Empty" end
  if hall then return true end
  -- The last goods stay sellable until there is money for screws, paint and wrap.
  if put and c.profile.money<M.RESERVE and not h.goods(c.profile) then return true,"Reserve" end
  -- The truck takes the pallet along, otherwise it goes back to the magazine.
  if not put and empty(c,L.out) and not (verb=="PalletLoad" and truck(c)) then pallets(c,L,1) end
  return true
 end
 -- Forklift (R2-01). A pallet is a group of twelve pairs. It stays booked at its old place until it is set down.
 local closet=M.lines[2]
 local function group(s,place,n)
  local list={}
  for i,slot in M.slots(s,place) do if (i-1)//24+1==n then list[slot]=#list+1 table.insert(list,slot) end end
  return list
 end
 local function look(s,place,n)
  local units,wood=0,true
  local list=group(s,place,n)
  for _,b in s.profile.batches do
   if list[b.locationId] then units+=M.units(b) wood=wood and M.stage(b)==WOOD end
  end
  return units,wood
 end
 -- docked says whether the parked big truck is within reach. Feeding the line comes first, then unloading, then loading.
 function M.liftPlan(s,docked)
  if not s.built.Lift then return nil end
  local big=docked and s.built.TruckBig
  -- Same rule as at the infeed: the last money buys supplies, the wood stays sellable.
  local unload=big and s.profile.money>=M.RESERVE
  local function first(place,want)
   for n=1,3 do
    local units,wood=look(s,place,n)
    if want=="wood" and units>0 and wood or want=="empty" and units==0 then return n end
   end
  end
  local function plan(from,a,to,b) return {from=from,a=a,to=to,b=b} end
  local rack=first("WoodRack","wood")
  local load=unload and first("TruckBig","wood")
  if empty(s,closet.inn) then
   if rack then return plan("WoodRack",rack,closet.inn,1) end
   if load then return plan("TruckBig",load,closet.inn,1) end
  end
  if load then
   local place=first("WoodRack","empty")
   if place then return plan("TruckBig",load,"WoodRack",place) end
  end
  if big and M.used(s,closet.out)==24 then
   local place=first("TruckBig","empty")
   if place then return plan(closet.out,1,"TruckBig",place) end
  end
  return nil
 end
 -- The packages of a planned pallet, for the picture on the fork.
 function M.liftLoad(s,plan)
  local list=group(s,plan.from,plan.a)
  local found={}
  for id,b in s.profile.batches do if list[b.locationId] then found[id]=list[b.locationId] end end
  return found
 end
 -- Refused when the truck has left, the goods are gone or the target is taken by now.
 function M.liftAct(s,plan,docked)
  if not s.built.Lift or (plan.from=="TruckBig" or plan.to=="TruckBig") and not (docked and s.built.TruckBig) then return false end
  local units,wood=look(s,plan.from,plan.a)
  if units==0 or look(s,plan.to,plan.b)>0 or plan.to~="TruckBig" and not wood then return false end
  local c,p=h.copy(s)
  local from,to=group(s,plan.from,plan.a),group(s,plan.to,plan.b)
  for _,b in p.batches do
   local n=from[b.locationId]
   if n then b.locationId=to[n] end
  end
  h.commit(s,c)
  return true
 end
 -- Supply worker of the second hall: from the hall shelf to the machine with the lowest stock.
 function M.porterPlan(s)
  if not M.hired(s,"Porter") then return nil end
  local function gap(id) return M.fills[id].limit-(s.stock[id] or 0) end
  local c=at(s.profile,"CrewPorter")
  if c then
   for _,id in closet.ids do
    local supply=M.supplies[M.stations[id].supply]
    if supply and s.built[id] and supply.stage==M.stage(c) and gap(id)>=supply.uses[M.units(c)] then
     return {action="Fill",batch=c.id,spot=M.stations[id].work,station=id}
    end
   end
   local slot=free(s,"HallShelf",M.units(c))
   if slot then return {action="Store",batch=c.id,spot=slot} end
   return {action="Wait",reason="shelfFull",spot="HallShelf1_1"}
  end
  local list,low={},false
  for _,id in closet.ids do
   if M.stations[id].supply and s.built[id] then
    table.insert(list,id)
    low=low or (s.stock[id] or 0)<M.stations[id].uses*2
   end
  end
  table.sort(list,function(a,b)
   local x,y=(s.stock[a] or 0)/M.fills[a].limit,(s.stock[b] or 0)/M.fills[b].limit
   return if x~=y then x<y else a<b
  end)
  for _,id in list do
   local supply=M.supplies[M.stations[id].supply]
   local b=M.find(s,"HallShelf",supply.stage,if gap(id)>=supply.uses[2] then 2 elseif gap(id)>=supply.uses[1] then 1 else 0)
   if b then return {action="Take",batch=b.id,spot=b.locationId} end
  end
  return {action="Wait",reason=if low then "needSupply" else "waitNext",spot="HallShelf1_1"}
 end
 function M.porterAct(s,plan)
  local fresh=M.porterPlan(s)
  if not fresh or not plan.batch or fresh.action~=plan.action or fresh.batch~=plan.batch or fresh.station~=plan.station then return false end
  local c,p=h.copy(s)
  local b=p.batches[plan.batch]
  if plan.action=="Take" then b.locationId="CrewPorter"
  elseif plan.action=="Store" then b.locationId=free(s,"HallShelf",M.units(b))
  else
   p.batches[b.id]=nil
   c.stock[plan.station]=(c.stock[plan.station] or 0)+M.supplies[M.stations[plan.station].supply].uses[M.units(b)]
  end
  h.commit(s,c)
  return true
 end
end

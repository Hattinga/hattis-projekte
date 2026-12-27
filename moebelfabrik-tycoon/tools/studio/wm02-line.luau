-- R1-01 to R5-01: automatic lines, forklift and supply worker. Added to the economy module, which hands over its
-- private helpers. Every place holds one package. A machine that cannot pass its package on keeps it, so a jam
-- grows backwards. Both lines run the same rules with their own places, stocks and switch.
return function(M,h)
 local at,free=h.at,h.free
 -- LINK: the table line shares its last belt with the cartons of the crew, so both go faster there. GATE: one gripper serves two lines.
 -- OP01Motion shows the same ways a little faster (slide).
 local TRAVEL,BELT,GATE=1.5,6,3
 local LINK={belt=5,own=4.4,crew=3}
 local WOOD="Holzpaket"
 M.PALLETS=10
 -- Share of the working time after which a package looks finished, below the tool of the machine (op01-machine.luau).
 M.SWAP=table.freeze({Saw=.76,Sand=.84,Assemble=.48,Paint=.5,Pack=.3})
 -- Seconds until a package has slid into a machine: the wood comes from the infeed outside.
 function M.slideTime(s,id) return math.clamp(if id:find("Saw$") then 2.8 else 1.1,.9,M.seconds(s,id)*.4) end
 -- True for a package in a machine that already looks finished.
 function M.halfDone(s,id,now)
  local st=M.stations[id]
  local due=s.due[st.work]
  if not due then return false end
  local span,slide=M.seconds(s,id),M.slideTime(s,id)
  return now>=due-span+slide+(span-slide-.15)*M.SWAP[id:match("^%u%l+(%u%l+)$")]
 end
 -- name starts the action ids, off is the switch in the session, saved its name in the profile.
 M.lines=table.freeze({
  {name="",ids=M.auto,feed="Feed",inn="PalletIn",out="PalletOut",belt="TableBelt",pallet="TablePallet",off="off",saved="Line.Off",link=true},
  {name="Closet",ids=M.closet,feed="ClosetFeed",inn="ClosetIn",out="ClosetOut",belt="ClosetBelt",pallet="ClosetPallet",off="off2",saved="Line2.Off",rack="WoodRack"},
  -- store: the second forklift serves the line. mix: with the palletizer the cartons leave the line there.
  {name="Sofa",ids=M.sofa,feed="SofaFeed",inn="SofaIn",out="SofaOut",belt="SofaBelt",pallet="SofaPallet",off="off3",saved="Line3.Off",store=true,mix=true},
  {name="Vitrine",ids=M.vitrine,feed="VitrineFeed",inn="VitrineIn",out="VitrineOut",belt="VitrineBelt",pallet="VitrinePallet",off="off4",saved="Line4.Off",store=true,mix=true},
  {name="Bed",ids=M.bed,feed="BedFeed",inn="BedIn",out="BedOut",belt="BedBelt",pallet="BedPallet",off="off5",saved="Line5.Off",store=true},
  {name="Dresser",ids=M.dresser,feed="DresserFeed",inn="DresserIn",out="DresserOut",belt="DresserBelt",pallet="DresserPallet",off="off6",saved="Line6.Off",store=true}
 })
 M.switches={}
 for _,L in M.lines do M.switches[L.saved]=L.off end
 function M.switchOf(id) for _,L in M.lines do if id==L.name.."LineSwitch" then return L.off end end end
 -- Mixed pallet: units as everywhere, plus a weight limit in kilograms per unit.
 M.MIX_UNITS,M.MIX_KG=24,600
 local weight={SofaKarton=30,VitrineKarton=20,SofaLuxusKarton=30,VitrineLuxusKarton=20}
 -- The palletizer has a finished pallet like a line and uses the magazines of both lines.
 local mixer={name="Mix",out="MixOut",pallet="SofaPallet",last="Palletizer"}
 local lineOf,acts={},{}
 M.lineIds={Store=true}
 local shelves={HallShelf="Hall",HallShelfB="HallB",HallShelfC="HallC"}
 for shelf in shelves do M.lineIds[shelf]=true end
 for _,L in M.lines do
  L.first,L.last=L.ids[1],L.ids[5]
  L.kind=L.first:match("^%u%l+")
  for _,id in L.ids do lineOf[id]=L end
  for _,id in {L.feed,L.out,L.pallet} do lineOf[id]=L M.lineIds[id]=true end
  for verb,part in {FeedPut=L.first,Unload=L.first,PalletLoad=L.last,PalletTake=L.last,LineSwitch=L.last} do acts[L.name..verb]={verb,part,L} end
 end
 lineOf.MixOut=mixer M.lineIds.MixOut=true
 for _,verb in {"PalletLoad","PalletTake"} do acts["Mix"..verb]={verb,"Palletizer",mixer} end
 for _,verb in {"Put","Unload","Take"} do
  for shelf,name in shelves do acts[name..verb]={"Hall"..verb,shelf,nil,shelf} end
 end
 -- The package that machine number i takes next.
 local function source(L,i) return if i==1 then L.feed.."1" else M.stations[L.ids[i-1]].out end
 local function pallets(c,L,n) c.stock[L.pallet]=math.clamp((c.stock[L.pallet] or 0)+n,0,M.PALLETS) end
 local function empty(s,place) return M.used(s,place)==0 end
 -- A pallet is a group of twelve pairs. The names of the places never change.
 local groups={}
 local function group(s,place,n)
  local key=place..n
  local list=groups[key]
  if not list then
   list={}
   for i,slot in M.slots(s,place) do if (i-1)//24+1==n then list[slot]=#list+1 table.insert(list,slot) end end
   groups[key]=list
  end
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
 -- Both trucks have a tail lift and take whole pallets.
 local function truck(s) return s.vehicle=="Truck" or s.vehicle=="TruckBig" end
 local mix
 -- One look at the whole line, from the pallet back to the wood. True when something moved.
 local function run(s,L,now)
  if not s.built[L.last] then return false end
  local cur,c,p=s,nil,nil
  local dues,made,packed={},0,0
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
  -- With the palletizer the last belt waits for it.
  local last=not (L.mix and s.built.Palletizer) and ready(belt2)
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
  local hops={{belt1,belt2,if L.link then LINK.own else BELT},{M.stations[L.last].out,belt1,if L.link then LINK.belt else BELT}}
  -- The carton that has waited longer goes first, so neither side starves.
  if L.link then table.insert(hops,if at(s.profile,belt1) and due(belt1)<due("TableLink") then 2 else 1,{"TableLink",belt2,LINK.crew}) end
  for _,hop in hops do
   local b=ready(hop[1])
   if b and not at(cur.profile,hop[2]) then move(b,hop[2],hop[3]) end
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
    h.convert(p,p.batches[b.id],st,if id==L.last and s.built[L.kind.."Lux"] then L.kind else nil)
    if id==L.last then made+=M.units(b) packed+=1 h.crown(s,p,at(p,st.out),packed) end
    dues[st.work]=false
    dues[st.out]=now+TRAVEL
   end
   b=not s[L.off] and ready(source(L,i))
   if b and not at(cur.profile,st.work) then
    local use=M.uses(s,id)*M.units(b)
    if (cur.stock[id] or 0)>=use then
     move(b,st.work,M.seconds(s,id))
     if use>0 then c.stock[id]-=use end
    end
   end
  end
  for i=1,3 do
   local b=ready(L.feed..i+1)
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
  if made>0 then h.life(s,"produced",made) h.life(s,"packed",packed) end
  for key,d in dues do s.due[key]=d or nil end
  return true
 end
 -- Units and kilograms on the mixed pallet.
 function M.mixed(s)
  local units,kg=0,0
  local list=group(s,"MixOut",1)
  for _,b in s.profile.batches do
   if list[b.locationId] then units+=M.units(b) kg+=M.units(b)*(weight[M.stage(b)] or 0) end
  end
  return units,kg
 end
 local function fits(s,b)
  local units,kg=M.mixed(s)
  return units+M.units(b)<=M.MIX_UNITS and kg+M.units(b)*weight[M.stage(b)]<=M.MIX_KG and free(s,"MixOut",M.units(b)) or nil
 end
 -- Closed when nothing more fits, or the next carton does not. Nothing lighter goes first.
 function M.mixClosed(s)
  local units,kg=M.mixed(s)
  if units==0 then return false end
  local b=at(s.profile,"MixGate")
  return units>=M.MIX_UNITS or kg+20>M.MIX_KG or b~=nil and not fits(s,b)
 end
 -- The palletizer takes the cartons of both lines in the order of their arrival. An empty pallet comes from
 -- the magazines of the lines.
 function mix(s,now)
  if not s.built.Palletizer then return false end
  local cur,c,p=s,nil,nil
  local due={}
  local function edit() if not c then c,p=h.copy(s) cur=c end end
  local b=at(s.profile,"MixGate")
  if b and now>=(s.due.MixGate or 0) then
   local slot=fits(s,b)
   local magazine
   if slot and empty(s,"MixOut") then
    for _,id in {"SofaPallet","VitrinePallet"} do if (s.stock[id] or 0)>0 then magazine=id break end end
    if not magazine then slot=nil end
   end
   if slot then
    edit()
    if magazine then c.stock[magazine]-=1 end
    p.batches[b.id].locationId=slot
    due.MixGate=false
   end
  end
  if not at(cur.profile,"MixGate") then
   local first,time
   for _,slot in {"SofaBelt2","VitrineBelt2"} do
    local t=s.due[slot] or 0
    if now>=t and (not first or t<time) and at(s.profile,slot) then first,time=slot,t end
   end
   if first then
    edit()
    p.batches[at(s.profile,first).id].locationId="MixGate"
    due[first]=false due.MixGate=now+GATE
   end
  end
  if not c then return false end
  h.commit(s,c)
  for key,d in due do s.due[key]=d or nil end
  return true
 end
 function M.line(s,now)
  local moved=false
  for _,L in M.lines do
   moved=run(s,L,now) or moved
   if not s.built[L.last] then continue end
   for _,id in L.ids do
    local half=M.halfDone(s,id,now)
    if half~=(s.half[id]==true) then s.half[id]=half moved=true end
   end
  end
  return mix(s,now) or moved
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
  if b and (s.stock[id] or 0)<M.uses(s,id)*M.units(b) then return "NeedSupply" end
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
 -- What the owner takes out of the central storage: finished goods before wood.
 local function stored(s)
  local best,first
  for _,b in s.profile.batches do
   local pair,side=b.locationId:match("^Store(%d+)_(%d)")
   if pair then
    local n=pair*2+side+(if M.stage(b)==WOOD then 1000 else 0)
    if not first or n<first then best,first=b,n end
   end
  end
  return best
 end
 -- What the owner can do at a line: machines, wood infeed, finished pallet and pallet magazine.
 function M.lineStation(s,id,now)
  if id=="Store" then
   if not s.built.Lift2 then return nil end
   local r={state="Idle",stock=M.used(s,"Store"),limit=M.capacity(s,"Store")}
   local b=stored(s)
   if b then r.state="Ready" if free(s,"Hand",M.units(b)) then r.action="StoreTake" end end
   return r
  end
  if shelves[id] then
   if not s.built[id] then return nil end
   local verb=shelves[id]
   local r={state="Idle",stock=M.used(s,id),limit=M.capacity(s,id)}
   local b=supplies(s,"Hand")
   if b and free(s,id,M.units(b)) then r.state,r.action,r.source="Fill",verb.."Put","Hand" return r end
   b=supplies(s,"Rack")
   if b and free(s,id,M.units(b)) then r.state,r.action,r.source="Fill",verb.."Unload","Rack" end
   if supplies(s,id,2-M.used(s,"Hand")) then
    if r.action then r.other=verb.."Take" else r.state,r.action="Ready",verb.."Take" end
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
   if L==mixer then r.weight,r.most=select(2,M.mixed(s)),M.MIX_KG end
   local b=M.find(s,L.out)
   if b then
    r.state="Ready"
    if free(s,"Rack",M.units(b)) then r.action,r.source=L.name.."PalletLoad","Rack" end
    if free(s,"Hand",M.units(b)) then r.other=L.name.."PalletTake" end
   elseif (s.stock[L.pallet] or 0)==0 and (L~=mixer or (s.stock.VitrinePallet or 0)==0) then r.state="NeedPallet" end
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
 -- After the last package has left a place of the storage its empty pallet goes to a magazine. Only a finished line has one.
 function h.lastOff(c,slot)
  if look(c,"Store",(tonumber(slot:match("^Store(%d+)_"))-1)//12+1)~=0 then return end
  for _,L in M.lines do if L.mix and c.built[L.last] then pallets(c,L,1) return end end
 end
 -- Part of M.act. Returns whether the id belongs here and the reason of a refusal.
 function M.lineAct(s,c,id)
  if id=="StoreTake" then
   if not s.built.Lift2 then return true,"Locked" end
   local b=stored(c)
   local slot=b and free(c,"Hand",M.units(b))
   if not slot then return true,if b then "Full" else "Empty" end
   local from=b.locationId
   b.locationId=slot
   h.lastOff(c,from)
   return true
  end
  local row=acts[id]
  if not row then return false end
  local verb,L,shelf=row[1],row[3],row[4]
  if not s.built[row[2]] then return true,"Locked" end
  if verb=="LineSwitch" then return true,nil,L.off end
  local hall=L==nil
  local put=verb=="FeedPut" or verb=="Unload" or verb=="HallPut" or verb=="HallUnload"
  local from=if verb=="FeedPut" or verb=="HallPut" then "Hand" elseif put then "Rack" elseif hall then shelf else L.out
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
   elseif hall then slot=free(c,shelf,n)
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
 -- A pallet with an odd small carton never reaches 24. It is done when the next carton has no place on it.
 local function done(s,L)
  local n=M.used(s,L.out)
  local b=n>0 and at(s.profile,L.belt.."2")
  return n>=24 or b and not free(s,L.out,M.units(b)) or false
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
  if big and done(s,closet) then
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
 local function carry(s,plan)
  local c,p=h.copy(s)
  local from,to=group(s,plan.from,plan.a),group(s,plan.to,plan.b)
  for _,b in p.batches do
   local n=from[b.locationId]
   if n then b.locationId=to[n] end
  end
  h.commit(s,c)
 end
 -- Refused when the truck has left, the goods are gone or the target is taken by now.
 function M.liftAct(s,plan,docked)
  if not s.built.Lift or (plan.from=="TruckBig" or plan.to=="TruckBig") and not (docked and s.built.TruckBig) then return false end
  local units,wood=look(s,plan.from,plan.a)
  if units==0 or look(s,plan.to,plan.b)>0 or plan.to~="TruckBig" and not wood then return false end
  carry(s,plan)
  return true
 end
 -- Second forklift (R3-01): central storage, docks and the infeeds of the third and fourth hall. dock is the number of the dock with
 -- the parked big truck. Dock 1 unloads wood, dock 2 loads finished goods.
 -- Wood and finished goods both keep room in the storage, so neither can lock out the other.
 local PLACES,MOST_WOOD,MOST_GOODS=12,8,10
 function M.storeRoom(s)
  local gaps,woods=0,0
  for n=1,PLACES do
   local units,pure=look(s,"Store",n)
   if units==0 then gaps+=1 elseif pure then woods+=1 end
  end
  return math.min(gaps,MOST_WOOD-woods)
 end
 function M.woodPallets(s)
  local n=0
  for i=1,PLACES do local units,pure=look(s,"Store",i) if units>0 and pure then n+=1 end end
  return n
 end
 function M.storePlan(s,dock)
  if not s.built.Lift2 then return nil end
  local gap,wood,goods,woods,stocks=nil,nil,nil,0,0
  for n=1,PLACES do
   local units,pure=look(s,"Store",n)
   if units==0 then gap=gap or n
   elseif pure then wood=wood or n woods+=1
   else goods=goods or n stocks+=1 end
  end
  local function plan(from,a,to,b) return {from=from,a=a,to=to,b=b} end
  -- A supply truck at dock 1 is emptied first, so that the dock is free again.
  local visit=s.visitor and s.trips[s.visitor]
  if visit and visit.state=="dock" and gap and woods<MOST_WOOD then
   for n=1,3 do
    local units,pure=look(s,s.visitor,n)
    if units>0 and pure then return plan(s.visitor,n,"Store",gap) end
   end
  end
  if wood then
   -- The line with the least on it comes first, so that both keep running.
   local least,to
   for _,L in M.lines do
    if L.store and s.built[L.inn] and empty(s,L.inn) then
     local units=0
     for _,b in s.profile.batches do if b.locationId:sub(1,#L.name)==L.name then units+=M.units(b) end end
     if not least or units<least then least,to=units,L.inn end
    end
   end
   if to then return plan("Store",wood,to,1) end
  end
  if gap and stocks<MOST_GOODS then
   if s.built.Palletizer and M.mixClosed(s) then return plan("MixOut",1,"Store",gap) end
   -- With the palletizer the old pallets of the lines leave as they are.
   for _,L in M.lines do
    if L.store and (done(s,L) or L.mix and s.built.Palletizer and M.used(s,L.out)>0) then return plan(L.out,1,"Store",gap) end
   end
  end
  if not s.built.TruckBig then return nil end
  if dock==1 and gap and woods<MOST_WOOD and s.profile.money>=M.RESERVE then
   for n=1,3 do
    local units,pure=look(s,"TruckBig",n)
    if units>0 and pure then return plan("TruckBig",n,"Store",gap) end
   end
  elseif dock==2 and s.built.Dock2 and goods then
   for n=1,3 do if look(s,"TruckBig",n)==0 then return plan("Store",goods,"TruckBig",n) end end
  end
  return nil
 end
 -- Refused like M.liftAct when anything has changed on the way.
 function M.storeAct(s,plan,dock)
  if not s.built.Lift2 then return false end
  local units,wood=look(s,plan.from,plan.a)
  if units==0 or look(s,plan.to,plan.b)>0 then return false end
  if M.trucks[plan.from] then
   local visit=s.trips[plan.from]
   if s.visitor~=plan.from or not visit or visit.state~="dock" or not wood then return false end
  elseif plan.from=="TruckBig" then if dock~=1 or not wood then return false end
  elseif plan.to=="TruckBig" then if dock~=2 or not s.built.Dock2 or wood then return false end
  elseif plan.to~="Store" and not wood then return false end
  carry(s,plan)
  return true
 end
 -- Supply worker of a hall: from the hall shelf to the machine with the lowest stock. PorterB and PorterC serve both lines of theirs.
 local function both(a,b) return table.move(b,1,5,6,table.clone(a)) end
 M.porters=table.freeze({Porter={shelf="HallShelf",ids=closet.ids},PorterB={shelf="HallShelfB",ids=both(M.sofa,M.vitrine)},
  PorterC={shelf="HallShelfC",ids=both(M.bed,M.dresser)}})
 function M.porterPlan(s,who)
  who=who or "Porter"
  if not M.hired(s,who) then return nil end
  local shelf,ids=M.porters[who].shelf,M.porters[who].ids
  local function gap(id) return M.fills[id].limit-(s.stock[id] or 0) end
  local c=at(s.profile,"Crew"..who)
  local function level(id) return (s.stock[id] or 0)/M.fills[id].limit end
  if c then
   -- Two machines may take the same supply. The emptier one gets it.
   local to
   for _,id in ids do
    local supply=M.supplies[M.stations[id].supply]
    if supply and s.built[id] and supply.stage==M.stage(c) and gap(id)>=supply.uses[M.units(c)] and (not to or level(id)<level(to)) then to=id end
   end
   if to then return {action="Fill",batch=c.id,spot=M.stations[to].work,station=to} end
   local slot=free(s,shelf,M.units(c))
   if slot then return {action="Store",batch=c.id,spot=slot} end
   return {action="Wait",reason="shelfFull",spot=shelf.."1_1"}
  end
  local list,low={},false
  for _,id in ids do
   if M.stations[id].supply and s.built[id] then
    table.insert(list,id)
    low=low or (s.stock[id] or 0)<M.uses(s,id)*2
   end
  end
  table.sort(list,function(a,b)
   local x,y=level(a),level(b)
   return if x~=y then x<y else a<b
  end)
  for _,id in list do
   local supply=M.supplies[M.stations[id].supply]
   local b=M.find(s,shelf,supply.stage,if gap(id)>=supply.uses[2] then 2 elseif gap(id)>=supply.uses[1] then 1 else 0)
   if b then return {action="Take",batch=b.id,spot=b.locationId} end
  end
  return {action="Wait",reason=if low then "needSupply" else "waitNext",spot=shelf.."1_1"}
 end
 function M.porterAct(s,plan,who)
  who=who or "Porter"
  local fresh=M.porterPlan(s,who)
  if not fresh or not plan.batch or fresh.action~=plan.action or fresh.batch~=plan.batch then return false end
  -- Another machine may be emptier by now. The one he stands at still gets the package as long as it fits.
  if fresh.station~=plan.station and (M.fills[plan.station].limit-(s.stock[plan.station] or 0)<M.supplies[M.stations[plan.station].supply].uses[M.units(s.profile.batches[plan.batch])]) then return false end
  local c,p=h.copy(s)
  local b=p.batches[plan.batch]
  if plan.action=="Take" then b.locationId="Crew"..who
  elseif plan.action=="Store" then b.locationId=free(s,M.porters[who].shelf,M.units(b))
  else
   p.batches[b.id]=nil
   c.stock[plan.station]=(c.stock[plan.station] or 0)+M.supplies[M.stations[plan.station].supply].uses[M.units(b)]
  end
  h.commit(s,c)
  return true
 end
end

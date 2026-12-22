-- R1-01 automatic line for tables. Added to the economy module, which hands over its private helpers.
-- Every place holds one package. A machine that cannot pass its package on keeps it, so a jam grows backwards.
return function(M,h)
 local at,free=h.at,h.free
 local auto=M.auto
 local TRAVEL,BELT=1.5,6
 local WOOD="Holzpaket"
 M.PALLETS=10
 -- The package that machine number i takes next.
 local function source(i) return if i==1 then "Feed1" else M.stations[auto[i-1]].out end
 local function pallets(c,n) c.stock.TablePallet=math.clamp((c.stock.TablePallet or 0)+n,0,M.PALLETS) end
 local function empty(s,place) return M.used(s,place)==0 end
 -- One look at the whole line, from the pallet back to the wood. True when something moved.
 function M.line(s,now)
  if not s.built.TablePack then return false end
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
  local last=ready("TableBelt2")
  local slot=last and free(cur,"PalletOut",M.units(last))
  if slot then
   local fresh=empty(cur,"PalletOut")
   if not fresh or (cur.stock.TablePallet or 0)>0 then
    edit()
    if fresh then pallets(c,-1) end
    move(last,slot,0)
    dues[slot]=false
   end
  end
  for _,hop in {{"TableLink","TableBelt2"},{"TableBelt1","TableBelt2"},{M.stations.TablePack.out,"TableBelt1"}} do
   local b=ready(hop[1])
   if b and not at(cur.profile,hop[2]) then move(b,hop[2],BELT) end
  end
  -- Cartons only leave the crew while a pallet waits for them. So goods never get stuck behind an empty wallet.
  if s.built.TableLink and ((s.stock.TablePallet or 0)>0 or not empty(s,"PalletOut")) then
   for _,id in {"Pack","ChairPack"} do
    local b=M.hired(s,id) and at(cur.profile,M.stations[id].out)
    if b and not at(cur.profile,"TableLink") then move(b,"TableLink",BELT) end
   end
  end
  for i=#auto,1,-1 do
   local id=auto[i]
   local st=M.stations[id]
   local b=ready(st.work)
   if b and not at(cur.profile,st.out) then
    edit()
    h.convert(p,p.batches[b.id],st)
    dues[st.work]=false
    dues[st.out]=now+TRAVEL
   end
   b=not s.off and ready(source(i))
   if b and not at(cur.profile,st.work) then
    local use=(st.uses or 0)*M.units(b)
    if (cur.stock[id] or 0)>=use then
     move(b,st.work,M.seconds(s,id))
     if use>0 then c.stock[id]-=use end
    end
   end
  end
  for i=1,3 do
   local b=at(cur.profile,"Feed"..i+1)
   if b and not at(cur.profile,"Feed"..i) then move(b,"Feed"..i,1) end
  end
  if not at(cur.profile,"Feed4") and not empty(cur,"PalletIn") then
   -- The top layer goes first.
   local list=M.slots(cur,"PalletIn")
   for i=#list,1,-1 do
    local b=at(cur.profile,list[i])
    if b then move(b,"Feed4",1) break end
   end
   if empty(cur,"PalletIn") then pallets(c,1) end
  end
  if not c then return false end
  h.commit(s,c)
  for key,d in dues do s.due[key]=d or nil end
  return true
 end
 -- Run, Blocked, NeedSupply, NeedWood, Idle, Off, or Incomplete while machines are missing.
 function M.machine(s,id,now)
  if not s.built.TablePack then return "Incomplete" end
  local st=M.stations[id]
  if at(s.profile,st.work) then return if now<(s.due[st.work] or 0) then "Run" else "Blocked" end
  if s.off then return "Off" end
  local i=table.find(auto,id)
  local b=at(s.profile,source(i))
  if b and (s.stock[id] or 0)<(st.uses or 0)*M.units(b) then return "NeedSupply" end
  return if not b and i==1 then "NeedWood" else "Idle"
 end
 -- What the owner can do at the line: machines, wood infeed, finished pallet and pallet magazine.
 function M.lineStation(s,id,now)
  if id=="Feed" then
   if not s.built.TableSaw then return nil end
   local r={state="NeedWood",stock=M.used(s,"Feed")+M.used(s,"PalletIn"),limit=8+(if s.built.PalletIn then 24 else 0)}
   if r.stock>0 then r.state="Idle" end
   local b=M.find(s,"Hand",WOOD)
   if b and free(s,"Feed",M.units(b)) then r.state,r.action,r.source="Fill","FeedPut","Hand" return r end
   b=M.find(s,"Rack",WOOD)
   if b and (free(s,"Feed",M.units(b)) or s.built.PalletIn and s.vehicle=="Truck" and free(s,"PalletIn",M.units(b))) then
    r.state,r.action,r.source="Fill","Unload","Rack"
   end
   return r
  elseif id=="PalletOut" then
   if not s.built.TablePack then return nil end
   local r={state="Idle",stock=M.used(s,"PalletOut"),limit=24}
   local b=M.find(s,"PalletOut")
   if b then
    r.state="Ready"
    if free(s,"Rack",M.units(b)) then r.action,r.source="PalletLoad","Rack" end
    if free(s,"Hand",M.units(b)) then r.other="PalletTake" end
   elseif (s.stock.TablePallet or 0)==0 then r.state="NeedPallet" end
   return r
  end
  local fill=M.fills[id]
  local part=fill and fill.part or id
  if not s.built[part] then return nil end
  local r={state=if id=="TablePallet" then "Idle" else M.machine(s,id,now),stock=s.stock[id] or 0,limit=fill and fill.limit}
  if fill then
   local pack,place=h.refill(s,id,h.held)
   if pack then r.state,r.action,r.source="Fill",id.."Fill",place return r end
   if id=="TablePallet" and r.stock==0 then r.state="NeedPallet" end
  end
  if id=="TableSaw" and s.built.TablePack then r.action="LineSwitch" end
  return r
 end
 local ids={FeedPut="TableSaw",Unload="TableSaw",PalletLoad="TablePack",PalletTake="TablePack",LineSwitch="TablePack"}
 -- Part of M.act. Returns whether the id belongs here and the reason of a refusal.
 function M.lineAct(s,c,id)
  if not ids[id] then return false end
  if not s.built[ids[id]] then return true,"Locked" end
  if id=="LineSwitch" then return true end
  local put=id=="FeedPut" or id=="Unload"
  local from=if id=="FeedPut" then "Hand" elseif put then "Rack" else "PalletOut"
  local moved=0
  repeat
   local b=M.find(c,from,if put then WOOD else nil)
   if not b then break end
   local n=M.units(b)
   local slot
   if not put then slot=free(c,if id=="PalletLoad" then "Rack" else "Hand",n)
   else
    slot=free(c,"Feed",n)
    -- A whole pallet needs the tail lift of the truck.
    if id=="Unload" and s.built.PalletIn and c.vehicle=="Truck" then slot=free(c,"PalletIn",n) or slot end
   end
   if not slot then break end
   b.locationId=slot
   moved+=1
  until id=="PalletTake"
  if moved==0 then return true,if M.find(c,from,if put then WOOD else nil) then "Full" else "Empty" end
  -- The last goods stay sellable until there is money for screws, paint and wrap.
  if put and c.profile.money<M.RESERVE and not h.goods(c.profile) then return true,"Reserve" end
  -- The truck takes the pallet along, otherwise it goes back to the magazine.
  if not put and empty(c,"PalletOut") and not (id=="PalletLoad" and c.vehicle=="Truck") then pallets(c,1) end
  return true
 end
end

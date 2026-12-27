-- R5-01: reorders of the office, voluntary targets and the figures for the rankings. Added to the economy module
-- like the lines and the market. The luxury finish itself is part of the line.
return function(M,h)
 -- Minimum stock: Wood in pallets of the central storage, Set in quarters of what all stations can hold.
 M.autoMost=table.freeze({Wood=6,Set=3})
 -- Money an order of the office always leaves.
 M.AUTO_CASH=5000
 local set={"Screws","Paint","Wrap"}
 -- Goods of this kind are already on a truck.
 local function coming(s,stage)
  for _,b in s.profile.batches do
   local place=h.placeOf[b.locationId]
   if (place=="Deliver" or place=="Fetch") and M.stage(b)==stage then return true end
  end
  return false
 end
 -- Share of a supply in what a delivery can reach: the machines with a supply worker, their shelves and what is on the way.
 -- Full hand stations say nothing about the halls.
 local function reach(s,kind)
  local supply=M.supplies[kind]
  local most,have=0,0
  for _,row in M.porters do
   for _,id in row.ids do
    if s.built[id] and M.fills[id] and M.fills[id].supply==kind then most+=M.fills[id].limit have+=s.stock[id] or 0 end
   end
  end
  if most==0 then return 1 end
  for _,b in s.profile.batches do
   if M.stage(b)==supply.stage then
    local place=h.placeOf[b.locationId] or b.locationId
    if place:match("^HallShelf") or place:match("^CrewPorter") or place=="Deliver" or place=="Fetch" then have+=supply.uses[M.units(b)] end
   end
  end
  return have/most
 end
 -- What the office would order for one kind of goods. Returns way and order, or nil and the reason:
 -- Off, Enough, OnTheWay, Cash or a reason of M.orderBlock.
 function M.autoPlan(s,goods)
  local level=s.auto[goods]
  if not s.built.AutoOrder or not level then return nil,"Off" end
  local list
  if goods=="Wood" then
   if M.woodPallets(s)>=level then return nil,"Enough" end
   if coming(s,"Holzpaket") then return nil,"OnTheWay" end
   list={"Wood3","Wood1"}
  else
   local scarce={}
   local waiting=false
   for _,kind in set do
    local share=reach(s,kind)
    if share<level/4 and coming(s,M.supplies[kind].stage) then waiting=true
    elseif share<level/4 then table.insert(scarce,{kind,share}) end
   end
   if #scarce==0 then return nil,if waiting then "OnTheWay" else "Enough" end
   -- The scarcest first. If it cannot come, the others do not wait for it.
   table.sort(scarce,function(a,b) return a[2]<b[2] or a[2]==b[2] and a[1]<b[1] end)
   list={}
   for i,row in scarce do list[i]=row[1] end
  end
  local why
  for _,what in list do
   -- The own truck costs no fee. The hardware store steps in while it is away.
   for _,way in {"Fetch","Deliver"} do
    local reason=M.orderBlock(s,way,what)
    if not reason and s.profile.money-M.orderPrice(way,what)<M.AUTO_CASH then reason="Cash" end
    if not reason then return way,what end
    if reason~="OnTheWay" or not why then why=reason end
   end
  end
  return nil,why
 end
 -- One look of the office. Every order is a normal purchase. True when something was ordered.
 function M.autoStep(s,now)
  local done=false
  for _,goods in {"Wood","Set"} do
   local way,what=M.autoPlan(s,goods)
   if way then done=M.act(s,s.profile.ownerUserId,"Order"..way..what,now) or done end
  end
  return done
 end
 -- First steps of a new player for the Roblox funnel, in the order of the game. Returns the highest one reached.
 M.steps=table.freeze({"Joined","Starter kit","Boards cut","First sale","Sanding station","All five stations","Chair line","Factory complete","First restart"})
 function M.step(s)
  if M.legacy(s).run>0 then return 9 end
  if not s.started then return 1 end
  if s.count==M.totalOf(s) then return 8 end
  if s.built.ChairPack then return 7 end
  if s.built.Pack then return 6 end
  if s.built.Sand then return 5 end
  if ((s.progress.life or {}).sold or 0)>0 then return 4 end
  for _,b in s.profile.batches do if b.stage~="Holzpaket" then return 3 end end
  return 2
 end
 -- Voluntary targets from the first restart on. Progress is the growth of the totals since the start of the period.
 M.targetKeys=table.freeze({"sold","produced","revenue"})
 -- Goals of a day per run, about a quarter of an hour at the average income. A week asks for five times as much.
 -- Before the last run a week brings fewer gems, because the restarts pay gems as well.
 M.targets=table.freeze({{10,20,4000},{20,50,10000},{30,100,25000},{60,200,60000},{100,500,150000}})
 M.targetGems=table.freeze({Day={1,1,1,1,1},Week={2,2,2,2,5}})
 local field={Day="d",Week="w"}
 -- New day or week in UTC, weeks start on Monday. True when a period began.
 function M.targetStep(s,unix)
  if M.legacy(s).run<1 then return false end
  local day=unix//86400
  local week=(day+3)//7
  local old=s.progress.targets
  local t=if old then table.clone(old) else {}
  local life=s.progress.life or {}
  local fresh=false
  for span,n in {Day=day,Week=week} do
   local f=field[span]
   -- A clock that runs backwards never opens a target again.
   if not t[f] or n>t[f] then
    fresh=true
    t[f]=n t[f.."Done"]=nil
    for i,key in M.targetKeys do t[f..i]=life[key] end
   end
  end
  if fresh then s.progress.targets=t s.profile.revision+=1 end
  return fresh
 end
 function M.target(s,span,i)
  local t=s.progress.targets
  local run=M.legacy(s).run
  if not t or run<1 then return nil end
  local f=field[span]
  local want=M.targets[run][i]*(if span=="Week" then 5 else 1)
  local have=((s.progress.life or {})[M.targetKeys[i]] or 0)-(t[f..i] or 0)
  return {have=math.min(have,want),want=want,done=bit32.btest(t[f.."Done"] or 0,2^(i-1)),gems=M.targetGems[span][run]}
 end
 function M.targetPaid(s,span,i)
  local t=table.clone(s.progress.targets)
  local f=field[span].."Done"
  t[f]=(t[f] or 0)+2^(i-1)
  s.progress.targets=t
 end
 -- Figures for the rankings.
 function M.wealth(s)
  local n=s.profile.money
  for id in s.built do n+=M.prices[id] or 0 end
  return n
 end
 function M.scores(s)
  local life=s.progress.life or {}
  return {Wealth=math.max(0,M.wealth(s)-M.bought(s)),Revenue=life.revenue or 0,Produced=life.produced or 0}
 end
 -- Part of M.act: whether the id belongs here, the reason of a refusal and what follows the commit.
 function M.finalAct(s,id)
  local goods,level=id:match("^Auto(%u%l+)(%d)$")
  if goods then
   level=tonumber(level)
   if not s.built.AutoOrder then return true,"Locked" end
   if not M.autoMost[goods] or level>M.autoMost[goods] then return true,"Invalid" end
   -- Profiles wants one revision per saved entry.
   return true,nil,function() s.auto[goods]=if level>0 then level else nil end
  end
  local span,i=id:match("^Claim(%u%l+)([1-3])$")
  if not span or not M.targetGems[span] then return false end
  i=tonumber(i)
  local r=M.target(s,span,i)
  if not r then return true,"Locked" end
  if r.done then return true,"Repeated" end
  if r.have<r.want then return true,"Wait" end
  return true,nil,function()
   M.targetPaid(s,span,i)
   local past=table.clone(M.legacy(s))
   past.gems+=r.gems
   s.progress.rebirth=past
  end
 end
end

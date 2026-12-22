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
   local scarce,least=nil,level/4
   local waiting=false
   for _,kind in set do
    local open=M.open(s,kind)
    local share=if open then M.supplied(s,kind)/open else 1
    if share<level/4 and coming(s,M.supplies[kind].stage) then waiting=true
    elseif share<least then scarce,least=kind,share end
   end
   if not scarce then return nil,if waiting then "OnTheWay" else "Enough" end
   list={scarce}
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
 -- Voluntary targets of the last run. Progress is the growth of the totals since the start of the period.
 M.targetKeys=table.freeze({"sold","produced","revenue"})
 M.targets=table.freeze({Day={gems=1,goals={100,500,150000}},Week={gems=5,goals={500,2500,750000}}})
 local field={Day="d",Week="w"}
 -- New day or week in UTC, weeks start on Monday. True when a period began.
 function M.targetStep(s,unix)
  if M.legacy(s).run<5 then return false end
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
  if not t then return nil end
  local f=field[span]
  local want=M.targets[span].goals[i]
  local have=((s.progress.life or {})[M.targetKeys[i]] or 0)-(t[f..i] or 0)
  return {have=math.min(have,want),want=want,done=bit32.btest(t[f.."Done"] or 0,2^(i-1)),gems=M.targets[span].gems}
 end
 -- Figures for the rankings.
 function M.wealth(s)
  local n=s.profile.money
  for id in s.built do n+=M.prices[id] or 0 end
  return n
 end
 function M.scores(s)
  local life=s.progress.life or {}
  return {Wealth=M.wealth(s),Revenue=life.revenue or 0,Produced=life.produced or 0}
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
  if not span or not M.targets[span] then return false end
  i=tonumber(i)
  local r=M.target(s,span,i)
  if not r then return true,"Locked" end
  if r.done then return true,"Repeated" end
  if r.have<r.want then return true,"Wait" end
  return true,nil,function()
   local t=table.clone(s.progress.targets)
   local f=field[span].."Done"
   t[f]=(t[f] or 0)+2^(i-1)
   s.progress.targets=t
   local past=table.clone(M.legacy(s))
   past.gems+=r.gems
   s.progress.rebirth=past
  end
 end
end

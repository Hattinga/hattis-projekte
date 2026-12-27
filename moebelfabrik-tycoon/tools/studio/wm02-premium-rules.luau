-- F9: what a purchase with Robux does to a factory. Added to the economy module like the lines and the market, no services here.
-- progress.shop holds receipts (numbers of the last purchases), boost (seconds left of the big order) and extra (dollars of
-- this run that came from purchases, the rankings leave them out). It exists from the first purchase on.
-- s.double is the pass. It belongs to the account and is asked for on every visit, never saved.
return function(M)
 M.BOOST=900
 -- Share of the money the restart of the current run asks for.
 M.bundles=table.freeze({MoneySmall=.1,MoneyMedium=.35,MoneyLarge=1})
 local KEEP=100
 local none=table.freeze({})
 -- The tables of a save are replaced, never changed: a write may be reading them.
 local function change(s)
  local shop=table.clone(s.progress.shop or none)
  s.progress.shop=shop
  return shop
 end
 function M.boost(s) return (s.progress.shop or none).boost or 0 end
 -- How often a sale is paid on top of its normal price. Pass and big order add up to three times the price.
 function M.surplus(s) return (if s.double then 1 else 0)+(if M.boost(s)>0 then 1 else 0) end
 function M.surplusPaid(s,amount)
  if amount<=0 then return end
  local shop=change(s)
  shop.extra=(shop.extra or 0)+amount
 end
 function M.bought(s) return (s.progress.shop or none).extra or 0 end
 function M.bundle(s,name)
  local need=M.runs[M.legacy(s).run] or M.runs[#M.runs]
  return math.floor(need.money*M.bundles[name]+.5)
 end
 -- One change of the session: the goods and the number of the purchase are saved in the same write.
 -- "new" with the dollars, "again" for a number that is already there, nil for unknown goods.
 function M.grant(s,name,receipt)
  if type(receipt)~="string" or #receipt==0 or #receipt>64 or not (M.bundles[name] or name=="BigOrder") then return nil end
  local past=(s.progress.shop or none).receipts or none
  if table.find(past,receipt) then return "again" end
  local shop=change(s)
  local list=table.clone(past)
  table.insert(list,receipt)
  while #list>KEEP do table.remove(list,1) end
  shop.receipts=list
  s.profile.revision+=1
  if name=="BigOrder" then
   shop.boost=(shop.boost or 0)+M.BOOST
   return "new"
  end
  local money=M.bundle(s,name)
  s.profile.money+=money
  shop.extra=(shop.extra or 0)+money
  return "new",money
 end
 -- Time of the big order that has passed in the game. true while one was running.
 function M.boostStep(s,seconds)
  local left=M.boost(s)
  if left<=0 then return false end
  left-=seconds
  change(s).boost=if left>0 then left else nil
  return true
 end
end

-- Robux products by name. Prices always come live from Roblox and are never written into a text.
local P={}
P.products=table.freeze({
 -- MoneySmall=123456,
})
function P.name(id)
 for name,own in P.products do if own==id then return name end end
 return nil
end
return table.freeze(P)

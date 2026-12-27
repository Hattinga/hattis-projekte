-- F9: what the Robux shop sells, ModuleScript ReplicatedFirst.WMPremium. Shared by the server and the window.
-- The numbers come from the Creator Dashboard. As long as one is 0 the product is not offered. Prices are never written here,
-- the window asks Roblox for them.
local run=game:GetService("RunService")
local P={}
P.passes=table.freeze({Double=2133953455})
P.products=table.freeze({BigOrder=3753535559,MoneySmall=3753535848,MoneyMedium=3753535851,MoneyLarge=3753536050})
P.order=table.freeze({"Double","BigOrder","MoneySmall","MoneyMedium","MoneyLarge"})
-- Studio only: with the attribute WMTestPremium everything can be tried without real products. No Robux are involved.
function P.testing() return run:IsStudio() and workspace:GetAttribute("WMTestPremium")==true end
function P.id(name)
 local id=P.passes[name] or P.products[name]
 if not id then return nil end
 if P.testing() then return table.find(P.order,name) end
 return if id>0 then id else nil
end
-- Name of a developer product by its number.
function P.product(id)
 for name in P.products do if P.id(name)==id then return name end end
 return nil
end
function P.any()
 for _,name in P.order do if P.id(name) then return true end end
 return false
end
return table.freeze(P)

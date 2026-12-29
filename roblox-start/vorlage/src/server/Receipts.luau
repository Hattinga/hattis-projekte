-- Purchases with Robux. The goods go into the save, and only a confirmed save confirms the purchase. Everything else answers
-- NotProcessedYet: Roblox brings the receipt again, and its number in the save keeps it from being paid out twice.
local market=game:GetService("MarketplaceService")
local players=game:GetService("Players")
local Products=require(game.ReplicatedStorage.Shared.Products)
local R={}
local KEEP=100
-- grant[name]=function(data) changes the save. Must not wait.
function R.open(sessions,grant,changed)
 local later,done=Enum.ProductPurchaseDecision.NotProcessedYet,Enum.ProductPurchaseDecision.PurchaseGranted
 function R.deliver(info)
  local name=Products.name(info.ProductId)
  if not name or not grant[name] then warn("unknown product",info.ProductId) return later end
  local p=players:GetPlayerByUserId(info.PlayerId)
  while p and p.Parent==players and not sessions[p] do task.wait(.25) end
  local s=p and sessions[p]
  if not s or s.done or s.closing then return later end
  local list=s.data.receipts
  if not table.find(list,info.PurchaseId) then
   grant[name](s.data)
   table.insert(list,info.PurchaseId)
   if #list>KEEP then table.remove(list,1) end
   s.touch()
   changed(p)
  end
  return if s.confirm(30) then done else later
 end
 market.ProcessReceipt=R.deliver
end
return R

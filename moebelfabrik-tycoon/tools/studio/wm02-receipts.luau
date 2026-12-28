-- F9: purchases with Robux on the server, ModuleScript ServerScriptService.WM02Game.Receipts.
-- Roblox hands over a receipt. The goods go into the save of the buyer, and only when that save is confirmed the purchase is.
-- Everything else answers NotProcessedYet: then Roblox brings the receipt again with the next visit, and the number of the
-- purchase in the save keeps it from being paid out twice.
local market=game:GetService("MarketplaceService")
local players=game:GetService("Players")
local http=game:GetService("HttpService")
local List=require(game.ReplicatedFirst.WMPremium)
local R={}
local LATER,DONE=Enum.ProductPurchaseDecision.NotProcessedYet,Enum.ProductPurchaseDecision.PurchaseGranted
local SAVED=20 -- seconds of a big order between two saves
-- o: sessions, M (economy), sync, say
function R.open(o)
 local M,sessions=o.M,o.sessions
 local function deliver(info)
  local name=List.product(info.ProductId)
  if not name then warn("WM unknown product",info.ProductId) return LATER end
  local p=players:GetPlayerByUserId(info.PlayerId)
  -- The receipt of an earlier visit comes before the save is loaded.
  while p and p.Parent==players and not sessions[p] do task.wait(.25) end
  local s=p and sessions[p]
  if not s or p.Parent~=players then return LATER end
  local save=s.save
  if save.done or save.closing then return LATER end
  -- No waiting between here and the number of the save.
  local result,money=M.grant(s.data,name,info.PurchaseId)
  if not result then warn("WM purchase refused",name) return LATER end
  local revision=s.data.profile.revision
  if result=="new" then
   o.sync(s)
   o.say(p,if money then "premiumMoney" else "premiumOrder",money)
  end
  while save.saved<revision and not save.done do task.wait(.1) end
  return if save.saved>=revision then DONE else LATER
 end
 R.deliver=deliver
 market.ProcessReceipt=deliver
 local function own(s)
  if s.data.double then return end
  s.data.double=true
  if sessions[s.player]==s then o.sync(s) end
 end
 market.PromptGamePassPurchaseFinished:Connect(function(p,pass,bought)
  local s=sessions[p]
  if s and bought and pass==List.id("Double") and not List.testing() then
   own(s)
   o.say(p,"premiumDouble")
  end
 end)
 -- Once per visit. Without an answer it asks again, the buyer must not play without his pass.
 function R.join(s)
  local pass=List.id("Double")
  if not pass or List.testing() then return end
  task.spawn(function()
   local wait=2
   while sessions[s.player]==s and not s.data.double do
    local ok,has=pcall(market.UserOwnsGamePassAsync,market,s.owner,pass)
    if ok then if has then own(s) end return end
    task.wait(wait)
    wait=math.min(60,wait*2)
   end
  end)
 end
 function R.show(s)
  local p,d=s.player,s.data
  local guide=d.progress.guide
  -- Nothing is offered before the first sale and during the tutorial. Saves from before sales were counted show it by
  -- a finished tutorial or a restart.
  local sold=(d.progress.life or {}).sold~=nil or guide==6 or M.legacy(d).run>0
  p:SetAttribute("WMPremium",List.any() and sold and not (guide and guide>=1 and guide<=5))
  p:SetAttribute("WMDouble",d.double==true)
  p:SetAttribute("WMBoost",M.boost(d))
  p:SetAttribute("WMBundles",M.bundle(d,"MoneySmall").."|"..M.bundle(d,"MoneyMedium").."|"..M.bundle(d,"MoneyLarge"))
 end
 task.spawn(function()
  while true do
   task.wait(1)
   for p,s in sessions do
    if M.boostStep(s.data,1) then
     local left=M.boost(s.data)
     p:SetAttribute("WMBoost",left)
     s.boosted=(s.boosted or 0)+1
     if left==0 or s.boosted>=SAVED then s.boosted=nil s.data.profile.revision+=1 end
    end
   end
  end
 end)
 if List.testing() then
  local remote=Instance.new("RemoteEvent")
  remote.Name="WMPremiumTest"
  remote.OnServerEvent:Connect(function(p,name)
   local s=sessions[p]
   if not s or not List.testing() then return end
   if name=="Double" then own(s) o.say(p,"premiumDouble")
   elseif List.products[name] then deliver({PlayerId=p.UserId,ProductId=List.id(name),PurchaseId=http:GenerateGUID(false)}) end
  end)
  remote.Parent=game.ReplicatedStorage
 end
 return R
end
-- The time of a big order since the last save, before the save closes.
function R.leave(s)
 if s.boosted then s.boosted=nil s.data.profile.revision+=1 end
end
return R

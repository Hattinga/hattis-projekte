-- F9: window of the Robux shop, ModuleScript StarterPlayerScripts.WM02Hud.Premium. It never opens by itself. Prices are asked
-- here, on the device of the player, because Roblox may show everybody a different one. Roblox itself asks before it takes Robux.
local market=game:GetService("MarketplaceService")
local List=require(game.ReplicatedFirst:WaitForChild("WMPremium"))
local V={}
local ROBUX=utf8.char(0xE002)
local center=Enum.TextXAlignment.Center
local function clock(n) return ("%d:%02d"):format(n//60,n%60) end
V.clock=clock
function V.build(h)
 local block,label,icon,t,attr=h.block,h.label,h.icon,h.t,h.attr
 local player=game:GetService("Players").LocalPlayer
 local ink,deep,line,ivory,mute,blue,amber,green=h.ink,h.deep,h.line,h.ivory,h.mute,h.blue,h.amber,h.green
 local root=block(h.gui,"PremiumDialog",0,0,624,334,ink,18)
 root.AnchorPoint=Vector2.one*.5
 root.Position=UDim2.fromScale(.5,.5)
 root.Visible=false
 root.Active=true
 h.outline(root,line,2)
 Instance.new("UIScale",root)
 local title=label(root,"Title",20,13,520,30,22,ivory)
 h.closer(root,568,9).Activated:Connect(function() root.Visible=false end)
 local cards,prices={},{}
 local function card(name,x,y,w,tall,picture)
  local c=block(root,name,x,y,w,tall,deep,13)
  local o={name=name}
  local wide=w>200
  icon(c,"Icon",12,if wide then 12 else 11,if wide then 44 else 34,picture)
  if name=="Double" or name=="BigOrder" then
   local badge=block(c,"Badge",38,36,28,20,amber,7)
   label(badge,"Text",2,2,24,16,13,ink,center).Text="×2"
  end
  o.title=label(c,"Title",if wide then 74 else 52,if wide then 8 else 14,if wide then w-84 else w-62,if wide then 24 else 28,if wide then 17 else 19,ivory)
  if wide then
   o.text=label(c,"Text",74,33,w-84,34,13,mute)
   o.text.TextWrapped=true
   o.text.TextYAlignment=Enum.TextYAlignment.Top
  end
  o.buy=block(c,"Buy",12,tall-52,w-24,44,blue,11,"TextButton")
  o.cost=label(o.buy,"Cost",8,9,w-40,26,18,ivory,center)
  o.buy.Activated:Connect(function()
   if not o.ready then return end
   local id=List.id(name)
   if List.testing() then game.ReplicatedStorage.WMPremiumTest:FireServer(name)
   elseif List.passes[name] then market:PromptGamePassPurchase(player,id)
   else market:PromptProductPurchase(player,id) end
  end)
  cards[name]=o
 end
 card("Double",16,56,290,124,"Dealer")
 card("BigOrder",318,56,290,124,"Customer")
 for i,name in {"MoneySmall","MoneyMedium","MoneyLarge"} do card(name,16+(i-1)*200,188,192,110,"Coin") end
 local note=label(root,"Note",20,303,584,24,13,mute,center)
 local function draw()
  if not root.Visible then return end
  title.Text=t("premium")
  cards.Double.title.Text=t("premiumDoubleName") cards.Double.text.Text=t("premiumDoubleText")
  cards.BigOrder.title.Text=t("premiumOrderName")
  local left=attr("Boost") or 0
  cards.BigOrder.text.Text=if left>0 then t("premiumLeft").." "..clock(left) else t("premiumOrderText")
  cards.BigOrder.text.TextColor3=if left>0 then green else mute
  local sums=string.split(attr("Bundles") or "","|")
  for i,name in {"MoneySmall","MoneyMedium","MoneyLarge"} do cards[name].title.Text="+$ "..(sums[i] or "") end
  for name,o in cards do
   local have=name=="Double" and attr("Double")==true
   o.ready=not have and List.id(name)~=nil and prices[name]~=nil
   o.cost.Text=if have then t("premiumOwned") elseif prices[name] then ROBUX.." "..prices[name] else "…"
   o.cost.TextColor3=if have then green elseif o.ready then ivory else mute
   o.buy.BackgroundColor3=if o.ready then blue else ink
   o.buy.AutoButtonColor=o.ready
  end
  local restart=attr("RestartReady")==true
  note.Text=t(if restart then "premiumRestart" else "premiumFree")
  note.TextColor3=if restart then amber else mute
 end
 -- Without an answer there is no price and no button. The next opening asks again.
 local asking=false
 local function ask()
  if asking then return end
  asking=true
  for _,name in List.order do
   local id=List.id(name)
   if id and not prices[name] then
    if List.testing() then prices[name]=0 else
     local ok,info=pcall(market.GetProductInfoAsync,market,id,if List.passes[name] then Enum.InfoType.GamePass else Enum.InfoType.Product)
     if ok and info and type(info.PriceInRobux)=="number" then prices[name]=info.PriceInRobux end
    end
    draw()
   end
  end
  asking=false
 end
 root:GetPropertyChangedSignal("Visible"):Connect(function()
  if not root.Visible then return end
  draw()
  task.spawn(ask)
 end)
 for _,key in {"Double","Boost","Bundles","RestartReady","Language"} do player:GetAttributeChangedSignal("WM"..key):Connect(draw) end
 return root
end
return table.freeze(V)

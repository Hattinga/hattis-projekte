-- F9: window of the Robux shop, ModuleScript StarterPlayerScripts.WM02Hud.Premium. It never opens by itself. Prices are asked
-- here, on the device of the player, because Roblox may show everybody a different one. Roblox itself asks before it takes Robux.
local market=game:GetService("MarketplaceService")
local List=require(game.ReplicatedFirst:WaitForChild("WMPremium"))
local V={}
local ROBUX=utf8.char(0xE002)
local center=Enum.TextXAlignment.Center
local hex=Color3.fromHex
-- Night and gold belong to this window alone.
local N={bg=hex("231A3A"),card=hex("3A2D5C"),hair=hex("6F5F9C"),mute=hex("CFC5E6"),white=hex("FFFFFF"),text=hex("26221E"),sun=hex("FFCF6B"),glow=hex("FF9D57"),ok=hex("8FE3B0")}
local function clock(n) return ("%d:%02d"):format(n//60,n%60) end
V.clock=clock
function V.build(h)
 local block,label,icon,t,attr=h.block,h.label,h.icon,h.t,h.attr
 local player=game:GetService("Players").LocalPlayer
 local root=block(h.gui,"PremiumDialog",0,0,624,334,N.bg,18)
 root.AnchorPoint=Vector2.one*.5
 root.Position=UDim2.fromScale(.5,.5)
 root.Visible=false
 root.Active=true
 Instance.new("UIScale",root)
 local title=label(root,"Title",248,13,312,30,22,N.white)
 h.closer(root,568,9).Activated:Connect(function() root.Visible=false end)
 local cards,prices={},{}
 local function place(o,x,y,w,tall,align)
  o.Position=UDim2.fromOffset(x,y) o.Size=UDim2.fromOffset(w,tall)
  if align then o.TextXAlignment=align end
 end
 local function card(name,x,y,w,tall,picture,left,top,size)
  local c=block(root,name,x,y,w,tall,N.card,14)
  local o={name=name}
  local pass=name=="Double"
  if pass then
   c.BackgroundColor3=N.white
   local shade=Instance.new("UIGradient",c)
   shade.Color=ColorSequence.new(N.sun,N.glow)
   shade.Rotation=90
  end
  icon(c,"Icon",left,top,size,picture,N.text)
  if pass or name=="BigOrder" then
   local badge=block(c,"Badge",left+size-26,top+size-20,30,22,if pass then N.text else N.sun,11)
   label(badge,"Text",3,3,24,16,13,if pass then N.sun else N.text,center).Text="×2"
   o.text=label(c,"Text",0,0,206,34,if pass then 15 else 13,N.mute)
   o.text.TextWrapped=true
   o.text.TextYAlignment=Enum.TextYAlignment.Top
  end
  o.title=label(c,"Title",0,0,206,24,if pass then 21 else 18,N.white)
  o.buy=block(c,"Buy",12,tall-(if pass then 60 else 48),w-24,44,N.white,22,"TextButton")
  o.edge=h.outline(o.buy,N.hair,1.5)
  o.cost=label(o.buy,"Cost",8,9,w-40,26,18,N.text,center)
  o.buy.Activated:Connect(function()
   if not o.ready then return end
   local id=List.id(name)
   if List.testing() then game.ReplicatedStorage.WMPremiumTest:FireServer(name)
   elseif List.passes[name] then market:PromptGamePassPurchase(player,id)
   else market:PromptProductPurchase(player,id) end
  end)
  cards[name]=o
  return o
 end
 -- The permanent pass is the big card on the left, everything that is used up stands on the right.
 local pass=card("Double",12,12,222,310,"Dealer",63,34,96)
 pass.sun=true
 place(pass.title,8,142,206,30,center) place(pass.text,8,174,206,54,center)
 pass.title.TextColor3=N.text pass.text.TextColor3=N.text
 pass.check=icon(pass.buy,"Check",16,12,20,"Check",N.text)
 local order=card("BigOrder",246,52,366,116,"Customer",8,10,68)
 place(order.title,84,8,274,24) place(order.text,84,32,274,34)
 place(order.buy,206,68,152,44) place(order.cost,8,9,136,26,center)
 for i,name in {"MoneySmall","MoneyMedium","MoneyLarge"} do
  local size=34+i*4
  local pack=card(name,246+(i-1)*125,176,116,118,"Coin",(116-size)/2,2,size)
  place(pack.title,2,45,112,24,center)
 end
 local note=label(root,"Note",246,298,366,32,13,N.mute,center)
 note.TextWrapped=true
 local function draw()
  if not root.Visible then return end
  title.Text=t("premium")
  cards.Double.title.Text=t("premiumDoubleName") cards.Double.text.Text=t("premiumDoubleText")
  cards.BigOrder.title.Text=t("premiumOrderName")
  local left=attr("Boost") or 0
  cards.BigOrder.text.Text=if left>0 then t("premiumLeft").." "..clock(left) else t("premiumOrderText")
  cards.BigOrder.text.TextColor3=if left>0 then N.ok else N.mute
  local sums=string.split(attr("Bundles") or "","|")
  for i,name in {"MoneySmall","MoneyMedium","MoneyLarge"} do cards[name].title.Text="+$ "..(sums[i] or "") end
  for name,o in cards do
   local have=name=="Double" and attr("Double")==true
   o.ready=not have and List.id(name)~=nil and prices[name]~=nil
   o.cost.Text=if have then t("premiumOwned") elseif prices[name] then ROBUX.." "..prices[name] else "…"
   -- To buy: white pill. Yours: dark border and a check. No price yet: thin border and pale text.
   o.cost.TextColor3=if o.ready or o.sun then N.text else N.mute
   o.buy.BackgroundColor3=N.white
   o.buy.BackgroundTransparency=if o.ready then 0 else 1
   o.edge.Enabled=not o.ready
   o.edge.Thickness=if have then 3 else 1.5
   o.edge.Color=if o.sun then N.text else N.hair
   if o.check then o.check.Visible=have end
   o.buy.AutoButtonColor=o.ready
  end
  local restart=attr("RestartReady")==true
  note.Text=t(if restart then "premiumRestart" else "premiumFree")
  note.TextColor3=if restart then N.sun else N.mute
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

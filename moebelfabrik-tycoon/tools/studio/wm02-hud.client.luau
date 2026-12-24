-- WM-02: the server owns all prices, locations, actions and balances. This script only draws them.
local RunService=game:GetService("RunService")
if game.PlaceId~=79033653140107 then return end
if workspace:GetAttribute("WM02Active")~=true then return end

local TweenService=game:GetService("TweenService")
local player=game:GetService("Players").LocalPlayer
local storage=game:GetService("ReplicatedStorage")
local L=require(game.ReplicatedFirst:WaitForChild("WMText"))
local Icons=require(game.ReplicatedFirst:WaitForChild("WMIcons"))
local Company=require(game.ReplicatedFirst:WaitForChild("WMCompany"))
local map=workspace:WaitForChild("WerkstueckWM02")
-- Everything that may yield comes before the first connection.
local route=require(script:WaitForChild("Navigation"))
local remote=storage:WaitForChild("WMShop")
local actionEvent=storage:WaitForChild("WMAction")
local skipRemote=storage:WaitForChild("WMSkipGuide")
local companyRemote=storage:WaitForChild("WMCompany")
local restartRemote=storage:WaitForChild("WMRestart")
local lang=player:GetAttribute("WMLanguage") or L.detect(player.LocaleId)
local function t(key) return L.text(lang,key) end
local function attr(key) return player:GetAttribute("WM"..key) end

local hex=Color3.fromHex
local ink,deep,blue=hex("142B47"),hex("0D1F35"),hex("2B66E0")
local ivory,amber,green=hex("FFFCF1"),hex("FFBF50"),hex("19B877")
local mute,red,line=hex("8FA6C0"),hex("FF8A7A"),hex("35557C")

local gui=Instance.new("ScreenGui")
gui.Name="WM02HUD"
gui.AutoLocalize=false
gui.ResetOnSpawn=false
gui.DisplayOrder=5
gui.ZIndexBehavior=Enum.ZIndexBehavior.Sibling
gui.Parent=player:WaitForChild("PlayerGui")

-- Building blocks
local function block(parent,name,x,y,w,h,color,radius,class)
 local o=Instance.new(class or "Frame")
 o.Name=name
 o.Position=UDim2.fromOffset(x,y)
 o.Size=UDim2.fromOffset(w,h)
 o.BackgroundColor3=color
 o.BorderSizePixel=0
 if class=="TextButton" then o.Text="" o.AutoButtonColor=true end
 Instance.new("UICorner",o).CornerRadius=UDim.new(0,radius)
 o.Parent=parent
 return o
end
local function outline(o,color,width)
 local s=Instance.new("UIStroke",o)
 s.ApplyStrokeMode=Enum.ApplyStrokeMode.Border
 s.Color=color s.Thickness=width or 1.5
 return s
end
local function label(parent,name,x,y,w,h,size,color,align)
 local o=Instance.new("TextLabel")
 o.Name=name
 o.Position=UDim2.fromOffset(x,y)
 o.Size=UDim2.fromOffset(w,h)
 o.BackgroundTransparency=1
 o.TextColor3=color
 o.Font=Enum.Font.GothamBold
 o.TextXAlignment=align or Enum.TextXAlignment.Left
 o.Text=""
 o.TextScaled=true
 Instance.new("UITextSizeConstraint",o).MaxTextSize=size
 o.Parent=parent
 return o
end
local function icon(parent,name,x,y,size,id)
 local o=Instance.new("ImageLabel")
 o.Name=name
 o.BackgroundTransparency=1
 o.Position=UDim2.fromOffset(x,y)
 o.Size=UDim2.fromOffset(size,size)
 o.Parent=parent
 if id then Icons.apply(o,id) end
 return o
end
-- Windows that cover the game. Markers and actions pause while one is open.
local dialogs={}
local function modal()
 for _,d in dialogs do if d.Visible then return true end end
 return false
end
local center,right=Enum.TextXAlignment.Center,Enum.TextXAlignment.Right
local function narrow() return gui.AbsoluteSize.X<620 end
local function low() return gui.AbsoluteSize.Y<380 end
local names={Holzpaket="Wood",Bausatz="Cut",Geschliffen="Sanded",Rohhocker="Stool",Fertig="StoolPaint",Karton="Carton",Schrauben="Screws",Lack="Lacquer",Verpackung="Wrap",
 TischBausatz="GoodsTableKit",TischGeschliffen="GoodsTableSanded",Rohtisch="GoodsTable",TischFertig="GoodsTablePaint",TischKarton="GoodsTableCarton",Leerpalette="Pallet",
 SchrankBausatz="GoodsClosetKit",SchrankGeschliffen="GoodsClosetSanded",Rohschrank="GoodsCloset",SchrankFertig="GoodsClosetPaint",SchrankKarton="GoodsClosetCarton",
 SofaBausatz="GoodsSofaKit",SofaGeschliffen="GoodsSofaSanded",Rohsofa="GoodsSofa",SofaFertig="GoodsSofaPaint",SofaKarton="GoodsSofaCarton",
 VitrineBausatz="GoodsVitrineKit",VitrineGeschliffen="GoodsVitrineSanded",Rohvitrine="GoodsVitrine",VitrineFertig="GoodsVitrinePaint",VitrineKarton="GoodsVitrineCarton",
 BettBausatz="GoodsBedKit",BettGeschliffen="GoodsBedSanded",Rohbett="GoodsBed",BettFertig="GoodsBedPaint",BettKarton="GoodsBedCarton",
 KommodeBausatz="GoodsDresserKit",KommodeGeschliffen="GoodsDresserSanded",Rohkommode="GoodsDresser",KommodeFertig="GoodsDresserPaint",KommodeKarton="GoodsDresserCarton",MarketSale="MarketSale",
 TischLuxusKarton="GoodsTableLux",SchrankLuxusKarton="GoodsClosetLux",SofaLuxusKarton="GoodsSofaLux",VitrineLuxusKarton="GoodsVitrineLux",BettLuxusKarton="GoodsBedLux",KommodeLuxusKarton="GoodsDresserLux",
 StuhlBausatz="GoodsChairKit",StuhlGeschliffen="GoodsChairSanded",Rohstuhl="GoodsChair",StuhlFertig="GoodsChairPaint",StuhlKarton="GoodsChairCarton"}
local verbs={Saw="saw",Sand="sandVerb",Assemble="assembleVerb",Paint="paintVerb",Pack="packVerb"}
for _,id in {"Saw","Sand","Assemble","Paint","Pack"} do verbs["Chair"..id]=verbs[id] end
local function stationName(id) return t(if id=="Saw" then "bench" else id) end
-- Kind of furniture and part of an automatic line: TableSaw2 is Table and Saw2, Feed and PalletOut belong to the tables.
local function autoPart(id)
 if id=="Feed" then return "Table","Feed" elseif id=="PalletOut" then return "Table","Out" end
 for _,kind in {"Table","Closet","Sofa","Vitrine","Bed","Dresser"} do
  local part=id:match("^"..kind.."(%u%a+2?)$")
  if part then return kind,part end
 end
end
-- Picture for goods, stations, purchases and vehicles.
local function pictureOf(id)
 if Icons.stage[id] then return Icons.stage[id] end
 if id:sub(1,4)=="Hire" then return ({HireCashier="Cashier",HireHandout="Cashier",HireStocker="Worker"})[id] or if id:match("^HirePorter") then "Jack" else "Worker" end
 if id:match("^H[234]%u") then return "Hall"..id:sub(2,2) end
 if id:match("^Dock%d$") then return "Dock" end
 if id:match("^KShow") then return "Show" end
 if id=="VBase" or id=="VHouse" then return "Villa" end
 local step=id:match("^%u%l+(%u%a%a)$")
 if step=="Max" then return "MaxBadge" elseif step=="Lux" then return "LuxModule" end
 id=id:match("^Chair(%a+)$") or id
 local own=({TableLink="Link",TablePallet="Pallet",PalletIn="WoodPallet",Feed="WoodPallet",PalletOut="TableCarton",
  PorterJack="JackE",PorterJackB="JackE",PorterJackC="JackE",HallShelfC="HallShelf",WoodRack="PalletRack",HallShelfB="HallShelf",Lift2="Lift",MixOut="MixedPallet",
  KBase="Store4",KWalls="Store4",KRoof="Store4",KLights="Store4",KShelf="MarketShelf",KTill="Till",KDesk="Desk",OrderDesk="OrderDesk",DriverTruck="Driver",
  ZBase="Storage",ZWalls="Storage",ZRoof="Storage",ZLights="Storage",ZRack="StorageRack",Store="StorageRack"})[id]
 if own then return own end
 -- The other automatic lines share the pictures of the table line.
 local kind,part=autoPart(id)
 if part then
  if part=="Out" then return kind.."Carton" end
  if part=="Pallet" then return "Pallet" end
  if part=="In" or part=="Feed" then return "WoodPallet" end
 end
 if part and part:sub(-1)=="2" then return "Upgrade" end
 local auto=part
 if auto then return "Auto"..auto end
 return if id=="Saw" then "Starter" elseif id=="Shelf2" then "Shelf" else id
end

-- Status: money, what the hands and the ATV carry, next step, progress
local panel=block(gui,"Factory",8,10,340,92,ink,14)
outline(panel,line)
local scale=Instance.new("UIScale",panel)
icon(panel,"Coin",9,8,34,"Coin")
local money=label(panel,"Balance",48,9,86,32,25,ivory)
local function slots(name,x,glyph)
 local head=icon(panel,name.."Icon",x,13,24,glyph)
 local cells={}
 for i=1,2 do
  local cell=block(panel,name..i,x+27+(i-1)*37,8,34,34,deep,8)
  outline(cell,line)
  cells[i]={cell,icon(cell,"Icon",2,2,30)}
 end
 return cells,x+27,head
end
local handCells,handX=slots("Hand",136,"Hand")
local rackCells,rackX,rackHead=slots("Quad",238,"Quad")
-- Pickup and van hold more than two places: best goods and the filling as a number.
local rackSum=label(panel,"RackSum",rackX+36,10,38,30,14,ivory,center)
rackSum.Visible=false
local goalIcon=icon(panel,"GoalIcon",10,47,26)
local goal=label(panel,"Goal",43,49,226,22,15,amber)
local range=label(panel,"Distance",272,49,58,22,15,ivory,right)
local track=block(panel,"Track",12,79,264,5,deep,3)
local fill=block(track,"Fill",0,0,0,5,green,3)
local count=label(panel,"Built",280,74,50,15,12,mute,right)

local function fillCells(cells,x,list)
 local index=1
 for _,c in cells do
  c[1].Size=UDim2.fromOffset(34,34)
  c[1].Visible=true
  c[2].Visible=false
  c[2].Position=UDim2.fromOffset(2,2)
 end
 for stage,units in string.gmatch(list or "","(%a+):(%d)") do
  local c=cells[index]
  if not c then break end
  Icons.apply(c[2],Icons.stage[stage])
  if units=="2" then
   -- A large package takes both places.
   c[1].Size=UDim2.fromOffset(71,34)
   c[2].Position=UDim2.fromOffset(20,2)
   cells[2][1].Visible=false
  end
  index+=1
 end
end

local tools=block(gui,"Tools",0,0,246,44,ink,12)
tools.BackgroundTransparency=1
local recover=block(tools,"Recover",0,0,44,44,ink,12,"TextButton")
outline(recover,line)
icon(recover,"Quad",4,3,36,"Quad")
icon(recover,"Turn",25,24,17,"Recover").ImageColor3=amber
local settings=block(tools,"Language",50,0,44,44,ink,12,"TextButton")
outline(settings,line)
icon(settings,"Globe",9,5,26,"Globe")
local code=label(settings,"Code",0,30,44,12,10,amber,center)

local firm=block(tools,"Company",100,0,44,44,ink,12,"TextButton")
outline(firm,line)
local firmMark=block(firm,"Mark",7,10,30,16,blue,3)
for _,x in {11,30} do block(firm,"Post",x,26,3,9,ivory,1) end
local again=block(tools,"Restart",150,0,44,44,ink,12,"TextButton")
local againEdge=outline(again,line)
icon(again,"Gem",9,3,26,"Gem")
local gemCount=label(again,"Count",2,29,40,13,11,ivory,center)

local cup=block(tools,"Goals",0,50,44,44,ink,12,"TextButton")
local cupEdge=outline(cup,line)
icon(cup,"Trophy",6,6,32,"Trophy")

-- Tutorial (UI-02): one big card that stays until the task is done. What to do, why, and where with arrow and distance.
-- Never Active: WM02Mentor takes active frames for windows.
local guide=block(gui,"Guide",0,0,440,96,ink,16)
guide.Visible=false
local card={on=false,scale=Instance.new("UIScale",guide),edge=outline(guide,amber,2.5)}
do
 local tile=block(guide,"Tile",10,12,72,72,deep,13)
 card.icon=icon(tile,"Icon",4,4,64)
 card.what=label(guide,"What",94,8,264,30,23,ivory)
 card.why=label(guide,"Why",94,38,336,20,15,hex("C9D8EA"))
 card.arrow=icon(guide,"Direction",94,61,26,"Arrow")
 card.arrow.ImageColor3=amber
 card.where=label(guide,"Where",127,61,196,26,19,amber)
 card.step=label(guide,"Step",354,12,36,20,14,mute,right)
 card.bonus=label(guide,"Bonus",326,63,104,22,16,green,right)
 card.skip=block(guide,"Skip",396,2,42,38,ink,12,"TextButton")
 icon(card.skip,"X",13,11,16,"Close").ImageColor3=mute
end

local notice=block(gui,"Notice",0,0,340,40,ink,10)
outline(notice,line)
notice.Visible=false
block(notice,"Bar",0,8,4,24,amber,2)
local message=label(notice,"Text",14,3,316,34,14,ivory)
message.TextWrapped=true

local function layout()
 local size=gui.AbsoluteSize
 scale.Scale=math.min(1,(size.X-18)/340,if low() then .85 else 1)
 local top=if low() then 4 else 10
 -- While the card is there the panel only shows money and goods, so nothing competes with the task.
 panel.Size=UDim2.fromOffset(340,if card.on then 50 else 92)
 for _,o in {goalIcon,goal,range,track,count} do o.Visible=not card.on end
 local w,h=340*scale.Scale,panel.Size.Y.Offset*scale.Scale
 panel.Position=UDim2.fromOffset(8,top)
 local under=narrow() or card.on and low()
 tools.Position=if under then UDim2.fromOffset(8,top+h+6) else UDim2.fromOffset(8+w+8,top)
 cup.Position=if under then UDim2.fromOffset(200,0) else UDim2.fromOffset(0,50)
 local below=top+h+(if under then 56 else 6)
 -- In the middle of the top, on a small phone beside the money, on a narrow one below it.
 local from=8+w+8+(if under then 0 elseif again.Visible then 202 else 102)
 local room=size.X-8-from
 if narrow() or room<330 then
  card.scale.Scale=math.min(1,(size.X-16)/440)
  guide.Position=UDim2.fromOffset((size.X-440*card.scale.Scale)/2,below)
  if card.on then below+=96*card.scale.Scale+6 end
 else
  -- Bigger on a monitor, as far as it stays in the middle.
  card.scale.Scale=if room<440 then room/440 else math.clamp((size.X-2*from)/440,1,1.4)
  guide.Position=UDim2.fromOffset(math.max(from,(size.X-440*card.scale.Scale)/2),top)
 end
 notice.Position=UDim2.fromOffset(8,below)
 -- Beside the bubble of Ida on a small phone, without the card beside the button for the targets.
 local wide=if card.on and low() and not narrow() then 214 elseif low() and not under then math.floor(w) else 340
 notice.Size=UDim2.fromOffset(wide,40)
 message.Size=UDim2.fromOffset(wide-24,34)
end
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(layout)
layout()

local function goalText()
 local key,what=attr("Goal"),attr("GoalIcon")
 if key=="working" or key=="process" then return stationName(what).." · "..t(verbs[what] or "saw") end
 if key=="fill" or key=="collect" then return stationName(what).." · "..t(key) end
 if key=="buildNext" then return t("build").." · "..stationName(what) end
 if key=="buySupply" then return t("market").." · "..t(names[what] or what) end
 return if key then t(key) else ""
end
local shown=0
local function update()
 local balance=attr("Money") or 0
 if balance~=shown and panel.Visible then
  -- A short bump makes income and spending noticeable.
  money.TextColor3=if balance>shown then green else red
  TweenService:Create(money,TweenInfo.new(.9),{TextColor3=ivory}):Play()
 end
 shown=balance
 money.Text="$ "..balance
 panel.Visible=attr("Plot")~=nil
 tools.Visible=panel.Visible
 recover.Visible=attr("Starter")==true
 local step=attr("Guide")
 local teaching=step~=nil and step>=1 and step<=5
 local first=attr("Starter")==false
 card.on=(teaching or first) and panel.Visible
 card.skip.Visible=teaching
 card.step.Text=if teaching then step.."/5" elseif (attr("Run") or 0)==0 then "1/5" else ""
 card.bonus.Text=if teaching then t("bonus").." +$ "..(attr("GuideBonus") or 0) else ""
 firm.Visible=attr("Starter")==true and not teaching
 again.Visible=not teaching and (attr("Starter")==true or (attr("Run") or 0)>0)
 cup.Visible=firm.Visible
 againEdge.Color=if attr("RestartReady") then amber else line
 gemCount.Text=tostring(attr("Gems") or 0)
 firmMark.BackgroundColor3=hex(Company.colors[tonumber((attr("Company") or ""):match("%d+$")) or 1])
 layout()
 fillCells(handCells,handX,attr("HandItems"))
 local vehicle,most=attr("Vehicle") or "Quad",attr("RackMax") or 2
 Icons.apply(rackHead,vehicle)
 rackSum.Visible=most>2
 if most>2 then
  fillCells(rackCells,rackX,((attr("RackItems") or ""):match("^(%a+):") or "none")..":1")
  rackCells[2][1].Visible=false
  rackSum.Text=(attr("Rack") or 0).."/"..most
 else fillCells(rackCells,rackX,attr("RackItems")) end
 goal.Text=goalText()
 Icons.apply(goalIcon,pictureOf(attr("GoalIcon") or ""))
 goalIcon.Visible=not card.on
 local built,total=attr("Count") or 0,math.max(1,attr("Total") or 1)
 count.Text=built.." / "..total
 TweenService:Create(fill,TweenInfo.new(.4),{Size=UDim2.fromOffset(264*built/total,5)}):Play()
end
for _,key in {"Plot","Money","Count","Total","HandItems","RackItems","RackMax","Vehicle","Goal","GoalIcon","Starter","Guide","Company","Run","Gems","RestartReady"} do
 player:GetAttributeChangedSignal("WM"..key):Connect(update)
end
update()

local token=0
local function showNotice()
 token+=1
 local current=token
 message.Text=attr("Hint") or ""
 notice.Visible=message.Text~=""
 task.delay(3.5,function() if token==current then notice.Visible=false end end)
end
player:GetAttributeChangedSignal("WMNotice"):Connect(function() task.defer(showNotice) end)
if attr("Hint") then showNotice() end
local nextRequest=0
recover.Activated:Connect(function()
 local remote=storage:FindFirstChild("WMRecover")
 if attr("Starter")~=true or os.clock()<nextRequest or not remote then return end
 nextRequest=os.clock()+1
 remote:FireServer()
end)

-- Main action at the bottom. Also works when the figure hides the marker in the world.
local markers={}
local action=block(gui,"Action",0,0,290,64,ink,16,"TextButton")
action.AnchorPoint=Vector2.new(.5,1)
action.Position=UDim2.new(.5,0,1,-24)
action.Visible=false
outline(action,amber,2)
local tile=block(action,"Tile",6,6,52,52,deep,11)
local actionIcon=icon(tile,"Icon",3,3,46)
local title=label(action,"Title",67,9,172,23,17,ivory)
local verb=label(action,"Verb",67,33,172,20,14,amber)
local key=label(action,"Key",246,14,36,36,18,ink,center)
key.BackgroundColor3=amber
key.BackgroundTransparency=0
Instance.new("UICorner",key).CornerRadius=UDim.new(0,9)
local tap=icon(key,"Tap",6,6,24,"Tap")
tap.ImageColor3=ink
local input=game:GetService("UserInputService")
icon(key,"Pad",3,3,30).Visible=false
local active

-- Title, verb, picture and whether the action is possible right now.
local function describe(pr)
 local anchor=pr.Parent
 local name=anchor.Name
 local station=pr:GetAttribute("WMStation")
 if station then
  local state,stock,limit=(attr("St"..station) or ""):match("^(%a+)|(%d+)|(%d+)$")
  local head=stationName(station)
  if limit and limit~="0" then head..=" · "..stock.."/"..limit end
  local text,ok
  local kind,part=autoPart(station)
  if station=="MixOut" and stock~="0" then
   local kg=(attr("MixWeight") or ""):match("^%d+")
   if kg then head..=" · "..kg.." kg" end
  end
  if station=="Store" then text,ok=t(if state=="Ready" then "takeStored" else "ShelfEmpty"),state=="Ready"
  elseif station=="KTill" or station=="KDesk" then
   head=stationName(station)
   if state=="Work" then text,ok=t(if station=="KTill" then "takePay" else "handOver"),true
   elseif state=="Crew" then text=t("working") else text=t("noCustomerYet") end
  elseif station:match("^HallShelf") or station=="KShelf" then
   text,ok=t(if state=="Fill" then "toShelf" elseif state=="Ready" then (if station=="KShelf" then "takeStored" else "takeSupply") elseif stock=="0" then "ShelfEmpty" elseif stock==limit then "shelfIsFull" elseif station=="KShelf" and (attr("Hand") or 0)<2 then "reserved" else "noRoom"),state~="Idle"
  elseif part or station=="MixOut" then
   -- Automatic line: state first, the saw also has the switch.
   local feed=part=="Feed"
   if state=="Fill" then text,ok=t(if feed then "insertWood" else "fill"),true
   elseif state=="Ready" then text,ok=t("loadPallet"),true
   elseif part=="Saw" and state~="Incomplete" then text,ok=t(if state=="Off" then "lineStart" else "lineStop"),true
   elseif state=="NeedSupply" then text,ok=t("supplyMissing"),false
   elseif state=="NeedWood" then text,ok=t("woodMissing"),false
   elseif state=="NeedPallet" then text,ok=t("palletMissing"),false
   elseif state=="Idle" and (part=="Out" or station=="MixOut") then text=t("palletEmpty")
   elseif state=="Idle" and (feed or part=="Pallet") then text=t("lineRun")
   else text=t("line"..(state or "Idle")) end
  elseif state=="Ready" then text,ok=t("collect"),true
  elseif state=="Fill" then text,ok=t("fill"),true
  elseif state=="Work" then text,ok=t(verbs[station]),true
  elseif state=="Busy" then text=t("working")
  elseif state=="Crew" then
   local reason=attr("Crew"..station) or "working"
   text=t("worker")..": "..t(({needWood="woodMissing",needInput="goodsMissing",needSupply="supplyMissing",shelfFull="shelfIsFull"})[reason] or reason)
  elseif state=="NeedSupply" then text,ok=t("supplyMissing"),false
  else text,ok=t(if station=="Saw" or station=="ChairSaw" then "woodMissing" else "goodsMissing"),false end
  return head,text,pictureOf(station),ok
 end
 if name=="Store" then
  local main=attr("ShelfMain")
  return t("Shelf").." · "..(attr("Shelf") or 0).."/"..(attr("ShelfMax") or 0),t(main or "ShelfEmpty"),"Shelf",main~=nil
 end
 if name=="Desk" then return t("Office"),t("openStats"),"Office",true end
 if name=="Orders" then return t("OrderDesk"),t("orderGoods"),"OrderDesk",true end
 if name=="Prices" then return t("ownMarket"),t("setPrices"),"Store4",true end
 if name=="Switch" then return t("Gate"),t(if anchor.Parent:GetAttribute("Open") then "close" else "open"),"Gate",true end
 if name=="Checkout" then return t("market"),t("shop"),"Market",true end
 if anchor:GetAttribute("WMTrade")=="Dealer" then
  local amount=attr("Sale") or 0
  local stage=attr("SaleStage")
  return t("dealer"),if amount>0 then t(names[stage] or "Cut").." · +$ "..amount else t("loadGoods"),Icons.stage[stage] or "Dealer",amount>0
 end
 return pr.ObjectText,pr.ActionText,nil,true
end
-- Prompts that open a page of the HUD instead of asking the server.
local pages={Desk="Desk",Orders="Orders",Prices="Prices"}
local function sign(pr)
 if not pr:IsA("ProximityPrompt") or markers[pr] then return end
 -- Vehicles: the owner drives, everybody else can ride along.
 local ride=pr:GetAttribute("WMRide")
 if ride then
  if (ride=="driver")~=(pr:GetAttribute("WMRider")==player.UserId) then
   pr.Enabled=false
   pr:GetPropertyChangedSignal("Enabled"):Connect(function() if pr.Enabled then pr.Enabled=false end end)
  elseif ride=="mate" then
   local function name()
    local kind=pr.Parent and pr.Parent.Parent and pr.Parent.Parent.Name
    if not kind then return end
    pr.ActionText=L.text(attr("Language"),"rideAlong") pr.ObjectText=if kind=="Quad" then "Quad" else L.text(attr("Language"),kind)
   end
   name()
   local con=player:GetAttributeChangedSignal("WMLanguage"):Connect(name)
   pr.Destroying:Once(function() con:Disconnect() end)
  end
  return
 end
 local owner=pr:GetAttribute("WMOwner")
 if not owner and not pr.Parent:GetAttribute("WMTrade") then return end
 if owner and owner~=player.UserId then
  pr.Enabled=false
  pr:GetPropertyChangedSignal("Enabled"):Connect(function() if pr.Enabled then pr.Enabled=false end end)
  return
 end
 pr.Style=Enum.ProximityPromptStyle.Custom
 local own=pages[pr.Parent.Name]
 if own then pr.Triggered:Connect(function() action:SetAttribute(own,os.clock()) end) end
 markers[pr]={}
end
-- Name and price above an own pad. The pad itself is no prompt, the server buys what the player stands on.
local function padSign(pad)
 if markers[pad] or pad:GetAttribute("WMOwner")~=player.UserId then return end
 local entry={price=pad:GetAttribute("WMPrice")}
 markers[pad]=entry
 local function change()
  entry.open=pad:GetAttribute("WMOpen")==true
  if not entry.open or entry.tag then return end
  local tag=block(gui,"Marker",0,0,152,56,ink,11)
  tag.AnchorPoint=Vector2.new(.5,1)
  tag.Visible=false
  tag.ZIndex=0
  outline(tag,line)
  icon(tag,"Icon",4,9,38,pictureOf(pad.Name:sub(1,-4)))
  entry.heading=label(tag,"Title",46,4,102,29,13,ivory)
  entry.heading.TextWrapped=true
  entry.cost=label(tag,"Price",46,34,102,18,15,amber)
  entry.tag=tag
 end
 pad:GetAttributeChangedSignal("WMOpen"):Connect(change)
 change()
end
map.DescendantAdded:Connect(function(o)
 if o:IsA("ProximityPrompt") then task.defer(function() if o.Parent then sign(o) end end)
 elseif o:IsA("BasePart") and o.Name:sub(-3)=="Pad" then task.defer(function() if o.Parent and o:GetAttribute("WMPrice") then padSign(o) end end) end
end)
map.DescendantRemoving:Connect(function(o)
 if markers[o] then
  if markers[o].tag then markers[o].tag:Destroy() end
  markers[o]=nil
 end
end)
for _,o in map:GetDescendants() do if o:IsA("BasePart") and o:GetAttribute("WMPrice") then padSign(o) else sign(o) end end
local shop,picker,value
RunService.PreRender:Connect(function()
 local cam=workspace.CurrentCamera
 local root=player.Character and player.Character:FindFirstChild("HumanoidRootPart")
 active=nil
 local best=math.huge
 local taken={}
 local open=modal()
 local near={}
 for pr,info in markers do
  if info.tag then info.tag.Visible=false end
  if not (root and cam and pr.Parent) then continue end
  if info.price then
   -- On a small phone the task card already names the pad and its price.
   if not info.open or open or card.on and low() then continue end
   info.dist=(pr.Position-root.Position).Magnitude
   if info.dist<92 then table.insert(near,pr) end
  elseif pr.Enabled then
   local dist=(pr.Parent.Position-root.Position).Magnitude
   if dist<=pr.MaxActivationDistance and dist<best then active=pr best=dist end
  end
 end
 -- The closest sign wins the space on the screen.
 table.sort(near,function(a,b) return markers[a].dist<markers[b].dist end)
 local size=gui.AbsoluteSize
 local thumbs=input.PreferredInput==Enum.PreferredInput.Touch
 for _,pad in near do
  local info=markers[pad]
  -- Beside whoever stands on the pad, so that the figure does not hide it.
  local pt,visible=cam:WorldToScreenPoint(pad.Position+(if info.dist<4.5 then cam.CFrame.RightVector*6 else Vector3.yAxis*3))
  if not visible or pt.Y<64 or pt.X<80 or pt.X>size.X-80 then continue end
  -- A sign behind the panels moves down below them, when that is not far.
  local top=pt.Y
  for _,o in {panel,tools,guide,notice} do
   local bottom=o.AbsolutePosition.Y+o.AbsoluteSize.Y+60
   if o.Visible and top<bottom and pt.X-80<o.AbsolutePosition.X+(if o==tools then 195 else o.AbsoluteSize.X) then top=bottom end
  end
  if top>pt.Y+75 then continue end
  pt=Vector2.new(pt.X,top)
  -- Keep the thumbstick and the jump button free.
  if thumbs and pt.Y>size.Y-110 and (pt.X<205 or pt.X>size.X-205) then continue end
  -- Not behind the price panel.
  local overlap=value and value.Visible and pt.X+80>value.AbsolutePosition.X and pt.Y-60<value.AbsolutePosition.Y+value.AbsoluteSize.Y
  for _,other in taken do
   if math.abs(other.X-pt.X)<158 and math.abs(other.Y-pt.Y)<60 then overlap=true break end
  end
  if overlap then continue end
  table.insert(taken,pt)
  info.tag.Position=UDim2.fromOffset(pt.X,pt.Y)
  -- The player already stands in front of the line, so the sign only names the last part. The top level and the finish name the line.
  local long=t(pad.Name:sub(1,-4))
  info.heading.Text=if pad.Name:find("Max") or pad.Name:find("Lux") then long else long:match("^.* · (.+)$") or long
  info.cost.Text=if info.price==0 then t("free") else "$ "..info.price
  info.cost.TextColor3=if pad:GetAttribute("WMReady") then amber else red
  info.tag.Visible=true
 end
 -- Getting on in the tutorial: the bubble of Roblox only comes while the seat is in the picture, this button always.
 card.ride=nil
 local hint=gui:GetAttribute("Hint")
 if card.on and root and (hint=="hintRide" or hint=="hintRideCar") then
  local plot=map:FindFirstChild(attr("Plot") or "")
  local rig=plot and plot:FindFirstChild("Business") and plot.Business:FindFirstChild(attr("Vehicle") or "Quad")
  local seat=rig and rig:FindFirstChild("Seat")
  local pr=seat and seat:FindFirstChild("DrivePrompt")
  if pr and pr.Enabled and (seat.Position-root.Position).Magnitude<=pr.MaxActivationDistance then card.ride=pr active=nil end
 end
 action.Visible=(active~=nil or card.ride~=nil) and not open
 if action.Visible then
  local touch,stick=input.PreferredInput==Enum.PreferredInput.Touch,input.PreferredInput==Enum.PreferredInput.Gamepad
  key.Text=if touch or stick then "" else (card.ride or active).KeyboardKeyCode.Name
  tap.Visible=touch
  key.Pad.Visible=stick
  if stick then key.Pad.Image=input:GetImageForKeyCode((card.ride or active).GamepadKeyCode) end
  local head,text,picture,ok
  if card.ride then
   local kind=attr("Vehicle") or "Quad"
   head,text,picture,ok=if kind=="Quad" then "Quad" else t(kind),t("ride"),kind,true
  else head,text,picture,ok=describe(active) end
  title.Text=head
  verb.Text=text
  verb.TextColor3=if ok then amber elseif ok==false then red else ivory
  if picture then Icons.apply(actionIcon,picture) else actionIcon.Visible=false end
 end
end)
local pressing=false
action.Activated:Connect(function()
 if pressing then return end
 local seat=card.ride
 if seat then
  pressing=true
  actionEvent:FireServer(seat)
  task.wait(.25)
  pressing=false
  return
 end
 local p=active
 if not p then return end
 if pages[p.Parent.Name] then action:SetAttribute(pages[p.Parent.Name],os.clock()) return end
 pressing=true
 actionEvent:FireServer(p)
 task.wait(.25)
 pressing=false
end)

-- Road guide
local pin=block(gui,"Waypoint",0,0,42,42,ink,21)
pin.AnchorPoint=Vector2.new(.5,1)
pin.Visible=false
outline(pin,amber,2)
local pinIcon=icon(pin,"Icon",5,5,32)
local compass=block(gui,"RoadGuide",0,0,178,52,ink,14)
outline(compass,line)
compass.Visible=false
block(compass,"Disc",5,5,42,42,deep,21)
local arrow=icon(compass,"Direction",11,11,30,"Arrow")
arrow.ImageColor3=amber
local destinationLabel=label(compass,"Destination",54,6,118,21,15,ivory)
local distanceLabel=label(compass,"Distance",54,27,118,19,14,amber)
local guidePoint
local nextGuide=0
-- The road guide has something to say. While the card is there it says it.
local onRoad=false
local function guidance(root,camera,target)
 local hum=root.Parent:FindFirstChildOfClass("Humanoid")
 local seat=hum and hum.SeatPart
 local destination=attr("Destination")
 if not seat or not seat:IsA("VehicleSeat") or not destination or (attr("Bay") or ""):sub(1,-2)==destination then
  onRoad=false guidePoint=nil nextGuide=0
  return
 end
 local now=os.clock()
 if now>=nextGuide then
  nextGuide=now+.2
  compass.Position=if narrow() then UDim2.new(1,-186,0,notice.AbsolutePosition.Y+(if notice.Visible then 46 else 0)) else UDim2.new(.5,math.max(-89,tools.AbsolutePosition.X+200-gui.AbsoluteSize.X*.5),0,if low() then 4 else 10)
  destinationLabel.Text=if destination=="Market" then t("market") elseif destination=="Dealer" then t("dealer") else t("plot").." "..t("plot"..destination)
  local metres
  local store=map:FindFirstChild(destination)
  local parking=destination=="Market" or destination=="Dealer"
  if store and parking then
   local available=false
   for _,i in {2,3,1,4} do
    local bay=store:FindFirstChild("Bay"..i)
    if not bay or not bay:GetAttribute("WMReserved") then
     local point=store:GetAttribute("Bay"..i)
     if point then target=point available=true break end
    end
   end
   -- All bays taken: still the way there, the message comes in front of the shop.
   if not available and (target-root.Position).Magnitude*.28<60 then
    guidePoint=nil
    onRoad=true
    arrow.Rotation=0
    distanceLabel.Text=t("full")
    return
   end
  end
  guidePoint,metres=route(root.Position,destination,target)
  onRoad=parking or metres>5
  local brake=parking and metres<=22 and seat.AssemblyLinearVelocity.Magnitude>18
  distanceLabel.Text=math.round(metres).." m"..(if brake then " · "..t("brake") else "")
 end
 if guidePoint then
  local d=guidePoint-root.Position
  local forward=camera.CFrame.LookVector
  arrow.Rotation=math.deg(math.atan2(d.Z*forward.X-d.X*forward.Z,d.X*forward.X+d.Z*forward.Z))
 end
end
RunService.PreRender:Connect(function()
 local camera=workspace.CurrentCamera
 local target=attr("Target")
 local root=player.Character and player.Character:FindFirstChild("HumanoidRootPart")
 if not panel.Visible or not root or not camera or typeof(target)~="Vector3" then
  onRoad=false
  compass.Visible=false
  pin.Visible=false
  range.Text=""
  return
 end
 guidance(root,camera,target)
 compass.Visible=onRoad and not card.on
 local metres=(target-root.Position).Magnitude*.28
 range.Text=if compass.Visible then "" else math.round(metres).." m"
 local p,inView=camera:WorldToScreenPoint(target+Vector3.yAxis*7)
 -- The arrow of the tutorial shows the same place in the world.
 pin.Visible=not gui:GetAttribute("Arrows") and not compass.Visible and inView and metres>5 and (p.X>470 or p.Y>200) and not modal()
 if pin.Visible then
  pin.Position=UDim2.fromOffset(p.X,p.Y)
  Icons.apply(pinIcon,pictureOf(attr("GoalIcon") or ""))
 end
end)

-- The task card. WM02Guide knows the step and its place (Hint, HintIcon, HintAt), the module Task the words.
do
 local Task=require(script:WaitForChild("Task"))
 local press=Instance.new("UIScale",action)
 local shown,since,nextText="",0,0
 local place
 local function words()
  local goal,what=attr("Goal"),attr("GoalIcon")
  local hint=gui:GetAttribute("Hint")
  local kind=input.PreferredInput
  local key,why,at=Task.of({hint=hint,goal=goal,what=what,dest=attr("Destination"),near=typeof(attr("Target"))=="Vector3" and place~=nil and (attr("Target")-place).Magnitude<200,
   input=if kind==Enum.PreferredInput.Touch then "Touch" elseif kind==Enum.PreferredInput.Gamepad then "Pad" else "Key"})
  local reason=if why then t(why) else ""
  if why=="whyBuild" then
   local plot=map:FindFirstChild(attr("Plot") or "")
   local pad=plot and plot:FindFirstChild("Business") and plot.Business:FindFirstChild(what.."Pad")
   local price=pad and pad:GetAttribute("WMPrice")
   reason..=" "..stationName(what)..(if price and price>0 then " · $ "..price else "")
  end
  card.what.Text=if key then t(key) else goalText()
  card.why.Text=reason
  local dest=attr("Destination")
  card.place=if at=="station" then stationName(what)
   elseif at=="vehicle" then (if (attr("Vehicle") or "Quad")=="Quad" then "Quad" else t(attr("Vehicle")))
   elseif at=="shop" then t(if dest=="Dealer" then "dealer" else "market")
   elseif at=="home" then t("plot") else nil
  local picture=gui:GetAttribute("HintIcon") or what or ""
  Icons.apply(card.icon,pictureOf(if at=="shop" and hint~="hintPark" and hint~="hintBuy" and hint~="hintSupply" and hint~="hintSell" then dest else picture))
  -- A new task announces itself.
  local now=(hint or "").."|"..(goal or "").."|"..(what or "").."|"..(dest or "")
  if now~=shown then shown=now since=os.clock() end
 end
 RunService.PreRender:Connect(function()
  guide.Visible=card.on and not modal()
  local now=os.clock()
  local pulse=.5+.5*math.sin(now*6)
  local hint=gui:GetAttribute("Hint")
  -- The button that does the task breathes.
  local ready=card.on and (active~=nil or card.ride~=nil) and verb.TextColor3==amber and hint~=nil and hint~="hintLoad"
  press.Scale=if ready then 1+.05*pulse else 1
  local stow=gui:FindFirstChild("Extras") and gui.Extras:FindFirstChild("Stow")
  if stow then stow.BackgroundColor3=if card.on and hint=="hintLoad" then blue:Lerp(green,pulse) else blue end
  if not guide.Visible then return end
  place=gui:GetAttribute("HintAt")
  if now>=nextText then nextText=now+.15 words() end
  local fresh=math.clamp(1-(now-since)/.9,0,1)
  card.edge.Color=amber:Lerp(green,fresh)
  card.edge.Thickness=2.5+3*fresh
  local camera=workspace.CurrentCamera
  local root=player.Character and player.Character:FindFirstChild("HumanoidRootPart")
  local text,turn="",nil
  if onRoad then
   -- Along the road, not through the houses.
   text=distanceLabel.Text turn=arrow.Rotation
  elseif place and root and camera then
   local d=place-root.Position
   local metres=Vector3.new(d.X,0,d.Z).Magnitude*.28
   if metres<2.5 then text=t("taskHere") else
    local f=camera.CFrame.LookVector
    turn=math.deg(math.atan2(d.Z*f.X-d.X*f.Z,d.X*f.X+d.Z*f.Z))
    text=math.round(metres).." m"
   end
  end
  card.arrow.Visible=turn~=nil
  if turn then card.arrow.Rotation=turn end
  card.where.Position=UDim2.fromOffset(if turn then 127 else 94,61)
  card.where.Text=if text~="" and card.place then card.place.." · "..text else text
 end)
end

-- Speedometer: only for whoever drives. 1 stud is 0.28 m.
do
 local FULL,COUNT=80,21
 local dial=block(gui,"Speed",0,0,108,108,ink,54)
 dial.AnchorPoint=Vector2.one
 dial.Visible=false
 outline(dial,line,2)
 local dialScale=Instance.new("UIScale",dial)
 block(dial,"Disc",22,22,64,64,deep,32)
 local ticks={}
 for i=1,COUNT do
  local angle=-125+250*(i-1)/(COUNT-1)
  local a=math.rad(angle)
  local mark=block(dial,"Tick",54+43*math.sin(a),54-43*math.cos(a),4,if i%5==1 then 13 else 9,line,2)
  mark.AnchorPoint=Vector2.one*.5
  mark.Rotation=angle
  ticks[i]=mark
 end
 local number=label(dial,"Number",24,34,60,32,28,ivory,center)
 local unit=label(dial,"Unit",34,66,40,13,11,mute,center)
 unit.Text="km/h"
 local shown,lit,clock=0,0,0
 -- Bottom right. On touch above the jump button, which has another size on a tablet.
 local function put()
  local size=gui.AbsoluteSize
  local s=if low() then .85 else 1
  dialScale.Scale=s
  local x,y=size.X-14,size.Y-14
  if input.PreferredInput==Enum.PreferredInput.Touch then
   local small=math.min(size.X,size.Y)<=500
   local touch=player.PlayerGui:FindFirstChild("TouchGui")
   local jump=touch and touch:FindFirstChild("JumpButton",true)
   local top=if jump then jump.AbsolutePosition.Y-gui.AbsolutePosition.Y else size.Y-(if small then 90 else 210)
   local middle=if jump then jump.AbsolutePosition.X-gui.AbsolutePosition.X+jump.AbsoluteSize.X*.5 else size.X-(if small then 60 else 110)
   x,y=math.min(size.X-8,middle+54*s),top-8
   -- A very small phone has the road guide there: go beside the jump button.
   if compass.Visible and compass.AbsolutePosition.X+compass.AbsoluteSize.X>gui.AbsolutePosition.X+x-108*s and y-108*s<compass.AbsolutePosition.Y-gui.AbsolutePosition.Y+compass.AbsoluteSize.Y then
    x,y=middle-(if small then 45 else 70),size.Y-10
   end
  end
  dial.Position=UDim2.fromOffset(x,y)
 end
 RunService.Heartbeat:Connect(function(dt)
  clock+=dt
  if clock<1/15 then return end
  clock=0
  local hum=player.Character and player.Character:FindFirstChildOfClass("Humanoid")
  local seat=hum and hum.SeatPart
  local on=seat~=nil and seat:IsA("VehicleSeat") and not modal()
  if not on then dial.Visible=false shown=0 return end
  put()
  local speed=seat.AssemblyLinearVelocity.Magnitude*.28*3.6
  shown+=(speed-shown)*.45
  if shown<.5 then shown=0 end
  number.Text=tostring(math.round(shown))
  local n=math.clamp(math.round(shown/FULL*COUNT),0,COUNT)
  if n~=lit then
   for i=math.min(n,lit)+1,math.max(n,lit) do ticks[i].BackgroundColor3=if i>n then line elseif i>17 then red elseif i>11 then amber else green end
   lit=n
  end
  dial.Visible=true
 end)
end

-- Hardware store: one card per product, two sizes, delivery to the hands or the parked ATV
shop=block(gui,"Shop",0,0,624,322,ink,20)
shop.AnchorPoint=Vector2.one*.5
shop.Position=UDim2.fromScale(.5,.5)
shop.Visible=false
shop.Active=true
table.insert(dialogs,shop)
outline(shop,line,2)
local shopScale=Instance.new("UIScale",shop)
icon(shop,"Icon",18,13,32,"Market").ImageColor3=amber
local shopTitle=label(shop,"Title",60,13,250,32,24,ivory)
icon(shop,"Coin",448,14,30,"Coin")
local shopMoney=label(shop,"Money",484,14,78,30,22,ivory)
local function closer(parent,x,y)
 local b=block(parent,"Close",x,y,44,40,deep,11,"TextButton")
 icon(b,"X",11,9,22,"Close")
 return b
end
closer(shop,568,10).Activated:Connect(function() shop.Visible=false end)
local ticket,parked,goods
local place="Hand"
local tabs={}
for i,id in {"Hand","Rack"} do
 local b=block(shop,id,18+(i-1)*298,58,290,44,deep,11,"TextButton")
 local head=icon(b,"Icon",10,6,32,if id=="Hand" then "Hand" else "Quad")
 tabs[id]={button=b,head=head,edge=outline(b,line,2),text=label(b,"Text",52,8,176,28,16,ivory),used=label(b,"Used",230,8,50,28,16,amber,right)}
end
local cards={}
do
local shelf=Instance.new("ScrollingFrame")
shelf.Name="Cards"
shelf.Position=UDim2.fromOffset(18,112)
shelf.Size=UDim2.fromOffset(590,204)
shelf.BackgroundTransparency=1
shelf.BorderSizePixel=0
shelf.ScrollBarThickness=5
shelf.ScrollBarImageColor3=amber
shelf.ScrollingDirection=Enum.ScrollingDirection.X
shelf.CanvasSize=UDim2.new()
shelf.Parent=shop
end
-- Wood, two kinds of pallets, three supplies and empty pallets.
for i=1,7 do
 local card=block(shop.Cards,"Card"..i,(i-1)*149,0,141,198,deep,13)
 local c={frame=card,picture=icon(card,"Icon",38,4,64),name=label(card,"Name",6,68,129,22,16,ivory,center),buttons={}}
 for size=1,2 do
  local b=block(card,if size==1 then "Normal" else "Large",7,46+size*50,127,44,blue,10,"TextButton")
  icon(b,"Stool",5,9,26,"Stool")
  c.buttons[size]={button=b,uses=label(b,"Uses",32,10,38,24,14,ivory),price=label(b,"Price",70,8,51,28,17,ivory,right)}
  b.Activated:Connect(function()
   local item=goods and goods[i]
   if not shop.Visible or not item then return end
   shop.Visible=false
   if item.single then remote:FireServer(item.id,ticket) return end
   remote:FireServer(item.id..(if place=="Hand" then (if size==1 then "NormalHand" else "LargeHand") else (if size==1 then "NormalRack" else "Market")),ticket)
  end)
 end
 c.lock=icon(card,"Lock",54,104,34,"Lock")
 c.lock.ImageColor3=mute
 c.need=label(card,"Need",8,144,125,42,13,mute,center)
 c.need.TextWrapped=true
 cards[i]=c
end
local function drawShop()
 if not goods then return end
 shopTitle.Text=t("market")
 shopMoney.Text="$ "..(attr("Money") or 0)
 if not parked then place="Hand" end
 for id,tab in tabs do
  local on=id==place
  local vehicle=attr("Vehicle") or "Quad"
  if id=="Rack" then Icons.apply(tab.head,vehicle) end
  tab.text.Text=t(if id=="Hand" then "carry" elseif not parked then "missing" elseif vehicle=="Quad" then "rack" else "rackVehicle")
  tab.used.Text=(attr(id) or 0).."/"..(if id=="Rack" then attr("RackMax") or 2 else 2)
  tab.button.BackgroundColor3=if on then line else deep
  tab.edge.Color=if on then amber else line
  tab.button.Interactable=id=="Hand" or parked==true
  tab.text.TextColor3=if id=="Rack" and not parked then mute else ivory
 end
 -- More than four cards scroll, the cut fifth one shows it.
 shop.Cards.CanvasSize=UDim2.fromOffset(if #goods>4 then #goods*149-8 else 0,0)
 for i,c in cards do
  local item=goods[i]
  c.frame.Visible=item~=nil
  if not item then continue end
  Icons.apply(c.picture,item.icon)
  c.picture.ImageTransparency=if item.open then 0 else .55
  c.name.Text=t(item.icon)
  c.lock.Visible=not item.open
  c.need.Visible=not item.open
  if not item.open then c.need.Text=stationName(item.station) end
  for size,b in c.buttons do
   b.button.Visible=item.open and (size==2 or not item.single)
   b.uses.Text="×"..item.uses[size]
   b.price.Text="$ "..item.price[size]
   local ok=(attr(place) or 0)+size<=(if place=="Rack" then attr("RackMax") or 2 else 2) and item.price[size]<=(attr("Money") or 0)
   -- A pallet needs the empty truck at the bay.
   if item.single then ok=parked==true and attr("Vehicle")==item.single and (attr("Rack") or 0)==0 and item.price[2]<=(attr("Money") or 0) end
   b.button.Interactable=ok
   b.button.BackgroundColor3=if ok then blue else hex("3A4C62")
   b.price.TextColor3=if item.price[size]>(attr("Money") or 0) then red else ivory
  end
 end
end
for id,tab in tabs do
 tab.button.Activated:Connect(function() place=id drawShop() end)
end
for _,id in {"Money","Hand","Rack","RackMax","Vehicle"} do
 player:GetAttributeChangedSignal("WM"..id):Connect(function() if shop.Visible then drawShop() end end)
end
remote.OnClientEvent:Connect(function(id,available,list)
 if modal() and not shop.Visible then return end
 ticket=id parked=available goods=list
 place=if available then "Rack" else "Hand"
 drawShop()
 shop.Visible=true
end)

-- Secondary actions: move goods between hands and ATV, or pick something else from the shelf
local extras=block(gui,"Extras",0,0,520,50,ink,0)
extras.BackgroundTransparency=1
extras.AnchorPoint=Vector2.new(.5,1)
extras.Position=UDim2.new(.5,0,1,-96)
extras.AutomaticSize=Enum.AutomaticSize.Y
Instance.new("UISizeConstraint",extras).MaxSize=Vector2.new(520,400)
extras.Size=UDim2.new(1,-16,0,50)
local row=Instance.new("UIListLayout",extras)
row.FillDirection=Enum.FillDirection.Horizontal
row.HorizontalAlignment=Enum.HorizontalAlignment.Center
row.VerticalAlignment=Enum.VerticalAlignment.Bottom
row.Wraps=true
row.SortOrder=Enum.SortOrder.LayoutOrder
row.Padding=UDim.new(0,7)
local function request(id) remote:FireServer(id,attr("TransferRevision")) end
local moves,moveIcon={},nil
for i,id in {"Stow","Take"} do
 local b=block(extras,id,0,0,176,48,blue,12,"TextButton")
 b.LayoutOrder=i
 local head=icon(b,"Icon",7,6,36,if id=="Stow" then "Quad" else "Hand")
 if id=="Stow" then moveIcon=head end
 moves[id]=label(b,"Text",50,8,120,32,15,ivory)
 b.Activated:Connect(function() request(id) end)
end
-- The same two moves with one key. It keeps its direction while more goods fit, so unloading does not flip back.
do
 local KEY,PAD=Enum.KeyCode.R,Enum.KeyCode.ButtonY
 local badges={}
 for id in moves do
  local b=label(extras[id],"Key",174,9,30,30,16,ink,center)
  b.BackgroundColor3=amber
  b.BackgroundTransparency=0
  b.Text=KEY.Name
  Instance.new("UICorner",b).CornerRadius=UDim.new(0,8)
  badges[id]={b,icon(b,"Pad",3,3,24)}
 end
 local way,last,lastAt=nil,nil,0
 local function draw()
  local stow,take=extras.Stow.Visible,extras.Take.Visible
  if not (stow and way=="Stow" or take and way=="Take") then way=if stow then "Stow" elseif take then "Take" else nil end
  local kind=input.PreferredInput
  local touch,pad=kind==Enum.PreferredInput.Touch,kind==Enum.PreferredInput.Gamepad
  for id,b in badges do
   local on=id==way and not touch
   b[1].Visible=on
   b[1].TextTransparency=if pad then 1 else 0
   b[2].Visible=on and pad
   if b[2].Visible then b[2].Image=input:GetImageForKeyCode(PAD) end
   extras[id].Size=UDim2.fromOffset(if on then 212 else 176,48)
  end
 end
 for id in moves do extras[id]:GetPropertyChangedSignal("Visible"):Connect(draw) end
 input:GetPropertyChangedSignal("PreferredInput"):Connect(draw)
 draw()
 input.InputBegan:Connect(function(o,processed)
  if processed or (o.KeyCode~=KEY and o.KeyCode~=PAD) or not way or not extras[way].Visible then return end
  -- One press too many must not undo the last one.
  local now=os.clock()
  if now-lastAt<(if way==last then .2 else .8) then return end
  last,lastAt=way,now
  request(way)
 end)
end
local picks={ShelfWood="Wood",ShelfCut="Boards",ShelfSanded="Sanded",ShelfRaw="Stool",ShelfPainted="StoolPaint",ShelfPacked="Carton",
 ShelfChairCut="ChairKit",ShelfChairSanded="ChairSanded",ShelfChairRaw="Chair",ShelfChairPainted="ChairPaint",ShelfChairPacked="ChairCarton",ShelfTablePacked="TableCarton",ShelfClosetPacked="ClosetCarton",ShelfSofaPacked="SofaCarton",ShelfVitrinePacked="VitrineCarton",ShelfBedPacked="BedCarton",ShelfDresserPacked="DresserCarton",ShelfTableLux="TableLux",ShelfClosetLux="ClosetLux",ShelfSofaLux="SofaLux",ShelfVitrineLux="VitrineLux",ShelfBedLux="BedLux",ShelfDresserLux="DresserLux",ShelfPallet="Pallet",ShelfScrews="Screws",ShelfPaint="Lacquer",ShelfWrap="Wrap"}
local pickButtons={}
for id,picture in picks do
 local b=block(extras,id,0,0,50,50,ink,12,"TextButton")
 outline(b,line,2)
 icon(b,"Icon",4,4,42,picture)
 b.Visible=false
 b.Activated:Connect(function() request(id) end)
 pickButtons[id]=b
end
RunService.Heartbeat:Connect(function()
 local plot=map:FindFirstChild(attr("Plot") or "")
 local f=plot and plot:FindFirstChild("Business")
 local q=f and f:FindFirstChild(attr("Vehicle") or "Quad")
 local c=q and q:FindFirstChild("Chassis")
 local root=player.Character and player.Character:FindFirstChild("HumanoidRootPart")
 local market=map:FindFirstChild("Market")
 local till=market and market:FindFirstChild("Checkout")
 if shop.Visible and (not root or not till or (root.Position-till.Position).Magnitude>13) then shop.Visible=false end
 local open=modal() or attr("Running")~=nil
 local quadAt=if c and c.Anchored and root then (root.Position-c.Position).Magnitude else math.huge
 local store=f and f:FindFirstChild("Store")
 local shelfAt=if store and root then (root.Position-store.Position).Magnitude else math.huge
 local list=attr("ShelfList") or ""
 local atShelf=not open and list~="" and shelfAt<=10 and shelfAt<=quadAt
 local vehicle=attr("Vehicle") or "Quad"
 local atQuad=not open and not atShelf and quadAt<(if vehicle=="Quad" then 10 else 15)
 local hand,rack=attr("Hand") or 0,attr("Rack") or 0
 -- On a small phone the lower place is better while it is free: the bubble of Ida needs the middle.
 extras.Position=UDim2.new(.5,0,1,if low() and not action.Visible then -24 else -96)
 extras.Stow.Visible=atQuad and hand>0 and rack<(attr("RackMax") or 2)
 Icons.apply(moveIcon,vehicle)
 moves.Stow.Text=t(if vehicle=="Quad" then "stow" else "stowVehicle")
 -- In the tutorial nobody should take down again what he has just loaded.
 local hint=if card.on then gui:GetAttribute("Hint") else nil
 extras.Take.Visible=atQuad and rack>0 and hand<2 and hint~="hintRide" and hint~="hintPad" and hint~="hintOff"
 for id,b in pickButtons do
  b.Visible=atShelf and id~=attr("ShelfMain") and table.find(string.split(list,","),id)~=nil
 end
end)

-- What the current package is worth. Server figures, shown at a station and with goods in hand.
value=block(gui,"Value",0,0,216,112,ink,14)
value.AnchorPoint=Vector2.new(1,0)
value.Visible=false
outline(value,line)
local valueIcon=icon(value,"Icon",9,5,38)
local valueTitle=label(value,"Title",54,10,152,28,17,ivory)
local rows={}
for i,id in {"material","work","value"} do
 local color=if id=="value" then amber else ivory
 local y=if id=="value" then 88 else 29+i*18
 local name=label(value,id.."Label",12,y,128,17,14,if id=="value" then amber else mute)
 rows[id]={name,label(value,id,140,y,64,17,14,color,right)}
end
block(value,"Rule",12,84,192,1,line,0)
RunService.PreRender:Connect(function()
 local stage,material,work=attr("QuoteStage"),attr("QuoteMaterial"),attr("QuoteWork")
 local hum=player.Character and player.Character:FindFirstChildOfClass("Humanoid")
 local atStation=active~=nil and active:GetAttribute("WMStation")~=nil
 local carrying=stage~="Holzpaket" and (attr("Hand") or 0)>0 and stage~=nil and (attr("HandItems") or ""):find(stage,1,true)~=nil
 value.Visible=stage~=nil and material~=nil and work~=nil and (atStation or carrying) and not (hum and hum.SeatPart) and not modal()
 -- A small phone has only room for the task.
 if card.on and low() then value.Visible=false end
 if not value.Visible then return end
 -- Below the player list on a monitor, under the other panels on a narrow phone.
 value.Position=UDim2.new(1,-10,0,if narrow() then notice.AbsolutePosition.Y+(if notice.Visible then 46 else 0) elseif low() then (if again.Visible and gui.AbsoluteSize.X-226<tools.AbsolutePosition.X+200 then 54 else 4) else 170)
 Icons.apply(valueIcon,Icons.stage[stage])
 valueTitle.TextColor3=if attr("QuoteMaster") then amber else ivory
 valueTitle.Text=if attr("QuoteMaster") then t("masterpiece") elseif stage=="Holzpaket" then t("Wood").." → "..t("Cut") else t(names[stage])
 rows.material[1].Text=t("material") rows.material[2].Text="$ "..material
 rows.work[1].Text=t("refine") rows.work[2].Text="+$ "..work
 rows.value[1].Text=t("value") rows.value[2].Text="$ "..material+work
end)

-- Explicit language confirmation on first join, reachable again during play
picker=block(gui,"Languages",0,0,330,312,ink,18)
picker.AnchorPoint=Vector2.one*.5
picker.Position=UDim2.fromScale(.5,.5)
picker.Visible=false
picker.Active=true
table.insert(dialogs,picker)
outline(picker,line,2)
local fit=Instance.new("UIScale",picker)
icon(picker,"Globe",16,13,30,"Globe").ImageColor3=amber
local heading=label(picker,"Title",56,13,210,30,21,ivory)
local dismiss=closer(picker,274,9)
local apply=block(picker,"Confirm",16,252,298,48,blue,12,"TextButton")
local applyText=label(apply,"Text",10,8,278,32,18,ivory,center)
-- Skipping the tutorial costs the remaining bonuses, so it asks first.
local ask=block(gui,"SkipGuide",0,0,360,176,ink,18)
ask.AnchorPoint=Vector2.one*.5
ask.Position=UDim2.fromScale(.5,.5)
ask.Visible=false
ask.Active=true
table.insert(dialogs,ask)
outline(ask,line,2)
local askScale=Instance.new("UIScale",ask)
local askTitle=label(ask,"Title",20,16,320,30,21,ivory)
local askLoss=label(ask,"Loss",20,56,232,34,15,mute)
askLoss.TextWrapped=true
local askSum=label(ask,"Sum",256,58,84,30,20,red,right)
local askStay=block(ask,"Stay",20,108,184,50,blue,12,"TextButton")
local askStayText=label(askStay,"Text",8,9,168,32,17,ivory,center)
local askSkip=block(ask,"Skip",214,108,126,50,deep,12,"TextButton")
local askSkipText=label(askSkip,"Text",8,9,110,32,15,mute,center)
askStay.Activated:Connect(function() ask.Visible=false end)
askSkip.Activated:Connect(function() ask.Visible=false skipRemote:FireServer() end)
card.skip.Activated:Connect(function()
 if modal() then return end
 askTitle.Text=t("skipTitle") askLoss.Text=t("skipLoss")
 askSum.Text="$ "..(attr("GuideLeft") or 0)
 askStayText.Text=t("stay") askSkipText.Text=t("skip")
 ask.Visible=true
end)

-- Company: two words and a colour, shown on the board at the entrance
local firmBox=block(gui,"CompanyDialog",0,0,392,330,ink,18)
firmBox.AnchorPoint=Vector2.one*.5
firmBox.Position=UDim2.fromScale(.5,.5)
firmBox.Visible=false
firmBox.Active=true
table.insert(dialogs,firmBox)
outline(firmBox,line,2)
local firmScale=Instance.new("UIScale",firmBox)
local firmTitle=label(firmBox,"Title",20,13,290,30,21,ivory)
closer(firmBox,336,9).Activated:Connect(function() firmBox.Visible=false end)
local board=block(firmBox,"Board",16,58,360,64,blue,10)
local boardText=label(board,"Text",14,10,332,44,28,ivory,center)
local pick={1,1,1}
local words={}
local swatches={}
local function drawFirm()
 board.BackgroundColor3=hex(Company.colors[pick[3]])
 boardText.Text=Company.name(pick[1],pick[2])
 boardText.TextColor3=Company.ink(pick[3])
 words[1].Text=Company.first[pick[1]] words[2].Text=Company.second[pick[2]]
 for i,s in swatches do s.Color=if i==pick[3] then ivory else ink end
end
for i,list in {Company.first,Company.second} do
 local x=16+(i-1)*184
 words[i]=label(firmBox,"Word"..i,x+46,132,84,44,16,ivory,center)
 for side,step in {-1,1} do
  local b=block(firmBox,"Step"..i..side,if step<0 then x else x+132,132,44,44,deep,11,"TextButton")
  icon(b,"Arrow",11,11,22,"Arrow").Rotation=step*90
  b.Activated:Connect(function() pick[i]=(pick[i]-1+step)%#list+1 drawFirm() end)
 end
end
for i,color in Company.colors do
 local b=block(firmBox,"Color"..i,16+(i-1)*46,188,38,38,hex(color),19,"TextButton")
 swatches[i]=outline(b,ink,3)
 b.Activated:Connect(function() pick[3]=i drawFirm() end)
end
local random=Random.new()
local mix=block(firmBox,"Shuffle",16,260,130,52,deep,12,"TextButton")
icon(mix,"Icon",10,15,22,"Recover").ImageColor3=amber
local mixText=label(mix,"Text",38,11,84,30,15,ivory)
local function shuffle()
 pick[1]=random:NextInteger(1,#Company.first) pick[2]=random:NextInteger(1,#Company.second)
 drawFirm()
end
mix.Activated:Connect(shuffle)
local firmSave=block(firmBox,"Save",156,260,220,52,blue,12,"TextButton")
local firmSaveText=label(firmSave,"Text",10,10,200,32,18,ivory,center)
firmSave.Activated:Connect(function()
 firmBox.Visible=false
 companyRemote:FireServer(pick[1],pick[2],pick[3])
end)
local function openFirm()
 if modal() then return end
 local a,b,c=(attr("Company") or ""):match("^(%d+)|(%d+)|(%d+)$")
 if a and Company.valid(tonumber(a),tonumber(b),tonumber(c)) then
  pick={tonumber(a),tonumber(b),tonumber(c)} drawFirm()
 else shuffle() end
 firmTitle.Text=t("company") mixText.Text=t("shuffle") firmSaveText.Text=t("confirm")
 firmBox.Visible=true
end
firm.Activated:Connect(openFirm)
-- Offered once per visit after the tutorial, as long as there is no company yet.
local offered=false
local function offerFirm()
 local step=attr("Guide")
 if offered or attr("Starter")~=true or attr("Company") or (step~=0 and step~=6) or attr("LanguageConfirmed")==false then return end
 offered=true
 task.wait(2.5)
 while modal() do task.wait(.5) end
 if not attr("Company") then openFirm() end
end
for _,id in {"WMGuide","WMStarter"} do player:GetAttributeChangedSignal(id):Connect(offerFirm) end
task.spawn(offerFirm)
-- New start: conditions on the left, permanent perks on the right, a second page asks before the reset.
local redo=block(gui,"RestartDialog",0,0,624,334,ink,18)
redo.AnchorPoint=Vector2.one*.5
redo.Position=UDim2.fromScale(.5,.5)
redo.Visible=false
redo.Active=true
table.insert(dialogs,redo)
outline(redo,line,2)
local redoScale=Instance.new("UIScale",redo)
local drawRestart
do -- keeps the names below out of the limit of 200 locals
local redoTitle=label(redo,"Title",20,13,330,30,22,ivory)
icon(redo,"Gem",460,13,30,"Gem")
local redoGems=label(redo,"Gems",494,14,66,28,20,ivory)
closer(redo,568,9).Activated:Connect(function() redo.Visible=false end)
local page=block(redo,"Page",0,56,624,278,ink,18)
page.BackgroundTransparency=1
local needTitle=label(page,"Need",20,0,200,20,14,mute)
local needCount=label(page,"Count",226,0,80,20,14,mute,right)
local perkTitle=label(page,"Perks",322,0,286,20,14,mute)
local list=Instance.new("ScrollingFrame")
list.Name="List"
list.Position=UDim2.fromOffset(16,24)
list.Size=UDim2.fromOffset(294,184)
list.BackgroundTransparency=1
list.BorderSizePixel=0
list.ScrollBarThickness=4
list.ScrollBarImageColor3=mute
list.ScrollingDirection=Enum.ScrollingDirection.Y
list.Parent=page
local go=block(page,"Go",16,216,592,48,blue,12,"TextButton")
local goText=label(go,"Text",16,8,400,32,18,ivory)
icon(go,"Gem",520,10,28,"Gem")
local goGems=label(go,"Gain",440,10,74,28,18,ivory,right)
local last=label(page,"Last",30,76,262,80,17,mute,center)
last.TextWrapped=true
local sure=block(redo,"Sure",0,56,624,278,ink,18)
sure.BackgroundTransparency=1
sure.Visible=false
local warn={}
for i,id in {"lose","keep"} do
 local card=block(sure,id,16+(i-1)*302,4,290,186,deep,13)
 icon(card,"Icon",14,14,24,if i==1 then "Close" else "Check").ImageColor3=if i==1 then red else green
 local body=label(card,"Text",16,50,258,122,17,ivory)
 body.TextWrapped=true
 body.TextYAlignment=Enum.TextYAlignment.Top
 warn[id]={label(card,"Title",48,11,228,30,18,if i==1 then red else green),body}
end
local back=block(sure,"Back",16,206,290,54,blue,12,"TextButton")
local backText=label(back,"Text",10,11,270,32,18,ivory,center)
local really=block(sure,"Really",318,206,290,54,deep,12,"TextButton")
outline(really,red,2)
local reallyText=label(really,"Text",10,11,270,32,18,red,center)
local function row(index,picture,text,value,done)
 local r=block(list,"Row"..index,0,(index-1)*44,284,40,deep,10)
 icon(r,"Icon",6,4,32,picture)
 label(r,"Name",46,7,134,26,14,ivory).Text=text
 label(r,"Value",182,7,66,26,14,if done then green else amber,right).Text=value
 if done then icon(r,"Done",256,10,20,"Check").ImageColor3=green end
end
local perkRows={}
local perkIcon={Start="Coin",Sale="Dealer",Hands="Hand",Crew="Worker"}
for i,id in {"Start","Sale","Hands","Crew"} do
 local r=block(page,"Perk"..id,318,24+(i-1)*47,290,43,deep,10)
 icon(r,"Icon",6,6,31,perkIcon[id])
 local p={name=label(r,"Name",46,3,140,21,14,ivory),effect=label(r,"Effect",46,23,70,17,13,green),pips={},level=0}
 for n=1,5 do p.pips[n]=block(r,"Pip"..n,120+(n-1)*15,29,12,6,line,3) end
 p.buy=block(r,"Buy",208,1,80,41,blue,9,"TextButton")
 p.gem=icon(p.buy,"Gem",44,9,22,"Gem")
 p.cost=label(p.buy,"Cost",6,8,34,24,16,ivory,right)
 p.max=icon(p.buy,"Max",29,10,22,"Check")
 p.max.ImageColor3=green
 p.buy.Activated:Connect(function()
  if not p.price or p.price>(attr("Gems") or 0) then return end
  -- The buttons are small on a phone, so gems need a second tap.
  if os.clock()-(p.asked or -9)>3 then
   p.asked=os.clock()
   p.buy.BackgroundColor3=amber p.cost.TextColor3=ink
   task.delay(3,drawRestart)
   return
  end
  p.asked=nil
  restartRemote:FireServer("Perk",id,p.level+1)
 end)
 perkRows[id]=p
end
function drawRestart()
 if not redo.Visible then return end
 local run=attr("Run") or 0
 redoTitle.Text=t("restart").." "..run+1
 redoGems.Text=tostring(attr("Gems") or 0)
 needTitle.Text=t("conditions") perkTitle.Text=t("perks")
 needCount.Text=(attr("Count") or 0).." / "..(attr("Total") or 0)
 for id,level,most,step,cost in string.gmatch(attr("Perks") or "","(%a+):(%d+):(%d+):(%d+):(%d+)") do
  local p=perkRows[id]
  level,most,step,cost=tonumber(level),tonumber(most),tonumber(step),tonumber(cost)
  p.level=level
  p.name.Text=t("perk"..id)
  local total=level*step
  -- Shorter work time is shown as speed.
  p.effect.Text=if id=="Start" then "+$ "..total elseif id=="Sale" then "+"..total.." %" else "+"..math.floor(100*total/(100-total)+.5).." %"
  p.effect.TextColor3=if level>0 then green else mute
  for n,pip in p.pips do pip.Visible=n<=most pip.BackgroundColor3=if n<=level then green else line end
  p.price=if cost>0 then cost else nil
  local able=p.price~=nil and p.price<=(attr("Gems") or 0)
  local asked=able and os.clock()-(p.asked or -9)<2.9
  p.buy.BackgroundColor3=if asked then amber elseif able then blue else ink
  p.buy.AutoButtonColor=able
  p.cost.Text=tostring(cost)
  p.cost.TextColor3=if asked then ink elseif able then ivory else mute
  p.cost.Visible=p.price~=nil p.gem.Visible=p.price~=nil p.max.Visible=p.price==nil
 end
 local need,gain,goals=(attr("Restart") or ""):match("^(%d+)|(%d+)|(.*)$")
 local ready=attr("RestartReady")==true
 go.Visible=need~=nil
 last.Visible=need==nil
 needTitle.Visible=need~=nil
 needCount.Visible=need~=nil
 last.Text=t("restartLast")
 if not ready then sure.Visible=false end
 page.Visible=not sure.Visible
 for key,o in warn do o[1].Text=t(key.."Title") o[2].Text=t(key.."Text") end
 backText.Text=t("cancel") reallyText.Text=t("restartNow")
 if not need then redoTitle.Text=t("restart") list:ClearAllChildren() list:SetAttribute("Drawn",nil) list.CanvasSize=UDim2.new() return end
 goText.Text=t("restart") goGems.Text="+"..gain
 go.BackgroundColor3=if ready then blue else deep
 go.AutoButtonColor=ready
 goText.TextColor3=if ready then ivory else mute
 local n=1
 local balance=attr("Money") or 0
 -- The rows are only built again when one of them changes.
 local drawn=table.concat({lang,attr("Restart"),attr("Missing") or "",math.min(balance,tonumber(need))},"|")
 if list:GetAttribute("Drawn")==drawn then return end
 list:SetAttribute("Drawn",drawn)
 list:ClearAllChildren()
 row(n,"Coin","$ "..need,"$ "..math.min(balance,tonumber(need)),balance>=tonumber(need))
 for stage,done in string.gmatch(goals,"(%a+):(%d)") do
  n+=1
  row(n,Icons.stage[stage],t(names[stage]),if done=="1" then "1 / 1" else "0 / 1",done=="1")
 end
 for id,price in string.gmatch(attr("Missing") or "","(%w+):(%d+)") do
  n+=1
  row(n,pictureOf(id),t(id),"$ "..price,false)
 end
 list.CanvasSize=UDim2.fromOffset(0,n*44-4)
end
go.Activated:Connect(function()
 if attr("RestartReady")~=true then return end
 sure.Visible=true
 drawRestart()
end)
back.Activated:Connect(function() sure.Visible=false drawRestart() end)
really.Activated:Connect(function()
 redo.Visible=false
 restartRemote:FireServer("Restart",attr("Run"))
end)
again.Activated:Connect(function()
 if modal() then return end
 sure.Visible=false
 redo.Visible=true
 drawRestart()
end)
for _,key in {"Run","Gems","Perks","Restart","RestartReady","Missing","Money"} do
 player:GetAttributeChangedSignal("WM"..key):Connect(drawRestart)
end
end
-- Office: money and goods of this run on the left, the machines of the table line on the right.
local desk=block(gui,"OfficeDialog",0,0,624,334,ink,18)
do
desk.AnchorPoint=Vector2.one*.5
desk.Position=UDim2.fromScale(.5,.5)
desk.Visible=false
desk.Active=true
table.insert(dialogs,desk)
outline(desk,line,2)
Instance.new("UIScale",desk)
icon(desk,"Icon",18,11,36,"Office")
local head=label(desk,"Title",62,13,164,30,22,ivory)
closer(desk,568,9).Activated:Connect(function() desk.Visible=false end)
local left=label(desk,"Run",20,54,280,20,14,mute)
local lineHead=label(desk,"Line",322,54,280,20,14,mute)
local figures={}
for i,id in {"income","spent","profit","soldCount","stockCount","crewCount"} do
 local r=block(desk,id,16,78+(i-1)*41,290,37,deep,10)
 icon(r,"Icon",6,3,31,({"Coin","Market","Dealer","TableCarton","Shelf","Worker"})[i])
 figures[id]={label(r,"Name",46,6,136,25,14,ivory),label(r,"Value",184,6,96,25,15,amber,right)}
end
local machines={}
for i=1,5 do
 local r=block(desk,"Machine"..i,318,78+(i-1)*49,290,45,deep,10)
 local picture=icon(r,"Icon",6,5,35,"AutoSaw")
 local lamp=block(r,"Lamp",262,14,17,17,line,9)
 machines[i]={label(r,"Name",48,3,142,20,14,ivory),label(r,"State",48,23,208,18,13,mute),lamp,label(r,"Stock",196,3,58,20,13,mute,right),r,picture}
end
-- The second office switches the right side: the lines, income per furniture, workers that wait.
local views={
 {title="tableLine","TableSaw","TableSand","TableAssemble","TablePaint","TablePack"},
 {title="closetLine","ClosetSaw","ClosetSand","ClosetAssemble","ClosetPaint","ClosetPack"},
 {title="sofaLine","SofaSaw","SofaSand","SofaAssemble","SofaPaint","SofaPack"},
 {title="vitrineLine","VitrineSaw","VitrineSand","VitrineAssemble","VitrinePaint","VitrinePack"},
 {title="bedLine","BedSaw","BedSand","BedAssemble","BedPaint","BedPack"},
 {title="dresserLine","DresserSaw","DresserSand","DresserAssemble","DresserPaint","DresserPack"},
 {title="furniture"},
 {title="crewCount"}
}
-- First run of each view. Furniture and crew come last.
local opens={1,1,3,3,4,4,1,1}
local GOODS,STAFF=7,8
local view=1
local viewTabs={}
for i,picture in {"TableCarton","ClosetCarton","SofaCarton","VitrineCarton","BedCarton","DresserCarton","Coin","Worker"} do
 local b=block(desk,"View"..i,232+(i-1)*41,8,38,44,deep,10,"TextButton")
 icon(b,"Icon",4,7,30,picture)
 viewTabs[i]={b,outline(b,line)}
 b:SetAttribute("View",i)
end
-- Five rows fit: the newest furniture.
local furniture={"Karton","StuhlKarton","TischKarton","SchrankKarton","SofaKarton","VitrineKarton","BettKarton","KommodeKarton"}
local crewIds={"Saw","Sand","Assemble","Paint","Pack","ChairSaw","ChairSand","ChairAssemble","ChairPaint","ChairPack","Porter","PorterB","PorterC","Stocker"}
local function draw()
 if not desk.Visible then return end
 head.Text=t("Office") left.Text=t("thisRun")
 local more=attr("Office2")
 if not more then view=1 end
 local list=views[view]
 lineHead.Text=t(list.title)
 local run=attr("Run") or 0
 if view==GOODS then local last=if run>=4 then 8 elseif run>=3 then 6 else 4 list=table.move(furniture,math.max(last-4,1),last,1,{}) end
 local place=0
 for i,row in viewTabs do
  row[1].Visible=more~=nil and run>=opens[i]
  if row[1].Visible then row[1].Position=UDim2.fromOffset(232+place*41,8) place+=1 end
  row[1].BackgroundColor3=if i==view then line else deep
 end
 local income,spent,sold,goods,crew=(attr("Office") or ""):match("^(%d+)|(%d+)|(%d+)|(%d+)|(%d+)$")
 if not income then desk.Visible=false return end
 local profit=tonumber(income)-tonumber(spent)
 for id,text in {income="$ "..income,spent="$ "..spent,profit=(if profit<0 then "-$ " else "$ ")..math.abs(profit),soldCount=sold,stockCount=goods,crewCount=crew} do
  figures[id][1].Text=t(id) figures[id][2].Text=text
 end
 figures.profit[2].TextColor3=if profit<0 then red else green
 if view==STAFF then
  -- Everybody who waits, with the reason.
  list={}
  for _,id in crewIds do
   local reason=attr("Crew"..id)
   if reason and reason~="working" and reason~="waitNext" and #list<5 then table.insert(list,id) end
  end
 end
 for i,m in machines do
  local id=list[i]
  m[5].Visible=id~=nil or view==STAFF and i==1
  m[3].Visible=view~=GOODS m[4].Text=""
  if view==STAFF then
   Icons.apply(m[6],if id and id:match("^Porter") then "Jack" else "Worker")
   m[1].Text=if id then stationName(id) else t("allWork")
   local reason=id and attr("Crew"..id)
   m[2].Text=if id then t(({needWood="woodMissing",needInput="goodsMissing",needSupply="supplyMissing",shelfFull="shelfIsFull"})[reason] or reason) else ""
   m[3].BackgroundColor3=if id then amber else green
  elseif id and view==GOODS then
   local income,count="0","0"
   local at,place=0,table.find(furniture,id)
   for row in more:gmatch("[^,]+") do at+=1 if at==place then income,count=row:match("^(%d+):(%d+)$") end end
   Icons.apply(m[6],Icons.stage[id])
   m[1].Text=t(names[id])
   m[2].Text="$ "..income.." · "..count.."×"
  elseif id then
   local state,stock,limit=(attr("St"..id) or ""):match("^(%a+)|(%d+)|(%d+)$")
   Icons.apply(m[6],pictureOf(id))
   m[1].Text=t(views[1][i])
   m[2].Text=if not state then t("build") elseif state=="NeedSupply" then t("supplyMissing") elseif state=="NeedWood" then t("woodMissing") elseif state=="Fill" then t("fill") else t("line"..state)
   m[3].BackgroundColor3=if state=="Run" then green elseif state=="Blocked" then amber elseif state=="NeedSupply" or state=="NeedWood" then red else line
   m[4].Text=if limit and limit~="0" then stock.."/"..limit else ""
  end
 end
end
for i,row in viewTabs do row[1].Activated:Connect(function() view=i draw() end) end
action:GetAttributeChangedSignal("Desk"):Connect(function()
 if modal() then return end
 desk.Visible=true
 draw()
end)
local watched={"Office","Office2","Language"}
for i=1,6 do for k=1,5 do table.insert(watched,"St"..views[i][k]) end end
for _,id in crewIds do table.insert(watched,"Crew"..id) end
for _,id in watched do player:GetAttributeChangedSignal("WM"..id):Connect(draw) end
end
-- Orders of the supply trucks and prices of the furniture store.
local trade=block(gui,"TradeDialog",0,0,624,334,ink,18)
do
trade.AnchorPoint=Vector2.one*.5
trade.Position=UDim2.fromScale(.5,.5)
trade.Visible=false
trade.Active=true
table.insert(dialogs,trade)
outline(trade,line,2)
Instance.new("UIScale",trade)
local picture=icon(trade,"Icon",18,11,36)
local head=label(trade,"Title",62,13,380,30,22,ivory)
closer(trade,568,9).Activated:Connect(function() trade.Visible=false end)
local remote=storage:WaitForChild("WMTrade")
local orders,prices=block(trade,"Orders",0,56,624,278,ink,18),block(trade,"Prices",0,56,624,278,ink,18)
local ways={}
for i,way in {"Deliver","Fetch"} do
 local card=block(orders,way,16+(i-1)*302,4,290,258,deep,12)
 icon(card,"Icon",10,8,44,if way=="Deliver" then "Delivery" else "Driver")
 local w={name=label(card,"Name",62,10,216,22,16,ivory),state=label(card,"State",62,33,216,18,13,mute),rows={}}
 for k,what in {"Wood1","Wood3","Set"} do
  local b=block(card,what,10,62+(k-1)*63,270,57,blue,11,"TextButton")
  icon(b,"Icon",7,8,41,({"WoodPallet","WoodPallets","Screws"})[k])
  w.rows[what]={b,label(b,"Name",56,7,204,22,15,ivory),label(b,"Info",56,30,204,19,14,amber)}
  b.Activated:Connect(function() if b.AutoButtonColor then remote:FireServer("Order"..way..what) end end)
 end
 ways[way]=w
end
local goods={}
for i=1,8 do
 local r=block(prices,"Price"..i,16+(i-1)%2*302,4+(i-1)//2*65,290,59,deep,11)
 local p={row=r,picture=icon(r,"Icon",7,8,43),name=label(r,"Name",56,7,118,21,14,ivory),info=label(r,"Info",56,31,118,18,13,mute),value=label(r,"Value",196,9,46,22,15,amber,center),share=label(r,"Share",196,31,46,18,12,mute,center)}
 for k,sign in {-1,1} do
  local b=block(r,if sign<0 then "Less" else "More",if sign<0 then 176 else 244,9,if sign<0 then 20 else 40,41,blue,9,"TextButton")
  b.Position=UDim2.fromOffset(if sign<0 then 152 else 246,9) b.Size=UDim2.fromOffset(40,41)
  local l=label(b,"Text",6,5,28,30,22,ivory,center) l.Text=if sign<0 then "–" else "+"
  b.Activated:Connect(function() if p.kind and p.level+sign>=1 and p.level+sign<=5 then remote:FireServer("Price"..p.kind..p.level+sign) end end)
  p[k]=b
 end
 p.name.Size=UDim2.fromOffset(94,21) p.info.Size=UDim2.fromOffset(94,18)
 goods[i]=p
end
-- Third page: minimum stock for the reorders of the office.
local auto=block(trade,"Auto",0,56,624,278,ink,18)
local pageTabs={}
for i,id in {"Orders","Auto"} do
 local b=block(trade,"Tab"..id,450+(i-1)*56,9,50,42,deep,11,"TextButton")
 icon(b,"Icon",8,4,34,if id=="Orders" then "Delivery" else "AutoOrder")
 pageTabs[id]={b,outline(b,line,2)}
end
local stocks={}
for i,id in {"Wood","Set"} do
 local r=block(auto,id,16,8+(i-1)*128,592,118,deep,13)
 icon(r,"Icon",16,27,64,if id=="Wood" then "WoodPallets" else "Screws")
 local a={name=label(r,"Name",98,18,280,26,19,ivory),least=label(r,"Least",98,48,280,20,14,mute),state=label(r,"State",98,76,280,22,15,green),
  value=label(r,"Value",448,31,76,34,24,amber,center),unit=label(r,"Unit",448,66,76,18,12,mute,center),level=0,most=0}
 for k,sign in {-1,1} do
  local b=block(r,if sign<0 then "Less" else "More",if sign<0 then 392 else 528,33,52,52,blue,11,"TextButton")
  label(b,"Text",10,8,32,36,28,ivory,center).Text=if sign<0 then "–" else "+"
  b.Activated:Connect(function() local n=a.level+sign if n>=0 and n<=a.most then remote:FireServer("Auto"..id..n) end end)
  a[k]=b
 end
 stocks[id]=a
end
local why={Off="autoOff",Enough="autoEnough",OnTheWay="tripway",Cash="autoCash",Now="autoNow",StoreFull="storeFull",ShelfFull="shelfIsFull",Stocked="autoEnough",Reserve="reserve",Locked="needLift2",NoShelf="needHallShelf"}
local levels={100,115,130,150,175}
local reasons={Cash="cash",Reserve="reserve",StoreFull="storeFull",ShelfFull="shelfIsFull",Stocked="stocked",OnTheWay="tripway",Locked="needLift2",NoShelf="needHallShelf"}
local page="Orders"
local function draw()
 if not trade.Visible then return end
 local plans=attr("Auto")
 if page=="Auto" and not plans then page="Orders" end
 orders.Visible=page=="Orders" prices.Visible=page=="Prices" auto.Visible=page=="Auto"
 head.Text=t(if page=="Orders" then "orders" elseif page=="Auto" then "AutoOrder" else "ownMarket")
 Icons.apply(picture,if page=="Prices" then "Store4" else "OrderDesk")
 for id,tab in pageTabs do
  tab[1].Visible=plans~=nil and page~="Prices"
  tab[1].BackgroundColor3=if id==page then line else deep
  tab[2].Color=if id==page then amber else line
 end
 if page=="Auto" then
  for id,level,most,state in string.gmatch(plans,"(%a+):(%d):(%d):(%a+)") do
   local a=stocks[id]
   a.level,a.most=tonumber(level),tonumber(most)
   a.name.Text=t("auto"..id) a.least.Text=t("autoLeast")
   a.value.Text=if a.level==0 then "–" elseif id=="Wood" then level else a.level*25 .." %"
   a.unit.Text=if id=="Wood" and a.level>0 then t("pallets") else ""
   a.state.Text=t(why[state] or state)
   a.state.TextColor3=if state=="Off" then mute elseif state=="Enough" or state=="OnTheWay" or state=="Now" or state=="Stocked" then green else amber
   a[1].BackgroundColor3=if a.level>0 then blue else ink
   a[2].BackgroundColor3=if a.level<a.most then blue else ink
  end
  return
 end
 if page=="Orders" then
  for way,w in ways do w.name.Text=t(way) w.state.Text=t("DriverTruck") for _,row in w.rows do row[1].Visible=false end end
  for way,what,price,reason,state in string.gmatch(attr("Orders") or "","(%a+):(%w+):(%d+):(%a*):(%a*)") do
   local w=ways[way]
   local b,name,info=table.unpack(w.rows[what])
   w.state.Text=if state~="" then t("trip"..state) else t(if way=="Deliver" then "withFee" else "noFee")
   w.state.TextColor3=if state~="" then green else mute
   b.Visible=true
   b.AutoButtonColor=reason==""
   b.BackgroundColor3=if reason=="" then blue else ink
   name.Text=t(what)
   info.Text="$ "..price..(if reason~="" and reason~="OnTheWay" then " · "..t(reasons[reason] or reason) else "")
   info.TextColor3=if reason=="" then amber else mute
  end
 else
  local i=0
  for kind,level,price,stock in string.gmatch(attr("Prices") or "","(%a+):(%d):(%d+):(%d+)") do
   i+=1
   local p=goods[i]
   p.kind,p.level=kind,tonumber(level)
   Icons.apply(p.picture,if kind=="Stool" then "StoolPaint" else kind.."Paint")
   p.name.Text=t(kind:lower())
   p.info.Text=t("inShelf")..": "..stock
   p.info.TextColor3=if stock=="0" then red else mute
   p.value.Text="$ "..price
   p.share.Text=levels[p.level].." %"
   p[1].BackgroundColor3=if p.level>1 then blue else ink
   p[2].BackgroundColor3=if p.level<5 then blue else ink
  end
  for k,p in goods do p.row.Visible=k<=i end
 end
end
for id,tab in pageTabs do tab[1].Activated:Connect(function() page=id draw() end) end
for _,id in {"Orders","Prices"} do
 action:GetAttributeChangedSignal(id):Connect(function()
  if modal() then return end
  page=id trade.Visible=true draw()
  -- The server only listens beside the desk, so the window closes when the player walks away.
  while trade.Visible do
   local plot=map:FindFirstChild(attr("Plot") or "")
   local spot=plot and plot:FindFirstChild("Business") and plot.Business:FindFirstChild(if page=="Prices" then "Prices" else "Orders")
   local pr=spot and spot:FindFirstChildOfClass("ProximityPrompt")
   local root=player.Character and player.Character:FindFirstChild("HumanoidRootPart")
   if not pr or not root or (root.Position-spot.Position).Magnitude>pr.MaxActivationDistance+1 then trade.Visible=false end
   task.wait(.25)
  end
 end)
end
for _,id in {"Orders","Prices","Auto","Language"} do player:GetAttributeChangedSignal("WM"..id):Connect(draw) end
end
-- Targets on the left, rankings on the right.
local aims=block(gui,"GoalsDialog",0,0,624,334,ink,18)
do
aims.AnchorPoint=Vector2.one*.5
aims.Position=UDim2.fromScale(.5,.5)
aims.Visible=false
aims.Active=true
table.insert(dialogs,aims)
outline(aims,line,2)
Instance.new("UIScale",aims)
local remote=storage:WaitForChild("WMTrade")
local ranks=storage:WaitForChild("WMRanks")
icon(aims,"Icon",18,11,36,"Trophy")
local head=label(aims,"Title",62,13,250,30,22,ivory)
closer(aims,568,9).Activated:Connect(function() aims.Visible=false end)
local pictures={"Carton","SofaPaint","Coin"}
local keys={"sold","produced","revenue"}
local spans,later={},label(aims,"Later",40,130,242,90,16,mute,center)
later.TextWrapped=true
for k,span in {"Day","Week"} do
 local y=56+(k-1)*136
 local o={head=label(aims,span,20,y,286,18,14,mute),rows={}}
 for i=1,3 do
  local r=block(aims,span..i,16,y+20+(i-1)*37,290,34,deep,9,"TextButton")
  icon(r,"Icon",5,3,28,pictures[i])
  local bar=block(r,"Bar",40,24,166,5,line,3)
  local a={row=r,name=label(r,"Name",40,3,112,18,13,ivory),count=label(r,"Count",153,4,53,16,12,mute,right),fill=block(bar,"Fill",0,0,0,5,green,3)}
  a.claim=block(r,"Claim",214,2,72,30,blue,8,"TextButton")
  a.gems=label(a.claim,"Gems",8,5,26,20,15,ivory,right)
  a.gem=icon(a.claim,"Gem",38,5,20,"Gem")
  a.check=icon(a.claim,"Check",26,5,20,"Check")
  a.check.ImageColor3=green
  -- The whole row collects, the button alone is small for a thumb.
  local function collect() if a.claim.AutoButtonColor then remote:FireServer("Claim"..span..i) end end
  a.claim.Activated:Connect(collect)
  r.AutoButtonColor=false
  r.Activated:Connect(collect)
  o.rows[i]=a
 end
 spans[span]=o
end
-- Masterpieces share the left side with the targets.
local page
local star=block(aims,"TabMasters",336,9,50,42,deep,11,"TextButton")
local starEdge=outline(star,line,2)
icon(star,"Icon",8,4,34,"Trophy")
local help=label(aims,"Help",20,54,286,36,13,mute)
help.TextWrapped=true
local pieces={}
for i,id in {"Stool","Chair","Table","Closet","Sofa","Vitrine","Bed","Dresser"} do
 local r=block(aims,"Piece"..id,16+(i-1)%2*147,94+(i-1)//2*57,143,52,deep,10)
 pieces[id]={row=r,edge=outline(r,line,2),picture=icon(r,"Icon",6,6,40,({Stool="StoolPaint",Chair="ChairPaint"})[id] or id.."Paint"),
  name=label(r,"Name",50,7,90,18,12,ivory),count=label(r,"Count",50,27,60,17,13,amber),gem=icon(r,"Gem",112,26,20,"Gem")}
end
local kinds={"Wealth","Revenue","Produced"}
local kind=1
local kindTabs={}
for i,id in kinds do
 local b=block(aims,"Tab"..id,392+(i-1)*56,9,50,42,deep,11,"TextButton")
 icon(b,"Icon",8,4,34,({"Coin","Dealer","SofaPaint"})[i])
 kindTabs[i]={b,outline(b,line,2)}
end
local rankHead=label(aims,"RankTitle",322,56,286,18,14,mute)
local none=label(aims,"Empty",322,150,286,24,16,mute,center)
local list={}
for n=1,11 do
 local r=block(aims,"Rank"..n,318,if n==11 then 304 else 77+(n-1)*22,290,if n==11 then 24 else 20,deep,5)
 list[n]={r,label(r,"Place",6,2,24,16,13,mute),label(r,"Name",34,2,150,16,13,ivory),label(r,"Value",186,2,98,16,13,amber,right)}
end
local function short(n)
 if n>=1e9 then return ("%.2f B"):format(n/1e9) elseif n>=1e7 then return ("%.1f M"):format(n/1e6) end
 return tostring(n)
end
local function draw()
 local ready=false
 for span,i,have,want,done,gems in string.gmatch(attr("Targets") or "","(%a+):(%d):(%d+):(%d+):(%d):(%d+)") do
  if done=="0" and have==want then ready=true end
  if not aims.Visible then continue end
  local a=spans[span].rows[tonumber(i)]
  a.name.Text=t("target"..keys[tonumber(i)])
  a.count.Text=if #want>4 then short(tonumber(have)//1000).."/"..tonumber(want)//1000 .."K" else have.."/"..want
  a.fill.Size=UDim2.fromScale(tonumber(have)/tonumber(want),1)
  a.gems.Text=gems
  local able=done=="0" and have==want
  a.gems.Visible=done=="0" a.gem.Visible=done=="0" a.check.Visible=done=="1"
  a.claim.BackgroundColor3=if able then blue else ink
  a.claim.AutoButtonColor=able
  a.gems.TextColor3=if able then ivory else mute
 end
 cupEdge.Color=if ready then amber else line
 if not aims.Visible then return end
 local masters=page=="Masters"
 local open=attr("Targets")~=nil and not masters
 head.Text=t(if masters then "masterpieces" else "targets")
 later.Visible=not open and not masters later.Text=t("targetsLater")
 star.BackgroundColor3=if masters then line else deep starEdge.Color=if masters then amber else line
 help.Visible=masters help.Text=t("masterHelp")
 for id,n in string.gmatch(attr("Masters") or "","(%a+):(%d+)") do
  local o=pieces[id]
  o.name.Text=t(id:lower()) o.count.Text="× "..n
  o.edge.Color=if n=="0" then line else amber
  o.picture.ImageTransparency=if n=="0" then .6 else 0
  o.gem.Visible=n=="0"
 end
 for _,o in pieces do o.row.Visible=masters end
 for span,o in spans do
  o.head.Visible=open o.head.Text=t("target"..span)
  for _,a in o.rows do a.row.Visible=open end
 end
 for i,tab in kindTabs do
  tab[1].BackgroundColor3=if i==kind then line else deep
  tab[2].Color=if i==kind then amber else line
 end
 rankHead.Text=t("rank"..kinds[kind])
 local entries=string.split(ranks:GetAttribute(kinds[kind]) or "",",")
 local sign=if kind==3 then "" else "$ "
 local place
 for n=1,10 do
  local id,name,value=(entries[n] or ""):match("^(%d+):([%w_]+):(%d+)$")
  local r=list[n]
  r[1].Visible=id~=nil
  if not id then continue end
  local own=tonumber(id)==player.UserId
  if own then place=n end
  r[2].Text=tostring(n) r[3].Text=name r[4].Text=sign..short(tonumber(value))
  r[3].TextColor3=if own then amber else ivory
 end
 none.Visible=entries[1]=="" none.Text=t("rankEmpty")
 local mine=string.split(attr("Scores") or "0|0|0","|")[kind]
 list[11][1].BackgroundColor3=line
 list[11][2].Text=if place then tostring(place) else "–"
 list[11][3].Text=t("rankYou") list[11][4].Text=sign..short(tonumber(mine) or 0)
end
star.Activated:Connect(function() page=if page=="Masters" then "Targets" else "Masters" draw() end)
for i,tab in kindTabs do tab[1].Activated:Connect(function() kind=i draw() end) end
cup.Activated:Connect(function()
 if modal() then return end
 page=page or if attr("Targets") then "Targets" else "Masters"
 aims.Visible=true
 draw()
end)
for _,id in {"Targets","Masters","Scores","Language"} do player:GetAttributeChangedSignal("WM"..id):Connect(draw) end
ranks.AttributeChanged:Connect(draw)
draw()
end
local selected=lang
local choices={}
local function fitDialogs()
 local size=gui.AbsoluteSize
 shopScale.Scale=math.min(1,(size.X-16)/624,(size.Y-8)/322)
 fit.Scale=math.min(1,(size.X-18)/330,(size.Y-10)/312)
 askScale.Scale=math.min(1,(size.X-18)/360)
 firmScale.Scale=math.min(1,(size.X-18)/392,(size.Y-10)/330)
 redoScale.Scale=math.min(1,(size.X-16)/624,(size.Y-8)/334)
 desk.UIScale.Scale=redoScale.Scale
 trade.UIScale.Scale=redoScale.Scale
 aims.UIScale.Scale=redoScale.Scale
end
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fitDialogs)
fitDialogs()
local function preview(id)
 selected=id
 heading.Text=L.text(id,"language")
 applyText.Text=L.text(id,"confirm")
 for other,b in choices do b.BackgroundColor3=if other==id then blue else deep end
end
for i,id in L.codes do
 local b=block(picker,id,16+((i-1)%2)*152,56+math.floor((i-1)/2)*48,146,42,deep,10,"TextButton")
 label(b,"Text",8,8,130,26,15,ivory,center).Text=L.names[id]
 choices[id]=b
 b.Activated:Connect(function() preview(id) end)
end
local function refreshLanguage()
 lang=attr("Language") or L.detect(player.LocaleId)
 code.Text=lang:upper()
 moves.Stow.Text=t("stow")
 moves.Take.Text=t("take")
 shop.Visible=false
 update()
 drawRestart()
 preview(lang)
end
local function firstJoin()
 picker.Visible=attr("LanguageConfirmed")==false
 dismiss.Visible=not picker.Visible
end
settings.Activated:Connect(function()
 -- The first choice has to be confirmed, and no window opens behind another one.
 if attr("LanguageConfirmed")==false then picker.Visible=true return end
 if modal() and not picker.Visible then return end
 preview(lang)
 picker.Visible=not picker.Visible
end)
dismiss.Activated:Connect(function() picker.Visible=false end)
apply.Activated:Connect(function()
 storage:WaitForChild("WMLanguage"):FireServer(selected)
 picker.Visible=false
end)
player:GetAttributeChangedSignal("WMLanguage"):Connect(refreshLanguage)
player:GetAttributeChangedSignal("WMLanguageConfirmed"):Connect(firstJoin)
-- Gamepad: a window that opens selects its main button, B closes it.
do
 local service=game:GetService("GuiService")
 for _,d in dialogs do
  d:GetPropertyChangedSignal("Visible"):Connect(function()
   local now=service.SelectedObject
   if not d.Visible then
    if now and now:IsDescendantOf(d) then service.SelectedObject=nil end
    return
   end
   if input.PreferredInput~=Enum.PreferredInput.Gamepad then return end
   task.wait()
   local first=d:FindFirstChild("Confirm",true)
   if not first then
    for _,o in d:GetDescendants() do
     if o:IsA("GuiButton") and o.Name~="Close" and o.Interactable and o.AbsoluteSize.X>0 then
      local shown,p=true,o
      while p~=d do shown=shown and p.Visible p=p.Parent end
      if shown then first=o break end
     end
    end
   end
   if d.Visible then service.SelectedObject=first or d:FindFirstChild("Close",true) end
  end)
 end
 input.InputBegan:Connect(function(o)
  if o.KeyCode~=Enum.KeyCode.ButtonB then return end
  for _,d in dialogs do
   if d.Visible and not (d==picker and attr("LanguageConfirmed")==false) then d.Visible=false end
  end
 end)
end
refreshLanguage()
firstJoin()

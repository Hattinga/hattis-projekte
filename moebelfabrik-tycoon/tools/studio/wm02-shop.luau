-- Hardware store: full view of the HUD, ModuleScript StarterPlayerScripts.WM02Hud.Shop. The server says what an order costs and
-- how often it fits, this module only draws it. The root is a dialog of the HUD: whoever sets Visible to false closes it,
-- and camera, figure and the other panels come back by that alone.
local Shop={}
local players=game:GetService("Players")
local run=game:GetService("RunService")
local tweens=game:GetService("TweenService")
local service=game:GetService("GuiService")
local TextService=game:GetService("TextService")
local Icons=require(game.ReplicatedFirst:WaitForChild("WMIcons"))
local hex=Color3.fromHex
-- The look of a furniture catalogue: white paper, big pictures, one red button.
local white,dark,soft,sand,line=hex("FFFFFF"),hex("26221E"),hex("F3EDE4"),hex("F4D9B8"),hex("E3DACD")
local mute,red,off,faint,wine=hex("6F665C"),hex("E4472F"),hex("E9E4DC"),hex("8D8378"),hex("C23420")
local center,right=Enum.TextXAlignment.Center,Enum.TextXAlignment.Right
local STEP="WMShopCamera"
local RIDE=.7 -- seconds of the way to the counter
local REACH,AWAY=13,5 -- studs from the checkout, studs walked since opening
local TILES=14

function Shop.build(h)
 local gui,block,outline,label,icon,t,attr=h.gui,h.block,h.outline,h.label,h.icon,h.t,h.attr
 local player=players.LocalPlayer
 local root=block(gui,"Shop",0,0,0,0,dark,0)
 root.Size=UDim2.fromScale(1,1)
 root.BackgroundTransparency=1
 root.Visible=false
 -- The figure must not walk or turn from a tap between the boards. Active also tells Ida that a window is open.
 root.Active=true
 local ticket,parked,goods
 local tiles={} -- what lies in the shelf: item and size
 local chosen,place,count=1,"Hand",1
 local ready=0
 local ui
 local draw
 -- Counter in the world, only on this device: the chosen goods, a small till with the total and the words of the seller.
 local scene
 local M=.28
 local function say(key)
  if not scene or not ui then return end
  scene.words=(scene.words or 0)+1
  local now=scene.words
  ui.said.Text=t(key)
  ui.words.Visible=scene.head~=nil
  task.delay(3.5,function() if scene and scene.words==now then ui.words.Visible=false end end)
 end
 local function put(tile,n)
  if not scene then return false end
  local store=game.ReplicatedStorage:FindFirstChild("WMWares")
  local name=tile.item.icon
  if name=="Wood" then name..=tile.size end
  local source=store and store:FindFirstChild(name)
  if not source then return false end
  n=if tile.item.single then 1 else math.min(n,3)
  local id=name..n.."/"..tile.size
  if scene.id==id then return true end
  scene.id=id
  scene.goods:ClearAllChildren()
  local _,box=source:GetBoundingBox()
  -- Three of them lie as two below and one on top. A large package of supplies is a little bigger.
  local size=(if n==1 then .62 else .5)*(if tile.size==2 and not tile.item.single then 1.12 else 1)/M/math.max(box.X,box.Y*1.2,box.Z)
  for i=1,n do
   local model=source:Clone()
   model:ScaleTo(size)
   local at,own=model:GetBoundingBox()
   local x=if n==1 or i==3 then 0 else (i-1.5)*own.X*1.06
   local shift=Vector3.new(x,(if i==3 then own.Y*1.02 else 0)+own.Y*.5,0)-at.Position
   for _,p in model:GetDescendants() do if p:IsA("BasePart") then p.CFrame=scene.at*CFrame.new(shift)*p.CFrame end end
   model.Parent=scene.goods
  end
  return true
 end
 local function clear()
  if not scene then return end
  scene.folder:Destroy()
  if ui then ui.words.Visible=false end
  scene=nil
 end
 local function set(till)
  clear()
  local folder=Instance.new("Folder")
  folder.Name="WMCounter"
  local list=Instance.new("Folder",folder)
  local top=till.CFrame*CFrame.new(0,-.22/M,-.6/M)
  local stand=Instance.new("Part")
  stand.Name="Till" stand.Anchored=true stand.CanCollide=false stand.CanQuery=false stand.CanTouch=false
  stand.Color=dark stand.Material=Enum.Material.SmoothPlastic
  stand.Size=Vector3.new(.42,.24,.05)/M
  stand.CFrame=top*CFrame.new(.78/M,.13/M,.2/M)*CFrame.Angles(math.rad(-18),math.rad(-14),0)
  local face=Instance.new("SurfaceGui",stand)
  face.Face=Enum.NormalId.Back face.SizingMode=Enum.SurfaceGuiSizingMode.FixedSize face.CanvasSize=Vector2.new(168,96)
  local price=label(face,"Total",8,14,152,68,54,hex("FFCF6B"),center)
  stand.Parent=folder
  folder.Parent=workspace
  local seller=till.Parent:FindFirstChild("Seller")
  local head=seller and seller:FindFirstChild("Head")
  scene={folder=folder,goods=list,at=top*CFrame.Angles(0,math.rad(24),0),price=price,head=head}
 end

 local function teaching() local n=attr("Guide") return n~=nil and n>=1 and n<=5 end
 -- Order of a tile at a place, how many of it can be bought now, and the text key of what is in the way.
 local function look(tile,at)
  local item=tile.item
  local order=item.orders[at][tostring(tile.size)]
  if not item.open or not order then return order,0 end
  local money,price=attr("Money") or 0,item.price[tile.size]
  local n=math.clamp((money-order.keep)//price,0,order.most)
  return order,n,if n>0 then nil elseif order.most==0 then order.why elseif money<price then "cash" else "reserve"
 end
 local function spot(tile) return if tile.item.single then "Rack" else place end
 local function pick(i)
  chosen=i count=1
  draw()
  local pop=ui.ware.UIScale
  pop.Scale=.8
  tweens:Create(pop,TweenInfo.new(.25,Enum.EasingStyle.Back,Enum.EasingDirection.Out),{Scale=1}):Play()
 end
 -- What the player came for: the goods of the current task, otherwise wood. The biggest package that fits.
 local function first()
  local want=attr("GoalIcon") or ""
  want=Icons.stage[want] or want
  local found=false
  for _,tile in tiles do found=found or tile.item.icon==want and tile.item.open end
  if not found then want="Wood" end
  -- In the tutorial the money is just enough for a small package of supplies.
  local small=teaching() and want~="Wood"
  for _,at in {if parked then "Rack" else "Hand","Hand"} do
   for _,size in {if small then 1 else 2,if small then 2 else 1} do
    for i,tile in tiles do
     if tile.item.icon==want and tile.size==size and select(2,look(tile,at))>0 then chosen,place=i,at return end
    end
   end
  end
  place=if parked then "Rack" else "Hand"
  for i,tile in tiles do if tile.item.icon==want then chosen=i return end end
  chosen=1
 end
 local function step(n)
  local tile=tiles[chosen]
  if not tile then return end
  local _,most=look(tile,spot(tile))
  count=math.clamp(count+n,1,math.max(1,most))
  draw()
 end
 local function buy()
  local tile=tiles[chosen]
  if not root.Visible or not tile or not ticket or os.clock()<ready then return end
  local order,most=look(tile,spot(tile))
  if most<1 then return end
  h.remote:FireServer(order.id,ticket,math.min(count,most))
  ticket=nil count=1
  say("shopThanks")
  -- In the tutorial the next task waits outside.
  if teaching() then root.Visible=false return end
  local now=os.clock()
  ready=now+.5
  draw()
  task.delay(.52,function() if root.Visible then draw() end end)
  -- Without an answer the checkout is out of reach.
  task.delay(4,function() if root.Visible and not ticket and ready==now+.5 then root.Visible=false end end)
 end

 -- Building blocks of this view: flat pills on white pages.
 local function key(parent,name,x,y,w,tall,color,radius)
  local b=block(parent,name,x,y,w,tall,color,radius or tall/2,"TextButton")
  b.AutoButtonColor=true
  return b
 end
 local function word(b,text,size,color)
  local l=label(b,"Text",3,4,b.Size.X.Offset-6,b.Size.Y.Offset-8,size,color,center)
  l.Text=text
  return l
 end
 -- A key that does nothing at the moment is pale and its word is grey.
 local function able(b,on,color,ink)
  b.Interactable=on
  b.BackgroundColor3=if on then color else off
  b:FindFirstChild("Text").TextColor3=if on then ink else faint
 end
 -- White page. The shelf has a red tag as heading, the others plain words.
 local function board(name,x,y,w,tall,big,tagged)
  local b=block(ui.stage,name,x,y,w,tall,white,16)
  if not tagged then return b,label(b,"Title",14,if big then 12 else 7,w-28,if big then 26 else 19,if big then 18 else 14,dark) end
  local tag=block(b,"Tag",10,if big then 12 else 8,w-20,if big then 32 else 23,red,if big then 9 else 7)
  return b,label(tag,"Title",10,3,w-40,(if big then 32 else 23)-6,if big then 19 else 14,white)
 end

 local function build()
  local size=gui.AbsoluteSize
  if size.X<50 or size.Y<50 then return end
  if ui then ui.stage:Destroy() end
  -- One drawing for phones at scale 1 (720 x 330), a roomier one that grows with the monitor.
  local k=math.min(size.X/1120,size.Y/600)
  local s=if k>=1 then math.min(k,3) else math.min(1,size.X/690,size.Y/310)
  local w,tall=size.X/s,size.Y/s
  local big=tall>=460 and w>=1000
  ui={}
  local stage=block(root,"Stage",0,0,w,tall,dark,0)
  stage.BackgroundTransparency=1
  Instance.new("UIScale",stage).Scale=s
  ui.stage=stage
  local pad,leftW,rightW,exitH=if big then 16 else 4,if not big then 236 elseif w<1100 then 290 else 320,if not big then 152 elseif w<1100 then 200 else 240,if big then 50 else 42

  -- Shelf
  local top=pad+exitH+(if big then 12 else 5)
  local shelf,title=board("Shelf",pad,top,leftW,tall-top-pad,big,true)
  ui.title=title
  local above=if big then 54 else 36
  local list=Instance.new("ScrollingFrame")
  list.Name="Goods"
  list.Position=UDim2.fromOffset(9,above)
  list.Size=UDim2.fromOffset(leftW-14,tall-top-pad-above-8)
  list.BackgroundTransparency=1 list.BorderSizePixel=0
  list.ScrollBarThickness=5 list.ScrollBarImageColor3=faint
  list.ScrollingDirection=Enum.ScrollingDirection.Y
  list.CanvasSize=UDim2.new()
  list.Parent=shelf
  ui.list=list
  local gap=if big then 8 else 5
  local tileW,tileH=math.floor((leftW-14-10-2*gap)/3),if big then 118 else 88
  local plate=if big then 40 else 28
  local pic=tileH-plate-9
  ui.row=tileH+gap
  ui.tiles={}
  for i=1,TILES do
   local b=block(list,"Tile",2+(i-1)%3*(tileW+gap),3+(i-1)//3*(tileH+gap),tileW,tileH,soft,if big then 12 else 9,"TextButton")
   local tag=block(b,"Plate",3,pic+6,tileW-6,plate,soft,0)
   tag.BackgroundTransparency=1
   local half=if big then 24 else plate-2
   -- A small tile keeps the plate for the name and shows the price at the foot of the picture.
   local price=if big then label(tag,"Price",2,half,tileW-10,plate-half-1,15,wine,center) else nil
   local picture=icon(b,"Icon",(tileW-pic)/2,3,pic)
   if not price then
    price=label(b,"Price",tileW-3-42,pic-10,42,14,11,wine,center)
    price.BackgroundTransparency=0 price.BackgroundColor3=white
    Instance.new("UICorner",price).CornerRadius=UDim.new(0,7)
   end
   local badge=label(b,"Badge",3,3,if big then 52 else 40,if big then 17 else 14,if big then 12 else 10,white,center)
   badge.BackgroundTransparency=0 badge.BackgroundColor3=dark
   Instance.new("UICorner",badge).CornerRadius=UDim.new(0,4)
   ui.tiles[i]={button=b,edge=outline(b,line,1),picture=picture,badge=badge,
    name=label(tag,"Name",1,1,tileW-8,half,if big then 14 else 12,dark,center),price=price,
    lock=icon(b,"Lock",(tileW-26)/2,3+(pic-26)/2,26,"Lock")}
   ui.tiles[i].lock.ImageColor3=dark
   b.Activated:Connect(function() if tiles[i] then pick(i) end end)
  end

  -- Way out. The HUD never selects a button of this name first.
  local exitW=if big then 190 else 140
  local exit=key(stage,"Close",pad,pad,exitW,exitH-2,white)
  local arrow=icon(exit,"Arrow",13,(exitH-2-20)/2,20,"Arrow")
  arrow.Rotation=-90 arrow.ImageColor3=dark
  ui.leave=label(exit,"Text",38,6,exitW-52,exitH-14,if big then 20 else 17,dark,center)
  exit.Activated:Connect(function() root.Visible=false end)

  -- Money, target and load
  local x=w-pad-rightW
  local purse=block(stage,"Purse",x,pad,rightW,exitH-2,dark,(exitH-2)/2)
  icon(purse,"Coin",7,(exitH-2-28)/2,28,"Coin")
  ui.money=label(purse,"Money",40,5,rightW-56,exitH-12,if big then 21 else 17,white,right)
  local optionH=if big then 54 else 42
  local targetH=2*optionH+(if big then 62 else 42)
  local target,head=board("Target",x,top,rightW,targetH,big)
  ui.head=head
  ui.targets={}
  for i,id in {"Hand","Rack"} do
   local b=key(target,id,10,(if big then 44 else 29)+(i-1)*(optionH+(if big then 6 else 4)),rightW-20,optionH,soft,if big then 12 else 9)
   local side=optionH-10
   ui.targets[id]={button=b,edge=outline(b,dark,3),picture=icon(b,"Icon",5,5,side,"Hand"),text=label(b,"Text",side+11,4,rightW-20-side-40,optionH-8,if big then 17 else 14,dark),check=icon(b,"Check",rightW-20-26,(optionH-18)/2,18,"Check")}
   ui.targets[id].check.ImageColor3=dark
   ui.targets[id].text.TextWrapped=true
   b.Activated:Connect(function() place=id count=1 draw() end)
  end
  local loadY=top+targetH+6
  local loadH=if big then 170 else math.max(80,tall-pad-loadY)
  local load=block(stage,"Load",x,if big then tall-pad-loadH else loadY,rightW,loadH,white,16)
  ui.loads={}
  for i,id in {"Hand","Rack"} do
   local each=(loadH-10)/2
   local y=4+(i-1)*each
   local name=label(load,id.."Name",12,y+1,rightW-24-52,each*.46,if big then 17 else 13,dark)
   local text=label(load,id.."Count",rightW-12-52,y+1,52,each*.46,if big then 17 else 13,dark,right)
   local bar=block(load,id,12,y+each*.54,rightW-24,if big then 18 else 9,off,if big then 9 else 5)
   local fill=block(bar,"Fill",0,0,0,0,red,if big then 9 else 5)
   ui.loads[id]={name=name,fill=fill,text=text}
  end

  -- Card of the chosen goods
  local from,to=pad+leftW+(if big then 20 else 6),x-(if big then 20 else 6)
  local cardW,cardH=math.min(to-from,560),if big then 212 else 152
  local cardX,cardY=(from+to-cardW)/2,tall-pad-cardH
  local card=block(stage,"Card",cardX,cardY,cardW,cardH,white,18)
  local inX=if big then 18 else 11
  local sideW=if big then 208 else 146
  local sideX=cardW-sideW-inX
  local textW=sideX-2*inX
  block(card,"Rule",sideX-inX/2-1,12,2,cardH-24,line,1)
  ui.name=label(card,"Name",inX,if big then 12 else 6,textW,if big then 30 else 22,if big then 27 else 18,dark)
  ui.about=label(card,"About",inX,if big then 46 else 30,textW,if big then 60 else 58,if big then 16 else 12,mute)
  ui.about.TextWrapped=true ui.about.TextYAlignment=Enum.TextYAlignment.Top
  ui.facts={}
  local factW,factH=(textW-6)/2,if big then 56 else 46
  for i=1,2 do
   local f=block(card,"Fact",inX+(i-1)*(factW+6),cardH-factH-(if big then 16 else 9),factW,factH,soft,if big then 12 else 9)
   ui.facts[i]={label(f,"Label",6,if big then 5 else 4,factW-12,if big then 18 else 15,if big then 13 else 11,mute),label(f,"Value",6,if big then 25 else 19,factW-12,if big then 25 else 22,if big then 20 else 16,dark)}
   if i==1 then ui.stool=icon(f,"Stool",factW-(if big then 36 else 32),factH-(if big then 33 else 28),if big then 30 else 26,"Stool") end
  end
  local bh,bw,g=if big then 48 else 41,if big then 54 else 44,if big then 8 else 4
  local y=if big then 14 else 7
  ui.minus=key(card,"Minus",sideX,y,bw,bh,sand) word(ui.minus,"–",24,dark)
  ui.plus=key(card,"Plus",sideX+sideW-bw,y,bw,bh,sand) word(ui.plus,"+",24,dark)
  ui.count=label(card,"Count",sideX+bw+g,y+2,sideW-2*bw-2*g,bh-4,if big then 30 else 24,dark,center)
  ui.minus.Activated:Connect(function() step(-1) end)
  ui.plus.Activated:Connect(function() step(1) end)
  y+=bh+g
  ui.quick={}
  for i,n in {3,5,10,math.huge} do
   local wide=(sideW-3*g)/4
   local b=key(card,"Quick"..i,sideX+(i-1)*(wide+g),y,wide,bh,soft,if big then 12 else 9)
   ui.quick[i]=b
   ui.max=word(b,"+"..n,if big then 17 else 14,dark)
   b.Activated:Connect(function() step(n) end)
  end
  y+=bh+g
  ui.buy=key(card,"Buy",sideX,y,sideW,cardH-y-(if big then 14 else 8),red)
  ui.total=word(ui.buy,"",if big then 27 else 21,white)
  ui.buy.Activated:Connect(buy)
  -- The goods stand in the middle, in front of the counter.
  local free=cardY-pad-exitH-(if big then 24 else 6)
  local ware=math.clamp(free,40,if big then 270 else 124)
  ui.ware=icon(stage,"Ware",cardX+cardW/2,cardY-(if big then 14 else 2)-ware/2,ware)
  ui.ware.AnchorPoint=Vector2.one*.5
  Instance.new("UIScale",ui.ware)
  -- Words of the seller, the camera step puts them over the head.
  ui.words=block(stage,"Words",0,0,if big then 270 else 206,if big then 42 else 30,white,if big then 21 else 15)
  ui.words.AnchorPoint=Vector2.new(.5,1) ui.words.Visible=false
  ui.said=label(ui.words,"Text",10,4,(if big then 270 else 206)-20,(if big then 42 else 30)-8,if big then 19 else 14,dark,center)
  ui.scale=s
 end

 function draw()
  if not ui or not goods then return end
  local tile=tiles[chosen]
  if not tile then return end
  local at=spot(tile)
  local order,most,why=look(tile,at)
  count=math.clamp(count,1,math.max(1,most))
  local vehicle=attr("Vehicle") or "Quad"
  local ride=if vehicle=="Quad" then "Quad" else t(vehicle)
  ui.title.Text=t("market") ui.leave.Text=t("shopLeave") ui.head.Text=t("shopTarget")
  ui.money.Text="$ "..(attr("Money") or 0)
  for i,o in ui.tiles do
   local own=tiles[i]
   o.button.Visible=own~=nil
   if not own then continue end
   local item=own.item
   local on=i==chosen
   -- The HUD gives a gamepad the button of this name when a window opens.
   o.button.Name=if on then "Confirm" else "Tile"
   o.button.BackgroundColor3=if on then white else soft
   o.edge.Color=if on then dark else line
   o.edge.Thickness=if on then 3 else 1
   Icons.apply(o.picture,item.icon)
   local _,n=look(own,spot(own))
   -- Out of reach: pale picture and grey price. Locked: a lock on top.
   o.price.TextColor3=if n<1 then faint else wine
   o.picture.ImageTransparency=if not item.open then .65 elseif n<1 then .35 else 0
   o.lock.Visible=not item.open
   o.badge.Visible=own.size==2 and not item.single
   o.badge.Text=t("large")
   o.name.Text=t(item.icon)
   -- Same size for all names, smaller only if a word or the second line does not fit.
   local text,box,size=o.name.Text,o.name.Size,13
   while size>7 do
    local fits=TextService:GetTextSize(text,size,Enum.Font.GothamBold,Vector2.new(box.X.Offset,1000)).Y<=box.Y.Offset
    for word in text:gmatch("%S+") do fits=fits and TextService:GetTextSize(word,size,Enum.Font.GothamBold,Vector2.new(1000,1000)).X<=box.X.Offset end
    if fits then break end
    size-=1
   end
   o.name.TextScaled=false o.name.TextWrapped=true o.name.TextSize=size
   o.price.Text="$ "..item.price[own.size]
  end
  ui.list.CanvasSize=UDim2.fromOffset(0,math.ceil(#tiles/3)*ui.row+2)
  for id,o in ui.targets do
   local able=if id=="Rack" then parked==true else not tile.item.single
   local on=id==at and able
   Icons.apply(o.picture,if id=="Rack" then vehicle else "Hand")
   -- The hand is a white sign, the vehicles are coloured pictures.
   o.picture.ImageColor3=if id=="Hand" then dark else white
   o.picture.ImageTransparency=if able then 0 else .55
   o.text.Text=if id=="Hand" then t("hands") elseif parked then ride else t("missing")
   o.text.TextColor3=if able then dark else mute
   o.check.Visible=on
   o.button.Interactable=able
   o.button.BackgroundColor3=if on then white else soft
   o.edge.Enabled=on
  end
  for id,o in ui.loads do
   local have,limit=attr(id) or 0,if id=="Hand" then 2 else attr("RackMax") or 2
   o.name.Text=if id=="Hand" then t("hands") else ride
   o.text.Text=have.." / "..limit
   o.fill.Size=UDim2.fromScale(math.clamp(have/limit,0,1),1)
  end
  local item=tile.item
  ui.name.Text=t(item.icon)..(if tile.size==2 and not item.single then " · "..t("large") else "")
  ui.about.Text=if not item.open then t("shopNeeds").." "..h.stationName(item.station) elseif why then t(why) else t("shop"..(if item.single then "WoodPallet" else item.icon))
  ui.about.TextColor3=if why or not item.open then wine else mute
  local loose=item.single~=nil or item.icon=="Pallet"
  ui.facts[1][1].Text=t(if loose then "shopHolds" else "shopFor")
  ui.facts[1][2].Text=if item.single then item.packs.." × "..t("Wood") elseif loose then "× "..item.uses[tile.size]*count else tostring(item.uses[tile.size]*count)
  ui.stool.Visible=not loose
  ui.facts[2][1].Text=t("shopSpace")
  ui.facts[2][2].Text=tostring(if item.single then item.packs*2 else tile.size)
  Icons.apply(ui.ware,item.icon)
  -- The picture only stands in when there is no model.
  ui.ware.Visible=not put(tile,count)
  if scene then scene.price.Text="$ "..item.price[tile.size]*count end
  ui.ware.ImageTransparency=if item.open then 0 else .5
  ui.count.Text=tostring(count)
  ui.max.Text=t("shopMax")
  able(ui.minus,count>1,sand,dark) able(ui.plus,count<most,sand,dark)
  for _,b in ui.quick do able(b,count<most,soft,dark) end
  ui.total.Text="$ "..item.price[tile.size]*count
  able(ui.buy,order~=nil and most>0 and ticket~=nil and os.clock()>=ready,red,white)
 end

 -- Ride to the counter. Everything that is changed is remembered here and put back in one place.
 local held
 local function release()
  if not held then return end
  local old=held
  held=nil
  clear()
  run:UnbindFromRenderStep(STEP)
  for part,seen in old.parts do part.LocalTransparencyModifier=seen end
  service.TouchControlsEnabled=old.touch
  if old.camera.CameraType==Enum.CameraType.Scriptable then
   -- The own camera goes on from its last direction.
   old.camera.CFrame=old.from
   old.camera.CameraType=old.kind
  end
 end
 local function body()
  local c=player.Character
  local hum,base=c and c:FindFirstChildOfClass("Humanoid"),c and c:FindFirstChild("HumanoidRootPart")
  local market=h.map:FindFirstChild("Market")
  local till=market and market:FindFirstChild("Checkout")
  if hum and base and till and hum.Health>0 and not hum.SeatPart and (base.Position-till.Position).Magnitude<=REACH then return c,base,till end
 end
 local function grab()
  local camera=workspace.CurrentCamera
  local c,base,till=body()
  if held or not c or not camera then return end
  held={camera=camera,kind=if camera.CameraType==Enum.CameraType.Scriptable then Enum.CameraType.Custom else camera.CameraType,from=camera.CFrame,parts={},touch=service.TouchControlsEnabled}
  -- The shelf lies on the thumbstick. Without the controls a thumb that still holds it lets go, too.
  service.TouchControlsEnabled=false
  -- The figure stands between camera and counter.
  local function hide(model,seen)
   for _,o in model:GetDescendants() do
    if (o:IsA("BasePart") or o:IsA("Decal")) and held.parts[o]==nil then held.parts[o]=seen or o.LocalTransparencyModifier end
   end
  end
  hide(c)
  local start=base.Position
  set(till)
  -- In metres: the eye stays below the sign that hangs above the counter.
  local goal=CFrame.lookAt(till.CFrame*(Vector3.new(0,.72,1.35)/M),till.CFrame*(Vector3.new(0,-.5,-.9)/M))
  local way,look=0,0
  run:BindToRenderStep(STEP,Enum.RenderPriority.Camera.Value+1,function(dt)
   local now,at=body()
   if now~=c or (at.Position-start).Magnitude>AWAY then root.Visible=false return end
   way=math.min(1,way+dt/RIDE)
   camera.CameraType=Enum.CameraType.Scriptable
   camera.CFrame=held.from:Lerp(goal,way*way*(3-2*way))
   if ui and scene and scene.head and scene.head.Parent then
    local p=camera:WorldToScreenPoint(scene.head.Position+Vector3.yAxis*1.15)
    ui.words.Position=UDim2.fromOffset((p.X-root.AbsolutePosition.X)/ui.scale,math.max(ui.words.Size.Y.Offset+4,(p.Y-root.AbsolutePosition.Y)/ui.scale))
   end
   -- Goods in the hands lie in the folder of the plot. Some come with a purchase, so look again now and then.
   -- They always come back visible: OP01Motion may be hiding one that is still on its way.
   look-=dt
   if look<=0 then
    look=.1
    local plot=h.map:FindFirstChild(attr("Plot") or "")
    local own=plot and plot:FindFirstChild("Business")
    local load=own and own:FindFirstChild("Goods")
    for _,model in if load then load:GetChildren() else {} do
     if (model:GetAttribute("Slot") or ""):sub(1,4)=="Hand" then hide(model,0) end
    end
   end
   for part in held.parts do part.LocalTransparencyModifier=1 end
  end)
 end
 root:GetPropertyChangedSignal("Visible"):Connect(function()
  local open=root.Visible
  gui:SetAttribute("Full",open or nil)
  -- The sprint button lies in a layer of its own.
  local sprint=gui.Parent:FindFirstChild("WMSprint")
  if sprint then sprint.Enabled=not open end
  if open then grab() draw() say("shopHello") else release() end
 end)

 local queued=false
 gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
  if queued then return end
  queued=true
  task.delay(.1,function() queued=false build() draw() end)
 end)
 build()
 for _,id in {"Money","Hand","Rack","RackMax","Vehicle"} do
  player:GetAttributeChangedSignal("WM"..id):Connect(function() if root.Visible then draw() end end)
 end
 -- again: answer to an order of this view. It must not open a shop that has been left in the meantime.
 h.remote.OnClientEvent:Connect(function(id,there,list,again)
  if again and not root.Visible or h.modal() and not root.Visible or not body() then return end
  local last=tiles[chosen]
  ticket=id parked=there goods=list
  tiles={}
  for _,item in goods do
   for size=1,2 do if size==2 or not item.single then table.insert(tiles,{item=item,size=size}) end end
  end
  if not parked then place="Hand" end
  if again and last then
   chosen=1
   for i,tile in tiles do if tile.item.id==last.item.id and tile.size==last.size then chosen=i end end
  else first() count=1 end
  draw()
  if not again then ui.list.CanvasPosition=Vector2.new(0,math.max(0,(chosen-1)//3-1)*ui.row) end
  root.Visible=true
 end)
 return root
end
return table.freeze(Shop)

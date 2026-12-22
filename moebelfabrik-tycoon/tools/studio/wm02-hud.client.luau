-- WM-02: the server owns all prices, locations, actions and balances.
local RunService = game:GetService("RunService")
if game.PlaceId ~= 79033653140107 then return end
if workspace:GetAttribute("WM02Active") ~= true then return end

local player = game:GetService("Players").LocalPlayer
local storage = game:GetService("ReplicatedStorage")
local L=require(game.ReplicatedFirst:WaitForChild("WMText"))
local lang=player:GetAttribute("WMLanguage") or L.detect(player.LocaleId)
local function t(key) return L.text(lang,key) end
local function attr(key)
    return player:GetAttribute("WM"..key)
end
local ink, blue = Color3.fromHex("142B47"), Color3.fromHex("2056C7")
local ivory, amber = Color3.fromHex("FFFCF1"), Color3.fromHex("FFBF50")
local gui = Instance.new("ScreenGui")
gui.Name = "WM02HUD"
gui.AutoLocalize=false
gui.ResetOnSpawn = false
gui.DisplayOrder = 5
gui.Parent = player:WaitForChild("PlayerGui")

local function block(parent, name, x, y, w, h, color, radius, class)
    local obj = Instance.new(class or "Frame")
    obj.Name = name
    obj.Position = UDim2.fromOffset(x, y)
    obj.Size = UDim2.fromOffset(w, h)
    obj.BackgroundColor3 = color
    obj.BorderSizePixel = 0
    obj.Parent = parent
    local corner = Instance.new("UICorner")
    corner.CornerRadius = UDim.new(0, radius)
    corner.Parent = obj
    return obj
end

local function label(parent, name, x, y, w, h, fontSize, color)
    local obj = Instance.new("TextLabel")
    obj.Name = name
    obj.Position = UDim2.fromOffset(x,y)
    obj.Size = UDim2.fromOffset(w,h)
    obj.BackgroundTransparency = 1
    obj.TextColor3 = color
    obj.TextSize = fontSize
    obj.Font = Enum.Font.GothamBold
    obj.TextXAlignment = Enum.TextXAlignment.Left
    obj.Text = ""
    obj.TextScaled=true
    Instance.new("UITextSizeConstraint",obj).MaxTextSize=fontSize
    obj.Parent = parent
    return obj
end

local panel = block(gui, "Factory", 12, 10, 326, 90, ivory, 13)
local scale = Instance.new("UIScale")
scale.Parent = panel
local money = label(panel, "Balance", 13, 6, 108, 27, 21, ink)
local plot = label(panel, "Plot", 121, 8, 94, 23, 14, blue)
local cargo = label(panel, "Load", 13, 33, 135, 23, 14, ink)
local count = label(panel, "Built", 148, 33, 65, 23, 14, blue)
count.TextXAlignment = Enum.TextXAlignment.Right
local segments = {}

local recover = block(panel, "Recover", 222, 11, 94, 48, blue, 10, "TextButton")
recover.Font = Enum.Font.GothamBold
recover.TextColor3 = ivory
recover.TextScaled=true
local cap=Instance.new("UITextSizeConstraint",recover)
cap.MaxTextSize=14
recover.Text = t("recover")
local range = label(panel, "Distance", 222, 61, 94, 23, 14, blue)
range.TextXAlignment = Enum.TextXAlignment.Center
local goal = label(panel, "Goal", 13, 65, 206, 21, 14, ink)
local notice = block(panel, "Notice", 0, 96, 326, 46, ink, 10)
notice.Visible = false
local message = label(notice, "Text", 12, 3, 302, 40, 14, ivory)
message.TextWrapped = true
message.TextTruncate = Enum.TextTruncate.None
local pin = block(gui, "Waypoint", 0, 0, 18, 18, ink, 5)
pin.AnchorPoint = Vector2.new(.5,.5)
pin.Rotation = 45
pin.Visible = false
block(pin, "Core", 3, 3, 12, 12, amber, 3)

local function resize()
    local size = gui.AbsoluteSize
    scale.Scale = math.min(1, (size.X-18)/326, if size.Y < 380 then .85 else 1)
    panel.Position = UDim2.fromOffset(8, if size.Y < 380 then 4 else 10)
end
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(resize)
resize()

local function update()
    recover.Text=t("recover")
    local built = attr("Count") or 0
    local kind = attr("Cargo") or "Empty"
    local started = attr("Starter") == true
    panel.Visible = attr("Plot") ~= nil
    money.Text = "$ "..tostring(attr("Money") or 0)
    plot.Text = (t("plot").." ")..tostring(attr("Plot") or "")
    cargo.Text = (t("cargo").." · ")..(t(kind))
    local total = attr("Total") or 0
    count.Text = tostring(built).." / "..total
    if #segments ~= total then
        for _,segment in segments do segment:Destroy() end
        table.clear(segments)
        for i=1,total do
            local step=200/total
            segments[i]=block(panel,"Step"..i,14+(i-1)*step,58,step-2,4,blue,2)
        end
    end
    for i, segment in segments do
        segment.BackgroundColor3 = i <= built and blue or Color3.fromHex("D7DEDF")
    end
    recover.Visible = started
    local bay=attr("Bay")
    if bay and bay:sub(1,6)=="Market" and kind=="Empty" then
        goal.Text=(t("bay").." ")..bay:sub(-1)..(" · "..t("checkout"))
    elseif not started then goal.Text = t("getKit")
    elseif kind == "Ready" then goal.Text = t("loadBoards")
    elseif kind == "Wood" then goal.Text = t("toBench")
    elseif kind == "Busy" then goal.Text = t("sawing")
    elseif kind == "Cut" and attr("Sale")==0 and (attr("Hand") or 0)>0 then goal.Text=t("stow")
    elseif kind == "Cut" then goal.Text = t("toDealer")
    elseif (attr("Shelf") or 0) > 0 then goal.Text = t("fromShelf")
    else goal.Text = t("toMarket") end
end
for _, key in {"Plot","Money","Count","Total","Hand","Rack","Shelf","Sale","Bay","Cargo","Starter"} do
    player:GetAttributeChangedSignal("WM"..key):Connect(update)
end
update()

-- Screen-space controls also work when the avatar hides the world marker.
local map=workspace:WaitForChild("WerkstueckWM02")
local markers={}
local action=block(gui,"Action",0,0,254,64,ink,14,"TextButton")
action.AnchorPoint=Vector2.new(.5,1)
action.Position=UDim2.new(.5,0,1,-29)
action.Text=""
action.Visible=false
local key=label(action,"Key",10,10,44,44,19,ink)
key.BackgroundColor3=amber
key.BackgroundTransparency=0
key.TextXAlignment=Enum.TextXAlignment.Center
Instance.new("UICorner",key)
local title=label(action,"Title",65,8,183,24,16,ivory)
local verb=label(action,"Verb",65,32,183,21,14,amber)
local active
local touch=game:GetService("UserInputService").TouchEnabled
local function promptText(pr)
    local name=pr.Parent.Name
    local price=pr:GetAttribute("WMPrice")
    if price then return t(name:sub(1,-4)),if price==0 then t("claim") else t("build").." · $"..price end
    if name=="Work" then return t("bench"),t(if attr("Cargo")=="Ready" then "collect" else "saw") end
    if name=="Store" then return t("Shelf").." · "..(attr("Shelf") or 0).."/"..(attr("ShelfMax") or 0),t(attr("ShelfMain") or "ShelfEmpty") end
    if name=="Switch" then return t("Gate"),t(if pr.Parent.Parent:GetAttribute("Open") then "close" else "open") end
    if name=="Checkout" then return t("market"),t("buyWood") end
    if pr.Name=="DrivePrompt" then return "Quad",t("ride") end
    return pr.ObjectText,pr.ActionText
end
local function sign(pr)
    if not pr:IsA("ProximityPrompt") or markers[pr] then return end
    local owner=pr:GetAttribute("WMOwner")
    if not owner and not pr.Parent:GetAttribute("WMTrade") then return end
    if owner and owner~=player.UserId then
        pr.Enabled=false
        pr:GetPropertyChangedSignal("Enabled"):Connect(function() if pr.Enabled then pr.Enabled=false end end)
        return
    end
    pr.Style=Enum.ProximityPromptStyle.Custom
    local price=pr:GetAttribute("WMPrice")
    local tag=block(gui,"Marker",0,0,138,46,ink,10)
    tag.AnchorPoint=Vector2.new(.5,1)
    tag.Visible=false
    local heading=label(tag,"Title",2,3,134,20,14,ivory)
    heading.TextXAlignment=Enum.TextXAlignment.Center
    heading.Text=promptText(pr)
    local cost=label(tag,"Price",2,22,134,20,14,amber)
    cost.TextXAlignment=Enum.TextXAlignment.Center
    cost.Text=if price==0 then (t("free")) elseif price then "$ "..price else pr.ActionText
    markers[pr]={tag=tag,cost=cost,price=price}
end
map.DescendantAdded:Connect(function(o) if o:IsA("ProximityPrompt") then task.defer(function() if o.Parent then sign(o) end end) end end)
map.DescendantRemoving:Connect(function(o)
    if markers[o] then markers[o].tag:Destroy() markers[o]=nil end
end)
for _,obj in map:GetDescendants() do sign(obj) end
RunService.PreRender:Connect(function()
    local cam=workspace.CurrentCamera
    local root=player.Character and player.Character:FindFirstChild("HumanoidRootPart")
    active=nil
    local best=math.huge
    local shown={}
    for pr,info in markers do
        info.tag.Visible=false
        if not (root and cam and pr.Enabled and pr.Parent) then continue end
        local pos=pr.Parent.Position
        local dist=(pos-root.Position).Magnitude
        if dist<=pr.MaxActivationDistance and dist<best then
            active=pr best=dist
        elseif dist>pr.MaxActivationDistance and dist<92 and info.price then
            local pt,visible=cam:WorldToScreenPoint(pos+Vector3.yAxis*3)
            if visible and pt.Y>50 and (pt.X>410 or pt.Y>158) then
                local overlap=false
                for _,other in shown do
                    if math.abs(other.X-pt.X)<144 and math.abs(other.Y-pt.Y)<50 then overlap=true break end
                end
                if overlap or pt.X<70 or pt.X>gui.AbsoluteSize.X-70 then continue end
                table.insert(shown,pt)
                info.tag.Position=UDim2.fromOffset(pt.X,pt.Y)
                info.tag.Visible=true
            end
        end
    end
    action.Visible=active~=nil
    if active then
        key.Text=if touch then "↓" else active.KeyboardKeyCode.Name
        title.Text,verb.Text=promptText(active)
        if active.Parent:GetAttribute("WMTrade")=="Dealer" then
            title.Text=(t("dealer").." · ")..active.Parent.Name:sub(-1)
            local amount=attr("Sale") or 0
            verb.Text=if amount>0 then (t("sell").." · +$")..amount else (t("loadBoards"))
        end
    end
end)
local actionEvent=storage:WaitForChild("WMAction")
local pressing=false
action.Activated:Connect(function()
    local p=active
    if not p or pressing then return end
    pressing=true
    actionEvent:FireServer(p)
    task.wait(.25)
    pressing=false
end)
local token = 0
local function showNotice()
    token += 1
    local current = token
    message.Text = attr("Hint") or ""
    notice.Visible = message.Text ~= ""
    task.delay(3.5, function()
        if token == current then notice.Visible = false end
    end)
end
player:GetAttributeChangedSignal("WMNotice"):Connect(function() task.defer(showNotice) end)
if attr("Hint") then showNotice() end
local nextRequest = 0
recover.Activated:Connect(function()
    local remote = storage:FindFirstChild("WMRecover")
    if attr("Starter") ~= true or os.clock() < nextRequest or not remote then return end
    nextRequest = os.clock()+1
    remote:FireServer()
end)

local route=require(script:WaitForChild("Navigation"))
local compass=block(gui,"RoadGuide",0,0,168,48,ink,12)
compass.Visible=false
local arrow=label(compass,"Direction",5,3,42,42,29,amber)
arrow.Text="↑"
arrow.TextXAlignment=Enum.TextXAlignment.Center
local destinationLabel=label(compass,"Destination",50,4,114,21,14,ivory)
local distanceLabel=label(compass,"Distance",50,24,114,19,14,amber)
local guidePoint
local nextGuide=0
local function guidance(root,camera,target)
 local hum=root.Parent:FindFirstChildOfClass("Humanoid")
 local seat=hum and hum.SeatPart
 local cargo=attr("Cargo")
 local destination=if cargo=="Empty" then "Market" elseif cargo=="Wood" then attr("Plot") elseif cargo=="Cut" and (attr("Sale") or 0)>0 then "Dealer" else nil
 if not seat or not destination or not target or (attr("Bay") or ""):sub(1,-2)==destination then
  compass.Visible=false guidePoint=nil nextGuide=0
  return
 end
 local now=os.clock()
 if now>=nextGuide then
  nextGuide=now+.2
  compass.Position=if gui.AbsoluteSize.X<620 then UDim2.fromOffset(8,if notice.Visible then 158 else 106) else UDim2.new(.5,math.max(-84,414-gui.AbsoluteSize.X*.5),0,11)
  destinationLabel.Text=if destination=="Market" then (t("market")) elseif destination=="Dealer" then (t("dealer")) else (t("plot").." ")..destination
  local metres
  local store=map:FindFirstChild(destination)
  if store and (destination=="Market" or destination=="Dealer") then
   local available=false
   for _,i in {2,3,1,4} do
    local bay=store:FindFirstChild("Bay"..i)
    if not bay or not bay:GetAttribute("WMReserved") then
     local point=store:GetAttribute("Bay"..i)
     if point then
      target=point
      available=true
      break
     end
    end
   end
   if not available then
    guidePoint=nil
    compass.Visible=true
    arrow.Text="…"
    arrow.Rotation=0
    distanceLabel.Text=t("full")
    return
   end
  end
  arrow.Text="↑"
  guidePoint,metres=route(root.Position,destination,target)
  local parking=destination=="Market" or destination=="Dealer"
  compass.Visible=parking or metres>5
  local brake=parking and metres<=22 and seat.AssemblyLinearVelocity.Magnitude>18
  distanceLabel.Text=math.round(metres).." m"..(if brake then (" · "..t("brake")) else "")
 end
 if guidePoint then
  local d=guidePoint-root.Position
  local forward=camera.CFrame.LookVector
  arrow.Rotation=math.deg(math.atan2(d.Z*forward.X-d.X*forward.Z,d.X*forward.X+d.Z*forward.Z))
 end
end
RunService.PreRender:Connect(function()
    local camera = workspace.CurrentCamera
    local target = attr("Target")
    local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
    if not panel.Visible or not root or not camera or typeof(target) ~= "Vector3" then
        compass.Visible=false
        pin.Visible = false
        range.Text = ""
        return
    end
    guidance(root,camera,target)
    local metres = (target-root.Position).Magnitude*.28
    local text = tostring(math.round(metres)).." m"
    if compass.Visible then text="" end
    if text ~= range.Text then range.Text = text end
    local p, inView = camera:WorldToScreenPoint(target+Vector3.yAxis*6)
    local bottom = panel.AbsolutePosition.Y+scale.Scale*(notice.Visible and 142 or 90)
    pin.Visible = not compass.Visible and inView and metres > 5 and (p.X > panel.AbsoluteSize.X+22 or p.Y > bottom+14)
    if pin.Visible then pin.Position = UDim2.fromOffset(p.X,p.Y) end
end)

local remote=storage:WaitForChild("WMShop")
local shop=block(gui,"Shop",0,0,404,302,ink,18)
shop.AnchorPoint=Vector2.one*.5
shop.Position=UDim2.fromScale(.5,.5)
shop.Visible=false
local ss=Instance.new("UIScale",shop)
local function fitShop()
 ss.Scale=math.min(1,(gui.AbsoluteSize.X-20)/404,(gui.AbsoluteSize.Y-12)/302)
end
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fitShop)
fitShop()
label(shop,"Title",20,13,310,32,23,ivory).Text=t("market").."  /  "..t("Wood")
local hint=label(shop,"Hint",20,50,365,27,15,amber)
local function button(parent,name,x,y,width,height,msg,color)
 local btn=block(parent,name,x,y,width,height,color,9,"TextButton")
 btn.Font=Enum.Font.GothamBold
 btn.TextColor3=ivory btn.TextSize=15 btn.Text=msg
 return btn
end
button(shop,"Close",347,10,44,40,"×",blue).Activated:Connect(function() shop.Visible=false end)
local ticket,parked
local options={}
for i,id in {"NormalHand","LargeHand","NormalRack","Market"} do
 local rack=i>2
 local large=i%2==0
 local x=if large then 208 else 18
 local y=if rack then 212 else 112
 if not large then
  label(shop,id.."Label",18,y-30,362,26,16,ivory).Text=if rack then (t("rack")) else (t("carry"))
 end
 local btn=button(shop,id,x,y,178,54,if large then (t("large").."   $60") else t("normal").."   $30",blue)
 options[i]=btn
 btn.Activated:Connect(function()
  if not shop.Visible or (rack and not parked) then return end
  shop.Visible=false
  remote:FireServer(id,ticket)
 end)
end
remote.OnClientEvent:Connect(function(id,available)
 ticket=id parked=available
 hint.Text=(t("hands").." ")..(attr("Hand") or 0).."/2    ·    "..(if available then "Quad "..(attr("Rack") or 0).."/2" else (t("missing")))
 for i,btn in options do
  local used=attr(if i>2 then "Rack" else "Hand") or 0
  local enabled=(i<=2 or available) and used+(if i%2==0 then 2 else 1)<=2
  btn.BackgroundColor3=if enabled then blue else Color3.fromHex("445669")
  btn.Interactable=enabled
 end
 shop.Visible=true
end)
local transfer=button(gui,"Transfer",0,0,202,44,"",blue)
transfer.AnchorPoint=Vector2.new(.5,1)
transfer.Position=UDim2.new(.5,0,1,-101)
transfer.Visible=false
local transferId
transfer.Activated:Connect(function() if transfer.Visible then remote:FireServer(transferId,attr("TransferRevision")) end end)
RunService.Heartbeat:Connect(function()
 local plot=map:FindFirstChild(attr("Plot") or "")
 local f=plot and plot:FindFirstChild("Business")
 local q=f and f:FindFirstChild("Quad")
 local c=q and q:FindFirstChild("Chassis")
 local root=player.Character and player.Character:FindFirstChild("HumanoidRootPart")
 local store=map:FindFirstChild("Market")
 local till=store and store:FindFirstChild("Checkout")
 if shop.Visible and (not root or not till or (root.Position-till.Position).Magnitude>13) then shop.Visible=false end
 local hand=attr("Hand") or 0
 local rack=attr("Rack") or 0
 transfer.Visible=not shop.Visible and c~=nil and c.Anchored and root~=nil and (root.Position-c.Position).Magnitude<10 and hand+rack>0
 local store=f and f:FindFirstChild("Store")
 local alt=attr("ShelfAlt")
 if store and root and alt and not shop.Visible and (root.Position-store.Position).Magnitude<=10
  and not (transfer.Visible and (root.Position-c.Position).Magnitude<(root.Position-store.Position).Magnitude) then
  transferId=alt
  transfer.Text=t(alt)
  transfer.Visible=true
 elseif transfer.Visible then
  transferId=if hand>0 then "Stow" else "Take"
  transfer.Text=if hand>0 then (t("stow")) else (t("take"))
 end
end)

-- What the current package is worth. Server figures, shown at the bench and with boards in hand.
local info=block(gui,"Value",0,0,190,104,ink,12)
info.AnchorPoint=Vector2.new(1,0)
info.Visible=false
local infoTitle=label(info,"Title",12,7,166,22,16,ivory)
local infoRows={}
for i,id in {"material","cutting","value"} do
 local color=if id=="value" then amber else ivory
 local y=if id=="value" then 78 else 12+i*20
 local name=label(info,id.."Label",12,y,112,18,14,color)
 local sum=label(info,id,126,y,52,18,14,color)
 sum.TextXAlignment=Enum.TextXAlignment.Right
 infoRows[id]={name,sum}
end
block(info,"Rule",12,74,166,2,blue,1)
RunService.PreRender:Connect(function()
 local stage,material,work=attr("QuoteStage"),attr("QuoteMaterial"),attr("QuoteWork")
 local hum=player.Character and player.Character:FindFirstChildOfClass("Humanoid")
 local atBench=active~=nil and active.Parent.Name=="Work"
 local carrying=stage=="Bausatz" and attr("Cargo")=="Cut" and (attr("Hand") or 0)>0
 info.Visible=stage~=nil and material~=nil and work~=nil and (atBench or carrying) and not (hum and hum.SeatPart) and not shop.Visible
 if not info.Visible then return end
 local size=gui.AbsoluteSize
 -- Below the player list on a monitor, below the language button on a narrow phone.
 info.Position=UDim2.new(1,-12,0,if size.X<620 then (if notice.Visible then 204 else 152) elseif size.Y<380 then 10 else 170)
 infoTitle.Text=if stage=="Holzpaket" then t("Wood").." → "..t("Cut") else t("Cut")
 infoRows.material[1].Text=t("material") infoRows.material[2].Text="$ "..material
 infoRows.cutting[1].Text=t("cutting") infoRows.cutting[2].Text="+$ "..work
 infoRows.value[1].Text=t("value") infoRows.value[2].Text="$ "..material+work
end)

-- Explicit confirmation on first join, reachable again during play.
local settings=button(gui,"Language",0,10,62,38,"",ink)
settings.AnchorPoint=Vector2.new(1,0)
local picker=block(gui,"Languages",0,0,320,308,ivory,16)
picker.AnchorPoint=Vector2.new(.5,.5)
picker.Position=UDim2.fromScale(.5,.5)
local fit=Instance.new("UIScale",picker)
local function layout()
 local size=gui.AbsoluteSize
 fit.Scale=math.min(1,(size.X-18)/320,(size.Y-16)/308)
 settings.Position=if size.X>=620 then UDim2.fromOffset(404,10) else UDim2.new(1,-12,0,if notice.Visible then 158 else 106)
end
layout()
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(layout)
notice:GetPropertyChangedSignal("Visible"):Connect(layout)
local heading=label(picker,"Title",16,12,230,34,22,ink)
local dismiss=button(picker,"Close",262,9,42,38,"×",ink)
local apply=button(picker,"Confirm",16,248,288,46,"",blue)
local selected=lang
local choices={}
local function preview(code)
 selected=code
 heading.Text=L.text(code,"language")
 apply.Text=L.text(code,"confirm")
 for id,b in choices do
  b.BackgroundColor3=if id==code then blue else Color3.fromHex("DFE7F2")
  b.TextColor3=if id==code then ivory else ink
 end
end
for i,code in L.codes do
 local b=button(picker,code,16+((i-1)%2)*148,56+math.floor((i-1)/2)*47,140,40,L.names[code],blue)
 choices[code]=b
 b.Activated:Connect(function() preview(code) end)
end
local function refreshLanguage()
 lang=attr("Language") or L.detect(player.LocaleId)
 settings.Text=lang:upper().."  ..."
 update()
 preview(lang)
 shop.Visible=false
 shop.Title.Text=t("market").."  /  "..t("Wood")
 shop.NormalHandLabel.Text=t("carry")
 shop.NormalRackLabel.Text=t("rack")
 for i,b in options do b.Text=if i%2==0 then t("large").."   $60" else t("normal").."   $30" end
 for pr,info in markers do
  if pr.Parent then info.tag.Title.Text=promptText(pr) end
  if info.price==0 then info.cost.Text=t("free") end
 end
end
local function firstJoin()
 picker.Visible=attr("LanguageConfirmed")==false
 dismiss.Visible=not picker.Visible
end
settings.Activated:Connect(function()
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
refreshLanguage()
firstJoin()

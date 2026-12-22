-- WM-02 Studio integration. Progress is saved to a separate test store (SYS-01).
local run=game:GetService("RunService")
if game.PlaceId~=79033653140107 or not workspace:GetAttribute("WM02Active") then return end
local players=game:GetService("Players")
local world=workspace.WerkstueckWM02
local templates=game.ServerStorage.WM02Templates
local M=require(script.Economy)
local V=require(script.Quad)
local Save=require(script.Save)
local sessions,joining,saves={},{},{}
local order={"West","Heide","Hang","Au","Muehle","Sued"}
local kit=game.ServerStorage.OP_Plot
local markers={
 Starter={-12,-14},
 Base={-24,-16},
 Left={-36,2},
 Right={-10,2},
 Back={-23,12},
 Front={-23,-8},
 Roof={-23,2},
 Yard={12,-32},
 Lines={-24,-32},
 Posts={38,-29},
 Plants={-42,-22},
 LeftGlass={-36,10},
 RightGlass={-10,10},
 FrontGlass={-33,-14},
 BackGlass={-23,12},
 Safety={-6,-15},
 Trim={-24,-16},
 Lights={-23,2},
 Skylights={-31,4},
 Fans={-16,6},
 Gate={-12,-6},
 Fence={-6,-30},
 Shelf={-36.4,-1.5},
}
local solids={
 Base={{-23,2,32,26,.05,-.025}},
 Left={{-38.88,2,.29,26,5.96}},Right={{-7.12,2,.29,26,5.96}},
 Back={{-23,14.87,31.52,.32,5.96}},
 Front={{-26.63,-10.87,24.26,.35,5.96},{-8.37,-10.87,2.26,.35,5.96},{-12,-11.55,5,2.4,1.31,4.65}},
 Safety={{-14.7,-12.21,.29,.29,1.16},{-9.3,-12.21,.29,.29,1.16}},
 Roof={{-23,2,32.65,26.72,.24,5.96}},
 Fence={{0,44.6,99.2,.12,1.74},{-49.6,0,.12,89.2,1.74},{49.6,0,.12,89.2,1.74},{-14.8,-44.6,69.6,.12,1.74},{38.8,-44.6,21.6,.12,1.74}},
 Yard={{14.8,-44.44,6.6,.53,2.94},{19.55,-44.36,.9,1.25,2.96},{28.45,-44.36,.9,1.25,2.96}},
 Shelf={{-38.3,-1.5,.7,1.7,2.15}},
 Posts={},
 Plants={{-48.5,0,1.39,83,1.24},{48.5,0,1.39,83,1.24}},
 Starter={{-36,-6,1.68,.94,.9},{-34.19,-6,1.86,.58,.74}},
 Interior={{-32.4,14.3,4.6,.7,.92},{-25.5,14.28,5.5,.75,3},{-21,14.45,2.3,.55,2.12},{-15.6,14.28,3.7,.75,3},{-38.32,3.6,.7,3.2,.92},{-38.5,9.4,.55,2.3,2.12},{-7.7,6,.75,3.7,3},{-7.5,-1.2,.55,1.1,2.12},{-38.05,13.1,.9,1,2.3}}
}
for _,x in {-46.55,46.55} do
 for y=-34,34,17 do table.insert(solids.Posts,{x,y,.23,.23,7.6}) end
end
for i=0,5 do table.insert(solids.Yard,{-36.5+i*3,-40.54,1.82,.21,.16}) end
local function pos(plot,x,y,z)
 return plot:GetPivot()*CFrame.new(x/.28,z/.28,-y/.28)
end
local function part(parent,name,cf,size,solid)
 local p=Instance.new("Part")
 p.Name=name p.Anchored=true p.Transparency=1 p.CastShadow=false
 p.CanTouch=false p.CanCollide=solid p.CanQuery=solid
 p.Size=size/.28 p.CFrame=cf p.Parent=parent
 return p
end
local L=require(game.ReplicatedFirst.WMText)
local function tr(s,key)
 return L.text(s.player:GetAttribute("WMLanguage"),key)
end
local function say(p,key,arg)
 local lang=p:GetAttribute("WMLanguage") or "en"
 local msg=L.text(lang,key)
 if key=="unlocked" then msg..=" · "..L.text(lang,arg)
 elseif key=="sold" then msg..=" · +$"..arg end
 p:SetAttribute("WMHint",msg)
 p:SetAttribute("WMNotice",(p:GetAttribute("WMNotice") or 0)+1)
end
-- Touch and desktop prompts share a server handler, including all range and ownership checks.
local actions=setmetatable({},{__mode="k"})
local function bind(pr,fn)
 actions[pr]=fn
 pr.Triggered:Connect(fn)
 pr.Destroying:Once(function() actions[pr]=nil end)
end
local function prompt(parent,name,cf,title,action,distance)
 local anchor=part(parent,name,cf,Vector3.one*.1,false)
 local pr=Instance.new("ProximityPrompt")
 pr.ObjectText=title pr.ActionText=action pr.HoldDuration=0
 pr.RequiresLineOfSight=false pr.MaxActivationDistance=distance
 pr.AutoLocalize=false pr.Parent=anchor
 return pr
end
local function near(p,pr)
 local c=p.Character
 local h=c and c:FindFirstChildOfClass("Humanoid")
 local root=c and c:FindFirstChild("HumanoidRootPart")
 return pr.Enabled and root and h and h.Health>0 and (root.Position-pr.Parent.Position).Magnitude<=pr.MaxActivationDistance+1
end
local actionEvent=Instance.new("RemoteEvent")
actionEvent.Name="WMAction"
actionEvent.OnServerEvent:Connect(function(player,pr)
 if typeof(pr)~="Instance" or not actions[pr] or not pr:IsDescendantOf(world) then return end
 if not sessions[player] or not near(player,pr) then return end
 local owner=pr:GetAttribute("WMOwner")
 if owner~=nil and owner~=player.UserId then return end
 actions[pr](player)
end)
actionEvent.Parent=game.ReplicatedStorage
local function setupGate(s,group)
 local panels={}
 for i=0,7 do
  for _,o in kit:GetDescendants() do
   if o:IsA("MeshPart") and o.Name:match("^Slat_") then
    local mesh=o:Clone()
    mesh.Parent=group
    table.insert(panels,{mesh,i,o.CFrame})
   end
  end
 end
 local function pose(alpha)
  for _,row in panels do
   local d=(row[2]+.5)*.58+alpha*5.2
   local t=math.clamp((d-4.36)/.32,0,math.pi/2)
   local z=math.min(4.36,d)+.32*math.sin(t)
   local y=-10.15+.32*(1-math.cos(t))+math.max(0,d-4.36-.32*math.pi/2)
   row[1].CFrame=pos(s.plot,-12,y,z)*CFrame.Angles(-t,0,0)*row[3]
  end
 end
 local cf=pos(s.plot,-12,-10.15,2.32)
 local hull=part(group,"DoorHull",cf,Vector3.new(4.99,4.64,.12),false)
 local params=OverlapParams.new()
 params.FilterType=Enum.RaycastFilterType.Exclude
 params.FilterDescendantsInstances={group,world.WMGround}
 local function blocked()
  for _,o in workspace:GetPartBoundsInBox(cf,Vector3.new(4.97,4.58,1.2)/.28,params) do
   if o:FindFirstAncestor("Quad") or (o.Parent and o.Parent:FindFirstChildOfClass("Humanoid")) then return true end
  end
  return false
 end
 local pr=prompt(group,"Switch",pos(s.plot,-9.6,-11.4,1.35),tr(s,"Gate"),"",10)
 pr:SetAttribute("WMOwner",s.player.UserId)
 local alpha=1
 local function finish()
  pose(alpha)
  hull.CanCollide=alpha==0 hull.CanQuery=alpha==0
  group:SetAttribute("Open",alpha==1)
  pr.ActionText=tr(s,if alpha==1 then "close" else "open")
  pr.Enabled=true
 end
 finish()
 bind(pr,function(player)
  if player~=s.player or not near(player,pr) then return end
  pr.Enabled=false
  local direction=if alpha==1 then -1 else 1
  repeat
   if direction<0 and blocked() then
    direction=1
    say(player,"blocked")
   end
   alpha=math.clamp(alpha+direction*run.Heartbeat:Wait()/1.75,0,1)
   if not group.Parent then return end
   pose(alpha)
  until alpha==0 or alpha==1
  if alpha==0 and blocked() then alpha=1 end
  finish()
 end)
end
local indoor={"Base","Left","Right","Back","Front","Roof","Lights"}
local construct
function construct(s,id)
 local group=Instance.new("Model")
 group.Name=id
 for _,row in solids[id] or {} do
  local x,y,w,d,h,bottom=table.unpack(row)
  part(group,"Hull",pos(s.plot,x,y,(bottom or 0)+h*.5),Vector3.new(w,h,d),true)
 end
 if id=="Starter" then
  for _,o in templates[s.plot.Name]:GetChildren() do
   if o.Name:find("_Cut0_") or o.Name:find("_Cut0Tool_") then o:Clone().Parent=group end
  end
  s.rig=V.spawn(s.player,s.plot,s.folder)
 else
  for _,o in kit:GetDescendants() do
   if o:IsA("MeshPart") and o.Name:match("^"..id.."_") then
    local mesh=o:Clone()
    mesh.CFrame=s.plot:GetPivot()*o.CFrame
    mesh.Parent=group
   end
  end
 end
 if id=="Gate" then setupGate(s,group) end
 group.Parent=s.folder
 -- Site litter makes room for the paved yard and returns when the owner leaves.
 if id=="Yard" and not s.site then
  s.site=s.plot:FindFirstChild("OPSite")
  if s.site then s.site.Parent=nil end
 end
 if id~="Interior" and not s.folder:FindFirstChild("Interior") then
  for _,key in indoor do if not s.folder:FindFirstChild(key) then return end end
  construct(s,"Interior")
 end
end
local outside={Fence=true,Yard=true,Lines=true,Posts=true,Plants=true}
local function showButton(s,id,pr,enabled)
 local anchor=pr.Parent
 pr.Enabled=enabled
 local pad=anchor:FindFirstChild("Disc")
 if not enabled then
  if pad then pad:Destroy() end
  return
 end
 if pad then return end
 local color=if id=="Starter" then "10B673" elseif outside[id] then "9750E8"
  elseif solids[id] and id~="Safety" then "187AF4" else "F28B19"
 pad=Instance.new("Model")
 pad.Name="Disc"
 local t=markers[id]
 local cf=pos(s.plot,t[1],t[2],.01)
 for _,o in kit:GetDescendants() do
  if not o:IsA("MeshPart") or not o.Name:match("^Button_") then continue end
  local mesh=o:Clone()
  mesh.CFrame=cf*o.CFrame
  if o.Name=="Button_10B673" or o.Name=="Button_52FFAF" then
   mesh.Color=Color3.fromHex(color)
   if o.Name=="Button_52FFAF" then
    mesh.Material=Enum.Material.Neon
    mesh.Color=mesh.Color:Lerp(Color3.new(1,1,1),.3)
   end
  end
  mesh.Parent=pad
 end
 pad.Parent=anchor
end
local function sync(s)
 local p=s.player
 local load=M.load(s.data)
 p:SetAttribute("WMPlot",s.plot.Name)
 p:SetAttribute("WMMoney",s.data.profile.money)
 p:SetAttribute("WMTotal",M.total)
 p:SetAttribute("WMCount",s.data.count)
 p:SetAttribute("WMStarter",s.data.started)
 p:SetAttribute("WMCargo",load)
 p:SetAttribute("WMTransferRevision",s.data.profile.revision)
 p:SetAttribute("WMHand",M.used(s.data.profile,"Hand"))
 p:SetAttribute("WMRack",M.used(s.data.profile,"Rack"))
 for id,pr in s.buttons do showButton(s,id,pr,M.available(s.data,id)) end
 s.saw.Enabled=s.data.started
 s.saw.ActionText=tr(s,if load=="Ready" then "collect" else "saw")
 local main,alt=M.shelf(s.data)
 local stock=M.used(s.data.profile,"Shelf")
 p:SetAttribute("WMShelf",stock)
 p:SetAttribute("WMShelfMax",M.shelfUnits)
 p:SetAttribute("WMShelfMain",main)
 p:SetAttribute("WMShelfAlt",alt)
 s.shelf.Enabled=s.data.built.Shelf==true
 s.shelf.ActionText=tr(s,main or "ShelfEmpty")
 local sale=M.find(s.data.profile,"Rack","Bausatz")
 p:SetAttribute("WMSale",if sale then M.quote(sale).value else 0)
 local stage,quote=M.info(s.data.profile)
 p:SetAttribute("WMQuoteMaterial",if quote then quote.material else nil)
 p:SetAttribute("WMQuoteWork",if quote then quote.work else nil)
 p:SetAttribute("WMQuoteStage",stage)
 local target=if not s.data.started then s.buttons.Starter.Parent.Position elseif load=="Empty" and stock>0 then s.shelf.Parent.Position elseif load=="Empty" then world.Market.Checkout.Position elseif load=="Cut" and not sale and M.find(s.data.profile,"Hand") then s.rig.Chassis.Position elseif load=="Cut" then world.Dealer:GetAttribute("Bay2") else s.saw.Parent.Position
 p:SetAttribute("WMTarget",target)
 if s.rig then V.display(s) end
 s.last=load
end
-- The owner stands at the bench until the cut is done. OP01Motion puts the hands on the saw.
local function hold(s)
 local c=s.player.Character
 local root=c and c:FindFirstChild("HumanoidRootPart")
 local hum=c and c:FindFirstChildOfClass("Humanoid")
 if not root or not hum or hum.Health<=0 then return end
 hum.Sit=false
 local since=os.clock()
 while hum.SeatPart and os.clock()-since<1 do task.wait() end
 if hum.SeatPart or s.player.Character~=c or sessions[s.player]~=s or M.load(s.data)~="Busy" then return end
 local ray=RaycastParams.new()
 ray.FilterDescendantsInstances={c,s.rig}
 local spot=pos(s.plot,-36.88,-6.7,1.5)
 local hit=workspace:Raycast(spot.Position,Vector3.new(0,-10,0),ray)
 local floor=if hit then hit.Position.Y else pos(s.plot,-36.88,-6.7,0).Y
 root.Anchored=true
 root.CFrame=spot-Vector3.yAxis*(spot.Y-floor-hum.HipHeight-root.Size.Y*.5)
 s.held=root
end
local function release(s)
 if s.held then s.held.Anchored=false s.held=nil end
end
local function awaitSaw(s)
 task.spawn(hold,s)
 local function finish()
  if sessions[s.player]~=s or M.load(s.data)~="Busy" then return end
  if time()<s.data.due then task.delay(.1,finish) return end
  M.act(s.data,s.owner,"Finish",time())
  release(s) sync(s) say(s.player,"done")
 end
 task.delay(math.max(0,s.data.due-time()),finish)
end
local function transact(s,id)
 if sessions[s.player]~=s or os.clock()<(s.cooldown or 0) then return end
 s.cooldown=os.clock()+.4
 local success,reason,payout=M.act(s.data,s.owner,id,time())
 if not success then
  if reason=="Reserve" then say(s.player,"reserve")
  elseif reason=="Cash" then say(s.player,"cash")
  elseif reason=="NeedCut" then say(s.player,"needCut")
  elseif reason=="ShelfFull" then say(s.player,"shelfFull")
  elseif reason=="Full" then say(s.player,"noRoom")
  else say(s.player,"bring") end
  return
 end
 if markers[id] then
  construct(s,id)
  say(s.player,"unlocked",id)
 elseif id=="Saw" then
  awaitSaw(s)
 elseif id=="Dealer" then say(s.player,"sold",payout)
 elseif id=="Stow" then say(s.player,"loaded")
 elseif id=="ShelfPut" then say(s.player,"stored")
 elseif id=="Take" or id=="Collect" or id=="ShelfWood" or id=="ShelfCut" then say(s.player,"taken")
 else say(s.player,"bought") end
 sync(s)
end
local function claim(p)
 for _,name in order do
  local plot=world[name]
  if plot:GetAttribute("Owner")==nil then
   plot:SetAttribute("Owner",p.UserId)
   return plot
  end
 end
end
local function refuse(p,code)
 warn("WM load refused:",p.UserId,code)
 p:Kick(L.text(p:GetAttribute("WMLanguage") or L.detect(p.LocaleId),"failed"))
end
local language=Instance.new("RemoteEvent")
language.Name="WMLanguage"
language.OnServerEvent:Connect(function(p,code)
 local s=sessions[p]
 if not s or type(code)~="string" or not L.names[code] then return end
 if s.data.progress.language~=code then
  s.data.progress.language=code
  s.data.profile.revision+=1
 end
 p:SetAttribute("WMLanguage",code)
 if s.rig then s.rig.Seat.DrivePrompt.ActionText=tr(s,"ride") end
 p:SetAttribute("WMLanguageConfirmed",true)
end)
language.Parent=game.ReplicatedStorage
local function join(p)
 if sessions[p] or joining[p] then return end
 local plot=claim(p)
 if not plot then p:Kick(L.text(L.detect(p.LocaleId),"serverFull")) return end
 joining[p]=true
 local id=p.UserId
 if id<=0 then id=900000000-id end
 local function alive() return p.Parent==players end
 local save,code=Save.open(id,function() return M.pack(M.new(id)) end,alive,function(reason) p:SetAttribute("WMLoad",reason) end)
 local data=save and M.unpack(save.data,time())
 joining[p]=nil
 if not data or not alive() then
  if save then save.abandon() end
  plot:SetAttribute("Owner",nil)
  if alive() then refuse(p,code or "INVALID_YARD") end
  return
 end
 save.read=function() return M.pack(data) end
 save.lost=function(reason) if alive() then refuse(p,reason) end end
 saves[save]=true
 save.start()
 p:SetAttribute("WMLoad",nil)
 local folder=Instance.new("Folder")
 folder.Name="Business" folder.Parent=plot
 local s={player=p,owner=id,data=data,save=save,plot=plot,folder=folder,buttons={}}
 sessions[p]=s
 p:SetAttribute("WMLanguage",data.progress.language or L.detect(p.LocaleId))
 p:SetAttribute("WMLanguageConfirmed",data.progress.language~=nil)
 local function spawnAtPlot(c)
  local body=c:WaitForChild("HumanoidRootPart",10)
  if body and sessions[p]==s and c==p.Character then
   c:PivotTo(pos(plot,-13.6,-16,1.2))
   if M.load(data)=="Busy" then hold(s) end
   if s.rig then V.display(s) end
  end
 end
 p.CharacterAdded:Connect(spawnAtPlot)
 if p.Character then task.spawn(spawnAtPlot,p.Character) end
 for action,t in markers do
  local title=tr(s,action)
  local buy=if action=="Starter" then tr(s,"claim") else tr(s,"build").." · $"..M.prices[action]
  local pr=prompt(folder,action.."Pad",pos(plot,t[1],t[2],.85),title,buy,10)
  pr.Enabled=false
  pr:SetAttribute("WMOwner",p.UserId)
  pr:SetAttribute("WMPrice",M.prices[action] or 0)
  s.buttons[action]=pr
  bind(pr,function(owner)
   if owner==p and near(p,pr) then transact(s,action) end
  end)
 end
 s.saw=prompt(folder,"Work",pos(plot,-36,-6,1.2),tr(s,"bench"),"",10)
 s.saw:SetAttribute("WMOwner",p.UserId)
 bind(s.saw,function(owner)
  if owner~=p or not near(p,s.saw) or not s.rig then return end
  if not M.find(data.profile,"Hand","Holzpaket") and M.load(data)~="Ready" and (s.rig.Chassis.Position-s.saw.Parent.Position).Magnitude>7/.28 then say(p,"near") return end
  if M.load(data)=="Busy" then return end
  if M.load(data)=="Ready" and (s.rig.Chassis.Position-s.saw.Parent.Position).Magnitude>7/.28 and M.used(data.profile,"Hand")>0 then
   say(p,"freeHands") return
  end
  transact(s,if M.load(data)=="Ready" then "Collect" else "Saw")
 end)
 s.shelf=prompt(folder,"Store",pos(plot,-37.7,-1.5,1.2),tr(s,"Shelf"),"",10)
 s.shelf:SetAttribute("WMOwner",p.UserId)
 bind(s.shelf,function(owner)
  local main=M.shelf(data)
  if owner==p and main and near(p,s.shelf) then transact(s,main) end
 end)
 if data.started then construct(s,"Starter") end
 for key in data.built do construct(s,key) end
 sync(s)
 if M.load(data)=="Busy" then awaitSaw(s) end
end
local bays={}
local function inside(s,bay)
 if not s or not s.rig or not s.rig.Parent then return false end
 local v=bay.frame:PointToObjectSpace(s.rig.Chassis.Position)*.28
 return math.abs(v.X)<=3 and math.abs(v.Z)<=5.7 and math.abs(v.Y)<2
end
for _,name in {"Market","Dealer"} do
 local site=world[name]
 for i=1,4 do
  local cf=CFrame.new(site:GetAttribute("Bay"..i))*site:GetPivot().Rotation
  local pr=prompt(site,"Bay"..i,cf*CFrame.new(0,3,0),name.." · "..i,if name=="Market" then "Parken" else "Bretter verkaufen",23)
  pr.Parent:SetAttribute("WMTrade",name)
  if name=="Market" then pr.Enabled=false end
  local bay={frame=cf,pr=pr}
  table.insert(bays,bay)
  bind(pr,function(p)
   local s=sessions[p]
   if name~="Dealer" or not s or not near(p,pr) then return end
   if bay.owner~=p or not inside(s,bay) then say(p,"parkHere") return end
   transact(s,name)
  end)
 end
end
local checkout=prompt(world.Market,"Checkout",pos(world.Market,25,9.3,1.3),"Baumarkt","Holz kaufen",12)
checkout.Parent:SetAttribute("WMTrade","Checkout")
local shopRemote=game.ReplicatedStorage:WaitForChild("WMShop")
local function parked(s)
 for _,bay in bays do
  if bay.owner==s.player and bay.pr.Parent.Parent==world.Market and inside(s,bay)
   and not s.rig.Seat.Occupant and s.rig.Chassis.Anchored then return true end
 end
 return false
end
bind(checkout,function(p)
 local s=sessions[p]
 if not s or not near(p,checkout) then return end
 if not s.rig then say(p,"first") return end
 s.order=(s.order or 0)+1
 s.ticket=s.order
 shopRemote:FireClient(p,s.ticket,parked(s))
end)
shopRemote.OnServerEvent:Connect(function(p,id,ticket)
 local s=sessions[p]
 if not s or not s.rig or type(id)~="string" then return end
 if id=="ShelfPut" or id=="ShelfWood" or id=="ShelfCut" then
  if type(ticket)=="number" and ticket==p:GetAttribute("WMTransferRevision") and near(p,s.shelf) then transact(s,id) end
  return
 end
 if id=="Stow" or id=="Take" then
  if type(ticket)~="number" or ticket~=p:GetAttribute("WMTransferRevision") then return end
  local root=p.Character and p.Character:FindFirstChild("HumanoidRootPart")
  if not root or not p.Character:FindFirstChildOfClass("Humanoid") or p.Character:FindFirstChildOfClass("Humanoid").Health<=0 or s.rig.Seat.Occupant or (root.Position-s.rig.Chassis.Position).Magnitude>11 then return end
  transact(s,id) return
 end
 if not s.ticket or s.ticket~=ticket or not near(p,checkout) then return end
 s.ticket=nil
 if id=="Market" or id=="NormalRack" then
  if not parked(s) then say(p,"park") return end
 elseif id~="NormalHand" and id~="LargeHand" then return end
 transact(s,id)
end)
local function release(bay)
 if bay.owner and bay.owner.Parent then bay.owner:SetAttribute("WMBay",nil) end
 bay.owner=nil
 bay.pr.Parent:SetAttribute("WMReserved",nil)
end
players.PlayerRemoving:Connect(function(p)
 local s=sessions[p]
 if not s then return end
 sessions[p]=nil
 for _,bay in bays do if bay.owner==p then release(bay) end end
 s.plot:SetAttribute("Owner",nil)
 s.folder:Destroy()
 if s.site then s.site.Parent=s.plot end
 s.save.close()
 saves[s.save]=nil
end)
game:BindToClose(function()
 for save in saves do task.spawn(save.close) end
 local limit=os.clock()+25
 while next(saves) and os.clock()<limit do
  for save in saves do if save.done then saves[save]=nil end end
  task.wait(.1)
 end
end)
local recover=game.ReplicatedStorage:WaitForChild("WMRecover")
recover.OnServerEvent:Connect(function(p)
 local s=sessions[p]
 if not s or not s.rig or time()<(s.nextRecovery or 0) then return end
 s.nextRecovery=time()+2
 if s.rig.Seat.Occupant then say(p,"off") return end
 local here=s.rig.Chassis.Position
 local params=OverlapParams.new()
 params.FilterType=Enum.RaycastFilterType.Exclude
 params.FilterDescendantsInstances={world.WMGround,s.rig}
 params.RespectCanCollide=true
 local distance,best=math.huge,nil
 for _,cf in world.RoadCandidates:GetAttributes() do
  local dist=(cf.Position-here).Magnitude
  if dist<distance and #workspace:GetPartBoundsInBox(cf*CFrame.new(0,4,0),Vector3.new(6,7,10),params)==0 then
   distance,best=dist,cf
  end
 end
 if not best then say(p,"noRoad") return end
 s.nextRecovery=time()+15
 s.rig:PivotTo(best*CFrame.new(0,2.4,0))
 V.display(s)
 say(p,"rescued")
end)
local function updateBays()
 -- Clear stale owners before assigning any new space, including reverse moves.
 for _,bay in bays do
  if bay.owner and not inside(sessions[bay.owner],bay) then release(bay) end
 end
 for _,bay in bays do
  if not bay.owner then
   for p,s in sessions do
    if inside(s,bay) then
     bay.owner=p
     p:SetAttribute("WMBay",bay.pr.Parent.Parent.Name..bay.pr.Parent.Name:sub(-1))
     bay.pr.Parent:SetAttribute("WMReserved",p.UserId)
     break
    end
   end
  end
 end
end
world.WMEntry.Enabled=true
workspace.SpawnLocation.Enabled=false
players.PlayerAdded:Connect(join)
for _,p in players:GetPlayers() do task.spawn(join,p) end
while task.wait(.3) do updateBays() end

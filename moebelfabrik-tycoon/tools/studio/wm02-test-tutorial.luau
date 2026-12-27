-- Client Play, fresh WMSaveScope. Plays the whole tutorial by the hint of the HUD and logs what Ida says to the attribute BotLog. Vehicles are set to the goal, not driven.
local p=game.Players.LocalPlayer local w=workspace.WerkstueckWM02 local pg=p.PlayerGui local st=game.ReplicatedStorage
local function a(k) return p:GetAttribute('WM'..k) end
local t0=os.clock() local lines={}
local function log(m) table.insert(lines,('%5.1f %s'):format(os.clock()-t0,m)) p:SetAttribute('BotLog',table.concat(lines,'\n')) end
p:SetAttribute('BotStop',nil) local gen=(p:GetAttribute('BotGen') or 0)+1 p:SetAttribute('BotGen',gen)
local flat=Vector3.new(1,0,1)
local function hum() return p.Character:FindFirstChildOfClass('Humanoid') end
local function root() return p.Character.HumanoidRootPart end
-- The task card (UI-02): at every step filled, readable, and nothing on top of it. Problems count in BotBad.
local bad=0
p:SetAttribute('BotBad',0)
local function card(hint)
 if a('Guide') and (a('Guide')<1 or a('Guide')>5) then return end
 local h=pg.WM02HUD local g=h.Guide
 local what,why,where=g.What.Text,g.Why.Text,g.Where.Text
 local wrong={}
 if not g.Visible then table.insert(wrong,'hidden') end
 for name,text in {what=what,why=why,where=where} do if text=='' then table.insert(wrong,name..' empty') elseif text:match('^%l+%u%a+$') then table.insert(wrong,name..' raw key') end end
 local function box(o) return o.AbsolutePosition,o.AbsolutePosition+o.AbsoluteSize end
 local a,b=box(g)
 if a.X<-1 or b.X>h.AbsoluteSize.X+1 then table.insert(wrong,'outside') end
 local others={}
 for _,n in {'Factory','Notice','Action','RoadGuide','Value','Speed','Waypoint','Marker'} do for _,o in h:GetChildren() do if o.Name==n and o.Visible then table.insert(others,o) end end end
 for _,o in h.Tools:GetChildren() do if o:IsA('GuiObject') and o.Visible and h.Tools.Visible then table.insert(others,o) end end
 for _,o in h.Extras:GetChildren() do if o:IsA('GuiObject') and o.Visible then table.insert(others,o) end end
 local m=pg:FindFirstChild('WM02Mentor') if m and m.Enabled then table.insert(others,m:FindFirstChildWhichIsA('Frame')) end
 for _,o in others do local c,d=box(o) if c.X<b.X-1 and d.X>a.X+1 and c.Y<b.Y-1 and d.Y>a.Y+1 then table.insert(wrong,'covered by '..o.Name) end end
 bad+=#wrong p:SetAttribute('BotBad',bad)
 log(('   CARD %s | %s | %s %s %s%s'):format(what,why,where,g.Step.Text,g.Bonus.Text,if #wrong>0 then ' BAD '..table.concat(wrong,', ') else ''))
end
-- watcher of Ida and the notices
task.spawn(function()
 local last,lastN,lastH='',a('Notice'),''
 while not p:GetAttribute('BotStop') and p:GetAttribute('BotGen')==gen do
  local b=pg:FindFirstChild('WM02Mentor') local s=pg:FindFirstChild('WM02MentorLine')
  local bt=b and b.Enabled and b:FindFirstChildWhichIsA('TextLabel',true).Text or nil
  local sf=s and s:FindFirstChild('Frame') local st2=nil
  if sf and sf.Visible then for _,o in sf:GetChildren() do if o:IsA('TextLabel') and o.Text~='L' then st2=o.Text end end end
  local now=bt and 'BUBBLE '..bt or st2 and 'STRIP '..st2 or ''
  if now~=last then last=now if now~='' then local i=workspace:FindFirstChild('Ida') log(('   %s [dist %.0f]'):format(now,i and (i.HumanoidRootPart.Position-root().Position).Magnitude or -1)) end end
  if a('Notice')~=lastN then lastN=a('Notice') log('   notice '..tostring(a('NoticeKey'))..' $'..a('Money')) end
  local c=pg:FindFirstChild('WM02Story') and pg.WM02Story.Card if c and c.Visible and lastH~=c:GetFullName()..'x' then lastH=c:GetFullName()..'x' log('   STORYCARD') elseif c and not c.Visible then lastH='' end
  task.wait(.1)
 end
end)
local function walk(goal,reach,limit)
 local t=os.clock() local path=game:GetService('PathfindingService'):CreatePath({AgentRadius=1.8,AgentCanJump=false})
 pcall(path.ComputeAsync,path,root().Position,goal)
 -- A station is solid, so the way ends in front of it.
 if path.Status~=Enum.PathStatus.Success then pcall(path.ComputeAsync,path,root().Position,goal+w[a('Plot')]:GetPivot().ZVector*8) end
 local pts=path.Status==Enum.PathStatus.Success and path:GetWaypoints() or {{Position=goal}}
 for _,q in pts do local s=os.clock() repeat hum():MoveTo(q.Position) task.wait(.05) until ((root().Position-q.Position)*flat).Magnitude<1.6 or ((root().Position-goal)*flat).Magnitude<=reach or os.clock()-s>4 if ((root().Position-goal)*flat).Magnitude<=reach then break end end
 hum():MoveTo(root().Position)
 return ((root().Position-goal)*flat).Magnitude
end
local function press(pr) st.WMAction:FireServer(pr) task.wait(.6) end
local ticket st.WMShop.OnClientEvent:Connect(function(x) ticket=x end)
local prev,same='',0
local LIMIT=...
task.spawn(function()
 local ok,err=pcall(function()
 while os.clock()-t0<(LIMIT or 1200) and not p:GetAttribute('BotStop') and p:GetAttribute('BotGen')==gen do
  local plot=w[a('Plot')] local biz=plot.Business local h=pg.WM02HUD:GetAttribute('Hint') local target=a('Target')
  local key=tostring(h)..'|'..tostring(a('Goal'))..'|'..tostring(a('GoalIcon'))
  if key~=prev then prev=key same=0 log('HINT '..key..' guide '..tostring(a('Guide'))..' $'..a('Money')) task.wait(1.2) card(h) task.wait(2.3) else same+=1 if same>25 then log('STUCK '..key) break end end
  h=pg.WM02HUD:GetAttribute('Hint') target=a('Target')
  local q=biz:FindFirstChild('Quad')
  local seated=hum().SeatPart
  if a('Guide') and a('Guide')>5 or a('Guide')==0 then log('GUIDE '..a('Guide')) task.wait(12) break end
  if h=='hintPad' or a('Goal')=='getKit' then
   if seated then hum().Sit=false hum():ChangeState(Enum.HumanoidStateType.Jumping) task.wait(.8) end
   walk(target,.8) task.wait(1.6)
  elseif h=='hintRide' then walk((q.Chassis.CFrame*CFrame.new(-5.5,0,0)).Position,2) st.WMAction:FireServer(q.Seat.DrivePrompt) task.wait(.8) log('   seated '..tostring(hum().SeatPart))
  elseif h=='hintDrive' or h=='hintPark' then
   if not seated then log('drive hint but not seated') task.wait(1) else
    local dest=a('Destination') local goal=target local rot=q.Chassis.CFrame.Rotation
    if dest=='Market' or dest=='Dealer' then goal=w[dest]:GetAttribute('Bay2') rot=w[dest]:GetPivot().Rotation else local pv=plot:GetPivot() local lt=pv:PointToObjectSpace(target) goal=target+pv.ZVector*28+Vector3.new(0,1,0) rot=pv.Rotation*CFrame.Angles(0,math.pi/2,0) end
    task.wait(2.5)
    local off=q.Chassis.Position.Y
    q:PivotTo(CFrame.new(goal+Vector3.new(0,3,0))*rot) for _,o in q:GetDescendants() do if o:IsA('BasePart') then o.AssemblyLinearVelocity=Vector3.zero end end
    log('   drove to '..tostring(dest)) task.wait(2.5)
   end
  elseif h=='hintOff' then hum().Sit=false hum():ChangeState(Enum.HumanoidStateType.Jumping) task.wait(1)
  elseif h=='hintBuy' or h=='hintSupply' then
   if seated then hum().Sit=false hum():ChangeState(Enum.HumanoidStateType.Jumping) task.wait(1) end
   ticket=nil local d=walk(w.Market.Checkout.Position,6) press(w.Market.Checkout.ProximityPrompt)
   if ticket then task.wait(1) local icon=tostring(a('GoalIcon')) local kind=icon:find('Schraub') and 'Screws' or (icon:find('Lack') or icon:find('Farb')) and 'Paint' or icon:find('Holz') and nil or 'Wrap' if h=='hintSupply' then st.WMShop:FireServer(kind..((a('Hand') or 0)<2 and 'NormalHand' or 'NormalRack'),ticket) else st.WMShop:FireServer('Market',ticket) end task.wait(1) pcall(function() for _,f in pg.WM02HUD:GetChildren() do if f:IsA('Frame') and f.Active then f.Visible=false end end end) else log('no ticket, dist '..math.round(d)) end
  elseif h=='hintSell' then local n=(a('Bay') or 'Dealer2'):sub(-1) press(w.Dealer['Bay'..n].ProximityPrompt)
  elseif h=='hintLoad' then walk((q.Chassis.CFrame*CFrame.new(-5.5,0,0)).Position,2) st.WMShop:FireServer('Stow',a('TransferRevision')) task.wait(.8)
  elseif h=='hintWait' then task.wait(1)
  elseif h then
   local best,bd=nil,1e9 for _,o in biz:GetChildren() do local pr=o:IsA('BasePart') and o.Name:sub(1,4)=='Work' and o:FindFirstChildOfClass('ProximityPrompt') if pr then local d=(o.Position-target).Magnitude if d<bd then best,bd=o,d end end end
   if best then walk(best.Position,5) press(best.ProximityPrompt) else log('no station') task.wait(1) end
  else task.wait(.5) end
 end end)
 if not ok then log('ERROR '..tostring(err)) end log('END') 
end)
return 'started'

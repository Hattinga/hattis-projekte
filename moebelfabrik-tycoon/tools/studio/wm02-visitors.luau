-- R4-01: customers of the own furniture market and the two supply trucks. The economy decides about goods and money, this module
-- sends the ways. Clients move the figures and trucks (OP01Motion). Places from assets/opus/market4, plot metres.
local M=require(script.Parent.Economy)
local V=require(script.Parent.Quad)
local Crew=require(script.Parent.Crew)
local Yard=require(game.ReplicatedFirst.WMYard)
local Icons=require(game.ReplicatedFirst.WMIcons)
local players=game:GetService("Players")
local templates=game.ServerStorage.WM02Templates
local R={}
local random=Random.new()
local MOST,EVERY=6,12           -- customers at once, seconds between two
local SPEED,FLOOR=3.2,.04
local LOOK,SERVE,PATIENCE=2.5,2.5,60
local WEST,EAST=math.pi/2,-math.pi/2
-- The ways of the customers count in the first plan of the yard and move with the market.
local BY=Yard.shift.Market
-- They come from their cars in front of the market.
local arrive={{-7.2,-44.6},{-6.6,-42.6},{-6.6,-34.6}}
local leave={{-5.4,-34.6},{-5.4,-42.6},{-4.8,-44.6}}
-- Sample i: rows of two, the second one is reached over the middle aisle.
local rows={-34.2,-32.25,-29.35,-27.4}
local function show(i)
 local y=rows[(i+1)//2]
 return if i%2==1 then {{-6.6,y},{-7.9,y}} else {{-6.6,-30.8},{-10.9,-30.8},{-11.65,y}}
end
local function fromShow(i,last)
 local y=rows[(i+1)//2]
 local list=if i%2==1 then {{-6,y}} else {{-10.9,-30.8},{-6,-30.8}}
 table.insert(list,{-6,last})
 return list
end
local queues={KTill=-33.8,KDesk=-29.9}
local function place(counter,n) return {-.85-.9*(n-1),queues[counter]} end
local function join(...)
 local all={}
 for _,list in {...} do for _,p in list do table.insert(all,p) end end
 return all
end
-- Figures without an account, a few looks shared by all plots.
local looks={{"F2C9A5","E2574C","3B4A5A"},{"8D5A3B","4CAF7A","2E3640"},{"D7A47C","F0B93A","4A5D78"},{"C68B62","8A63C9","32404E"},{"F0D0B4","3FA3C8","5B4636"},{"6F4630","EDE6D6","2B3A55"}}
local figures={}
-- Loaded before the first customer: building a figure yields and must not hold the game loop.
task.spawn(function()
 for n=1,#looks do
  local d=Instance.new("HumanoidDescription")
  local skin,shirt,trousers=Color3.fromHex(looks[n][1]),Color3.fromHex(looks[n][2]),Color3.fromHex(looks[n][3])
  d.HeadColor=skin d.LeftArmColor=skin d.RightArmColor=skin d.TorsoColor=shirt d.LeftLegColor=trousers d.RightLegColor=trousers
  local ok,model=pcall(function() return players:CreateHumanoidModelFromDescription(d,Enum.HumanoidRigType.R15) end)
  if ok and model then table.insert(figures,model) end
 end
end)
local function pose(s,g)
 g.root.CFrame=s.plot:GetPivot()*CFrame.new((g.x+BY[1])/.28,FLOOR/.28+g.rise,-(g.y+BY[2])/.28)*CFrame.Angles(0,g.turn or 0,0)
end
local function go(s,g,points,turn,now)
 local text,length={("%.2f,%.2f"):format(g.x+BY[1],g.y+BY[2])},0
 local x,y=g.x,g.y
 for _,p in points do
  length+=math.sqrt((p[1]-x)^2+(p[2]-y)^2)
  x,y=p[1],p[2]
  table.insert(text,("%.2f,%.2f"):format(x+BY[1],y+BY[2]))
 end
 g.x,g.y,g.turn=x,y,turn
 g.arrive=now+length/SPEED
 g.model:SetAttribute("Walk",("%.3f;%.2f;"):format(workspace:GetServerTimeNow(),SPEED)..table.concat(text,";"))
end
-- Thought bubble: picture and a coloured edge, no words, everybody may see it.
local function think(g,picture,good)
 local old=g.model:FindFirstChild("Bubble")
 if old then old:Destroy() end
 if not picture then return end
 local gui=Instance.new("BillboardGui")
 gui.Name="Bubble" gui.Size=UDim2.fromScale(3.2,3.2) gui.StudsOffset=Vector3.new(0,4.2,0) gui.MaxDistance=110 gui.LightInfluence=0
 gui.Adornee=g.root
 local back=Instance.new("Frame",gui)
 back.Size=UDim2.fromScale(.9,.9) back.Position=UDim2.fromScale(.05,.05) back.BackgroundColor3=Color3.fromHex("FFFCF1") back.BorderSizePixel=0
 Instance.new("UICorner",back).CornerRadius=UDim.new(.5,0)
 local edge=Instance.new("UIStroke",back)
 edge.Thickness=4 edge.Color=Color3.fromHex(if good then "19B877" else "E2574C")
 local image=Instance.new("ImageLabel",back)
 image.BackgroundTransparency=1 image.Size=UDim2.fromScale(.72,.72) image.Position=UDim2.fromScale(.14,.14)
 Icons.apply(image,picture)
 gui.Parent=g.model
end
local function spawnGuest(s,now)
 local built={}
 for i in M.shows do if s.data.built["KShow"..i] then table.insert(built,i) end end
 if #figures==0 or #built==0 then return end
 local model=figures[random:NextInteger(1,#figures)]:Clone()
 s.guestCount=(s.guestCount or 0)+1
 local root,hum=Crew.clean(model,true)
 model.Name="Guest"..s.guestCount
 model:SetAttribute("Station",model.Name)
 model.ModelStreamingMode=Enum.ModelStreamingMode.Atomic
 model.PrimaryPart=root
 local g={model=model,root=root,rise=hum.HipHeight+root.Size.Y*.5,show=built[random:NextInteger(1,#built)],state="in",x=arrive[1][1],y=arrive[1][2]}
 model:SetAttribute("Rise",FLOOR/.28+g.rise)
 pose(s,g)
 model.Parent=s.folder
 table.insert(s.guests,g)
 go(s,g,join(arrive,show(g.show)),WEST,now)
end
local function away(s,g,points,now)
 g.state="out" g.slot=nil
 g.model:SetAttribute("Leaving",true)
 go(s,g,join(points,leave),nil,now)
end
local function queue(s,g,counter,points,now)
 g.state=counter g.slot=nil g.called=nil g.patience=nil
 s.queue[counter]=s.queue[counter] or {}
 table.insert(s.queue[counter],g)
 g.lead=points
end
local function dequeue(s,g)
 local list=s.queue[g.state]
 local i=list and table.find(list,g)
 if i then table.remove(list,i) end
end
-- One tick of all customers of an owner. True when goods, money or a counter changed.
local function guests(s,now)
 local d=s.data
 local changed=false
 if M.marketOpen(d) and now>=(s.nextGuest or 0) then
  s.nextGuest=now+EVERY
  if #s.guests<MOST then spawnGuest(s,now) end
 end
 for i=#s.guests,1,-1 do
  local g=s.guests[i]
  if g.arrive then
   if now<g.arrive then continue end
   g.arrive=nil
   g.model:SetAttribute("Walk",nil)
   pose(s,g)
   g.wait=now+(if g.state=="in" then LOOK else 0)
  end
  if g.state=="in" then
   if now<g.wait then continue end
   local kind=M.shows[g.show]
   local what,stage,price=M.marketDecide(d,g.show,random:NextInteger(0,99))
   if what=="Buy" then
    g.stage=stage g.price=price
    think(g,kind.."Carton",true) if kind=="Stool" then think(g,"Carton",true) end
    queue(s,g,"KTill",fromShow(g.show,-33.8),now)
   else
    think(g,if what=="Price" then "Coin" else "HallShelf",false)
    g.state="shrug" g.wait=now+LOOK
   end
  elseif g.state=="shrug" then
   if now>=g.wait then away(s,g,fromShow(g.show,-33.9),now) end
  elseif g.state=="out" then
   g.model:Destroy()
   table.remove(s.guests,i)
  else
   local counter=g.state
   local n=table.find(s.queue[counter],g)
   if g.slot~=n then
    g.slot=n
    local lead=g.lead or {}
    g.lead=nil
    go(s,g,join(lead,{place(counter,n)}),EAST,now)
    continue
   end
   if n>1 then continue end
   if not g.called then
    think(g) M.marketCall(d,counter,g.stage,g.price)
    g.called=true g.serve=now+SERVE g.patience=now+PATIENCE changed=true
    continue
   end
   if d.waiting[counter] then
    -- The staff serves by itself, without staff the owner has to come.
    local staff=M.hired(d,if counter=="KTill" then "Cashier" else "Handout")
    if staff and now>=g.serve then
     local ok,_,paid=M.act(d,s.owner,if counter=="KTill" then "MarketPay" else "MarketHand",now)
     changed=ok or changed
     -- The game script announces a masterpiece of the cashier.
     if ok and paid and d.found then s.masterPaid=paid d.found=nil end
    end
    if d.waiting[counter] then
     if now<g.patience then continue end
     M.marketCall(d,counter,nil)
     changed=true
     if counter=="KTill" then
      -- Nobody came: no money, the goods are free again.
      M.marketCancel(d,g.stage)
      think(g,"Cashier",false)
      dequeue(s,g)
      away(s,g,{{-.85,-32.3},{-4.6,-32.3},{-5.4,-33.2}},now)
      continue
     end
    end
   end
   dequeue(s,g)
   if counter=="KTill" then queue(s,g,"KDesk",{{-.85,-32.3},{-4.45,-32.3},{-4.45,-29.9}},now)
   else
    -- The bought carton goes along. It left the shelf with the payment.
    V.carton(s,g.stage,g.root,g.model)
    away(s,g,{{-.85,-31},{-4.6,-31},{-5.4,-32.2}},now)
   end
  end
 end
 return changed
end

-- Trucks. Rows of time, x, y and heading, the heading always belongs to the cab.
local PARK={46.4,-26,0} -- between the storage and the flower beds
local function line(list,x,y,a) table.insert(list,{x,y,a}) end
-- Quarter turn from the last point to x, y. first says whether the truck leaves along x or along y.
local function bend(list,x,y,a)
 local from=list[#list]
 local alongY=math.abs(math.sin(from[3]))<.5
 for i=1,6 do
  local t=i/6*math.pi/2
  local u,v=math.sin(t),1-math.cos(t)
  if not alongY then u,v=v,u end
  line(list,from[1]+(x-from[1])*(if alongY then v else u),from[2]+(y-from[2])*(if alongY then u else v),from[3]+(a-from[3])*i/6)
 end
end
-- From the end of the driveway to dock 1. The driveway is straight on all six yards.
-- START is where the trucks of all yards come into sight, in front of the shortest driveway.
local START=-62
local function toDock()
 local list={{24,START,0}}
 line(list,24,-40.7,0) bend(list,17.5,-34.2,WEST)
 return list
end
local function backOut()
 local list={{17.5,-34.2,WEST}}
 bend(list,24,-40.7,0)
 return list
end
local function toRoad()
 local list=backOut()
 line(list,24,START,0)
 return list
end
local function toPark()
 local list=backOut()
 line(list,24,-43,0) bend(list,29,-38,EAST) line(list,40.4,-38,EAST) bend(list,46.4,-32,0) line(list,PARK[1],PARK[2],0)
 return list
end
local function fromPark()
 local list={PARK}
 line(list,46.4,-32,0) bend(list,40.4,-38,EAST) line(list,29,-38,EAST) bend(list,24,-43,0) line(list,24,START,0)
 return list
end
local names={Deliver="SupplyDeliver",Fetch="SupplyFetch"}
local function at(s,c,p) return s.plot:GetPivot()*CFrame.new(p[1]/.28,c.rise,-p[2]/.28)*CFrame.Angles(0,p[3],0) end
local function truck(s,way,brand)
 local rig=templates.RigSupply:Clone()
 rig.Name=names[way]
 local chassis=rig.Chassis
 local seat=chassis.CFrame:ToObjectSpace(rig.Seat.CFrame)
 for _,o in rig:GetDescendants() do
  if o:IsA("Constraint") or o:IsA("JointInstance") or o:IsA("WeldConstraint") or o:IsA("ProximityPrompt") or o:IsA("BaseScript") then o:Destroy() end
 end
 for _,o in rig:GetChildren() do
  if o==chassis or not o:IsA("BasePart") then continue end
  if not o:GetAttribute("Art") then o:Destroy() continue end
  local w=Instance.new("Weld")
  w.Part0=chassis w.Part1=o w.C0=chassis.CFrame:ToObjectSpace(o.CFrame) w.Parent=o
  o.Anchored=false o.CanCollide=false o.CanTouch=false o.CanQuery=false o.Massless=true
  if o.Name:find("^TruckPallet") then o.Transparency=1 end
  -- The hardware store drives orange, the own truck in the company colour.
  if way=="Deliver" and o.Name:find("_3855FA") then o.Name=o.Name:gsub("3855FA","E8752A") o.Color=Color3.fromHex("E8752A") end
 end
 chassis.Transparency=1 chassis.Anchored=true chassis.CanCollide=true chassis.CanTouch=false
 rig.PrimaryPart=chassis
 rig.ModelStreamingMode=Enum.ModelStreamingMode.Atomic
 local c={model=rig,root=chassis,rise=V.ASPHALT/.28+(rig:GetAttribute("Height") or 2.5)}
 rig:SetAttribute("Rise",c.rise)
 s.trucks[way]=c
 brand(s,rig)
 Crew.driver(s,function(figure)
  if s.trucks[way]~=c or not rig.Parent then figure:Destroy() return end
  local body=Crew.clean(figure,false)
  figure.Name="Driver"
  local w=Instance.new("Weld")
  w.Part0=chassis w.Part1=body w.C0=seat*CFrame.new(0,body.Size.Y*.5+.35,0) w.Parent=body
  body.CFrame=chassis.CFrame*w.C0
  figure.Parent=rig
 end)
 return c
end
-- Height of the road below both axles, in metres above the yard. Only the ground counts, a truck would hit itself at the start.
local ground=RaycastParams.new()
ground.FilterType=Enum.RaycastFilterType.Include
ground.FilterDescendantsInstances={workspace.WerkstueckWM02.WMGround}
local function level(s,x,y,last)
 local r=workspace:Raycast(s.plot:GetPivot()*Vector3.new(x/.28,20,-y/.28),Vector3.new(0,-60,0),ground)
 return if r then s.plot:GetPivot():PointToObjectSpace(r.Position).Y*.28 else last
end
local AXLE=3
local function drive(s,c,corners,seconds)
 -- Long stretches in short steps, so the truck follows the slope of the road.
 local list={corners[1]}
 for i=2,#corners do
  local a,b=corners[i-1],corners[i]
  local n=math.max(math.ceil(math.sqrt((b[1]-a[1])^2+(b[2]-a[2])^2)/3),1)
  for k=1,n do table.insert(list,{a[1]+(b[1]-a[1])*k/n,a[2]+(b[2]-a[2])*k/n,a[3]+(b[3]-a[3])*k/n}) end
 end
 -- Slow start, slow end, same speed along the way.
 local length,sum=0,{0}
 for i=2,#list do length+=math.sqrt((list[i][1]-list[i-1][1])^2+(list[i][2]-list[i-1][2])^2) sum[i]=length end
 -- It rests for a moment where it changes between forwards and backwards.
 local legs,from={},1
 local function way(i) local a,b=list[i],list[i+1] return -(b[1]-a[1])*math.sin(a[3])+(b[2]-a[2])*math.cos(a[3]) end
 for i=2,#list-1 do
  if way(i-1)*way(i)<-.01 then table.insert(legs,{from,i}) from=i end
 end
 table.insert(legs,{from,#list})
 local text={}
 local front,back=0,0
 local leg=1
 for i,p in list do
  while i>legs[leg][2] do leg+=1 end
  local first,last=sum[legs[leg][1]],sum[legs[leg][2]]
  local u=(sum[i]-first)/math.max(last-first,.01)
  local t=if u<.5 then math.sqrt(u/2) else 1-math.sqrt((1-u)/2)
  t=((t+u)*.5*(last-first)+first)/length
  local dx,dy=-math.sin(p[3])*AXLE,math.cos(p[3])*AXLE
  front=level(s,p[1]+dx,p[2]+dy,front) back=level(s,p[1]-dx,p[2]-dy,back)
  table.insert(text,("%.2f,%.3f,%.3f,%.4f,%.3f,%.4f"):format(t*seconds,p[1],p[2],p[3],(front+back)*.5,math.atan((front-back)/AXLE*.5)))
 end
 c.model:SetAttribute("Path",("%.3f;"):format(workspace:GetServerTimeNow())..table.concat(text,";"))
 c.root.CFrame=at(s,c,list[#list])
end
local TRIP=9
-- True when a truck came or went, so that its load is drawn again.
local function trucks(s,now,brand)
 local changed=false
 for way in names do
  local t=s.data.trips[way]
  local c=s.trucks[way]
  local state=t and t.state or "home"
  if state=="wait" then state="way" end
  if c and c.gone and now>=c.gone then c.model:Destroy() s.trucks[way]=nil c=nil changed=true end
  if way=="Fetch" and state=="home" and s.data.built.DriverTruck and not c then
   c=truck(s,way,brand) c.state="home"
   c.root.CFrame=at(s,c,PARK)
   c.model.Parent=s.folder
   changed=true
  end
  if state==(c and c.state) or c and c.gone and state=="way" then continue end
  if state=="way" then
   if c then c.state="way" c.gone=now+TRIP+1 drive(s,c,fromPark(),TRIP+1) end
  elseif state=="come" then
   if c then c.model:Destroy() end
   c=truck(s,way,brand) c.state=state
   c.root.CFrame=at(s,c,toDock()[1])
   c.model.Parent=s.folder
   drive(s,c,toDock(),TRIP)
   changed=true
  elseif state=="dock" then
   if not c then c=truck(s,way,brand) c.root.CFrame=at(s,c,{17.5,-34.2,WEST}) c.model.Parent=s.folder end
   c.state=state changed=true
  elseif state=="leave" and c then
   c.state=state
   drive(s,c,if way=="Fetch" then toPark() else toRoad(),TRIP)
  elseif state=="home" and c then
   if way=="Deliver" then c.gone=now else c.state=state c.root.CFrame=at(s,c,PARK) end
  end
 end
 return changed
end
function R.clear(s)
 s.guests={} s.queue={} s.trucks={} s.nextGuest=nil
end
-- clear: nothing stands at dock 1.
function R.step(s,now,clear,brand)
 local moved=M.tripStep(s.data,now,clear)
 moved=trucks(s,now,brand) or moved
 return guests(s,now) or moved
end
return R

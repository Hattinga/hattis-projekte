-- R2-01 and R3-01 forklifts. The economy decides which pallet moves next, this module times the way and carries the step out when the
-- pallet stands. Clients drive the model along the timetable (OP01Motion). Goods stay booked at their old place until then,
-- so a truck that leaves or a player who takes something loses nothing.
local M=require(script.Parent.Economy)
local V=require(script.Parent.Quad)
local Crew=require(script.Parent.Crew)
local Yard=require(game.ReplicatedFirst.WMYard)
local templates=game.ServerStorage.WM02Templates
local L={}
-- Metres and radians on the plot, heading 0 is north (+y), a quarter turn is west. From assets/opus/r2vehicles.
local LOAD=2.09       -- middle of the pallet in front of the origin
local GRAB=.03        -- the fork touches the pallet this far above its underside
local WEST,EAST=math.pi/2,-math.pi/2
-- way: corners from a place to the aisles, the first one straight behind the forklift. Two ways share their last corners.
local LANE=42.4       -- second hall: aisle between rack and truck
local ROAD=1.5        -- third hall: loading road beside the infeeds
local GATE,AISLE=Yard.at(14.2,-20.5) -- gate and middle of the central storage
local CROSS=-12.3     -- road between the fourth hall and the storage
local _,DOCK=Yard.at(17.5,-29.8) -- in front of the docks
local function hallWay(y) return {{ROAD,y},{ROAD,CROSS},{GATE,CROSS},{GATE,AISLE}} end
-- Fourth hall: in front of it to the lane beside the truck, turning point from assets/opus/hall4.
local EDGE=42.1
local fourth={BedIn=true,BedOut=true,DresserIn=true,DresserOut=true}
local function eastWay(y) return {{EDGE,y},{EDGE,CROSS},{GATE,CROSS},{GATE,AISLE}} end
-- Height of the empty and of the loaded fork on the way.
local TRAVEL,LIFTED=.12,.3
local homes={}
do
 local x,y=Yard.at(39,27.2)
 homes.lift={x=x,y=y,a=WEST,home=true,h=TRAVEL,way={{LANE,y}}}
 x,y=Yard.at(19.5,-17.6)
 homes.lift2={x=x,y=y,a=math.pi,home=true,h=TRAVEL,way={{x,AISLE}}}
end
local FLOOR=.02
-- The truck counts as parked from this distance and is then set exactly into its place.
local NEAR,TURN=2.2,math.rad(30)
-- The big truck of the owner in a place, set exactly into it. Both directions work, the second value is true for the other one.
local function parked(s,spot)
 local rig=s.rigs.TruckBig
 if not rig or rig.Seat.Occupant or not rig.Chassis.Anchored then return false end
 local behind=CFrame.new(0,0,rig:GetAttribute("Behind"))
 local place=V.place(s.plot,"TruckBig",rig,spot)*behind
 local bed=V.bed(rig).CFrame
 if bed.LookVector:Dot(rig.Chassis.CFrame.LookVector)<math.cos(TURN) then return false end
 local rel=place:ToObjectSpace(bed)
 local _,yaw=rel:ToOrientation()
 local back=math.abs(yaw)>math.pi/2
 local off=if back then math.pi-math.abs(yaw) else math.abs(yaw)
 if math.sqrt(rel.X^2+rel.Z^2)*.28>NEAR or math.abs(rel.Y)>6 or off>TURN then return false end
 if math.abs(rel.X)+math.abs(rel.Z)>.05 or math.abs(rel.Y)>.6 then
  V.put(rig,place*CFrame.Angles(0,if back then math.pi else 0,0)*behind:Inverse())
 end
 return true,back
end
-- True when the big truck stands at the rack of the second hall.
function L.docked(s) return parked(s,V.park.TruckBig) end
-- Number of the dock with the big truck.
function L.dock(s)
 for i,spot in V.docks do
  if s.data.built["Dock"..i] then
   local ok,back=parked(s,spot)
   if ok then return i,back end
  end
 end
end
-- What tells the two forklifts apart: at is the place of the truck, false or nil without one.
local kinds={
 lift={at=L.docked,plan=M.liftPlan,act=M.liftAct},
 lift2={at=L.dock,plan=M.storePlan,act=M.storeAct}
}
-- Where a forklift stands with its fork under a pallet, and the height of the pallet's underside. The long side of a
-- pallet lies along the fork everywhere, also on the trucks: nothing turns on the fork.
local function dock(place,n,at,back)
 if place=="TruckBig" or M.trucks[place] then
  local supply=M.trucks[place]
  if supply then at,back=1,false end
  local along=(if back then 1 else -1)*(if supply then V.supplyPallets else V.bigPallets)[n]
  if type(at)=="number" then
   local spot=V.docks[at]
   local gate=spot[4]
   local x=(if supply then gate else spot[1])-along
   return {x=x,y=spot[2]+LOAD,a=math.pi,z=if supply then V.SUPPLY_PALLET else V.BIG_PALLET,way=if math.abs(x-gate)<1 then {{x,AISLE}} else {{x,DOCK},{gate,DOCK},{gate,AISLE}}}
  end
  local spot=V.park.TruckBig
  local y=spot[2]+along
  return {x=spot[1]-LOAD,y=y,a=EAST,z=V.BIG_PALLET,way={{LANE,y}}}
 end
 local stack=V.stacks[place]
 local x,y=Yard.at(stack.at[n][1],stack.at[n][2])
 local z=stack.at[n][3] or stack.z
 if place=="Store" then
  local north=y>AISLE
  return {x=x,y=y+(if north then -LOAD else LOAD),a=if north then 0 else math.pi,z=z,way={{x,AISLE}}}
 end
 return {x=x+LOAD,y=y,a=WEST,z=z,way=if fourth[place] then eastWay(y) elseif x>20 then {{LANE,y}} else hallWay(y)}
end
-- Any truck that moves on the lane beside the fourth hall. A turning forklift needs that room.
local lane={}
local function busy(s)
 local pivot=s.plot:GetPivot()
 for _,rig in s.rigs do
  local at=pivot:PointToObjectSpace(V.bed(rig).Position)*.28
  local last=lane[rig]
  lane[rig]=rig.Chassis.Position
  if at.X>40 and at.X<47 and at.Z+Yard.shift.East[2]<16 and at.Z+Yard.shift.East[2]>-14 and last and (last-rig.Chassis.Position).Magnitude>.4 then return true end
 end
 return false
end
setmetatable(lane,{__mode="k"})
-- Corners between two places: both ways without the corners they share.
local function route(a,b)
 local i,j=#a,#b
 while i>1 and j>1 and a[i][1]==b[j][1] and a[i][2]==b[j][2] do i-=1 j-=1 end
 local list={}
 for k=1,i do table.insert(list,a[k]) end
 for k=j,1,-1 do table.insert(list,b[k]) end
 return list
end
local function frame(s,at)
 return s.plot:GetPivot()*CFrame.new(at.x/.28,FLOOR/.28,-at.y/.28)*CFrame.Angles(0,at.a,0)
end
local function settle(s,c)
 local at=c.at
 c.root.CFrame=frame(s,at)
 c.fork.C0=CFrame.new(0,at.h/.28,0)
 if c.mast then c.mast.C0=CFrame.new(0,at.h/.28*.5,0) end
end
-- A forklift steers with the rear wheels, so the middle of the front axle follows the way and the tail swings out.
local AXLE=.62        -- front axle in front of the origin
local LEAD=1.25       -- straight in front of a pallet, until the fork is out of it
local BEND=1.3        -- largest radius of a corner
local SPIN=1.25       -- radians per second in a corner
local function unit(x,y) local l=math.sqrt(x*x+y*y) return {x/l,y/l},l end
-- Poses of the front axle between two places: {x, y, heading, 1 forward or -1 back, radius or nil}, a hand's width apart. Out of a
-- place it goes backwards and in a bend until it looks along the aisle, then forwards through the corners. first and last
-- are the poses where the straight stretches at the places end and begin.
local function trace(from,to,points)
 local function look(a) return {-math.sin(a),math.cos(a)} end
 local ends={{from,look(from.a)},{to,look(to.a)}}
 local list={{from.x,from.y}}
 for _,p in points do
  local q=list[#list]
  if math.abs(p[1]-q[1])+math.abs(p[2]-q[2])>.05 then table.insert(list,p) end
 end
 table.insert(list,{to.x,to.y})
 local legs={}
 for k=2,#list do
  local u,l=unit(list[k][1]-list[k-1][1],list[k][2]-list[k-1][2])
  local e=if k==2 then ends[1] elseif k==#list then ends[2] else nil
  table.insert(legs,{u=u,l=l,m=if e and e[2][1]*u[1]+e[2][2]*u[2]<0 then -1 else 1})
 end
 -- From one side of an aisle straight to the other one: a turn in three moves.
 for k=#legs,2,-1 do
  local a,b=legs[k-1],legs[k]
  if a.m~=b.m and a.u[1]*b.u[1]+a.u[2]*b.u[2]>.9 then
   table.insert(legs,k,{u={math.abs(a.u[2]),math.abs(a.u[1])},l=0,m=1})
   table.insert(list,k,list[k])
  end
 end
 -- The way of the axle is longer or shorter than the one of the origin.
 legs[1].l-=AXLE*legs[1].m
 legs[#legs].l+=AXLE*legs[#legs].m
 local free={if from.home then 0 else LEAD,if to.home then 0 else LEAD}
 local size={}
 for k=1,#legs-1 do
  local a,b=legs[k],legs[k+1]
  size[k]=if math.abs(a.u[1]*b.u[1]+a.u[2]*b.u[2])>.9 then 0 else BEND
 end
 for _=1,30 do
  for k,leg in legs do
   local room=leg.l-(if k==1 then free[1] else 0)-(if k==#legs then free[2] else 0)
   local need=0
   -- Where the direction changes, the bend lies beyond the corner and makes the forward leg longer.
   local before,after=k>1 and size[k-1] or 0,size[k] or 0
   if k>1 and legs[k-1].m<leg.m then room+=before before=0 end
   if legs[k+1] and leg.m>legs[k+1].m then room+=after after=0 end
   need=before+after
   if need>room then
    local f=math.max(room,.05)/need
    if before>0 then size[k-1]*=f end
    if after>0 then size[k]*=f end
   end
  end
 end
 local poses,first,last={},1,nil
 local heading=from.a
 local function add(x,y,m,r) table.insert(poses,{x,y,heading,m,r}) end
 local function line(x,y,m)
  local p=poses[#poses]
  local l=math.sqrt((x-p[1])^2+(y-p[2])^2)
  local n=math.max(1,math.ceil(l/.15))
  if l>.001 then for i=1,n do add(p[1]+(x-p[1])*i/n,p[2]+(y-p[2])*i/n,m) end end
 end
 local nose=ends[1][2]
 add(from.x+nose[1]*AXLE,from.y+nose[2]*AXLE,legs[1].m)
 if free[1]>0 then line(poses[1][1]+legs[1].u[1]*LEAD,poses[1][2]+legs[1].u[2]*LEAD,legs[1].m) first=#poses end
 for k,r in size do
  local a,b=legs[k],legs[k+1]
  local at=list[k+1]
  if r==0 then line(at[1],at[2],a.m) continue end
  -- Direction of travel into and out of the bend.
  local m=if a.m<b.m or a.m>b.m then -1 else a.m
  local i,o=a.u,b.u
  if a.m<b.m then o={-b.u[1],-b.u[2]} elseif a.m>b.m then i={-a.u[1],-a.u[2]} end
  local x,y=at[1]-i[1]*r,at[2]-i[2]*r
  line(x,y,a.m)
  local side=i[1]*o[2]-i[2]*o[1] -- 1 to the left
  local start=heading
  local n=math.max(4,math.ceil(r*math.pi/2/.12))
  for q=1,n do
   local w=q/n*math.pi/2
   heading=start+side*w
   add(x+(i[1]*math.sin(w)+o[1]*(1-math.cos(w)))*r,y+(i[2]*math.sin(w)+o[2]*(1-math.cos(w)))*r,m,r)
  end
 end
 local leg=legs[#legs]
 local stop=ends[2][2]
 local x,y=to.x+stop[1]*AXLE,to.y+stop[2]*AXLE
 if free[2]>0 then line(x-leg.u[1]*LEAD,y-leg.u[2]*LEAD,leg.m) last=#poses end
 line(x,y,leg.m)
 return poses,first,last or #poses
end
-- Timetable from the present place to another one, as rows of time, x, y, heading and fork height, straight in between.
local function timetable(from,to,points,loaded)
 local poses,first,last=trace(from,to,points)
 local rows,t,h={},0,from.h
 local fast,pull=if loaded then 2.4 else 3.1,if loaded then 1.3 else 1.7
 local function row(p) table.insert(rows,{t,p[1]+math.sin(p[3])*AXLE,p[2]-math.cos(p[3])*AXLE,p[3],h}) end
 -- The fork alone, soft at both ends.
 local function fork(p,high,rate)
  local low,way=h,high-h
  if math.abs(way)<.002 then return end
  local seconds=math.max(math.abs(way)/rate,.2)
  local begin=t
  for i=1,5 do local q=i/5 t=begin+seconds*q h=low+way*q*q*(3-2*q) row(p) end
 end
 -- Drives from pose i to j with rest at both ends and wherever the direction changes. The fork may move to low meanwhile.
 local function drive(i,j,low)
  if j<=i then return end
  local v,way={},{}
  for k=i,j do
   local p,q=poses[k],poses[k+1]
   v[k]=if p[4]<0 then math.min(fast,1.6) else fast
   local r=p[5] or q and q[5]
   if r then v[k]=math.min(v[k],SPIN*r) end
   if k==i or k==j or q[4]~=p[4] then v[k]=0 end
   if k<j then way[k]=math.sqrt((q[1]-p[1])^2+(q[2]-p[2])^2) end
  end
  for k=i+1,j do v[k]=math.min(v[k],math.sqrt(v[k-1]^2+2*pull*way[k-1])) end
  for k=j-1,i,-1 do v[k]=math.min(v[k],math.sqrt(v[k+1]^2+2*pull*way[k])) end
  for k=i+1,j do
   local seconds=2*way[k-1]/math.max(v[k-1]+v[k],.05)
   if v[k-1]+v[k]==0 then seconds=2*math.sqrt(way[k-1]/pull) end
   t+=seconds
   if low then h+=math.clamp(low-h,-.9*seconds,.9*seconds) end
   row(poses[k])
  end
 end
 local carry=if loaded then LIFTED else TRAVEL
 row(poses[1])
 if not from.home then
  if loaded then fork(poses[1],h+.12,.35) else fork(poses[1],h-GRAB,.2) end
  -- Never down through the pallet: out first when the fork has to sink.
  if h-carry>.1 then drive(1,first) fork(poses[first],carry,.9) else first=1 end
 end
 drive(first,last,carry)
 if not to.home then
  fork(poses[last],to.z+(if loaded then GRAB+.12 else 0),.9)
  drive(last,#poses)
  fork(poses[#poses],to.z+GRAB,.4)
 end
 -- Rows on the straight line between their neighbours say nothing new.
 local short,k={rows[1]},1
 while k<#rows do
  local n=k+1
  while n<#rows and n-k<40 do
   local a,b,fine=rows[k],rows[n+1],true
   for i=k+1,n do
    local q=(rows[i][1]-a[1])/math.max(b[1]-a[1],.001)
    for c,most in {[2]=.012,[3]=.012,[4]=.012,[5]=.006} do if math.abs(a[c]+(b[c]-a[c])*q-rows[i][c])>most then fine=false end end
   end
   if not fine then break end
   n+=1
  end
  table.insert(short,rows[n]) k=n
 end
 return short,t
end
local function go(s,c,to,now)
 local rows,t=timetable(c.at,to,route(c.way,to.way),c.load~=nil)
 local text={}
 for i,r in rows do text[i]=("%.2f,%.3f,%.3f,%.4f,%.3f"):format(table.unpack(r)) end
 local last=rows[#rows]
 c.at={x=to.x,y=to.y,a=to.a,h=last[5],home=to.home}
 c.docked=not to.home
 c.way=to.way
 c.arrive=now+t
 c.model:SetAttribute("Path",("%.3f;"):format(workspace:GetServerTimeNow())..table.concat(text,";"))
end
-- For wm02-test-lift.
L.dockAt,L.homes=dock,homes
function L.path(from,to,loaded) return timetable(from,to,route(from.way,to.way),loaded) end
function L.hire(s,id)
 local kind=if id=="Lift2" then "lift2" else "lift"
 local home=homes[kind]
 local model=templates.Lift:Clone()
 model.Name=id
 local root=model.Root
 local c={model=model,root=root,fork=model.Fork.Joint,holder=model.Holder,
  mast=model:FindFirstChild("Mast") and model.Mast.Joint,kind=kind,way=home.way,at=table.clone(home)}
 s[kind]=c
 settle(s,c)
 model.Parent=s.folder
 Crew.driver(s,function(figure)
  if s[kind]~=c or not model.Parent then figure:Destroy() return end
  local body=Crew.clean(figure,false)
  figure.Name="Driver"
  local w=Instance.new("Weld")
  w.Part0=root w.Part1=body w.C0=CFrame.new(model:GetAttribute("Seat")+Vector3.new(0,body.Size.Y*.5+.35,0)) w.Parent=body
  body.CFrame=root.CFrame*w.C0
  figure.Parent=model
 end)
 return c
end
-- Until when a forklift may stand at the big truck: its wall stays open that long.
local function near(c,place,now)
 if place=="TruckBig" then c.near=math.huge elseif c.near==math.huge then c.near=now+4 end
end
-- One tick. True when goods moved or have to be drawn somewhere else.
local function tick(s,c,now)
 local kind=kinds[c.kind]
 local docked,back=kind.at(s)
 local plan=c.plan
 -- The truck drives off below the fork: the goods stay on it.
 if plan and c.arrive and (plan.from=="TruckBig" or plan.to=="TruckBig") and (not docked or back~=c.back or docked~=c.place) and c.phase~="home" then
  c.void=true
  if c.load and plan.from=="TruckBig" then c.load=nil return true end
 end
 if c.arrive then
  if now<c.arrive then return false end
  c.arrive=nil
  settle(s,c)
  c.model:SetAttribute("Path",nil)
  local phase,void=c.phase,c.void
  c.phase=nil c.void=nil
  if phase=="pick" and not void then
   local load=M.liftLoad(s.data,plan)
   if next(load) then
    c.load=load c.phase="drop"
    near(c,plan.to,now)
    V.display(s)
    go(s,c,dock(plan.to,plan.b,docked,back),now)
    return true
   end
  elseif phase=="drop" then
   if not void then kind.act(s.data,plan,docked) end
   c.load=nil c.plan=nil
   return true
  end
  c.plan=nil
 end
 plan=kind.plan(s.data,docked)
 if plan and (fourth[plan.from] or fourth[plan.to]) and busy(s) then return false end
 if plan then
  c.plan=plan c.back=back c.place=docked c.phase="pick"
  near(c,plan.from,now)
  go(s,c,dock(plan.from,plan.a,docked,back),now)
 elseif c.docked then
  -- A short rest at the last place, then home.
  c.idle=c.idle or now+4
  if now>c.idle then c.idle=nil c.phase="home" near(c,nil,now) go(s,c,homes[c.kind],now) end
  return false
 end
 c.idle=nil
 return false
end
function L.step(s,now)
 local moved=false
 local fork=false
 for kind in kinds do
  local c=s[kind]
  if c then
   moved=tick(s,c,now) or moved
   if c.near and now<c.near then fork=true end
  end
 end
 if s.rigs.TruckBig then s.rigs.TruckBig:SetAttribute("Fork",fork) end
 return moved
end
return L

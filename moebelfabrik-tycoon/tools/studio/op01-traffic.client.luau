-- OP-01 traffic. Local cars on a closed loop through the village, right-hand lanes.
-- Lane points come from the child module Lanes: {[1]={Vector3,...},[2]={...}}, evenly spaced, in driving order.
local run=game:GetService("RunService")
local players=game:GetService("Players")
local world=workspace:WaitForChild("WerkstueckWM02",60)
local models=game.ReplicatedStorage:WaitForChild("OPCars",60)
if not world or not models then return end
local lanes=require(script:WaitForChild("Lanes"))
local M=.28
local PER_LANE=5
local SHOW=620 -- studs from the camera
local TOP=9.5/M
local paint={Hatch={"D8483B","3E7CB1","E9B44C"},Wagon={"3B8F84","5B6C8F","B8BDC2"},Van={"F5F1E6","E3A03B","F5F1E6"}}
local body={Hatch="D8483B",Wagon="3B8F84",Van="F5F1E6"}
local kinds={"Hatch","Wagon","Van","Hatch","Wagon"}
local FLIP=CFrame.Angles(0,math.pi,0) -- the models face +Z

for _,lane in lanes do
 lane.count=#lane
 local sum=0
 for i=1,lane.count do sum+=(lane[i%lane.count+1]-lane[i]).Magnitude end
 lane.step=sum/lane.count lane.length=sum
end
local function at(lane,s)
 local f=(s/lane.step)%lane.count
 local i=math.floor(f)
 -- A curve through the points, so nothing turns with a jerk at them.
 local a,b,c,d,t=lane[(i-1)%lane.count+1],lane[i+1],lane[(i+1)%lane.count+1],lane[(i+2)%lane.count+1],f-i
 return b+(c-a)*(.5*t)+(a*2-b*5+c*4-d)*(.5*t*t)+(b*3-a-c*3+d)*(.5*t*t*t)
end

local cars={}
local function build(lane,index,offset)
 local kind=kinds[(index+offset-1)%#kinds+1]
 local model=models:FindFirstChild(kind):Clone()
 local car={lane=lane,s=lane.length*(index-1)/PER_LANE+offset*40,v=0,goal=TOP,spin=0,parts={},rests={},model=model}
 local color=Color3.fromHex(paint[kind][(index+offset)%3+1])
 for _,o in model:GetChildren() do
  if not o:IsA("BasePart") then continue end
  if o.Name==kind.."_Body_"..body[kind] then o.Color=color end
  local wheel=o.Name:match("_Wheel") or o.Name:match("_Rim")
  table.insert(car.parts,o)
  table.insert(car.rests,{cf=o.CFrame,wheel=wheel~=nil,front=o.Name:find("F[LR]_")~=nil})
  if o.Name:find("_WheelFL") then car.radius=o.Position.Y car.front=math.abs(o.Position.Z) end
  if o.Name:find("_WheelRL") then car.rear=math.abs(o.Position.Z) end
 end
 local size=model:GetExtentsSize()
 car.half=size.Z/2
 local hull=Instance.new("Part")
 hull.Name="CarHull" hull.Transparency=1 hull.Anchored=true hull.CastShadow=false
 hull.CanTouch=false hull.CanQuery=false hull.CanCollide=true
 hull.Size=Vector3.new(size.X*.86,size.Y*.8,size.Z)
 hull.Parent=model
 car.hull=hull
 table.insert(car.parts,hull)
 table.insert(car.rests,{cf=CFrame.new(0,size.Y*.55,0)})
 table.insert(cars,car)
end
for n,lane in lanes do for i=1,PER_LANE do build(lane,i,n-1) end end

-- Half the length in metres without the ends. Long vehicles are a row of points.
local long={Quad=0,Pickup=1.5,Van=1.7,Truck=2.8,TruckBig=1.8}
-- Everything a car has to stop for: people and vehicles, parked or driven.
local function obstacles()
 local list={}
 for _,p in players:GetPlayers() do
  local root=p.Character and p.Character:FindFirstChild("HumanoidRootPart")
  if root then table.insert(list,{root.Position,1.5/M}) end
 end
 for _,name in {"West","Heide","Hang","Au","Muehle","Sued"} do
  local plot=world:FindFirstChild(name)
  local yard=plot and plot:FindFirstChild("Business")
  for name,half in long do
   local rig=yard and yard:FindFirstChild(name)
   local chassis=rig and rig:FindFirstChild("Chassis")
   if not chassis then continue end
   if half==0 then table.insert(list,{chassis.Position,2.3/M}) continue end
   -- The points of a trailer follow its own direction.
   local trailer=rig:FindFirstChild("Trailer")
   local bed=trailer and trailer:FindFirstChild("Bed")
   if bed then for i=-1,1 do table.insert(list,{(bed.CFrame*CFrame.new(0,0,i*3/M)).Position,1.6/M}) end half=1.8 end
   for i=-1,1 do table.insert(list,{(chassis.CFrame*CFrame.new(0,0,i*half/M)).Position,1.6/M}) end
  end
 end
 return list
end
local function think()
 local blocked=obstacles()
 for _,c in cars do
  -- Slow down for bends, measured over the next eight metres.
  local a=(at(c.lane,c.s+3/M)-at(c.lane,c.s)).Unit
  local b=(at(c.lane,c.s+11/M)-at(c.lane,c.s+8/M)).Unit
  local goal=TOP*math.clamp(1.12-1.1*a:Angle(b),.32,1)
  local room=math.huge
  for _,other in cars do
   if other~=c and other.lane==c.lane then
    local gap=(other.s-c.s)%c.lane.length-other.half-c.half
    if gap>-c.half and gap<20/M then room=math.min(room,gap) end
   end
  end
  local nose=at(c.lane,c.s)
  for _,o in blocked do
   if (o[1]-nose).Magnitude>28/M then continue end
   for d=-3,16 do -- starts beside the bonnet so nobody close by gets pushed
    local p=at(c.lane,c.s+c.half+d/M)
    local flat=(o[1]-p)*Vector3.new(1,0,1)
    if flat.Magnitude<o[2]+.4/M and math.abs(o[1].Y-p.Y)<4/M then room=math.min(room,d/M) break end
   end
  end
  c.goal=math.min(goal,math.max(0,(room-2.2/M)*.9))
 end
end

-- The hulls exist only on this device. A car waits for the vehicle in front of it, so one that touches it would hold it
-- for good. It gives way as soon as the driver pushes for a moment and is solid again when the vehicle is away.
local PUSH,NEAR=1.5,12/M
local pushed=0
local function giveWay()
 local hum=players.LocalPlayer.Character and players.LocalPlayer.Character:FindFirstChildOfClass("Humanoid")
 local seat=hum and hum.SeatPart
 local chassis=seat and seat:IsA("VehicleSeat") and seat.Parent:FindFirstChild("Chassis")
 local gas=chassis and (seat.Parent:GetAttribute("TestThrottle") or seat.ThrottleFloat) or 0
 pushed=if math.abs(gas)>.3 and chassis.AssemblyLinearVelocity.Magnitude<2 then pushed+.1 else 0
 for _,c in cars do
  local near=chassis and (c.hull.Position-chassis.Position).Magnitude<NEAR+c.half
  if near and pushed>PUSH then c.hull.CanCollide=false elseif not near then c.hull.CanCollide=true end
 end
end

local clock=0
run.RenderStepped:Connect(function(dt)
 dt=math.min(dt,.1)
 clock-=dt
 if clock<=0 then clock=.1 think() giveWay() end
 local eye=workspace.CurrentCamera.CFrame.Position
 local parts,frames={},{}
 for _,c in cars do
  local rate=if c.goal<c.v then 9/M else 2.6/M
  c.v+=math.clamp(c.goal-c.v,-rate*dt,rate*dt)
  c.s=(c.s+c.v*dt)%c.lane.length
  local near=(at(c.lane,c.s)-eye).Magnitude<SHOW
  if near~=(c.model.Parent~=nil) then c.model.Parent=if near then workspace else nil end
  if not near then continue end
  local front,rear=at(c.lane,c.s+c.front),at(c.lane,c.s-c.rear)
  local base=CFrame.lookAt(rear,front)*CFrame.new(0,0,-c.rear)*FLIP
  c.spin=(c.spin+c.v*dt/c.radius)%(2*math.pi)
  local ahead=base:VectorToObjectSpace(at(c.lane,c.s+c.front+1.5/M)-front)
  local steer=math.clamp(math.atan2(ahead.X,ahead.Z),-.5,.5)
  for i,o in c.parts do
   local r=c.rests[i]
   local cf=r.cf
   if r.wheel then
    cf=CFrame.new(cf.Position)*CFrame.Angles(0,if r.front then steer else 0,0)*CFrame.Angles(c.spin,0,0)*cf.Rotation
   end
   table.insert(parts,o) table.insert(frames,base*cf)
  end
 end
 if #parts>0 then workspace:BulkMoveTo(parts,frames,Enum.BulkMoveMode.FireCFrameChanged) end
end)

-- WM-02: chassis of the five vehicles, ModuleScript ReplicatedFirst.WMRigs. V.spawn builds the suspension into the clone of
-- a template, the client of the driver (WM02Drive) and the server tests run the same drive().
local R={}
-- Studs and seconds. top, back: speed forward and in reverse. pull, brake, coast: change of speed. grip: sideways
-- acceleration at full lock, front, rear: friction of the tyres. grip stays below rear*gravity, so nothing slides away.
-- Measured with wm02-test-feel against the video of Jonas (F7): full speed after about two seconds. spring: stiffness per mass (higher is harder), damp: share of critical damping, travel: way of a wheel,
-- bump: way up until the tyre meets its own body, from verify.py of assets/opus/v2-vehicles.
-- ballast: low extra mass against rolling over.
R.cars={
 Quad={top=74,back=20,pull=64,brake=78,coast=20,grip=125,front=1.2,rear=1,lock=32,spring=700,damp=.45,travel=.4,bump=.39,ballast=40},
 Pickup={top=66,back=18,pull=57,brake=66,coast=18,grip=105,front=1.1,rear=1.05,lock=35,spring=420,damp=.5,travel=.38,bump=.38,ballast=45},
 Van={top=62,back=17,pull=54,brake=60,coast=17,grip=96,front=1.1,rear=1.05,lock=35,spring=420,damp=.5,travel=.38,bump=.36,ballast=55},
 Truck={top=54,back=15,pull=34,brake=54,coast=15,grip=74,front=1.05,rear=1,lock=35,spring=260,damp=.5,travel=.5,bump=.39,ballast=75},
 TruckBig={top=50,back=13,pull=26,brake=48,coast=13,grip=60,front=1.05,rear=1,lock=35,spring=230,damp=.5,travel=.5,bump=.36,ballast=110},
}
-- The rear may slide by SLIDE degrees, within the next EASE degrees steering and engine give way.
local SLIDE,EASE=10,12
local CALM,FREE=12,math.rad(1.5) -- how fast the steering answers to a slide, and the slide it leaves alone
local DRIVER=13 -- mass of a figure, only until the real one is known
local LENGTH=1.6 -- spring at rest
local GEAR=.9 -- measured against the video of Jonas
-- Size and mass of the parts between chassis and wheel. Small light ones cannot hold the motors: the wheels spin up on
-- their own and the vehicle runs away far above its top speed.
local HUB,HUBMASS=1.4,3
local corners={"FL","FR","RL","RR"}
local up=CFrame.fromMatrix(Vector3.zero,Vector3.yAxis,Vector3.zAxis,Vector3.xAxis)
local function attach(parent,name,cf)
 local a=Instance.new("Attachment")
 a.Name=name a.CFrame=cf a.Parent=parent
 return a
end
-- Springs carry mass in the design height. com is the centre of mass seen from the chassis.
local function tune(rig,car,mass,com)
 for _,name in corners do
  local s=rig.Constraints["Spring"..name]
  local at=s:GetAttribute("Wheel")
  local share=math.clamp((.5+com.X/at.X*.5)*(.5+com.Z/at.Z*.5),.05,.7)
  s.Stiffness=mass*car.spring/4
  s.Damping=car.damp*math.sqrt(car.spring)*mass/2
  s.FreeLength=LENGTH+workspace.Gravity*share*4/car.spring
 end
end
-- Hub between chassis and each axle that slides up and down on a spring. Call it before the rig is anchored and shown.
function R.build(rig,kind)
 local car=R.cars[kind]
 local chassis,joints=rig.Chassis,rig.Constraints
 local frame=chassis.CFrame
 rig:SetAttribute("Kind",kind)
 rig:SetAttribute("Top",car.top)
 local function part(name,cf,size,mass)
  local p=Instance.new("Part")
  p.Name=name p.Size=size p.CFrame=frame*cf p.Transparency=1
  p.CanCollide=false p.CanTouch=false p.CanQuery=false p.CastShadow=false
  p.CustomPhysicalProperties=PhysicalProperties.new(mass/(size.X*size.Y*size.Z),.3,0)
  p.Parent=rig
  return p
 end
 -- The bumper of the ATV is narrower than its tyres and sits above them. Anything low or hit with a corner would touch a
 -- tyre first, which climbs up and throws the axle into the air. Smooth guards as wide as the tyres meet it before.
 if kind=="Quad" then
  for name,at in {GuardFront=Vector3.new(0,-.5,-2.6),GuardRear=Vector3.new(0,-.75,2.6)} do
   local p=part(name,CFrame.new(at),Vector3.new(4.1,1.4,2),.2)
   p.CanCollide=true p.Massless=true p.CollisionGroup="WMGuard" -- does not touch the ground, see f1-install/guard.luau
   p.CustomPhysicalProperties=PhysicalProperties.new(.01,0,0,100,100)
   local w=Instance.new("WeldConstraint")
   w.Part0=chassis w.Part1=p w.Parent=p
  end
 end
 local solid={}
 for _,p in rig:GetChildren() do
  if p:IsA("BasePart") and p.CanCollide and not p.Name:find("^Wheel") then table.insert(solid,p) end
 end
 local axle=0
 for _,name in corners do
  local wheel=rig["Wheel"..name]
  local at=frame:PointToObjectSpace(wheel.Position)
  axle=math.abs(at.Z)
  local front=name:sub(1,1)=="F"
  local joint=joints[(if front then "Steer" else "Drive")..name]
  local a=joint.Attachment0
  local place,turn=a.Position,a.CFrame.Rotation
  local hub=part("Hub"..name,CFrame.new(place),Vector3.one*HUB,HUBMASS)
  a.Parent=hub a.CFrame=turn
  local slide=Instance.new("PrismaticConstraint")
  slide.Name="Slide"..name
  slide.Attachment0=attach(chassis,slide.Name.."_A0",CFrame.new(place)*up)
  slide.Attachment1=attach(hub,slide.Name.."_A1",up)
  slide.LimitsEnabled=true slide.LowerLimit=-car.travel slide.UpperLimit=car.bump
  slide.Parent=joints
  local spring=Instance.new("SpringConstraint")
  spring.Name="Spring"..name
  spring.Attachment0=attach(chassis,spring.Name.."_A0",CFrame.new(place+Vector3.yAxis*LENGTH))
  spring.Attachment1=slide.Attachment1
  spring:SetAttribute("Wheel",at)
  spring.Parent=joints
  local radius,width=wheel.Size.Y*.5,wheel.Size.X*.5
  wheel.CustomPhysicalProperties=PhysicalProperties.new(wheel.CurrentPhysicalProperties.Density,if front then car.front else car.rear,0,100,1)
  if front then
   local knuckle=rig["Knuckle"..name]
   knuckle.Size=Vector3.one*HUB
   knuckle.CustomPhysicalProperties=PhysicalProperties.new(HUBMASS/HUB^3,.3,0)
   joints["Axle"..name].ActuatorType=Enum.ActuatorType.Motor
   joints["Axle"..name].MotorMaxTorque=0
  else joint.MotorMaxTorque=40000 end
  -- A wheel that moves up or turns in must not push against its own body.
  local lock=if front then math.sin(math.rad(car.lock)) else 0
  local side,long=width+radius*lock,radius+width*lock
  for _,p in solid do
   local d,h=frame:PointToObjectSpace(p.Position)-at,p.Size*.5
   if math.abs(d.X)<h.X+side+.1 and math.abs(d.Y)<h.Y+radius+car.travel+.1 and math.abs(d.Z)<h.Z+long+.1 then
    local n=Instance.new("NoCollisionConstraint")
    n.Part0=wheel n.Part1=p n.Parent=wheel
   end
  end
 end
 rig:SetAttribute("Base",axle*2)
 local ballast=part("Ballast",CFrame.new(0,-.785714,0),Vector3.new(1,.4,axle*2),car.ballast)
 local w=Instance.new("WeldConstraint")
 w.Part0=chassis w.Part1=ballast w.Parent=ballast
 -- Turns a vehicle back that has fallen over, off otherwise.
 local help=Instance.new("AlignOrientation")
 help.Name="Upright"
 help.Mode=Enum.OrientationAlignmentMode.OneAttachment
 help.AlignType=Enum.AlignType.PrimaryAxisParallel
 help.Attachment0=attach(chassis,"Upright_A0",up)
 help.PrimaryAxis=Vector3.yAxis
 help.Responsiveness=12 help.Enabled=false
 help.Parent=joints
 local mass=chassis.Mass+car.ballast+DRIVER
 help.MaxTorque=mass*600
 tune(rig,car,mass,Vector3.zero)
end
-- Largest steering angle at a speed, radians: full lock when slow, constant sideways force when fast.
function R.lock(rig,speed)
 local car=R.cars[rig:GetAttribute("Kind")]
 return math.min(math.rad(car.lock),math.atan(rig:GetAttribute("Base")*car.grip/math.max(speed*speed,1)))
end
local states=setmetatable({},{__mode="k"})
local function state(rig)
 local s=states[rig]
 if s then return s end
 local car=R.cars[rig:GetAttribute("Kind") or ""]
 local chassis,joints=rig:FindFirstChild("Chassis"),rig:FindFirstChild("Constraints")
 if not car or not chassis or not joints or not joints:FindFirstChild("Upright") then return end
 s={car=car,chassis=chassis,upright=joints.Upright,steer=0,slip=0,at=os.clock(),mass=0,radius=rig:GetAttribute("Radius") or 1,base=rig:GetAttribute("Base")}
 for key,name in {steerL="SteerFL",steerR="SteerFR",frontL="AxleFL",frontR="AxleFR",rearL="DriveRL",rearR="DriveRR",a="SpringFL",b="SpringFR",c="SpringRL",d="SpringRR"} do
  -- Streaming can deliver the joints before the parts they hold.
  local joint=joints:FindFirstChild(name)
  if not joint or not joint.Attachment0 or not joint.Attachment1 then return end
  s[key]=joint
 end
 s.half=math.abs(s.c:GetAttribute("Wheel").X)
 states[rig]=s
 return s
end
-- Forward a trailer follows by itself. Pushed in reverse it would fold up to the stop, so the constraint "Straight" guides it
-- to the bend it has in a steady curve of this steering angle: the way back is the same as the way there. The bend starts
-- where the trailer is and changes with the way driven, nothing swings while the truck stands.
local MAXFOLD,FOLDING=math.rad(45),.6
-- Distance from the hitch to the axle of the trailer.
local function armOf(rig)
 local hitch,axle=rig.Constraints:FindFirstChild("Hitch"),rig.Constraints:FindFirstChild("BedL")
 local pin,wheel=hitch and hitch.Attachment1,axle and axle.Attachment0
 return pin and wheel and wheel.Position.Z-pin.Position.Z
end
local function fold(rig,s,angle,speed,dt,back)
 local line=rig.Constraints:FindFirstChild("Straight")
 local hitch,axle=rig.Constraints:FindFirstChild("Hitch"),rig.Constraints:FindFirstChild("BedL")
 local a,b=line and line.Attachment0,line and line.Attachment1
 local pin,wheel=hitch and hitch.Attachment1,axle and axle.Attachment0
 if not a or not b or not pin or not wheel then return end
 if not back then line.Enabled=false return end
 if not line.Enabled then
  local look=s.chassis.CFrame:VectorToObjectSpace(a.Parent.CFrame.LookVector)
  s.fold=math.atan2(-look.X,-look.Z)
 end
 local arm=wheel.Position.Z-pin.Position.Z
 local want=math.clamp(math.asin(math.clamp(arm*math.tan(angle)/s.base,-1,1)),-MAXFOLD,MAXFOLD)
 local step=FOLDING*math.abs(speed)/arm*dt
 s.fold+=math.clamp(want-s.fold,-step,step)
 b.CFrame=CFrame.Angles(0,s.fold+math.pi/2,0)
 line.Enabled=true
end
-- One step of the controls, -1 to 1, right and forward are positive. Only constraints are set, the engine solves them at
-- its own rate, so a slow frame does not make the springs unstable.
function R.drive(rig,throttle,steer)
 local s=state(rig)
 if not s then return end
 local car,chassis=s.car,s.chassis
 local now=os.clock()
 local dt=math.min(now-s.at,.1)
 s.at=now
 local mass=chassis.AssemblyMass
 if mass>1e6 then return end -- still anchored
 local frame=chassis.CFrame
 if math.abs(mass-s.mass)>.5 then
  s.mass=mass
  tune(rig,car,mass,frame:PointToObjectSpace(chassis.AssemblyCenterOfMass))
 end
 local speed=-frame:VectorToObjectSpace(chassis.AssemblyLinearVelocity).Z
 throttle,steer=math.clamp(throttle,-1,1),math.clamp(steer,-1,1)
 -- Keys jump from 0 to 1, the wheel turns in quickly and comes back faster.
 local rate=(if math.abs(steer)<math.abs(s.steer) or steer*s.steer<0 then 9 else 6)*dt
 s.steer+=math.clamp(steer-s.steer,-rate,rate)
 -- Sliding: the front wheels follow the way the rear goes. That catches the slide and keeps its angle small.
 local slip=0
 if speed>8 then
  local rear=frame:VectorToObjectSpace(chassis:GetVelocityAtPosition(frame:PointToWorldSpace(Vector3.new(0,-.8,s.base*.5))))
  slip=math.atan2(rear.X,speed)*math.min(1,(speed-8)/6)
 end
 -- Bumps and seams shake this number. Smoothed, and without the few degrees every bend has, the steering stays calm.
 s.slip+=(slip-s.slip)*(1-math.exp(-CALM*dt))
 slip=math.sign(s.slip)*math.max(0,math.abs(s.slip)-FREE)
 local over=math.clamp((math.abs(math.deg(slip))-SLIDE)/EASE,0,1)
 local full=math.rad(car.lock)
 local back=throttle<0 and speed<2 or speed<-1
 -- Beyond this angle the trailer has no steady curve any more and its tail is thrown sideways in reverse.
 if back then
  if s.arm==nil then s.arm=armOf(rig) or false end
  if s.arm then full=math.min(full,math.atan(math.sin(MAXFOLD)*s.base/s.arm)) end
 end
 local angle=s.steer*math.min(full,R.lock(rig,speed))*(if s.steer*slip<0 then 1-over else 1)
 angle=math.clamp(angle+slip,-full,full)
 -- Wanted speed of the wheels, how fast it may change and the force of the front axle per mass.
 local want,change,force=0,car.coast,30
 if throttle>0 then
  want=throttle*car.top
  change=if speed<-1 then car.brake elseif speed>want then car.coast else car.pull*(1-.55*math.clamp(speed/car.top,0,1))
  if speed<25 then force=60 end
 elseif throttle<0 and speed>2 then
  change=car.brake*math.max(.4,-throttle) force=200
 elseif throttle<0 then
  want=throttle*car.back change=car.pull*.7 force=60
 elseif math.abs(speed)<5 then change=car.brake force=200 end
 -- Wheels neither spin nor lock far beyond the speed over ground.
 want=math.clamp(want,speed-15*(1-over),speed+12*(1-over))
 -- The limit is for level ground. Uphill the engine needs more for the same start, downhill the brake does, else it rolls away.
 change+=math.max(math.sign(want-speed)*workspace.Gravity*frame.LookVector.Y,0)
 local bend=math.tan(angle)/s.base*s.half
 local r=s.radius
 local torque=force*(mass+20)*r*.5
 for joint,part in {[s.rearL]=1+bend,[s.rearR]=1-bend,[s.frontL]=(1+bend)/math.cos(angle),[s.frontR]=(1-bend)/math.cos(angle)} do
  joint.MotorMaxAcceleration=GEAR*change/r
  joint.AngularVelocity=-want*part/r
 end
 fold(rig,s,angle,speed,dt,back)
 s.frontL.MotorMaxTorque=torque s.frontR.MotorMaxTorque=torque
 s.steerL.TargetAngle=-math.deg(angle) s.steerR.TargetAngle=-math.deg(angle)
 local y=frame.UpVector.Y
 if y<.7 then s.upright.Enabled=true elseif y>.85 then s.upright.Enabled=false end
end
-- Everything back to rest after the driver has left.
function R.stop(rig)
 local s=states[rig]
 if not s then return end
 states[rig]=nil
 for _,joint in {s.rearL,s.rearR,s.frontL,s.frontR} do joint.AngularVelocity=0 end
 s.frontL.MotorMaxTorque=0 s.frontR.MotorMaxTorque=0
 s.steerL.TargetAngle=0 s.steerR.TargetAngle=0
 s.upright.Enabled=false
 local line=rig:FindFirstChild("Constraints") and rig.Constraints:FindFirstChild("Straight")
 if line then line.Enabled=false end
end
return R

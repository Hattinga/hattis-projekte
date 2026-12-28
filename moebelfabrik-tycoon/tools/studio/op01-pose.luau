-- OP01Motion.Pose: how figures sit, steer and carry. Local and visual only, read from the replicated seat and goods.
-- Every client poses all nearby players on its own, so everybody sees the same.
local players=game:GetService("Players")
local M=.28
local P={}
-- Studs from the middle of the chassis, measured on the rigs and in assets/opus. The bars stand in OP01Motion.
-- grip: right end of a handlebar. rim: radius of a steering wheel. The torso follows the bar by twist and tilt.
-- foot: right footwell. rack: free place for the goods in the hands (top, middle along the vehicle).
local vehicles={
 Quad={grip=Vector3.new(.375,.465,-.242)/M,forward=.25,twist=.5,tilt=.2,foot=Vector3.new(1.15,-.84,.1),rack=Vector3.new(0,.96,-2.5),
  mate={top=.95,forward=.5,foot=Vector3.new(.5,.45,-4.4)}},
 Pickup={rim=.15/M},Van={rim=.155/M},Truck={rim=.165/M},TruckBig={rim=.175/M},
}
local SLIP=math.rad(55) -- further than this the wheel slides through the hands
local EASE=.22
local held,poses={},{}
local serial=0

-- Goods in the hands: every part hangs on the root part with its own weld.
function P.track(model)
 if (model:GetAttribute("Slot") or ""):sub(1,4)~="Hand" then return end
 -- The server rebuilds goods under the same name, the number tells them apart.
 serial+=1
 held[model]={welds={},count=0,serial=serial}
end
local function readGoods()
 local lists={}
 for model,h in held do
  if not model.Parent then held[model]=nil continue end
  for _,o in model:GetChildren() do
   local w=o:IsA("BasePart") and o:FindFirstChildOfClass("Weld")
   if w and w.Part0 and not h.welds[w] then
    h.root=h.root or w.Part0
    h.welds[w]={c0=w.C0,size=o.Size} h.count+=1
   end
  end
  if h.root and h.count>0 then
   lists[h.root]=lists[h.root] or {}
   table.insert(lists[h.root],{model=model,h=h})
  end
 end
 for _,list in lists do table.sort(list,function(a,b) return a.model.Name<b.model.Name end) end
 return lists
end
local function bounds(h)
 local low,top=Vector3.one*math.huge,-Vector3.one*math.huge
 for _,row in h.welds do
  local cf,s=row.c0,row.size*.5
  local x,y,z=cf.RightVector*s.X,cf.UpVector*s.Y,cf.LookVector*s.Z
  local half=Vector3.new(math.abs(x.X)+math.abs(y.X)+math.abs(z.X),math.abs(x.Y)+math.abs(y.Y)+math.abs(z.Y),math.abs(x.Z)+math.abs(y.Z)+math.abs(z.Z))
  low=low:Min(cf.Position-half) top=top:Max(cf.Position+half)
 end
 return low,top
end
local function put(h,part,by)
 for w,row in h.welds do
  if w.Parent then w.Part0=part w.C0=CFrame.new(by)*row.c0 end
 end
end
-- Sets all goods of one figure on a spot of part: middle x, lower edge y and z of the middle or of the rear edge.
-- left: the goods stay right of this x.
local function place(pose,list,part,spot,rear,left)
 local low,top=Vector3.one*math.huge,-Vector3.one*math.huge
 for _,g in list do
  local a,b=bounds(g.h)
  low=low:Min(a) top=top:Max(b)
 end
 if left then spot=Vector3.new(math.max(spot.X,left+(top.X-low.X)*.5),spot.Y,spot.Z) end
 local by=spot-Vector3.new((low.X+top.X)*.5,low.Y,if rear then top.Z else (low.Z+top.Z)*.5)
 for _,g in list do
  put(g.h,part,by)
  table.insert(pose.goods,g.h)
 end
 return low+by,top+by,by
end
-- One dark band around each package on the front rack.
local function strap(pose,list,part,by)
 for _,g in list do
  local low,top=bounds(g.h)
  local p=Instance.new("Part")
  p.Name="Strap" p.Size=Vector3.new(top.X-low.X+.06,top.Y-low.Y+.05,.16)
  p.Color=Color3.fromHex("1D2126") p.Material=Enum.Material.SmoothPlastic
  p.CanCollide=false p.CanTouch=false p.CanQuery=false p.Massless=true p.CastShadow=false
  local at=CFrame.new((low+top)*.5+by)
  p.CFrame=part.CFrame*at
  local w=Instance.new("Weld")
  w.Part0=part w.Part1=p w.C0=at w.Parent=p
  p.Parent=workspace.CurrentCamera
  table.insert(pose.made,p)
 end
end

-- Joints are Motor6D, or AnimationConstraint on newer figures.
local function ends(j)
 if j:IsA("Motor6D") then return j.C0,j.C1 end
 return j.Attachment0.CFrame,j.Attachment1.CFrame
end
local function setRest(j,cf) if j:IsA("Motor6D") then j.C0=cf else j.Attachment0.CFrame=cf end end
-- Measures of a figure at rest, in studs around its root part. nil for anything but the fifteen-part figure.
local function skeleton(c,hum,root)
 if hum.RigType~=Enum.HumanoidRigType.R15 then return nil end
 local at={}
 for name,limb in {Root="LowerTorso",Waist="UpperTorso",Neck="Head"} do at[name]={limb,name} end
 for _,side in {"Right","Left"} do
  for joint,limb in {Shoulder="UpperArm",Elbow="LowerArm",Wrist="Hand",Hip="UpperLeg",Knee="LowerLeg",Ankle="Foot"} do at[side..joint]={side..limb,side..joint} end
 end
 local j,a,b={},{},{}
 for name,row in at do
  local limb=c:FindFirstChild(row[1])
  local joint=limb and limb:FindFirstChild(row[2])
  if not joint or not (joint:IsA("Motor6D") or joint:IsA("AnimationConstraint") and joint.Attachment0 and joint.Attachment1) then return nil end
  j[name]=joint a[name],b[name]=ends(joint)
 end
 local k={joints=j,rest=a,hands={},shoulders={},hips={}}
 local pelvis=a.Root*b.Root:Inverse()
 k.crotch=pelvis.Position.Y-c.LowerTorso.Size.Y*.5
 k.waist=(pelvis*a.Waist).Position
 local chest=pelvis*a.Waist*b.Waist:Inverse()
 k.front=math.max(c.UpperTorso.Size.Z,c.LowerTorso.Size.Z)*.5
 for _,side in {"Right","Left"} do
  local hand=c[side.."Hand"]
  k.hands[side]=hand:FindFirstChild(side.."GripAttachment") or hand
  k.shoulders[side]=(chest*a[side.."Shoulder"]).Position
  k.hips[side]=(pelvis*a[side.."Hip"]).Position
 end
 local palm=k.hands.Right
 k.arm=(b.RightShoulder.Position-a.RightElbow.Position).Magnitude+(b.RightElbow.Position-a.RightWrist.Position).Magnitude
  +(b.RightWrist.Position-(if palm:IsA("Attachment") then palm.Position else Vector3.zero)).Magnitude
 k.leg=(b.RightHip.Position-a.RightKnee.Position).Magnitude+(b.RightKnee.Position-a.RightAnkle.Position).Magnitude
 k.ankle=b.RightAnkle.Position.Y+c.RightFoot.Size.Y*.5
 k.thigh=c.RightUpperLeg.Size.Z*.5
 k.palm=c.RightHand.Size.X*.5
 return k
end
-- One limb towards a point that is fixed on part. Without smoothing, the figure may move fast.
local function reach(pose,name,first,tip,part,at,bend)
 local goal=Instance.new("Attachment")
 goal.Name="Pose"..name goal.Position=at goal.Parent=part
 local pole=Instance.new("Attachment")
 pole.Name="Bend"..name pole.Position=bend pole.Parent=pose.root
 local k=Instance.new("IKControl")
 k.Name="Pose"..name k.Type=Enum.IKControlType.Position
 k.ChainRoot=first k.EndEffector=tip k.Target=goal k.Pole=pole
 k.SmoothTime=0 k.Weight=0
 k.Parent=pose.hum
 table.insert(pose.made,goal) table.insert(pose.made,pole) table.insert(pose.made,k)
 table.insert(pose.ik,k)
 return goal
end
local function arm(pose,side,part,at)
 return reach(pose,side.."Arm",pose.c[side.."UpperArm"],pose.k.hands[side],part,at,Vector3.new(if side=="Right" then 3 else -3,-4,1))
end
-- A straight leg looks stiff, so the foot stops a little earlier than the limb could reach.
local function leg(pose,side,part,at,hip)
 local way=at-hip
 local tip=pose.c[side.."LowerLeg"]:FindFirstChild(side.."AnkleRigAttachment") or pose.c[side.."Foot"]
 if way.Magnitude>pose.k.leg*.96 then at=hip+way.Unit*pose.k.leg*.96 end
 reach(pose,side.."Leg",pose.c[side.."UpperLeg"],tip,part,at,Vector3.new(if side=="Right" then 2.5 else -2.5,-.5,-4))
end
-- Both palms on the sides of the goods, part is the root part.
local function embrace(pose,low,top,shift)
 local k=pose.k
 for side,sign in {Right=1,Left=-1} do
  local from=k.shoulders[side]+shift
  local at=Vector3.new(sign*((top.X-low.X)*.5+k.palm-.08),low.Y+math.min((top.Y-low.Y)*.4,.5),(low.Z+top.Z)*.5)
  local way=at-from
  if way.Magnitude>k.arm*.95 then at=from+way.Unit*k.arm*.95 end
  arm(pose,side,pose.root,at)
 end
end
local function flip(v) return Vector3.new(-v.X,v.Y,v.Z) end
local function lean(pose,angle)
 local k,e=pose.k,pose.ease
 local def=pose.def
 local tilt=(pose.lean+math.abs(angle)*(def.tilt or .1))*e
 setRest(k.joints.Waist,k.rest.Waist*CFrame.Angles(0,angle*(def.twist or .1)*e,0)*CFrame.Angles(-tilt,0,0))
 setRest(k.joints.Neck,k.rest.Neck*CFrame.Angles(tilt*.8,0,0))
end
-- Hands on the bar. A wheel is held left and right a bit above the middle.
local function steer(pose,angle)
 local bar,def=pose.bar,pose.def
 if def.rim then angle=math.clamp(angle,-SLIP,SLIP) end
 local turn=CFrame.fromAxisAngle(bar.axis,angle)
 for side,at in pose.grips do pose.goals[side].Position=bar.base+turn*(at-bar.base) end
 lean(pose,angle)
end
local function drive(pose,seat,frame)
 local k,def,bar=pose.k,pose.def,pose.bar
 local right=def.grip
 if def.rim then
  local up=Vector3.new(0,bar.axis.Z,-bar.axis.Y)
  right=bar.base+Vector3.xAxis*def.rim*math.cos(.35)+up*def.rim*math.sin(.35)
 end
 local left=Vector3.new(2*bar.base.X-right.X,right.Y,right.Z)
 pose.grips={Right=right,Left=left}
 -- On the quad the figure straddles the saddle, in a cab it sits on the bench.
 local drop=0
 if def.foot then
  local top=pose.chassis.CFrame:PointToObjectSpace(seat.Position).Y+seat.Size.Y*.5
  drop=math.clamp(frame.Position.Y+k.crotch-top,0,.8)
 end
 -- As upright as the arms allow, small figures move closer.
 local shift
 for more=0,.6,.2 do
  shift=Vector3.new(0,-drop,-(def.forward or .15)-more)
  local fits=false
  for deg=4,36,2 do
   pose.lean=math.rad(deg)
   local far=0
   for side,at in pose.grips do
    local shoulder=k.waist+CFrame.Angles(-pose.lean,0,0)*(k.shoulders[side]-k.waist)
    far=math.max(far,(frame*(shoulder+shift)-at).Magnitude)
   end
   if far<=k.arm*.86 then fits=true break end
  end
  if fits then break end
 end
 pose.shift=shift
 pose.goals={}
 for side,at in pose.grips do pose.goals[side]=arm(pose,side,pose.chassis,at) end
 if def.foot then
  local foot=def.foot+Vector3.yAxis*k.ankle
  leg(pose,"Right",pose.chassis,foot,frame*(k.hips.Right+shift))
  leg(pose,"Left",pose.chassis,flip(foot),frame*(k.hips.Left+shift))
 end
end
local function ride(pose,want,frame)
 local k=pose.k
 local def=pose.def.mate
 -- On the quad the thighs rest on the front rack.
 local shift=if def then Vector3.new(0,def.top-(frame.Position.Y+k.hips.Right.Y-k.thigh),-def.forward) else Vector3.zero
 pose.shift=shift
 if def then
  local foot=def.foot+Vector3.yAxis*k.ankle
  leg(pose,"Right",pose.chassis,foot,frame*(k.hips.Right+shift))
  leg(pose,"Left",pose.chassis,flip(foot),frame*(k.hips.Left+shift))
 end
 if #want.goods>0 then
  -- Own goods and those of the driver on the lap.
  local low,top
  local at=Vector3.new(0,k.hips.Right.Y+k.thigh+.04,-k.front-.06)+shift
  for _,list in want.goods do
   local a,b=place(pose,list,pose.root,at,true)
   low=if low then low:Min(a) else a
   top=if top then top:Max(b) else b
   at=Vector3.new(at.X,b.Y+.02,at.Z)
  end
  embrace(pose,low,top,shift)
 else
  -- Hands on the thighs, away from the arms of the driver.
  for side,sign in {Right=1,Left=-1} do arm(pose,side,pose.root,k.hips[side]+shift+Vector3.new(sign*.1,k.thigh+.05,-k.thigh*1.1)) end
 end
end
local function carry(pose,want)
 local k=pose.k
 -- Close to the body with the lower edge at the hips, so that the face stays free.
 local at=if k then Vector3.new(0,k.shoulders.Right.Y-k.arm*.68,-k.front-.08) else Vector3.new(0,-.55,-.6)
 local low,top=place(pose,want.goods[1],pose.root,at,true)
 if k then embrace(pose,low,top,Vector3.zero) end
end

local function free(c)
 local pose=poses[c]
 if not pose then return end
 poses[c]=nil
 for _,o in pose.made do o:Destroy() end
 for _,h in pose.goods do put(h,h.root,Vector3.zero) end
 if pose.shift then
  for _,name in {"Root","Waist","Neck"} do setRest(pose.k.joints[name],pose.k.rest[name]) end
 end
end
-- The tool of a station takes the hands at once.
P.free=free
-- What a figure should do now. nil: nothing for this script.
local function wanted(c,hum,root,lists,quadOf)
 local seat=hum.SeatPart
 local own=lists[root]
 if not seat then return if own then {kind="carry",goods={own}} else nil end
 local rig=seat.Parent
 local def=rig and vehicles[rig.Name]
 local rim=def and rig:GetAttribute("Rim")
 if rim then def.rim=rim end
 local chassis=def and rig:FindFirstChild("Chassis")
 if not chassis then return if own then {kind="carry",goods={own}} else nil end
 local driver=seat:IsA("VehicleSeat")
 local other=rig:FindFirstChild(if driver then "Mate" else "Seat")
 local hum2=other and other.Occupant
 local root2=hum2 and hum2.Parent and hum2.Parent:FindFirstChild("HumanoidRootPart")
 local want={kind=if driver then "drive" else "mate",def=def,seat=seat,chassis=chassis,goods={}}
 if driver then
  want.quad=quadOf(rig)
  if not want.quad then return nil end
  -- With a friend on board the goods lie on the friend's lap.
  if own and not root2 then want.goods={own} want.other=other end
 else
  if own then table.insert(want.goods,own) end
  local driverGoods=root2 and lists[root2]
  if driverGoods then table.insert(want.goods,driverGoods) end
 end
 return want
end
local function keyOf(want)
 local key=want.kind
 for _,list in want.goods do
  key..="|"
  for _,g in list do key..=g.h.serial..":"..g.h.count.."," end
 end
 return key
end
local function build(c,hum,root,want)
 local pose={c=c,hum=hum,root=root,key=want.key,seat=want.seat,chassis=want.chassis,def=want.def,made={},ik={},goods={},ease=0,angle=0}
 local k=skeleton(c,hum,root)
 local frame
 if want.seat then
  local w=want.seat:FindFirstChild("SeatWeld")
  -- The weld arrives with the seat or a moment later. Until then the figure is still on its way.
  if not w or w.Part1~=root then return end
  frame=want.chassis.CFrame:ToObjectSpace(want.seat.CFrame)*w.C0*w.C1:Inverse()
 end
 pose.k=k
 poses[c]=pose
 if want.kind=="carry" then carry(pose,want)
 elseif want.kind=="mate" then
  if k then ride(pose,want,frame)
  else for _,list in want.goods do place(pose,list,root,Vector3.new(0,-.4,-.6),true) end end
 else
  pose.quad=want.quad pose.bar=want.quad.bar
  if k then drive(pose,want.seat,frame) end
  if want.goods[1] then
   -- Both hands are busy: strapped on the front rack, or on the empty seat in a cab.
   local spot,left=want.def.rack,nil
   if not spot and want.other then
    spot=want.chassis.CFrame:PointToObjectSpace(want.other.Position)+Vector3.new(0,want.other.Size.Y*.5+.02,-.1)
    -- Two packages are wider than the seat, keep them off the driver.
    left=want.chassis.CFrame:PointToObjectSpace(want.seat.Position).X+c.HumanoidRootPart.Size.X*.5+.06
   end
   if spot then
    local _,_,by=place(pose,want.goods[1],want.chassis,spot,false,left)
    if want.def.rack then strap(pose,want.goods[1],want.chassis,by) end
   end
  end
 end
end

local since=0
-- busy tells whether a station holds the hands of a figure, quadOf gives the bar of a vehicle.
function P.step(dt,eye,range,busy,quadOf)
 since+=dt
 if since>=.1 then
  since=0
  local lists=readGoods()
  local todo,seen={},{}
  for _,p in players:GetPlayers() do
   local c=p.Character
   local hum=c and c:FindFirstChildOfClass("Humanoid")
   local root=c and c:FindFirstChild("HumanoidRootPart")
   if not hum or not root or hum.Health<=0 or (root.Position-eye).Magnitude>range or busy(c) then continue end
   local want=wanted(c,hum,root,lists,quadOf)
   if not want then continue end
   want.key=keyOf(want)
   seen[c]=true
   local pose=poses[c]
   if not pose or pose.closing or pose.key~=want.key or pose.seat~=want.seat or pose.root~=root or pose.quad~=want.quad then
    table.insert(todo,{c,hum,root,want})
   end
  end
  -- Give everything back first: goods may go from one figure to another.
  for _,row in todo do free(row[1]) end
  for c,pose in poses do
   if seen[c] then continue end
   if pose.key:sub(1,5)=="carry" and pose.k and c.Parent and not pose.hum.SeatPart and not busy(c) then pose.closing=true else free(c) end
  end
  for _,row in todo do build(table.unpack(row)) end
 end
 for c,pose in poses do
  local moving=if pose.closing then pose.ease>0 else pose.ease<1
  if moving then
   pose.ease=math.clamp(pose.ease+(if pose.closing then -dt else dt)/EASE,0,1)
   local w=pose.ease*pose.ease*(3-2*pose.ease)
   for _,o in pose.ik do o.Weight=w end
   if pose.shift then setRest(pose.k.joints.Root,CFrame.new(pose.shift*w)*pose.k.rest.Root) end
  end
  if pose.goals and (moving or math.abs(pose.quad.angle-pose.angle)>.002) then
   pose.angle=pose.quad.angle
   steer(pose,pose.angle)
  end
  if pose.closing and pose.ease<=0 then free(c) end
 end
end
return P

-- Builds a vehicle template from the physical ATV rig and the numbers of a manifest. install.mjs puts DATA in front.
-- Metres in the manifest, front is -Y, +X is the driver's side. In the rig the driver looks along -Z.
local M=.28
local HUB=.785714
-- The front wheels turn about an axis this far inside of their middle, 5 cm. The models are built free for it.
local PIVOT=.18
local function weld(p,root)
 local w=Instance.new("WeldConstraint") w.Part0=root w.Part1=p w.Parent=p
end
local function hull(name,size,cf,root,parent)
 local p=Instance.new("Part")
 p.Name=name p.Transparency=1 p.Massless=true p.CanTouch=false p.CastShadow=false
 p.TopSurface=Enum.SurfaceType.Smooth p.BottomSurface=Enum.SurfaceType.Smooth
 p.Size=size p.CFrame=cf weld(p,root) p.Parent=parent
 return p
end
-- The meshes of one manifest around the point at height studs above the ground. pick names the part a mesh hangs on.
-- Doors carry their hinge, wheels without physics their radius. OP01Motion moves both.
local function dress(source,d,height,parent,pick)
 for name,o in d.objects do
  local src
  for _,q in source:GetDescendants() do if q:IsA("MeshPart") and q.Name==name then src=q end end
  assert(src,"missing "..name)
  local want=Vector3.new(o.size[1],o.size[3],o.size[2])/M
  local ratio=src.Size/want
  -- Studio makes very thin meshes a little thicker.
  local thin=want.X<.06 or want.Y<.06 or want.Z<.06
  assert(thin or math.max(ratio.X,ratio.Y,ratio.Z)/math.min(ratio.X,ratio.Y,ratio.Z)<1.05,name.." has other proportions "..tostring(src.Size).." "..tostring(want))
  local p=src:Clone()
  p:ClearAllChildren()
  p.Size=want
  p.CFrame=CFrame.new(-o.center[1]/M,o.center[3]/M-height,o.center[2]/M)
  p.Color=Color3.fromHex(name:match("_(%x+)$")) p.TextureID=""
  p.Material=Enum.Material[o.material] p.Transparency=o.transparency or 0
  p.Anchored=false p.Massless=true p.CanCollide=false p.CanTouch=false p.CanQuery=false
  p.CollisionFidelity=Enum.CollisionFidelity.Box
  p:SetAttribute("Art",true)
  local root,spin=pick(name)
  if spin then p:SetAttribute("Spin",spin) end
  for _,door in d.doors do
   if not table.find(door.parts,name) then continue end
   p:SetAttribute("Hinge",Vector3.new(-door.point[1]/M,door.point[3]/M-height,door.point[2]/M))
   p:SetAttribute("Axis",Vector3.new(-door.axis[1],door.axis[3],door.axis[2]).Unit)
   p:SetAttribute("Swing",door.open)
  end
  weld(p,root)
  p.Parent=parent
 end
end
local function art(d,id) return id:match("^"..d.prefix.."([LR])(%a+)(%d?)_") end
local function vehicle(base,d,source)
 local rig=base:Clone()
 rig.Name="Rig"..d.kind
 for _,o in rig:GetChildren() do
  if not o.Name:match("^Wheel") and not o.Name:match("^Knuckle") and o.Name~="Chassis" and o.Name~="Seat" and o.Name~="Constraints" then o:Destroy() end
 end
 for _,o in rig:GetDescendants() do if o:IsA("WeldConstraint") then o:Destroy() end end
 local chassis=rig.Chassis
 local hub=d.radius/M
 local height=hub+HUB
 local function at(x,y,z) return Vector3.new(-x/M,z/M-height,y/M) end
 rig:SetAttribute("Height",height) rig:SetAttribute("Radius",hub) rig:SetAttribute("Steer",38)
 rig:SetAttribute("Door",at(d.door[1],d.door[2],0)+Vector3.new(0,3,0))
 rig:SetAttribute("Mate",at(d.mate[1],d.mate[2],d.mate[3])-Vector3.new(0,.1,0))
 rig:SetAttribute("Bar",at(d.bar.pivot[1],d.bar.pivot[2],d.bar.pivot[3]))
 rig:SetAttribute("BarAxis",Vector3.new(-d.bar.axis[1],d.bar.axis[3],d.bar.axis[2]).Unit)
 if d.bar.radius then rig:SetAttribute("Rim",d.bar.radius/M) end
 -- Where somebody stands to open the doors.
 if d.gate then rig:SetAttribute("Gate",at(d.gate[1],d.gate[2],d.gate[3])) end
 chassis.CFrame=CFrame.identity
 chassis.Size=Vector3.new(1.2143,1.0714,d.axle*2/M+1.6)
 local axle=d.axle/M
 for name,s in {FL={-1,-1},FR={1,-1},RL={-1,1},RR={1,1}} do
  local wheel=rig["Wheel"..name]
  local track=(if s[2]<0 then d.track else d.trackBack)/M
  wheel.Size=Vector3.new((if s[2]<0 then d.width else d.widthBack)/M,hub*2,hub*2)
  wheel.CFrame=CFrame.new(s[1]*track,-HUB,s[2]*axle)
  if s[2]<0 then
   local knuckle=rig["Knuckle"..name]
   knuckle.CFrame=CFrame.new(s[1]*(track-PIVOT),-HUB,s[2]*axle)
   local hub=knuckle["Axle"..name.."_A0"]
   hub.CFrame=CFrame.new(s[1]*PIVOT,0,0)*hub.CFrame.Rotation
   local a=chassis["Steer"..name.."_A0"]
   a.CFrame=CFrame.new(s[1]*(track-PIVOT),-HUB,s[2]*axle)*a.CFrame.Rotation
  else chassis["Drive"..name.."_A0"].CFrame=CFrame.new(s[1]*track,-HUB,s[2]*axle) end
 end
 local seat=rig.Seat
 seat.CFrame=CFrame.new(at(d.seat[1],d.seat[2],d.seat[3])-Vector3.new(0,seat.Size.Y*.5,0))
 seat.CanCollide=false
 weld(seat,chassis)
 for i,c in d.hulls do hull("Hull"..i,Vector3.new(c[4],c[6],c[5])/M,CFrame.new(at(c[1],c[2],c[3])),chassis,rig) end
 if source then
  dress(source,d,height,rig,function(name)
   local side,row,second=art(d,name)
   if second=="2" then return chassis,hub end
   if row=="Front" or row=="Back" then return rig["Wheel"..(if row=="Front" then "F" else "R")..side] end
   return chassis
  end)
 end
 for _,p in rig:GetChildren() do if p:IsA("BasePart") and not p:GetAttribute("Art") then p.Anchored=true p.Transparency=1 end end
 rig.PrimaryPart=chassis
 return rig,height
end
-- The trailer is a model of its own inside of the rig. Bed carries the goods and stands as high above the ground as the
-- chassis. It rests on the hitch and on one axle, so it needs no springs. link is the hitch seen from tractor and trailer.
local function trailer(rig,d,height,source)
 local model=Instance.new("Model")
 model.Name="Trailer"
 local way=d.kingpin.tractor-d.kingpin.trailer -- metres the middle of the trailer lies behind the middle of the tractor
 local home=CFrame.new(0,0,way/M)
 local function part(name,size,cf,mass,shape)
  local p=Instance.new("Part")
  p.Name=name p.Size=size p.CFrame=home*cf p.Transparency=1 p.CastShadow=false p.CanTouch=false
  if shape then p.Shape=shape end
  p.TopSurface=Enum.SurfaceType.Smooth p.BottomSurface=Enum.SurfaceType.Smooth
  p.CustomPhysicalProperties=PhysicalProperties.new(mass/p.Mass*p.CurrentPhysicalProperties.Density,if shape then 1.1 else .3,0,100,1)
  p.Parent=model
  return p
 end
 local joints=rig.Constraints
 local function attach(p,name,cf) local a=Instance.new("Attachment") a.Name=name a.CFrame=cf a.Parent=p return a end
 local bed=part("Bed",Vector3.new(1.2143,1.0714,d.length*.8/M),CFrame.identity,40) bed.CanCollide=false
 local hub=d.radius/M
 for side,x in {L=-1,R=1} do
  local at=CFrame.new(x*d.track/M,hub-height,d.axle/M)
  local wheel=part("BedWheel"..side,Vector3.new(d.width/M,hub*2,hub*2),at,4,Enum.PartType.Cylinder)
  local h=Instance.new("HingeConstraint")
  h.Name="Bed"..side h.Attachment0=attach(bed,"Bed"..side.."_A0",at) h.Attachment1=attach(wheel,"Bed"..side.."_A1",CFrame.identity)
  h.Parent=joints
  local n=Instance.new("NoCollisionConstraint") n.Part0=wheel n.Part1=bed n.Parent=wheel
 end
 for i,c in d.hulls do
  local p=hull((if table.find(d.sides,i) then "BedSide" else "BedHull")..i,Vector3.new(c[4],c[6],c[5])/M,home*CFrame.new(-c[1]/M,c[3]/M-height,c[2]/M),bed,model)
  for _,w in {"BedWheelL","BedWheelR"} do local n=Instance.new("NoCollisionConstraint") n.Part0=model[w] n.Part1=p n.Parent=model[w] end
  for _,q in rig:GetChildren() do if q:IsA("BasePart") and q.CanCollide and not q:GetAttribute("Art") and not (q.Name=="Hull2") then
   local n=Instance.new("NoCollisionConstraint") n.Part0=p n.Part1=q n.Parent=p
  end end
 end
 local z=d.kingpin.height/M-height
 local up=CFrame.fromMatrix(Vector3.zero,Vector3.yAxis,Vector3.zAxis,Vector3.xAxis)
 local ball=Instance.new("BallSocketConstraint")
 ball.Name="Hitch"
 ball.Attachment0=attach(rig.Chassis,"Hitch_A0",CFrame.new(0,z,d.kingpin.tractor/M)*up)
 ball.Attachment1=attach(bed,"Hitch_A1",CFrame.new(0,z,d.kingpin.trailer/M)*up)
 -- Pitch and roll stay small, the bend ends before the trailer touches the cab.
 ball.LimitsEnabled=true ball.UpperAngle=8 ball.TwistLimitsEnabled=true ball.TwistLowerAngle=-72 ball.TwistUpperAngle=72
 ball.Parent=joints
 -- Guides the trailer in reverse, else it folds up when pushed. WMRigs switches it and sets the bend.
 local line=Instance.new("AlignOrientation")
 line.Name="Straight" line.Mode=Enum.OrientationAlignmentMode.TwoAttachment line.AlignType=Enum.AlignType.PrimaryAxisParallel
 line.Attachment0=attach(bed,"Straight_A0",CFrame.Angles(0,math.pi/2,0)) line.Attachment1=attach(rig.Chassis,"Straight_A1",CFrame.Angles(0,math.pi/2,0))
 line.ReactionTorqueEnabled=true line.Responsiveness=20 line.MaxTorque=1.5e6 line.Enabled=false
 line.Parent=joints
 if source then
  local look=Instance.new("Model")
  dress(source,d,height,look,function(name) return bed,if art(d,name) then hub else nil end)
  for _,p in look:GetChildren() do p.CFrame=home*p.CFrame p.Parent=model end
 end
 for _,p in model:GetChildren() do if p:IsA("BasePart") and not p:GetAttribute("Art") then p.Anchored=true end end
 model.PrimaryPart=bed
 model.Parent=rig
 rig:SetAttribute("Behind",way/M)
 return model
end

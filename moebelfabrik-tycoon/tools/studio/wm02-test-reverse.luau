-- Server Play only: the articulated truck in reverse on a level plate in the sky, about 25 s. Bend is the angle of the trailer
-- seen from the tractor, positive after a bend to the right. Every lane is one case, inject local R=... to try another WMRigs.
assert(game:GetService("RunService"):IsRunning() and game.PlaceId==79033653140107)
local R=R or require(game.ReplicatedFirst.WMRigs)
local beat=game:GetService("RunService").Heartbeat
local folder=Instance.new("Folder") folder.Name="ReverseTest" folder.Parent=workspace
local out,left,bad={},0,0
-- Steps are {seconds, throttle, steer}; the numbers after them are the lowest and highest bend expected at the end.
local cases={
 {"right",{{4,-1,1}},20,60},{"left",{{4,-1,-1}},-60,-20},{"half right",{{4,-1,.5}},10,60},{"straight",{{5,-1,0}},-3,3},
 {"right, then straight",{{3,-1,1},{5,-1,0}},-5,5},{"right, then left",{{3,-1,1},{6,-1,-1}},-60,-20},
 {"forward right, back right",{{2,1,0},{2,.5,1},{4,-1,1}},20,60},{"forward right, back straight",{{2,1,0},{2,.5,1},{7,-1,0}},-5,5},
 {"right, then forward",{{4,-1,1},{5,.6,0}},-6,6},{"right, let go",{{3,-1,1},{2,0,0}},0,60},
 {"loaded right",{{4,-1,1}},20,60,60},{"loaded left",{{4,-1,-1}},-60,-20,60},
}
for i,case in cases do
 local at=Vector3.new(4600+(i-6)*700,900,0)
 local plate=Instance.new("Part") plate.Size=Vector3.new(690,4,900) plate.Position=at plate.Anchored=true
 plate.CustomPhysicalProperties=PhysicalProperties.new(1,1,0,1,1) plate.Parent=folder
 local rig=game.ServerStorage.WM02Templates.RigTruckBig:Clone()
 R.build(rig,"TruckBig")
 for _,o in rig:GetDescendants() do if o:IsA("BasePart") then o.Anchored=true end end
 rig:PivotTo(CFrame.new(at+Vector3.new(0,2.2+rig:GetAttribute("Height"),0)))
 local c,bed=rig.Chassis,rig.Trailer.Bed
 if case[5] then
  local load=Instance.new("Part") load.Size=Vector3.new(6,4,20) load.CFrame=bed.CFrame*CFrame.new(0,3,0) load.CanCollide=false load.Anchored=true
  load.CustomPhysicalProperties=PhysicalProperties.new(case[5]/480,.3,0)
  local w=Instance.new("WeldConstraint") w.Part0=bed w.Part1=load w.Parent=load load.Parent=rig
 end
 rig.Parent=folder
 left+=1
 task.spawn(function()
  for _,o in rig:GetDescendants() do if o:IsA("BasePart") then o.Anchored=false end end
  for _,o in rig:GetDescendants() do if o:IsA("BasePart") and o:CanSetNetworkOwnership() then o:SetNetworkOwner(nil) end end
  local function bend() local l=c.CFrame:VectorToObjectSpace(bed.CFrame.LookVector) return math.deg(math.atan2(-l.X,-l.Z)) end
  local function wait(seconds,gas,steer,fn) local t=time() while time()-t<seconds do R.drive(rig,gas,steer) if fn then fn() end beat:Wait() end end
  wait(1,0,0)
  local most,up,jerk,skid,slide,gap,trace=0,1,0,0,0,0,{}
  local last,lastTime=bend(),time()
  for _,step in case[2] do
   wait(step[1],step[2],step[3],function()
    local b,now=bend(),time()
    if now>lastTime then jerk=math.max(jerk,math.abs(b-last)/(now-lastTime)) last,lastTime=b,now end
    most=math.max(most,math.abs(b)) up=math.min(up,c.CFrame.UpVector.Y,bed.CFrame.UpVector.Y)
    local wheel=(rig.Trailer.BedWheelL.Position+rig.Trailer.BedWheelR.Position)*.5
    skid=math.max(skid,math.abs(bed.CFrame:VectorToObjectSpace(bed:GetVelocityAtPosition(wheel)).X))
    local rear=(rig.WheelRL.Position+rig.WheelRR.Position)*.5
    slide=math.max(slide,math.abs(c.CFrame:VectorToObjectSpace(c:GetVelocityAtPosition(rear)).X))
    gap=math.max(gap,(rig.Constraints.Hitch.Attachment0.WorldPosition-rig.Constraints.Hitch.Attachment1.WorldPosition).Magnitude)
   end)
   table.insert(trace,("%.0f"):format(bend()))
  end
  local speed=-c.CFrame:VectorToObjectSpace(c.AssemblyLinearVelocity).Z
  local turn=math.deg(c.AssemblyAngularVelocity.Y)
  local b=bend()
  local good=b>=case[3] and b<=case[4] and most<66 and up>.95 and jerk<120 and gap<.3
  if not good then bad+=1 end
  out[i]=("%s %s: bend %s, most %.0f, fastest %.0f deg/s, tyres sideways: trailer %.1f, tractor %.1f, up %.3f, hitch gap %.2f, end speed %.1f turning %.0f deg/s"):format(if good then "ok" else "FAIL",case[1],table.concat(trace," > "),most,jerk,skid,slide,up,gap,speed,turn)
  left-=1
 end)
end
local t=time() repeat task.wait(.2) until left==0 or time()-t>24
folder:Destroy()
for i in cases do if not out[i] then out[i]="FAIL "..cases[i][1]..": no result" bad+=1 end end
return table.concat(out,"\n").."\n"..(if bad==0 then "PASS" else bad.." FAILED")

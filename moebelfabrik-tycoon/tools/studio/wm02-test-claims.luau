-- Studio Edit, injected with the actual server functions. No writes to the data model.
assert(game:GetService("RunService"):IsStudio() and not game:GetService("RunService"):IsRunning())
local world,sessions,bays={},{},{}
local function record(id)
 local t={UserId=id,Parent=true}
 function t:SetAttribute(key,val) self[key]=val end
 function t:GetAttribute(key) return self[key] end
 return t
end
-- INJECT
for _,name in order do world[name]=record(0) end
world.Market={Name="Market"}
local plots={}
for i=1,6 do
 local plot=assert(claim(record(i)))
 assert(not plots[plot] and plot.Owner==i)
 plots[plot]=true
end
assert(not claim(record(7)))
world[order[4]].Owner=nil
assert(claim(record(8))==world[order[4]])
local p1,p2=record(101),record(102)
local function session(p)
 local rig={Parent=true,Chassis={Position=Vector3.zero,Anchored=true},Seat={}}
 function rig:FindFirstChild(key) return self[key] end
 local s={player=p,rig=rig,rigs={Quad=rig}}
 sessions[p]=s
 return s
end
local a,b=session(p1),session(p2)
for i=1,4 do
 local slot=record(0)
 slot.Name="Bay"..i slot.Parent=world.Market
 bays[i]={frame=CFrame.new(40*(i-1),0,0),pr={Parent=slot}}
end
b.rig.Chassis.Position=Vector3.new(0,0,50)
updateBays()
assert(parked(a) and not parked(b))
b.rig.Chassis.Position=Vector3.zero
updateBays()
assert(bays[1].owner==p1 and bays[1].pr.Parent.WMReserved==101 and not parked(b))
a.rig.Seat.Occupant=true
assert(not parked(a))
a.rig.Seat.Occupant=nil
a.rig.Chassis.Position=bays[4].frame.Position
updateBays()
assert(parked(a) and parked(b) and p1.WMBay=="Market4" and p2.WMBay=="Market1")
sessions[p2]=nil
a.rig.Chassis.Position=Vector3.zero
updateBays()
assert(bays[1].owner==p1 and p1.WMBay=="Market1" and not p2.WMBay)
a.rig.Chassis.Position=Vector3.new(0,8,0)
updateBays()
for _,bay in bays do assert(not bay.owner and not bay.pr.Parent.WMReserved) end
-- A parked vehicle that is not in use keeps its bay taken, but nobody can trade there.
do
 local van={Parent=true,Chassis={Position=bays[2].frame.Position,Anchored=true},Seat={},FindFirstChild=a.rig.FindFirstChild}
 a.rigs.Van=van
 updateBays()
 assert(bays[2].pr.Parent.WMReserved==101 and not bays[2].owner and not parked(a))
 a.rig.Chassis.Position=bays[3].frame.Position
 updateBays()
 assert(bays[3].owner==p1 and bays[3].pr.Parent.WMReserved==101 and bays[2].pr.Parent.WMReserved==101 and parked(a))
 van.Chassis.Position=Vector3.new(0,0,90) a.rig.Chassis.Position=Vector3.new(0,0,90)
 updateBays()
 for _,bay in bays do assert(not bay.pr.Parent.WMReserved) end
end
return {plots=6,bays=4,contention=true,reassignment=true,release=true}

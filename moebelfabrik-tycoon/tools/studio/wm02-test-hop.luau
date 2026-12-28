-- Client Play, sitting on the own ATV in plot West: drives 18 times into corners of a low and a high wall and measures how far
-- the wheels leave the ground. frontlift above 0.25 studs is a hop.

local RS=game:GetService('RunService') local p=game.Players.LocalPlayer
local routes=game:GetService('HttpService'):JSONDecode([==[[["West",[[-205.48,92.62],[-205.05,87.42],[-200.47,84.91],[-171.13,78.68],[-165.99,74],[-166.88,64.99],[-173.73,32.76],[-177.73,32.52],[-186.33,32.17],[-195.06,32],[-203.94,32],[-212.02,30.64],[-219.3,27.92],[-225.78,23.84],[-231.47,18.41],[-236.36,11.61],[-240.45,3.45],[-243.75,-6.06],[-246.25,-16.94],[-248.44,-26.45],[-250.31,-34.61],[-251.88,-41.41],[-253.12,-46.84],[-254.06,-50.92],[-254.69,-53.64],[-255,-55],[-260.23,-55],[-264.45,-55],[-267.97,-55],[-270.78,-55],[-272.89,-55],[-274.3,-55],[-290,-55],[-310,-55],[-321,-72],[-335,-72]]],["Heide",[[-42.51,174.25],[-39.54,169.95],[-34.32,170.07],[-5.79,179.34],[1,177.87],[4.73,169.62],[16.25,134.16],[14.56,134.62],[3.28,137.09],[-7.41,138.78],[-17.5,139.69],[-27,139.81],[-35.91,139.16],[-44.22,137.72],[-51.94,135.5],[-59.06,132.5],[-65.58,128.64],[-71.48,123.92],[-76.78,118.34],[-81.47,111.91],[-85.55,104.61],[-89.02,96.45],[-91.88,87.44],[-94.12,77.56],[-97.06,68.75],[-100.69,61],[-105,54.31],[-110,48.69],[-115.69,44.12],[-122.06,40.62],[-129.12,38.19],[-136.88,36.81],[-144.77,35.61],[-152.8,34.58],[-160.97,33.72],[-169.28,33.03],[-177.73,32.52],[-186.33,32.17],[-195.06,32],[-203.94,32],[-212.02,30.64],[-219.3,27.92],[-225.78,23.84],[-231.47,18.41],[-236.36,11.61],[-240.45,3.45],[-243.75,-6.06],[-246.25,-16.94],[-248.44,-26.45],[-250.31,-34.61],[-251.88,-41.41],[-253.12,-46.84],[-254.06,-50.92],[-254.69,-53.64],[-255,-55],[-260.23,-55],[-264.45,-55],[-267.97,-55],[-270.78,-55],[-272.89,-55],[-274.3,-55],[-290,-55],[-310,-55],[-321,-72],[-335,-72]]]]]==])
local q=p.Character.Humanoid.SeatPart.Parent local c=q.Chassis local w=workspace.WerkstueckWM02
_G.HOP={ev={},n=0,done=false,air=0,maxF=0,maxR=0,top=0,dist=0}
local H=_G.HOP
local rp=RaycastParams.new() rp.FilterType=Enum.RaycastFilterType.Exclude rp.RespectCanCollide=true rp.FilterDescendantsInstances={q,p.Character}
local wheels={FL=q.WheelFL,FR=q.WheelFR,RL=q.WheelRL,RR=q.WheelRR} local r=q.WheelFL.Size.Y/2
do local hh=workspace:Raycast(Vector3.new(3953,150,-407),Vector3.new(0,-400,0),(function() local a=RaycastParams.new() a.RespectCanCollide=true a.FilterDescendantsInstances={q,p.Character} return a end)()) q:PivotTo(CFrame.new(3953,hh.Position.Y+2.6,-407)*CFrame.Angles(0,math.rad(0),0)) for _,o in q:GetDescendants() do if o:IsA('BasePart') then o.AssemblyLinearVelocity=Vector3.zero o.AssemblyAngularVelocity=Vector3.zero end end task.wait(1.5) end
local function gap(x) local h=workspace:Raycast(x.Position+Vector3.new(0,1,0),Vector3.new(0,-14,0),rp) if not h then return 0,nil end return (x.Position-h.Position):Dot(h.Normal)-r,h end
local op=OverlapParams.new() op.FilterType=Enum.RaycastFilterType.Exclude op.FilterDescendantsInstances={q,p.Character}
local up={} local lastV=Vector3.zero local th,st=0,0
local con=RS.PostSimulation:Connect(function(dt)
 local v=c.AssemblyLinearVelocity local g={} H.n+=1 H.top=math.max(H.top,v.Magnitude) H.dist+=v.Magnitude*dt H.pm=math.max(H.pm or -99,math.deg(math.asin(c.CFrame.LookVector.Y))) H.vy=math.max(H.vy or 0,v.Y) do local a=q.Constraints.SlideFL.CurrentPosition local b=q.Constraints.SlideFR.CurrentPosition H.lo=math.min(H.lo or 9,a,b) H.hi=math.max(H.hi or -9,a,b) end
 for k,x in wheels do g[k]=gap(x) end
 local f=math.max(g.FL,g.FR) local b=math.max(g.RL,g.RR) H.maxF=math.max(H.maxF,f) H.maxR=math.max(H.maxR,b)
 if f>.25 then H.air+=1 end
 local e=up.e
 if f>.2 and not e then
  local n={} for _,x in {'FL','FR'} do for _,o in workspace:GetPartBoundsInRadius(wheels[x].Position,r+.15,op) do if o.CanCollide and o.Parent~=w.WMGround and not o:IsDescendantOf(w.WMGround) then n[o:GetFullName():sub(-40)]=true end end end
  local nn={} for k in n do table.insert(nn,k) end
  e={t=os.clock(),f=f,b=b,l=g.FL,rr=g.FR,sp=v.Magnitude,th=th,st=st,vy=v.Y,near=table.concat(nn,','),pos=c.Position,pitch=math.deg(math.asin(c.CFrame.LookVector.Y))} up.e=e table.insert(H.ev,e)
 elseif e then e.f=math.max(e.f,f) e.b=math.max(e.b,b) if f<.08 then e.d=os.clock()-e.t up.e=nil end end
end)


con:Disconnect()
local start=c.CFrame local out={}
local wall=Instance.new('Part') wall.Anchored=true wall.Name='TestWall' wall.Parent=workspace
local function run(name,steps,h,d,off)
 local fw=(start.LookVector*Vector3.new(1,0,1)).Unit local g=workspace:Raycast(start.Position+fw*d,Vector3.new(0,-20,0),rp) wall.Size=Vector3.new(if off then 4 else 14,h+.5,3) wall.CFrame=CFrame.lookAt(g.Position+Vector3.new(0,h/2-.25,0),g.Position+Vector3.new(0,h/2-.25,0)+fw)*CFrame.new(off or 0,0,0)
 q:PivotTo(start) for _,o in q:GetDescendants() do if o:IsA('BasePart') then o.AssemblyLinearVelocity=Vector3.zero o.AssemblyAngularVelocity=Vector3.zero end end
 q:SetAttribute('TestThrottle',0) q:SetAttribute('TestSteer',0) task.wait(.5)
 local F,R,pu,pd,air=0,0,-99,99,0 local at='' local t0=os.clock()
 for k,x in steps do local e=os.clock()+x[1] q:SetAttribute('TestThrottle',x[2]) q:SetAttribute('TestSteer',x[3] or 0)
  while os.clock()<e do local dt=RS.PostSimulation:Wait() local f=math.max((gap(wheels.FL)),(gap(wheels.FR))) local b=math.max((gap(wheels.RL)),(gap(wheels.RR))) local pit=math.deg(math.asin(c.CFrame.LookVector.Y))
   if f>.1 then air+=dt end if pit>pu then pu=pit at=('step%d+%.2fs v%.0f'):format(k,os.clock()-(e-x[1]),-c.CFrame:VectorToObjectSpace(c.AssemblyLinearVelocity).Z) end F=math.max(F,f) R=math.max(R,b) pd=math.min(pd,pit) end end
 table.insert(out,('%s: frontlift %.2f rear %.2f air %.2fs pitch %.1f..%.1f (%s)'):format(name,F,R,air,pd,pu,at))
end

for _,on in {true} do q.GuardFront.CanCollide=on q.GuardRear.CanCollide=on
 for i=1,18 do run((if on then 'mit' else 'ohne')..i,{{1.9,1}},if i%2==0 then 4 else 1,30,3.1+i*.05) end end q.GuardFront.CanCollide=true q.GuardRear.CanCollide=true
wall:Destroy() q:SetAttribute('TestThrottle',nil) q:SetAttribute('TestSteer',nil) q:PivotTo(start)
return table.concat(out,'\n')
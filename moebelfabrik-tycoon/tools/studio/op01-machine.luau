-- F15: what the automatic machines do with the package on their table. OP01Motion.Machine, visual and local.
-- The models (assets/opus/auto) have a beam that goes up and down and a head that also moves along the belt. The server
-- writes three numbers on the package in a machine: End (server time), Span and Slide (seconds until it has arrived).
-- It shows the finished work from the moment M.SWAP in wm02-line.luau says, hidden below the tool or in dust and mist.
local M=.28
local NEAR=75 -- studs, no moving tools beyond
local P={}
local function ease(t) t=math.clamp(t,0,1) return t*t*(3-2*t) end
-- 0 before a, 1 from b on.
local function ramp(p,a,b) return ease((p-a)/(b-a)) end
-- Up at a, on the goods from b to c, up again at d.
local function dip(p,a,b,c,d) return math.min(ramp(p,a,b),1-ramp(p,c,d)) end
local BELT=.9
-- tip is the lowest point of the parked tool in metres. Every kind gives, for the share p of the working time and the height of
-- the goods: place along the belt, height of the tip, turning speed and whether chips or mist fly.
local kinds={
 -- Down beside the wood, through it along the belt, up again.
 Saw={tip=1.405,sound="saw",color={"E8BF8C","C8905B"},work=function(p,top)
  local x=.54*ramp(p,0,.1)-1.08*ramp(p,.2,.76)+.54*ramp(p,.9,1)
  return x,1.405+(BELT+.005-1.405)*dip(p,.06,.19,.77,.9),1,p>.24 and p<.74
 end},
 -- Both drums over the boards, three times to and fro.
 Sand={tip=1.47,sound="sand",color={"E8BF8C","C8905B"},work=function(p,top)
  local x=.25*math.sin(math.clamp((p-.12)/.74,0,1)*6*math.pi)
  return x,1.47+(top-.012-1.47)*dip(p,0,.12,.86,1),1,p>.12 and p<.86
 end},
 -- Two screws into the parts, then two into the piece of furniture.
 Assemble={tip=1.42,sound="drill",work=function(p,top)
  local on,x=0,0
  for _,r in {{.0,-.06},{.2,.06},{.52,-.06},{.74,.06}} do
   local d=dip(p,r[1],r[1]+.06,r[1]+.15,r[1]+.2)
   if d>on then on=d end
   if p>=r[1]-.02 then x=r[2] end
  end
  return x,1.42+(top-1.42)*on,if on>.6 then 2 else .3,false
 end},
 -- The guns sweep over it four times.
 Paint={tip=1.5,sound="spray",mist=true,color={"FFF1D6","FFF1D6"},work=function(p,top)
  local x=.35*math.sin(math.clamp((p-.1)/.8,0,1)*4*math.pi)
  return x,1.5+(math.min(top+.16,1.5)-1.5)*dip(p,0,.1,.9,1),1,p>.1 and p<.9
 end},
 -- The roll presses the tape onto the carton.
 Pack={tip=1.485,sound="tape",work=function(p,top)
  local x=.36*ramp(p,.2,.42)-.72*ramp(p,.52,.84)+.36*ramp(p,.92,1)
  return x,1.485+(top-1.485)*dip(p,.4,.52,.85,.94),if p>.52 and p<.84 then 1 else .1,false
 end},
}
local loud={saw=.2,sand=.16,drill=.16,spray=.25,tape=.18}
-- Second stage behind the machine. It works while the package passes: a blade that comes down, guns or a ring that turns.
local machines={}
function P.of(name)
 local id=name:match("^(%u%l+%u%l+)2?$")
 local kind=id and id:match("^%u%l+(%u%l+)$")
 return kinds[kind] and id,kind,name:sub(-1)=="2"
end
function P.group(st,group,restOf)
 local m=machines[group]
 if not m then
  local id,kind,second=P.of(group.Name)
  if not id then return end
  m={st=st,id=id,kind=kind,second=second,parts={},speed=0,angle=0,x=0,dip=0,shown=false}
  machines[group]=m
  group.Destroying:Once(function()
   machines[group]=nil
   if m.dust then m.dust:Destroy() end
  end)
 end
 for _,o in group:GetChildren() do
  if m.parts[o] or not o:IsA("BasePart") then continue end
  local move=if o.Name:find("Beam_") then 1 elseif o.Name:find("Head") then 2 else 0
  local ring=o.Name:find("Ring_")~=nil
  if move==0 and not ring and not o.Name:find("Spin") then continue end
  local axis
  if ring then axis=Vector3.xAxis
  elseif o.Name:find("Spin") then
   -- A round part has two equal sides, the third one is its axis.
   local x,y,z=o.Size.X,o.Size.Y,o.Size.Z
   local dx,dy,dz=math.abs(y-z),math.abs(x-z),math.abs(x-y)
   axis=if dx<=dy and dx<=dz then Vector3.xAxis elseif dy<=dz then Vector3.yAxis else Vector3.zAxis
  end
  m.parts[o]={rest=restOf(o),move=move,axis=axis,ring=ring,fan=o.Name:find("Paint0Spin")~=nil}
 end
end
-- A package came into a machine or left it. list are its parts.
function P.goods(st,slot,model,list)
 local id,place=slot:match("^(%u%l+%u%l+)(%u%l+)$")
 if not id or place~="Work" and place~="Out" then return end
 st.work=st.work or {}
 if place=="Out" then
  st.work[id.."Out"]={model=model,since=os.clock()}
  return
 end
 local top=0
 for _,o in list do
  local at=st.pivot:PointToObjectSpace(o.Position)
  top=math.max(top,at.Y+o.Size.Y*.5)
 end
 st.work[id]={model=model,top=top*M}
end
local function dust(m,def)
 local a=Instance.new("Part")
 a.Name="OPDust" a.Size=if def.mist then Vector3.new(1.3,.1,.2) else Vector3.new(.3,.2,.5) a.Transparency=1
 a.Anchored=true a.CanCollide=false a.CanQuery=false a.CanTouch=false a.CastShadow=false a.Parent=workspace.CurrentCamera
 local e=Instance.new("ParticleEmitter")
 e.Color=ColorSequence.new(Color3.fromHex(def.color[1]),Color3.fromHex(def.color[2]))
 e.LightInfluence=1 e.EmissionDirection=Enum.NormalId.Bottom e.Rotation=NumberRange.new(0,360)
 if def.mist then
  e.Size=NumberSequence.new(.15,.7) e.Transparency=NumberSequence.new(.45,1)
  e.Lifetime=NumberRange.new(.18,.28) e.Rate=45 e.Speed=NumberRange.new(3,4) e.SpreadAngle=Vector2.new(12,12)
 else
  e.EmissionDirection=Enum.NormalId.Front
  e.Size=NumberSequence.new(.24,.08) e.Transparency=NumberSequence.new(0,.4)
  e.Lifetime=NumberRange.new(.3,.6) e.Rate=45 e.Speed=NumberRange.new(2,5) e.SpreadAngle=Vector2.new(40,40)
  e.Acceleration=Vector3.new(0,-22,0)
 end
 e.Enabled=false e.Parent=a
 return a
end
local parts,frames={},{}
function P.step(dt,eye,busy,A)
 table.clear(parts) table.clear(frames)
 local now=workspace:GetServerTimeNow()
 for group,m in machines do
  local def=kinds[m.kind]
  local first=next(m.parts)
  if not first or not first.Parent then
   if first then m.parts[first]=nil end
   continue
  end
  if (m.parts[first].rest.Position-eye).Magnitude>NEAR then
   if m.dust then m.dust.ParticleEmitter.Enabled=false end
   if m.noise then A.set(m.noise,false) end
   continue
  end
  local work=m.st.work
  local x,down,speed,chips=0,0,0,false
  if m.second then
   local w=work and work[m.id.."Out"]
   local t=if w and w.model.Parent then os.clock()-w.since else 9
   local on=t<1.7
   speed=if on then 1 else 0
   -- The blade waits below the way of the wood, so the package slides through it.
   if m.kind=="Saw" then down=-.48*dip(t,.1,.4,1.5,1.9) end
   chips=on and t>.5 and t<1.3 and def.color~=nil and m.kind~="Sand"
  else
   local w=work and work[m.id]
   local ends=w and w.model.Parent and w.model:GetAttribute("End")
   if ends then
    local span,slide=w.model:GetAttribute("Span"),w.model:GetAttribute("Slide")
    local p=(now-(ends-span+slide))/math.max(span-slide-.15,.1)
    if p>0 and p<1 then
     local tip
     x,tip,speed,chips=def.work(p,w.top)
     down=tip-def.tip
    end
   end
  end
  -- Speed and place follow softly, also when the owner switches the line off or a package disappears.
  local k=1-math.exp(-dt*22)
  m.x+=(x-m.x)*k m.dip+=(down-m.dip)*k
  m.speed+=(speed-m.speed)*(1-math.exp(-dt*6))
  m.angle=(m.angle+m.speed*5*dt)%(2*math.pi)
  local idle=m.speed<.004 and math.abs(m.x)<.0005 and math.abs(m.dip)<.0005
  if not (idle and m.still) then
   m.still=idle
   for o,r in m.parts do
    if not o.Parent then m.parts[o]=nil continue end
    if busy[o] then continue end
    local at=m.st.pivot:VectorToWorldSpace(Vector3.new(if r.move==2 then m.x else 0,if r.move>0 then m.dip else 0,0)/M)
    table.insert(parts,o)
    table.insert(frames,(r.rest+at)*(if r.axis then CFrame.fromAxisAngle(r.axis,if r.ring then m.angle*.7 elseif r.fan then m.angle*2 else m.angle) else CFrame.identity))
   end
  end
  if chips and not m.dust then m.dust=dust(m,def) end
  if m.dust then
   m.dust.ParticleEmitter.Enabled=chips
   if chips then
    if not m.spot then
     -- Middle of the belt: half a metre in front of the beam, or between the tools of a second stage.
     local sum,n=Vector3.zero,0
     for _,r in m.parts do
      if r.move==1 then sum,n=m.st.pivot:PointToObjectSpace(r.rest.Position)*M+Vector3.zAxis*.5,1 break end
      if m.second and r.axis then sum+=m.st.pivot:PointToObjectSpace(r.rest.Position)*M n+=1 end
     end
     m.spot=sum/math.max(n,1)
    end
    m.dust.CFrame=m.st.pivot*CFrame.new(Vector3.new(m.spot.X+m.x,if def.mist then def.tip+m.dip-.03 else def.tip+m.dip+.1,m.spot.Z)/M)
   end
  end
  local loudly=speed>.5
  if loudly and not m.noise then m.noise=A.new(first,def.sound,loud[def.sound]*(if m.second then .5 else 1),45) m.noise.Looped=true end
  if m.noise then if m.noise.Parent then A.set(m.noise,loudly) else m.noise=nil end end
 end
 if #parts>0 then workspace:BulkMoveTo(parts,frames,Enum.BulkMoveMode.FireCFrameChanged) end
end
return P

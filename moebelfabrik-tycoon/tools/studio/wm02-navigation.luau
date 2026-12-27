-- Client road guidance. The graph is in Blender metres and never decides trade eligibility.
local roads=require(script:WaitForChild("Roads"))
local points={}
for i,v in roads.nodes do points[i]=Vector2.new(v[1],v[2]) end
local function flat(p)
 return Vector2.new((p.X-4600)*.28,-p.Z*.28)
end
local function world(p,height)
 return Vector3.new(4600+p.X/.28,height,-p.Y/.28)
end
-- ahead: how many metres of road in front of the driver the arrow looks, more at speed so that it turns before the junction.
local function nextPoint(position,destination,target,ahead)
 ahead=ahead or 10
 local hops=roads.paths[destination]
 if not hops then return target,(target-position).Magnitude*.28 end
 local origin,finish=flat(position),flat(target)
 local start,nearest,foot=1,math.huge,origin
 -- Project onto complete road segments. The closest vertex can be behind us
 -- on long driveways, which would otherwise send the driver back to the gate.
 for i,p in points do
  local j=hops[i]
  if j==0 then continue end
  local edge=points[j]-p
  local t=math.clamp((origin-p):Dot(edge)/edge:Dot(edge),0,1)
  local onRoad=p+edge*t
  local distance=(origin-onRoad).Magnitude
  if distance<nearest then
   nearest=distance
   start=j
   foot=onRoad
  end
 end
 local direct=(finish-origin).Magnitude
 if direct<12 or (hops[start]==0 and (foot-points[start]).Magnitude<4) then
  return target,direct
 end
 local length=nearest
 local chosen=if nearest>8 then foot else nil
 local prev=foot
 local i=start
 for _=1,#points do
  local edge=points[i]-prev
  local span=edge.Magnitude
  if not chosen and span>.001 and length+span>=ahead then
   chosen=prev+edge*(math.max(ahead-length,0)/span)
  end
  length+=span
  prev=points[i]
  i=hops[i]
  if i==0 then
   length+=(finish-prev).Magnitude
   break
  end
 end
 return if chosen then world(chosen,position.Y) else target,length
end
return nextPoint

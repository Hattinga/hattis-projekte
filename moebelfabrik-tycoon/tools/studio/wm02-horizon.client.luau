-- F1: city and mountains on low graphics settings. StarterPlayerScripts.WM02Horizon, only on this device.
-- Roblox draws only a few hundred studs there. Far models are shrunk towards the camera: seen from the eye they look exactly
-- the same, but they stand inside of the drawn range. On higher settings nothing is touched.
if game.PlaceId~=79033653140107 then return end
local run=game:GetService("RunService")
local input=game:GetService("UserInputService")
local far=workspace:WaitForChild("WerkstueckWM02"):WaitForChild("F1Far",60)
if not far then return end
local LOW=3        -- up to this graphics level
local NEAR=450     -- nearest point of a shrunken model. Level 1 draws up to about 500 studs, measured on the Galaxy A06 simulator
local STEP=1.06    -- a new size only after this much change
local settings=UserSettings():GetService("UserGameSettings")
local function low()
 local level=settings.SavedQualityLevel.Value
 -- 0 is automatic: phones and tablets are the weak ones there.
 return if level==0 then input.TouchEnabled and not input.MouseEnabled else level<=LOW
end
local rows={}
local function add(o)
 if o:IsA("MeshPart") and (o.Name:find("^F1H_City") or o.Name:find("^F1H_Ridge")) then
  table.insert(rows,{part=o,cf=o.CFrame,size=o.Size,scale=1})
 end
end
for _,o in far:GetDescendants() do add(o) end
far.DescendantAdded:Connect(add)
-- Distance from the eye to the box of a model.
local function reach(row,eye)
 local p,h=row.cf:PointToObjectSpace(eye),row.size/2
 return Vector3.new(math.max(math.abs(p.X)-h.X,0),math.max(math.abs(p.Y)-h.Y,0),math.max(math.abs(p.Z)-h.Z,0)).Magnitude
end
local active,nextCheck,lastEye=false,0,Vector3.one*1e6
run:BindToRenderStep("WMHorizon",Enum.RenderPriority.Camera.Value+5,function()
 local now=os.clock()
 local eye=workspace.CurrentCamera.CFrame.Position
 -- At once after a jump of the camera, for example a cut of the opening flight.
 if now>=nextCheck or active and (eye-lastEye).Magnitude>20 then
  nextCheck=now+.5
  local on=low()
  if active and not on then
   for _,row in rows do row.part.Size=row.size row.part.CFrame=row.cf row.scale=1 end
  end
  if on~=active then lastEye=Vector3.one*1e6 end
  active=on
  if on then
   for _,row in rows do
    local want=math.clamp(NEAR/math.max(reach(row,eye),1),.05,1)
    if want/row.scale>STEP or row.scale/want>STEP or want==1 and row.scale~=1 then
     row.scale=want row.part.Size=row.size*want lastEye=Vector3.one*1e6
    end
   end
  end
 end
 if not active or (eye-lastEye).Magnitude<.05 then return end
 lastEye=eye
 local parts,frames=table.create(#rows),table.create(#rows)
 for i,row in rows do
  parts[i]=row.part
  frames[i]=row.cf.Rotation+eye+(row.cf.Position-eye)*row.scale
 end
 workspace:BulkMoveTo(parts,frames,Enum.BulkMoveMode.FireCFrameChanged)
end)

--!strict
-- West workshop streams atomically. Only the local player's view changes.
local run = game:GetService("RunService")
local roof: BasePart? = nil
local frame: BasePart? = nil
local origin = Vector3.zero

local function attach(model: Instance)
    if (model.Name ~= "West01" and model.Name ~= "West02") or not model:GetAttribute("MA04Workshop") then return end
    local part = model:FindFirstChild("Roof_Shell", true)
    if part and part:IsA("BasePart") then
        origin = model:GetAttribute("FloorOrigin")
        roof = part
        frame = model:FindFirstChild("Frame_Portal",true) :: BasePart?
    end
end

workspace.ChildAdded:Connect(attach)
workspace.ChildRemoved:Connect(function(child)
    if roof and roof:IsDescendantOf(child) then roof = nil end
end)
for _,child in workspace:GetChildren() do attach(child) end

run:BindToRenderStep("WestWorkshopRoof", Enum.RenderPriority.Camera.Value + 1, function()
    local cam = workspace.CurrentCamera
    local part = roof
    if not cam or not part then return end
    local focus = (cam.Focus.Position - origin) * 0.28
    local cameraHeight = (cam.CFrame.Position.Y - origin.Y) * 0.28
    local inside = math.abs(focus.X) <= 9 and math.abs(focus.Z) <= 5.125 and focus.Y < 5.7
    local alpha = if inside then math.clamp((cameraHeight - 4.9) / 0.7, 0, 1) else 0
    if part.LocalTransparencyModifier ~= alpha then part.LocalTransparencyModifier = alpha end
    local beams=frame
    if beams then
        local fade=if part.Transparency<1 then alpha*.85 else 0
        if beams.LocalTransparencyModifier~=fade then beams.LocalTransparencyModifier=fade end
    end
end)

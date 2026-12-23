-- MA-04T · StarterPlayerScripts.WestBuild. Server owns stage, budget and distance.
-- E binding: ReplicatedStorage.Inputs.WestBuild.Build in Input Action Manager.
local Players = game:GetService("Players")
local Storage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Input = game:GetService("UserInputService")
local player = Players.LocalPlayer
local de = player.LocaleId:lower():sub(1, 2) == "de"
local function tr(german, english)
    return de and german or english
end

local steps = {
    {10, "Fundament", "Foundation"},
    {20, "Säge", "Saw"},
    {20, "Montagebank", "Assembly bench"},
    {10, "Finishplatz", "Finishing bench"},
    {10, "Packtisch, Lager & Quad", "Packing, storage & ATV"},
    {60, "Holztragwerk", "Timber frame"},
    {90, "Wände & Fenster", "Walls & windows"},
    {120, "Werkstattdach", "Workshop roof"},
    {160, "Innenausbau & Marke", "Interior & branding"},
}
local ink = Color3.fromHex("102C30")
local pine = Color3.fromHex("20494B")
local ivory = Color3.fromHex("FFF5E3")
local amber = Color3.fromHex("FFBD61")
local sage = Color3.fromHex("BCD6C9")
local mint = Color3.fromHex("93E4BB")

local function panel(parent, name, x, y, w, h, color, radius)
    local f = Instance.new("Frame")
    f.Name = name
    f.Size = UDim2.fromOffset(w, h)
    f.Position = UDim2.fromOffset(x, y)
    f.BackgroundColor3 = color
    f.BorderSizePixel = 0
    if radius then
        local c = Instance.new("UICorner")
        c.CornerRadius = UDim.new(0, radius)
        c.Parent = f
    end
    f.Parent = parent
    return f
end

local function label(parent, name, x, y, w, h, size, color, align)
    local l = Instance.new("TextLabel")
    l.Name = name
    l.BackgroundTransparency = 1
    l.Position = UDim2.fromOffset(x, y)
    l.Size = UDim2.fromOffset(w, h)
    l.Font = Enum.Font.BuilderSansBold
    l.TextSize = size
    l.TextColor3 = color
    l.TextXAlignment = align or Enum.TextXAlignment.Left
    l.TextTruncate = Enum.TextTruncate.AtEnd
    l.Text = ""
    l.Parent = parent
    return l
end

local gui = Instance.new("ScreenGui")
gui.Name = "WestConstruction"
gui.ResetOnSpawn = false
gui.Enabled = false
gui.AutoLocalize = false
gui.DisplayOrder = 5
gui.Parent = player:WaitForChild("PlayerGui")
local card = panel(gui, "Blueprint", 0, 0, 346, 144, ink, 17)
card.AnchorPoint = Vector2.new(.5, 1)
local scale = Instance.new("UIScale", card)
local border = Instance.new("UIStroke", card)
border.Color = sage
border.Transparency = .67

-- Three staggered boards echo the workshop's timber joinery.
local mark = panel(card, "Boards", 16, 15, 23, 18, ink)
for i, width in {18, 22, 14} do
    panel(mark, "Board", i == 2 and 0 or 4, (i - 1) * 6, width, 4, amber, 2)
end
local heading = label(card, "Phase", 48, 10, 178, 26, 13, sage)
local wallet = label(card, "Budget", 221, 9, 108, 27, 16, ivory, Enum.TextXAlignment.Right)
local title = label(card, "Project", 16, 35, 315, 31, 23, ivory)
local bars = {}
for i = 1, #steps do
    bars[i] = panel(card, "Step" .. i, 16 + (i - 1) * 35, 71, 30, 5, pine, 3)
end

local button = Instance.new("TextButton")
button.Name = "Build"
button.Text = ""
button.AutoButtonColor = false
button.BorderSizePixel = 0
button.Size = UDim2.fromOffset(316, 48)
button.Position = UDim2.fromOffset(15, 88)
button.Parent = card
Instance.new("UICorner", button).CornerRadius = UDim.new(0, 10)
local action = label(button, "Action", 14, 0, 210, 48, 17, ink)
local cost = label(button, "Price", 223, 0, 78, 48, 17, ink, Enum.TextXAlignment.Right)

-- A rotating chevron points along the ground, including when the pad is behind you.
local arrow = panel(button, "Direction", 13, 14, 20, 20, pine)
arrow.BackgroundTransparency = 1
for i, angle in {-46, 46} do
    panel(arrow, "Arm", i == 1 and 0 or 8, 8, 12, 4, amber, 2).Rotation = angle
end
local toast = label(gui, "Feedback", 0, 0, 322, 36, 15, ivory, Enum.TextXAlignment.Center)
toast.AnchorPoint = Vector2.new(.5, 1)
toast.BackgroundColor3 = ink
toast.BackgroundTransparency = .05
toast.Visible = false
Instance.new("UICorner", toast).CornerRadius = UDim.new(0, 10)
local toastScale = Instance.new("UIScale", toast)

local context
local stage, pendingUntil, toastUntil, finishedUntil = nil, 0, 0, 0
local hovering = false
local function message(text, color)
    toast.Text = text
    toast.TextColor3 = color
    toastUntil = os.clock() + 2.4
end

local function distanceToPad()
    local pad = player:GetAttribute("WestPad")
    local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
    if not root or typeof(pad) ~= "Vector3" then return math.huge end
    local offset = pad - root.Position
    return offset.Magnitude, offset
end

local function request()
    if not gui.Enabled or stage == nil or os.clock() < pendingUntil then return end
    local step = steps[stage + 1]
    local event = Storage:FindFirstChild("WestBuildEvent")
    if not step or not event or distanceToPad() > 12 then return end
    if stage ~= player:GetAttribute("WestStage") or (player:GetAttribute("WestMoney") or 0) < step[1] + 60 then return end
    pendingUntil = os.clock() + 1.25
    event:FireServer(stage)
end
button.Activated:Connect(request)
button.MouseEnter:Connect(function() hovering = true end)
button.MouseLeave:Connect(function() hovering = false end)
player:GetAttributeChangedSignal("WestHint"):Connect(function()
    local hint = player:GetAttribute("WestHint")
    if type(hint) == "string" and hint ~= "" then
        pendingUntil = 0
        message(de and hint or "Can't build here yet", amber)
    end
end)

local function refresh()
    local current = player:GetAttribute("WestStage")
    if type(current) ~= "number" or current < 0 or current > #steps or current % 1 ~= 0 then
        if context then context.Enabled = false end
        gui.Enabled = player:GetAttribute("WestLoadFailed") == true
        if gui.Enabled then
            title.Text = tr("Laden fehlgeschlagen", "Load failed")
            action.Text = tr("Studio neu starten", "Restart Studio")
            cost.Text = ""
            button.Active = false
        end
        stage = nil
        return
    end
    local now = os.clock()
    if current ~= stage then
        local upgraded = stage ~= nil and current > stage
        stage = current
        pendingUntil = 0
        finishedUntil = now + 4
        if upgraded then
            message(steps[stage][de and 2 or 3] .. tr(" gebaut", " built"), mint)
        end
        for i, bar in bars do
            bar.BackgroundColor3 = if i <= stage then mint elseif i == stage + 1 then amber else pine
        end
        if upgraded then
            local bar = bars[stage]
            bar.Size = UDim2.fromOffset(2, 5)
            TweenService:Create(bar, TweenInfo.new(.32, Enum.EasingStyle.Quart), {Size = UDim2.fromOffset(30, 5)}):Play()
        end
    end
    local compact = stage >= 5
    local step = steps[stage + 1]
    local money = player:GetAttribute("WestMoney") or 0
    local distance, offset = distanceToPad()
    local near = distance <= 12
    local affordable = step and money >= step[1] + 60
    local canBuy = near and affordable and now >= pendingUntil
    if context then context.Enabled = not compact and canBuy == true end
    gui.Enabled = step ~= nil or now < finishedUntil
    if not gui.Enabled then return end

    local size = gui.AbsoluteSize
    local touch = Input.TouchEnabled
    local available = if touch and size.X >= 520 then size.X - 300 else size.X - 22
    local factor = math.clamp(math.min(available / 346, size.Y / 430), .72, 1.12)
    local bottom = if touch and size.X < 520 then 148 else 14
    scale.Scale, toastScale.Scale = factor, factor
    card.Position = UDim2.new(.5, 0, 1, -bottom)
    local height = if compact then 88 else 148
    card.Size = UDim2.fromOffset(346, height)
    toast.Position = UDim2.new(.5, 0, 1, -bottom - height * factor - 7)
    toast.Visible = now < toastUntil
    mark.Visible, heading.Visible, wallet.Visible = not compact, not compact, not compact
    heading.Text = tr("WERKSTATT", "WORKSHOP") .. "   " .. stage .. " / 9"
    wallet.Text = tr("Budget  ", "Funds  ") .. money
    title.Position = UDim2.fromOffset(16, compact and 3 or 35)
    title.TextSize = compact and 16 or 23
    title.Text = (compact and (stage .. "/9    ") or "") .. (step and step[de and 2 or 3] or tr("Werkstatt fertig", "Workshop complete"))
    for i, bar in bars do bar.Position = UDim2.fromOffset(16 + (i - 1) * 35, compact and 32 or 71) end
    button.Position = UDim2.fromOffset(15, compact and 39 or 88)
    button.Size = UDim2.fromOffset(316, compact and 44 or 48)
    button.Active = canBuy == true
    button.Selectable = button.Active
    button.BackgroundColor3 = if canBuy then (hovering and Color3.fromHex("FFD593") or amber) else pine
    action.TextColor3 = canBuy and ink or ivory
    cost.TextColor3 = canBuy and ink or amber
    cost.Text = step and tr("Preis ", "Cost ") .. step[1] or ""
    arrow.Visible = not near and step ~= nil and affordable == true and offset ~= nil
    action.Position = UDim2.fromOffset(arrow.Visible and 40 or 14, compact and -2 or 0)
    action.Size = UDim2.fromOffset(arrow.Visible and 179 or 210, 48)
    if not step then
        action.Text = tr("Alle Stufen gebaut", "All upgrades built")
    elseif not affordable then
        action.Text = tr("Noch ", "Earn ") .. (step[1] + 60 - money) .. tr(" · 60 Reserve", " · reserve 60")
    elseif not near then
        action.Text = tr("Zum Bauplatz", "Go to build pad") .. (offset and ("   " .. math.ceil(distance * .28) .. " m") or "")
        local camera = workspace.CurrentCamera
        if camera and offset then
            local right = camera.CFrame.RightVector
            local forward = Vector3.yAxis:Cross(right)
            arrow.Rotation = math.deg(math.atan2(offset:Dot(right), offset:Dot(forward)))
        end
    elseif now < pendingUntil then
        action.Text = tr("Wird gebaut …", "Building …")
    else
        local key = context and not compact and Input.PreferredInput == Enum.PreferredInput.KeyboardAndMouse
        action.Text = (key and "[E]   " or "") .. tr("Jetzt bauen", "Build now")
    end
end

task.spawn(function()
    local inputs = Storage:WaitForChild("Inputs", 15)
    local west = inputs and inputs:WaitForChild("WestBuild", 15)
    local build = west and west:WaitForChild("Build", 15)
    if not build then return end
    context = west
    context.Enabled = false
    build.Pressed:Connect(function()
        if not Input:GetFocusedTextBox() and stage and stage < 5 then request() end
    end)
    refresh()
end)
for _, attr in {"WestStage", "WestMoney", "WestPad", "WestLoadFailed"} do
    player:GetAttributeChangedSignal(attr):Connect(refresh)
end
local elapsed = 0
RunService.Heartbeat:Connect(function(dt)
    elapsed += dt
    if elapsed < .1 or stage == nil or (stage == #steps and not gui.Enabled) then return end
    elapsed = 0
    refresh()
end)
refresh()


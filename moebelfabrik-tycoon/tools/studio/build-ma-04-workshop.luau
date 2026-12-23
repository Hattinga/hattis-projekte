-- MA-04, private Edit only. Source package ServerStorage.West01 stays untouched.
local storage = game:GetService("ServerStorage")
local S = 25/7
local bounds = { -- centre and size in metres relative to the floor underside
    Hall_Core = {Vector3.new(0,2.85,.1775),Vector3.new(18.25,5.7,10.605)},
    Hall_Timber = {Vector3.new(0,2.95,.6075),Vector3.new(18.41,5.5,9.405)},
    Hall_Glass = {Vector3.new(0,2.865,0),Vector3.new(16.93,2.07,10.024)},
    Roof_Shell = {Vector3.new(0,6.8963145,0),Vector3.new(18.92,2.542629,11.18)},
}
return function(mode)
    assert(game.PlaceId == 79033653140107 and game.GameId == 10776116608)
    assert(not game:GetService("RunService"):IsRunning())
    assert(mode=="apply" or mode=="revert" or mode=="measure")
    local city = workspace.CityGreybox
    local hall = city.Buildings.Tischlerei_West
    local sign = city.Signs.Tischlerei_West
    local origin = hall.Floor.Position - Vector3.yAxis * hall.Floor.Size.Y/2
    local old = workspace:FindFirstChild("West01")
    assert(not old or old:GetAttribute("MA04Workshop"), "Name occupied")
    local function check(m)
        local seen, worst, count = {}, 0, 0
        for _,p in m:GetDescendants() do
            if not p:IsA("BasePart") then continue end
            local spec = bounds[p.Name]
            assert(spec and p:IsA("MeshPart") and not seen[p.Name],p.Name)
            seen[p.Name] = true
            count += 1
            assert(p.Anchored and not (p.CanCollide or p.CanQuery or p.CanTouch))
            assert(p.CFrame.LookVector.Z > .99999 and p.CFrame.UpVector.Y > .99999)
            assert(p.Name=="Hall_Glass" or p.TextureID~="")
            local delta = (p.Position-origin)/S-spec[1]
            local extent = (p.Size/S-spec[2])/2
            worst = math.max(worst,(delta+extent).Magnitude,(delta-extent).Magnitude)
        end
        assert(count==4 and worst<.001, tostring(worst))
        return {parts=count, errorMm=worst*1000}
    end
    if mode=="measure" then return check(assert(old)) end
    if mode=="revert" then
        if not old then return "absent" end
        hall.Floor:SetAttribute("HiddenGround",old:GetAttribute("OriginalHiddenGround"))
        sign.CFrame = old:GetAttribute("OriginalSign")
        for _,p in hall:GetChildren() do
            if p:GetAttribute("WestTransparency")~=nil then
                p.Transparency = p:GetAttribute("WestTransparency")
                p:SetAttribute("WestTransparency",nil)
            end
        end
        for _,gui in sign:GetChildren() do
            if gui:GetAttribute("WestCanvas") then
                gui.CanvasSize=gui:GetAttribute("WestCanvas")
                gui:SetAttribute("WestCanvas",nil)
            end
        end
        old:Destroy()
        return "restored"
    end
    if old then return check(old) end
    local m = storage.West01:Clone()
    m:PivotTo(CFrame.identity)
    m:ScaleTo(S)
    m:PivotTo(CFrame.new(origin)*CFrame.Angles(0,math.pi,0))
    for _,p in m:GetDescendants() do
        if p:IsA("MeshPart") then
            p.Anchored,p.CanCollide,p.CanQuery,p.CanTouch = true,false,false,false
            if p.Name=="Hall_Glass" then
                p.Color=Color3.fromRGB(134,182,202)
                p.Transparency=.54
                p.CastShadow=false
            else
                p.Color=Color3.new(1,1,1)
                p.CastShadow=p.Name~="Roof_Shell"
            end
        end
    end
    local result = check(m)
    m:SetAttribute("MA04Workshop",true)
    -- Retain the same walkable ground reference for P1005Loop as the visible floor.
    m:SetAttribute("OriginalHiddenGround",hall.Floor:GetAttribute("HiddenGround"))
    hall.Floor:SetAttribute("HiddenGround",true)
    m:SetAttribute("OriginalSign",sign.CFrame)
    m:SetAttribute("FloorOrigin",origin)
    m.ModelStreamingMode=Enum.ModelStreamingMode.Atomic
    for _,p in hall:GetChildren() do
        if p:IsA("BasePart") then
            p:SetAttribute("WestTransparency",p.Transparency)
            p.Transparency=1
        end
    end
    sign.Position=origin+Vector3.new(0,5.95,5.6125)*S
    for _,gui in sign:GetChildren() do
        if gui:IsA("SurfaceGui") then
            gui:SetAttribute("WestCanvas",gui.CanvasSize)
            gui.CanvasSize=Vector2.new(1200,84)
        end
    end
    m.Parent=workspace
    return result
end

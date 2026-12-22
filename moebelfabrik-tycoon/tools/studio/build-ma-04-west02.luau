-- MA-04T: only use the approved workshop after all seven visual meshes pass.
-- A failed load leaves the current hall intact. Coordinates in GLB metres.
local storage=game:GetService("ServerStorage")
local specs={
    Floor_Slab={-9,0,-5,9,.2,5},
    Frame_Portal={-9.125,0,-5.125,9.125,5.7,5.68},
    Hall_Core={-9.235,.2,-5.125,9.235,5.38,5.43},
    Hall_Glass={-9.04,1.17,-5.017,9.04,5.21,5.017},
    Roof_Shell={-10.3,5.7,-6.07,10.3,9.93,6.54},
    Detail_Badge={-9.095,.2,5.125,9.095,5.96,6.35},
    Detail_Fittings={-8.015,.0575,-4.82,8.015,2.965,6.25},
}
return function()
    assert(game.PlaceId==79033653140107 and game.GameId==10776116608)
    if workspace:FindFirstChild("West02") then return workspace.West02 end
    local source=storage:FindFirstChild("West02")
    local package=if source then source:Clone() else game:GetService("InsertService"):LoadAsset(103489759885233)
    local result=Instance.new("Model")
    result.Name="West02"
    result.ModelStreamingMode=Enum.ModelStreamingMode.Atomic
    local city=workspace.CityGreybox
    local slab=city.Buildings.Tischlerei_West.Floor
    local origin=slab.Position-Vector3.yAxis*slab.Size.Y/2
    local seen={}
    local count=0
    local worst=0
    for _,p in package:GetDescendants() do
        assert(not p:IsA("LuaSourceContainer"),"Unexpected code in West02")
        if not p:IsA("BasePart") then continue end
        local b=specs[p.Name]
        assert(p:IsA("MeshPart") and b and not seen[p.Name],"Unexpected mesh "..p.Name)
        seen[p.Name]=true
        count+=1
        local lo=Vector3.new(b[1],b[2],b[3])
        local hi=Vector3.new(b[4],b[5],b[6])
        local size=hi-lo
        local scale=p.Size.X/size.X
        assert((p.Size/scale-size).Magnitude<.002,"Mesh proportions "..p.Name)
        p.Anchored=true
        p.CanCollide,p.CanQuery,p.CanTouch=false,false,false
        p.Size=size/.28
        p.CFrame=CFrame.new(origin+(lo+hi)/.56)*CFrame.Angles(0,math.pi,0)
        p.Color=Color3.new(1,1,1)
        p.CastShadow=p.Name~="Roof_Shell" and p.Name~="Hall_Glass"
        if p.Name=="Hall_Glass" then
            p.Color=Color3.fromRGB(246,199,139)
            p.Transparency=.63
        else
            local surface=p:FindFirstChildWhichIsA("SurfaceAppearance")
            assert(p.TextureID~="" or (surface and surface.ColorMap~=""),"Missing texture "..p.Name)
        end
        local centre=(p.Position-origin)*.28
        worst=math.max(worst,(centre-p.Size*.14-lo).Magnitude,(centre+p.Size*.14-hi).Magnitude)
        p.Parent=result
    end
    assert(count==7 and worst<.001,"Invalid workshop bounds")
    result:SetAttribute("FloorOrigin",origin)
    result:SetAttribute("MA04Workshop",true)
    result:SetAttribute("HullErrorMm",worst*1000)
    local sign=city.Signs.Tischlerei_West
    sign.Size=Vector3.new(4.12,.88,.015)/.28
    sign.CFrame=CFrame.new(origin+Vector3.new(.73,5.24,6.035)/.28)
    sign.Color=Color3.fromHex("10363B")
    for _,g in sign:GetChildren() do
        if g:IsA("SurfaceGui") then
            g.CanvasSize=Vector2.new(824,176)
            local label=g:FindFirstChildWhichIsA("TextLabel",true)
            if label then
                label.Text="TISCHLEREI WEST"
                label.TextColor3=Color3.fromHex("FFF0D7")
                label.BackgroundTransparency=1
            end
        end
    end
    if workspace:FindFirstChild("West01") then
        local prior=workspace.West01
        prior.Name="West01Archive"
        prior.Parent=storage
    end
    slab:SetAttribute("HiddenGround",true)
    result.Parent=workspace
    package:Destroy()
    return result
end

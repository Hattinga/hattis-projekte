-- MA-04T · Studio prototype for a single workshop owner. No production datastore.
if game.PlaceId ~= 79033653140107 or game.GameId ~= 10776116608 then return end
if not game:GetService("RunService"):IsStudio() then return end
if workspace:GetAttribute("WestTycoon") ~= true or game.ServerScriptService.P0909DeviceQA:GetAttribute("StudioTrial") then return end
local storage=game:GetService("ServerStorage")
local players=game:GetService("Players")
local remote=game.ReplicatedStorage:WaitForChild("WestBuildEvent")
local line=workspace.P02Line
local hall=workspace.CityGreybox.Buildings.Tischlerei_West
local sign=workspace.CityGreybox.Signs.Tischlerei_West
local vehicle=workspace.P02Vehicle
local origin=hall.Floor.Position-Vector3.yAxis*hall.Floor.Size.Y/2
local function at(x,y,z) return origin+Vector3.new(x,y,z)/.28 end
local restoring={}
local function hide(obj,property,value,stage)
    local original=obj[property]
    if value==original then return end
    obj[property]=value
    restoring[stage]=restoring[stage] or {}
    table.insert(restoring[stage],function() obj[property]=original end)
end
local function lock(p,stage,solid)
    if p:IsA("BasePart") then
        hide(p,"Transparency",1,stage)
        if solid then
            hide(p,"CanCollide",false,stage)
            hide(p,"CanTouch",false,stage)
            hide(p,"CanQuery",false,stage)
        end
    elseif p:IsA("SurfaceGui") or p:IsA("ProximityPrompt") then
        hide(p,"Enabled",false,stage)
    end
end
local function lockTree(root,stage)
    for _,p in root:GetDescendants() do
        -- Runtime status boards replace the fixed engineering labels.
        if p:IsA("BasePart") and p.Name=="Label" then
            p.Transparency=1
        elseif p:IsA("SurfaceGui") and p.Parent.Name=="Label" then
            p.Enabled=false
        else
            lock(p,stage,true)
        end
    end
end
hall.Floor:SetAttribute("HiddenGround",true)
for _,p in hall:GetChildren() do
    if p:IsA("BasePart") then
        p.Transparency=1
        lock(p,if p==hall.Floor then 1 else 7,true)
    end
end
for n,stage in {Saege=2,Montage=3,Finish=4,Packen=5} do
    lockTree(line.Stations[n],stage)
    lockTree(workspace.P02LineArt[n],stage)
end
lockTree(line.Stores,5)
for _,folder in {line.Route,line.Connections} do
    for _,p in folder:GetDescendants() do
        if p:IsA("BasePart") then p.Transparency=1 end
        if p:IsA("SurfaceGui") then p.Enabled=false end
    end
end
for _,p in vehicle:GetDescendants() do
    if p:IsA("BasePart") and (p.Name=="Chassis" or p.Name=="Deck" or p.Name:match("^Wheel")) then hide(p,"Anchored",true,5) end
    if p:IsA("Seat") or p:IsA("VehicleSeat") then hide(p,"Disabled",true,5) end
    lock(p,5,true)
end
local levels={Floor=1, Frame=6, Hall=7, Roof=8, Detail=9}
local model=workspace:FindFirstChild("West02")
if not model then
    local ok,res=pcall(require(storage.ToolRun.MA04West02))
    if ok then model=res else warn("West02 unavailable, using local prototype",res) end
end
if model then
    for _,p in model:GetDescendants() do
        if p:IsA("MeshPart") then lock(p,assert(levels[p.Name:match("^([^_]+)")]),false) end
    end
else
    -- Offline view while the new model is unavailable. Use the existing physical slab.
    hall.Floor.Transparency=0
    hide(hall.Floor,"Transparency",1,1)
    for _,p in workspace.West01:GetDescendants() do
        if p:IsA("MeshPart") then
            lock(p,if p.Name=="Roof_Shell" then 8 elseif p.Name=="Hall_Timber" then 6 else 7,false)
        end
    end
    restoring[7]=restoring[7] or {}
    table.insert(restoring[7],function() hall.Floor.Transparency=1 end)
end
lock(sign,9,false)
for _,g in sign:GetChildren() do lock(g,9,false) end
local site=Instance.new("Folder")
site.Name="WestConstruction"
site.Parent=workspace
local function marker(name,pos,size,color,material)
    local p=Instance.new("Part")
    p.Name=name
    p.Anchored=true
    p.CanCollide,p.CanQuery,p.CanTouch=false,false,false
    p.Size=size/.28
    p.Position=pos
    p.Color=Color3.fromHex(color)
    p.Material=material or Enum.Material.SmoothPlastic
    p.Parent=site
    return p
end
local outline={}
for _,x in {-1,1} do
    for _,z in {-1,1} do
        table.insert(outline,marker("Corner",at(8.97*x,.19,4.35*z),Vector3.new(.06,.035,1.3),"FFC16C",Enum.Material.Neon))
        table.insert(outline,marker("Corner",at(8.35*x,.19,4.97*z),Vector3.new(1.3,.035,.06),"FFC16C",Enum.Material.Neon))
    end
end
-- Approach each station from its free side, outside the future collision hull.
local sites={
    at(-4.9,.12,7.4), at(-3.9,.26,-1.58), at(3.9,.26,-1.58),
    at(3.9,.26,.82), at(-4.1,.26,.82), at(-4.9,.12,7.4),
    at(-4.9,.12,7.4), at(-4.9,.12,7.4), at(-4.9,.12,7.4),
}
local pad=sites[1]
local function disc(d,h,c)
    local p=marker("Build",pad+Vector3.yAxis*h,Vector3.new(.04,d,d),c)
    p.Shape=Enum.PartType.Cylinder
    p.Orientation=Vector3.new(0,0,90)
end
disc(1.70,0,"133C40")
disc(1.58,.12,"EFB05B")
disc(1.41,.23,"164047")
for _,size in {Vector3.new(.19,.035,1.05),Vector3.new(1.05,.035,.19)} do
    marker("Plus",pad+Vector3.yAxis*.35,size,"FFE4A9",Enum.Material.Neon)
end
workspace:SetAttribute("P06LoadingDemo",true)
-- Dedicated per-player Studio progress. Never reuse a route-test scope.
if not workspace:GetAttribute("WestPractice") and not workspace:GetAttribute("P0607ResumeScope") then
    workspace:SetAttribute("P0607ResumeScope","P0607_86db40fb8a2845048d5c7c25b5bb9990")
end
local owner=players:GetPlayers()[1] or players.PlayerAdded:Wait()
local char=owner.Character or owner.CharacterAdded:Wait()
char:WaitForChild("HumanoidRootPart")
char:PivotTo(CFrame.lookAt(pad+Vector3.new(0,3.8,6),at(0,1.1,0)))
owner:SetAttribute("WestPad",pad)
task.spawn(function()
    local ok,err=pcall(require,storage.ToolRun.LineDemo)
    if not ok then
        warn("West startup",err)
        owner:SetAttribute("WestLoadFailed",true)
        owner:SetAttribute("WestHint","Werkstatt konnte nicht geladen werden")
    end
end)
local build=storage:WaitForChild("WestBuild",45)
if not build then return end
local current=-1
local function sync(info)
    if info.stage>current then
        for i=current+1,info.stage do
            for _,show in restoring[i] or {} do show() end
            if i==1 then for _,p in outline do p:Destroy() end end
            if i==5 then require(game.ServerScriptService.Factory.Vehicles).useServerPhysics(vehicle) end
            if i==9 then site:Destroy() end
        end
        local target=sites[info.stage+1]
        if target and target~=pad then
            for _,p in site:GetChildren() do
                if p.Name~="Corner" then p.Position+=target-pad end
            end
            pad=target
            owner:SetAttribute("WestPad",pad)
        end
        current=info.stage
        owner:SetAttribute("WestStage",current)
    end
    if info.money~=owner:GetAttribute("WestMoney") then owner:SetAttribute("WestMoney",info.money) end
end
sync(build:Invoke(owner,"status"))
local nextBuy=0
remote.OnServerEvent:Connect(function(player,expected)
    if player~=owner or expected~=current or current>=9 or os.clock()<nextBuy then return end
    local body=player.Character and player.Character:FindFirstChild("HumanoidRootPart")
    local humanoid=player.Character and player.Character:FindFirstChildOfClass("Humanoid")
    if not body or not humanoid or humanoid.Health<=0 or (body.Position-pad).Magnitude>12 then return end
    nextBuy=os.clock()+.55
    local result=build:Invoke(owner,"buy",expected)
    sync(result)
    if result.reason then owner:SetAttribute("WestHint",result.reason) end
end)
while owner.Parent and build.Parent do
    task.wait(1)
    if owner.Parent and build.Parent then sync(build:Invoke(owner,"status")) end
end

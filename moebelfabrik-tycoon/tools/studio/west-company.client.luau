-- Company plan: separate real investments from future map work.
local player=game.Players.LocalPlayer
local de=player.LocaleId:sub(1,2)=="de"
local function tr(a,b) return if de then a else b end
local gui=Instance.new("ScreenGui")
gui.Name="WestCompany"
gui.ResetOnSpawn=false
gui.DisplayOrder=20
gui.Parent=player:WaitForChild("PlayerGui")
local function widget(parent,class,x,y,w,h,hex,txt,size)
    local f=Instance.new(class)
    f.BorderSizePixel=0
    f.Size=UDim2.fromOffset(w,h)
    f.Position=UDim2.fromOffset(x,y)
    f.BackgroundColor3=Color3.fromHex(hex)
    if txt then
        f.Text=txt
        f.Font=Enum.Font.GothamBold
        f.TextSize=size
        f.TextColor3=Color3.fromHex("FFF3DC")
        if class=="TextLabel" then
            f.TextXAlignment=Enum.TextXAlignment.Left
            f.BackgroundTransparency=1
        end
    end
    local c=Instance.new("UICorner")
    c.CornerRadius=UDim.new(0,10)
    c.Parent=f
    f.Parent=parent
    return f
end
local toggle=widget(gui,"TextButton",12,0,124,44,"133C40",tr("Firmenplan  +","Company  +"),15)
toggle.Position=UDim2.new(0,12,.48,0)
toggle.AnchorPoint=Vector2.new(0,.5)
local sheet=widget(gui,"Frame",0,0,504,360,"102D30")
sheet.AnchorPoint=Vector2.new(.5,.5)
sheet.Position=UDim2.fromScale(.5,.5)
sheet.Visible=false
local scale=Instance.new("UIScale",sheet)
local close=widget(sheet,"TextButton",448,10,44,44,"275055","×",25)
local title=widget(sheet,"TextLabel",20,10,400,40,"FFFFFF",tr("Vom Bauplatz zum Werk","From plot to factory"),23)
local money=widget(sheet,"TextLabel",20,49,460,24,"FFFFFF","",14)
money.TextColor3=Color3.fromHex("FFBD63")
local goals={
    {1,5,"Produktion aufbauen","Set up production","Fundament, vier Stationen, Lager und Quad","Foundation, four stations, storage and ATV"},
    {6,9,"Halle ausbauen","Expand the workshop","Tragwerk, Glasfassade, Dach und Innenausbau","Frame, glass walls, roof and interior"},
    {0,0,"Personal & Fördertechnik","Staff & conveyors","H am Fertiglager (120) · B an der Säge (200)","H at finished storage (120) · B at the saw (200)"},
    {0,0,"Industriegebiet","Industrial estate","Eigene Lagerhalle, Lkw-Rampe und weitere Werke","Warehouse, truck dock and additional factories"}
}
local rows={}
for i,g in goals do
    local row=widget(sheet,"Frame",14,80+(i-1)*67,476,61,"1D4244")
    local num=widget(row,"TextLabel",12,4,36,28,"FFFFFF","0"..i,15)
    num.TextColor3=Color3.fromHex("8DDCBB")
    widget(row,"TextLabel",48,4,292,26,"FFFFFF",tr(g[3],g[4]),16)
    local detail=widget(row,"TextLabel",12,30,452,23,"FFFFFF",tr(g[5],g[6]),13)
    detail.TextColor3=Color3.fromHex("C5D8CF")
    rows[i]=widget(row,"TextLabel",330,4,134,26,"FFFFFF","",13)
    rows[i].TextXAlignment=Enum.TextXAlignment.Right
    rows[i].TextColor3=Color3.fromHex("FFCD84")
end
local function update()
    local stage=player:GetAttribute("WestStage")
    toggle.Visible=stage~=nil and not sheet.Visible
    if not stage then return end
    scale.Scale=math.min(1.13,(gui.AbsoluteSize.X-16)/504,(gui.AbsoluteSize.Y-12)/360)
    money.Text=tr("Baukasse  ","Funds  ")..(player:GetAttribute("WestMoney") or 0)..tr("    /    60 für den Holzeinkauf reserviert","    /    60 reserved for wood")
    rows[1].Text=math.min(stage,5).." / 5"
    rows[2].Text=math.max(stage-5,0).." / 4"
    rows[3].Text=if stage>=5 then tr("Verfügbar","Available") else tr("Ab Stufe 5","At tier 5")
    rows[4].Text=tr("In Planung","Planned")
end
toggle.Activated:Connect(function() sheet.Visible=true update() end)
close.Activated:Connect(function() sheet.Visible=false update() end)
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(update)
player:GetAttributeChangedSignal("WestStage"):Connect(update)
player:GetAttributeChangedSignal("WestMoney"):Connect(update)
update()
-- Only show boards that fit on screen. Prefer an active station over an empty one.
local names={
    Status_Saege=tr("Säge","Saw"), Status_Montage=tr("Montage","Assembly"),
    Status_Finish=tr("Finish","Finish"), Status_Packen=tr("Packen","Packing"),
}
local elapsed=0
game:GetService("RunService").RenderStepped:Connect(function(dt)
    elapsed+=dt
    if elapsed<.12 or (player:GetAttribute("WestStage") or 0)<5 then return end
    elapsed=0
    local camera=workspace.CurrentCamera
    local demo=workspace:FindFirstChild("P0509LineDemo")
    local signs=demo and demo:FindFirstChild("Signs")
    if not camera or not signs then return end
    local candidates={}
    for _,board in signs:GetChildren() do
        if not board:IsA("BillboardGui") then continue end
        local part=board.Adornee
        if not part or board.Name=="Recipe" then
            board.Enabled=false
            continue
        end
        local pos=part.Position+board.StudsOffsetWorldSpace
        local pt,visible=camera:WorldToViewportPoint(pos)
        local d=(pos-camera.CFrame.Position).Magnitude
        if not visible or d>board.MaxDistance or sheet.Visible then
            board.Enabled=false
            continue
        end
        local empty=board:GetAttribute("StatusCode")=="INPUT_MISSING"
        local head=board:FindFirstChild("Head")
        local detail=board:FindFirstChild("Detail")
        if not head or not detail then continue end
        if empty and names[board.Name] then
            head.AutoLocalize=false
            head.Text=names[board.Name]
        end
        head.BackgroundColor3=Color3.fromHex("102F32")
        detail.BackgroundColor3=Color3.fromHex("1B4649")
        local compact=empty and d>16
        head.Size=UDim2.fromScale(1,if compact then 1 else .55)
        detail.Visible=not compact
        board.Size=if compact then UDim2.fromOffset(94,22) else UDim2.fromOffset(140,44)
        table.insert(candidates,{board=board,pt=pt,priority=d+(if empty then 50 else 0)})
    end
    table.sort(candidates,function(a,b) return a.priority<b.priority end)
    local shown={}
    for _,item in candidates do
        local fits=true
        for _,other in shown do
            local delta=item.pt-other.pt
            local space=(item.board.Size.X.Offset+other.board.Size.X.Offset)*.5
            if math.abs(delta.X)<space+5 and math.abs(delta.Y)<48 then fits=false break end
        end
        item.board.Enabled=fits
        if fits then table.insert(shown,item) end
    end
end)

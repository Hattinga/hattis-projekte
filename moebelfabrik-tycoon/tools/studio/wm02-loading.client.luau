-- WM-02C. The screen stays until map, save, plot and controls are there and every model, picture and sound around them is loaded.
local run=game:GetService("RunService")
if game.PlaceId~=79033653140107 then return end
local first=game:GetService("ReplicatedFirst")
local player=game:GetService("Players").LocalPlayer
local pg=player:WaitForChild("PlayerGui")
local L=require(first:WaitForChild("WMText"))
local Icons=require(first:WaitForChild("WMIcons"))
local Audio=require(first:WaitForChild("WMAudio"))
-- Everything that has to be fetched. Parts of the map arrive one after another (streaming), so the map is searched until
-- nothing new turns up. An asset that fails is tried once more and then left out, one broken file must not lock anybody out.
local provider=game:GetService("ContentProvider")
local assets={done=0,total=0,failed=0,moved=os.clock(),ready=false}
local fetched={}
local function fetch(list)
 assets.total+=#list
 local open,at=0,1
 for _=1,8 do
  open+=1
  task.spawn(function()
   while at<=#list do
    local from=at
    at+=20
    local chunk=table.move(list,from,math.min(from+19,#list),1,{})
    local broken={}
    pcall(provider.PreloadAsync,provider,chunk,function(id,state)
     if state==Enum.AssetFetchStatus.Failure or state==Enum.AssetFetchStatus.TimedOut then broken[id]=true end
    end)
    if next(broken) then
     broken={}
     pcall(provider.PreloadAsync,provider,chunk,function(id,state) if state~=Enum.AssetFetchStatus.Success then broken[id]=true end end)
     for id in broken do assets.failed+=1 warn("WM asset missing",id) end
    end
    assets.done+=#chunk
    assets.moved=os.clock()
   end
   open-=1
  end)
 end
 while open>0 do task.wait() end
end
-- Pictures of the HUD and sounds need no map and start at once.
local interface=false
task.spawn(function()
 local list={}
 for _,id in Icons.sheets do
  local image=Instance.new("ImageLabel")
  image.Image=id
  table.insert(list,image)
 end
 for _,id in Audio.ids do
  local sound=Instance.new("Sound")
  sound.SoundId=id
  table.insert(list,sound)
 end
 fetch(list)
 interface=true
end)
-- Second value: whether something of the map itself is among it. Factories, figures and the goods in front of the camera change
-- all the time.
local function fresh()
 local list,fixed={},false
 local moving={}
 local world=workspace:FindFirstChild("WerkstueckWM02")
 for _,plot in if world then world:GetChildren() else {} do table.insert(moving,plot:FindFirstChild("Business")) end
 for _,p in game:GetService("Players"):GetPlayers() do table.insert(moving,p.Character) end
 table.insert(moving,workspace.CurrentCamera)
 local function moves(o)
  for _,m in moving do if o:IsDescendantOf(m) then return true end end
  return false
 end
 for _,o in workspace:GetDescendants() do
  local key=if o:IsA("MeshPart") then o.MeshId..o.TextureID elseif o:IsA("Decal") then o.Texture elseif o:IsA("SurfaceAppearance") and o.Parent:IsA("MeshPart") then "Surface"..o.Parent.MeshId else ""
  if key~="" and not fetched[key] then
   fetched[key]=true
   table.insert(list,o)
   fixed=fixed or not moves(o)
  end
 end
 return list,fixed
end
local function fetchMap(root)
 pcall(player.RequestStreamAroundAsync,player,root.Position,20)
 local ok,why=pcall(function()
  local quiet=0
  while quiet<8 do -- more than two seconds without anything new, streaming has short gaps
   local list,fixed=fresh()
   if #list>0 then fetch(list) end
   -- A running factory shows a new piece now and then, that is no reason to wait. Every new piece of the map is one.
   if fixed or #list>15 then quiet=0 else quiet+=1 task.wait(.3) end
  end
 end)
 if not ok then warn("WM loading",why) end
 while not interface do task.wait() end
 assets.ready=true
end
local function t(key) return L.text(player:GetAttribute("WMLanguage") or L.detect(player.LocaleId),key) end
-- The picture fills the whole screen, the empty second gui only measures the notch and the rounded corners.
local function screen(name,insets)
 local g=Instance.new("ScreenGui")
 g.AutoLocalize=false
 g.Name=name
 g.ResetOnSpawn=false
 g.ScreenInsets=insets
 g.ClipToDeviceSafeArea=false
 g.DisplayOrder=500
 g.ZIndexBehavior=Enum.ZIndexBehavior.Sibling
 return g
end
local gui=screen("WerkLoading",Enum.ScreenInsets.None)
local safe=screen("WerkLoadingSafe",Enum.ScreenInsets.DeviceSafeInsets)
local rgb=Color3.fromHex
local function rect(parent,x,y,w,h,color,radius,kind)
 local f=Instance.new(kind or "Frame")
 f.BorderSizePixel=0
 if color then f.BackgroundColor3=rgb(color) else f.BackgroundTransparency=1 end
 f.Position=UDim2.fromOffset(x,y)
 f.Size=UDim2.fromOffset(w,h)
 if radius then Instance.new("UICorner",f).CornerRadius=UDim.new(0,radius) end
 f.Parent=parent
 return f
end
-- The catalog of the HUD uses heavy Nunito, but the client has to download that weight. Gotham is always there, so the text
-- starts with it and changes over once Nunito has arrived. Gotham is wider and is set smaller.
local NUNITO=Font.new("rbxasset://fonts/families/Nunito.json",Enum.FontWeight.Heavy)
local arrived=false
local texts={}
local function write(o,size)
 o.Font=Enum.Font.GothamBlack
 o.TextSize=math.round(size*.8)
 texts[o]=size
end
local function label(parent,x,y,w,h,msg,size,color,align)
 local l=rect(parent,x,y,w,h,nil,nil,"TextLabel")
 l.Text=msg
 write(l,size)
 l.TextColor3=rgb(color)
 l.TextXAlignment=align or Enum.TextXAlignment.Center
 return l
end
local LEFT,RIGHT=Enum.TextXAlignment.Left,Enum.TextXAlignment.Right
-- Evenly spread colors, soft from one to the next.
local function blend(f,turn,...)
 local list,keys={...},{}
 for i,c in list do keys[i]=ColorSequenceKeypoint.new((i-1)/(#list-1),rgb(c)) end
 f.BackgroundColor3=rgb("FFFFFF")
 f.BackgroundTransparency=0
 local g=Instance.new("UIGradient",f)
 g.Color=ColorSequence.new(keys)
 g.Rotation=turn
end
-- Hard steps instead: two of them are the light and the dark side of a low-poly body, many are stripes.
local function facets(f,turn,...)
 local list,keys={...},{}
 for i,c in list do
  table.insert(keys,ColorSequenceKeypoint.new(if i==1 then 0 else (i-1)/#list+.002,rgb(c)))
  table.insert(keys,ColorSequenceKeypoint.new(i/#list,rgb(c)))
 end
 f.BackgroundColor3=rgb("FFFFFF")
 f.BackgroundTransparency=0
 local g=Instance.new("UIGradient",f)
 g.Color=ColorSequence.new(keys)
 g.Rotation=turn
 return f
end
local function fade(f,turn,from,to)
 local g=Instance.new("UIGradient",f)
 g.Transparency=NumberSequence.new(from,to)
 g.Rotation=turn
 return f
end
local function disc(parent,x,y,d,color,clear)
 local f=rect(parent,x-d/2,y-d/2,d,d,color,d/2)
 f.BackgroundTransparency=clear or 0
 return f
end
-- A square on its tip with a sunny and a shady side: mountains and tree tops.
local function peak(parent,x,y,d,light,dark,radius)
 local f=rect(parent,x-d/2,y-d/2,d,d,light,radius)
 f.Rotation=45
 return facets(f,-45,light,dark)
end
-- Lists of plain boxes: x, y, width, height, color, radius, rotation.
local function boxes(parent,list)
 for _,b in list do
  local f=rect(parent,b[1],b[2],b[3],b[4],b[5],b[6])
  if b[7] then f.Rotation=b[7] end
 end
end

local root=rect(gui,0,0,0,0,"FFFFFF")
root.Active=true
-- The evening sky of the yard. The horizon is near the middle of the screen.
local sky=Instance.new("UIGradient",root)
sky.Color=ColorSequence.new({ColorSequenceKeypoint.new(0,rgb("3F6FB4")),ColorSequenceKeypoint.new(.22,rgb("8FA3C4")),ColorSequenceKeypoint.new(.38,rgb("F6B98A")),ColorSequenceKeypoint.new(.54,rgb("FFDD93")),ColorSequenceKeypoint.new(1,rgb("FFE9BD"))})
sky.Rotation=90
local scale=Instance.new("UIScale",root)

-- Three scenes, drawn entirely with UI. Zero is the lower edge of the picture in the middle, up is negative. The picture is 368
-- high and up to 1240 wide. A scene is a set of layers, the nearer ones move faster. The size makes one unit a thousandth of
-- the scale, offsets only know whole numbers and would jerk.
local stage=rect(root,0,0,1000,1000)
local zoom=Instance.new("UIScale",stage)
local scenes={}
local function scene(way)
 local s={at=rect(stage,0,0,1000,1000),way=way,layers={}}
 s.at.Visible=#scenes==0
 table.insert(scenes,s)
 return s
end
local function layer(s,depth)
 local f=rect(s.at,0,0,1000,1000)
 table.insert(s.layers,{at=f,depth=depth})
 return f
end

-- Scene 1: the yard in the evening sun.
local yard=scene(-1)
local far=layer(yard,.12)
disc(far,300,-232,330,"FFF0B8",.88)
disc(far,300,-232,190,"FFF0B8",.72)
disc(far,300,-232,96,"FFF8DC")
peak(far,-470,-90,210,"D9A08C","B98490")
peak(far,560,-80,190,"E8B08C","C4908E")
local town=layer(yard,.28)
for i,h in {92,140,112,176,128,150,104,74,120} do
 facets(rect(town,-640+(i-1)*62+(if i>5 then 510 else 0),-120-h,52,h+10,"FFFFFF"),0,"F2BC8E","D3947F")
end
local hills=layer(yard,.5)
boxes(hills,{{-820,-150,640,120,"B9A654",nil,-5},{-260,-168,620,120,"A79A4C",nil,4},{240,-172,640,120,"C2AC58",nil,-6}})
for _,c in {{-590,-168,64},{-520,-160,48},{500,-172,70},{568,-164,52},{640,-176,82}} do
 rect(hills,c[1]-4,c[2],8,70,"6B4630")
 peak(hills,c[1],c[2]-8,c[3],"D9A23E","8C7A35",10)
end
local base=layer(yard,1)
local smoke={}
for i=1,3 do smoke[i]=disc(base,0,0,20,"FFF1DC") smoke[i].UICorner.CornerRadius=UDim.new(.5,0) end
blend(rect(base,-800,-128,1600,140),90,"8A7468","4C4A58","2F3040")
boxes(base,{{-302,-330,28,120,"C9573F"},{-308,-336,40,12,"8E3A2B"},{-302,-306,28,9,"F6EBDD"}})
-- Sawtooth roof: turned slabs, their lower half lies behind the wall.
for i=0,5 do
 local tooth=facets(rect(base,-352+i*104,-250,116,44),90,"26324F","1B2540")
 tooth.Rotation=-22
 blend(rect(tooth,14,7,84,14),0,"FFF3C8","F2A45C")
end
blend(rect(base,-360,-228,640,112),0,"FFF6E6","F3D9B6")
boxes(base,{{-368,-236,656,20,"2F55E0"},{-368,-218,656,5,"1C2745"},{-360,-124,640,10,"1C2745"},{-336,-198,112,74,"B0713F"}})
facets(rect(base,-336,-198,112,74),0,"C58348","AC6C39","C58348","AC6C39","C58348","AC6C39","C58348")
-- Shop windows with light in them, awnings above.
for _,x in {-200,-94} do
 blend(rect(base,x,-186,90,58),90,"FFE7A6","F7B765")
 rect(base,x+43,-186,4,58,"1C2745")
 facets(rect(base,x-5,-202,100,20,"FFFFFF"),0,"2F55E0","FFF8EC","2F55E0","FFF8EC","2F55E0","FFF8EC","2F55E0")
end
-- The gate tower with the chair of the company.
boxes(base,{{30,-272,172,156,"2F55E0"},{30,-272,16,156,"4F74F2"},{48,-198,136,82,"1C2745"}})
blend(rect(base,56,-190,120,74),90,"FFDE93","E98F4A")
boxes(base,{{56,-172,120,3,"1C2745"},{56,-154,120,3,"1C2745"},{103,-262,6,50,"FFFFFF"},{103,-236,30,6,"FFFFFF"},{127,-236,6,24,"FFFFFF"}})
-- Light falling out of the gate, long shadows, the road.
fade(rect(base,56,-116,120,70,"FFD27A"),90,.45,1)
fade(rect(base,-360,-116,390,26,"1B1A28"),90,.45,1)
for i=0,6 do rect(base,-680+i*220,-34,110,6,"F6E3C4").BackgroundTransparency=.35 end
local truck=rect(base,0,0,0,0)
fade(rect(truck,-8,-12,250,26,"14131F",12),0,.35,.75)
boxes(truck,{{60,-112,176,94,"FFF9EE"},{60,-52,176,16,"2F55E0"},{0,-24,236,12,"1C2745"},{4,-82,54,62,"E4472F",8}})
facets(rect(truck,60,-112,176,8,"FFFFFF"),90,"FFFFFF","E9D6BC")
blend(rect(truck,10,-74,28,26),0,"FFF3CF","9FB9D6")
boxes(truck,{{140,-102,5,38,"26221E"},{140,-82,24,5,"26221E"},{159,-82,5,18,"26221E"},{0,-38,8,9,"FFF0A8"}})
for _,x in {30,170,206} do disc(truck,x,-12,30,"17161F") disc(truck,x,-12,12,"C9BFB2") end
local near=layer(yard,1.8)
-- Timber in front of the camera, out of the light.
boxes(near,{{430,-44,300,12,"2A2028"},{440,-32,18,40,"2A2028"},{620,-32,18,40,"2A2028"},{444,-62,270,16,"5A3B2C"},{452,-80,240,16,"6E4931"},{474,-98,214,16,"5A3B2C"},{452,-82,240,3,"F2A45C"}})

-- Scene 2: the line inside the hall.
local hall=scene(1)
local wall=layer(hall,.4)
blend(rect(wall,-760,-460,1520,480),90,"1D2238","343450","4A3F50")
for i=0,4 do
 local x=-560+i*250
 blend(rect(wall,x,-340,150,170),90,"FFF0BE","FFC873","EF9552")
 boxes(wall,{{x+72,-340,6,170,"232840"},{x,-262,150,5,"232840"}})
end
boxes(wall,{{-760,-372,1520,16,"121628"},{-760,-404,1520,8,"121628"}})
for i=0,4 do
 local x=-600+i*280
 rect(wall,x,-392,150,7,"121628").Rotation=-14
 fade(rect(wall,x-60,-330,120,420,"FFD78C"),90,.8,1).Rotation=24
end
local line=layer(hall,1)
blend(rect(line,-800,-116,1600,130),90,"7A5A50","4A3A44","2B2630")
for i=0,3 do fade(rect(line,-560+i*300,-110,170,70,"FFC873"),90,.6,1).Rotation=-12 end
boxes(line,{{-800,-146,1600,14,"1C2745"},{-800,-146,1600,4,"5B78E8"}})
for i=0,6 do rect(line,-600+i*200,-132,10,44,"1C2745") end
-- Goods on the belt: boards, the raw stool, the red stool. They change inside the machines.
local WOOD,RED,GAP,COUNT,SPEED=rgb("F0BE7C"),rgb("E4472F"),200,7,46
local goods={}
for i=1,COUNT do
 local g=rect(line,0,0,0,0)
 local boards,stool=rect(g,0,0,0,0),rect(g,0,0,0,0)
 boxes(boards,{{-32,-9,64,7,"E3A964"},{-28,-18,62,7,"F0BE7C"}})
 local parts={}
 for k,r in {{-24,-48,48,8},{-20,-40,7,40},{13,-40,7,40},{-14,-20,28,5}} do parts[k]=rect(stool,r[1],r[2],r[3],r[4],"F0BE7C") end
 goods[i]={at=g,from=i*GAP,boards=boards,stool=stool,parts=parts}
end
local lamps={}
local MACHINES={-150,260}
for i,x in MACHINES do
 facets(rect(line,x-74,-214,148,82),0,"FFF7EA","FFF7EA","FFF7EA","E3CDB4")
 boxes(line,{{x-82,-232,164,22,"2F55E0"},{x-60,-202,96,42,"1C2745"},{x-78,-132,156,44,"F3E3CE"},{x-3,-132,3,44,"C9B49C"},{x+44,-248,8,18,"1C2745"}})
 blend(rect(line,x-54,-196,84,30),0,"FFD27A","7FA6E8")
 lamps[i]=rect(line,x+41,-258,14,12,"FFE08A")
end
local post=layer(hall,1.8)
boxes(post,{{560,-420,46,440,"141322"},{606,-420,8,440,"F2A45C"},{-560,-420,38,440,"141322"},{-522,-420,6,440,"D98A4E"}})

-- Scene 3: the furniture market.
local market=scene(-1)
local room=layer(market,.45)
blend(rect(room,-760,-460,1520,480),0,"F7E2C4","EFC99C")
blend(rect(room,-420,-316,840,196),90,"8FB0CE","FFD79A","F9B774")
for i,h in {60,96,74,120,84,54,100,70} do facets(rect(room,-400+(i-1)*102,-150-h,70,h),0,"EFB288","D3947F") end
for i=0,4 do rect(room,-424+i*210,-320,10,204,"1C2745") end
boxes(room,{{-424,-322,850,10,"1C2745"},{-760,-128,1520,14,"1C2745"},{-760,-378,1520,16,"2F55E0"}})
for i=0,3 do facets(rect(room,-420+i*210,-314,210,24),0,"2F55E0","FFF8EC","2F55E0","FFF8EC","2F55E0","FFF8EC","2F55E0","FFF8EC") end
local floor=layer(market,1)
blend(rect(floor,-800,-116,1600,130),90,"D99A5E","A86A40","6E4431")
for i=0,3 do fade(rect(floor,-470+i*280,-116,180,90,"FFE7A6"),90,.45,1).Rotation=-10 end
-- Furniture on white stands with price tags.
local stands={
 {-320,"9B4FC8",{{-34,-104,68,104},{-26,-94,52,24,"5F2C80"},{-26,-62,52,24,"5F2C80"},{-26,-30,52,22,"5F2C80"}}},
 {-110,"1FA58F",{{-26,-96,9,96},{-26,-90,40,14},{-26,-66,40,10},{-26,-46,58,10},{23,-40,9,40}}},
 {100,"E4472F",{{-34,-64,68,11},{-28,-54,10,54},{18,-54,10,54},{-20,-28,40,7}}},
 {310,"F2A73B",{{-55,-60,110,12},{-47,-50,11,50},{36,-50,11,50},{-38,-40,76,8}}},
}
for _,p in stands do
 local at=rect(floor,p[1],-104,0,0)
 rect(at,-80,14,176,12,"3A2520",6).BackgroundTransparency=.65
 facets(rect(at,-78,0,156,20,"FFFFFF"),90,"FFFFFF","E6D2B8")
 for _,b in p[3] do rect(at,b[1]*1.4,b[2]*1.4,b[3]*1.4,b[4]*1.4,b[5] or p[2]) end
 local tag=label(at,44,1,28,18,"$",20,"FFFFFF")
 tag.BackgroundTransparency=0
 tag.BackgroundColor3=rgb("26221E")
end
for i=0,3 do
 local x=-390+i*250
 boxes(floor,{{x-2,-420,4,86,"1C2745"},{x-22,-336,44,12,"26221E"},{x-16,-324,32,5,"FFE9A8"}})
end
local plant=layer(market,1.8)
for _,x in {-600,500} do
 rect(plant,x-26,-50,52,60,"3A2520",6)
 for k=-1,1 do peak(plant,x+k*34,-84-(1-math.abs(k))*30,56,"6F7F3A","3C4A2C",8) end
end

-- Golden dust floats through all scenes.
local dust={}
for i=1,6 do dust[i]=disc(stage,0,0,4+i%3*2,"FFF3C8",.35) end
-- The scenes change behind this veil.
local veil=rect(root,0,0,0,0,"26221E")
veil.BackgroundTransparency=1
local shade=fade(rect(root,0,0,0,280,"1E1714"),90,1,.04)

local title=rect(root,0,0,0,0)
local name=label(title,0,0,0,0,"Furniture Factory",100,"FFFFFF",LEFT)
local edge=Instance.new("UIStroke",name)
edge.Color=rgb("26221E")
edge.Transparency=.25
edge.LineJoinMode=Enum.LineJoinMode.Round
local plate=rect(title,2,0,190,58,"E4472F",29)
label(plate,0,0,190,56,"Tycoon",46,"FFFFFF")

-- The bars of the cinema are as high as the screen and mostly outside. The finished progress line is where they open.
local upper=rect(root,0,0,0,0,"26221E")
local lower=rect(root,0,0,0,0,"26221E")
local track=rect(lower,0,0,0,6,"4A4038")
local fill=rect(track,0,0,0,6,"FFFFFF")
local shine=Instance.new("UIGradient",fill)
shine.Color=ColorSequence.new({ColorSequenceKeypoint.new(0,rgb("E4472F")),ColorSequenceKeypoint.new(.5,rgb("FF9A6E")),ColorSequenceKeypoint.new(1,rgb("E4472F"))})
local content=rect(lower,0,0,0,0)
local status=label(content,0,13,0,32,"",29,"CFC3B6",LEFT)
local percent=label(content,0,13,100,32,"0 %",32,"FFFFFF",RIGHT)
local tip=label(content,0,50,0,76,"",32,"FFFFFF",LEFT)
tip.TextWrapped=true
tip.TextYAlignment=Enum.TextYAlignment.Top
local skip=rect(content,0,0,190,66,"FFFFFF",33,"TextButton")
write(skip,26)
skip.TextColor3=rgb("26221E")

-- Everything is laid out in a picture at least 540 high and 600 wide, then scaled to the screen.
local barWidth=0
local function layout()
 local size=gui.AbsoluteSize
 if size.X<1 or size.Y<1 then return end
 local s=math.min(size.Y/540,size.X/600,1.6)
 local W,H=size.X/s,size.Y/s
 local from,to=safe.AbsolutePosition-gui.AbsolutePosition,safe.AbsolutePosition+safe.AbsoluteSize-gui.AbsolutePosition
 local left,right=math.max(0,from.X/s),math.max(0,W-to.X/s)
 local top,bottom=math.max(0,from.Y/s),math.max(0,H-to.Y/s)
 if safe.AbsoluteSize.X<1 then left,right,top,bottom=0,0,0,0 end
 -- Upright screens have room for the button below the tip.
 local upright=W<760 and H>640
 local over,under=38+top,(if upright then 200 else 132)+bottom
 local spare=math.max(0,H-over-under-W*(if upright then .85 else .46))/2
 over+=spare under+=spare
 local high=H-over-under
 scale.Scale=s
 root.Size=UDim2.fromOffset(W,H)
 veil.Size=UDim2.fromOffset(W,H)
 local z=math.max(high/368,W/1240)
 zoom.Scale=z
 -- Narrow pictures look to the right of the middle, that is where the gate and the truck are.
 stage.Position=UDim2.fromOffset(W/2-math.max(0,620-W/z/2)*.4*z,H-under)
 upper.Size=UDim2.fromOffset(W,H)
 upper.Position=UDim2.fromOffset(0,over-H)
 lower.Size=UDim2.fromOffset(W,H)
 lower.Position=UDim2.fromOffset(0,H-under)
 track.Size=UDim2.fromOffset(W,6)
 barWidth=W
 local inner=W-left-right-72
 content.Position=UDim2.fromOffset(left+36,spare*.4)
 content.Size=UDim2.fromOffset(inner,132)
 status.Size=UDim2.fromOffset(inner-110,32)
 percent.Position=UDim2.fromOffset(inner-100,13)
 tip.Size=UDim2.fromOffset(if upright then inner else inner-220,76)
 skip.Position=UDim2.fromOffset(inner-190,if upright then 124 else 52)
 local tall=math.min(if arrived then 100 else 80,inner/(if arrived then 7.2 else 9.6))
 shade.Position=UDim2.fromOffset(0,H-under-278)
 shade.Size=UDim2.fromOffset(W,280)
 title.Position=UDim2.fromOffset(left+36,H-under-tall-84)
 name.TextSize=tall
 -- Strokes are measured in pixels of the screen.
 edge.Thickness=4*s
 name.Size=UDim2.fromOffset(inner,tall)
 plate.Position=UDim2.fromOffset(2,tall+2)
end
task.spawn(function()
 local ask=Instance.new("GetTextBoundsParams")
 ask.Text="Tycoon"
 ask.Font=NUNITO
 -- Comes back when the font is loaded.
 if not pcall(function() game:GetService("TextService"):GetTextBoundsAsync(ask) end) then return end
 arrived=true
 for o,size in texts do
  o.FontFace=NUNITO
  o.TextSize=size
 end
 layout()
end)
for _,g in {gui,safe} do
 g:GetPropertyChangedSignal("AbsoluteSize"):Connect(layout)
 g:GetPropertyChangedSignal("AbsolutePosition"):Connect(layout)
end

local start=os.clock()
local tween=game:GetService("TweenService")
local input=game:GetService("UserInputService")
local closed=false
local phase,since,shown=1,start,0
local waited=0
-- Seconds per scene.
local STAY,current=9,1
local motion=run.PreRender:Connect(function(dt)
 -- Thirty pictures a second are enough, the phone is busy loading.
 waited+=dt
 if waited<.03 then return end
 dt=waited waited=0
 local now=os.clock()-start
 -- The first four steps count a tenth each and creep on, so the bar never looks stuck. The rest is the share of the loaded files.
 local goal=if phase>=6 then 1 elseif phase==5 then math.min(.99,.4+.6*assets.done/math.max(1,assets.total)) else (phase-1+.8*(1-math.exp((since-os.clock())/5)))/10
 goal=math.max(goal,shown)
 shown+=(goal-shown)*math.min(1,dt*(if phase>=6 then 14 else 5))
 fill.Size=UDim2.fromOffset(math.max(10,barWidth*shown),6)
 percent.Text=math.round(shown*100).." %"
 shine.Offset=Vector2.new(now*.5%2-1,0)
 local part=now%STAY
 local index=math.floor(now/STAY)%#scenes+1
 local s=scenes[index]
 if index~=current then
  scenes[current].at.Visible=false
  s.at.Visible=true
  current=index
 end
 veil.BackgroundTransparency=if now<1 then 1 else math.clamp(math.min(part,STAY-part)/.5,0,1)
 -- The camera drifts sideways, only the visible scene moves.
 for _,l in s.layers do l.at.Position=UDim2.fromScale(s.way*(part/STAY-.5)*.1*l.depth,0) end
 for i,p in dust do
  p.Position=UDim2.fromScale(((i*.19+now*.008*(1+i%3))%1.2)-.6,-.12-i*.03+.012*math.sin(now*.6+i*2))
 end
 if s==yard then
  -- The truck rolls in and stops in front of the gate.
  local gone=1-(1-math.min(1,part/7))^3
  truck.Position=UDim2.fromScale(.42-.26*gone,-.036+(if gone<.99 then .0008*math.sin(now*30) else 0))
  for i,p in smoke do
   local f=(now*.22+i/3)%1
   local d=20+f*40
   p.Size=UDim2.fromOffset(d,d)
   p.Position=UDim2.fromScale((-288+f*60-d/2)/1000,(-342-f*50-d/2)/1000)
   p.BackgroundTransparency=.3+.7*f
  end
 elseif s==hall then
  for _,g in goods do
   local x=(now*SPEED+g.from)%(COUNT*GAP)-COUNT*GAP/2
   g.at.Position=UDim2.fromScale(x/1000,-.146)
   local stage=if x<MACHINES[1] then 1 elseif x<MACHINES[2] then 2 else 3
   if stage~=g.stage then
    g.stage=stage
    g.boards.Visible=stage==1
    g.stool.Visible=stage>1
    for _,p in g.parts do p.BackgroundColor3=if stage==3 then RED else WOOD end
   end
  end
  for i,l in lamps do l.BackgroundColor3=if math.sin(now*5+i*2)>0 then rgb("FFE08A") else rgb("E4472F") end
 end
end)
local function close()
 if closed then return end
 closed=true
 root.Active=false
 skip.Interactable=false
 -- The bars meet in the middle, then they open and the yard is behind them.
 local shut=TweenInfo.new(.22,Enum.EasingStyle.Quad,Enum.EasingDirection.In)
 local open=TweenInfo.new(.4,Enum.EasingStyle.Quad,Enum.EasingDirection.InOut)
 tween:Create(upper,shut,{Position=UDim2.fromScale(0,-.495)}):Play()
 local met=tween:Create(lower,shut,{Position=UDim2.fromScale(0,.5)})
 met.Completed:Once(function()
  for _,f in {stage,veil,shade,title} do f.Visible=false end
  root.BackgroundTransparency=1
  tween:Create(upper,open,{Position=UDim2.fromScale(0,-1.05)}):Play()
  local out=tween:Create(lower,open,{Position=UDim2.fromScale(0,1.05)})
  out.Completed:Once(function()
   motion:Disconnect()
   gui:Destroy()
   safe:Destroy()
  end)
  out:Play()
 end)
 met:Play()
end
skip.Activated:Connect(close)
safe.Parent=pg
gui.Parent=pg
layout()
first:RemoveDefaultLoadingScreen()
-- Short tips in random order. The names of the keys follow the device.
task.spawn(function()
 local tips={"tipPad","tipSprint","tipLoad","tipDrive","tipRefine","tipMaster","tipFriends"}
 Random.new():Shuffle(tips)
 local index=0
 while not closed do
  index=index%#tips+1
  local key=tips[index]
  if key=="tipSprint" or key=="tipLoad" then
   local kind=input.PreferredInput
   key..=if kind==Enum.PreferredInput.Touch then "Touch" elseif kind==Enum.PreferredInput.Gamepad then "Pad" else "Key"
  end
  tip.Text=t(key)
  tween:Create(tip,TweenInfo.new(.3),{TextTransparency=0}):Play()
  task.wait(5)
  tween:Create(tip,TweenInfo.new(.25),{TextTransparency=1}):Play()
  task.wait(.27)
 end
end)
local last,limit=0,start+30
local SKIP=20
local function step()
 if not game:IsLoaded() then return 1,t("map") end
 if workspace:GetAttribute("WM02Active")~=true then return 6,"" end
 local world=workspace:FindFirstChild("WerkstueckWM02")
 local name=player:GetAttribute("WMPlot")
 local plot=world and name and world:FindFirstChild(name)
 local folder=plot and plot:FindFirstChild("Business")
 if not folder then
  if player:GetAttribute("WMLoad") then return 2,t("waiting") end
  return 2,t("save")
 end
 local char=player.Character
 local root=char and char:FindFirstChild("HumanoidRootPart")
 local pad=folder:FindFirstChild("StarterPad")
 if not root or not pad or (root.Position-pad.Position).Magnitude>100 then
  return 3,t("lot")
 end
 if not pg:FindFirstChild("WM02HUD") or not (player:GetAttribute("WMStarter") or pad:FindFirstChild("Disc")) then
  return 4,t("controls")
 end
 if not assets.started then
  assets.started=true
  assets.moved=os.clock()
  task.spawn(fetchMap,root)
 end
 if not assets.ready then return 5,t("models") end
 return 6,t("plot").." "..t("plot"..name).." · "..t("Ready")
end
while not closed do
 local now,msg=step()
 if now~=last then last=now phase=now since=os.clock() end
 local elapsed=os.clock()-start
 status.Text=msg..(phase<6 and string.rep(".",1+math.floor(elapsed*2)%3) or "")
 skip.Text=t("skip").."  ›"
 -- Nobody should land in half a map by accident, so the way out only comes when it takes long.
 skip.Visible=elapsed>SKIP
 if phase==6 and elapsed>1.6 then task.wait(.25) close() break end
 -- Waiting for the save does not use up the time for the plot and the controls.
 if player:GetAttribute("WMLoad") then limit=os.clock()+30 end
 -- As long as files keep coming in there is no hurry.
 if phase==5 then limit=assets.moved+30 end
 if os.clock()>limit or elapsed>240 then close() break end
 task.wait(.1)
end

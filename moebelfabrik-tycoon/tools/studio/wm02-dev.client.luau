-- Developer panel, LocalScript StarterPlayerScripts.WM02Dev. F8 or the small button in the top bar. Does nothing for anybody but
-- the creator of the place (and in Studio). The server module Dev checks every call again. Only the creator reads it, so German only.
local run=game:GetService("RunService")
local player=game:GetService("Players").LocalPlayer
local function mine()
 if game.CreatorType==Enum.CreatorType.User then return player.UserId==game.CreatorId end
 -- A place of a group: its owner has rank 255.
 for _=1,3 do
  local ok,rank=pcall(function() return player:GetRankInGroup(game.CreatorId) end)
  if ok then return rank==255 end
  task.wait(2)
 end
 return false
end
if not run:IsStudio() and not mine() then return end
if workspace:GetAttribute("WM02Active")~=true then return end
local remote=game:GetService("ReplicatedStorage"):WaitForChild("WMDev",120)
if not remote then return end
local input=game:GetService("UserInputService")
local light=game:GetService("Lighting")
local touch=game:GetService("GuiService")
local starter=game:GetService("StarterGui")
local prompts=game:GetService("ProximityPromptService")
local pg=player:WaitForChild("PlayerGui")
local hex=Color3.fromHex
local white,text,accent,tile,mute,ok=hex("FFFFFF"),hex("26221E"),hex("E4472F"),hex("F3EDE4"),hex("6F665C"),hex("2C6E49")
local HEAVY=Font.new("rbxasset://fonts/families/Nunito.json",Enum.FontWeight.Heavy)
local BOLD=Font.new("rbxasset://fonts/families/Nunito.json",Enum.FontWeight.Bold)

local function make(class,parent,props)
 local o=Instance.new(class)
 for k,v in props do o[k]=v end
 if o:IsA("GuiObject") then o.BorderSizePixel=0 end
 o.Parent=parent
 return o
end
local function round(o,r) make("UICorner",o,{CornerRadius=UDim.new(0,r)}) end
local function screen(name,order,insets)
 return make("ScreenGui",pg,{Name=name,ResetOnSpawn=false,AutoLocalize=false,DisplayOrder=order,ScreenInsets=insets,ZIndexBehavior=Enum.ZIndexBehavior.Sibling})
end
-- The free part of the top bar holds nothing else, on a phone and on a PC.
local bar=screen("WMDevButton",60,Enum.ScreenInsets.TopbarSafeInsets)
local open=make("TextButton",bar,{Name="Open",AnchorPoint=Vector2.new(1,.5),Position=UDim2.new(1,-6,.5,0),Size=UDim2.new(0,58,1,-4),
 BackgroundColor3=accent,FontFace=HEAVY,Text="DEV",TextColor3=white,TextSize=16,Visible=false})
make("UISizeConstraint",open,{MaxSize=Vector2.new(58,44)})
round(open,18)
-- Only for the PC, a phone never shows it.
local function plot() open.Visible=player:GetAttribute("WMPlot")~=nil and input.KeyboardEnabled and not input.TouchEnabled end
player:GetAttributeChangedSignal("WMPlot"):Connect(plot)
plot()

local state={test=true,walk=1,fast=1,run=0,gems=0}
local pick={place="Hand",product="Stool",step="Packed"}
local clock=light.ClockTime
local hour="Normal"
local gui,note,status,switch,refresh
local function send(...) remote:FireServer(...) end

-- Pictures without any interface. The button stays where it is, only invisible, so that a phone finds the way back.
local hidden,watch,own={},{},{}
local clean=false
local function hide(g)
 if not g:IsA("ScreenGui") or g==bar or g==gui or g.Name=="TouchGui" then return end
 if g.Enabled then hidden[g]=true g.Enabled=false end
 table.insert(watch,g:GetPropertyChangedSignal("Enabled"):Connect(function() if g.Enabled then hidden[g]=true g.Enabled=false end end))
end
local function picture(on)
 if on==clean then return end
 clean=on
 open.BackgroundTransparency=if on then 1 else 0
 open.TextTransparency=if on then 1 else 0
 if on then
  gui.Enabled=false
  for _,g in pg:GetChildren() do hide(g) end
  table.insert(watch,pg.ChildAdded:Connect(hide))
  own.prompts=prompts.Enabled prompts.Enabled=false
  own.touch=touch.TouchControlsEnabled touch.TouchControlsEnabled=false
  own.core={}
  for _,kind in {Enum.CoreGuiType.PlayerList,Enum.CoreGuiType.Chat,Enum.CoreGuiType.Backpack,Enum.CoreGuiType.EmotesMenu,Enum.CoreGuiType.Health} do
   if starter:GetCoreGuiEnabled(kind) then table.insert(own.core,kind) starter:SetCoreGuiEnabled(kind,false) end
  end
 else
  for _,c in watch do c:Disconnect() end
  table.clear(watch)
  for g in hidden do g.Enabled=true end
  table.clear(hidden)
  prompts.Enabled=own.prompts
  touch.TouchControlsEnabled=own.touch
  for _,kind in own.core do starter:SetCoreGuiEnabled(kind,true) end
 end
end

-- One button of a row: text, what a tap does, when it is marked as chosen, and whether it asks a second time.
local function button(name,tap,chosen,sure) return {name=name,tap=tap,chosen=chosen,sure=sure} end
local function call(name,...) local a={...} return function() send(name,table.unpack(a)) end end
local function choice(key,name,value) return button(name,function() pick[key]=value refresh() end,function() return pick[key]==value end) end
local function daytime(name,value) return button(name,function() hour=name light.ClockTime=value or clock refresh() end,function() return hour==name end) end
local function pages()
 local runs={}
 for i=0,5 do
  runs[i+1]=button(tostring(i),call("Run",i),function() return state.run==i end,function() return i<state.run end)
 end
 return {
  {"Geld",{
   {"Dollar",button("+ 1.000",call("Money",1e3)),button("+ 10.000",call("Money",1e4)),button("+ 100.000",call("Money",1e5)),button("+ 1 Mio.",call("Money",1e6)),button("Auf 0",call("Money",0))},
   {"Edelsteine",button("+ 10",call("Gems",10)),button("+ 100",call("Gems",100)),button("Auf 0",call("Gems",0))}}},
  {"Bauen",{
   {"Gratis",button("Nächster Kauf",call("Next")),button("Alles bauen",call("Build",5))},
   {"Fertig bauen bis (hebt die Neustarts an, wenn nötig)",button("0 · Hocker, Stühle",call("Build",0)),button("1 · Tische, Büro",call("Build",1)),button("2 · Halle 2",call("Build",2)),
    button("3 · Halle 3, Lager",call("Build",3)),button("4 · Halle 4, Möbelmarkt",call("Build",4)),button("5 · Luxus, Villa",call("Build",5))}}},
  {"Ware",{
   {"Wohin",choice("place","Hände","Hand"),choice("place","Fahrzeug","Rack"),choice("place","Regal","Shelf"),choice("place","Möbelmarkt","KShelf")},
   {"Möbel",choice("product","Hocker","Stool"),choice("product","Stuhl","Chair"),choice("product","Tisch","Table"),choice("product","Schrank","Closet"),
    choice("product","Sofa","Sofa"),choice("product","Vitrine","Vitrine"),choice("product","Bett","Bed"),choice("product","Kommode","Dresser")},
   {"Stufe",choice("step","Holz","Wood"),choice("step","Zuschnitt","Cut"),choice("step","Geschliffen","Sanded"),choice("step","Montiert","Raw"),
    choice("step","Lackiert","Painted"),choice("step","Verpackt","Packed"),choice("step","Luxus","Luxury")},
   {"Los",button("Füllen",function() send("Fill",pick.place,pick.product,pick.step) end),button("Leeren",function() send("Empty",pick.place) end),
    button("Material in alle Maschinen",call("Supplies"))}}},
  {"Fahrzeug",{
   {"Aktuelles Fahrzeug",button("Zu mir holen",call("Bring")),button("Auf den Parkplatz",call("Park"))},
   {"Kaufen",button("Alle Fahrzeuge (baut Nötiges mit)",call("Vehicles"))}}},
  {"Orte",{
   {"Hinbringen",button("Mein Hof",call("Go","Yard")),button("Baumarkt",call("Go","Market")),button("Möbelhändler",call("Go","Dealer")),
    button("Halle 1",call("Go","H1")),button("Halle 2",call("Go","H2")),button("Halle 3",call("Go","H3")),button("Halle 4",call("Go","H4"))}}},
  {"Tempo",{
   {"Laufen",button("x1",call("Walk",1),function() return state.walk==1 end),button("x2",call("Walk",2),function() return state.walk==2 end),button("x4",call("Walk",4),function() return state.walk==4 end)},
   {"Maschinen (Linien und Mitarbeiter, nicht die eigene Handarbeit)",button("x1",call("Fast",1),function() return state.fast==1 end),
    button("x5",call("Fast",5),function() return state.fast==5 end),button("x20",call("Fast",20),function() return state.fast==20 end)}}},
  {"Ablauf",{
   {"Tutorial",button("Abschließen",call("Guide","Finish")),button("Neu starten (leert den Hof)",call("Guide","Restart"),nil,function() return true end)},
   {"Ziele",button("Alle Ziele erfüllen",call("Goals"))},
   {"Neustarts (weniger leert den Hof)",table.unpack(runs)}}},
  {"Premium",{
   {"Nur ein Test: kein Kauf, keine Robux, nur im Testmodus",
    button("Test: Doppelter Verkauf",function() send("Double",not state.double) end,function() return state.double end),
    button("Test: Großauftrag 15 Min.",function() send("Order",not state.order) end,function() return state.order end)}}},
  {"Bild",{
   {"Tageszeit (nur bei mir)",daytime("Normal"),daytime("Morgen",7),daytime("Mittag",12.5),daytime("Abend",17.8),daytime("Nacht",0)},
   {"Aufnahmen",button("Oberfläche ausblenden",function() picture(true) end)},
   {"Zurück: F8 oder oben rechts auf die Stelle des DEV-Knopfs tippen. Freie Kamera am PC: Umschalt+P (von Roblox)."}}}
 }
end

local function build()
 gui=screen("WMDevPanel",61,Enum.ScreenInsets.CoreUISafeInsets)
 gui.Enabled=false
 local panel=make("Frame",gui,{Name="Panel",AnchorPoint=Vector2.one*.5,Position=UDim2.fromScale(.5,.5),Size=UDim2.new(1,-12,1,-8),BackgroundColor3=white,Active=true})
 make("UISizeConstraint",panel,{MaxSize=Vector2.new(760,460)})
 round(panel,16)
 make("UIStroke",panel,{Color=text,Transparency=.8,Thickness=1})
 switch=make("TextButton",panel,{Name="Test",Position=UDim2.fromOffset(8,6),Size=UDim2.fromOffset(136,44),FontFace=HEAVY,TextSize=16})
 round(switch,22)
 status=make("TextLabel",panel,{Name="Status",Position=UDim2.fromOffset(152,5),Size=UDim2.new(1,-212,0,24),BackgroundTransparency=1,FontFace=BOLD,TextColor3=text,TextSize=14,
  TextXAlignment=Enum.TextXAlignment.Left,TextTruncate=Enum.TextTruncate.AtEnd})
 note=make("TextLabel",panel,{Name="Note",Position=UDim2.fromOffset(152,28),Size=UDim2.new(1,-212,0,22),BackgroundTransparency=1,FontFace=BOLD,TextColor3=mute,TextSize=14,Text="",
  TextXAlignment=Enum.TextXAlignment.Left,TextTruncate=Enum.TextTruncate.AtEnd})
 local close=make("TextButton",panel,{Name="Close",AnchorPoint=Vector2.new(1,0),Position=UDim2.new(1,-8,0,6),Size=UDim2.fromOffset(44,44),BackgroundColor3=tile,FontFace=HEAVY,Text="X",TextColor3=text,TextSize=18})
 round(close,22)
 close.Activated:Connect(function() gui.Enabled=false end)
 local tabs=make("ScrollingFrame",panel,{Name="Tabs",Position=UDim2.fromOffset(8,54),Size=UDim2.new(1,-16,0,44),BackgroundTransparency=1,CanvasSize=UDim2.new(),AutomaticCanvasSize=Enum.AutomaticSize.X,
  ScrollingDirection=Enum.ScrollingDirection.X,ScrollBarThickness=2,ScrollBarImageColor3=mute})
 make("UIListLayout",tabs,{FillDirection=Enum.FillDirection.Horizontal,SortOrder=Enum.SortOrder.LayoutOrder,Padding=UDim.new(0,5)})
 local marks,frames={},{}
 local shown=1
 -- A second tap within three seconds for everything that cannot be taken back.
 local function sure(b,label,need,tap)
  local asked=0
  b.Activated:Connect(function()
   if need and need() and os.clock()-asked>3 then
    asked=os.clock()
    local mine=asked
    b.Text="Sicher? Nochmal tippen"
    task.delay(3,function() if asked==mine then b.Text=label() refresh() end end)
    return
   end
   if asked>0 then asked=0 b.Text=label() end
   tap()
  end)
 end
 sure(switch,function() return if state.test then "Testmodus an" else "Testmodus aus" end,function() return state.test and state.at~=nil end,function() send("Test",not state.test) end)
 for i,page in pages() do
  local tab=make("TextButton",tabs,{Name=page[1],LayoutOrder=i,Size=UDim2.fromOffset(0,40),AutomaticSize=Enum.AutomaticSize.X,FontFace=HEAVY,Text=page[1],TextSize=15})
  make("UIPadding",tab,{PaddingLeft=UDim.new(0,13),PaddingRight=UDim.new(0,13)})
  round(tab,20)
  table.insert(marks,{tab,function() return shown==i end})
  tab.Activated:Connect(function() shown=i refresh() end)
  local list=make("ScrollingFrame",panel,{Name=page[1],Position=UDim2.fromOffset(8,102),Size=UDim2.new(1,-16,1,-108),BackgroundTransparency=1,CanvasSize=UDim2.new(),
   AutomaticCanvasSize=Enum.AutomaticSize.Y,ScrollingDirection=Enum.ScrollingDirection.Y,ScrollBarThickness=5,ScrollBarImageColor3=mute,Visible=false})
  make("UIListLayout",list,{SortOrder=Enum.SortOrder.LayoutOrder,Padding=UDim.new(0,4)})
  frames[i]=list
  for n,row in page[2] do
   make("TextLabel",list,{LayoutOrder=n*2,Size=UDim2.new(1,-10,0,18),AutomaticSize=Enum.AutomaticSize.Y,BackgroundTransparency=1,FontFace=BOLD,Text=row[1],TextColor3=mute,TextSize=14,TextWrapped=true,
    TextXAlignment=Enum.TextXAlignment.Left})
   if not row[2] then continue end
   local line=make("Frame",list,{LayoutOrder=n*2+1,Size=UDim2.new(1,-10,0,46),AutomaticSize=Enum.AutomaticSize.Y,BackgroundTransparency=1})
   make("UIListLayout",line,{FillDirection=Enum.FillDirection.Horizontal,Wraps=true,SortOrder=Enum.SortOrder.LayoutOrder,Padding=UDim.new(0,6)})
   for k=2,#row do
    local def=row[k]
    local b=make("TextButton",line,{LayoutOrder=k,Size=UDim2.fromOffset(0,46),AutomaticSize=Enum.AutomaticSize.X,FontFace=HEAVY,Text=def.name,TextSize=16})
    make("UISizeConstraint",b,{MinSize=Vector2.new(64,46)})
    make("UIPadding",b,{PaddingLeft=UDim.new(0,14),PaddingRight=UDim.new(0,14)})
    round(b,14)
    table.insert(marks,{b,def.chosen})
    sure(b,function() return def.name end,def.sure,def.tap)
   end
  end
 end
 function refresh()
  for i,list in frames do list.Visible=i==shown end
  for _,m in marks do
   local on=m[2]~=nil and m[2]()==true
   m[1].BackgroundColor3=if on then accent else tile
   m[1].TextColor3=if on then white else text
  end
  switch.Text=if state.test then "Testmodus an" else "Testmodus aus"
  switch.BackgroundColor3=if state.test then ok else accent
  switch.TextColor3=white
  status.Text=if not state.test then "Alles wird gespeichert, auch Cheats."
   elseif state.at then "Speichern pausiert. Beim Verlassen gilt der Stand von "..DateTime.fromUnixTimestamp(state.at):FormatLocalTime("HH:mm","de-de").."."
   else "Noch wird normal gespeichert. Ab dem ersten Cheat nicht mehr."
 end
 refresh()
end
local function toggle()
 if clean then picture(false) return end
 if not open.Visible then return end
 if not gui then build() end
 gui.Enabled=not gui.Enabled
 if gui.Enabled then send("Open") end
end
open.Activated:Connect(toggle)
input.InputBegan:Connect(function(o) if o.KeyCode==Enum.KeyCode.F8 and not input:GetFocusedTextBox() then toggle() end end)
remote.OnClientEvent:Connect(function(new)
 state=new
 if not gui then return end
 if new.note then
  note.Text=new.note
  note.TextColor3=if new.good then ok else accent
 end
 refresh()
end)

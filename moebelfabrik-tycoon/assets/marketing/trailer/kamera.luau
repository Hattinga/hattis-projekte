-- Trailer: Kamerafahrten fuer einen laufenden Studio-Spieltest, Datamodel Client. Nichts davon gehoert ins Spiel.
-- Aufruf nur ueber snippet.mjs: es setzt PLAN (aus shots.json) und AUFTRAG ein. Alles steht danach wieder wie vorher.
-- Hofmeter: x Ost, y Nord, z hoch, Mitte des Grundstuecks. 1 Stud = 0,28 m.
local PLAN=nil --@PLAN
local AUFTRAG=nil --@AUFTRAG

-- Bahnen: reine Zahlen, pruefe.mjs rechnet sie ohne Roblox gegen die Gebaeude nach.
-- auge und ziel: zwei Punkte (gerade) oder drei (Bogen). fov von, bis. an: Hof oder Fahrzeug (rechts, vor, hoch in Metern).
-- boden: z zaehlt ab dem Gelaende unter der Kamera.
local BAHN={
 {auge={{-22,-27,1.2},{-22,-28,4},{-18,-31,11}},ziel={{-27,-8,2.2},{-25,2,3.4},{-8,26,5}},fov={50,66},figur={-26.5,-15,.3}},
 {auge={{-34.3,-4.6,1.45},{-34.9,-4.9,1.3}},ziel={{-36.5,-6.1,1.02},{-36.55,-6.1,1.02}},fov={52,34},tat="saege"},
 {auge={{-39.3,-4.6,1.35},{-38.2,-3.0,1.5},{-36,-2.7,1.6}},ziel={{-36.8,-6.5,1.25},{-36.8,-6.5,1.3}},fov={46,54},tat="saege"},
 {spiel=true,fov={70,60},hud=true,tat="verkauf"},
 {auge={{-46,-41,4},{-42,-43,6},{-33,-42,9}},ziel={{-24,0,2.5},{-23,0,3}},fov={62,56},figur={-7,-19,.8},
  weg="alles",pops={{0,"^Base$"},{.5,"^Left$","^Right$"},{1,"^Back$","^Front$"},{1.5,"^Roof$"},{2,"Glass$","^Trim$","^Skylights$","^Lights$","^Fans$","^Gate$","^Safety$","^CompanySign$"}}},
 {auge={{-9.0,6.2,1.9},{-11.8,6.1,1.75}},ziel={{-21,8.7,1.1},{-25,8.7,1.0}},fov={78,64},figur={0,-20,0},
  weg="tisch",pops={{0,"^TableSaw"},{.5,"^TableSand"},{1,"^TableAssemble","^TableMax$"},{1.5,"^TablePaint"},{2,"^TablePack","^TablePallet$","^TableLux$"}}},
 {auge={{-34.6,-4.5,1.75},{-30.0,-4.3,1.65}},ziel={{-36.6,-7.0,1.3},{-32.0,-7.0,1.25}},fov={56,52},figur={0,-20,0}},
 {auge={{-15.5,38.5,1.9},{-20,38.6,1.65}},ziel={{-21,41.2,1.0},{-26,41.2,1.0}},fov={76,68},figur={0,-20,0}},
 {an="Quad",auge={{-1.2,-5.2,1.1},{-1.8,-1,.8},{-1.9,3.2,.75}},ziel={{0,2,.5},{0,.4,.7}},fov={88,70},fahrt={weg="stadt",meter=95}},
 {an="Truck",auge={{3.9,3,1.0},{3.8,9,1.3}},ziel={{0,-1,1.6},{0,0,1.5}},fov={76,64},links=true,fahrt={weg={{-33,-50.6},{26,-50.6}}}},
 {auge={{29.4,-66,1.1},{28.9,-64,1.5}},boden=true,folgt="TruckBig",ziel={{0,-1.5,1.4},{0,-3,1.6}},fov={58,78},fahrt={weg={{24,-46},{24,-74}}}},
 {auge={{44,-60,15},{38,-64,22},{26,-68,27}},ziel={{4,2,1},{0,8,2}},fov={66,60},figur={24,-47,1.57},
  weg="hallen",pops={{0,"^K%u%l+$","^KPath$","^Extras_Guest$"},{.5,"^Z%u","^Dock%d$"},{1,"^H4%u"},{1.5,"^H3%u"},{2,"^H2%u"}}},
 {auge={{-1.4,-26.2,2.5},{-3.4,-27.2,2.2}},ziel={{-9,-32.5,.9},{-9.6,-31.5,.8}},fov={76,70},figur={0,-20,0}},
 {auge={{-42,-50,11},{-52,-64,28},{-60,-74,42}},ziel={{-8,2,2},{0,6,3}},fov={64,56},figur={-13.6,-18,2.4}},
}
local function punkt(list,a)
 local p,q,r=list[1],list[2],list[3]
 local out={}
 for i=1,3 do
  if r then out[i]=(1-a)^2*p[i]+2*a*(1-a)*q[i]+a*a*r[i] else out[i]=p[i]+(q[i]-p[i])*a end
 end
 return out
end
-- u laeuft ueber den Schnitt mit beiden Raendern. Halb gleichmaessig, halb weich: am Schnitt ist die Kamera schon in Bewegung.
local function bahn(id,u)
 local b=BAHN[id]
 u=math.clamp(u,0,1)
 local a=.55*u+.45*u*u*(3-2*u)
 return b.auge and punkt(b.auge,a),b.ziel and punkt(b.ziel,a),b.fov[1]+(b.fov[2]-b.fov[1])*a
end
if AUFTRAG and AUFTRAG.nurbahn then return BAHN,bahn end

local M=.28
local run=game:GetService("RunService")
local prompts=game:GetService("ProximityPromptService")
local starter=game:GetService("StarterGui")
local L=game:GetService("Lighting")
local player=game:GetService("Players").LocalPlayer
local pg=player:WaitForChild("PlayerGui")
local world=workspace:WaitForChild("WerkstueckWM02")
local function melde(text) workspace:SetAttribute("WMTrailer",text) end
if AUFTRAG.was=="englisch" then
 -- Derselbe Weg wie die Sprachwahl im Spiel. Bei einem neuen Stand beginnt danach der Startflug.
 game.ReplicatedStorage:WaitForChild("WMLanguage"):FireServer("en")
 return "Englisch gewaehlt"
end
if AUFTRAG.was=="stopp" then workspace:SetAttribute("WMTrailerStop",true) return "Stopp gesetzt" end

local function flaeche(farbe)
 local g=Instance.new("ScreenGui")
 g.Name="WMTrailerKlappe" g.DisplayOrder=100000 g.ResetOnSpawn=false g.ScreenInsets=Enum.ScreenInsets.None
 local f=Instance.new("Frame")
 f.Size=UDim2.fromScale(1,1) f.BorderSizePixel=0 f.BackgroundColor3=farbe f.Parent=g
 g.Parent=pg
 return g
end
local MAGENTA=Color3.new(1,0,1)
if AUFTRAG.was=="messen" then
 local g=flaeche(MAGENTA)
 task.delay(AUFTRAG.halten or 6,function() g:Destroy() end)
 local v=workspace.CurrentCamera.ViewportSize
 return ("Messflaeche an, Bild %d x %d"):format(v.X,v.Y)
end

local plot=world:FindFirstChild(player:GetAttribute("WMPlot") or "")
if not plot then return "FEHLER: noch kein Hof, Spielstand laedt" end
local firma=plot:FindFirstChild("Business")
if not firma then return "FEHLER: Business fehlt" end
local pivot=plot:GetPivot()
local function hof(p) return pivot*Vector3.new(p[1]/M,p[3]/M,-p[2]/M) end
local function figur()
 local c=player.Character
 local root,hum=c and c:FindFirstChild("HumanoidRootPart"),c and c:FindFirstChildOfClass("Humanoid")
 return c,root,hum
end
local function boden(at,ohne)
 local r=RaycastParams.new()
 r.FilterDescendantsInstances=ohne or {(figur())}
 r.RespectCanCollide=true
 local hit=workspace:Raycast(at+Vector3.new(0,40,0),Vector3.new(0,-160,0),r)
 return hit and hit.Position
end
-- Hoehe des Hofbodens, nicht des Daches: nahe der Ebene des Grundstuecks suchen.
local function stelle(at)
 local r=RaycastParams.new()
 r.FilterDescendantsInstances={(figur())} r.RespectCanCollide=true
 local hit=workspace:Raycast(at+Vector3.new(0,7,0),Vector3.new(0,-60,0),r)
 return hit and hit.Position or at
end

local function auge(id,u,rig)
 local b=BAHN[id]
 local e,z,fov=bahn(id,u)
 if b.spiel then return nil,fov end
 local c=rig and rig:FindFirstChild("Chassis")
 local rel
 if c then
  local look=c.CFrame.LookVector*Vector3.new(1,0,1)
  rel=CFrame.lookAt(c.Position,c.Position+look)
 end
 -- Meter ueber dem Boden: der Mittelpunkt des Chassis liegt um Height ueber der Strasse.
 local h=rig and (rig:GetAttribute("Height") or 1.8) or 0
 local function am(p) return rel*Vector3.new((if b.links then -p[1] else p[1])/M,p[3]/M-h,-p[2]/M) end
 if b.an then
  if not rel then return nil,fov,"Fahrzeug "..b.an.." fehlt" end
  return CFrame.lookAt(am(e),am(z)),fov
 end
 local from=hof(e)
 if b.boden then
  local g=boden(from,{(figur()),rig})
  if g then from=Vector3.new(from.X,g.Y+e[3]/M,from.Z) end
 end
 if b.folgt then
  if not rel then return nil,fov,"Fahrzeug "..b.folgt.." fehlt" end
  return CFrame.lookAt(from,am(z)),fov
 end
 return CFrame.lookAt(from,hof(z)),fov
end

-- Was fuer eine Aufnahme fehlt, als Text.
local function mangel(id)
 local out={}
 local b=BAHN[id]
 local function da(name) if not firma:FindFirstChild(name) then table.insert(out,name.." fehlt") end end
 local leer=firma:FindFirstChild("Base")==nil and firma:FindFirstChild("Yard")==nil
 if PLAN[id].stand=="A" then
  if not leer then table.insert(out,"braucht den leeren Bauplatz (Stand A)") end
  if id>1 then da("Starter") da("Quad") end
 else
  for _,n in {"Base","Roof","Yard","H2Roof","H3Roof","H4Roof","ZRoof","KRoof","TablePack","SofaPack","BedPack"} do da(n) end
 end
 if b.fahrt then da(b.an or b.folgt) end
 if b.tat=="saege" and (player:GetAttribute("WMHand") or 0)+(player:GetAttribute("WMRack") or 0)==0 and player:GetAttribute("WMRunning")==nil then table.insert(out,"kein Holz zum Saegen") end
 if b.tat=="verkauf" then
  if (player:GetAttribute("WMRack") or 0)==0 then table.insert(out,"nichts auf dem Quad") end
  if not tostring(player:GetAttribute("WMBay")):find("^Dealer") then table.insert(out,"Quad steht nicht in einer Bucht am Moebelhandel") end
 end
 if player:GetAttribute("WMFlight") then table.insert(out,"Flug vom Spielstart laeuft noch") end
 if pg:FindFirstChild("WerkLoading") then table.insert(out,"Ladebildschirm ist noch da") end
 return out
end

if AUFTRAG.was=="pruefen" then
 local out={}
 local r=RaycastParams.new()
 for id=1,#BAHN do
  if AUFTRAG.stand and PLAN[id].stand~=AUFTRAG.stand then continue end
  local text=mangel(id)
  local b=BAHN[id]
  local rig=firma:FindFirstChild(b.an or b.folgt or "")
  r.FilterDescendantsInstances={(figur()),rig}
  -- Fahrzeuge stehen jetzt noch woanders, ihre Fahrt laesst sich so nicht pruefen.
  if b.auge and not b.fahrt then
   for i=0,10 do
    local cf=auge(id,i/10,rig)
    if not cf then break end
    local hit=workspace:Raycast(cf.Position,cf.LookVector*(4/M),r)
    if hit then table.insert(text,("bei %d%% nach %.1f m %s"):format(i*10,hit.Distance*M,hit.Instance:GetFullName():sub(-34))) end
    if #workspace:GetPartBoundsInRadius(cf.Position,.4)>0 and not hit then
     for _,o in workspace:GetPartBoundsInRadius(cf.Position,.4) do if o.CanCollide and o.Transparency<1 then table.insert(text,("bei %d%% steckt in %s"):format(i*10,o.Name)) break end end
    end
   end
  end
  table.insert(out,("%d %s: %s"):format(id,PLAN[id].name,if #text==0 then "bereit" else table.concat(text,", ")))
 end
 return table.concat(out,"\n")
end

-- Ab hier: eine Aufnahme.
local id=AUFTRAG.shot
local b,plan=BAHN[id],PLAN[id]
local lauf=workspace:GetAttribute("WMTrailer")
if type(lauf)=="string" and lauf:find("^laeuft") then return "FEHLER: "..lauf end
local fehlt=mangel(id)
if #fehlt>0 and not AUFTRAG.trotzdem then return "FEHLER: "..table.concat(fehlt,", ") end
workspace:SetAttribute("WMTrailerStop",nil)
melde("laeuft "..id)

local rueck,fertig={},false
local function merke(fn) table.insert(rueck,fn) end
local function ende(text)
 if fertig then return end
 fertig=true
 for i=#rueck,1,-1 do
  local ok,why=pcall(rueck[i])
  if not ok then warn("Trailer zurueck:",why) end
 end
 melde(text)
end
local function setze(o,werte)
 for k,v in werte do
  local alt=o[k]
  o[k]=v
  merke(function() if o.Parent or o==L or o==prompts then o[k]=alt end end)
 end
end
local function pruefeStopp() if workspace:GetAttribute("WMTrailerStop") then error("abgebrochen",0) end end
local function warte(s) local bis=os.clock()+s repeat pruefeStopp() task.wait() until os.clock()>=bis end

-- Licht nur auf Wunsch und nur auf diesem Geraet. Das Spiel selbst hat immer 16:06 Uhr.
local LICHT={
 gold={{ClockTime=17.35,Brightness=3.1,ColorShift_Top=Color3.fromRGB(255,206,150)},{Haze=1.4,Glare=.5}},
 morgen={{ClockTime=6.7,Brightness=2.4,ColorShift_Top=Color3.fromRGB(255,196,160)},{Haze=2,Glare=.6}},
}
local function licht()
 local w=LICHT[AUFTRAG.licht or ""]
 if not w then return end
 setze(L,w[1])
 local a=L:FindFirstChildOfClass("Atmosphere")
 if a then setze(a,w[2]) end
end
local versteckt={}
local function oberflaeche()
 for _,g in pg:GetChildren() do
  if g:IsA("ScreenGui") and g.Name~="WMTrailerKlappe" and g.Enabled then versteckt[g]=true g.Enabled=false end
 end
end
local function leise()
 player:SetAttribute("WMFlight",true) -- wie im Startflug des Spiels: keine Pfeile, keine Meldekarten
 merke(function() player:SetAttribute("WMFlight",nil) end)
 setze(game:GetService("UserInputService"),{MouseIconEnabled=false})
 setze(prompts,{Enabled=false})
 -- Neutrale Arbeitskleidung fuer die eigene Figur: keine fremden Marken im Film. Hut, Haare und Gesicht bleiben.
 for _,o in (player.Character and player.Character:GetChildren() or {}) do
  if o:IsA("Clothing") or o:IsA("ShirtGraphic") then local c=player.Character o.Parent=nil merke(function() if c.Parent then o.Parent=c end end)
  elseif o:IsA("BasePart") and (o.Name:find("Torso") or o.Name:find("Arm") or o.Name:find("Leg") or o.Name:find("Foot")) then
   setze(o,{Color=if o.Name:find("Arm") then Color3.fromHex("26221E") else Color3.fromHex("3855FA")})
  end
 end
 -- Gruene Baufelder, Pfeile und Rahmen sind Hilfen fuer Spieler und stoeren im Film.
 for _,p in world:GetDescendants() do
  if p.Name:find("Pad$") then
   for _,o in p:GetDescendants() do
    if o:IsA("BasePart") or o:IsA("Decal") then setze(o,{LocalTransparencyModifier=1}) elseif o:IsA("LayerCollector") then setze(o,{Enabled=false}) end
   end
   if p:IsA("BasePart") then setze(p,{LocalTransparencyModifier=1}) end
  end
 end
 local hilfen=workspace:FindFirstChild("WMGuideParts")
 if hilfen then hilfen.Parent=nil merke(function() hilfen.Parent=workspace end) end
 local ida=b.tat=="verkauf" and workspace:FindFirstChild("Ida") -- die Helferin laeuft sonst vor die Kamera
 if ida then ida.Parent=nil merke(function() ida.Parent=workspace end) end
 pcall(function() starter:SetCoreGuiEnabled(Enum.CoreGuiType.All,false) end)
 merke(function() pcall(function() starter:SetCoreGuiEnabled(Enum.CoreGuiType.All,true) end) end)
 pcall(function() starter:SetCore("TopbarEnabled",false) end)
 merke(function() pcall(function() starter:SetCore("TopbarEnabled",true) end) end)
 local dev=pg:FindFirstChild("WMDevButton")
 if dev then setze(dev,{Enabled=false}) end
 if b.hud then return end
 merke(function() for g in versteckt do if g.Parent then g.Enabled=true end end end)
 oberflaeche()
end
-- Mitarbeiter sind im Spiel echte Freunde, und so bleiben sie im Film (Jonas, 27.12.). neutral=1 zieht ihnen Firmenkleidung und Helm an.
-- Klassischer Kopf mit Gesicht und Bauhelm ueber dem echten Kopf. Der Kopf eines Freundes hat ohne seine Textur kein Gesicht.
local function helm(kopf,haut)
 local function teil(form,groesse,lage,farbe)
  local p=Instance.new("Part")
  p.Size=Vector3.new(1,1,1) p.Color=farbe p.CanCollide=false p.CanQuery=false p.CanTouch=false p.Massless=true
  local m=Instance.new("SpecialMesh") m.MeshType=form m.Scale=groesse m.Parent=p
  local w=Instance.new("Weld") w.Part0=kopf w.Part1=p w.C0=lage w.Parent=p
  p.Parent=workspace.CurrentCamera
  merke(function() p:Destroy() end)
  return p
 end
 local h=kopf.Size.Y
 local k=teil(Enum.MeshType.Head,Vector3.new(1.25,1.25,1.25)*h,CFrame.new(),haut)
 k.Size=Vector3.new(2,1,1)*h k.Mesh.Scale=Vector3.one*1.25
 local d=Instance.new("Decal") d.Texture="rbxasset://textures/face.png" d.Parent=k
 local gelb=Color3.fromHex("F5B83D")
 teil(Enum.MeshType.Sphere,Vector3.new(1.32,.95,1.38)*h,CFrame.new(0,.38*h,.02*h),gelb)
 teil(Enum.MeshType.Cylinder,Vector3.new(.07,1.55,1.5)*h,CFrame.new(0,.36*h,-.08*h)*CFrame.Angles(0,0,math.pi/2),gelb)
 setze(kopf,{LocalTransparencyModifier=1})
end
local function neutral()
 if not AUFTRAG.neutral then return end
 local haut,hemd,hose=Color3.fromHex("D7A47C"),Color3.fromHex("3855FA"),Color3.fromHex("263745")
 for _,m in firma:GetDescendants() do
  if not m:IsA("Model") or not (m.Name:find("^Crew") or m.Name=="Driver") or not m:FindFirstChildOfClass("Humanoid") then continue end
  for _,o in m:GetChildren() do
   if o:IsA("Accessory") or o:IsA("Clothing") or o:IsA("ShirtGraphic") then o.Parent=nil merke(function() if m.Parent then o.Parent=m end end)
   elseif o:IsA("BasePart") then
    if o:IsA("MeshPart") and o.TextureID~="" then local t=o.TextureID pcall(function() o.TextureID="" merke(function() o.TextureID=t end) end)
    end
    if o.Name=="Head" then helm(o,haut) end
    setze(o,{Color=if o.Name=="Head" or o.Name:find("Hand") then haut elseif o.Name:find("Torso") or o.Name:find("Arm") then hemd else hose})
   end
  end
 end
end
-- Bauteile: Das Spiel laesst jeden Kauf von oben hereinfallen (op01-motion, watchBuild). Der volle Hof steht schon,
-- also nimmt dieses Geraet die Gruppen kurz heraus und haengt sie im Takt wieder ein. Es laeuft dieselbe Bewegung wie beim Kauf.
local BLEIBT={Yard=true,Fence=true,Lines=true,Posts=true,Plants=true,Statue=true,Goods=true,Lift=true,Lift2=true,Quad=true,Pickup=true,Van=true,Truck=true,TruckBig=true,
 Extras_Staff=true,Extras_Works=true,Extras_Flags=true}
local HINFALL=.36 -- vom Einhaengen bis zum ersten Aufschlag
local heraus={}
local function gruppe(o)
 local n=o.Name
 return o:IsA("Model") and not BLEIBT[n] and not n:find("^Crew") and not n:find("^Guest") and not n:find("^Supply") and not n:find("^Site_")
end
local WEG={
 alles=function() return true end,
 tisch=function(n) return n:find("^Table")~=nil end,
 hallen=function(n)
  if n:find("^H[234]%u") or n:find("^Z%u") or n:find("^K%u") or n:find("^Dock") or n:find("^HallShelf") or n=="Extras_Guest" or n=="WoodRack" or n=="Palletizer" then return true end
  for _,k in {"Closet","Sofa","Vitrine","Bed","Dresser"} do if n:find("^"..k) then return true end end
  return false
 end,
}
local unsichtbar={}
-- Kaufplatten am Boden und Gedankenblasen der Kunden: nur in Aufnahmen ohne Anzeige weg. Der Server legt sie neu an, darum immer wieder.
local function schilder()
 for _,m in firma:GetDescendants() do
  if m.Name=="Disc" then for _,o in m:GetDescendants() do if o:IsA("BasePart") then unsichtbar[o]=true o.LocalTransparencyModifier=1 end end
  elseif m.Name=="Bubble" and m:IsA("BillboardGui") and m.Enabled then unsichtbar[m]=true m.Enabled=false end
 end
end
local function sichtbar()
 for o in unsichtbar do if o.Parent then if o:IsA("BillboardGui") then o.Enabled=true else o.LocalTransparencyModifier=0 end end end
end
local function ware()
 -- Pakete und Leute wuerden ohne Halle in der Luft stehen.
 for _,m in firma:GetChildren() do
  if m.Name~="Goods" and not m.Name:find("^Crew") and not m.Name:find("^Guest") and not m.Name:find("^Lift") then continue end
  if b.weg=="tisch" and m.Name~="Goods" then continue end -- die Halle steht, die Leute arbeiten weiter
  for _,o in m:GetDescendants() do
   if o:IsA("BasePart") or o:IsA("Decal") then unsichtbar[o]=true o.LocalTransparencyModifier=1
   elseif o:IsA("BillboardGui") and o.Enabled then unsichtbar[o]=true o.Enabled=false end
  end
 end
end
local function raeume()
 if not b.weg then return end
 merke(function()
  for _,o in heraus do o.Parent=firma end
  heraus={}
  task.wait(2.5) -- alles faellt noch einmal an seinen Platz
  sichtbar()
 end)
 for _,o in firma:GetChildren() do if gruppe(o) and WEG[b.weg](o.Name) then table.insert(heraus,o) end end
 for _,o in heraus do o.Parent=nil end
 ware()
end
local function einbauen(muster)
 for i=#heraus,1,-1 do
  local o=heraus[i]
  for k=2,#muster do
   if o.Name:find(muster[k]) then table.remove(heraus,i) o.Parent=firma break end
  end
 end
end
local function stellFigur()
 local c,root,hum=figur()
 if not root then return end
 local alt=root.CFrame
 if b.figur then
  if hum.SeatPart then hum.Sit=false warte(.4) end
  local p=stelle(hof({b.figur[1],b.figur[2],0}))
  c:PivotTo(CFrame.new(p+Vector3.new(0,3.2,0))*pivot.Rotation*CFrame.Angles(0,-b.figur[3],0))
  merke(function() if root.Parent and not b.fahrt then c:PivotTo(alt) end end)
 end
end
local knopf=game.ReplicatedStorage:WaitForChild("WMAction")
local function saege()
 -- Der Hocker saegt 6 s, die Aufnahme braucht 4,5 s davon: immer frisch beginnen.
 for _=1,90 do if player:GetAttribute("WMRunning")~="Saw" then break end warte(.1) end
 local c=figur()
 local pr=firma:FindFirstChild("Work")
 pr=pr and pr:FindFirstChildOfClass("ProximityPrompt")
 if not pr or not c then error("Saege fehlt",0) end
 c:PivotTo(CFrame.new(stelle(hof({-36.88,-7.4,0}))+Vector3.new(0,3.2,0))*pivot.Rotation)
 for _=1,4 do
  warte(.5)
  knopf:FireServer(pr)
  for _=1,10 do if player:GetAttribute("WMRunning")=="Saw" then return end warte(.1) end
 end
 error("die Saege startet nicht",0)
end
local function verkauf()
 local bucht=tostring(player:GetAttribute("WMBay")):match("%d$")
 local p=bucht and world.Dealer:FindFirstChild("Bay"..bucht)
 local pr=p and p:FindFirstChildOfClass("ProximityPrompt")
 if pr then knopf:FireServer(pr) end
end

-- Fahren: der Besitzer sitzt am Steuer, WM02Drive liest TestThrottle und TestSteer (wie die Fahrtests).
local rig=firma:FindFirstChild(b.an or b.folgt or "")
local punkte
local function setzRig(cf)
 rig:PivotTo(cf)
 local t=rig:FindFirstChild("Trailer")
 if t then t:PivotTo(rig.Chassis.CFrame*CFrame.new(0,0,rig:GetAttribute("Behind") or 0)) end
 for _,o in rig:GetDescendants() do if o:IsA("BasePart") then o.AssemblyLinearVelocity=Vector3.zero o.AssemblyAngularVelocity=Vector3.zero end end
end
local function einsteigen()
 local c,root,hum=figur()
 local seat=rig.Seat
 if hum.SeatPart==seat then return end
 if hum.SeatPart then hum.Sit=false warte(.5) end
 local pr=seat:FindFirstChild("DrivePrompt")
 for _=1,4 do
  c:PivotTo(CFrame.new(seat.Position+seat.CFrame.RightVector*-6+Vector3.new(0,2,0)))
  warte(.5)
  knopf:FireServer(pr)
  for _=1,10 do if hum.SeatPart==seat then return end warte(.1) end
 end
 error("die Figur steigt nicht ein",0)
end
local function autos()
 local list={}
 for _,m in workspace:GetChildren() do local h=m:FindFirstChild("CarHull") if h then table.insert(list,h.Position) end end
 return list
end
-- Gerades, freies Stueck der Dorfrunde, rechte Spur. Die Punkte gehoeren dem Verkehr des Spiels.
local function stadt(meter)
 local mod
 for _,o in player.PlayerScripts:GetDescendants() do if o:IsA("ModuleScript") and o.Name=="Lanes" then mod=o end end
 if not mod then error("Fahrspuren (Lanes) fehlen",0) end
 local wahl={}
 for _,lane in require(mod) do
  local n=#lane
  local step=(lane[2]-lane[1]).Magnitude
  local count=math.ceil(meter/M/step)
  for i=1,n,3 do
   local p,bend={},0
   for k=0,count do p[k+1]=lane[(i+k-1)%n+1] end
   for k=2,count do bend+=((p[k]-p[k-1]).Unit):Angle((p[k+1]-p[k]).Unit) end
   table.insert(wahl,{p=p,bend=bend})
  end
 end
 table.sort(wahl,function(x,y) return x.bend<y.bend end)
 -- Die geradesten Stuecke liegen alle auf derselben Strasse. Darum nur Anfaenge mit Abstand, sonst blockiert ein Auto alle zugleich.
 local orte={}
 for _,w in wahl do
  local nah=false
  for _,o in orte do if (o.p[1]-w.p[1]).Magnitude<90 then nah=true break end end
  if not nah then table.insert(orte,w) end
  if #orte==14 then break end
 end
 wahl=orte
 local cam=workspace.CurrentCamera
 local bis=os.clock()+25
 while os.clock()<bis do
  for i=1,#wahl do
   local p=wahl[i].p
   -- Autos sind nur in der Naehe der Kamera im Bild.
   cam.CameraType=Enum.CameraType.Scriptable
   cam.CFrame=CFrame.lookAt(p[1]+Vector3.new(0,60,0),p[#p])
   pcall(function() player:RequestStreamAroundAsync(p[1],2) end)
   warte(.5)
   local frei=boden(p[1])~=nil
   -- Die Gegenspur liegt rund 13 Studs daneben und darf befahren sein. Nur am Start braucht das Fahrzeug mehr Platz.
   for _,at in autos() do for k,q in p do if (at-q).Magnitude<(if k<3 then 24 else 9) then frei=false end end end
   if frei then return p end
  end
 end
 error("kein freies Stueck Strasse gefunden",0)
end
local lock=function() return .5 end
local function aufstellen()
 if not b.fahrt then return end
 local heim=rig.Chassis.CFrame
 einsteigen()
 merke(function()
  rig:SetAttribute("TestThrottle",nil) rig:SetAttribute("TestSteer",nil)
  setzRig(heim) task.wait(.3)
  local _,_,hum=figur()
  if hum then hum.Sit=false end
 end)
 warte(.3)
 local ok,R=pcall(require,game.ReplicatedFirst.WMRigs)
 if ok then lock=R.lock end
 local w=b.fahrt.weg
 if w=="stadt" then punkte=stadt(b.fahrt.meter)
 else
  punkte={}
  local p,q=w[1],w[2]
  local n=math.ceil(math.max(math.abs(q[1]-p[1]),math.abs(q[2]-p[2]))/3)
  for i=0,n do punkte[i+1]=hof({p[1]+(q[1]-p[1])*i/n,p[2]+(q[2]-p[2])*i/n,0}) end
 end
 local a,z=punkte[1],punkte[2]
 local g=boden(a,{(figur()),rig}) or a
 local from=Vector3.new(a.X,g.Y+(rig:GetAttribute("Height") or 1.8)+.15,a.Z)
 setzRig(CFrame.lookAt(from,from+(z-a)*Vector3.new(1,0,1)))
 rig:SetAttribute("TestThrottle",0) rig:SetAttribute("TestSteer",0)
 warte(.8)
end
local naechster=2
local function lenke()
 if not punkte then return end
 local c=rig.Chassis
 local flach=Vector3.new(1,0,1)
 while naechster<#punkte and ((punkte[naechster]-c.Position)*flach).Magnitude<15 do naechster+=1 end
 local d=(punkte[naechster]-c.Position)*flach
 local rel=c.CFrame:VectorToObjectSpace(d)
 local winkel=math.atan2(rel.X,-rel.Z)
 local v=c.AssemblyLinearVelocity.Magnitude
 local rest=((punkte[#punkte]-c.Position)*flach).Magnitude
 local gas=if naechster==#punkte and rest<v*v/70+8 then -1 else 1
 if gas<0 and v<4 then gas=0 end
 rig:SetAttribute("TestThrottle",gas)
 rig:SetAttribute("TestSteer",math.clamp(winkel*.8/lock(rig,v),-1,1))
end

local mal=AUFTRAG.zeitlupe or 1 -- 2 = Kamera halb so schnell, der Schnitt spielt doppelt so schnell ab
if b.fahrt or b.tat then mal=1 end
local dauer=(plan.dauer+2*PLAN.rand)*mal
task.spawn(function()
 local summe,bilder,laengstes=0,0,0
 local link
 merke(function()
  if link then link() end
  local k=pg:FindFirstChild("WMTrailerKlappe") if k then k:Destroy() end
 end)
 local ok,why=xpcall(function()
  local cam=workspace.CurrentCamera
  local alt={cam.CameraType,cam.CFrame,cam.FieldOfView}
  merke(function() cam.CameraType=alt[1] cam.FieldOfView=alt[3] if alt[1]==Enum.CameraType.Scriptable then cam.CFrame=alt[2] end end)
  if not b.hud then merke(sichtbar) end
  leise() licht() neutral()
  stellFigur()
  aufstellen()
  if b.tat=="saege" then saege() end
  raeume()
  local t=-1e9 -- Zeit seit Anfang der Bahn
  local start,letzte
  local fertigBild=false
  local naechstesWare=0
  local popAn={}
  local spielFov=b.spiel and cam.FieldOfView
  local function bild()
   if fertig then return end
   local now=os.clock()
   if letzte and start and t>=0 and t<dauer then local d=now-letzte summe+=d bilder+=1 laengstes=math.max(laengstes,d) end
   letzte=now
   local u=0
   if AUFTRAG.standbild then u=AUFTRAG.standbild
   elseif start then
    t=now-start-plan.vorlauf
    u=t/dauer
    lenke()
    for i,p in b.pops or {} do
     if not popAn[i] and t>=(PLAN.rand+p[1])*mal-HINFALL then popAn[i]=true einbauen(p) end
    end
    if b.tat=="verkauf" and not popAn.v and t>=PLAN.rand+.9 then popAn.v=true verkauf() end
   end
   if now>naechstesWare then
    naechstesWare=now+.25
    if b.weg then ware() end
    if not b.hud then schilder() end
   end
   if not b.hud then oberflaeche() end
   local cf,fov,falsch=auge(id,u,rig)
   if falsch then error(falsch,0) end
   if cf then cam.CameraType=Enum.CameraType.Scriptable cam.CFrame=cf cam.FieldOfView=fov
   elseif spielFov then cam.FieldOfView=spielFov+(fov-b.fov[1]) end
   if start and t>=dauer then fertigBild=true end
  end
  local fehler
  local function sicher() local o,e=pcall(bild) if not o then fehler=e end end
  if not pcall(function() run:BindToRenderStep("WMTrailer",Enum.RenderPriority.Camera.Value+20,sicher) end) then
   local con=run.Heartbeat:Connect(sicher)
   link=function() con:Disconnect() end
  else link=function() run:UnbindFromRenderStep("WMTrailer") end end
  -- Teile rings um die Kamera duerfen noch nachladen.
  warte(1.2)
  if fehler then error(fehler,0) end
  if AUFTRAG.standbild then
   for _,p in b.pops or {} do einbauen(p) end
   melde("laeuft "..id.." Standbild")
   warte(AUFTRAG.halten or 8)
   return
  end
  local k=flaeche(MAGENTA)
  warte(PLAN.klappe)
  start=os.clock()
  k:Destroy()
  local bis=os.clock()+plan.vorlauf+dauer+3
  repeat pruefeStopp() if fehler then error(fehler,0) end task.wait() until fertigBild or os.clock()>bis
 end,function(e) return tostring(e) end)
 local text=if ok then ("fertig %d %s Bilder/s %.0f, laengstes Bild %d ms"):format(id,plan.name,if summe>0 then bilder/summe else 0,laengstes*1000) else "FEHLER "..id..": "..tostring(why)
 ende(text)
end)
return ("Aufnahme %d %s laeuft, %.1f s ab der Klappe. Fertig, wenn workspace-Attribut WMTrailer mit fertig oder FEHLER beginnt."):format(id,plan.name,plan.vorlauf+dauer)

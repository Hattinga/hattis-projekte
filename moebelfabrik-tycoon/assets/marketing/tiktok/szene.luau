-- Client des Spieltests: Buehnenszenen fuer die TikToks. Aufruf nur ueber snippet.mjs, vorher fundus.luau auf dem Server.
-- Alles hier ist lokal und nach der Aufnahme wieder weg. Kamera um 90 Grad gerollt, der Schnitt dreht das Bild hochkant.
local AUFTRAG=nil --@AUFTRAG
local M=.28
local run=game:GetService("RunService")
local L=game:GetService("Lighting")
local pl=game.Players.LocalPlayer
local pg=pl.PlayerGui
local world=workspace.WerkstueckWM02
local pivot=world[pl:GetAttribute("WMPlot")]:GetPivot()
local firma=world[pl:GetAttribute("WMPlot")].Business
local lib=game.ReplicatedStorage:FindFirstChild("TTFundus")
if not lib then return "FEHLER: fundus.luau fehlt" end
if tostring(workspace:GetAttribute("WMTrailer")):find("^laeuft") then return "FEHLER: laeuft schon" end
local function hof(x,y,z) return pivot*Vector3.new(x/M,z/M,-y/M) end
-- Orte: Mitte und Richtung v (in die die Kamera schaut), u liegt rechts davon. Meter.
local ORT={platz={159.5,-93.5,.45,.89},sand={181,-236,.45,.89},strasse={169.7,-82.4,-.88,.475},hof={-19,-25,.39,.92}}
local ort
local grund={} -- Bodenhoehe des Ortes, Hoehen der Kamera zaehlen ab dort
local function P(u,v,z) local p=hof(ort[1]+ort[4]*u+ort[3]*v,ort[2]-ort[3]*u+ort[4]*v,0) return Vector3.new(p.X,(grund[ort] or p.Y)+(z or 0)/M,p.Z) end
local rp=RaycastParams.new() rp.RespectCanCollide=true
local function boden(p)
 rp.FilterDescendantsInstances={pl.Character}
 local h=workspace:Raycast(Vector3.new(p.X,p.Y+(grund[ort] and 4 or 12),p.Z),Vector3.new(0,-60,0),rp)
 return h and h.Position or p
end
local buehne=Instance.new("Folder") buehne.Name="TTBuehne" buehne.Parent=workspace

-- Figuren: jedes Glied wird aus den Gelenkpunkten des Modells berechnet.
local GL={{"UpperTorso","LowerTorso","WaistRigAttachment"},{"Head","UpperTorso","NeckRigAttachment"},
 {"LeftUpperArm","UpperTorso","LeftShoulderRigAttachment"},{"LeftLowerArm","LeftUpperArm","LeftElbowRigAttachment"},{"LeftHand","LeftLowerArm","LeftWristRigAttachment"},
 {"RightUpperArm","UpperTorso","RightShoulderRigAttachment"},{"RightLowerArm","RightUpperArm","RightElbowRigAttachment"},{"RightHand","RightLowerArm","RightWristRigAttachment"},
 {"LeftUpperLeg","LowerTorso","LeftHipRigAttachment"},{"LeftLowerLeg","LeftUpperLeg","LeftKneeRigAttachment"},{"LeftFoot","LeftLowerLeg","LeftAnkleRigAttachment"},
 {"RightUpperLeg","LowerTorso","RightHipRigAttachment"},{"RightLowerLeg","RightUpperLeg","RightKneeRigAttachment"},{"RightFoot","RightLowerLeg","RightAnkleRigAttachment"}}
local A=CFrame.Angles local R=math.rad
local function stelle(f,w)
 local m=f.m
 local cf={LowerTorso=f.cf*CFrame.new(0,f.hoch+(w.y or 0),0)*(w.root or CFrame.identity)}
 for _,g in GL do
  local c,p=m[g[1]],m[g[2]]
  cf[g[1]]=cf[g[2]]*p[g[3]].CFrame*(w[g[1]] or CFrame.identity)*c[g[3]].CFrame:Inverse()
 end
 for n,x in cf do m[n].CFrame=x end
 return cf
end
local alle={}
local function teil(kopf,form,size,lage,farbe)
 local p=Instance.new("Part") p.Shape=form p.Size=size p.Color=Color3.fromHex(farbe) p.Material=Enum.Material.SmoothPlastic p.CanCollide=false p.CanQuery=false p.Massless=true p.CFrame=kopf.CFrame*lage
 local w=Instance.new("WeldConstraint") w.Part0=kopf w.Part1=p w.Parent=p p.Parent=kopf.Parent return p
end
local HAAR={P1="6B4423",P2="1E1A18",P3="C98B3C",P4="2B211C",P5="A5482A",P6="15120F"}
local function haare(m,name)
 local h=m.Head local b=h.Size.Y
 if not HAAR[name] then return end
 teil(h,Enum.PartType.Ball,Vector3.one*1.16*b,CFrame.new(0,.16*b,.13*b),HAAR[name])
 if name=="P5" or name=="P3" then teil(h,Enum.PartType.Ball,Vector3.one*.55*b,CFrame.new(0,.2*b,.72*b),HAAR[name]) end
end
local function figur(name,u,v,zu,rolle,s)
 local m=lib[name]:Clone() if s then m:ScaleTo(s) end
 local at=boden(P(u,v))
 local z=P(zu[1],zu[2])
 local f={m=m,cf=CFrame.lookAt(at,Vector3.new(z.X,at.Y,z.Z)),hoch=0,rolle=rolle,n=#alle}
 local r=stelle(f,{})
 local tief=math.huge
 for _,n in {"LeftFoot","RightFoot"} do tief=math.min(tief,r[n].Y-m[n].Size.Y/2) end
 f.hoch=at.Y-tief
 -- Die Vorlage hat ein leeres HumanoidRootPart, das stoert nur.
 if m:FindFirstChild("HumanoidRootPart") then m.HumanoidRootPart.Transparency=1 m.HumanoidRootPart.CFrame=f.cf end
 haare(m,name) m.Parent=buehne table.insert(alle,f) return f
end
local function ding(name,u,v,zu,s,h)
 local m=lib[name]:Clone() m:ScaleTo(s or 1.8)
 local at=boden(P(u,v))+Vector3.new(0,h or 0,0) local z=P(zu[1],zu[2])
 m:PivotTo(CFrame.lookAt(at,Vector3.new(z.X,at.Y,z.Z))*A(0,R((name=="Chair" or name=="SofaLux") and 180 or 0),0)) m.Parent=buehne return m
end
local function oma(f)
 local h=f.m.Head
 teil(h,Enum.PartType.Ball,Vector3.one*1.42*h.Size.Y/1.2,CFrame.new(0,.22,.14),"E9E6EE")
 teil(h,Enum.PartType.Ball,Vector3.one*.72,CFrame.new(0,.95,.3),"E9E6EE")
 local hand=f.m.RightHand teil(hand,Enum.PartType.Block,Vector3.new(.16,2.5,.16),CFrame.new(0,-1.0,-.1),"6B4423")
end
local function puls(t,bpm) local x=(t*bpm/60)%1 return .5-.5*math.cos(x*math.pi*2) end
-- Rollen: Winkel je Zeit. Vorwaerts heben ist +X bei den Schultern.
local ROLLE={}
function ROLLE.steht(f,t) local s=math.sin(t*1.7+f.n*1.9)
 return {UpperTorso=A(R(1.5*s),0,0),Head=A(0,R((f.blick or 0)+4*math.sin(t*.8+f.n)),0),LeftUpperArm=A(R(3*s),0,R(-5)),RightUpperArm=A(R(-3*s),0,R(5))} end
function ROLLE.isst(f,t) local k=puls(t+f.n*.31,82)
 return {UpperTorso=A(R(-6*k),0,0),Head=A(R(-8*k),R(f.blick or 0),0),RightUpperArm=A(R(35+42*k),0,R(-8*k)),RightLowerArm=A(R(55+62*k),0,0),LeftUpperArm=A(R(38),0,R(4)),LeftLowerArm=A(R(48),0,0)} end
function ROLLE.schlaeft(f,t) local s=math.sin(t*1.5+f.n*1.3)
 return {root=A(R(-3+3*s),0,R(5*math.sin(t*1.1+f.n*2))),Head=A(R(-34+5*s),0,R(f.n%2==0 and 14 or -14)),LeftUpperArm=A(R(6),0,R(-3)),RightUpperArm=A(R(6),0,R(3)),UpperTorso=A(R(-9),0,0)} end
function ROLLE.oma(f,t) local z=math.sin(t*34)*1.1
 return {UpperTorso=A(R(-26+z),0,R(z*.6)),Head=A(R(24),0,R(z)),RightUpperArm=A(R(46+z),0,0),RightLowerArm=A(R(22),0,0),LeftUpperArm=A(R(14),0,R(-4)),LeftUpperLeg=A(R(7+z*.6),0,0),LeftLowerLeg=A(R(-12),0,0),RightUpperLeg=A(R(7-z*.6),0,0),RightLowerLeg=A(R(-12),0,0),y=-.05} end
-- Huss: beide Arme pumpen, Knie federn. Der Takt kommt aus dem Schnitt (f.bpm).
function ROLLE.huss(f,t) local k=puls(t,f.bpm or 120)
 return {y=-.22*k,UpperTorso=A(R(-10-12*k),0,0),Head=A(R(12+4*k),R(f.blick or 0),0),LeftUpperArm=A(R(75-62*k),0,R(-14)),RightUpperArm=A(R(75-62*k),0,R(14)),LeftLowerArm=A(R(62+40*k),0,0),RightLowerArm=A(R(62+40*k),0,0),
  LeftUpperLeg=A(R(16*k),0,0),RightUpperLeg=A(R(16*k),0,0),LeftLowerLeg=A(R(-32*k),0,0),RightLowerLeg=A(R(-32*k),0,0),LeftFoot=A(R(16*k),0,0),RightFoot=A(R(16*k),0,0)} end
function ROLLE.saegt(f,t) local k=puls(t,f.bpm or 120)
 return {UpperTorso=A(R(-20-8*k),R(8*k),0),Head=A(R(f.kopf or 6),0,0),RightUpperArm=A(R(40+34*k),0,0),RightLowerArm=A(R(64-44*k),0,0),LeftUpperArm=A(R(52),0,R(-8)),LeftLowerArm=A(R(22),0,0)} end
function ROLLE.sitzt(f,t) local s=math.sin(t*1.6+f.n*1.4)
 local dreh=0 if f.dreh then local a=math.clamp((t-f.dreh)/.22,0,1) dreh=(f.kopfzu or 0)*a*a*(3-2*a) end
 return {y=f.sitz or -1.05,LeftUpperLeg=A(R(88),0,0),RightUpperLeg=A(R(88),0,0),LeftLowerLeg=A(R(-86),0,0),RightLowerLeg=A(R(-86),0,0),UpperTorso=A(R(2*s),R(dreh*.3),0),Head=A(0,R(dreh*.7),0),
  LeftUpperArm=A(R(34),0,R(-2)),RightUpperArm=A(R(34),0,R(2)),LeftLowerArm=A(R(34),0,0),RightLowerArm=A(R(34),0,0)} end
function ROLLE.starrt(f,t) local a=if f.ab then math.clamp((t-f.ab)/.3,0,1) else 1
 return {Head=A(R((f.nick or 0)*a),R((f.blick or 0)*a),0),LeftUpperArm=A(0,0,R(-4)),RightUpperArm=A(0,0,R(4))} end
function ROLLE.zeigt(f,t) local k=puls(t,150)
 return {Head=A(0,R(f.blick or 0),0),RightUpperArm=A(R(84+4*k),0,0),RightLowerArm=A(R(6),0,0),LeftUpperArm=A(0,0,R(-4))} end

local tick={} -- weitere Bewegungen je Bild
local nacht=false
local function saege(u,v,drehung)
 -- Die Saege steht im Hof bei (-36,6): Lage zur Figur bleibt dieselbe wie im Spiel.
 local alt=CFrame.new(hof(-36.5,-6,0))*pivot.Rotation
 local at=boden(P(u,v))
 local neu=CFrame.lookAt(at,at+(P(0,1)-P(0,0)))*A(0,R(drehung),0)
 local m=firma.Starter:Clone()
 for _,o in m:GetDescendants() do if o:IsA("BasePart") then o.CanCollide=false o.CanQuery=false o.Anchored=true o.CFrame=neu*alt:ToObjectSpace(o.CFrame) if o.Name=="Hull" then o.Transparency=1 end elseif not o:IsA("Model") then o:Destroy() end end
 m.Parent=buehne
 local blatt={} for _,o in m:GetDescendants() do if o.Name:find("Tool") then table.insert(blatt,{o,o.CFrame}) end end
 local f=figur("Held",0,0,{0,1},"saegt")
 f.cf=neu*CFrame.new(-.1/M,0,.92/M)
 table.insert(tick,function(t) for _,b in blatt do b[1].CFrame=CFrame.new(neu.LookVector*(puls(t,f.bpm or 120)-.5)*.9)*b[2] end end)
 -- Saegespaene
 local quelle=Instance.new("Part") quelle.Size=Vector3.new(.4,.1,.6) quelle.Transparency=1 quelle.Anchored=true quelle.CanCollide=false quelle.CFrame=neu*CFrame.new(-.07/M,.92/M,0) quelle.Parent=buehne
 local e=Instance.new("ParticleEmitter") e.Texture="rbxasset://textures/particles/smoke_main.dds" e.Color=ColorSequence.new(Color3.fromHex("E8BF8C")) e.Size=NumberSequence.new(.13,.05) e.Lifetime=NumberRange.new(.5,.8) e.Rate=90 e.Speed=NumberRange.new(5,9) e.SpreadAngle=Vector2.new(40,40) e.Acceleration=Vector3.new(0,-30,0) e.Transparency=NumberSequence.new(0) e.LightInfluence=1 e.Parent=quelle
 return f,neu
end
-- Tisch mit Tellern
local function tisch(u,v)
 local t=ding("Table",u,v,{u,v+1},2.3)
 local cf,s=t:GetBoundingBox()
 for i,d in {{-.8,.75},{.8,.75},{0,-.8}} do
  local p=Instance.new("Part") p.Shape=Enum.PartType.Cylinder p.Size=Vector3.new(.08,.9,.9) p.Color=Color3.new(1,1,1) p.Anchored=true p.CanCollide=false p.CanQuery=false
  p.CFrame=cf*CFrame.new(d[1],s.Y/2+.05,d[2])*A(0,0,math.pi/2) p.Parent=buehne
  local e=p:Clone() e.Shape=Enum.PartType.Ball e.Size=Vector3.one*.42 e.Color=Color3.fromHex(({"E2574C","F0B93A","4CAF7A"})[i]) e.CFrame=p.CFrame*CFrame.new(.2,0,0) e.Parent=buehne
 end
end
-- Szenen: kamera(t) liefert Auge, Ziel, Bildbreite in Grad. dauer in Sekunden.
local S={}
S[21]=function() -- alle stehen um den Tisch
 ort=ORT.platz tisch(0,4.2)
 figur("P1",-.85,4.2,{0,4.2},"steht").blick=-25 figur("P2",.87,4.25,{0,4.2},"steht").blick=25 figur("P5",.05,5.0,{0,0},"steht")
 figur("P3",-1.5,5.1,{0,0},"steht") figur("P4",1.55,5.15,{0,0},"steht") figur("P6",-.75,5.75,{0,0},"steht") figur("P7",.85,5.8,{0,0},"steht")
 return 4.4,function(a) return P(.1-.2*a,2.12+.1*a,2.35-.35*a),P(0,4.6,1.15),78-14*a end end
S[22]=function() -- essen im Stehen
 ort=ORT.platz tisch(0,4.5)
 figur("P1",-.72,4.55,{0,4.5},"isst").blick=-30 figur("P2",.74,4.55,{0,4.5},"isst").blick=30 figur("P5",0,5.3,{0,0},"isst")
 return 3.2,function(a) return P(.25,2.15+.15*a,1.85),P(0,4.7,1.1),62-4*a end end
S[23]=function() -- schlafen im Stehen
 nacht=true ort=ORT.platz
 for i=0,3 do figur("P"..({1,4,5,3})[i+1],-1.27+i*.85,4.8+(i%2)*.35,{-1.27+i*.85,0},"schlaeft") end
 return 3.2,function(a) return P(-.5+.7*a,2.2,1.7),P(-.15+.3*a,4.9,1.1),68 end end
S[24]=function() -- Oma
 ort=ORT.platz local f=figur("P7",0,4.2,{-.3,0},"oma",.92) oma(f)
 return 4.2,function(a) return P(-.2,1.6+.75*a,1.35),P(0,4.2,.92+.12*a),50-10*a end end
S[25]=function() -- eine Saege
 ort=ORT.sand saege(0,0,150)
 return 3.4,function(a) return P(-1.0+.5*a,-3.9+1.0*a,1.6),P(-.1,0,.95),50-4*a end end
S[26]=function() -- huss, huss, huss
 ort=ORT.sand local f=saege(0,0,150) f.kopf=16 local m=f.cf.Position
 return 3.4,function(a) local l=f.cf.LookVector local r=f.cf.RightVector return m+l*(2.5/M)+r*(-.55/M)+Vector3.new(0,1.65/M,0),m+l*(.35/M)+Vector3.new(0,1.12/M,0),48-6*a end end
S[27]=function() -- pumpen vor der Kamera
 ort=ORT.sand local f=figur("Held",0,0,{0,-3},"huss")
 return 3.4,function(a) return P(.15,-2.35+.35*a,.85),P(0,0,1.0),50-4*a end end
local function reihen(zu)
 local n=0
 for r=0,3 do for i=0,3 do
  local u,v=(i-1.5)*1.02+(if i>=2 then .28 else -.28),2.7+r*1.05
  n+=1 local name="P"..((n*3+r)%6+1)
  ding("Chair",u,v,{u,0},1.75)
  local f=figur(name,u,v-.03,{u,-6},"sitzt") if zu then f.dreh=zu f.kopfzu=math.clamp(if u<0 then -58 else 58,-60,60) end
 end end
end
S[28]=function() -- jeder hat einen Stuhl
 ort=ORT.hof reihen()
 ding("SofaLux",0,2.0,{0,0},2.6) local o=figur("P7",0,1.98,{0,-6},"sitzt",.92) oma(o) o.sitz=-1.0
 return 3.8,function(a) return P(.2,-.9-2.4*a,1.5+1.3*a),P(0,3.2,1.0+.5*a),54 end end
S[29]=function() -- nur ich nicht
 ort=ORT.hof reihen(1.0)
 local f=figur("Held",0,3.05,{0,-6},"starrt") f.ab=1.6 f.nick=-3
 return 5.2,function(a) return P(0,-1.6+2.3*a,1.9-.2*a),P(0,3.05,1.05+.2*a),52-6*a end end
-- Video 3: ein Hocker
S[31]=function() ort=ORT.platz local f=figur("P5",0,4.6,{0,0},"zeigt") f.blick=0
 return 3.4,function(a) return P(.3,2.2+.2*a,1.5),P(0,4.6,1.12),56-6*a end end
S[32]=function() ort=ORT.sand local f=figur("Held",0,0,{0,-3},"starrt") f.ab=.9 f.nick=-6
 return 3.4,function(a) return P(0,-2.4+.9*a,1.35),P(0,0,1.2),48-6*a end end
local function sattel(u,v,quer)
 local m=firma.TruckBig:Clone()
 for _,o in m:GetDescendants() do if o:IsA("BasePart") then o.Anchored=true o.CanCollide=false o.CanQuery=false elseif not (o:IsA("Model") or o:IsA("Folder") or o:IsA("DataModelMesh") or o:IsA("SurfaceAppearance") or o:IsA("Decal") or o:IsA("Texture")) then o:Destroy() end end
 local c=firma.TruckBig.Chassis
 local at=boden(P(u,v))+Vector3.new(0,firma.TruckBig:GetAttribute("Height") or 2.5,0)
 local flach=CFrame.lookAt(c.Position,c.Position+c.CFrame.LookVector*Vector3.new(1,0,1))
 local neu=CFrame.lookAt(at,at+(P(0,-1)-P(0,0)))*A(0,R(quer),0)
 for _,o in m:GetDescendants() do if o:IsA("BasePart") then o.CFrame=neu*flach:ToObjectSpace(o.CFrame) end end
 local t=m:FindFirstChild("Trailer") if t then t:PivotTo(neu*CFrame.new(0,0,firma.TruckBig:GetAttribute("Behind") or 0))
  for n,x in {L=-4.25,R=4.25} do local w,k=t:FindFirstChild("TrailerSide"..n.."_3855FA"),t.Trailer_3855FA if w then w.CFrame=k.CFrame*CFrame.new(x,.05,0) end end -- Seitenwaende zu
 end
 m.Parent=buehne return m
end
S[33]=function() -- geliefert: ein Hocker vor dem Sattelzug
 ort=ORT.strasse sattel(2.6,9.5,-14) ding("Stool",0,3.1,{0,0},1.7)
 local f=figur("P5",-.95,3.5,{.2,2.6},"starrt") f.nick=-14 f.blick=-10 local h=figur("Held",1.0,3.6,{0,-3},"starrt")
 return 4.2,function(a) return P(0,1.3-2.6*a,.6+.8*a),P(0,3.3,.45+.95*a),46+10*a end end
S[34]=function() -- wackelt
 ort=ORT.strasse sattel(2.6,9.5,-14) local s=ding("Stool",0,3.1,{0,0},1.7) local s0=s:GetPivot()
 table.insert(tick,function(t) s:PivotTo(s0*CFrame.Angles(0,0,math.rad(math.max(0,3.5*math.sin(t*9))))) end)
 local f=figur("P5",-.62,3.35,{.1,-3},"starrt") f.nick=-4
 return 4.2,function(a) return P(-.15,.7+.25*a,1.3),P(-.3,3.3,.92),46-5*a end end

local bau=S[AUFTRAG.shot]
if not bau then buehne:Destroy() return "FEHLER: Szene unbekannt" end
workspace:SetAttribute("WMTrailer","laeuft "..AUFTRAG.shot)
local zurueck={}
local function ende(text) for i=#zurueck,1,-1 do pcall(zurueck[i]) end buehne:Destroy() workspace:SetAttribute("WMTrailer",text) end
task.spawn(function()
 local ok,why=xpcall(function()
  local cam=workspace.CurrentCamera
  run:UnbindFromRenderStep("LK")
  -- Nachladen, bevor der Boden gesucht wird.
  local o=ORT[({[25]="sand",[26]="sand",[27]="sand",[32]="sand",[28]="hof",[29]="hof",[33]="strasse",[34]="strasse"})[AUFTRAG.shot] or "platz"]
  local da=hof(o[1],o[2],2)
  cam.CameraType=Enum.CameraType.Scriptable cam.CFrame=CFrame.new(da+Vector3.new(0,10,0))
  pcall(function() pl:RequestStreamAroundAsync(da,5) end) task.wait(1)
  ort=o grund[o]=boden(P(0,if o==ORT.sand then 0 else 3.5)).Y
  local dauer,kam=bau()
  if AUFTRAG.bpm then for _,f in alle do f.bpm=AUFTRAG.bpm end end
  if nacht then
   local alt={L.ClockTime,L.Brightness,L.ExposureCompensation,L.Ambient}
   L.ClockTime=.3 L.Brightness=2 L.ExposureCompensation=.55 L.Ambient=Color3.fromRGB(70,85,130)
   table.insert(zurueck,function() L.ClockTime,L.Brightness,L.ExposureCompensation,L.Ambient=alt[1],alt[2],alt[3],alt[4] end)
  end
  pl:SetAttribute("WMFlight",true) table.insert(zurueck,function() pl:SetAttribute("WMFlight",nil) end)
  local gui=game:GetService("StarterGui")
  pcall(function() gui:SetCoreGuiEnabled(Enum.CoreGuiType.All,false) end) pcall(function() gui:SetCore("TopbarEnabled",false) end)
  table.insert(zurueck,function() pcall(function() gui:SetCoreGuiEnabled(Enum.CoreGuiType.All,true) gui:SetCore("TopbarEnabled",true) end) end)
  local pps=game:GetService("ProximityPromptService") pps.Enabled=false table.insert(zurueck,function() pps.Enabled=true end)
  local aus={}
  table.insert(zurueck,function() for g in aus do if g.Parent then g.Enabled=true end end cam.CameraType=Enum.CameraType.Custom cam.FieldOfView=70 end)
  table.insert(zurueck,function() if pl.Character then for _,q in pl.Character:GetDescendants() do if q:IsA("BasePart") or q:IsA("Decal") then q.LocalTransparencyModifier=0 end end end end)
  local start,fertig,fehler
  local weg={}
  if o==ORT.strasse then
   task.spawn(function() while buehne.Parent do for _,m in workspace:GetChildren() do if m:FindFirstChild("CarHull") then for _,q in m:GetDescendants() do if q:IsA("BasePart") then weg[q]=true q.LocalTransparencyModifier=1 end end end end task.wait(.15) end end)
   table.insert(zurueck,function() for q in weg do q.LocalTransparencyModifier=0 end end)
  end
  run:BindToRenderStep("TT",Enum.RenderPriority.Last.Value,function()
   local a,b=pcall(function()
    for _,g in pg:GetChildren() do if g:IsA("LayerCollector") and g.Name~="WMTrailerKlappe" and g.Enabled then aus[g]=true g.Enabled=false end end
    if pl.Character then for _,q in pl.Character:GetDescendants() do if q:IsA("BasePart") or q:IsA("Decal") then q.LocalTransparencyModifier=1 end end end
    local t=if AUFTRAG.standbild then AUFTRAG.standbild*dauer elseif start then os.clock()-start else 0
    if start and t>=dauer then fertig=true end
    for _,f in alle do stelle(f,ROLLE[f.rolle](f,t)) end
    for _,f in tick do f(t) end
    local e,z,fov=kam(math.clamp(t/dauer,0,1))
    cam.CameraType=Enum.CameraType.Scriptable cam.FieldOfView=fov
    cam.CFrame=CFrame.lookAt(e,z)*CFrame.Angles(0,0,math.pi/2)
   end)
   if not a then fehler=b end
  end)
  table.insert(zurueck,function() run:UnbindFromRenderStep("TT") end)
  task.wait(1.5) if fehler then error(fehler,0) end
  if AUFTRAG.standbild then workspace:SetAttribute("WMTrailer","laeuft Standbild") task.wait(AUFTRAG.halten or 6) if fehler then error(fehler,0) end return end
  local k=Instance.new("ScreenGui") k.Name="WMTrailerKlappe" k.DisplayOrder=100000 k.ScreenInsets=Enum.ScreenInsets.None
  local f=Instance.new("Frame") f.Size=UDim2.fromScale(1,1) f.BorderSizePixel=0 f.BackgroundColor3=Color3.new(1,0,1) f.Parent=k k.Parent=pg
  task.wait(.3) k:Destroy() start=os.clock()
  repeat task.wait() until fertig or fehler
  if fehler then error(fehler,0) end
 end,function(e) return tostring(e) end)
 ende(if ok then "fertig "..AUFTRAG.shot else "FEHLER "..AUFTRAG.shot..": "..tostring(why))
end)
return "Szene "..AUFTRAG.shot.." laeuft"

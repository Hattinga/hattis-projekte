-- Entry point of the server: join, save, leave. The pad below is only the example round, replace it with the game.
local players=game:GetService("Players")
local run=game:GetService("RunService")
local http=game:GetService("HttpService")
local storage=game:GetService("ReplicatedStorage")
local analytics=game:GetService("AnalyticsService")
local Shared=storage:WaitForChild("Shared")
local Config=require(Shared.Config)
local Text=require(Shared.Text)
local Save=require(script.Parent.Save)
local Profile=require(script.Parent.Profile)
local Receipts=require(script.Parent.Receipts)

local sessions,joining,open={},{},{}
local studio=run:IsStudio()
-- Saves need a place that is stored at Roblox. Without one Studio keeps them in memory, a live server never does.
local memory=if studio and game.PlaceId==0 then Save.memory() else nil
if memory then warn("Place was never saved to Roblox: saves are only kept in memory") end
local scope=if studio then workspace:GetAttribute("TestScope") or "Studio" else Config.saveScope

local function show(p)
 local s=sessions[p]
 if not s then return end
 p:SetAttribute("Money",s.data.money)
 p:SetAttribute("Music",s.data.settings.music)
end
-- Steps of the first minutes, visible in the Roblox dashboard under Funnel.
local function step(p,number,name)
 if studio then return end
 pcall(analytics.LogOnboardingFunnelStepEvent,analytics,p,number,name)
end
local function refuse(p,code)
 warn("kicked",p.UserId,code)
 p:Kick(Text.get(p:GetAttribute("Language") or Text.detect(p.LocaleId),if code=="BUSY" then "saveBusy" else "saveFailed"))
end
local function join(p)
 if sessions[p] or joining[p] then return end
 joining[p]=true
 p:SetAttribute("Language",Text.detect(p.LocaleId))
 local function alive() return p.Parent==players end
 local key="Player_"..p.UserId
 local backend=memory
 -- Try an old save without touching a real one: workspace attribute TestSave = '{"version":1,"data":{...}}'. Studio only.
 local old=studio and workspace:GetAttribute("TestSave")
 if old then
  local row=http:JSONDecode(old)
  backend=Save.memory()
  backend.store[key]={format=1,version=row.version,by="old",seq=1,open=false,expires=0,data=row.data}
 end
 local s,code=Save.open({key=key,schema=Profile,token=game.JobId.."/"..http:GenerateGUID(false),
  backend=backend or Save.dataStore(Config.saveName,scope,p.UserId),now=os.time,wait=task.wait,alive=alive,warn=warn,
  progress=function(why) p:SetAttribute("Loading",why) end,
  lost=function(why) if alive() then refuse(p,why) end end})
 joining[p]=nil
 if not s then if alive() then refuse(p,code) end return end
 open[s]=true
 task.spawn(function()
  while not s.done do s.step() task.wait(.5) end
  open[s]=nil
 end)
 if not alive() then s.close() return end
 local language=s.data.settings.language
 if not language then
  local ok,country=pcall(function() return game:GetService("LocalizationService"):GetCountryRegionForPlayerAsync(p) end)
  language=Text.region(if ok then country else nil,p.LocaleId)
 end
 if not alive() then s.close() return end
 -- Money for trying late purchases. Studio only, cleared by "node tools/studio.mjs clean".
 local gift=studio and workspace:GetAttribute("TestMoney")
 if gift then s.data.money=gift s.touch() end
 sessions[p]=s
 p:SetAttribute("Language",language)
 p:SetAttribute("Loading",nil)
 show(p)
 p:SetAttribute("Ready",true)
 step(p,1,"Joined")
end
players.PlayerAdded:Connect(join)
players.PlayerRemoving:Connect(function(p)
 local s=sessions[p]
 sessions[p]=nil
 if s then s.close() end
end)
game:BindToClose(function()
 for s in open do s.close() end
 local limit=os.clock()+25
 while (next(open) or next(joining)) and os.clock()<limit do task.wait(.1) end
end)

-- Everything a client sends is checked here. Never trust an amount or a price from a client.
local setting=Instance.new("RemoteEvent")
setting.Name="Setting"
setting.OnServerEvent:Connect(function(p,name,value)
 local s=sessions[p]
 if not s then return end
 if name=="language" and type(value)=="string" and Text.names[value] then
  s.data.settings.language=value
  p:SetAttribute("Language",value)
 elseif name=="music" and type(value)=="boolean" then
  s.data.settings.music=value
 else return end
 s.touch()
 show(p)
end)
setting.Parent=storage
Receipts.open(sessions,{
 -- MoneySmall=function(data) data.money+=500 end,
},show)

-- Example round: walk onto the pad, get a coin. Standing still pays nothing, leave and come back.
if not workspace:FindFirstChildWhichIsA("SpawnLocation",true) then
 local spawn=Instance.new("SpawnLocation")
 spawn.Anchored=true spawn.Size=Vector3.new(8,.2,8) spawn.Position=Vector3.new(0,.1,8) spawn.Color=Color3.new(1,1,1) spawn.TopSurface=Enum.SurfaceType.Smooth
 spawn.Parent=workspace
 local floor=Instance.new("Part")
 floor.Name="Floor" floor.Anchored=true floor.Size=Vector3.new(120,1,120) floor.Position=Vector3.new(0,-.5,0)
 floor.Color=Color3.fromHex("6FBF73") floor.Material=Enum.Material.SmoothPlastic floor.TopSurface=Enum.SurfaceType.Smooth
 floor.Parent=workspace
end
local pad=Instance.new("Part")
pad.Name="CoinPad" pad.Shape=Enum.PartType.Cylinder pad.Anchored=true pad.CanCollide=false
pad.Size=Vector3.new(.4,8,8) pad.CFrame=CFrame.new(0,.2,-16)*CFrame.Angles(0,0,math.pi/2)
pad.Color=Color3.fromHex("FFC043") pad.Material=Enum.Material.Neon
pad.Parent=workspace
local inside={}
players.PlayerRemoving:Connect(function(p) inside[p]=nil end)
task.spawn(function()
 while true do
  task.wait(.2)
  for p,s in sessions do
   local root=p.Character and p.Character:FindFirstChild("HumanoidRootPart")
   local flat=root and (root.Position-pad.Position)*Vector3.new(1,0,1)
   local on=flat~=nil and flat.Magnitude<4.5
   local entered=on and not inside[p]
   inside[p]=on
   if entered then
    if s.data.money==0 then step(p,2,"FirstCoin") end
    s.data.money+=1
    s.touch()
    show(p)
   end
  end
 end
end)
for _,p in players:GetPlayers() do task.spawn(join,p) end
workspace:SetAttribute("ServerReady",true)

-- Edit mode. Read only. Every hint of WM02Guide has a task and a reason, and both exist in all languages.
assert(game.PlaceId==79033653140107 and not game:GetService("RunService"):IsRunning())
local Task=require(game.StarterPlayer.StarterPlayerScripts.WM02Hud.Task)
local L=require(game.ReplicatedFirst.WMText)
local n=0
local function check(s,what,why)
 local a,b=Task.of(s)
 assert(a and b,tostring(s.hint).." has no words")
 assert((not what or a==what) and (not why or b==why),tostring(s.hint)..": "..a.." "..b)
 for _,id in L.codes do for _,key in {a,b} do assert(L.text(id,key)~=key,id.." "..key) end end
 n+=1
end
check({goal="getKit",hint="hintPad"},"hintPad","whyKit")
check({goal="getKit"},"hintPad","whyKit")
check({goal="buildNext",hint="hintPad"},"hintPad","whyBuild")
for _,way in {"Key","Touch","Pad"} do check({goal="stow",hint="hintLoad",input=way},"taskLoad"..way,"whyLoad") end
for _,hint in {"hintRide","hintRideCar"} do
 check({goal="toDealer",hint=hint,dest="Dealer"},hint,"whyDealer")
 check({goal="toMarket",hint=hint,dest="Market"},hint,"whyBuy")
 check({goal="buySupply",hint=hint,dest="Market"},hint,"whySupply")
 check({goal="process",hint=hint,dest="West",near=true},hint,"whyNear")
 check({goal="buildNext",hint=hint,dest="West"},hint,"whyAfford")
end
check({goal="toDealer",hint="hintDrive",dest="Dealer"},"taskDealer","whyDealer")
check({goal="toMarket",hint="hintDrive",dest="Market"},"taskMarket","whyBuy")
check({goal="process",hint="hintDrive",dest="West"},"taskHome","whyHome")
check({goal="toDealer",hint="hintPark",dest="Dealer"},"hintPark","whyParkSell")
check({goal="toMarket",hint="hintPark",dest="Market"},"hintPark","whyParkBuy")
for _,hint in {"hintOff","hintSaw","hintSand","hintAssemble","hintPaint","hintPack","hintWait","hintBoards","hintTake","hintFill","hintSupply","hintBuy","hintSell","hintLoadCar"} do check({goal="process",hint=hint,dest="West"},hint) end
-- Something new never breaks the card, it falls back to the goal.
assert(Task.of({hint="nope",goal="process"})==nil and Task.of({})==nil)
return "PASS · "..n.." cases, "..#L.codes.." languages"

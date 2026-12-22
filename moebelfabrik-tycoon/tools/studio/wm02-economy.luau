-- WM-02: isolated Studio session. One Factory.State profile per owner.
local State=require(game.ServerScriptService.Factory.State)
local M={}
M.prices=table.freeze({
 Base=15,Left=10,Right=10,Back=12,Front=18,Roof=25,Fence=12,Yard=15,
 LeftGlass=6,RightGlass=6,FrontGlass=6,BackGlass=6,Trim=8,Safety=5,
 Lights=10,Skylights=12,Fans=9,Gate=15,Posts=10,Plants=8,Lines=5
})
local needs={
 Base={},Fence={},Yard={},Left={"Base"},Right={"Base"},Front={"Base"},Back={"Base"},
 Roof={"Left","Right","Front","Back"},LeftGlass={"Left"},RightGlass={"Right"},
 FrontGlass={"Front"},BackGlass={"Back"},Trim={"Front"},Safety={"Front"},
 Gate={"Roof"},Lights={"Roof"},Skylights={"Roof"},Fans={"Roof"},
 Posts={"Yard"},Plants={"Yard"},Lines={"Yard"}
}
M.total=0
for id in M.prices do assert(needs[id]) M.total+=1 end
local places={Rack="VehicleSlot",Rack2="VehicleSlot",Hand="Carrier",Hand2="Carrier",Bench="StationProcess",Output="StationOutput"}
function M.new(owner)
 local p=State.newProfile(owner)
 p.money=100
 for id,kind in places do
  p.locations[id]=State.newLocation(id,kind,1,{"Holzpaket","Bausatz"})
 end
 assert(State.validate(p))
 return {profile=p,started=false,built={},count=0,
  progress={version=1,selectedRecipeId="Hocker01",selectedRecipeVersion=1}}
end
-- Saved form for Factory.Profiles. progress.yard exists once the starter kit is collected.
function M.pack(s)
 local progress=table.clone(s.progress)
 progress.yard=if s.started then {built=table.clone(s.built)} else nil
 return {profileVersion=1,state=s.profile,progress=progress}
end
-- Returns nil for unknown parts or parts without their foundation. The caller must not save then.
function M.unpack(data,now)
 local p=data.state
 for id in places do if not p.locations[id] then return nil end end
 local yard=data.progress.yard
 local s={profile=p,started=yard~=nil,built=if yard then yard.built else {},count=0,progress=data.progress}
 for id in s.built do
  if not M.prices[id] then return nil end
  for _,part in needs[id] do if not s.built[part] then return nil end end
  s.count+=1
 end
 if not s.started and next(p.batches) then return nil end
 -- An interrupted cut starts again. The wood is still on the bench.
 for _,b in p.batches do if b.locationId=="Bench" then s.due=now+State.SAW.durationSeconds end end
 return s
end
-- Each physical package has one stable id and exactly one State location.
local slots={Hand={"Hand","Hand2"},Rack={"Rack","Rack2"}}
local function at(p,slot)
 for _,b in p.batches do if b.locationId==slot then return b end end
end
function M.units(b)
 return if b.id:sub(1,6)=="Normal" then 1 else 2
end
function M.used(p,place)
 local used=0
 for _,slot in slots[place] do
  local b=at(p,slot)
  if b then used+=M.units(b) end
 end
 return used
end
local function free(p,place,units)
 if M.used(p,place)+units>2 then return nil end
 for _,slot in slots[place] do if not at(p,slot) then return slot end end
end
function M.find(p,place,stage)
 for _,slot in slots[place] do
  local b=at(p,slot)
  if b and (not stage or b.stage==stage) then return b end
 end
end
function M.load(s)
 local p=s.profile
 if at(p,"Bench") then return "Busy" end
 if at(p,"Output") then return "Ready" end
 if M.find(p,"Hand","Holzpaket") or M.find(p,"Rack","Holzpaket") then return "Wood" end
 return if next(p.batches) then "Cut" else "Empty"
end
function M.available(s,id)
 if s.built[id] then return false end
 if not s.started then return id=="Starter" end
 if not needs[id] then return false end
 for _,part in needs[id] do if not s.built[part] then return false end end
 return true
end
local orders={
 Market={"Rack",2},NormalRack={"Rack",1},LargeHand={"Hand",2},NormalHand={"Hand",1}
}
function M.act(s,owner,id,now)
 if owner~=s.profile.ownerUserId then return false,"Owner" end
 local p=table.clone(s.profile)
 p.batches={}
 for key,b in s.profile.batches do p.batches[key]=table.clone(b) end
 local load=M.load(s)
 local payout
 if id=="Starter" then
  if s.started then return false,"Owned" end
 elseif not s.started then return false,"Start"
 elseif M.prices[id] then
  if not M.available(s,id) then return false,"Locked" end
  if p.money<M.prices[id] then return false,"Cash" end
  if not next(p.batches) and p.money-M.prices[id]<60 then return false,"Reserve" end
  p.money-=M.prices[id]
 elseif orders[id] then
  local place,units=table.unpack(orders[id])
  local slot=free(p,place,units)
  if not slot then return false,"Full" end
  if p.money<30*units then return false,"Cash" end
  local uid=(if units==1 then "Normal" else "Large")..tostring(p.revision+1)
  p.batches[uid]=State.newBatch(uid,owner,"Holzpaket",slot)
  p.money-=30*units
 elseif id=="Stow" or id=="Take" then
  local source=if id=="Stow" then "Hand" else "Rack"
  local target=if source=="Hand" then "Rack" else "Hand"
  local b=M.find(p,source)
  if not b then return false,"Empty" end
  local slot=free(p,target,M.units(b))
  if not slot then return false,"Full" end
  b.locationId=slot
 elseif id=="Saw" then
  if load~="Wood" then return false,"NeedWood" end
  local b=M.find(p,"Hand","Holzpaket") or M.find(p,"Rack","Holzpaket")
  b.locationId="Bench"
 elseif id=="Finish" then
  if load~="Busy" or now<s.due then return false,"Wait" end
  local b=at(p,"Bench")
  b.stage="Bausatz" b.locationId="Output"
 elseif id=="Collect" then
  if load~="Ready" then return false,"Wait" end
  local b=at(p,"Output")
  local slot=free(p,"Hand",M.units(b)) or free(p,"Rack",M.units(b))
  if not slot then return false,"Full" end
  b.locationId=slot
 elseif id=="Dealer" then
  local b=M.find(p,"Rack","Bausatz")
  if not b then return false,"NeedCut" end
  p.batches[b.id]=nil
  payout=if M.units(b)==1 then 42 else 85
  p.money+=payout
 else return false,"Invalid" end
 p.revision+=1
 local ok,reason=State.validate(p)
 assert(ok,reason)
 s.profile=p
 if id=="Saw" then s.due=now+State.SAW.durationSeconds end
 if id=="Starter" then s.started=true end
 if M.prices[id] then s.built[id]=true s.count+=1 end
 return true,id,payout
end
return table.freeze(M)

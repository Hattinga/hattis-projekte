-- WM-02: isolated Studio session. One Factory.State profile per owner.
local State=require(game.ServerScriptService.Factory.State)
local M={}
M.prices=table.freeze({
 Base=15,Left=10,Right=10,Back=12,Front=18,Roof=25,Fence=12,Yard=15,
 LeftGlass=6,RightGlass=6,FrontGlass=6,BackGlass=6,Trim=8,Safety=5,
 Lights=10,Skylights=12,Fans=9,Gate=15,Posts=10,Plants=8,Lines=5,Shelf=12
})
local needs={
 Base={},Fence={},Yard={},Left={"Base"},Right={"Base"},Front={"Base"},Back={"Base"},
 Roof={"Left","Right","Front","Back"},LeftGlass={"Left"},RightGlass={"Right"},
 FrontGlass={"Front"},BackGlass={"Back"},Trim={"Front"},Safety={"Front"},
 Gate={"Roof"},Lights={"Roof"},Skylights={"Roof"},Fans={"Roof"},
 Posts={"Yard"},Plants={"Yard"},Lines={"Yard"},Shelf={"Base"}
}
M.total=0
for id in M.prices do assert(needs[id]) M.total+=1 end
local places={Rack="VehicleSlot",Rack2="VehicleSlot",Hand="Carrier",Hand2="Carrier",Bench="StationProcess",Output="StationOutput"}
-- A compartment holds two units: one large package or two normal ones, each in its own slot.
local slots={Hand={{"Hand","Hand2"}},Rack={{"Rack","Rack2"}},Shelf={}}
for i=1,8 do
 local pair={"Shelf"..i.."_1","Shelf"..i.."_2"}
 slots.Shelf[i]=pair
 for _,id in pair do places[id]="RawStore" end
end
M.shelfUnits=#slots.Shelf*2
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
 for id,kind in places do
  if p.locations[id] then continue end
  -- Saves from before the shelf only lack its empty slots.
  if id:sub(1,5)~="Shelf" then return nil end
  p.locations[id]=State.newLocation(id,kind,1,{"Holzpaket","Bausatz"})
 end
 local yard=data.progress.yard
 local s={profile=p,started=yard~=nil,built=if yard then yard.built else {},count=0,progress=data.progress}
 for id in s.built do
  if not M.prices[id] then return nil end
  for _,part in needs[id] do if not s.built[part] then return nil end end
  s.count+=1
 end
 if not s.started and next(p.batches) then return nil end
 -- An interrupted cut starts again. The wood is still on the bench.
 for _,b in p.batches do
  if b.locationId=="Bench" then s.due=now+State.SAW.durationSeconds end
  if b.locationId:sub(1,5)=="Shelf" and not s.built.Shelf then return nil end
 end
 return s
end
-- Each physical package has one stable id and exactly one State location.
local function at(p,slot)
 for _,b in p.batches do if b.locationId==slot then return b end end
end
function M.units(b)
 return if b.id:sub(1,6)=="Normal" then 1 else 2
end
-- What the package costs, what the finished steps add and what the dealer pays. Wood shows the
-- value it will have after the cut, because the dealer does not take it uncut yet.
function M.quote(b)
 local small=M.units(b)==1
 local material,work=if small then 30 else 60,if small then 12 else 25
 return {material=material,work=work,value=material+work}
end
local function filled(p,pair)
 local used=0
 for _,slot in pair do
  local b=at(p,slot)
  if b then used+=M.units(b) end
 end
 return used
end
function M.used(p,place)
 local used=0
 for _,pair in slots[place] do used+=filled(p,pair) end
 return used
end
local function free(p,place,units)
 for _,pair in slots[place] do
  if filled(p,pair)+units>2 then continue end
  for _,slot in pair do if not at(p,slot) then return slot end end
 end
end
function M.find(p,place,stage,limit)
 for _,pair in slots[place] do
  for _,slot in pair do
   local b=at(p,slot)
   if b and (not stage or b.stage==stage) and M.units(b)<=(limit or 2) then return b end
  end
 end
end
-- The package the owner is dealing with: on the bench, sawn in the hand, or wood for the next cut.
function M.info(p)
 local b=at(p,"Bench") or at(p,"Output") or M.find(p,"Hand","Bausatz") or M.find(p,"Hand","Holzpaket") or M.find(p,"Rack","Holzpaket")
 if b then return b.stage,M.quote(b) end
end
function M.load(s)
 local p=s.profile
 if at(p,"Bench") then return "Busy" end
 if at(p,"Output") then return "Ready" end
 if M.find(p,"Hand","Holzpaket") or M.find(p,"Rack","Holzpaket") then return "Wood" end
 return if M.find(p,"Hand") or M.find(p,"Rack") then "Cut" else "Empty"
end
local takes={ShelfWood="Holzpaket",ShelfCut="Bausatz"}
-- First and second action at the shelf. Full hands store, a free hand can still take what fits.
function M.shelf(s)
 if not s.built.Shelf then return nil,nil end
 local p=s.profile
 local room=2-M.used(p,"Hand")
 local wood=room>0 and M.find(p,"Shelf","Holzpaket",room) and "ShelfWood" or nil
 local cut=room>0 and M.find(p,"Shelf","Bausatz",room) and "ShelfCut" or nil
 if at(p,"Bench") or at(p,"Output") then wood,cut=cut,wood end
 if room<2 then return "ShelfPut",wood or cut end
 return wood or cut,wood and cut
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
 elseif id=="ShelfPut" or takes[id] then
  if not s.built.Shelf then return false,"Locked" end
  local put=id=="ShelfPut"
  local b=if put then M.find(p,"Hand") else M.find(p,"Shelf",takes[id],2-M.used(p,"Hand")) or M.find(p,"Shelf",takes[id])
  if not b then return false,"Empty" end
  local slot=free(p,if put then "Shelf" else "Hand",M.units(b))
  if not slot then return false,if put then "ShelfFull" else "Full" end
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
  payout=M.quote(b).value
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

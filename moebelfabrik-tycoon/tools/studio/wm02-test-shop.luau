-- Studio Edit, pure profile assertions. The number of an order at the checkout: the rules of WMShop against the real economy.
assert(game:GetService("RunService"):IsStudio() and not game:GetService("RunService"):IsRunning())
-- Fresh copies, Edit keeps old modules cached.
local function fresher(o) local c=o:Clone() c.Name="QA_"..o.Name c.Parent=o.Parent local ok,m=pcall(require,c) c:Destroy() assert(ok,m) return m end
local M=fresher(game.ServerScriptService.WM02Game.Economy)
-- The rules are taken out of the running script, so the test never checks a copy.
local source=game.ServerScriptService.WM02Game.Source
local from,to=source:find("local function shopRules(M)",1,true),source:find("-- Shop rules: end",1,true)
assert(from and to,"rules not found")
local cut=Instance.new("ModuleScript")
cut.Source=source:sub(from,to-1).."\nreturn shopRules"
local R=require(cut)(M)
cut:Destroy()
local checks=0
local function fresh(money,vehicle,...)
 local s=M.new(123)
 assert(M.act(s,123,"Starter",0))
 s.profile.batches={}
 assert(M.act(s,123,"SkipGuide",0))
 s.vehicle=vehicle or "Quad"
 for _,id in {...} do s.built[id]=true end
 s.profile.money=money
 return s
end
local function act(s,id) local ok,why=M.act(s,123,id,0) return ok,why end
-- What the server announces has to be exactly what M.act sells, with and without enough money.
local reasons={noRoom="Full",stocked="Stocked",needTruck="NeedTruck",needTruckBig="NeedTruckBig"}
local function same(s,id)
 local most,why,keep=R.most(s,id,true)
 local price=M.orders[id].price
 local money=s.profile.money
 local want=math.min(most,math.max(0,(money-keep)//price))
 local n=0
 local stop
 while true do
  local ok,reason=act(s,id)
  if not ok then stop=reason break end
  n+=1
  assert(n<100)
 end
 assert(n==want,("%s: %d bought, %d announced"):format(id,n,want))
 assert(s.profile.money==money-n*price,id..": money")
 if want==most then assert(stop==reasons[why] or stop=="Cash" or stop=="Reserve",id..": "..stop.." "..why)
 else assert(stop=="Cash" or stop=="Reserve",id..": "..stop) end
 checks+=1
 return n
end
local all={"Sand","Assemble","Paint","Pack","Truck","TruckBig","TableSaw","TableSand","TableAssemble","TablePaint","TablePack"}
for _,vehicle in M.vehicles do
 for id in M.orders do
  for _,money in {0,29,30,59,60,69,70,96,500,1700,100000} do
   same(fresh(money,vehicle,table.unpack(all)),id)
   -- With something to sell the reserve does not count.
   local s=fresh(100000,vehicle,table.unpack(all))
   if vehicle~="Quad" then assert(act(s,"NormalRack")) else assert(act(s,"NormalHand")) end
   s.profile.money=money
   same(s,id)
  end
 end
end
-- A load with gaps: two small packages in different pairs leave no room for a large one there.
do
 local s=fresh(100000,"Pickup",table.unpack(all))
 for _=1,6 do assert(act(s,"NormalRack")) end
 local by={}
 for key,b in s.profile.batches do by[b.locationId]=key end
 for _,slot in {"Pickup1_1","Pickup2_2","Pickup3_1"} do s.profile.batches[by[slot]]=nil end
 assert(M.used(s,"Rack")==3 and R.room(s,"Rack",2)==0 and R.room(s,"Rack",1)==3)
 assert(same(s,"Market")==0 and same(s,"NormalRack")==3)
end
-- Nearly full stock.
do
 local s=fresh(100000,"TruckBig",table.unpack(all))
 s.stock.Assemble=M.fills.Assemble.limit-25
 local open=M.open(s,"Screws")-M.supplied(s,"Screws")
 assert(same(s,"ScrewsNormalRack")==math.min(open//10,72))
end
-- Known numbers.
local s=fresh(100000,"TruckBig",table.unpack(all))
assert(same(s,"Market")==36) s=fresh(130,"TruckBig") assert(same(s,"Market")==2 and s.profile.money==10)
s=fresh(200,"Quad",table.unpack(all)) assert(same(s,"NormalHand")==2 and same(s,"LargeHand")==0)
s=fresh(100000,"Truck",table.unpack(all))
assert(R.most(s,"Market",false)==0 and select(2,R.most(s,"Market",false))=="park")
assert(R.most(s,"WoodPallet",true)==1 and R.most(s,"WoodPallets",true)==0 and R.most(s,"WoodPallet",false)==0)
assert(R.most(fresh(500),"ScrewsNormalHand",true)==0)
-- Only whole numbers in range get through, none at all means one.
assert(R.count(s,"Market",nil)==1 and R.count(s,"Market",1)==1 and R.count(s,"Market",12)==12 and R.count(s,"NormalRack",24)==24)
for _,bad in {0,-1,1.5,13,1e9,math.huge,-math.huge,0/0,"2",true,{}} do assert(R.count(s,"Market",bad)==nil,tostring(bad)) end
assert(R.count(s,"WoodPallet",1)==1 and R.count(s,"WoodPallet",2)==nil and R.count(s,"NormalHand",3)==nil)
return "PASS · "..checks.." orders, gaps, stock, reserve and bad numbers"

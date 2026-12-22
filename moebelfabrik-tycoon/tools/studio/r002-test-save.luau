-- Studio Edit. Old and new profiles through Profiles, unpack and the real save loop.
-- Storage is a table in memory. No instance enters the place, no datastore is opened.
assert(game:GetService("RunService"):IsStudio() and not game:GetService("RunService"):IsRunning())
local M=require(game.ServerScriptService.WM02Game.Economy)
local State=require(game.ServerScriptService.Factory.State)
local Profiles=require(game.ServerScriptService.Factory.Profiles)
local http=game:GetService("HttpService")
local out={}
local function check(name,ok) assert(ok,name) table.insert(out,"ok "..name) end
local function copy(v) return http:JSONDecode(http:JSONEncode(v)) end
-- Saved form as wm02-economy writes it, built by hand and not with the new module.
local function old(built,batches,money,shelf)
 local p=State.newProfile(7)
 p.revision=40 p.money=money
 local function add(id,kind) p.locations[id]=State.newLocation(id,kind,1,{"Holzpaket","Bausatz"}) end
 add("Hand","Carrier") add("Hand2","Carrier") add("Rack","VehicleSlot") add("Rack2","VehicleSlot")
 add("Bench","StationProcess") add("Output","StationOutput")
 if shelf then for i=1,8 do add("Shelf"..i.."_1","RawStore") add("Shelf"..i.."_2","RawStore") end end
 for id,row in batches do p.batches[id]=State.newBatch(id,7,row[1],row[2]) end
 local yard=built and {built={}}
 for _,id in built or {} do yard.built[id]=true end
 return {profileVersion=1,state=p,progress={version=1,selectedRecipeId="Hocker01",selectedRecipeVersion=1,language="de",yard=yard}}
end
local function open(e)
 local r=Profiles.load(7,function() return copy(e) end)
 return r.ok and M.unpack(r.data,100) or nil
end
local function kept(e,s)
 local p,q=e.state,s.profile
 if p.money~=q.money or p.revision~=q.revision or s.progress.language~="de" then return false end
 local a,b=0,0
 for id,x in p.batches do a+=1 local y=q.batches[id] if not y or y.stage~=x.stage or y.locationId~=x.locationId then return false end end
 for _ in q.batches do b+=1 end
 local built=0
 for id in e.progress.yard and e.progress.yard.built or {} do built+=1 if not s.built[id] then return false end end
 return a==b and s.count==built and next(s.stock)==nil and State.validate(q)
end
local yard={"Base","Left","Right","Back","Front","Roof","Shelf","Yard"}
local cases={
 ["old untouched"]=old(nil,{},100,false),
 ["old goods without shelf places"]=old({"Base"},{Normal3={"Holzpaket","Hand"},Normal4={"Bausatz","Rack"},Large9={"Bausatz","Output"}},3,false),
 ["old sawing with full shelf"]=old(yard,{Large5={"Holzpaket","Bench"},Large6={"Bausatz","Shelf1_1"},Normal7={"Holzpaket","Shelf8_2"}},0,true),
 ["old empty yard"]=old({"Fence"},{},73,true)
}
for name,e in cases do
 local before=http:JSONEncode(e)
 local s=open(e)
 check(name,s and kept(e,s) and http:JSONEncode(e)==before)
 check(name.." twice",kept(e,assert(open(M.pack(s)))))
end
local s=open(cases["old sawing with full shelf"])
check("old saw resumes",M.load(s)=="Busy" and s.due.Saw==106 and not M.act(s,7,"Finish",105) and M.act(s,7,"Finish",106))
-- An old profile plays through every new station, saved and loaded after every action.
s=open(cases["old goods without shelf places"])
s.profile.money=500
local function act(id,now)
 local ok,why=M.act(s,7,id,now or 100) assert(ok,id..": "..tostring(why))
 s=assert(open(M.pack(s)),"reload after "..id)
end
act("Dealer")
for i=2,5 do act(M.order[i]) end
act("Collect")
for i=2,5 do
 local supply=M.stations[M.order[i]].supply
 if supply then act(supply.."NormalHand") act(M.order[i].."Fill") end
 act(M.order[i].."Work") assert(M.running(s)==M.order[i] and s.due[M.order[i]]==100+M.stations[M.order[i]].seconds)
 act("Finish",s.due[M.order[i]]) act(M.order[i].."Collect")
end
check("old goods packed",M.stage(M.find(s,"Rack"))=="Karton" and s.profile.batches.LargeSanded9~=nil
 and s.stock.Assemble==6 and s.stock.Paint==4 and s.stock.Pack==1 and s.profile.batches.Normal3~=nil)
-- Anything unknown is refused and the stored text stays as it was.
local good=M.pack(s)
local function refused(name,change)
 local e=copy(good) change(e,e.state,e.progress.yard.built)
 local before=http:JSONEncode(e)
 check("refused "..name,open(e)==nil and http:JSONEncode(e)==before)
end
local function rename(p,from,to) local b=p.batches[from] p.batches[from]=nil b.id=to p.batches[to]=b end
check("good copy",open(copy(good))~=nil)
refused("part",function(_,_,b) b.Nope=true end)
refused("station without the one before",function(_,_,b) b.Sand=nil end)
refused("stock without station",function(_,_,b) b.Pack=nil end)
refused("stock over limit",function(_,_,b) b["Stock.Pack.1"]=nil b["Stock.Pack.41"]=true end)
refused("two stocks",function(_,_,b) b["Stock.Pack.2"]=true end)
refused("odd stock number",function(_,_,b) b["Stock.Pack.1"]=nil b["Stock.Pack.01"]=true end)
refused("stock of the saw",function(_,_,b) b["Stock.Saw.3"]=true end)
refused("place",function(_,p) p.locations.Attic=State.newLocation("Attic","RawStore",1,{"Holzpaket"}) end)
refused("missing hand",function(_,p) p.locations.Rack2=nil end)
refused("stages of a place",function(_,p) p.locations.Rack.acceptedStages={"Karton"} end)
refused("package id",function(_,p) rename(p,"Normal3","Huge3") end)
refused("supply id",function(_,p) rename(p,"Normal3","NormalGlue3") end)
refused("unsanded carton",function(_,p) rename(p,"LargeSanded9","Large9") end)
refused("recipe",function(_,p) p.batches.Normal3.recipeId="Beistelltisch01" end)
refused("supply on the saw",function(_,p) rename(p,"Normal3","NormalScrews3") p.batches.NormalScrews3.locationId="Bench" end)
refused("goods in a station not owned",function(_,p,b)
 for _,id in {"Paint","Pack","Stock.Paint.4","Stock.Pack.1"} do b[id]=nil end
 p.batches.LargeSanded9.stage="Rohhocker" p.batches.LargeSanded9.locationId="PaintWork"
end)
refused("profile version",function(e) e.profileVersion=2 end)
-- The real save loop from the place with a table as storage and short times.
local source=game.ServerScriptService.WM02Game.Save.Source
local function swap(a,b)
 local i,j=source:find(a,1,true) assert(i,a)
 source=source:sub(1,i-1)..b..source:sub(j+1)
end
swap("local S={}",[[local F={db={},writes=0}
local function copy(v) return if v==nil then nil else Http:JSONDecode(Http:JSONEncode(v)) end
function F.read(k) task.wait() if F.fault=="read" then error("read") end return copy(F.db[k]) end
function F.update(k,fn)
 task.wait() F.writes+=1
 local f=F.fault
 if f=="drop" then F.fault=nil error("before commit") end
 local v=fn(copy(F.db[k]))
 if v~=nil then F.db[k]=copy(v) end
 if f=="late" then F.fault=nil error("after commit") end
 return copy(v)
end
local S={fake=F}]])
swap("local TTL=90","local TTL=3")
swap("local GAP=7","local GAP=0")
swap("local function connect()","local function connect()\n if true then return S.fake end")
local module=Instance.new("ModuleScript") module.Source=source
local S=require(module)
local F=S.fake
local lost
local function start(seed)
 lost=nil
 local h,code=S.open(7,function() return copy(seed) end,function() return true end)
 if not h then return nil,code end
 s=assert(M.unpack(h.data,0))
 h.read=function() return M.pack(s) end
 h.lost=function(c) lost=c end
 h.start()
 return h
end
local function step(id,now) local ok,why=M.act(s,7,id,now or 0) assert(ok,id..": "..tostring(why)) end
local function settle(h) local t=os.clock() while h.saved<s.profile.revision and not h.done do assert(os.clock()-t<15,"settle") task.wait(.05) end end
local e=cases["old goods without shelf places"] e.state.money=400
local h=start(e)
check("old profile in the save loop",h and s.profile.money==400 and F.db.Player_7.data.state.revision==40)
step("Dealer") step("Sand") step("Assemble") step("ScrewsNormalRack") step("AssembleFill") step("Collect") step("SandWork")
h.close()
h=start()
check("reopen while sanding",not lost and M.running(s)=="Sand" and s.due.Sand==6 and s.stock.Assemble==10 and s.profile.money==357)
step("Finish",6) step("SandCollect")
F.fault="late" step("AssembleWork") settle(h)
check("late commit books supplies once",not lost and s.stock.Assemble==6)
F.fault="drop" step("Finish",99) settle(h)
check("dropped write repeated",not lost and F.db.Player_7.data.state.revision==s.profile.revision)
h.close()
h=start()
check("stock and goods restored",s.stock.Assemble==6 and M.station(s,"Assemble").state=="Ready" and M.stage(s.profile.batches.LargeSanded9)=="Rohhocker")
h.close()
local writes,text=F.writes,http:JSONEncode(F.db.Player_7)
F.fault="read"
local none,code=start()
F.fault=nil
check("read failure writes nothing",none==nil and code=="LOAD_FAILED" and F.writes==writes and http:JSONEncode(F.db.Player_7)==text)
module:Destroy()
return table.concat(out,"\n").."\nPASS "..#out

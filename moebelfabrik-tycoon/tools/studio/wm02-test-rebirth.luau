-- Studio Edit. T07 without the world: conditions, exactly one restart, gems, perks, saving with faults.
-- Storage is a table in memory. No datastore is opened.
assert(game:GetService("RunService"):IsStudio() and not game:GetService("RunService"):IsRunning())
local root=Instance.new("Folder") root.Name="RebirthTest" root.Parent=game.ServerStorage
local fac=game.ServerScriptService.Factory:Clone() fac.Parent=root
local eco=game.ServerScriptService.WM02Game.Economy:Clone()
local sav=game.ServerScriptService.WM02Game.Save:Clone()
local function swap(src,a,b)
 local i,j=src:find(a,1,true) assert(i,a)
 return src:sub(1,i-1)..b..src:sub(j+1)
end
local src=swap(sav.Source:gsub("\r",""),"game.ServerScriptService.Factory.Persistence","script.Parent.Factory.Persistence")
src=swap(src,"local TTL=90","local TTL=3")
src=swap(src,"local GAP=7","local GAP=0")
sav.Source=swap(src,"local function connect()","local function connect()\n if true then return require(script.Parent.Fake) end")
eco.Source=swap(eco.Source,"game.ServerScriptService.Factory.State","script.Parent.Factory.State")
eco.Parent=root sav.Parent=root
local fk=Instance.new("ModuleScript") fk.Name="Fake"
fk.Source=[[local H=game:GetService("HttpService")
local F={db={}}
local function copy(v) return if v==nil then nil else H:JSONDecode(H:JSONEncode(v)) end
function F.read(k) task.wait() return copy(F.db[k]) end
function F.update(k,fn)
 task.wait()
 local f=F.fault
 if f=="drop" then F.fault=nil error("before commit") end
 local v=fn(copy(F.db[k]))
 if v~=nil then F.db[k]=copy(v) end
 if f=="late" then F.fault=nil error("after commit") end
 return copy(v)
end
return F]]
fk.Parent=root
local out={}
local function run()
 local M,S,F=require(eco),require(sav),require(fk)
 local P=require(fac.Profiles)
 local http=game:GetService("HttpService")
 local function check(name,ok) assert(ok,name) table.insert(out,"ok "..name) end
 local function reload(s)
  local text=http:JSONEncode(M.pack(s))
  local r=P.load(7,function() return http:JSONDecode(text) end)
  assert(r.ok,r.code)
  return assert(M.unpack(r.data,0))
 end
 local function act(s,id,now) local ok,why,paid=M.act(s,7,id,now or 0) assert(ok,id.." "..tostring(why)) return paid end
 -- A finished run: every purchase, both cartons sold through the real chain.
 local function finished()
  local s=M.new(7) act(s,"Starter") s.profile.batches={} act(s,"SkipGuide")
  s.profile.money=60000
  local left=true
  while left do
   left=false
   for id in M.prices do if id:sub(1,4)~="Hire" and M.available(s,id) then act(s,id) left=true end end
  end
  for _,list in {M.order,M.chairs} do
   act(s,"NormalHand")
   for _,id in list do
    local supply=M.stations[id].supply
    if supply then act(s,supply.."NormalRack") act(s,id.."Fill") end
    act(s,if id=="Saw" then "Saw" else id.."Work") act(s,"Finish",99) act(s,if id=="Saw" then "Collect" else id.."Collect")
   end
   act(s,"Stow") act(s,"Dealer")
  end
  for id in M.prices do if id:sub(1,4)=="Hire" and M.available(s,id) then act(s,id) end end
  return reload(s)
 end
 local s=finished()
 check("all conditions",M.restart(s).ready and s.count==M.total)
 -- Key order in JSON is not fixed, so compare the contents.
 local function same(a,b)
  if type(a)~="table" or type(b)~="table" then return a==b end
  for k,v in a do if not same(v,b[k]) then return false end end
  for k in b do if a[k]==nil then return false end end
  return true
 end
 local function snapshot(c) return http:JSONDecode(http:JSONEncode(M.pack(c))) end
 -- Each condition alone blocks the restart and nothing changes.
 local function blocked(name,change)
  local c=finished() change(c)
  local before=snapshot(c)
  local ok,why=M.rebirth(c,7,0)
  check("blocked without "..name,not ok and why=="Missing" and same(snapshot(c),before))
 end
 blocked("money",function(c) c.profile.money=2499 end)
 blocked("one purchase",function(c) c.built.Van=nil c.count-=1 end)
 blocked("the stool",function(c) c.progress.rebirth.goals={StuhlKarton=true} end)
 blocked("the chair",function(c) c.progress.rebirth.goals={Karton=true} end)
 -- Way to the new start: grows with every purchase, never says 100 too early, money only counts at the end.
 check("way complete",M.progress(finished())==100 and M.progress(M.new(7))==0)
 local poor=finished() poor.profile.money=1250 check("way money",M.progress(poor)==95)
 poor.profile.money=2499 check("way almost",M.progress(poor)==99)
 poor=finished() poor.built.Van=nil poor.count-=1 local rich=M.progress(poor) poor.profile.money=0 check("way ignores money while building",rich<90 and rich==M.progress(poor))
 local last=0 poor=finished() for n=0,poor.count do local c=finished() c.count=n local now=M.progress(c) check("way grows",now>=last) last=now end
 -- Switches of the settings.
 check("switch unknown",not M.setOff(s,"nope",true) and not M.setOff(s,"music",1) and not M.setOff(s,nil,true) and not M.setOff(s,"music",false) and s.progress.off==nil)
 check("switch off",M.setOff(s,"arrows",true) and not M.setOff(s,"arrows",true) and reload(s).progress.off.arrows==true)
 check("switch on",M.setOff(s,"arrows",false) and s.progress.off==nil and reload(s).progress.off==nil)
 M.setOff(s,"music",true)
 check("new profile not ready",not M.restart(M.new(7)).ready and not M.rebirth(M.new(7),7,0))
 check("foreign owner",select(2,M.rebirth(s,8,0))=="Owner")
 s.profile.money=2500
 s.progress.company={first=1,second=2,color=3} s.progress.language="de"
 act(s,"LargeHand") s.profile.money=2500
 local revision=s.profile.revision
 check("restart",M.rebirth(s,7,0))
 local past=M.legacy(s)
 check("reset",s.profile.money==100 and not s.started and s.count==0 and not next(s.built) and not next(s.stock) and not next(s.profile.batches))
 check("kept",past.run==1 and past.gems==10 and s.progress.company.color==3 and s.progress.language=="de" and s.progress.off.music==true and s.profile.revision==revision+1)
 check("second request",select(2,M.rebirth(s,7,0))=="Repeated" and select(2,M.rebirth(s,7,1))=="Missing" and M.legacy(s).gems==10)
 s=reload(s)
 check("after loading",M.legacy(s).run==1 and M.legacy(s).gems==10 and not M.restart(s).ready and M.restart(s).money==20000 and not s.started)
 act(s,"Starter")
 check("no second tutorial, no second gift",s.progress.guide==0 and M.used(s,"Hand")==0)
 -- Perks: paid once, effects, limits.
 check("perk level",not M.perk(s,7,"Sale",2) and not M.perk(s,7,"Nope",1) and not M.perk(s,7,"Sale",0/0) and M.legacy(s).gems==10)
 check("sale perk",M.perk(s,7,"Sale",1) and not M.perk(s,7,"Sale",1) and M.legacy(s).gems==7)
 check("start perk",M.perk(s,7,"Start",1) and s.profile.money==200 and M.legacy(s).gems==5)
 check("hands perk",M.perk(s,7,"Hands",1) and M.seconds(s,"Pack")==3.6 and M.legacy(s).gems==3)
 check("no gems",select(2,M.perk(s,7,"Hands",2))=="Gems")
 check("crew perk",M.perk(s,7,"Crew",1) and M.legacy(s).gems==0)
 s=reload(s)
 act(s,"NormalHand") act(s,"Saw")
 check("faster saw",not M.act(s,7,"Finish",5.3) and M.act(s,7,"Finish",5.4))
 act(s,"Collect") act(s,"Stow")
 check("better price",act(s,"Dealer")==44)
 -- Damaged data is refused.
 local function refused(name,change)
  local e=http:JSONDecode(http:JSONEncode(M.pack(s))) change(e.progress.rebirth)
  local r=P.load(7,function() return e end)
  check("refused "..name,not r.ok or M.unpack(r.data,0)==nil)
 end
 refused("run",function(r) r.run=6 end)
 refused("gems",function(r) r.gems=-1 end)
 refused("perk name",function(r) r.perks.Nope=1 end)
 refused("perk level",function(r) r.perks.Sale=6 end)
 refused("goal",function(r) r.goals.Nope=true end)
 refused("field",function(r) r.more=1 end)
 -- The save loop: a lost answer, a lost write and a crash before the write.
 local function open(seed)
  local h=assert(S.open(7,function() return M.pack(seed) end,function() return true end))
  local d=assert(M.unpack(h.data,0))
  h.read=function() return M.pack(d) end
  h.start()
  return h,d
 end
 local function settle(h,d) local t=os.clock() while h.saved<d.profile.revision do assert(not h.done and os.clock()-t<15,"settle") task.wait(.05) end end
 for _,fault in {"late","drop"} do
  F.db={}
  local h,d=open(finished())
  F.fault=fault
  assert(M.rebirth(d,7,0)) settle(h,d)
  check("restart with "..fault.." answer",not M.rebirth(d,7,0) and F.db.Player_7.data.progress.rebirth.gems==10)
  h.close()
  h,d=open()
  check("rejoin after "..fault,M.legacy(d).run==1 and M.legacy(d).gems==10 and not d.started and d.profile.money==100)
  h.close()
 end
 F.db={}
 local h,d=open(finished())
 h.done=true M.rebirth(d,7,0) task.wait(.6)
 F.db.Player_7.expiresAt=os.time()-1
 h,d=open()
 check("crash before the write keeps the old run",M.legacy(d).run==0 and M.legacy(d).gems==0 and d.count==M.total)
 check("restart afterwards",M.rebirth(d,7,0) and M.legacy(d).gems==10)
 settle(h,d) h.close()
end
local ok,err=xpcall(run,debug.traceback)
root:Destroy()
return if ok then "PASS "..#out else table.concat(out,"\n").."\nFAIL "..tostring(err)

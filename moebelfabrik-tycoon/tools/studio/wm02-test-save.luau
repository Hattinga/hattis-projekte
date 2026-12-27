-- Studio Edit. In-memory store with injected faults, shortened lease. Touches no real datastore.
assert(game:GetService("RunService"):IsStudio() and not game:GetService("RunService"):IsRunning())
local root=Instance.new("Folder")
root.Name="SaveTest" root.Parent=game.ServerStorage
local fac=game.ServerScriptService.Factory:Clone() fac.Parent=root
local eco=game.ServerScriptService.WM02Game.Economy:Clone() eco.Parent=root
local sav=game.ServerScriptService.WM02Game.Save:Clone()
local function swap(src,a,b)
 local i,j=src:find(a,1,true) assert(i,a)
 return src:sub(1,i-1)..b..src:sub(j+1)
end
local src=swap(sav.Source,"game.ServerScriptService.Factory.Persistence","script.Parent.Factory.Persistence")
src=swap(src,"local TTL=90","local TTL=3")
src=swap(src,"local GAP=7","local GAP=0")
src=swap(src,"then 5 else 3)","then .5 else .2)")
src=swap(src,"local function connect()","local function connect()\n if true then return require(script.Parent.Fake) end")
sav.Source=src sav.Parent=root
eco.Source=swap(eco.Source,"game.ServerScriptService.Factory.State","script.Parent.Factory.State")
local fk=Instance.new("ModuleScript")
fk.Name="Fake"
fk.Source=[[local H=game:GetService("HttpService")
local F={db={},fault=nil,reads=0,writes=0}
-- JSON round trip like the real store.
local function copy(v) return if v==nil then nil else H:JSONDecode(H:JSONEncode(v)) end
function F.read(k) F.reads+=1 task.wait() if F.fault=="read" then error("read") end return copy(F.db[k]) end
function F.update(k,fn)
 task.wait() F.writes+=1
 local f=F.fault
 if f=="drop" then F.fault=nil error("timeout before commit") end
 local v=fn(copy(F.db[k]))
 if v~=nil then F.db[k]=copy(v) end
 if f=="late" then F.fault=nil error("timeout after commit") end
 return copy(v)
end
return F]]
fk.Parent=root
local out={}
local function run()
 local M,S,F=require(eco),require(sav),require(fk)
 local P=require(fac.Profiles)
 local function check(name,ok) assert(ok,name) table.insert(out,"ok "..name) end
 local function seed() return M.pack(M.new(7)) end
 local yes=function() return true end
 local lost
 local function start()
  lost=nil
  local h,code=S.open(7,seed,yes)
  if not h then return nil,code end
  local d=assert(M.unpack(h.data,0))
  h.read=function() return M.pack(d) end
  h.lost=function(c) lost=c end
  h.start()
  return h,d
 end
 local function act(d,id,now) local ok,why=M.act(d,7,id,now or 0) assert(ok,id..tostring(why)) end
 local function settle(h,d) local t=os.clock() while h.saved<d.profile.revision and not h.done do assert(os.clock()-t<15,"settle") task.wait(.05) end end
 local key="Player_7"
 -- Fresh profile, purchases, goods in every place, reopen.
 local h,d=start()
 check("start 100",d.profile.money==100 and not d.started and d.count==0)
 act(d,"Starter") d.profile.batches={} act(d,"Base") act(d,"NormalHand") act(d,"NormalRack") act(d,"Saw",0)
 h.close()
 check("released",F.db[key].sessionId=="")
 h,d=start()
 check("reopen",d.started and d.built.Base and d.count==1 and d.profile.money==25 and M.load(d)=="Busy" and M.used(d,"Rack")==1 and d.due.Saw>0)
 check("saw resumes",not M.act(d,7,"Finish",0) and M.act(d,7,"Finish",d.due.Saw))
 -- Second server cannot take a live lease. renewals keep it alive beyond its first expiry.
 task.wait(4.5)
 check("lease renewed",F.db[key].expiresAt>os.time())
 local before=F.db[key].sessionId
 local r=require(fac.Persistence).new(7,F).load("other",3,seed)
 check("second server busy",not r.ok and r.code=="SESSION_BUSY" and F.db[key].sessionId==before)
 -- Unknown outcomes, committed and dropped.
 F.fault="late" act(d,"Collect") settle(h,d)
 check("late commit reconciled",not lost and F.db[key].data.state.revision==d.profile.revision)
 F.fault="drop" act(d,"Stow") settle(h,d)
 check("dropped write repeated",not lost and F.db[key].data.state.revision==d.profile.revision and M.used(d,"Rack")==2)
 -- The storage is away for longer than the lease and for more than five tries (F6). The session goes on.
 F.fault="drop" act(d,"Take") task.wait(.7) F.fault="read" task.wait(4.5) check("still trying",not lost and not h.done) F.fault=nil settle(h,d)
 check("long outage",not lost and F.db[key].data.state.revision==d.profile.revision)
 -- An own lease with an unknown outcome is taken over at once instead of after it ran out.
 F.fault="drop" act(d,"Stow") local quick=os.clock() settle(h,d) check("no waiting for the own lease",not lost and os.clock()-quick<1.8)
 -- Foreign owner wins. We stop and leave its data untouched.
 F.db[key].sessionId="foreign" F.db[key].revision+=5 F.db[key].expiresAt=os.time()+60
 local foreign=F.db[key].revision
 act(d,"Take")
 local t=os.clock() while not lost and os.clock()-t<20 do task.wait(.05) end
 check("foreign session kept",lost~=nil and h.done and F.db[key].revision==foreign)
 -- Crash: lease expires, then the profile loads again.
 F.db[key].expiresAt=os.time()+2
 h,d=start()
 check("after crash",h and M.used(d,"Rack")==2)
 h.close()
 -- Profiles saved before the shelf existed keep everything and gain empty slots.
 local old=F.db[key].data
 for id in old.state.locations do if id:sub(1,5)=="Shelf" then old.state.locations[id]=nil end end
 old.state.money=200
 h,d=start()
 check("legacy without shelf",h and M.used(d,"Rack")==2 and d.profile.money==200 and M.used(d,"Shelf")==0)
 act(d,"Shelf") act(d,"Take") act(d,"ShelfPut") settle(h,d)
 h.close()
 h,d=start()
 -- An older save with every empty place in it, loaded and then left alone. The renewed lease must not end the session.
 h.close()
 for id,l in d.profile.locations do F.db[key].data.state.locations[id]=l end
 h,d=start()
 task.wait(4.5)
 check("old save left idle",not lost and not h.done)
 check("shelf restored",not lost and d.built.Shelf and M.used(d,"Shelf")==1 and M.used(d,"Rack")==1)
 F.fault="late" act(d,"ShelfWood") settle(h,d)
 check("shelf late commit",not lost and M.used(d,"Shelf")==0 and M.used(d,"Hand")==1)
 act(d,"ShelfPut") h.close()
 local bad=table.clone(F.db[key].data) bad.progress=table.clone(bad.progress) bad.progress.yard={built={Base=true}}
 check("goods without shelf",M.unpack(bad,0)==nil)
 -- Failed reads never create or change a profile.
 local writes,raw=F.writes,game.HttpService:JSONEncode(F.db[key])
 F.fault="read"
 local none,code=S.open(7,seed,yes)
 F.fault=nil
 check("read failure",none==nil and code=="LOAD_FAILED" and F.writes==writes and game.HttpService:JSONEncode(F.db[key])==raw)
 -- Broken build lists.
 local e=seed() e.state=table.clone(d.profile)
 e.progress.yard={built={Roof=true}} check("roof without walls",M.unpack(e,0)==nil)
 e.progress.yard={built={Nope=true}} check("unknown part",M.unpack(e,0)==nil)
 e.progress.yard={built={Base=1}} check("bad value",not P.load(7,function() return e end).ok)
 e.progress.yard=nil
 for i,off in {{music=false},{nope=true},"music",{true}} do e.progress.off=off check("bad switch "..i,not P.load(7,function() return e end).ok) end
 e.progress.off={music=true,arrows=true} check("switches load",P.load(7,function() return e end).ok) e.progress.off=nil
 check("old profile without yard",P.load(7,function() return e end).ok)
 e.progress.yard={built={Base=true,Shelf=true}} check("good yard",P.load(7,function() return e end).ok and M.unpack(e,0).count==2)
end
local ok,err=xpcall(run,debug.traceback)
root:Destroy()
return table.concat(out,"\n").."\n"..(if ok then "PASS "..#out else "FAIL "..tostring(err))

-- Saving without Studio: fake storage and fake clock. Run with "node tools/test.mjs".
local Save=require("../../src/server/Save")
local Profile=require("../../src/server/Profile")
local count=0
local function check(value,name) count+=1 if not value then error("FAILED: "..name,2) end end
local clock=1000
local v1={version=1,new=function() return {money=0} end,migrate={},valid=function(d) return type(d.money)=="number" end}
local v3={version=3,new=function() return {money=0,gems=0,name=""} end,
 migrate={function(d) d.gems=0 return d end,function(d) d.name="" return d end},
 valid=function(d) return type(d.money)=="number" and type(d.gems)=="number" and type(d.name)=="string" end}
local function open(backend,token,schema,extra)
 local o={key="P",schema=schema or v1,token=token,backend=backend,now=function() return clock end,wait=function(s) clock+=s end,alive=function() return true end,warn=function() end}
 for k,v in extra or {} do o[k]=v end
 return Save.open(o)
end
local function run(s,seconds) for _=1,seconds*2 do clock+=.5 s.step() end end
local function finish(s) s.close() for _=1,100 do if s.done then return end clock+=.5 s.step() end end

do -- new player, change, leave, come back
 local b=Save.memory()
 local s=open(b,"a")
 s.data.money=5 s.touch() run(s,10)
 check(b.store.P.data.money==5,"change is stored")
 s.data.money=6 s.touch() finish(s)
 check(s.done and not b.store.P.open,"leaving frees the save")
 check(open(b,"b").data.money==6,"last change survives leaving")
end
do -- old save, brought up, then 5 minutes without input
 local b=Save.memory()
 b.store.P={format=1,version=1,by="x",seq=9,open=false,expires=0,data={money=70}}
 local lost
 local s=open(b,"a",v3,{lost=function(code) lost=code end})
 check(s.data.money==70 and s.data.gems==0 and s.data.name=="","old save is brought up")
 run(s,300)
 check(not s.done and not lost,"old save survives standing still")
 check(b.store.P.version==3 and b.store.P.expires>clock,"idle renewal keeps the lease")
end
do -- every stored old shape of this game must load. Add one line per version, never remove one.
 local old={
  {version=1,data={money=12,receipts={},settings={music=false}}},
 }
 for _,row in old do
  local b=Save.memory()
  b.store.P={format=1,version=row.version,by="x",seq=1,open=false,expires=0,data=row.data}
  local s,code=open(b,"a",Profile)
  check(s,"profile version "..row.version.." loads: "..tostring(code))
  run(s,60)
  check(not s.done,"profile version "..row.version.." stays")
 end
 check(old[#old].version==Profile.version,"the newest profile version has an example here")
 check(Profile.valid(Profile.new()),"a new profile is valid")
end
do -- second server waits, first server leaves, second gets the newest state
 local b=Save.memory()
 local first=open(b,"a")
 first.data.money=3 first.touch()
 local waits=0
 local second=open(b,"b",v1,{wait=function(s) clock+=s waits+=1 if waits==2 then finish(first) end end})
 check(waits==2 and second.data.money==3,"second server waits for the first")
end
do -- crashed server: the lease runs out, the old one can never write again
 local b=Save.memory()
 local lost
 local dead=open(b,"a",v1,{lost=function(code) lost=code end})
 local s=open(b,"b")
 check(s,"lease of a dead server runs out")
 s.data.money=8 s.touch() run(s,10)
 dead.data.money=99 dead.touch() run(dead,10)
 check(dead.done and lost=="LOST" and b.store.P.data.money==8,"old owner cannot overwrite")
end
do -- storage down while loading: no new save, the old one stays
 local b=Save.memory()
 b.store.P={format=1,version=1,by="x",seq=1,open=false,expires=0,data={money=500}}
 local s,code=open({update=function() error("down") end},"a")
 check(s==nil and code=="LOAD_FAILED" and b.store.P.data.money==500,"failed read never becomes a new save")
end
do -- storage down for ten minutes while playing
 local b=Save.memory()
 local down=false
 local s=open({update=function(k,f) if down then error("down") end return b.update(k,f) end},"a")
 down=true s.data.money=4 s.touch() run(s,600)
 check(not s.done and s.fails>0,"player stays while storage is down")
 down=false run(s,10)
 check(b.store.P.data.money==4 and s.fails==0,"stored as soon as storage is back")
end
do -- stored but reported as an error, and a write that arrives late
 local b=Save.memory()
 local mode,late
 local s=open({update=function(k,f)
  if mode=="lie" then b.update(k,f) error("timeout") end
  if mode=="late" then late=f error("timeout") end
  return b.update(k,f)
 end},"a")
 mode="lie" s.data.money=1 s.touch() run(s,8)
 mode="late" s.data.money=2 s.touch() run(s,4)
 mode=nil s.data.money=3 s.touch() run(s,10)
 check(b.store.P.data.money==3,"unknown outcome is written again")
 b.update("P",late)
 check(b.store.P.data.money==3,"late old write changes nothing")
 mode="lie" s.close() clock+=1 s.step() mode=nil run(s,10)
 check(s.done and not b.store.P.open,"leaving works after a wrong error")
end
do -- broken or newer data
 local b=Save.memory()
 local s=open(b,"a")
 s.data.money=2 s.touch() run(s,10)
 s.data.money=nil s.touch() finish(s)
 check(b.store.P.data.money==2 and not b.store.P.open,"broken state is never stored")
 b.store.P.version=2
 local none,code=open(b,"b")
 check(none==nil and code=="NEWER" and b.store.P.version==2,"old server refuses a newer save")
 b.store.P={hello=1}
 none,code=open(b,"b")
 check(none==nil and code=="BAD_DATA" and b.store.P.hello==1,"unknown data is not overwritten")
end
do -- confirm is what purchases wait for
 local b=Save.memory()
 local s
 local down=false
 s=open({update=function(k,f) if down then error("down") end return b.update(k,f) end},"a",v1,{wait=function(t) clock+=t if s then s.step() end end})
 s.touch()
 check(s.confirm(30),"confirm is true after storing")
 down=true s.touch()
 check(not s.confirm(30),"confirm is false while storage is down")
end
print("save: "..count.." checks passed")

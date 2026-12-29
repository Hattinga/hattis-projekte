-- Saves of the players. One file, no dependencies, tested without Studio in tools/tests/save.luau.
-- Rules it keeps:
--  1. A read that fails never turns into a new save.
--  2. One server owns a save (token and lease). Whoever lost it never writes again.
--  3. A write with an unknown outcome is repeated under a higher number, so a late old one cannot win.
--  4. An older save is brought up step by step, a newer one is refused instead of damaged.
local S={}
local FORMAT=1
local TTL,GAP,RENEW,RETRY=90,7,30,3 -- seconds: lease, between two writes (Roblox allows one per six), idle renewal, after an error
S.TTL=TTL

local function copy(v)
 if type(v)~="table" then return v end
 local out={}
 for k,x in v do out[k]=copy(x) end
 return out
end
S.copy=copy
local function sound(schema,data)
 local ok,fine=pcall(schema.valid,data)
 return ok and fine==true
end

-- schema={version=1,new=function() return data end,migrate={[1]=function(data) return data end},valid=function(data) return true end}
-- migrate[n] turns version n into n+1.
function S.acquire(schema,current,token,now)
 local data,version,seq
 if current==nil then
  data,version,seq=schema.new(),schema.version,0
 else
  if type(current)~="table" or type(current.format)~="number" or type(current.version)~="number" or type(current.data)~="table" then return nil,"BAD_DATA" end
  if current.format>FORMAT or current.version>schema.version then return nil,"NEWER" end
  if current.open and current.by~=token and now<current.expires then return nil,"BUSY" end
  data,version,seq=copy(current.data),current.version,if current.by==token then current.seq else 0
  while version<schema.version do
   local ok,result=pcall(schema.migrate[version],data)
   if not ok or type(result)~="table" then return nil,"BAD_DATA" end
   data,version=result,version+1
  end
 end
 if not sound(schema,data) then return nil,"BAD_DATA" end
 return {format=FORMAT,version=version,by=token,seq=seq,open=true,expires=now+TTL,data=data}
end
function S.write(schema,current,token,now,seq,data,closing)
 if type(current)~="table" or current.by~=token then return nil,"LOST" end
 if current.seq>=seq then return nil,"OLD" end
 return {format=FORMAT,version=schema.version,by=token,seq=seq,open=not closing,expires=if closing then 0 else now+TTL,data=copy(data)}
end

-- o: key, schema, token (unique per visit), backend.update(key,change), now(), wait(seconds), alive(), progress(code), lost(code), warn(...)
-- Returns a session or nil and a code. Change session.data directly, then call session.touch().
function S.open(o)
 local limit,fails=o.now()+TTL+25,0
 local record,code
 while true do
  local ok,result=pcall(o.backend.update,o.key,function(current)
   local fresh,why=S.acquire(o.schema,current,o.token,o.now())
   code=why
   return fresh
  end)
  if ok and result then record=result break end
  if not ok then
   fails+=1
   code="LOAD_FAILED"
   if fails==1 then o.warn("save not reachable:",tostring(result)) end
  elseif code~="BUSY" then return nil,code end
  if fails>=5 or not o.alive() or o.now()>limit then return nil,code end
  if o.progress then o.progress(code) end
  o.wait(if code=="BUSY" then 5 else RETRY)
 end
 local s={data=copy(record.data),changed=0,saved=0,done=false,closing=false,fails=0}
 local good=copy(record.data) -- the last sound state, written instead of a broken one
 local seq,last,nextTry,busy=record.seq,o.now(),0,false
 function s.touch() s.changed+=1 return s.changed end
 local function stop(why)
  s.done=true
  if why and s.closing then o.warn("save ended:",o.key,why) end
  if why and not s.closing and o.lost then o.lost(why) end
 end
 -- Writes when it is time. Call it twice a second.
 function s.step()
  local now=o.now()
  if s.done or busy or now<nextTry then return end
  local dirty,since=s.changed>s.saved,now-last
  if not (s.closing or dirty and since>=GAP or since>=RENEW) then return end
  busy=true
  seq+=1
  local number,mark,closing=seq,s.changed,s.closing
  local data=copy(s.data)
  local fine=sound(o.schema,data)
  if not fine then
   o.warn("save not written, data is broken:",o.key)
   data=good
  end
  local why
  local ok,result=pcall(o.backend.update,o.key,function(current)
   local fresh,problem=S.write(o.schema,current,o.token,o.now(),number,data,closing)
   why=problem
   return fresh
  end)
  busy=false
  if ok and result then
   last,s.fails=o.now(),0
   if fine then s.saved,good=mark,data end
   if closing then stop() end
  elseif ok then
   stop(why or "LOST")
  else
   s.fails+=1
   nextTry=o.now()+RETRY
   if s.fails==1 then o.warn("save failed, trying again:",tostring(result)) end
   if closing and s.fails>=8 then stop("CLOSE_FAILED") end
  end
 end
 -- True as soon as the state of this moment is stored for sure.
 function s.confirm(seconds)
  local mark,until_=s.changed,o.now()+(seconds or 30)
  while s.saved<mark and not s.done and o.now()<until_ do o.wait(.2) end
  return s.saved>=mark
 end
 function s.close()
  s.closing,nextTry=true,0
 end
 return s
end

-- Real storage. Studio and players never share saves.
function S.dataStore(name,scope,userId)
 local store=game:GetService("DataStoreService"):GetDataStore(name,scope)
 return {update=function(key,change)
  return (store:UpdateAsync(key,function(current,info)
   local fresh=change(current)
   if fresh==nil then return nil end
   return fresh,{userId},info and info:GetMetadata()
  end))
 end}
end
-- Only for tests and for a place that was never saved to Roblox. Gone when the server ends.
function S.memory()
 local store={}
 return {store=store,update=function(key,change)
  local fresh=change(copy(store[key]))
  if fresh==nil then return nil end
  store[key]=copy(fresh)
  return copy(fresh)
 end}
end
return table.freeze(S)

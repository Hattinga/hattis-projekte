-- SYS-01: one storage loop per player. Reuses the fenced session layer from P04.
-- Memory is ahead of storage by a few seconds. An unread profile never becomes a new one.
local Http=game:GetService("HttpService")
local Persistence=require(game.ServerScriptService.Factory.Persistence)
local S={}
local TTL=90
local GAP=7 -- Roblox allows one write per key every six seconds.
local backend
local function connect()
 if not backend then
  -- Testers on a live server never share saves with Studio sessions.
  local scope=workspace:GetAttribute("WMSaveScope") or (if game:GetService("RunService"):IsStudio() then "Studio" else "Friends1")
  backend=Persistence.dataStore(game:GetService("DataStoreService"):GetDataStore("Werkstueck_Test",scope))
 end
 return backend
end
local again={SESSION_BUSY=true,STALE_REVISION=true,LOAD_FAILED=true,WRITE_UNKNOWN=true}
-- Lost ownership of our own lease expires after TTL, so waiting longer than that always resolves it.
-- own: tokens of this session, only when it renews its lease. The player is already in the game then, so a
-- storage that does not answer is no reason to give up quickly.
local function acquire(owner,seed,alive,progress,own)
 local limit=os.clock()+(if own then 600 else TTL+25)
 local fails=0
 local code
 repeat
  local ok,store=pcall(connect)
  if ok then
   local control=Persistence.new(owner,store)
   local token=game.JobId.."/"..Http:GenerateGUID(false)
   local result=control.load(token,TTL,seed,own)
   if result.ok then return control,result.confirmed end
   -- An unknown outcome may have stored this token.
   if own then own[token]=true end
   code=result.code
  else
   code="LOAD_FAILED"
  end
  if code=="LOAD_FAILED" then fails+=1 end
  if not again[code] or fails>=5 and not own then break end
  if progress then progress(code) end
  task.wait(if code=="SESSION_BUSY" then 5 else 3)
 until not alive() or os.clock()>limit
 return nil,code
end
-- read() returns the current envelope, lost(code) runs once when saving has become impossible.
function S.open(owner,seed,alive,progress)
 local control,first=acquire(owner,seed,alive,progress)
 if not control then return nil,first end
 local h={data=first.data,done=false,closing=false,saved=first.data.state.revision}
 local own={[first.sessionId]=true}
 local last=os.clock()
 local function stop(code)
  h.done=true
  if h.lost and not h.closing then h.lost(code) end
  if h.closing and code then warn("WM save ended:",owner,code) end
 end
 -- The last write has an unknown outcome or the lease ran out. Take a new lease, which fences
 -- the old write. Continue only if nobody else had the profile in between.
 local function renew()
  if control.snapshot().unknown and control.reconcile().ok then return true end
  local fresh,now=acquire(owner,nil,function() return true end,nil,own)
  if not fresh then stop(now) return false end
  own[now.sessionId]=true
  if now.data.state.revision>h.read().state.revision then
   fresh.release()
   stop("SESSION_LOST")
   return false
  end
  control=fresh
  return true
 end
 local function write()
  last=os.clock()
  local candidate=h.read()
  local result=control.save(candidate,TTL)
  if not result.ok then
   if result.code~="WRITE_UNKNOWN" and result.code~="SESSION_EXPIRED" then stop(result.code) return false end
   if not renew() then return false end
  end
  local confirmed=control.snapshot().confirmed
  h.saved=confirmed.data.state.revision
  return true
 end
 function h.start()
  task.spawn(function()
   while not h.done do
    local dirty=h.read().state.revision>h.saved
    local idle=os.clock()-last
    if h.closing and not dirty then
     control.release()
     stop()
    elseif (dirty and (idle>=GAP or h.closing)) or idle>TTL/3 then
     write()
    end
    task.wait(if h.closing then .1 else .5)
   end
  end)
 end
 -- Used when joining stopped before start().
 function h.abandon()
  h.done=true
  control.release()
 end
 function h.close()
  h.closing=true
  while not h.done do task.wait(.05) end
 end
 return h
end
return table.freeze(S)

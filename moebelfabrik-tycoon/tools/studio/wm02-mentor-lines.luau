-- WM02Mentor.Lines (F1, C6): what Ida does and says. Pure logic: state and time in, behaviour out, nothing of the game is
-- touched here, so wm02-test-mentor.luau runs it with made-up players. The client asks five times a second.
local L={}
-- The last lesson with her at the side of the player. After it she only comes for something new.
L.LAST=5
L.IDLE=12      -- seconds without progress until she helps
L.AGAIN=60     -- the same line never comes twice within this time
L.GAP=2        -- pause between two lines
L.MOST=8       -- lines in a minute, mistakes may go two over it, a new step four
L.AWAY=60      -- a longer break gets a welcome
L.STAY=6       -- how long a visit lasts after the last word
local CALM=1.5 -- after a flight, a window or her arrival

-- Hint of WM02Guide (or the goal of the server) to: where she stands, what she says, what her hands do.
local HINTS={
 hintPad={at="pad",line="mentorPad",act="point"},
 hintRide={at="vehicle",line="mentorRide",act="point"},hintRideCar={at="vehicle",line="mentorRideCar",act="point"},
 hintDrive={at="ride",line="mentorDrive"},hintPark={at="ride",line="mentorPark"},
 hintOff={at="ride",line="mentorOff"},
 hintSaw={at="station",line="mentorSaw",act="work",work="Saw"},hintSand={at="station",line="mentorSand",act="work",work="Sand"},
 hintAssemble={at="station",line="mentorAssemble",act="work",work="Assemble"},hintPaint={at="station",line="mentorPaint",act="work",work="Paint"},
 hintPack={at="station",line="mentorPack",act="work",work="Pack"},
 hintWait={at="station",line="mentorWait",act="work"},
 hintBoards={at="station",line="mentorBoards",act="point"},hintTake={at="station",line="mentorTake",act="point"},
 hintFill={at="station",line="mentorFill",act="point"},
 hintLoad={at="vehicle",line="mentorLoad",act="point"},hintLoadCar={at="vehicle",line="mentorLoadCar",act="point"},
 hintBuy={at="shop",line="mentorBuy",act="point"},hintSupply={at="shop",line="mentorSupply",act="point"},
 hintSell={at="shop",line="mentorSell",act="point"},
}
L.HINTS=HINTS
-- Notices of the server she has an answer to. rank 3: mistake, 2: praise.
local NOTICES={
 cash={"mentorCash",3},reserve={"mentorReserve",3},bring={"mentorNoWood",3},needInput={"mentorWrongStation",3},crewWorks={"mentorCrewWorks",3},
 needSupply={"mentorNeedSupply",3},near={"mentorNear",3},freeHands={"mentorFull",3},noRoom={"mentorFull",3},outputFull={"mentorTake",3},
 needCut={"mentorNeedCut",3},park={"mentorPark",3},parkHere={"mentorPark",3},bumped={"mentorCrash",3},
 doneSaw={"mentorDoneSaw",2},doneSand={"mentorDoneSand",2},doneAssemble={"mentorDoneAssemble",2},donePaint={"mentorDonePaint",2},donePack={"mentorDonePack",2},
 loaded={"mentorLoaded",2},sold={"mentorSold",2},guideDone={"mentorDone",2},masterMade={"mentorMaster",2},
}
-- New mechanics by purchase. Only the first worker needs an explanation.
local NEWS={Shelf="mentorShelf",Pickup="mentorPickup",ChairSaw="mentorChairs",TableSaw="mentorMachine"}
local WAITING={working=true,tripway=true,liftWorks=true,autoEnough=true}
local LIFE={[2]=3,[3]=5} -- seconds until an unspoken reaction is old news

function L.base(id) return (id or ""):gsub("^Chair","") end
function L.teaching(s) return s.started==false and (s.run or 0)==0 or s.guide~=nil and s.guide>=1 and s.guide<=L.LAST end

-- One idea at a time: a text becomes its sentences.
function L.parts(text)
 local list={}
 local from=1
 while from<=#text do
  -- French puts a space before ! and ?, both kinds end with a space or the text.
  local _,stop=text:find("[%.!%?]+%s+",from)
  -- "Bonjour !" keeps its mark: the space in front of it belongs to the sentence.
  stop=stop or #text
  local piece=text:sub(from,stop):match("^%s*(.-)%s*$")
  if piece~="" then table.insert(list,piece) end
  from=stop+1
 end
 return list
end
function L.seconds(text) return math.clamp(1.4+utf8.len(text)/15,2.2,5.5) end

function L.new()
 return {told={},said={},recent={},events={},says={},quiet=0,since=0,still=0,helps=0,quick=0}
end
-- A message of WM02Intro. It has to be spoken, because no card comes for it.
function L.say(mem,key) table.insert(mem.says,key) end
local function event(mem,now,line,rank,emote,life)
 for _,e in mem.events do if e.line==line then return end end
 table.insert(mem.events,{line=line,rank=rank,emote=emote,ends=now+(life or LIFE[rank])})
end
local function visit(mem,now,line)
 if mem.told[line] or mem.visit then return end
 mem.visit={line=line,ends=now+45}
end
-- She was tapped or asked.
function L.ask(mem) mem.asked=true end
-- She was sent away. No visit for the rest of the session, the save format has no place for it.
function L.dismiss(mem) mem.muted=true mem.visit=nil mem.events={} mem.leave=nil end

local function hintOf(s)
 local row=s.hint and HINTS[s.hint]
 if row then return row,s.hint end
 -- Her own look at the goal, for the moment before WM02Guide has set its hint.
 if s.goal=="getKit" or s.goal=="buildNext" then return HINTS.hintPad,"hintPad" end
 return nil,s.hint
end
local function lineOf(s,row)
 if not row then return nil end
 if s.goal=="getKit" and row.at=="pad" then return "mentorKit" end
 if row.line=="mentorDrive" then
  return if s.dest=="Dealer" then "mentorDriveDealer" elseif s.dest=="Market" then "mentorDriveMarket" else "mentorDriveHome"
 end
 -- Wood on the quad only counts beside the station, that is a short trip and needs its reason.
 if row.line=="mentorRide" and (s.goal=="process" or s.goal=="fill") and s.way and s.way<200 then return "mentorNear" end
 -- Loading has a key of its own, on a phone it is a button.
 if row.line=="mentorLoad" then return "mentorLoad"..(s.input or "Key") end
 return row.line
end
-- Everything that happened since the last look.
local function notice(mem,s,now,teaching)
 local old=mem.last
 if s.guide~=old.guide and old.guide and old.guide>=1 and old.guide<=5 then
  if s.guide==0 then
   mem.events={} mem.leave={line="mentorSkip",ends=now+10}
  elseif s.guide and s.guide>5 then
   mem.leave={line="mentorBye",ends=now+25}
  end
 end
 if old.started==false and s.started and teaching then event(mem,now,"mentorDoneKit",2,"cheer") end
 if old.ready==false and s.ready and not teaching then visit(mem,now,"mentorRestart") end
 for _,key in s.notices or {} do
  if key=="unlocked" then
   local id=s.pad or ""
   local line=NEWS[id]
   if id:match("^Hire%u") and (s.workers or 0)==0 then line="mentorWorker" end
   if teaching then
    if line and not mem.told[line] then event(mem,now,line,2,"cheer")
    -- Always the first station, also after a rejoin.
    elseif id=="Sand" and not mem.told.mentorFirstBuy then event(mem,now,"mentorFirstBuy",2,"cheer")
    else event(mem,now,"mentorBuilt",2,"cheer") end
   elseif line then visit(mem,now,line) end
  elseif teaching or mem.leave then
   local row=NOTICES[key]
   -- The first sale and the free wood have their own message from the firm.
   if row and not (key=="sold" and #mem.says>0) and not (key=="loaded" and (s.sale or 0)<=0) then event(mem,now,row[1],row[2],if row[2]==2 then "cheer" else "wave",if mem.leave then 25 else nil) end
  end
 end
 if teaching and s.driving and (s.hits or 0)>(old.hits or 0) and (s.sale or 0)==0 then event(mem,now,"mentorOuch",3,"wave") end
end
-- Going the wrong way: the rest of the way grows instead of shrinking. Studs: s.way to the goal (the road while driving),
-- s.walk on foot to what the hint names, which can be the vehicle.
local function astray(mem,s,now)
 local key=(s.goal or "").."|"..(s.what or "").."|"..(s.dest or "").."|"..tostring(s.driving)..(if s.driving then "" else s.hint or "")
 local rest=if s.driving then s.way else s.walk or s.way
 if key~=mem.wayKey or not rest then mem.wayKey=key mem.best=rest mem.off=nil return end
 mem.best=math.min(mem.best or rest,rest)
 if rest<mem.best+(if s.driving then 90 else 45) then mem.off=nil return end
 mem.off=mem.off or now
 if now-mem.off<1 or not s.moving then return end
 mem.best=rest mem.off=nil
 -- With goods still waiting at home it is not the way that is wrong.
 event(mem,now,if s.driving and s.goal=="collect" then "mentorForgot" else "mentorWrongWay",3,"wave")
end
local function mistakes(mem,s,now)
 astray(mem,s,now)
 -- Sprinting is worth a word on the first longer way on foot, unless the player has found it alone.
 if s.fast then mem.sprint=math.huge end
 local far=not s.driving and s.started and s.moving and (s.walk or s.way or 0)>50
 mem.sprint=if mem.sprint==math.huge then math.huge elseif far then mem.sprint or now else nil
 if far and mem.sprint<now-1 then mem.sprint=now+8 event(mem,now,"tipSprint"..(s.input or "Key"),2) end
 -- Goods in the hands cannot be sold, only those on the vehicle.
 local hands=s.driving and s.moving and (s.goal=="stow" or s.goal=="stowVehicle")
 mem.hands=if hands then mem.hands or now else nil
 if mem.hands and now-mem.hands>1 then mem.hands=now+20 event(mem,now,"mentorHands",3,"wave") end
 -- Waiting at another station than the one of the goal.
 local wrong=s.station and not s.driving and not s.moving and s.station~=s.what and (s.goal=="process" or s.goal=="collect" or s.goal=="fill" or s.goal=="buildNext") and not s.running
 mem.wrong=if wrong then mem.wrong or now else nil
 if mem.wrong and now-mem.wrong>4 then mem.wrong=now+20 event(mem,now,"mentorWrongStation",3,"wave") end
end

local function fresh(mem,line,now) return line~=nil and now-(mem.said[line] or -math.huge)>=L.AGAIN end
local function room(mem,now,most)
 while mem.recent[1] and now-mem.recent[1]>60 do table.remove(mem.recent,1) end
 return #mem.recent<most
end

-- s: guide, started, run, ready, goal, what, dest, hint, running, driving, moving, way, walk, sale, hits, workers, station, pad,
--    canRide, input (Key, Touch, Pad), fast (sprints), notices (keys since the last call), flight, busy (window, loading screen, language), card (message card), talking, dead.
-- Returns mode (off, wait, lead, ride, ahead, visit), at (place), act (point or work), work (station), and once: line, emote.
function L.decide(mem,s,now)
 local teaching=L.teaching(s)
 if not mem.last then
  -- Nothing that was there when she arrived is news.
  mem.last=s mem.quiet=now+CALM mem.since=now mem.still=now
  if teaching and s.started then event(mem,now,"mentorBack",2,"wave",30) end
 else
  notice(mem,s,now,teaching)
  mem.last=s
 end
 local row,hint=hintOf(s)
 local key=(hint or "").."|"..(s.what or "").."|"..(s.dest or "")
 if key~=mem.key then
  -- Done before she had explained it: no word about it, and praise for the third one in a row.
  if mem.key then
   if mem.untold and now-mem.since<5 then mem.quick+=1 elseif not mem.untold then mem.quick=0 end
   if mem.quick>=3 and teaching and not mem.told.mentorFast then mem.quick=0 event(mem,now,"mentorFast",2,"cheer") end
  end
  mem.key=key mem.since=now mem.still=now mem.helps=0
  local line=lineOf(s,row)
  mem.untold=line~=nil and not mem.told[line]
 end
 if teaching then mistakes(mem,s,now) end
 for i=#mem.events,1,-1 do if now>mem.events[i].ends then table.remove(mem.events,i) end end

 local out={mode="off"}
 if s.dead then return out end
 if teaching then
  if s.flight then out.mode="wait"
  elseif s.driving then out.mode=if s.canRide then "ride" else "ahead"
  elseif s.started==false and not mem.told.mentorKit then out.mode="wait"
  else
   out.mode="lead"
   out.at=if row then (if row.at=="ride" then "vehicle" else row.at) else "target"
   if row then out.act=row.act out.work=row.work or row.act=="work" and L.base(s.what) or nil end
  end
 elseif mem.leave then out.mode=if s.driving then (if s.canRide then "ride" else "ahead") else "visit"
 elseif mem.visit and not mem.muted then
  if s.driving or s.flight or s.busy or s.card then
   -- Not now. A visit that has already spoken just ends.
   if mem.visit.spoken or now>mem.visit.ends then mem.visit=nil end
  else out.mode="visit" end
 end

 -- Speaking.
 if s.moving or s.running or WAITING[s.goal] then
  if teaching and s.moving and now-mem.still>=L.AWAY then event(mem,now,"mentorBack",2,"wave") end
  mem.still=now
 end
 if s.flight or s.busy or s.card then
  mem.quiet=math.max(mem.quiet,now+CALM)
  mem.still=math.max(mem.still,now-L.IDLE+3)
  mem.asked=nil
  -- What the firm said on a card is said.
  return out
 end
 if out.mode=="off" then mem.says={} mem.asked=nil mem.gone=true return out end
 -- Just arrived: first be there, then talk.
 if mem.gone then mem.gone=nil mem.quiet=math.max(mem.quiet,now+.8) end
 if s.talking then mem.quiet=math.max(mem.quiet,now+L.GAP) mem.spoke=now return out end
 local function speak(line,emote,free)
  out.line=line out.emote=emote
  mem.said[line]=now mem.told[line]=true
  if line:sub(1,9)=="tipSprint" then mem.sprint=math.huge end
  mem.spoke=now mem.quiet=now+L.GAP
  if line==lineOf(s,row) then mem.untold=false end
  if not free then table.insert(mem.recent,now) end
  return out
 end
 -- Messages of the firm come first and always.
 if mem.says[1] and now>=mem.quiet-L.GAP+.4 then return speak(table.remove(mem.says,1),"wave",true) end
 -- Who asks gets an answer at once, even the same one again.
 if mem.asked then
  mem.asked=nil
  mem.still=now
  local line=if out.mode=="visit" then nil else lineOf(s,row)
  return speak(line or (if out.mode=="visit" and mem.visit then mem.visit.line else "mentorCalm"),"point",true)
 end
 if now<mem.quiet then return out end
 if mem.leave then
  -- Praise for the last sale first, then the goodbye.
  local e=table.remove(mem.events,1)
  if e and fresh(mem,e.line,now) then return speak(e.line,e.emote) end
  if mem.leave.spoken then
   if now-mem.spoke>1.5 or now>mem.leave.ends then mem.leave=nil out.mode="off" end
   return out
  end
  mem.leave.spoken=true
  return speak(mem.leave.line,"wave",true)
 end
 if out.mode=="visit" then
  if not mem.visit.spoken then mem.visit.spoken=true return speak(mem.visit.line,"wave",true) end
  if now-mem.spoke>L.STAY then mem.visit=nil out.mode="off" end
  return out
 end
 -- Reactions: mistakes before praise, the newest first.
 local best
 for i,e in mem.events do if fresh(mem,e.line,now) and (not best or e.rank>=mem.events[best].rank) then best=i end end
 if best and room(mem,now,if mem.events[best].rank==3 then L.MOST+2 else L.MOST) then
  local e=table.remove(mem.events,best)
  return speak(e.line,e.emote)
 end
 -- The next thing to do, once. Whoever is already through with it hears nothing.
 local line=lineOf(s,row)
 -- A step nobody has explained yet may go over the limit, the small talk at the saw comes only when there was little else.
 if line and not mem.told[line] and now-mem.since>=.8 and room(mem,now,if line=="mentorWait" then 5 else L.MOST+4) then return speak(line,row.act=="point" and "point" or nil) end
 if not room(mem,now,L.MOST) then return out end
 -- Nothing happens: the same hint, then two other ways to help, then peace.
 if now-mem.still>=L.IDLE and mem.helps<3 and now>=(mem.help or 0) then
  for _,help in {line or "mentorLook","mentorLook","mentorCalm"} do
   if fresh(mem,help,now) then
    -- The break counts on, so that a long one still gets its welcome.
    mem.helps+=1 mem.help=now+L.IDLE
    return speak(help,if help=="mentorCalm" then "wave" else "point")
   end
  end
 end
 return out
end
return table.freeze(L)

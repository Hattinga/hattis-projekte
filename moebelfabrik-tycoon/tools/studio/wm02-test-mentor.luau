-- Studio Edit: the decisions of Ida with made-up players. LINES is set by the runner, otherwise the installed module is used.
-- Nothing of the game is read or written.
local D=LINES or require(game.StarterPlayer.StarterPlayerScripts.WM02Mentor.Lines)
local out={}
local mem,now,state,talkEnds,log
local function start(s)
 mem=D.new() now=100 talkEnds=0 log={}
 state={started=true,guide=1,run=0,hits=0,sale=0,way=30,input="Key"}
 for k,v in s or {} do state[k]=v end
end
-- Runs a while with some changes. Every line takes two and a half seconds.
local mode
local function go(seconds,set,notices)
 for k,v in set or {} do if v=="nil" then state[k]=nil else state[k]=v end end
 for i=1,math.round(seconds*5) do
  local s=table.clone(state)
  s.notices=if i==1 then notices or {} else {}
  s.talking=now<talkEnds
  local o=D.decide(mem,s,now)
  mode=o
  if o.line then assert(not s.talking,"spoke while talking") talkEnds=now+2.5 table.insert(log,{o.line,now}) end
  now+=.2
 end
end
local function count(key) local n=0 for _,r in log do if r[1]==key then n+=1 end end return n end
local function text() local l={} for _,r in log do table.insert(l,r[1]) end return table.concat(l," ") end
local function has(key,n) assert(count(key)==(n or 1),key.." "..count(key).." times: "..text()) end
local function test(name,fn) local ok,why=pcall(fn) table.insert(out,(if ok then "ok   " else "FAIL ")..name..(if ok then "" else ": "..tostring(why))) end
local KIT={started=false,goal="getKit",what="Starter",hint="hintPad",guide="nil"}
local SAW={started=true,guide=1,goal="process",what="Saw",dest="West",hint="hintSaw"}

test("normal path to the first sale",function()
 start({started=false}) state.guide=nil
 go(3,{flight=true,goal="getKit",what="Starter",hint="hintPad"}) assert(#log==0 and mode.mode=="wait")
 D.say(mem,"storyStart")
 go(12,{flight="nil"}) assert(log[1][1]=="storyStart" and log[2][1]=="mentorKit",text()) assert(mode.mode=="lead" and mode.at=="pad")
 go(8,SAW) has("mentorDoneKit") has("mentorSaw") assert(mode.at=="station" and mode.act=="work" and mode.work=="Saw")
 go(5,{running="Saw",goal="working",hint="hintWait"}) assert(mode.work=="Saw")
 go(5,{running="nil",goal="collect",hint="hintBoards"},{"doneSaw"}) has("mentorDoneSaw")
 go(7,{goal="stow",what="Quad",hint="hintLoad"},{"taken"}) has("mentorLoadKey") assert(mode.at=="vehicle")
 go(9,{goal="toDealer",what="Bausatz",dest="Dealer",hint="hintRide",sale=85},{"loaded"}) has("mentorLoaded") has("mentorRide")
 go(8,{driving=true,moving=true,canRide=true,hint="hintDrive",way=900}) has("mentorDriveDealer") assert(mode.mode=="ride")
 go(5,{hint="hintPark",way=60}) has("mentorPark")
 go(5,{hint="hintSell",moving="nil",way=5})
 D.say(mem,"storySale") D.say(mem,"storyWood")
 go(9,{guide=2,sale=0,goal="process",what="Saw",dest="West",hint="hintDrive",way=900},{"sold"})
 has("storySale") has("storyWood") has("mentorSold",0)
end)
test("next purchases",function()
 start(SAW) go(6)
 go(6,{pad="Sand",guide=2,goal="process",what="Sand",hint="hintSand"},{"unlocked"}) has("mentorFirstBuy")
 go(6,{pad="Base"},{"unlocked"}) has("mentorBuilt")
end)
for key,line in {cash="mentorCash",reserve="mentorReserve",needInput="mentorWrongStation",bring="mentorNoWood",needSupply="mentorNeedSupply",near="mentorNear",freeHands="mentorFull",needCut="mentorNeedCut",bumped="mentorCrash"} do
 test("mistake "..key,function() start(SAW) go(9) go(6,nil,{key}) has(line) go(6,nil,{key}) has(line) end)
end
test("mistake wrong station",function() start(SAW) go(9) go(3,{station="Pack"}) has("mentorWrongStation",0) go(5) has("mentorWrongStation") end)
test("mistake wrong way on foot",function() start(SAW) go(9) for w=30,120,6 do go(.4,{way=w,moving=true}) end go(3) has("mentorWrongWay") end)
test("way to the quad leads away from the goal",function() start(SAW) go(9,{hint="hintRide",walk=80}) for i=1,15 do go(.4,{way=30+i*6,walk=80-i*5,moving=true}) end go(3) has("mentorWrongWay",0) end)
test("mistake wrong way driving, a curve is none",function()
 start({goal="toDealer",what="Bausatz",dest="Dealer",hint="hintDrive",driving=true,moving=true,canRide=true,sale=85,way=900}) go(9)
 go(3,{way=960}) go(3,{way=850}) has("mentorWrongWay",0)
 for w=850,1000,10 do go(.4,{way=w}) end go(3) has("mentorWrongWay")
end)
test("mistake drives off without the goods",function()
 start({goal="collect",what="Saw",dest="West",hint="hintBoards",way=15}) go(9)
 go(1,{driving=true,moving=true,canRide=true,hint="hintDrive"}) for w=15,250,8 do go(.4,{way=w}) end has("mentorForgot") has("mentorWrongWay",0)
end)
test("coming home to goods is no mistake",function()
 start({goal="collect",what="Saw",dest="West",hint="hintDrive",driving=true,moving=true,way=900}) for w=900,20,-20 do go(.4,{way=w}) end has("mentorForgot",0) has("mentorWrongWay",0)
end)
test("mistake goods in the hands",function() start({goal="stow",what="Quad",dest="West",hint="hintLoad"}) go(9) go(5,{driving=true,moving=true,hint="hintOff"}) has("mentorHands") assert(mode.mode=="ahead") end)
test("crash without goods",function() start(SAW) state.driving=true state.moving=true go(9) go(4,{hits=1}) has("mentorOuch") end)
test("idle helps three times, then peace",function()
 start(SAW) go(8) local n=#log go(10) assert(#log<=n+1) go(60) has("mentorLook") has("mentorCalm") local m=#log go(120) assert(#log<=m+1,text())
end)
test("no help while sawing or waiting",function() start(SAW) go(8) go(1,{running="Saw",goal="working",hint="hintWait"}) go(5) local n=#log go(40) assert(#log==n,text()) end)
test("back after a long break",function() start(SAW) go(100) local n=count("mentorBack") go(6,{moving=true}) has("mentorBack",n+1) end)
test("faster than explained",function()
 start(SAW) go(9) local n=#log
 go(.4,{goal="collect",hint="hintBoards"}) go(.4,{goal="stow",what="Quad",hint="hintLoad"}) go(.4,{goal="toDealer",dest="Dealer",hint="hintRide"}) go(6,{driving=true,moving=true,canRide=true,hint="hintDrive"})
 has("mentorBoards",0) has("mentorLoadKey",0) has("mentorRide",0) has("mentorFast") assert(#log<=n+2,text())
end)
test("old reactions are forgotten",function() start(SAW) go(9) go(8,{busy=true},{"doneSaw"}) go(6,{busy="nil"}) has("mentorDoneSaw",0) end)
test("silent in windows, flight and beside a card",function()
 for _,key in {"busy","flight","card"} do start(SAW) go(20,{[key]=true}) assert(#log==0,key) end
end)
test("sprint once",function() start(SAW) state.way=90 state.input="Touch" go(12,{moving=true}) has("tipSprintTouch") go(80) has("tipSprintTouch") end)
test("sprint found alone",function() start(SAW) state.way=90 go(12,{moving=true,fast=true}) has("tipSprintKey",0) end)
test("skip: waves and leaves",function() start(SAW) go(9) go(9,{guide=0},{"skipped"}) has("mentorSkip") assert(mode.mode=="off") local n=#log go(60) assert(#log==n and mode.mode=="off") end)
test("finished: praise, goodbye, also behind the company window",function()
 start(SAW) state.guide=5 go(9) go(30,{guide=6,busy=true},{"guideDone"}) has("mentorBye",0) go(12,{busy="nil"}) has("mentorBye") assert(mode.mode=="off")
 start(SAW) state.guide=5 go(9) go(12,{guide=6},{"guideDone"}) has("mentorDone") has("mentorBye") assert(mode.mode=="off")
end)
local OLD={guide=6,goal="toMarket",what="Holzpaket",dest="Market"}
test("old save: nobody there",function() for _,g in {6,0,"none"} do start(OLD) state.guide=if g=="none" then nil else g go(60,{ready=true}) assert(#log==0 and mode.mode=="off") end end)
test("old save: first worker",function() start(OLD) go(10) go(4,{pad="HireSaw",workers=0},{"unlocked"}) has("mentorWorker") assert(mode.mode=="visit") go(15) assert(mode.mode=="off") go(20,{pad="HireSand"},{"unlocked"}) has("mentorWorker") end)
for n=1,2 do test("old save: one more than "..n.." workers is no news",function() start(OLD) go(10) go(9,{pad="HirePack",workers=n},{"unlocked"}) assert(#log==0) end) end
for id,line in {ChairSaw="mentorChairs",Pickup="mentorPickup",Shelf="mentorShelf",TableSaw="mentorMachine"} do
 test("old save: "..id,function() start(OLD) go(10) go(9,{pad=id},{"unlocked"}) has(line) end)
end
test("old save: restart",function() start(OLD) state.ready=false go(10) go(6,{ready=true}) has("mentorRestart") end)
test("visit waits for the end of the drive",function() start(OLD) go(10) go(10,{pad="Pickup",driving=true},{"unlocked"}) assert(#log==0) go(5,{driving="nil"}) has("mentorPickup") end)
test("sent away",function() start(OLD) go(10) go(2,{pad="Shelf"},{"unlocked"}) D.dismiss(mem) go(3) assert(mode.mode=="off") local n=#log go(20,{pad="Pickup"},{"unlocked"}) assert(#log==n and mode.mode=="off") end)
test("second run has no tutorial",function() start({started=false,run=1,goal="getKit",hint="nil"}) state.guide=nil go(10) assert(mode.mode=="off" and #log==0) end)
test("dead",function() start(SAW) go(5,{dead=true}) assert(mode.mode=="off") go(6,{dead="nil"}) assert(mode.mode=="lead") end)
test("asked",function() start(SAW) go(9) local n=count("mentorSaw") D.ask(mem) go(1) has("mentorSaw",n+1) end)
test("limits: no line twice in a minute, not too many",function()
 start(SAW) local keys={"cash","reserve","bring","needInput","needSupply","near","freeHands","needCut","bumped","doneSaw","doneSand","doneAssemble","donePaint","donePack"}
 for i=1,200 do go(1.4,{hint=if i%7==0 then "hintSand" else "hintSaw"},{keys[i%#keys+1]}) end
 local at={} for i,r in log do assert(r[2]-(at[r[1]] or -99)>=60,r[1]) at[r[1]]=r[2] local n=0 for j=1,i do if r[2]-log[j][2]<60 then n+=1 end end assert(n<=12,n) end
end)
-- Texts: seven columns, no missing key, short sentences.
if TEXT then
 local need={"mentorAsk"}
 for key in SOURCE:gmatch('"(mentor%u%w+)"') do if key~="mentorDrive" and key~="mentorLoad" then table.insert(need,key) end end
 for _,k in {"Key","Touch","Pad"} do table.insert(need,"mentorLoad"..k) end
 local used={}
 for _,key in need do used[key]=true if not TEXT[key] then table.insert(out,"FAIL no text "..key) end end
 for key,row in TEXT do
  if not used[key] then table.insert(out,"FAIL unused "..key) end
  if #row~=7 then table.insert(out,"FAIL columns "..key) end
  for i,x in row do for _,p in D.parts(x) do
   local n=0 for w in p:gmatch("%S+") do if w:find("[%w\128-\255]") then n+=1 end end
   if n>8 or utf8.len(p)>52 then table.insert(out,("long %s %d: %d words, %d signs: %s"):format(key,i,n,utf8.len(p),p)) end
  end end
 end
end
local bad=0 for _,r in out do if r:sub(1,4)=="FAIL" then bad+=1 end end
table.insert(out,bad.." failed")
return table.concat(out,"\n")

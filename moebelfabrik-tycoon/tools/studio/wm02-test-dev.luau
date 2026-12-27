-- Studio Edit. Developer panel without a world: who may use it, bad arguments, every cheat against the real economy and the real
-- loading code, and the test mode with the real save loop on a store in memory. Touches no datastore.
assert(game:GetService("RunService"):IsStudio() and not game:GetService("RunService"):IsRunning())
local http=game:GetService("HttpService")
local root=Instance.new("Folder") root.Name="DevTest" root.Parent=game.ServerStorage
local function swap(src,a,b)
 local i,j=src:find(a,1,true) assert(i,a)
 return src:sub(1,i-1)..b..src:sub(j+1)
end
local fac=game.ServerScriptService.Factory:Clone() fac.Parent=root
local eco=game.ServerScriptService.WM02Game.Economy:Clone()
eco.Source=swap(eco.Source,"game.ServerScriptService.Factory.State","script.Parent.Factory.State") eco.Parent=root
local dev=game.ServerScriptService.WM02Game.Dev:Clone()
dev.Source=swap(swap(dev.Source,"game.ServerScriptService.Factory.State","script.Parent.Factory.State"),"game.ServerScriptService.Factory.Profiles","script.Parent.Factory.Profiles")
dev.Parent=root
local sav=game.ServerScriptService.WM02Game.Save:Clone()
local src=swap(sav.Source,"game.ServerScriptService.Factory.Persistence","script.Parent.Factory.Persistence")
src=swap(swap(src,"local TTL=90","local TTL=3"),"local GAP=7","local GAP=0")
sav.Source=swap(src,"local function connect()","local function connect()\n if true then return require(script.Parent.Fake) end") sav.Parent=root
local fk=Instance.new("ModuleScript") fk.Name="Fake"
fk.Source=[[local H=game:GetService("HttpService")
local F={db={}}
local function copy(v) return if v==nil then nil else H:JSONDecode(H:JSONEncode(v)) end
function F.read(k) task.wait() return copy(F.db[k]) end
function F.update(k,fn) task.wait() local v=fn(copy(F.db[k])) if v~=nil then F.db[k]=copy(v) end return copy(v) end
return F]]
fk.Parent=root
local out={}
local function run()
 local M,D,S,F=require(eco),require(dev),require(sav),require(fk)
 local P=require(fac.Profiles)
 local R=D.rules(M)
 local function check(name,ok) assert(ok,name) table.insert(out,"ok "..name) end
 -- Same text for the same content, whatever the order in memory is.
 local function flat(v)
  if type(v)~="table" then return tostring(v) end
  local list={}
  for k,x in v do table.insert(list,tostring(k).."="..flat(x)) end
  table.sort(list)
  return "{"..table.concat(list,",").."}"
 end
 local function encode(d) return flat(M.pack(d)) end
 local function reload(d)
  local r=P.load(d.profile.ownerUserId,function() return http:JSONDecode(http:JSONEncode(M.pack(d))) end)
  assert(r.ok,r.code)
  return assert(M.unpack(r.data,0),"unpack")
 end
 local function count(t) local n=0 for _ in t do n+=1 end return n end
 local function extras(d) local n=0 for id in M.optional do if d.built[id] then n+=1 end end return n end
 -- After every cheat: loads again with the same money, buildings, stock and goods, and the revision went up.
 local function cheat(d,name,...)
  local revision=d.profile.revision
  local result,why=R.apply(d,name,0,...)
  assert(result,name.." "..tostring(why))
  assert(d.profile.revision>revision,name.." revision")
  local new=reload(d)
  assert(new.profile.money==d.profile.money and count(new.built)==count(d.built) and new.count==d.count and d.count==count(d.built)-extras(d),name.." built")
  assert(count(new.stock)==count(d.stock) and count(new.profile.batches)==count(d.profile.batches) and M.legacy(new).run==M.legacy(d).run,name.." goods")
  return result
 end
 local function refused(d,why,name,...)
  local before=encode(d)
  local result,reason=R.apply(d,name,0,...)
  assert(not result and reason==why,name.." "..tostring(reason))
  assert(encode(d)==before,name.." changed something")
 end

 -- Money and gems.
 local d=M.new(7)
 for _,n in {1e3,1e4,1e5,1e6} do local had=d.profile.money cheat(d,"Money",n) assert(d.profile.money==had+n) end
 d.profile.money=1e12 cheat(d,"Money",1e6) check("money has an end",d.profile.money==1e12)
 cheat(d,"Money",0) check("money to nothing",d.profile.money==0)
 cheat(d,"Gems",100) cheat(d,"Gems",10) check("gems",M.legacy(d).gems==110) cheat(d,"Gems",0) check("gems to nothing",M.legacy(d).gems==0)
 -- One pad after the other, free, until nothing is left.
 d=M.new(7)
 local first=cheat(d,"Next")
 check("starter kit first",first.built[1]=="Starter" and d.started and d.progress.guide==1)
 local n=0
 while R.apply(d,"Next",0) do n+=1 reload(d) assert(n<200) end
 -- The extra shelves can be bought as well, a run does not need them.
 local extra=0 for id in M.optional do if d.built[id] then extra+=1 end end
 check("all pads of the run, money and office untouched",n-extra==M.totalOf(d) and extra==2 and d.count==n-extra and d.profile.money==100 and d.progress.stats==nil)
 refused(d,"AllBuilt","Next")
 -- Every stage, from an empty site and one after the other.
 local chain=M.new(7)
 for run=0,5 do
  for _,s in {M.new(7),chain} do
   local r=cheat(s,"Build",run)
   assert(M.legacy(s).run==run and s.count==M.totalOf(s) and #r.built>0 and s.progress.guide~=1)
   local seen={}
   for _,id in r.built do assert(not seen[id]) seen[id]=true end
  end
 end
 check("every stage is complete",chain.count==count(M.prices)-count(M.optional))
 local high=M.new(7) cheat(high,"Run",5) cheat(high,"Build",0)
 check("lower stage in a high run builds only that stage",M.legacy(high).run==5 and high.count==M.total and not high.built.H2Base)
 d=M.new(7) cheat(d,"Vehicles")
 check("all vehicles with what they need",d.built.Pickup and d.built.Van and d.built.Truck and d.built.TruckBig and d.built.H2Roof and not d.built.H3Base and M.legacy(d).run==2)
 -- Goods: every kind in every step at every place, for small and full stages.
 local steps={"Wood","Cut","Sanded","Raw","Painted","Packed","Luxury"}
 local names={Wood="Holzpaket",Cut=1,Sanded=2,Raw=3,Painted=4,Packed=5}
 for _,run in {0,2,5} do
  d=M.new(7) cheat(d,"Build",run)
  for _,vehicle in M.vehicles do
   if vehicle~="Quad" and not d.built[vehicle] then continue end
   d.vehicle=vehicle
   for kind,list in {Stool=M.order,Chair=M.chairs,Table=M.auto,Closet=M.closet,Sofa=M.sofa,Vitrine=M.vitrine,Bed=M.bed,Dresser=M.dresser} do
    for _,step in steps do
     local want=if step=="Wood" then "Holzpaket" elseif step=="Luxury" then M.luxuryOf[kind] else M.stations[list[names[step]]].to
     for _,place in {"Hand","Rack","Shelf","KShelf"} do
      if place~="Rack" and vehicle~="Quad" then continue end
      if place=="KShelf" and not d.built.KShelf then refused(d,"NoPlace","Fill",place,kind,step) continue end
      if place=="KShelf" and step~="Packed" and step~="Luxury" then refused(d,"OnlyPacked","Fill",place,kind,step) continue end
      if not want then refused(d,"NoLuxury","Fill",place,kind,step) continue end
      if M.used(d,place)>0 then cheat(d,"Empty",place) end
      cheat(d,"Fill",place,kind,step)
      assert(M.used(d,place)==M.capacity(d,place),"full")
      for _,slot in M.slots(d,place) do local b=M.at(d,slot) assert(not b or M.stage(b)==want,"stage "..want) end
      refused(d,"Full","Fill",place,kind,step)
      cheat(d,"Empty",place)
      assert(M.used(d,place)==0)
      refused(d,"Nothing","Empty",place)
     end
    end
   end
  end
 end
 check("goods in every place",true)
 d=M.new(7) refused(d,"NoKit","Fill","Hand","Stool","Wood")
 cheat(d,"Next") cheat(d,"Empty","Hand") refused(d,"NoPlace","Fill","Shelf","Stool","Wood")
 d.profile.money=1000 assert(M.act(d,7,"NormalHand",0)) cheat(d,"Fill","Hand","Chair","Packed")
 check("tops up a half full hand",M.used(d,"Hand")==2 and count(d.profile.batches)==2)
 -- What a customer has chosen stays on the shelf.
 cheat(d,"Build",4) cheat(d,"Fill","KShelf","Bed","Packed") d.reserved.BettKarton=2 cheat(d,"Empty","KShelf")
 check("reserved furniture stays",M.used(d,"KShelf")==2)
 cheat(d,"Supplies")
 for id,fill in M.fills do assert(d.stock[id]==(if d.built[fill.part] then fill.limit else nil)) end
 refused(d,"Stocked","Supplies") check("supplies",true)
 -- The factory still works with everything in it.
 cheat(d,"Empty","Hand") cheat(d,"Fill","Hand","Stool","Wood") assert(M.act(d,7,"FeedPut",0))
 for t=1,400 do M.line(d,t) end reload(d)
 check("line runs on",M.used(d,"PalletOut")>0)
 -- Tutorial, goals, restarts.
 d=M.new(7) cheat(d,"Guide","Finish") check("tutorial finished",d.started and d.progress.guide==6) refused(d,"NoGuide","Guide","Finish")
 cheat(d,"Build",3) cheat(d,"Gems",100) d.stock.Paint=5 d.off=true
 check("restart of the tutorial empties the site",cheat(d,"Guide","Restart").wipe and not d.started and d.count==0 and d.off==nil and next(d.stock)==nil and M.legacy(d).run==0 and M.legacy(d).gems==100)
 assert(M.act(d,7,"Starter",0)) check("tutorial runs again",d.progress.guide==1 and select(2,M.lesson(d)))
 for run=0,5 do
  d=M.new(7) cheat(d,"Build",run) cheat(d,"Goals")
  local need=M.runs[run]
  if need then
   d.profile.money=need.money
   assert(M.restart(d).ready and M.rebirth(d,7,run),"restart "..run)
  end
  if run>0 and not need then for _,span in {"Day","Week"} do for i=1,3 do assert(M.act(d,7,"Claim"..span..i,0)) end end end
  reload(d)
 end
 check("goals open the restart and the rewards",true)
 for from=0,5 do
  for to=0,5 do
   d=M.new(7) cheat(d,"Build",from)
   if to==from then refused(d,"Same","Run",to) continue end
   local r=cheat(d,"Run",to)
   assert(M.legacy(d).run==to and (r.wipe==true)==(to<from) and (d.count==0)==(to<from))
  end
 end
 check("restarts up and down",true)
 -- Nothing big while the owner works, and a broken result is taken back.
 d=M.new(7) cheat(d,"Next") assert(M.act(d,7,"Saw",0))
 for _,row in {{"Next"},{"Build",5},{"Vehicles"},{"Guide","Restart"},{"Run",3}} do refused(d,"Busy",table.unpack(row)) end
 R.acts.Bad={run=function(s) s.built.H4Roof=true s.profile.money=5 s.progress.guide=3 return {} end}
 R.acts.Worse={run=function(s) s.stock.Paint=9 s.vehicle="Van" error("test") end}
 refused(d,"Broken","Bad") refused(d,"Broken","Worse")
 check("broken cheats are taken back",d.vehicle=="Quad" and not d.built.H4Roof)

 -- Server: a stranger, bad arguments, rate, test mode, rankings.
 local OWNER,GUEST=7,8
 local function server(studio,kind)
  local w={sent={},ranks={},built={},cleared=0,sessions={},joined=nil}
  local remotes=Instance.new("Folder")
  local services={RunService={IsStudio=function() return studio end},ReplicatedStorage=remotes,StarterPlayer={CharacterWalkSpeed=16}}
  w.players={}
  services.Players={PlayerAdded={Connect=function(_,fn) w.joined=fn end},GetPlayers=function() return w.players end}
  local Ranks={write=function(p,scores) table.insert(w.ranks,p.UserId) end}
  w.Ranks=Ranks
  -- The remote is replaced by a table, so that the test can call it as any player.
  w.event={}
  w.game={CreatorType={Name=kind or "User"},CreatorId=OWNER,GetService=function(_,name) return services[name] end}
  w.o={game=w.game,sessions=w.sessions,M=M,V={},Ranks=Ranks,sync=function() end,construct=function(_,id) table.insert(w.built,id) end,
   clearPlot=function() w.cleared+=1 end,pos=function() return {Position=0} end,world={}}
  w.remotes=remotes
  return w
 end
 local made
 local fake={new=function(class)
  assert(class=="RemoteEvent")
  made={sent={},OnServerEvent={Connect=function(_,fn) made.call=fn end},FireClient=function(_,p,m) table.insert(made.sent,{p,m}) end}
  return made
 end}
 local own=Instance.new("ModuleScript") own.Name="DevServer"
 own.Source=swap(dev.Source,"local D={}","local D={}\nlocal Instance=require(script.Parent.Remote).new()") own.Parent=root
 local rem=Instance.new("ModuleScript") rem.Name="Remote" rem.Source="local R={} function R.new() return R end return R" rem.Parent=root
 require(rem).new=function() return fake end
 local Server=require(own)
 local function person(id) return {UserId=id,CharacterAdded={Connect=function() end}} end
 local function join(w,p,data,save)
  local s={player=p,owner=p.UserId,data=data,save=save or {read=function() return M.pack(data) end,done=false,closing=false,saved=0},transfer=0,rigs={}}
  w.sessions[p]=s
  table.insert(w.players,p)
  if w.joined then w.joined(p) end
  return s
 end
 local function call(p,...) task.wait(.21) local n=#made.sent made.call(p,...) return if #made.sent>n then made.sent[#made.sent][2] else nil end
 made=nil
 local w=server(false) Server.open(w.o)
 local guest,owner=person(GUEST),person(OWNER)
 local gs=join(w,guest,M.new(GUEST))
 check("no remote without the owner",made==nil)
 local s=join(w,owner,M.new(OWNER))
 check("remote with the owner",made~=nil and made.Name=="WMDev")
 local before,mine=encode(gs.data),encode(s.data)
 for _,row in {{"Open"},{"Money",1e6},{"Build",5},{"Test",false},{"Double",true},{"Walk",4},{"Run",5}} do assert(call(guest,table.unpack(row))==nil) end
 check("a stranger gets nothing and no answer",encode(gs.data)==before and encode(s.data)==mine and gs.data.double==nil)
 local nan=0/0
 for _,row in {{},{5},{{}},{"Nope"},{"check"},{"Money"},{"Money",5},{"Money",-1e3},{"Money",nan},{"Money",math.huge},{"Money","1000"},{"Money",{}},{"Gems",1},{"Build"},{"Build",6},{"Build",-1},{"Build",1.5},{"Build",nan},{"Build","5"},
  {"Fill"},{"Fill","Store","Stool","Wood"},{"Fill","Hand","Nope","Wood"},{"Fill","Hand","Stool","Nope"},{"Fill",{},{},{}},{"Fill","Hand",1,2},{"Empty"},{"Empty","TruckBig"},{"Guide"},{"Guide","x"},{"Run",9},{"Run",nan},
  {"Test"},{"Test",1},{"Walk",3},{"Walk",nan},{"Fast",100},{"Go"},{"Go","Nope"},{"Go",{}},{"Double"},{"Order",1}} do
  assert(call(owner,table.unpack(row))==nil,"bad argument "..tostring(row[1]).." "..tostring(row[2]))
 end
 check("bad arguments change nothing",encode(s.data)==mine)
 task.wait(.21) local sent=#made.sent
 for _=1,10 do made.call(owner,"Money",1e3) end
 check("too fast counts once",#made.sent==sent+1 and s.data.profile.money==1100)
 local r=call(owner,"Build",0)
 -- The starter kit and the two extra shelves of the first hall come on top.
 check("builds in the world",r.good and #w.built==M.total+3 and s.transfer==2 and #w.players==2 and encode(gs.data)==before)
 call(owner,"Run",1) r=call(owner,"Run",0) check("clears the world",w.cleared==1 and r.run==0)
 w.Ranks.write(owner,{}) w.Ranks.write(guest,{})
 check("the creator is never ranked, others are",#w.ranks==1 and w.ranks[1]==GUEST)
 -- A group: its owner has rank 255, members and other ranks get nothing. OWNER is the id of the group here.
 local function ranked(id,rank) local p=person(id) p.GetRankInGroup=function(_,group) return if group==OWNER then rank else 0 end return p end
 local member,boss=ranked(OWNER,254),ranked(GUEST,255)
 made=nil w=server(false,"Group") Server.open(w.o) join(w,member,M.new(OWNER)) join(w,person(OWNER),M.new(OWNER))
 check("no member of a group, no failed answer",made==nil)
 join(w,boss,M.new(GUEST))
 check("the owner of a group",made~=nil and call(boss,"Walk",2).walk==2 and call(member,"Walk",2)==nil)
 w.Ranks.write(boss,{}) w.Ranks.write(member,{})
 check("the owner of a group is never ranked",#w.ranks==1 and w.ranks[1]==OWNER)
 w=server(true) Server.open(w.o)
 s=join(w,guest,M.new(GUEST)) w.Ranks.write(guest,{})
 check("everybody in Studio",#w.ranks==1 and call(guest,"Walk",2).walk==2)
 call(guest,"Money",1e3) w.Ranks.write(guest,{}) check("no ranking after a cheat",#w.ranks==1)

 -- Test mode with the real save loop.
 local function visit()
  made=nil
  local w=server(false) Server.open(w.o)
  local save=assert(S.open(OWNER,function() return M.pack(M.new(OWNER)) end,function() return true end))
  local data=assert(M.unpack(save.data,0))
  save.read=function() return M.pack(data) end
  local lost
  save.lost=function(code) lost=code end
  save.start()
  return join(w,owner,data,save),function() w.sessions[owner]=nil save.close() assert(not lost,lost) end,function() return lost end,w
 end
 local s,leave,lost,w=visit()
 assert(M.act(s.data,7,"Starter",0)) s.data.profile.money=777 s.data.profile.revision+=1
 call(owner,"Open") call(owner,"Walk",2)
 assert(M.act(s.data,7,"SkipGuide",0))
 leave()
 s,leave,lost,w=visit()
 check("without a cheat everything is saved, test mode or not",s.data.started and s.data.profile.money==777 and s.data.progress.guide==0)
 -- Time of a big order passes without a new revision. The frozen state must still be accepted.
 s.data.progress.shop={boost=500} s.data.profile.revision+=1
 task.wait(.6) M.boostStep(s.data,1)
 r=call(owner,"Money",1e6)
 check("first cheat freezes",r.at~=nil and r.test and s.data.profile.money==1000777)
 call(owner,"Build",5) call(owner,"Gems",100)
 r=call(owner,"Double",true) check("premium test doubles",r.double and s.data.double and M.surplus(s.data)==2)
 r=call(owner,"Order",true) check("big order test",r.order and M.boost(s.data)==1399 and s.data.progress.shop.receipts==nil)
 -- A real purchase now: in the running session, but never confirmed.
 M.grant(s.data,"MoneySmall","real")
 local revision=s.data.profile.revision
 task.wait(4)
 check("lease lives on, purchase stays unconfirmed",not lost() and not s.save.done and s.save.saved<revision and F.db.Player_7.data.state.money==777)
 leave()
 check("purchase was not confirmed at the end",s.save.saved<revision)
 s,leave,lost,w=visit()
 check("leaving brings the state back",s.data.profile.money==777 and s.data.count==0 and M.legacy(s.data).run==0 and M.legacy(s.data).gems==0 and s.data.progress.shop.receipts==nil and M.boost(s.data)==499 and not s.data.double)
 check("the purchase comes again and counts",M.grant(s.data,"MoneySmall","real")=="new")
 s.data.profile.money=777
 -- Off: cheats stay. Premium does not.
 call(owner,"Money",1e3) call(owner,"Double",true) call(owner,"Order",true)
 r=call(owner,"Test",false)
 check("off ends the premium test",not r.test and r.at==nil and not r.double and not r.order and not s.data.double and M.boost(s.data)==499)
 check("premium only in test mode",not call(owner,"Double",true).good and not call(owner,"Order",true).good and M.surplus(s.data)==1)
 call(owner,"Build",2)
 leave()
 s,leave,lost,w=visit()
 check("off keeps the cheats",s.data.profile.money==1777 and s.data.built.H2Roof and M.legacy(s.data).run==2)
 -- A sale during the premium test leaves no trace of a purchase.
 local shop=flat(s.data.progress.shop or {})
 call(owner,"Fill","Rack","Sofa","Packed") call(owner,"Double",true) call(owner,"Order",true)
 assert(M.act(s.data,OWNER,"Dealer",0)) assert(M.bought(s.data)>250,"no surplus")
 call(owner,"Test",false)
 check("no purchase record from the test",flat(reload(s.data).progress.shop or {})==shop)
 s.data.profile.money=1777
 -- Off without a cheat, on again: the switch itself takes the snapshot.
 call(owner,"Test",false) call(owner,"Money",1e4)
 r=call(owner,"Test",true) check("on freezes at once",r.test and r.at~=nil)
 call(owner,"Money",0)
 leave()
 s,leave=visit()
 check("back to the moment of the switch",s.data.profile.money==11777)
 -- Machines run faster by their waiting times only.
 local due=time()+100
 s.data.due.X=due
 call(owner,"Fast",20) task.wait(.5)
 check("machines run faster",due-s.data.due.X>5 and due-s.data.due.X<25)
 call(owner,"Fast",1) task.wait(.3) due=s.data.due.X task.wait(.3)
 check("and at their own speed again",s.data.due.X==due)
 s.save.closing=true check("no cheat while closing",not call(owner,"Money",1e3).good)
 leave()
end
local ok,why=xpcall(run,function(e) return tostring(e).."\n"..debug.traceback() end)
root:Destroy()
return (if ok then "PASS " else "FAIL "..tostring(why).."\n")..#out.."\n"..table.concat(out,"\n")

-- Studio Edit. F9 without the world and without Robux: what a purchase does, what a sale pays with it, saving, and the receipts
-- with a storage that answers, fails or comes late.
assert(game:GetService("RunService"):IsStudio() and not game:GetService("RunService"):IsRunning())
local root=Instance.new("Folder") root.Name="PremiumTest" root.Parent=game.ServerStorage
local fac=game.ServerScriptService.Factory:Clone() fac.Parent=root
local eco=game.ServerScriptService.WM02Game.Economy:Clone()
local rec=game.ServerScriptService.WM02Game.Receipts:Clone()
local function swap(src,a,b)
 local i,j=src:find(a,1,true) assert(i,a)
 return src:sub(1,i-1)..b..src:sub(j+1)
end
eco.Source=swap(eco.Source,"game.ServerScriptService.Factory.State","script.Parent.Factory.State") eco.Parent=root
local src=swap(rec.Source,'game:GetService("MarketplaceService")','require(script.Parent.Fake).market')
src=swap(src,'game:GetService("Players")','require(script.Parent.Fake).players')
src=swap(src,'require(game.ReplicatedFirst.WMPremium)','require(script.Parent.Fake).list')
src=swap(src,'Enum.ProductPurchaseDecision.NotProcessedYet,Enum.ProductPurchaseDecision.PurchaseGranted','"LATER","DONE"')
src=swap(src,'task.spawn(function()\n  while true do','local _=(function()\n  while false do')
rec.Source=src rec.Parent=root
local fk=Instance.new("ModuleScript") fk.Name="Fake"
fk.Source=[[local F={here={}}
F.players={GetPlayerByUserId=function(_,id) return F.here[id] end}
F.market={UserOwnsGamePassAsync=function() return F.pass==true end,PromptGamePassPurchaseFinished={Connect=function(_,fn) F.finished=fn end}}
local names={[2]="BigOrder",[3]="MoneySmall",[4]="MoneyMedium",[5]="MoneyLarge"}
F.list={product=function(id) return names[id] end,id=function(n) return if n=="Double" then 1 else table.find(names,n) end,testing=function() return false end,any=function() return true end,products={}}
return F]]
fk.Parent=root
local out={}
local function run()
 local M,F=require(eco),require(fk)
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
 local function start()
  local s=M.new(7) act(s,"Starter") act(s,"SkipGuide")
  return s
 end
 -- One pack of boards, sold. dear: with the pass and a big order.
 local function sell(dear,raw)
  local s=start()
  s.profile.batches={} s.profile.money=1000
  if dear then s.double=true M.grant(s,"BigOrder","x") end
  act(s,"NormalHand") act(s,"Saw") act(s,"Finish",99)
  -- Uncut wood is only taken back while boards are waiting at the bench.
  if raw then act(s,"NormalHand") else act(s,"Collect") end
  act(s,"Stow")
  local before=s.profile.money
  local paid=act(s,"Dealer")
  check("paid is what comes in",s.profile.money-before==paid)
  return paid,s
 end
 local plain,one=sell(false)
 local three,two=sell(true)
 check("pass and big order pay three times",plain>0 and three==3*plain)
 check("rankings see the normal price",M.scores(one).Revenue==M.scores(two).Revenue and M.scores(one).Wealth==M.scores(two).Wealth)
 check("raw wood brings no extra",(sell(true,true))==(sell(false,true)))
 local s=start()
 local old=reload(s)
 check("no field before a purchase",old.progress.shop==nil and M.surplus(old)==0)
 local rich=M.scores(s).Wealth
 local kind,sum=M.grant(s,"MoneySmall","a")
 check("first bundle",kind=="new" and sum==250 and M.scores(s).Wealth==rich)
 local money,revision=s.profile.money,s.profile.revision
 check("same number twice",M.grant(s,"MoneySmall","a")=="again" and s.profile.money==money and s.profile.revision==revision)
 check("unknown goods",M.grant(s,"Nope","b")==nil and M.grant(s,"MoneySmall","")==nil and M.grant(s,"MoneySmall",("x"):rep(65))==nil)
 M.grant(s,"BigOrder","c") M.grant(s,"BigOrder","d")
 check("two orders add up",M.boost(s)==1800)
 check("time passes",M.boostStep(s,1) and M.boost(s)==1799)
 s=reload(s)
 check("after loading",M.boost(s)==1799 and #s.progress.shop.receipts==3 and M.bought(s)==250 and M.grant(s,"MoneySmall","a")=="again")
 M.boostStep(s,1799)
 check("order over",M.boost(s)==0 and s.progress.shop.boost==nil and not M.boostStep(s,1))
 for i=1,130 do M.grant(s,"BigOrder","n"..i) end
 s=reload(s)
 check("list stays short",#s.progress.shop.receipts==100 and M.grant(s,"BigOrder","n130")=="again")
 -- Restart: bought money goes, receipts and time stay. The last run has a price for the bundles, too.
 for run=0,5 do
  s.progress.rebirth={run=run,gems=0,perks={},goals={}}
  local want=({[0]=2500,20000,100000,400000,1500000,1500000})[run]
  check("bundles of run "..run,M.bundle(s,"MoneyLarge")==want and M.bundle(s,"MoneySmall")==want/10)
 end
 for _,bad in {{receipts="x"},{receipts={1}},{receipts={a="b"}},{boost=0},{boost=1.5},{extra=-1},{other=1}} do
  local e=http:JSONDecode(http:JSONEncode(M.pack(s))) e.progress.shop=bad
  check("damaged field refused",not P.load(7,function() return e end).ok)
 end
 -- Receipts.
 local sessions,said={},{}
 local R=require(rec).open({sessions=sessions,M=M,sync=function() end,say=function(_,key) table.insert(said,key) end})
 local p={Parent=F.players,UserId=7,SetAttribute=function() end}
 local function open() local x={player=p,owner=7,data=start(),save={saved=0,done=false}} x.save.saved=x.data.profile.revision sessions[p]=x return x end
 local function later(info) local answer={} task.spawn(function() answer[1]=R.deliver(info) end) return answer end
 local function info(id,number) return {PlayerId=7,ProductId=id,PurchaseId=number} end
 check("buyer not here",R.deliver(info(3,"q"))=="LATER")
 F.here[7]=p
 local early=later(info(3,"r1"))
 task.wait(.6)
 check("waits for the save",early[1]==nil)
 local x=open() local had=x.data.profile.money
 task.wait(.6)
 check("goods are there, not confirmed yet",x.data.profile.money==had+250 and early[1]==nil)
 local twin=later(info(3,"r1"))
 x.save.saved=x.data.profile.revision
 task.wait(.4)
 check("confirmed after saving, twin pays nothing",early[1]=="DONE" and twin[1]=="DONE" and x.data.profile.money==had+250 and #said==1)
 check("unknown product",R.deliver(info(99,"r2"))=="LATER" and x.data.profile.money==had+250)
 local lost=later(info(2,"r3"))
 x.save.done=true
 task.wait(.4)
 check("saving failed, not confirmed",lost[1]=="LATER")
 check("closed save takes nothing",R.deliver(info(3,"r4"))=="LATER" and x.data.profile.money==had+250)
 -- Leaving right after the purchase: the closing save still counts.
 x=open()
 local gone=later(info(3,"r5"))
 p.Parent=nil sessions[p]=nil
 x.save.saved=x.data.profile.revision x.save.done=true
 task.wait(.4)
 check("left while saving",gone[1]=="DONE")
 p.Parent=F.players F.pass=true
 x=open() R.join(x) task.wait(.1)
 check("pass on joining",x.data.double==true)
 x=open() F.finished(p,1,false) check("cancelled window",not x.data.double)
 F.finished(p,1,true) check("pass bought now",x.data.double==true)
end
local ok,why=pcall(run)
root:Destroy()
return (if ok then "PASS " else "FAIL "..tostring(why).."\n")..#out.."\n"..table.concat(out,"\n")

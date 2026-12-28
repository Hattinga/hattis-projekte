-- Edit mode. Read only. Exercise legacy progress, all supported locales and fallback.
assert(game.PlaceId==79033653140107 and not game:GetService("RunService"):IsRunning())
local L=require(game.ReplicatedFirst.WMText)
local P=require(game.ServerScriptService.Factory.Profiles)
local M=require(game.ServerScriptService.WM02Game.Economy)
local catalog=game.ReplicatedFirst.WMText:Clone()
catalog.Source=catalog.Source:gsub('language={"Language","Sprache"', 'language={"Language",nil',1)
assert(L.text("de","language")=="Sprache")
local partial=require(catalog)
catalog:Destroy()
assert(partial.text("de","language")=="Language")
local data=M.pack(M.new(7))
local function valid() return P.load(7,function() return data end).ok end
assert(valid() and data.progress.language==nil)
assert(L.detect("pt-BR")=="pt" and L.detect("de-AT")=="de")
assert(L.detect("ja-JP")=="en" and L.text("xx","Starter")=="Starter kit")
for _,id in L.codes do
 data.progress.language=id
 assert(valid(),id)
 assert(L.text(id,"language")~="language")
 -- An unknown name comes back as its key, like SofaSaw or Dock1.
 for key in M.prices do local text=L.text(id,key) assert(#text>0 and not text:find("%l%u") and not text:find("%a%d"),id.." "..key.." "..text) end
 for _,key in {"targets","targetDay","targetWeek","targetsLater","targetsold","targetproduced","targetrevenue","targetDone","ranks","rankWealth","rankRevenue","rankProduced","rankYou","rankEmpty","autoWood","autoSet","autoLeast","autoOff","autoEnough","autoCash","autoNow","autoSaved"} do assert(L.text(id,key)~=key,key) end
 for _,key in {"taskDealer","taskMarket","taskHome","taskLoadKey","taskLoadTouch","taskLoadPad","taskHere","whyKit","whyBuild","whyDealer","whyBuy","whySupply","whyHome","whyAfford","whyNear","whyParkSell","whyParkBuy","whyOff","whySaw","whyRefine","whyPack","whyWait","whyTake","whyLoad","whySell"} do assert(L.text(id,key)~=key,key) end
 for key in M.takes do assert(L.text(id,key)~=key,key) end
end
data.progress.language="XX"
assert(not valid())
data.progress.language={}
assert(not valid())
return "PASS · "..#L.codes.." languages, legacy, fallback and malformed settings"

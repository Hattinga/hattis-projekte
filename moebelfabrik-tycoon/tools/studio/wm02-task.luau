-- WM02Hud.Task: what the task card of the tutorial says. Pure logic, so wm02-test-task.luau can check every case.
-- In: hint (of WM02Guide), goal, what (picture of the goal), dest, near (short trip in the yard), input (Key, Touch, Pad).
-- Out: text key of the task, text key of the reason, and the kind of place the arrow leads to.
local T={}
local PLAIN={
 hintOff={"hintOff","whyOff"},
 hintSaw={"hintSaw","whySaw","station"},hintSand={"hintSand","whyRefine","station"},hintAssemble={"hintAssemble","whyRefine","station"},
 hintPaint={"hintPaint","whyRefine","station"},hintPack={"hintPack","whyPack","station"},
 hintWait={"hintWait","whyWait","station"},hintBoards={"hintBoards","whyTake","station"},hintTake={"hintTake","whyTake","station"},
 hintFill={"hintFill","whySupply","station"},hintSupply={"hintSupply","whySupply","shop"},hintBuy={"hintBuy","whyBuy","shop"},
 hintSell={"hintSell","whySell","shop"},hintLoadCar={"hintLoadCar","whyLoad","vehicle"},
}
local DRIVE={Dealer={"taskDealer","whyDealer"},Market={"taskMarket","whyBuy"}}
function T.of(s)
 local hint,goal=s.hint,s.goal
 if goal=="getKit" then return "hintPad","whyKit","pad" end
 -- The reason of a pad is what stands there afterwards. The card adds name and price.
 if hint=="hintPad" then return "hintPad",if goal=="buildNext" then "whyBuild" else nil,"pad" end
 if hint=="hintLoad" then return "taskLoad"..(s.input or "Key"),"whyLoad","vehicle" end
 local drive=DRIVE[s.dest]
 local why=if drive then (if goal=="buySupply" then "whySupply" else drive[2]) elseif goal=="buildNext" then "whyAfford" else "whyHome"
 if hint=="hintRide" or hint=="hintRideCar" then
  return hint,if not drive and s.near then "whyNear" else why,"vehicle"
 end
 if hint=="hintDrive" then return if drive then drive[1] else "taskHome",why,if drive then "shop" else "home" end
 if hint=="hintPark" then return "hintPark",if s.dest=="Dealer" then "whyParkSell" else "whyParkBuy","shop" end
 local row=PLAIN[hint]
 if row then return row[1],row[2],row[3] end
 -- Nothing known: the card falls back to the goal of the server.
 return nil,nil,nil
end
return table.freeze(T)

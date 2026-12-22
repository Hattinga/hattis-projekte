-- Studio Edit, replay the displayed direction in 2 m steps without simulating vehicle physics.
assert(game:GetService("RunService"):IsStudio() and not game:GetService("RunService"):IsRunning())
local w=workspace.WerkstueckWM02
local nav=game.StarterPlayer.StarterPlayerScripts.WM02Hud.Navigation:Clone()
local route=require(nav)
local results={}
for _,name in {"West","Heide","Au","Hang","Muehle","Sued"} do
 for _,dest in {"Market","Dealer"} do
  for _,back in {false,true} do
   local bay=w[dest]:GetAttribute("Bay2")
   local home=w[name]:GetPivot():PointToWorldSpace(Vector3.new(-19,0,15)/.28)
   local pos=if back then bay else home
   local goal=if back then home else bay
   local steps=0
   while steps<520 do
    local v,d=route(pos,if back then name else dest,goal)
    if d<4 then break end
    local diff=(v-pos)*Vector3.new(1,0,1)
    if diff.Magnitude<.01 then break end
    pos+=diff.Unit*2/.28
    steps+=1
   end
   local delta=((goal-pos)*Vector3.new(1,0,1)).Magnitude*.28
   results[(if back then "return" else "to")..name..dest]=if delta<4 then steps*2 else "stuck "..tostring(pos)
  end
 end
end
nav:Destroy()
return results

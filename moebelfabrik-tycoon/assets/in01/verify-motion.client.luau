local model=workspace.WerkstueckIN01
local function part(n) return assert(model:FindFirstChild(n,true),n) end
local ram=part("Join2Tool_Nickel")
local saw=part("Cut0Tool_Nickel")
local hose=part("Join2Flex1_Air")
local top=hose.Position.Y+hose.Size.Y/2
local maxErr,hi,lo,xh,xl=0,-1e6,1e6,-1e6,1e6
local seconds,frames,worst=0,0,0
while seconds<2.1 do
 local dt=game:GetService("RunService").RenderStepped:Wait()
 seconds+=dt frames+=1 worst=math.max(worst,dt)
 hi=math.max(hi,ram.Position.Y) lo=math.min(lo,ram.Position.Y)
 xh=math.max(xh,saw.Position.X) xl=math.min(xl,saw.Position.X)
 maxErr=math.max(maxErr,math.abs(top-hose.Position.Y-hose.Size.Y/2))
end
return {liftMm=(hi-lo)*280,sawMm=(xh-xl)*280,upperMm=maxErr*280,frames=frames,fps=frames/seconds,worstMs=worst*1000}

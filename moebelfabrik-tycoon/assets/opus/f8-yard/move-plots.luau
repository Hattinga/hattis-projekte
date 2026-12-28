-- F8: moves the origin of the six plots (metres to the north of the plot). Checks everything first, runs only once.
local by={West=10,Heide=1,Hang=10,Au=10,Muehle=10,Sued=-4}
local old={West={3953.571,-407.143},Heide={4485.714,-732.143},Hang={5114.286,-539.286},Au={3560.714,610.714},Muehle={4439.286,507.143},Sued={5392.857,296.429}}
local world=workspace.WerkstueckWM02 local T=game.ServerStorage.WM02Templates
for n,at in old do local p=world[n]:GetPivot().Position assert(math.abs(p.X-at[1])<.1 and math.abs(p.Z-at[2])<.1,n.." moved already") assert(T[n],n) end
local o={}
for n,d in by do
 local plot=world[n] local from=plot:GetPivot()
 local step=from:VectorToWorldSpace(Vector3.new(0,0,-d/.28))
 plot:PivotTo(from+step)
 local k=0 for _,m in T[n]:GetDescendants() do if m:IsA("BasePart") then m.CFrame+=step k+=1 end end
 table.insert(o,n.." "..tostring(plot:GetPivot().Position).." "..k)
end return table.concat(o,"\n")

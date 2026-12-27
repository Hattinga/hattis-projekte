-- WM-02 Studio integration. Progress is saved to a separate test store (SYS-01).
local run=game:GetService("RunService")
if game.PlaceId~=79033653140107 or not workspace:GetAttribute("WM02Active") then return end
local players=game:GetService("Players")
local world=workspace.WerkstueckWM02
local templates=game.ServerStorage.WM02Templates
local M=require(script.Economy)
local V=require(script.Quad)
local Crew=require(script.Crew)
local Lift=require(script.Lift)
local Visitors=require(script.Visitors)
local Company=require(game.ReplicatedFirst.WMCompany)
local Save=require(script.Save)
local Yard=require(game.ReplicatedFirst.WMYard)
local Ranks=require(script.Ranks)
local sessions,joining,saves={},{},{}
local order={"West","Heide","Hang","Au","Muehle","Sued"}
local kit=game.ServerStorage.OP_Plot
-- The sun hardly reaches anything under the roofs. Only shells, yard, villa and vehicles cast shadows, machines, goods and crew do not.
local function noShadow(root) for _,o in root:GetDescendants() do if o:IsA("BasePart") then o.CastShadow=false end end end
noShadow(templates.Cargo) noShadow(templates.Lift)
local outside={Base=true,Fence=true,Yard=true,Left=true,Right=true,Back=true,Front=true,Roof=true,Gate=true,Posts=true,Plants=true,Trim=true,Skylights=true,Statue=true}
local markers={
 Starter={-12,-14},
 Base={-24,-12.3},
 Left={-36,8},
 Right={-10,2},
 Back={-23,12},
 Front={-26.5,-12.3},
 Roof={-23,8},
 Yard={12,-32},
 Lines={-26,-27},
 Posts={38,-29},
 Plants={-38.3,-26.4},
 LeftGlass={-36,11},
 RightGlass={-10,10},
 FrontGlass={-33,-12.3},
 -- In the free middle aisle. At the back wall the table line would stand on top of these pads.
 BackGlass={-26.5,-1.2},
 Safety={-7.9,-12.3},
 Trim={-24,-16},
 Lights={-23,-1.2},
 Skylights={-30,-1.2},
 Fans={-19.5,-1.2},
 Gate={-12,-6},
 Fence={-6,-30},
 Shelf={-36.4,-1.5},
 Sand={-31.95,-8.4},
 Assemble={-27.9,-8.4},
 Paint={-23.85,-8.4},
 Pack={-19.8,-8.4},
}
local line=V.line
-- Pads of the chair line stand in front of its stations, hiring pads behind the station.
for _,id in M.chairs do markers[id]={line[id].x,line[id].y-2.4} end
for _,id in M.all do markers["Hire"..id]={line[id].x+.9,line[id].y+2.1} end
markers.Shelf2={-36.4,.5}
markers.Shelf3={-37.2,-3.5} markers.Shelf4={-37.2,-3.5}
for _,id in {"Pickup","Van"} do markers[id]={V.park[id][1],-31.5} end
-- Automatic line (R1-01): pads in the aisle between the hiring pads of the chair line. The upgrade uses the same pad.
for i,id in M.auto do
 markers[id]={({-12.5,-15.4,-19.4,-27.5,-31.5})[i],6.6}
 markers[id.."2"]=markers[id]
end
markers.PalletIn={-2.6,6.9}
markers.Truck={-19.4,-30.8}
markers.TableLink={-15.7,0}
markers.Office={-10.4,1.9}
-- Second hall (R2-01). The line in there stands where the table line stands, moved by V.lines.
for id,at in {H2Base={20,17.8},H2Left={7,24},H2Right={33,24},H2Front={26,21.5},H2Back={20,36.9},H2Roof={20,27},H2Gate={15.6,21.5},H2Lights={20,23.5},
 ClosetIn={40.4,30.1},HallShelf={6.4,26},HallMore={6.4,29.6},HirePorter={7.6,28},PorterJack={7.6,28},WoodRack={38.85,23.5},Lift={38.75,25.2},TruckBig={37.9,29.3},Office2={-10.4,1.9}} do markers[id]=at end
-- Third hall, central storage and docks (R3-01).
for id,at in {H3Base={-23,17.8},H3Left={-36,24},H3Right={-10,24},H3Front={-17,21.5},H3Back={-23,36.9},H3Roof={-23,27},H3Gate={-28.25,20.6},H3Lights={-23.75,20.6},
 SofaIn={-2.6,30.1},VitrineIn={-2.6,21.3},HallShelfB={-36.6,26},HallMoreB={-36.6,29.6},HirePorterB={-35.6,28.4},PorterJackB={-35.6,28.4},Palletizer={-2.2,33.5},
 ZBase={20,-15},ZWalls={18,-20.5},ZRoof={24,-20.5},ZLights={30,-20.5},ZRack={24,-20.5},Dock1={17.5,-29.6},Dock2={30.5,-29.6},Lift2={17.5,-20.5}} do markers[id]=at end
-- Fourth hall (R4-01): the third one moved by V.hall4.
for from,to in {SofaIn="BedIn",VitrineIn="DresserIn",HallShelfB="HallShelfC",HallMoreB="HallMoreC",HirePorterB="HirePorterC",PorterJackB="PorterJackC"} do markers[to]=markers[from] end
for _,part in {"Base","Left","Right","Front","Back","Roof","Gate","Lights"} do markers["H4"..part]=markers["H3"..part] end
for _,id in {"BedIn","DresserIn","HallShelfC","HallMoreC","HirePorterC","PorterJackC","H4Base","H4Left","H4Right","H4Front","H4Back","H4Roof","H4Gate","H4Lights"} do
 markers[id]={markers[id][1]+V.hall4[1],markers[id][2]+V.hall4[2]}
end
for list,y in {[M.closet]=29.7,[M.sofa]=29.3,[M.vitrine]=20.6,[M.bed]=29.3+V.hall4[2],[M.dresser]=20.6+V.hall4[2]} do
 for _,id in list do
  markers[id]={V.auto[id][1],y}
  markers[id.."2"]=markers[id]
 end
end
-- Furniture market and orders.
for id,at in {KBase={-6,-28},KWalls={-6,-28},KRoof={-6,-30},KLights={-6,-31.4},KShelf={-8,-26.2},KTill={-1.4,-32.2},KDesk={-1.4,-28.6},HireCashier={-1.9,-35},HireHandout={-3.4,-28.4},HireStocker={-2.4,-26.2},
 OrderDesk={-9.2,.1},DriverTruck={46.4,-31.6}} do markers[id]=at end
-- Last run (R5-01): both steps of a line use pads at its machines. The villa has its own frame outside of the yard.
for _,name in M.programme do markers[name.."Max"]=markers[name.."Assemble"] markers[name.."Lux"]=markers[name.."Pack"] end
markers.AutoOrder=markers.OrderDesk
markers.Statue={-34.6,-28}
for id,at in {VBase={0,-20},VHouse={0,-.8},VGarden={4.7,-6.4},VPool={-2.9,-8.6},VCar={9.25,.6}} do markers[id]=at end
local villa={}
for _,id in M.villa do villa[id]=true end
local rows={-34.2,-32.25,-29.35,-27.4}
for i=1,8 do markers["KShow"..i]={if i%2==1 then -7.6 else -11.4,rows[(i+1)//2]} end
local solids={
 Base={{-23,2,32,26,.05,-.025}},
 Left={{-38.88,2,.29,26,5.96}},Right={{-7.12,2,.29,26,5.96}},
 Back={{-23,14.87,31.52,.32,5.96}},
 Front={{-26.63,-10.87,24.26,.35,5.96},{-8.37,-10.87,2.26,.35,5.96},{-12,-11.55,5,2.4,1.31,4.65}},
 Safety={{-14.7,-12.21,.29,.29,1.16},{-9.3,-12.21,.29,.29,1.16}},
 Roof={{-23,2,32.65,26.72,.24,5.96}},
 Shelf={{-38.3,-1.5,.7,1.7,2.15}},
 Sand={{-31.74,-5.97,1.26,.86,.94},{-32.64,-5.95,.46,.46,1.52},{-30.11,-6,1.8,.58,.74}},
 Assemble={{-27.88,-5.97,1.64,.86,.94},{-27.88,-5.62,1.62,.24,.74,.93},{-26.06,-6,1.8,.58,.74}},
 Paint={{-23.85,-5.975,1.68,1.02,.86},{-22.04,-6,1.86,.58,.74},{-23.85,-5.7885,1.44,.647,.81,.86}},
 Pack={{-19.8,-5.99,1.68,.99,.9},{-17.99,-6,1.86,.58,.74},{-19.8,-5.575,1.6,.15,.99,.9}},
 Starter={{-36,-6,1.68,.94,.9},{-34.19,-6,1.86,.58,.74}},
 Interior={{-32.4,14.3,4.6,.7,.92},{-25.5,14.28,5.5,.75,3},{-21,14.45,2.3,.55,2.12},{-15.6,14.28,3.7,.75,3},{-38.32,3.6,.7,3.2,.92},{-38.5,9.4,.55,2.3,2.12},{-7.7,6,.75,3.7,3},{-7.5,-1.2,.55,1.1,2.12},{-38.05,13.1,.9,1,2.3}}
}
for id,rows in require(script.YardSolids) do solids[id]=rows end
-- What comes along with a purchase without a pad of its own.
local along={Yard={"Extras_Staff","Extras_Works"},Fence={"Extras_Flags"},KBase={"KPath","Extras_Guest"}}
for _,id in M.chairs do
 local base=line[id].base
 solids[id]={}
 for i,row in solids[if base=="Saw" then "Starter" else base] do
  local moved=table.clone(row)
  moved[1]+=V.shift[1] moved[2]+=V.shift[2]
  solids[id][i]=moved
 end
end
solids.Shelf2={table.clone(solids.Shelf[1])}
solids.Shelf2[1][2]+=V.SHELF2
for i=3,4 do
 solids["Shelf"..i]={table.clone(solids.Shelf[1])}
 solids["Shelf"..i][1][2]+=V.shelfUnit("Shelf",i)
end
-- Automatic line, from the collision boxes in assets/opus/auto/manifest.json.
for i,id in M.auto do
 local x=-12.5-4.5*(i-1)
 solids[id]={{x,8.8,2.4,1.94,2.02}}
 if i>1 then table.insert(solids[id],{x+1.48,8.8,.55,.9,.93}) end
 if i<5 then table.insert(solids[id],{x-1.98,8.8,1.55,.9,.93}) end
end
for _,row in {{-5.13,8.8,3.46,.9,.93},{-9.28,8.8,3.84,.9,.93}} do table.insert(solids.TableSaw,row) end
for _,row in {{-32.85,8.8,3.2,.9,.93},{-34,10.5,.9,2.5,.93},{-20.9,12.2,27.1,.9,.93},{-6.39,12.2,.98,.9,.93},{-4.7,14.4,1.42,1.27,1.1}} do table.insert(solids.TablePack,row) end
solids.PalletIn={{-4.8,6.9,1.48,1.28,.3},{-5.78,7.25,.34,.32,1.22}}
solids.Office={{-7.79,1.9,.66,1.7,.78},{-8.52,1.9,.5,.5,1.05}}
solids.TableLink={{-17.37,-5.2,.66,.56,.8},{-17.63,-5.2,.08,.5,3.2},{-15.87,4.8,.66,.56,.8},{-16.13,4.8,.08,.5,3.2}}
-- From the collision boxes in assets/opus/hall2/manifest.json.
solids.H2Base={{20,29,32,20,.05,-.025}}
solids.H2Left={{4.12,29,.29,20,5.96}} solids.H2Right={{35.88,29,.29,20,5.96}}
solids.H2Back={{20,38.87,31.52,.32,5.96}}
solids.H2Front={{6.87,19.13,5.26,.35,5.96},{25.13,19.13,21.26,.35,5.96},{12,18.45,5,2.4,1.31,4.65}}
solids.H2Gate={{9.3,17.79,.29,.29,1.16},{14.7,17.79,.29,.29,1.16}}
solids.H2Roof={{20,29,32.65,20.72,.24,5.96}}
solids.HallShelf={{4.75,25,.7,3.5,2.15}}
solids.WoodRack={{37.2,23.5,1.15,3,.6},{37.2,23.5,1.42,3.24,.4,2.38},{37.2,22.07,1.15,.12,2.4},{37.2,24.93,1.15,.12,2.4},{36.58,23.5,.05,2.8,1.2,.6}}
solids.Office2={{-7.62,3.49,.62,1.02,1.44}}
-- From the collision boxes in assets/opus/hall3/manifest.json.
solids.H3Front={{-36.13,19.13,5.26,.35,5.96},{-17.87,19.13,21.26,.35,5.96},{-31,18.45,5,2.4,1.31,4.65}}
solids.H3Right={{-7.12,29,.29,20,5.96}}
solids.ZBase={{24,-20.5,26,13,.065,-.025}}
solids.ZWalls={{11.28,-13.38,.29,.29,1.16},{16.85,-13.38,.29,.29,1.16},{11.12,-20.5,.42,13,5.2},{36.88,-20.5,.42,13,5.2},{13,-26.87,4,.42,5.2},{24,-26.87,8,.42,5.2},{35,-26.87,4,.42,5.2},
 {17.5,-26.87,5,.34,1.3,3.9},{30.5,-26.87,5,.34,1.3,3.9},{26.775,-14.13,20.45,.42,5.2},{11.275,-14.13,.55,.42,5.2},{14.05,-14.23,5,.9,1.56,3.64}}
solids.ZRoof={{24,-20.5,27,14,.6,5.2}}
solids.ZRack={}
for y,back in {[-15.1]=-14.47,[-25.9]=-26.53} do
 for _,row in {{24,y,3,1.15,.14},{24,y,3,1.15,.12,1.78},{22.57,y,.12,1.15,3.3},{25.43,y,.12,1.15,3.3},{24,back,2.8,.05,3.3}} do table.insert(solids.ZRack,row) end
end
for i,x in {17.5,30.5} do
 solids["Dock"..i]={{x-2.98,-27.98,.29,.29,1.16},{x+2.98,-27.98,.29,.29,1.16},{x-2.73,-27.2,.44,.4,3.9},{x+2.73,-27.2,.44,.4,3.9},{x+3.42,-27.4,.58,.6,1.18,2.26},{x,-27.65,1.9,.3,1.8,4.18}}
end
solids.Palletizer={{-6.39,33.718,.66,2.435,.93}}
for _,y in {32.55,34.45} do
 for _,row in {{-4,y,.12,.12,3.46},{-5.62,y,.12,.12,3.46},{-4.81,y,1.5,.06,1.81}} do table.insert(solids.Palletizer,row) end
end
for _,x in {-6.75,-6.03} do for _,y in {26.06,27.14,32.56,33.16} do table.insert(solids.Palletizer,{x,y,.06,.06,3.45}) end end
-- From the collision boxes in assets/opus/market4/manifest.json.
solids.KBase={{-6,-30,16,12,.065,-.025}}
solids.KWalls={{-13.88,-30,.42,12,5.2},{1.88,-30,.42,12,5.2},{-10.61,-35.87,6.78,.42,5.2},{-1.39,-35.87,6.78,.42,5.2},{-8.25,-24.13,11.5,.42,5.2},{1.25,-24.13,1.5,.42,5.2},{-6,-35.87,2.44,.5,2.15,3.05},{-1,-24.13,3,.6,2.18,3.02}}
solids.KRoof={{-6,-30,17,13,.6,5.2}}
solids.KShelf={{-7.83,-24.7,7.9,.56,2.1}}
solids.KTill={{-.01,-33.8,.78,2.48,.98},{1.475,-33.8,.37,1.76,.94}}
solids.KDesk={{0,-29.9,.72,2.54,.93},{1.48,-29.9,.36,2.24,1.62},{0,-31.87,.64,.88,1}}
solids.OrderDesk={{-7.64,.1,.54,.84,1.38}}
for i=1,8 do solids["KShow"..i]={{if i%2==1 then -9.1 else -12.85,rows[(i+1)//2],1,1.3,.24}} end
-- Villa and statue (assets/opus/villa5), written from the manifest. The villa counts from the middle of its own land.
solids.VBase={{-1.65,-12.75,.3,.5,1.3,0},{-7.475,-12.75,11.05,.2,1.1,0},{-12.75,0,.2,26,1.1,0},{-1.65,-14.225,.3,2.45,3.45,-3},{-1.65,-16.675,.3,2.45,2.05,-3},{1.65,-12.75,.3,.5,1.3,0},{7.475,-12.75,11.05,.2,1.1,0},{12.75,0,.2,26,1.1,0},{1.65,-14.225,.3,2.45,3.45,-3},{1.65,-16.675,.3,2.45,2.05,-3},{0,12.75,26,.2,1.1,0},{0,0,26,26,3,-3},{0,-13.175,3,.35,2.8,-3},{0,-13.525,3,.35,2.6,-3},{0,-13.875,3,.35,2.4,-3},{0,-14.225,3,.35,2.2,-3},{0,-14.575,3,.35,2,-3},{0,-14.925,3,.35,1.8,-3},{0,-15.275,3,.35,1.6,-3},{0,-15.625,3,.35,1.4,-3},{0,-15.975,3,.35,1.2,-3},{0,-16.325,3,.35,1,-3},{0,-16.675,3,.35,.8,-3},{0,-17.025,3,.35,.6,-3},{0,-17.375,3,.35,.4,-3},{0,-17.725,3,.35,.2,-3},{-3.1,-11.82,.76,.76,1.35,0},{3.1,-11.82,.76,.76,1.35,0}}
solids.VHouse={{-4.5,3.12,7,.24,3.2,0},{2.8,3.12,3.6,.24,3.2,0},{-1.7,10.48,12.6,.24,3.2,0},{-7.88,6.8,.24,7.6,3.2,0},{4.48,6.8,.24,7.6,3.2,0},{0,3.12,2,.24,.64,2.56},{-1.7,6.8,12.84,7.84,.07,0},{-1.35,5.85,14.1,10.3,.3,3.2},{1,6,8.8,8,2.9,3.5},{1,5.7,10,9.6,.35,6.4},{-3.6,1.725,.4,2.55,7.15,0},{-8.05,1.05,.16,.16,3.2,0},{5.35,1.05,.16,.16,3.2,0},{-6.95,5.9,.9,2.7,.73,.07},{-5.15,5.9,.8,1.2,.36,.07},{-.2,10.18,1.8,.36,2.33,.07},{4.03,6.98,.66,5.44,.93,.07},{1.92,6.9,1.04,2.64,.94,.07},{-7.3,9.85,.5,.5,1.53,.07}}
solids.VGarden={{-12.1,0,.6,24.8,1.15,0},{0,12.1,23.58,.6,1.35,0},{12.1,-7.2,.6,10.4,1.15,0},{-7.77,-12.1,8.04,.6,.7,0},{7.77,-12.1,8.04,.6,.7,0},{-10.2,8.6,.3,.3,2,0},{-10.2,1.6,.3,.3,2,0},{10.2,-3.9,.3,.3,2,0},{4.5,-9.9,.3,.3,2,0},{2.85,-6.65,.9,3.5,.18,0},{2.85,-2.85,.9,1.7,.18,0},{7.5,-11.05,3.8,.9,.18,0},{-11.05,4.95,.9,3.3,.18,0},{7.3,-2.35,2.6,.8,.18,0},{7.5,-7,.8,.8,.48,0},{7.5,-5.81,1.7,.62,.8,0},{6.31,-7,.62,.95,.8,0},{7.5,-8.19,1.7,.62,.8,0}}
solids.VPool={{-6.2,-6.025,1.4,.95,.235,-0},{-6.2,-6.19,1.4,.62,.37,0},{-7.2,-4.4,7.8,4.2,.105,-.001},{-8,-10.8,6.2,.4,.5,0},{-8,-6.7,6.2,.4,.5,0},{-10.9,-8.75,.4,4.5,.5,0},{-5.1,-8.75,.4,4.5,.5,0},{-10.1,-4.45,.72,1.9,.3,.1},{-8.3,-4.45,.72,1.9,.3,.1},{-9.2,-3.3,.2,.2,2.6,0},{-4.05,-4.4,.74,.74,.55,0}}
solids.VCar={{9.25,6.1,5.4,7.1,.25,2.75},{9.25,9.3,5,.14,2.75,0},{6.85,3,.14,.14,2.75,0},{11.65,3,.14,.14,2.75,0},{11.33,3.55,.4,.4,1.15,0},{9.25,6,3.4,3.4,.075,.001},{9.25,6,1.9,4.4,.81,.07,-14},{9.25,6.4,1.4,1.8,.32,.88,-14}}
solids.Statue={{40,0,1.6,1.6,.86,0},{40,0,1.24,.72,2.24,.86}}
solids.TableLux={{-32.98,8.18,.74,.27,1.9},{-32.98,9.42,.74,.27,1.9}}
local function moved(from,x,y)
 local rows={}
 for i,row in solids[from] do
  local new=table.clone(row)
  new[1]+=x new[2]+=y
  rows[i]=new
 end
 return rows
end
solids.Statue=moved("Statue",V.moved.Statue[1],V.moved.Statue[2])
for _,part in {"Base","Left","Back","Roof","Gate"} do solids["H3"..part]=moved("H2"..part,V.halls,0) end
solids.HallShelfB=moved("HallShelf",V.halls,0)
solids.HallMore=moved("HallShelf",0,2*V.SHELF2)
solids.HallMoreB=moved("HallMore",V.halls,0)
solids.HallMoreC=moved("HallMore",0,V.hall4[2])
for _,part in {"Base","Left","Right","Front","Back","Roof","Gate"} do solids["H4"..part]=moved("H3"..part,V.hall4[1],V.hall4[2]) end
solids.HallShelfC=moved("HallShelf",0,V.hall4[2])
for _,L in M.lines do
 local by=V.lines[L.name]
 if by then
  for i,id in M.auto do solids[L.ids[i]]=moved(id,by[1],by[2]) end
  solids[L.inn]=moved("PalletIn",by[1],by[2])
  solids[L.kind.."Lux"]=moved("TableLux",by[1],by[2])
 end
end
for _,y in {-5.85,-3.2,-.5,2.3,5.75,7.45,10.25} do for _,x in {-15.53,-14.87} do table.insert(solids.TableLink,{x,y,.06,.06,2.5}) end end
local function pos(plot,x,y,z)
 return plot:GetPivot()*Yard.frame(x,y,z)
end
-- Fence, paving, parking places and their pads count from the middle of the real yard.
local free={Extras_Staff=true,Extras_Works=true,Extras_Flags=true,Extras_Guest=true,Site_H2=true,Site_H3=true,Site_H4=true,Site_Z=true,Site_K=true,Fence=true,Yard=true,Lines=true,Posts=true,Plants=true,Pickup=true,Van=true,Truck=true,TruckBig=true,DriverTruck=true,Statue=true,KPath=true}
local function real(plot,x,y,z)
 return plot:GetPivot()*CFrame.new(x/.28,z/.28,-y/.28)
end
local function part(parent,name,cf,size,solid)
 local p=Instance.new("Part")
 p.Name=name p.Anchored=true p.Transparency=1 p.CastShadow=false
 p.CanTouch=false p.CanCollide=solid p.CanQuery=solid
 p.Size=size/.28 p.CFrame=cf p.Parent=parent
 return p
end
-- Purchases that follow each other on the same spot share one pad.
local spots={}
for id,at in markers do spots[id]=(if villa[id] then "V" else "")..at[1].."|"..at[2] end
local function padAt(plot,id,z)
 local t=markers[id]
 if villa[id] then
  local cf=V.villaFrame(plot)*CFrame.new(t[1]/.28,z/.28,-t[2]/.28)
  if id~="VBase" then return cf end
  -- The empty land has no terrace yet, the first pad lies on the slope.
  local only=RaycastParams.new()
  only.FilterType=Enum.RaycastFilterType.Include
  only.FilterDescendantsInstances={world.WMGround}
  local function ground(x,y)
   local hit=workspace:Raycast((cf*CFrame.new(x,40,y)).Position,Vector3.new(0,-100,0),only)
   return if hit then hit.Position else nil
  end
  -- Four points at the edge give the slope, so no side of the disc sinks into the grass.
  local left,right,front,back,middle=ground(-2.6,0),ground(2.6,0),ground(0,-2.6),ground(0,2.6),ground(0,0)
  if not (left and right and front and back and middle) then return cf end
  local height=math.max(middle.Y,(left.Y+right.Y)*.5,(front.Y+back.Y)*.5)+(z+.02)/.28
  return CFrame.fromMatrix(Vector3.new(cf.X,height,cf.Z),(right-left).Unit,(back-front):Cross(right-left).Unit)
 end
 return (if free[id] then real else pos)(plot,t[1],t[2],z)
end
local L=require(game.ReplicatedFirst.WMText)
local function tr(s,key)
 return L.text(s.player:GetAttribute("WMLanguage"),key)
end
local function say(p,key,arg,bonus,careful)
 local lang=p:GetAttribute("WMLanguage") or "en"
 local msg=L.text(lang,key)
 if key=="unlocked" then msg..=" · "..L.text(lang,arg)
 elseif key=="mates" then msg..=" +"..arg.." %"
 elseif key=="premiumMoney" then msg..=" · +$ "..arg
 elseif key=="sold" or key=="masterSold" then msg..=" · +$ "..arg
  if bonus then msg..=" · "..L.text(lang,"bonus").." +$ "..bonus
  elseif careful then msg..=" · "..L.text(lang,"careful").." +"..M.CAREFUL.." %" end
 end
 p:SetAttribute("WMHint",msg)
 p:SetAttribute("WMNoticeKey",key)
 p:SetAttribute("WMNotice",(p:GetAttribute("WMNotice") or 0)+1)
end
-- Story (F1): a small message of the firm, drawn by WM02Intro. Every caller is a moment that happens once, so nothing is saved.
local function tell(s,...)
 s.told=(s.told or 0)+1
 s.player:SetAttribute("WMStory",s.told.."|"..table.concat({...},","))
end
-- Which message a purchase brings. Each belongs to one run.
local function story(d,id)
 local now=M.legacy(d).run
 if now==0 and id:match("^Hire%u") then
  local n=0
  for _,at in M.all do if M.hired(d,at) then n+=1 end end
  return if n==1 then "storyWorker" else nil
 end
 return if now==1 and id=="TablePack" then "storyLine" elseif now==2 and id=="H2Roof" then "storyHall" elseif now==5 and id=="VHouse" then "storyVilla" else nil
end
-- Opening flight (F1): streams the places ahead of the camera of WM02Intro. The character stays the main focus, so nobody is paused.
-- The city from the join on, the shops during the flight. Seconds count from the end of the loading screen.
local SCOUT={{"City",0,7},{"Market",0,12},{"Dealer",4,17}}
local CITY=Vector3.new(4600,100,-1100)
local function scout(p)
 local parts={}
 local function add(name)
  local o=Instance.new("Part")
  o.Name="WMScout" o.Anchored=true o.CanCollide=false o.CanTouch=false o.CanQuery=false o.Transparency=1 o.Size=Vector3.one
  o.Position=if name=="City" then CITY else world[name]:GetPivot().Position
  o.Parent=workspace
  parts[name]=o
  pcall(p.AddReplicationFocus,p,o)
 end
 local function drop(name)
  if p.Parent then pcall(p.RemoveReplicationFocus,p,parts[name]) end
  parts[name]:Destroy() parts[name]=nil
 end
 task.spawn(function()
  add("City")
  -- Whoever loads for long still gets the flight. Only the town is not kept that long.
  local limit=os.clock()+90
  while p.Parent and not p:GetAttribute("WMIntro") and not p:GetAttribute("WMStarter") do
   if parts.City and os.clock()>limit then drop("City") end
   task.wait(.1)
  end
  local start=os.clock()
  while p.Parent and p:GetAttribute("WMIntro") and os.clock()-start<17 do
   for _,row in SCOUT do
    local at=os.clock()-start
    if at>=row[2] and at<row[3] and not parts[row[1]] then add(row[1]) elseif at>=row[3] and parts[row[1]] then drop(row[1]) end
   end
   task.wait(.2)
  end
  for name in parts do drop(name) end
 end)
end
local art=V.art
-- Touch and desktop prompts share a server handler, including all range and ownership checks.
local actions=setmetatable({},{__mode="k"})
local function bind(pr,fn)
 actions[pr]=fn
 pr.Triggered:Connect(fn)
 pr.Destroying:Once(function() actions[pr]=nil end)
end
local function prompt(parent,name,cf,title,action,distance)
 local anchor=part(parent,name,cf,Vector3.one*.1,false)
 local pr=Instance.new("ProximityPrompt")
 pr.ObjectText=title pr.ActionText=action pr.HoldDuration=0
 pr.RequiresLineOfSight=false pr.MaxActivationDistance=distance
 pr.AutoLocalize=false pr.Parent=anchor
 return pr
end
local function near(p,pr)
 local c=p.Character
 local h=c and c:FindFirstChildOfClass("Humanoid")
 local root=c and c:FindFirstChild("HumanoidRootPart")
 return pr.Enabled and root and h and h.Health>0 and (root.Position-pr.Parent.Position).Magnitude<=pr.MaxActivationDistance+1
end
local actionEvent=Instance.new("RemoteEvent")
actionEvent.Name="WMAction"
actionEvent.OnServerEvent:Connect(function(player,pr)
 if typeof(pr)~="Instance" or not pr:IsDescendantOf(world) then return end
 -- Roblox ignores a held prompt that is out of the picture, so the button of the HUD comes this way.
 if pr:IsA("ProximityPrompt") and pr:GetAttribute("WMRide")=="driver" then
  if sessions[player] then V.ride(pr,player) end
  return
 end
 if not actions[pr] then return end
 if not sessions[player] or not near(player,pr) then return end
 local owner=pr:GetAttribute("WMOwner")
 if owner~=nil and owner~=player.UserId then return end
 actions[pr](player)
end)
actionEvent.Parent=game.ReplicatedStorage
local function setupGate(s,group)
 local panels={}
 for i=0,7 do
  for _,o in kit:GetDescendants() do
   if o:IsA("MeshPart") and o.Name:match("^Slat_") then
    local mesh=o:Clone()
    mesh.Parent=group
    table.insert(panels,{mesh,i,o.CFrame})
   end
  end
 end
 local function pose(alpha)
  for _,row in panels do
   local d=(row[2]+.5)*.58+alpha*5.2
   local t=math.clamp((d-4.36)/.32,0,math.pi/2)
   local z=math.min(4.36,d)+.32*math.sin(t)
   local y=-10.15+.32*(1-math.cos(t))+math.max(0,d-4.36-.32*math.pi/2)
   row[1].CFrame=pos(s.plot,-12,y,z)*CFrame.Angles(-t,0,0)*row[3]
  end
 end
 local cf=pos(s.plot,-12,-10.15,2.32)
 local hull=part(group,"DoorHull",cf,Vector3.new(4.99,4.64,.12),false)
 local params=OverlapParams.new()
 params.FilterType=Enum.RaycastFilterType.Exclude
 params.FilterDescendantsInstances={group,world.WMGround}
 local function blocked()
  for _,o in workspace:GetPartBoundsInBox(cf,Vector3.new(4.97,4.58,1.2)/.28,params) do
   local vehicle=o:FindFirstAncestorOfClass("Model")
   if vehicle and vehicle:FindFirstChildOfClass("VehicleSeat") or (o.Parent and o.Parent:FindFirstChildOfClass("Humanoid")) then return true end
  end
  return false
 end
 local pr=prompt(group,"Switch",pos(s.plot,-9.6,-11.4,1.35),tr(s,"Gate"),"",10)
 pr:SetAttribute("WMOwner",s.player.UserId)
 local alpha=1
 local function finish()
  pose(alpha)
  hull.CanCollide=alpha==0 hull.CanQuery=alpha==0
  group:SetAttribute("Open",alpha==1)
  pr.ActionText=tr(s,if alpha==1 then "close" else "open")
  pr.Enabled=true
 end
 finish()
 bind(pr,function(player)
  if player~=s.player or not near(player,pr) then return end
  pr.Enabled=false
  local direction=if alpha==1 then -1 else 1
  -- Nobody runs against a gate that is already going up.
  if direction>0 then hull.CanCollide=false hull.CanQuery=false end
  repeat
   if direction<0 and blocked() then
    direction=1
    say(player,"blocked")
   end
   alpha=math.clamp(alpha+direction*run.Heartbeat:Wait()/1.75,0,1)
   if not group.Parent then return end
   pose(alpha*alpha*(3-2*alpha))
  until alpha==0 or alpha==1
  if alpha==0 and blocked() then alpha=1 end
  finish()
 end)
end
-- Company colour on everything that is brand blue in the models. The hex in the mesh name marks it.
local function brand(s,root)
 local c=s.data.progress.company
 if not c or not Company.valid(c.first,c.second,c.color) then return end
 local color=Color3.fromHex(Company.colors[c.color])
 for _,o in root:GetDescendants() do
  if o:IsA("BasePart") and (o.Name:find("_3855FA") or o.Name:find("_185ACE")) and not o:GetAttribute("Batch") then o.Color=color end
 end
end
-- Board beside the entrance, readable from the road and from the yard.
local function signboard(s)
 local c=s.data.progress.company
 if not c or not Company.valid(c.first,c.second,c.color) then return end
 local old=s.folder:FindFirstChild("CompanySign")
 if old then old:Destroy() end
 local group=Instance.new("Model")
 group.Name="CompanySign"
 local function piece(name,x,z,w,h,d,color,solid)
  local p=part(group,name,real(s.plot,x,-53.8,z),Vector3.new(w,h,d),solid)
  p.Transparency=0 p.CastShadow=true
  p.Material=Enum.Material.SmoothPlastic
  p.Color=Color3.fromHex(color)
  return p
 end
 for _,x in {3.9,8.1} do
  piece("Post",x,1.75,.14,3.5,.14,"263745",true)
  piece("Foot",x,.06,.5,.12,.5,"B4B8B2",true)
 end
 piece("Cap",6,3.5,4.7,.1,.2,"263745",false)
 piece("Rail",6,2.08,4.7,.1,.2,"263745",false)
 local board=piece("Board",6,2.79,4.4,1.32,.1,Company.colors[c.color],false)
 local function name(board,face,ink)
  local g=Instance.new("SurfaceGui")
  g.Face=face
  g.SizingMode=Enum.SurfaceGuiSizingMode.PixelsPerStud
  g.PixelsPerStud=40
  g.LightInfluence=1
  g.MaxDistance=260
  g.AutoLocalize=false
  local l=Instance.new("TextLabel",g)
  l.BackgroundTransparency=1
  l.Size=UDim2.fromScale(.9,.7)
  l.Position=UDim2.fromScale(.05,.15)
  l.Font=Enum.Font.GothamBlack
  l.TextScaled=true
  l.TextColor3=ink
  l.Text=Company.name(c.first,c.second)
  g.Parent=board
 end
 for _,face in {Enum.NormalId.Front,Enum.NormalId.Back} do name(board,face,Company.ink(c.color)) end
 -- The white field above the entrance of the furniture store.
 if s.data.built.KRoof then
  local field=part(group,"Store",pos(s.plot,-5.03,-36.88,5.52)*CFrame.Angles(0,math.pi,0),Vector3.new(4.94,1.68,.01),false)
  name(field,Enum.NormalId.Front,Color3.fromHex("142B47"))
 end
 group.Parent=s.folder
end
-- Load of the mixed pallet on the display above the palletizer, numbers only.
local function display(s,group)
 local board=part(group,"Board",pos(s.plot,-3.9,33.5,3.05)*CFrame.Angles(0,-math.pi/2,0),Vector3.new(1.28,.58,.02),false)
 local gui=Instance.new("SurfaceGui")
 gui.Face=Enum.NormalId.Front
 gui.SizingMode=Enum.SurfaceGuiSizingMode.PixelsPerStud
 gui.PixelsPerStud=40 gui.LightInfluence=0 gui.MaxDistance=90 gui.AutoLocalize=false
 for i,name in {"Units","Weight"} do
  local l=Instance.new("TextLabel",gui)
  l.Name=name
  l.BackgroundTransparency=1
  l.Size=UDim2.fromScale(.92,.42)
  l.Position=UDim2.fromScale(.04,.06+(i-1)*.46)
  l.Font=Enum.Font.GothamBlack
  l.TextScaled=true
  l.TextColor3=Color3.fromHex(if i==1 then "FCF6DA" else "FFBF50")
 end
 gui.Parent=board
 return gui
end
local indoor={"Base","Left","Right","Back","Front","Roof","Lights"}
-- Goods on a vehicle that hit something hard bring no bonus. The next load starts fresh.
local function watchHits(s,rig)
 rig:GetAttributeChangedSignal("Hit"):Connect(function()
  if sessions[s.player]~=s or s.rig~=rig or rig:GetAttribute("Rough") then return end
  local load=M.sale(s.data)
  if not load or M.stage(load)=="Holzpaket" then return end
  rig:SetAttribute("Rough",true)
  say(s.player,"bumped")
 end)
end
local lots={H2Base="Site_H2",H3Base="Site_H3",H4Base="Site_H4",ZBase="Site_Z",KBase="Site_K"}
local construct
function construct(s,id)
 local station=id:match("^Hire(%a+)$")
 if station then Crew.hire(s,station) return end
 if id:match("^PorterJack") then Crew.jack(s,"Porter"..id:sub(11)) return end
 if id=="Lift" or id=="Lift2" then brand(s,Lift.hire(s,id).model) return end
 if V.park[id] then
  s.rigs[id]=V.spawn(s.player,s.plot,s.folder,id)
  V.home(s.plot,s.rigs,id)
  brand(s,s.rigs[id])
  watchHits(s,s.rigs[id])
  return
 end
 if id=="DriverTruck" or id=="AutoOrder" then return end
 local group=Instance.new("Model")
 group.Name=id
 -- The whole purchase moves with the building its pad belongs to.
 local own=markers[id] or V.auto[id] or solids[id] and solids[id][1]
 local dx,dy=0,0
 if own and not free[id] and not villa[id] then dx,dy=Yard.by(own[1],own[2]) end
 for _,row in solids[id] or {} do
  local x,y,w,d,h,bottom,yaw=table.unpack(row)
  x+=dx y+=dy
  local cf=CFrame.new(x/.28,((bottom or 0)+h*.5)/.28,-y/.28)*CFrame.Angles(0,math.rad(yaw or 0),0)
  part(group,"Hull",(if villa[id] then V.villaFrame(s.plot) else s.plot:GetPivot())*cf,Vector3.new(w,h,d),true)
 end
 if id=="Yard" then
  -- The asphalt lies 2 cm above the ground, this floor lifts shoes and tyres onto it. Everything that measures heights
  -- or free space keeps using the ground, so no query.
  local floor=part(group,"Floor",s.plot:GetPivot()*CFrame.new(0,V.ASPHALT*.5/.28,-1/.28),Vector3.new(99.2,V.ASPHALT,112),true)
  floor.CanQuery=false floor.CollisionGroup="WMFloor"
 end
 if id=="Starter" then
  for _,o in templates[s.plot.Name]:GetChildren() do
   if o.Name:find("_Cut0_") or o.Name:find("_Cut0Tool_") then o:Clone().Parent=group end
  end
  s.rig=V.spawn(s.player,s.plot,s.folder,"Quad")
  s.rigs.Quad=s.rig
  watchHits(s,s.rig)
 elseif id=="ChairSaw" then
  local pivot=s.plot:GetPivot()
  for _,o in templates[s.plot.Name]:GetChildren() do
   if not o.Name:find("_Cut0_") and not o.Name:find("_Cut0Tool_") then continue end
   local mesh=o:Clone()
   mesh.CFrame=pivot*CFrame.new(V.shift[1]/.28,0,-V.shift[2]/.28)*pivot:ToObjectSpace(o.CFrame)
   mesh.Parent=group
  end
 else
  local at=line[id]
  local shift=if at and at.base then CFrame.new(V.shift[1]/.28,0,-V.shift[2]/.28) elseif id:match("^Shelf%d$") then CFrame.new(0,0,-V.shelfUnit("Shelf",tonumber(id:sub(6)))/.28)
   elseif V.moved[id] then CFrame.new(V.moved[id][1]/.28,0,-V.moved[id][2]/.28) else CFrame.identity
  for _,o in kit:GetDescendants() do
   if o:IsA("MeshPart") and (o.Name:match(if art[id] then "^"..art[id].."%a*_" elseif at then "^"..at.art.."%a*_" else "^"..(if id:match("^Shelf%d$") then "Shelf" else id).."_") or V.extra[id] and o.Name:match("^"..V.extra[id].."_")) then
    local mesh=o:Clone()
    mesh.CFrame=(if villa[id] then V.villaFrame(s.plot) else s.plot:GetPivot())*CFrame.new(dx/.28,0,-dy/.28)*shift*o.CFrame
    mesh.Parent=group
   end
  end
 end
 for _,extra in along[id] or {} do construct(s,extra) end
 if id=="Gate" then setupGate(s,group) end
 if id=="Palletizer" then s.board=display(s,group) end
 local n=tonumber(id:match("^KShow(%d)$"))
 if n then
  local x,y=if n%2==1 then -9.1 else -12.85,rows[(n+1)//2]
  local kind=M.shows[n]
  V.sample(s,if s.data.built[kind.."Lux"] then "Show"..kind else M.stations[kind=="Stool" and "Paint" or kind.."Paint"].to,x,y,group)
  -- Digits only, so the tag needs no translation.
  local tag=part(group,"Tag",pos(s.plot,x+.49,y+.46,.76)*CFrame.Angles(0,-math.pi/2,0),Vector3.new(.33,.25,.01),false)
  local gui=Instance.new("SurfaceGui")
  gui.Face=Enum.NormalId.Front gui.SizingMode=Enum.SurfaceGuiSizingMode.PixelsPerStud gui.PixelsPerStud=80 gui.LightInfluence=0 gui.MaxDistance=70 gui.AutoLocalize=false
  local l=Instance.new("TextLabel",gui)
  l.Size=UDim2.fromScale(1,1) l.BackgroundTransparency=1 l.Font=Enum.Font.GothamBlack l.TextScaled=true l.TextColor3=Color3.fromHex("142B47")
  gui.Parent=tag
  s.tags[M.shows[n]]=l
 end
 for name,fill in M.fills do if fill.part==id and fill.supply=="Pallet" then construct(s,name) end end
 brand(s,group)
 if id=="Starter" then brand(s,s.rig) end
 if id=="Starter" or id=="KRoof" then signboard(s) end
 if not (outside[id] or villa[id] or id:match("^H%d%u%l+$") and not id:find("Lights") or id:match("^[ZK]%u%l+$") and (id:find("Walls") or id:find("Roof")) or id:find("^Dock")) then noShadow(group) end
 group.Parent=s.folder
 -- The store shows the best piece the factory makes.
 local fine=id:match("^(%u%l+)Lux$")
 local show=fine and "KShow"..table.find(M.shows,fine)
 local shown=show and s.folder:FindFirstChild(show)
 if shown then shown:Destroy() construct(s,show) end
 -- Site litter makes room for the paved yard and returns when the owner leaves.
 if (id=="Yard" or id=="H2Base" or id=="H3Base" or id=="H4Base" or id=="ZBase" or id=="KBase") and not s.site then
  s.site=s.plot:FindFirstChild("OPSite")
  if s.site then s.site.Parent=nil end
 end
 if id=="Yard" and not s.earth then
  s.earth=s.plot:FindFirstChild("OPEarth")
  if s.earth then s.earth.Parent=nil end
 end
 if id=="Yard" or lots[id] then
  -- Timber and containers wait on the paved yard where a building is still missing.
  for base,name in lots do
   local there=s.folder:FindFirstChild(name)
   local free=s.data.built.Yard and not s.data.built[base] and base~=id
   if free and not there then construct(s,name) elseif there and not free then there:Destroy() end
  end
 end
 if id~="Interior" and not s.folder:FindFirstChild("Interior") then
  for _,key in indoor do if not s.folder:FindFirstChild(key) then return end end
  construct(s,"Interior")
 end
end
local outside={Pickup=true,Van=true,Truck=true,TruckBig=true,Lift=true,Lift2=true,Dock1=true,Dock2=true,DriverTruck=true,KBase=true,VBase=true,VHouse=true,VGarden=true,VPool=true,VCar=true,Statue=true,Fence=true,Yard=true,Lines=true,Posts=true,Plants=true}
-- Pads (X-08): standing on one for a moment buys it. The measures are used by the look in WM02Guide, too.
local DISC,DWELL=2.95,.35
local function over(at,spot)
 local d=at-spot
 return d.X*d.X+d.Z*d.Z<=DISC*DISC
end
-- Open pads. Of several purchases on one spot only the cheapest is offered. In the tutorial M.lesson names the only one.
local function offered(d)
 local only,teaching=M.lesson(d)
 if teaching then return if only then {[only]=true} else {} end
 local first,list={},{}
 for id in markers do
  if not M.available(d,id) then continue end
  local other=first[spots[id]]
  local a,b=M.prices[id] or 0,other and M.prices[other] or 0
  if not other or a<b or a==b and id<other then first[spots[id]]=id end
 end
 for _,id in first do list[id]=true end
 return list
end
local function showButton(s,id,anchor,enabled)
 if enabled then anchor:SetAttribute("WMReady",M.affordable(s.data,M.prices[id] or 0)) end
 if (anchor:GetAttribute("WMOpen")==true)==enabled then return end
 anchor:SetAttribute("WMOpen",enabled)
 local pad=anchor:FindFirstChild("Disc")
 if not enabled then
  if pad then pad:Destroy() end
  return
 end
 -- A pad that appears under the player waits until he has stepped off.
 local c=s.player.Character
 local root=c and c:FindFirstChild("HumanoidRootPart")
 if root and over(root.Position,anchor.Position) then s.block=anchor.Position end
 local color=if id=="Starter" then "10B673" elseif outside[id] then "9750E8"
  elseif solids[id] and id~="Safety" and not id:match("^Shelf%d$") and not line[id] and (not art[id] or id:match("^H[34]") or id:match("^K")) then "187AF4" else "F28B19"
 pad=Instance.new("Model")
 pad.Name="Disc"
 local cf=padAt(s.plot,id,.01)
 for _,o in kit:GetDescendants() do
  if not o:IsA("MeshPart") or not o.Name:match("^Button_") then continue end
  local mesh=o:Clone()
  mesh.CFrame=cf*o.CFrame
  if o.Name=="Button_10B673" or o.Name=="Button_52FFAF" then
   mesh.Color=Color3.fromHex(color)
   if o.Name=="Button_52FFAF" then
    mesh.Material=Enum.Material.Neon
    mesh.Color=mesh.Color:Lerp(Color3.new(1,1,1),.3)
   end
  end
  mesh.Parent=pad
 end
 pad.Parent=anchor
end
-- Goods in a place as "stage:units,...", in slot order, for the icons of the HUD.
local function items(d,place)
 local list={}
 for _,slot in M.slots(d,place) do
  local batch=M.at(d,slot)
  if batch then table.insert(list,M.stage(batch)..":"..M.units(batch)) end
 end
 return table.concat(list,",")
end
local function stationAt(s,id) return s.stations[id].Parent.Position end
-- Does the crew take goods of this stage from the shelf?
local function wanted(d,stage)
 for _,id in M.all do if M.hired(d,id) and M.stations[id].from==stage then return true end end
 return false
end
-- Goods in the hands or the vehicle that the crew works on.
local function forCrew(d)
 for _,place in {"Hand","Rack"} do
  for _,id in M.all do
   if M.hired(d,id) then
    local b=M.find(d,place,M.stations[id].from)
    if b and M.free(d,"Shelf",M.units(b)) then return b,place end
   end
  end
 end
end
-- Next sensible step: goal key, icon, position and road destination.
local function plan(s)
 local d=s.data
 if not d.started then return "getKit","Starter",s.buttons.Starter.Position end
 local home=s.plot.Name
 local busy=M.running(d)
 if busy then return "working",busy,stationAt(s,busy),home end
 local next=M.restart(d)
 if next and next.ready then return "restartReady","Gem",s.buttons.Starter.Position,home end
 -- The villa stands outside of the yard, so its pad needs a guide once the money is there.
 for _,id in {"VBase","VHouse","VGarden","VPool","VCar","Statue"} do
  if s.open[id] and d.profile.money>=M.prices[id] then return "buildNext",id,s.buttons[id].Position,home end
 end
 -- In the tutorial the next pad comes as soon as the last sale has paid for it. Without any goods, but with money for
 -- both, the hardware store comes first: that saves driving home and back.
 local nextStation=M.lesson(d)
 if nextStation and M.affordable(d,M.prices[nextStation]) and (M.hasGoods(d) or d.profile.money-M.prices[nextStation]<M.KEEP) then
  return "buildNext",nextStation,s.buttons[nextStation].Position,home
 end
 local ready,fill,work,carried,need,starved
 for i=#M.all,1,-1 do
  local id=M.all[i]
  local r=M.station(d,id)
  if not r then continue end
  -- The crew looks after its own output.
  if r.hired and r.state~="Fill" then continue end
  if r.state=="Ready" then ready=ready or id
  elseif r.state=="Fill" then fill=fill or id
  elseif r.state=="Work" then
   work=work or id
   if r.source=="Hand" then carried=carried or id end
  elseif r.state=="NeedSupply" then need=need or id end
 end
 -- The automatic lines come first, they earn the most.
 local porters={}
 for who,row in M.porters do if M.hired(d,who) then for i,L in M.lines do if table.find(row.ids,L.first) then porters[i]=row.shelf end end end end
 for i,L in M.lines do
  if not d.built[L.last] then continue end
  local porter=porters[i]
  for _,id in V.lineOrder[i] do
   local r=M.station(d,id,time())
   if not r then continue end
   -- The supply worker fills the machines, the owner only the shelf.
   -- Wood on the big truck is up to the forklift of the hall.
   local lifted=d.vehicle=="TruckBig" and not M.stations[id] and not M.fills[id] and (L.store and s.lift2 or L.name=="Closet" and s.lift)
   if r.state=="Fill" then
    if not lifted and not (porter and M.stations[id]) and not (fill and starved) then fill=id starved=M.stations[id]~=nil and M.machine(d,id,time())=="NeedSupply" end
   elseif r.state=="NeedSupply" then if not (porter and M.used(d,porter)>0) then need=id end
   elseif id==L.out and r.state=="NeedPallet" and not (L.mix and d.built.Palletizer) then need=L.pallet end
  end
 end
 if d.built.Palletizer and M.station(d,"MixOut",time()).state=="NeedPallet" then need="SofaPallet" end
 for who,row in M.porters do
  if M.hired(d,who) and M.station(d,row.shelf).state=="Fill" and not (fill and starved) then fill=row.shelf starved=false end
 end
 -- Screws alone are no reason to drive home, wood comes along on the same trip.
 local space=2-M.used(d,"Hand")+M.capacity(d,"Rack")-M.used(d,"Rack")
 local full=space<=0
 -- A machine with wood in front of it only waits for the supply.
 if fill and (starved or M.hasGoods(d) or full or d.profile.money<M.orders.NormalHand.price) then return "fill",fill,stationAt(s,fill),home end
 -- Customers wait only a while.
 if d.waiting.KTill and not M.hired(d,"Cashier") then return "serveTill","Till",stationAt(s,"KTill"),home end
 if d.waiting.KDesk and not M.hired(d,"Handout") then return "serveDesk","Desk",stationAt(s,"KDesk"),home end
 if carried then return "process",carried,stationAt(s,carried),home end
 local made=ready and M.at(d,M.stations[ready].out)
 if made and (M.free(d,"Hand",M.units(made)) or M.free(d,"Rack",M.units(made))) then return "collect",ready,stationAt(s,ready),home end
 if work then return "process",work,stationAt(s,work),home end
 -- The forklift empties the big truck, but only beside the rack.
 if d.vehicle=="TruckBig" and (s.lift or s.lift2) then
  local at=Lift.dock(s)
  local wood=M.find(d,"Rack","Holzpaket")
  local park
  -- Only while the truck is part of the job. Other trips of the forklift are no reason to wait.
  local trip=s.lift2 and at and (s.lift2.plan or M.storePlan(d,at))
  if trip and (trip.from=="TruckBig" or trip.to=="TruckBig" or at==1 and wood and M.storeRoom(d)>0) then return "liftWorks","Lift",s.lift2.root.Position,home end
  if wood then
   -- The storage first, the rack of the second hall when it is full.
   local plan1=s.lift2 and M.storePlan(d,1)
   if plan1 and plan1.from=="TruckBig" and not at and not Lift.docked(s) then park=1
   elseif s.lift then
    if Lift.docked(s) then if M.liftPlan(d,true) then return "liftWorks","Lift",s.lift.root.Position,home end
    elseif M.liftPlan(d,true) then return "parkBig","Lift",V.place(s.plot,"TruckBig",s.rigs.TruckBig).Position,home end
   end
  elseif s.lift2 and M.used(d,"Rack")==0 and at~=2 then
   local plan2=M.storePlan(d,2)
   if plan2 and plan2.to=="TruckBig" then park=2 end
  end
  if park then return "parkDock"..park,"Dock",V.place(s.plot,"TruckBig",s.rigs.TruckBig,V.docks[park]).Position,home end
 end
 if forCrew(d) then return "toShelf",M.stage((forCrew(d))),s.shelf.Parent.Position,home end
 local till=world.Market.Checkout.Position
 -- With the order terminal nobody has to drive for wood or material.
 local busy=false
 -- What the office orders by itself is no job for the owner.
 local function office(goods) return d.built.AutoOrder and d.auto[goods]~=nil end
 local function order(what)
  if not d.built.OrderDesk or office(if what=="Set" then "Set" else "Wood") then return false end
  for way,truck in M.trucks do
   if d.trips[way] then busy=true
   elseif d.built[truck.part] and not M.orderBlock(d,way,what) and M.affordable(d,M.orderPrice(way,what)) then return true end
  end
  return false
 end
 local desk=s.orders.Parent.Position
 local sale=M.sale(d)
 -- A vehicle that is half full of goods sells them before it fetches material.
 if sale and M.stage(sale)~="Holzpaket" and M.used(d,"Rack")*2>=M.capacity(d,"Rack") then need=nil end
 if need then
  -- What lies on the own shelf does not have to be bought.
  local b=d.built.Shelf and M.find(d,"Shelf",M.supplies[M.fills[need].supply].stage)
  if b and M.free(d,"Hand",M.units(b)) then return "fromShelf","Shelf",s.shelf.Parent.Position,home end
 end
 if need and M.fills[need].supply~="Pallet" and office("Set") then need=nil end
 if need then
  local kind=M.fills[need].supply
  if kind~="Pallet" and order("Set") then return "orderGoods","OrderDesk",desk,home end
  if d.profile.money>=M.supplies[kind].price[1] then return "buySupply",M.supplies[kind].stage,till,"Market" end
 end
 if sale then return "toDealer",M.stage(sale),world.Dealer:GetAttribute("Bay2"),"Dealer" end
 if M.used(d,"Hand")>0 then return if d.vehicle=="Quad" then "stow" else "stowVehicle",d.vehicle,s.rig.Chassis.Position,home end
 if M.used(d,"PalletOut")>0 then return "loadPallet","TischKarton",stationAt(s,"PalletOut"),home end
 if M.used(d,"ClosetOut")>0 and not s.lift then return "loadPallet","SchrankKarton",stationAt(s,"ClosetOut"),home end
 if not s.lift2 then
  for place,stage in {SofaOut="SofaKarton",VitrineOut="VitrineKarton",MixOut="SofaKarton",BedOut="BettKarton",DresserOut="KommodeKarton"} do
   if M.used(d,place)>0 then return "loadPallet",stage,stationAt(s,place),home end
  end
 end
 -- Finished pallets wait for the big truck while another vehicle is in use.
 local big=d.vehicle~="TruckBig" and s.rigs.TruckBig
 if big then
  local trip=s.lift2 and d.built.Dock2 and M.used(d,"TruckBig")==0 and Lift.dock(s)~=2 and M.storePlan(d,2)
  if trip and trip.to=="TruckBig" then return "parkDock2","Dock",big.Chassis.Position,home end
  if s.lift and not Lift.docked(s) and M.used(d,"ClosetOut")>=23 then return "parkBig","Lift",big.Chassis.Position,home end
 end
 local _,_,stored=M.shelf(d)
 for _,id in stored do
  if id~="ShelfScrews" and id~="ShelfPaint" and id~="ShelfWrap" and id~="ShelfPallet" and not wanted(d,M.takes[id]) then return "fromShelf","Shelf",s.shelf.Parent.Position,home end
 end
 -- Restock before the next wood, so the line does not stop halfway.
 for _,id in M.all do
  local kind=M.stations[id].supply
  if kind and not office("Set") and d.built[id] and M.supplied(d,kind)<M.stations[id].uses and M.affordable(d,M.supplies[kind].price[1]) then
   if order("Set") then return "orderGoods","OrderDesk",desk,home end
   return "buySupply",M.supplies[kind].stage,till,"Market"
  end
 end
 if order("Wood1") then return "orderGoods","OrderDesk",desk,home end
 for _ in d.trips do busy=true end
 if not busy and office("Wood") then
  local way,why=M.autoPlan(d,"Wood")
  if way then busy=true
  elseif why=="Enough" or why=="StoreFull" then return "autoEnough","OrderDesk",desk,home end
 end
 if busy then return "tripway","Delivery",pos(s.plot,17.5,-29.8,1).Position,home end
 return "toMarket","Holzpaket",till,"Market"
end
-- Restart and perks for the dialog of the HUD: conditions with their state, missing purchases with prices.
local function syncRestart(s)
 local p,d=s.player,s.data
 local past=M.legacy(d)
 p:SetAttribute("WMRun",past.run)
 p:SetAttribute("WMGems",past.gems)
 local perks={}
 for _,id in M.perkOrder do
  local perk=M.perks[id]
  local level=past.perks[id] or 0
  -- Starting money is over with the last run.
  table.insert(perks,("%s:%d:%d:%d:%d"):format(id,level,#perk.cost,perk.step,if id=="Start" and not M.runs[past.run] then 0 else perk.cost[level+1] or 0))
 end
 p:SetAttribute("WMPerks",table.concat(perks,","))
 local r=M.restart(d)
 p:SetAttribute("WMRestartReady",r~=nil and r.ready)
 if not r then p:SetAttribute("WMRestart",nil) p:SetAttribute("WMMissing",nil) return end
 local goals={}
 for _,goal in r.goals do table.insert(goals,goal.stage..":"..(if goal.done then 1 else 0)) end
 p:SetAttribute("WMRestart",r.money.."|"..r.gems.."|"..table.concat(goals,","))
 local missing={}
 for id in M.prices do if not d.built[id] and M.unlocked(d,id) then table.insert(missing,id) end end
 table.sort(missing,function(a,b)
  if M.prices[a]~=M.prices[b] then return M.prices[a]<M.prices[b] end
  return a<b
 end)
 for i,id in missing do missing[i]=id..":"..M.prices[id] end
 p:SetAttribute("WMMissing",table.concat(missing,","))
end
-- Lamps and turning parts of the machines follow the attribute State on every client.
local function syncLine(s)
 local now=time()
 if s.data.built.Palletizer then
  local r=M.station(s.data,"MixOut",now)
  s.player:SetAttribute("WMStMixOut",r.state.."|"..r.stock.."|"..r.limit)
  s.player:SetAttribute("WMMixWeight",r.weight.."|"..r.most)
  s.board.Units.Text=r.stock.." / "..r.limit
  s.board.Weight.Text=r.weight.." / "..r.most.." kg"
 end
 for i,L in M.lines do
  if not s.data.built[L.first] then continue end
  for _,id in L.ids do
   local state=M.machine(s.data,id,now)
   for _,name in {id,id.."2"} do
    local group=s.folder:FindFirstChild(name)
    if group and group:GetAttribute("State")~=state then group:SetAttribute("State",state) end
   end
  end
  for _,id in V.lineOrder[i] do
   local r=M.station(s.data,id,now)
   s.player:SetAttribute("WMSt"..id,if r then r.state.."|"..r.stock.."|"..(r.limit or 0) else nil)
  end
 end
end
-- Totals of this run for the office desk. The second office adds income and packages per kind of furniture.
local function syncOffice(s)
 local d=s.data
 if not d.built.Office then s.player:SetAttribute("WMOffice",nil) return end
 local stats=d.progress.stats or {}
 local goods,crew=0,0
 for _,b in d.profile.batches do if M.stage(b):find("[Kk]arton$") then goods+=M.units(b) end end
 for _,id in M.all do if M.hired(d,id) then crew+=1 end end
 for id in M.porters do if M.hired(d,id) then crew+=1 end end
 for id in M.staff do if M.hired(d,id) then crew+=1 end end
 for _,name in {"lift","lift2"} do if s[name] then crew+=1 end end
 local kinds={}
 for i,id in {"Stool","Chair","Table","Closet","Sofa","Vitrine","Bed","Dresser"} do kinds[i]=(stats[id] or 0)..":"..(stats[id.."Sold"] or 0) end
 s.player:SetAttribute("WMOffice2",if d.built.Office2 then table.concat(kinds,",") else nil)
 s.player:SetAttribute("WMOffice",("%d|%d|%d|%d|%d"):format(stats.income or 0,stats.spent or 0,stats.sold or 0,goods,crew))
end
-- Orders with price and reason of a refusal, prices of the furniture on show.
local function syncTrade(s)
 local d,p=s.data,s.player
 local list={}
 for way,truck in M.trucks do
  if not d.built[truck.part] then continue end
  local trip=d.trips[way]
  for _,what in M.orderList do
   local price=M.orderPrice(way,what)
   table.insert(list,way..":"..what..":"..price..":"..(M.orderBlock(d,way,what) or (if M.affordable(d,price) then "" else "Cash"))..":"..(if trip then trip.state else ""))
  end
 end
 table.sort(list)
 p:SetAttribute("WMOrders",table.concat(list,","))
 list={}
 for i,kind in M.shows do
  if not d.built["KShow"..i] then continue end
  local fine=if d.built[kind.."Lux"] then M.luxuryOf[kind] else nil
  local price=M.marketPrice(d,kind,fine)
  s.tags[kind].Text="$ "..price
  table.insert(list,kind..":"..M.priceLevel(d,kind)..":"..price..":"..M.marketStock(d,M.cartons[kind])+(if fine then M.marketStock(d,fine) else 0))
 end
 p:SetAttribute("WMPrices",table.concat(list,","))
 s.orders.Enabled=d.built.OrderDesk==true
 s.prices.Enabled=d.built.KShow1==true
end
-- Reorders with the reason why nothing is ordered, targets and the own figures for the rankings.
local function syncFinal(s)
 local d,p=s.data,s.player
 local list={}
 if d.built.AutoOrder then
  for _,goods in {"Wood","Set"} do
   local way,why=M.autoPlan(d,goods)
   table.insert(list,goods..":"..(d.auto[goods] or 0)..":"..M.autoMost[goods]..":"..(if way then "Now" else why))
  end
 end
 p:SetAttribute("WMAuto",if #list>0 then table.concat(list,",") else nil)
 list={}
 for _,span in {"Day","Week"} do
  for i in M.targetKeys do
   local r=M.target(d,span,i)
   if r then table.insert(list,("%s:%d:%d:%d:%d:%d"):format(span,i,r.have,r.want,if r.done then 1 else 0,r.gems)) end
  end
 end
 p:SetAttribute("WMTargets",if #list>0 then table.concat(list,",") else nil)
 list={}
 for kind in M.cartons do table.insert(list,kind..":"..((d.progress.life or {})["Master"..kind] or 0)) end
 p:SetAttribute("WMMasters",table.concat(list,","))
 p:SetAttribute("WMPacked",M.toMaster(d))
 local r=M.scores(d)
 p:SetAttribute("WMScores",("%d|%d|%d"):format(r.Wealth,r.Revenue,r.Produced))
end
-- Tells Roblox how far new players get. Only live servers are recorded, a repeated step counts once per player.
local analytics=game:GetService("AnalyticsService")
local function track(s)
 local n=M.step(s.data)
 if n<=(s.step or 0) then return end
 s.step=n
 s.player:SetAttribute("WMStep",n)
 pcall(analytics.LogOnboardingFunnelStepEvent,analytics,s.player,n,M.steps[n])
end
local shopWith -- purchases with Robux, opened below
local function sync(s)
 s.dirty=nil s.nextSync=os.clock()+.5
 track(s)
 if s.rig and s.rig:GetAttribute("Rough") then
  -- Wood alone is a fresh start, too: the gift of the firm lies on the vehicle right after a sale.
  local goods=M.sale(s.data)
  if not goods or M.stage(goods)=="Holzpaket" then s.rig:SetAttribute("Rough",nil) end
 end
 local p=s.player
 local profile=s.data.profile
 local load=M.load(s.data)
 p:SetAttribute("WMPlot",s.plot.Name)
 p:SetAttribute("WMMoney",profile.money)
 p:SetAttribute("WMTotal",M.totalOf(s.data))
 p:SetAttribute("WMCount",s.data.count)
 p:SetAttribute("WMNext",M.progress(s.data))
 p:SetAttribute("WMStarter",s.data.started)
 local guide=s.data.progress.guide
 local left=0
 if guide and guide>=1 then for i=guide,5 do left+=M.bonus[i] end end
 p:SetAttribute("WMGuideBonus",M.bonus[guide or 0])
 p:SetAttribute("WMGuideLeft",left)
 p:SetAttribute("WMGuide",guide)
 local c=s.data.progress.company
 p:SetAttribute("WMCompany",if c then c.first.."|"..c.second.."|"..c.color else nil)
 p:SetAttribute("WMCargo",load)
 p:SetAttribute("WMRunning",M.running(s.data))
 p:SetAttribute("WMTransferRevision",s.transfer)
 p:SetAttribute("WMHand",M.used(s.data,"Hand"))
 p:SetAttribute("WMRack",M.used(s.data,"Rack"))
 p:SetAttribute("WMRackMax",M.capacity(s.data,"Rack"))
 p:SetAttribute("WMVehicle",s.data.vehicle)
 p:SetAttribute("WMHandItems",items(s.data,"Hand"))
 p:SetAttribute("WMRackItems",items(s.data,"Rack"))
 s.open=offered(s.data)
 for id,pad in s.buttons do showButton(s,id,pad,s.open[id]==true) end
 for id,pr in s.stations do
  local r=M.station(s.data,id,time())
  pr.Enabled=r~=nil
  p:SetAttribute("WMSt"..id,if r then r.state.."|"..r.stock.."|"..(r.limit or 0) else nil)
  local group=s.folder:FindFirstChild(id)
  if r and r.limit and group then
   -- The visible supply on the station follows the stock.
   for _,o in group:GetChildren() do
    if o.Name:find("Supply_") then o.Transparency=if r.stock>0 then 0 else 1 end
   end
  end
 end
 local main,_,stored=M.shelf(s.data)
 p:SetAttribute("WMShelf",M.used(s.data,"Shelf"))
 p:SetAttribute("WMShelfMax",M.capacity(s.data,"Shelf"))
 p:SetAttribute("WMShelfMain",main)
 p:SetAttribute("WMShelfList",table.concat(stored,","))
 s.shelf.Enabled=s.data.built.Shelf==true
 s.desk.Enabled=s.data.built.Office==true
 local sale=M.sale(s.data)
 p:SetAttribute("WMSale",M.saleTotal(s.data))
 p:SetAttribute("WMSaleStage",if sale then M.stage(sale) else nil)
 local stage,quote=M.info(s.data)
 p:SetAttribute("WMQuoteMaterial",if quote then quote.material else nil)
 p:SetAttribute("WMQuoteWork",if quote then quote.work else nil)
 p:SetAttribute("WMQuoteStage",stage)
 p:SetAttribute("WMQuoteMaster",quote and quote.master or nil)
 local goal,icon,target,destination=plan(s)
 p:SetAttribute("WMGoal",goal)
 p:SetAttribute("WMGoalIcon",icon)
 p:SetAttribute("WMTarget",target)
 p:SetAttribute("WMDestination",destination)
 syncRestart(s)
 syncLine(s)
 syncOffice(s)
 syncTrade(s)
 syncFinal(s)
 shopWith.show(s)
 if s.rig then V.display(s) end
 s.last=load
end
-- The owner stands at the station until the work is done. OP01Motion puts the hands on the tool.
local function hold(s)
 local id=M.running(s.data)
 local c=s.player.Character
 local root=c and c:FindFirstChild("HumanoidRootPart")
 local hum=c and c:FindFirstChildOfClass("Humanoid")
 if not id or not root or not hum or hum.Health<=0 then return end
 hum.Sit=false
 local since=os.clock()
 while hum.SeatPart and os.clock()-since<1 do task.wait() end
 if hum.SeatPart or s.player.Character~=c or sessions[s.player]~=s or M.running(s.data)~=id then return end
 local ray=RaycastParams.new()
 ray.FilterDescendantsInstances={c,s.rigs.Quad,s.folder:FindFirstChild("Goods")}
 local x,y=table.unpack(line[id].stand)
 local spot=pos(s.plot,x,y,1.5)
 local hit=workspace:Raycast(spot.Position,Vector3.new(0,-10,0),ray)
 local floor=if hit then hit.Position.Y else pos(s.plot,x,y,0).Y
 root.Anchored=true
 s.held=root
 game:GetService("TweenService"):Create(root,TweenInfo.new(.2,Enum.EasingStyle.Quad),{CFrame=spot-Vector3.yAxis*(spot.Y-floor-hum.HipHeight-root.Size.Y*.5)}):Play()
end
local function release(s)
 if s.held then s.held.Anchored=false s.held=nil end
end
local function awaitWork(s)
 task.spawn(hold,s)
 local function finish()
  local id=M.running(s.data)
  if sessions[s.player]~=s or not id then return end
  if time()<s.data.due[id] then task.delay(.1,finish) return end
  M.act(s.data,s.owner,"Finish",time())
  release(s) sync(s) 
  local made=M.packed(s.data,id)
  say(s.player,if made and M.master(made) then "masterMade" elseif line[id].base then "doneChair" else "done"..id)
 end
 local id=M.running(s.data)
 task.delay(math.max(0,(s.data.due[id] or 0)-time()),finish)
end
local refusals={
 NeedPacked="needPacked",Reserved="reserved",StoreFull="storeFull",OnTheWay="onTheWay",NoCustomer="noCustomer",
 Reserve="reserve",Cash="cash",NeedCut="needCut",ShelfFull="shelfFull",NoShelf="needHallShelf",Full="noRoom",
 Busy="busy",Crew="crewWorks",OutputFull="outputFull",NeedInput="needInput",NeedSupply="needSupply",Stocked="stocked",NeedTruck="needTruck",NeedTruckBig="needTruckBig"
}
local function transact(s,id)
 if sessions[s.player]~=s or os.clock()<(s.cooldown or 0) then return end
 s.cooldown=os.clock()+.4
 local careful=id=="Dealer" and s.rig~=nil and not s.rig:GetAttribute("Rough")
 local fine=careful and M.sale(s.data)
 fine=fine and M.stage(fine)~="Holzpaket"
 s.data.smooth=careful
 local first=id=="Dealer" and M.legacy(s.data).run==0 and not (s.data.progress.life or {}).sold
 s.data.found=nil
 local success,reason,payout,bonus=M.act(s.data,s.owner,id,time())
 -- One press at the dealer sells the whole load. Uncut wood only goes on its own.
 while success and id=="Dealer" do
  local left=M.sale(s.data)
  if not left or M.stage(left)=="Holzpaket" then break end
  local ok,_,more,extra=M.act(s.data,s.owner,id,time())
  if not ok then break end
  payout+=more
  if extra then bonus=(bonus or 0)+extra end
 end
 if not success then
  local quiet=reason=="Wait" or reason=="Repeated" or reason=="Invalid" or reason=="Locked"
  if refusals[reason] or not quiet then say(s.player,refusals[reason] or "bring") end
  return
 end
 -- The number of the last own action. A second tap on the same button carries the old one and does nothing.
 s.transfer+=1
 if markers[id] then
  construct(s,id)
  say(s.player,"unlocked",id)
  local news=story(s.data,id)
  if news then tell(s,news) end
 elseif M.running(s.data) and (id=="Saw" or id:match("Work$")) then awaitWork(s)
 elseif id=="SkipGuide" then
  say(s.player,"skipped")
  pcall(analytics.LogCustomEvent,analytics,s.player,"TutorialSkipped")
 elseif id=="Dealer" then
  if bonus and s.data.progress.guide==6 then say(s.player,"guideDone") else say(s.player,if s.data.found then "masterSold" else "sold",payout,bonus,fine) end
  s.data.found=nil
  if first and s.data.gift then tell(s,"storySale","storyWood") elseif first then tell(s,"storySale") elseif s.data.gift then tell(s,"storyWood") end
  s.data.gift=nil
 elseif id=="MarketPay" then say(s.player,if s.data.found then "masterSold" else "sold",payout) s.data.found=nil
 elseif id=="MarketHand" then say(s.player,"handedOut")
 elseif id:match("^Price%u") then say(s.player,"priceSet")
 elseif id:match("^Order%u") then say(s.player,"ordered")
 elseif id:match("^Auto%u%l+%d$") then say(s.player,"autoSaved")
 elseif id:match("^Claim%u") then say(s.player,"targetDone")
 elseif id=="KShelfPut" or id=="KShelfUnload" then say(s.player,"stored")
 elseif id=="Stow" then say(s.player,"loaded")
 elseif id=="ShelfPut" then say(s.player,"stored")
 elseif id:match("LineSwitch$") then say(s.player,if s.data[M.switchOf(id)] then "lineStopped" else "lineStarted")
 elseif id:match("PalletLoad$") then say(s.player,"loaded")
 elseif id:match("^Hall%u?Put$") or id:match("^Hall%u?Unload$") then say(s.player,"stored")
 elseif id:match("Fill$") or id:match("FeedPut$") or id:match("Unload$") then say(s.player,"filled")
 elseif M.orders[id] then say(s.player,"bought")
 else say(s.player,"taken") end
 sync(s)
end
-- E at a station: does what M.station offers, as long as goods from the ATV are close enough.
local function operate(s,id)
 local r=M.station(s.data,id,time())
 if not r or r.state=="Busy" then return end
 local p=s.player
 -- The tail lift of the vehicles reaches a little further at the line. The big truck stays beside the pallet rack.
 local far=(V.bed(s.rig).Position-stationAt(s,id)).Magnitude>(if line[id] then 10 elseif id:match("^HallShelf") and M.hired(s.data,"Porter"..id:sub(10)) then 45 elseif s.data.vehicle=="TruckBig" then 20 else 14)/.28
 if far and r.source=="Rack" and r.other then transact(s,r.other) return end
 if not r.action and r.other then transact(s,r.other) return end
 if not r.action and not line[id] then
  local text=({NeedSupply="needSupply",NeedWood="bring",NeedPallet="needPallet",Blocked="lineFull",Ready="noRoom"})[r.state]
  -- Goods in the shelf, but nothing fits into the hands.
  if r.state=="Idle" and (id=="KShelf" or id:match("^HallShelf")) and (r.stock or 0)>0 then text=if r.stock>=(r.limit or math.huge) then "shelfFull" elseif id=="KShelf" and M.used(s.data,"Hand")<2 then "reserved" else "noRoom" end
  if text then say(p,text) end
  return
 end
 if not r.action then
  say(p,if r.state=="Crew" then "crewWorks" elseif r.state=="NeedSupply" then "needSupply" elseif id=="Saw" then "bring" else "needInput")
  return
 end
 if far and r.source=="Rack" then say(p,"near") return end
 if far and r.state=="Ready" and line[id] then
  local b=M.at(s.data,M.stations[id].out)
  if b and M.used(s.data,"Hand")+M.units(b)>2 then say(p,"freeHands") return end
 end
 transact(s,r.action)
end
local function claim(p)
 for _,name in order do
  local plot=world[name]
  if plot:GetAttribute("Owner")==nil then
   plot:SetAttribute("Owner",p.UserId)
   return plot
  end
 end
end
local function refuse(p,code)
 warn("WM load refused:",p.UserId,code)
 p:Kick(L.text(p:GetAttribute("WMLanguage") or L.detect(p.LocaleId),"failed"))
end
local language=Instance.new("RemoteEvent")
language.Name="WMLanguage"
language.OnServerEvent:Connect(function(p,code)
 local s=sessions[p]
 if not s or type(code)~="string" or not L.names[code] then return end
 if s.data.progress.language~=code then
  s.data.progress.language=code
  s.data.profile.revision+=1
 end
 p:SetAttribute("WMLanguage",code)
 -- The very first language of a new save starts the opening flight. It is saved with the language, so it never comes again.
 if s.first then s.first=nil if not s.data.started then p:SetAttribute("WMIntro",true) end end
 for name,rig in s.rigs do
  local seat=rig:FindFirstChild("Seat")
  if not seat then continue end
  seat.DrivePrompt.ActionText=tr(s,"ride")
  seat.DrivePrompt.ObjectText=if name=="Quad" then "Quad" else tr(s,name)
 end
 p:SetAttribute("WMLanguageConfirmed",true)
end)
language.Parent=game.ReplicatedStorage
local function options(p,s)
 local off=s.data.progress.off or {}
 p:SetAttribute("WMMusicOff",off.music) p:SetAttribute("WMArrowsOff",off.arrows)
end
local optionRemote=Instance.new("RemoteEvent")
optionRemote.Name="WMOption"
optionRemote.OnServerEvent:Connect(function(p,what,off)
 local s=sessions[p]
 if s then M.setOff(s.data,what,off) options(p,s) end
end)
optionRemote.Parent=game.ReplicatedStorage
local guideRemote=Instance.new("RemoteEvent")
guideRemote.Name="WMSkipGuide"
guideRemote.OnServerEvent:Connect(function(p)
 local s=sessions[p]
 if s then transact(s,"SkipGuide") end
end)
guideRemote.Parent=game.ReplicatedStorage
-- Company name and colour, free after the tutorial and changeable at any time.
local companyRemote=Instance.new("RemoteEvent")
companyRemote.Name="WMCompany"
companyRemote.OnServerEvent:Connect(function(p,first,second,color)
 local s=sessions[p]
 if not s or not s.data.started or type(first)~="number" or type(second)~="number" or type(color)~="number" then return end
 if first~=first or second~=second or color~=color or not Company.valid(first,second,color) then return end
 local guide=s.data.progress.guide
 if guide and guide>=1 and guide<=5 then return end
 if os.clock()<(s.nextCompany or 0) then return end
 s.nextCompany=os.clock()+1
 local old=s.data.progress.company
 if not old or old.first~=first or old.second~=second or old.color~=color then
  s.data.progress.company={first=first,second=second,color=color}
  s.data.profile.revision+=1
  brand(s,s.folder)
  signboard(s)
  sync(s)
 end
 say(p,"companySaved")
end)
companyRemote.Parent=game.ReplicatedStorage
-- New run: the plot becomes the empty site again, the prompts stay.
local function clearPlot(s)
 local keep={[s.shelf.Parent]=true,[s.desk.Parent]=true,[s.orders.Parent]=true,[s.prices.Parent]=true}
 for _,pad in s.buttons do keep[pad]=true end
 for _,pr in s.stations do keep[pr.Parent]=true end
 for _,o in s.folder:GetChildren() do if not keep[o] then o:Destroy() end end
 for id in s.crew do s.player:SetAttribute("WMCrew"..id,nil) end
 s.lift=nil s.lift2=nil s.tags={} Visitors.clear(s)
 s.rig=nil s.rigs={} s.crew={} s.shown={} s.ticket=nil
 if s.site then s.site.Parent=s.plot s.site=nil end
 if s.earth then s.earth.Parent=s.plot s.earth=nil end
end
local restartRemote=Instance.new("RemoteEvent")
restartRemote.Name="WMRestart"
restartRemote.OnServerEvent:Connect(function(p,what,a,b)
 local s=sessions[p]
 if not s or os.clock()<(s.cooldown or 0) then return end
 s.cooldown=os.clock()+.4
 if what=="Perk" then
  if M.perk(s.data,s.owner,a,b) then say(p,"perkBought") sync(s) end
  return
 end
 if what~="Restart" then return end
 local ok,reason=M.rebirth(s.data,s.owner,a)
 if not ok then
  if reason=="Busy" then say(p,"busy") end
  return
 end
 local c=p.Character
 local hum=c and c:FindFirstChildOfClass("Humanoid")
 if hum then hum.Sit=false end
 -- The HUD goes black for the change.
 p:SetAttribute("WMFade",true)
 task.delay(1.1,function() p:SetAttribute("WMFade",nil) end)
 task.wait(.35)
 if sessions[p]~=s then return end
 clearPlot(s)
 s.transfer+=1
 sync(s)
 say(p,"restarted")
 if M.legacy(s.data).run==1 then tell(s,"storyRestart") end
 task.wait(.1)
 if sessions[p]==s and c and c==p.Character then c:PivotTo(pos(s.plot,-13.6,-16,1.2)) end
end)
restartRemote.Parent=game.ReplicatedStorage
shopWith=require(script.Receipts).open({sessions=sessions,M=M,sync=sync,say=say})
local function join(p)
 if sessions[p] or joining[p] then return end
 joining[p]=true
 local function alive() return p.Parent==players end
 -- The place of somebody who left while loading is free a little later.
 local plot=claim(p)
 local limit=os.clock()+15
 while not plot and alive() and os.clock()<limit do task.wait(.5) plot=alive() and claim(p) end
 if not plot then
  joining[p]=nil
  if alive() then p:Kick(L.text(L.detect(p.LocaleId),"serverFull")) end
  return
 end
 local id=p.UserId
 if id<=0 then id=900000000-id end
 -- The language comes from the region. It is looked up while the save loads, so nobody waits for it.
 local country
 task.spawn(function()
  local ok,found=pcall(function() return game:GetService("LocalizationService"):GetCountryRegionForPlayerAsync(p) end)
  country=if ok and type(found)=="string" then found else ""
 end)
 local save,code=Save.open(id,function() return M.pack(M.new(id)) end,alive,function(reason) p:SetAttribute("WMLoad",reason) end)
 local data=save and M.unpack(save.data,time())
 if not data or not alive() then
  if save then save.abandon() end
  joining[p]=nil
  plot:SetAttribute("Owner",nil)
  if alive() then refuse(p,code or "INVALID_YARD") end
  return
 end
 -- Studio only: money for a fresh test profile, so late purchases can be tried without an hour of play.
 local gift=run:IsStudio() and workspace:GetAttribute("WMTestMoney")
 if gift and not data.started then data.profile.money=gift end
 save.read=function() return M.pack(data) end
 save.lost=function(reason) if alive() then refuse(p,reason) end end
 saves[save]=true
 joining[p]=nil
 save.start()
 p:SetAttribute("WMLoad",nil)
 local tongue=data.progress.language
 if not tongue then
  local latest=os.clock()+2
  while country==nil and alive() and os.clock()<latest do task.wait(.05) end
  tongue=L.region(country,p.LocaleId)
 end
 local folder=Instance.new("Folder")
 folder.Name="Business" folder.Parent=plot
 local s={player=p,owner=id,data=data,save=save,plot=plot,folder=folder,buttons={},stations={},rigs={},shown={},crew={},tags={},open={},transfer=0,friendly={}}
 s.brand=function(root) brand(s,root) end
 Visitors.clear(s)
 -- A new save has neither a language nor a starter kit. Older saves without a language have the kit.
 s.first=data.progress.language==nil and not data.started and data.count==0 and M.legacy(data).run==0 and not data.progress.life
 if s.first then scout(p) end
 sessions[p]=s
 shopWith.join(s)
 p:SetAttribute("WMLanguage",tongue)
 options(p,s)
 -- Without a saved language the HUD confirms this one as soon as the loading screen is gone.
 p:SetAttribute("WMLanguageConfirmed",data.progress.language~=nil)
 local function spawnAtPlot(c)
  local body=c:WaitForChild("HumanoidRootPart",10)
  if body and sessions[p]==s and c==p.Character then
   c:PivotTo(pos(plot,-13.6,-16,1.2))
   if M.running(data) then hold(s) end
   if s.rig then V.display(s) end
  end
 end
 p.CharacterAdded:Connect(spawnAtPlot)
 if p.Character then task.spawn(spawnAtPlot,p.Character) end
 for action in markers do
  local pad=part(folder,action.."Pad",padAt(plot,action,.85),Vector3.one*.1,false)
  pad:SetAttribute("WMOwner",p.UserId)
  pad:SetAttribute("WMPrice",M.prices[action] or 0)
  s.buttons[action]=pad
 end
 for id,at in line do
  local pr=prompt(folder,if id=="Saw" then "Work" else "Work"..id,pos(plot,at.x,at.y,1.2),tr(s,if id=="Saw" then "bench" else id),"",10)
  pr.Enabled=false
  pr:SetAttribute("WMOwner",p.UserId)
  pr:SetAttribute("WMStation",id)
  s.stations[id]=pr
  bind(pr,function(owner)
   if owner==p and near(p,pr) and s.rig then operate(s,id) end
  end)
 end
 for id,at in V.auto do
  local pr=prompt(folder,"Work"..id,pos(plot,at[1],at[2],1.2),tr(s,id),"",10)
  pr.Enabled=false
  pr:SetAttribute("WMOwner",p.UserId)
  pr:SetAttribute("WMStation",id)
  s.stations[id]=pr
  bind(pr,function(owner)
   if owner==p and near(p,pr) and s.rig then operate(s,id) end
  end)
 end
 -- The desk only shows numbers, the HUD opens the page by itself.
 s.desk=prompt(folder,"Desk",pos(plot,-9.2,1.9,1.2),tr(s,"Office"),"",9)
 s.desk.Enabled=false
 s.desk:SetAttribute("WMOwner",p.UserId)
 -- Orders and market prices open as pages of the HUD, too.
 s.orders=prompt(folder,"Orders",pos(plot,-8.3,.1,1.2),tr(s,"OrderDesk"),"",8)
 s.prices=prompt(folder,"Prices",pos(plot,-3.6,-35.2,1.2),tr(s,"prices"),"",9)
 for _,pr in {s.orders,s.prices} do pr.Enabled=false pr:SetAttribute("WMOwner",p.UserId) end
 s.shelf=prompt(folder,"Store",pos(plot,-37.7,-1.5,1.2),tr(s,"Shelf"),"",10)
 s.shelf:SetAttribute("WMOwner",p.UserId)
 bind(s.shelf,function(owner)
  local main=M.shelf(data)
  if owner==p and main and near(p,s.shelf) then transact(s,main) end
 end)
 if data.started then construct(s,"Starter") end
 for key in data.built do construct(s,key) end
 sync(s)
 if M.running(data) then awaitWork(s) end
end
-- An error in one factory must not stop the loops for all others. Each message appears once per factory.
local function guard(s,fn,...)
 local ok,err=xpcall(fn,debug.traceback,...)
 if ok then return end
 s.errors=s.errors or {}
 local key=tostring(err):match("^[^\n]*")
 if not s.errors[key] then s.errors[key]=true warn("WM step failed:",s.owner,err) end
end
-- Buys what the owner stands on. Each step on a pad counts once: after a purchase, a refusal, a ride or a spawn he has to step off first.
local function step(s)
 local c=s.player.Character
 local root=c and c:FindFirstChild("HumanoidRootPart")
 local hum=c and c:FindFirstChildOfClass("Humanoid")
 if not root or not hum or hum.Health<=0 then s.fresh=true s.on=nil return end
 local at=root.Position
 if s.block then
  if over(at,s.block) then return end
  s.block=nil
 end
 local id
 for key in s.open do
  local spot=s.buttons[key].Position
  if over(at,spot) and math.abs(at.Y-spot.Y)<3.5 then id=key break end
 end
 local free=not hum.SeatPart and not hum.Sit and not root.Anchored
 if id and (s.fresh or not free) then s.block=s.buttons[id].Position id=nil end
 s.fresh=not free
 if s.on~=id then s.on=id s.since=os.clock() return end
 if not id or os.clock()-s.since<DWELL or os.clock()<(s.cooldown or 0) then return end
 s.block=s.buttons[id].Position s.on=nil
 transact(s,id)
end
task.spawn(function()
 while task.wait(.1) do for _,s in sessions do task.spawn(guard,s,step,s) end end
end)
local tradeRemote=Instance.new("RemoteEvent")
tradeRemote.Name="WMTrade"
tradeRemote.OnServerEvent:Connect(function(p,id)
 local s=sessions[p]
 if not s or type(id)~="string" then return end
 if id:match("^Price%u%l+[1-5]$") and near(p,s.prices) or id:match("^Order%u%l+%u%l+%d?$") and id~="OrderDesk" and near(p,s.orders)
  or id:match("^Auto%u%l+%d$") and near(p,s.orders) or id:match("^Claim%u%l+[1-3]$") then transact(s,id) end
end)
tradeRemote.Parent=game.ReplicatedStorage
local bays={}
-- A vehicle that lost its parts below the world comes back new at its parking place.
local function restore(s)
 for name,rig in table.clone(s.rigs) do
  if rig.Parent and rig:FindFirstChild("Chassis") and rig:FindFirstChild("Seat") and (not rig:GetAttribute("Behind") or V.bed(rig) and V.bed(rig).Name=="Bed") then continue end
  rig:Destroy()
  local new=V.spawn(s.player,s.plot,s.folder,name)
  s.rigs[name]=new
  if s.rig==rig then s.rig=new end
  V.home(s.plot,s.rigs,name)
  brand(s,new)
  watchHits(s,new)
  V.display(s,true)
 end
end
-- The vehicle in use is the one the owner drives, on foot the closest one within reach.
local function pickVehicle(p,s)
 local c=p.Character
 local root=c and c:FindFirstChild("HumanoidRootPart")
 if not root or not s.rig then return end
 local best,nearest=nil,15
 for name,rig in s.rigs do
  local hum=rig.Seat.Occupant
  if hum and hum.Parent==c then best=name break end
  local dist=(rig.Chassis.Position-root.Position).Magnitude
  if dist<nearest then best,nearest=name,dist end
 end
 if best and best~=s.data.vehicle then
  s.data.vehicle=best
  s.rig=s.rigs[best]
  sync(s)
 end
end
local function standing(rig,bay)
 local chassis=rig and rig.Parent and rig:FindFirstChild("Chassis")
 if not chassis then return false end
 local v=bay.frame:PointToObjectSpace(chassis.Position)*.28
 return math.abs(v.X)<=3 and math.abs(v.Z)<=5.7 and math.abs(v.Y)<2
end
local function inside(s,bay) return s~=nil and standing(s.rig,bay) end
for _,name in {"Market","Dealer"} do
 local site=world[name]
 for i=1,4 do
  local cf=CFrame.new(site:GetAttribute("Bay"..i))*site:GetPivot().Rotation
  local pr=prompt(site,"Bay"..i,cf*CFrame.new(0,3,0),name.." · "..i,if name=="Market" then "Parken" else "Bretter verkaufen",23)
  pr.Parent:SetAttribute("WMTrade",name)
  if name=="Market" then pr.Enabled=false end
  local bay={frame=cf,pr=pr}
  table.insert(bays,bay)
  bind(pr,function(p)
   local s=sessions[p]
   if name~="Dealer" or not s or not near(p,pr) then return end
   if bay.owner~=p or not inside(s,bay) then say(p,"parkHere") return end
   transact(s,name)
  end)
 end
end
-- The market has its own plan, the shift of the yard (pos) does not count here.
local checkout=prompt(world.Market,"Checkout",world.Market:GetPivot()*CFrame.new(25/.28,1.3/.28,-9.3/.28),"Baumarkt","Holz kaufen",12)
do -- Seller behind the counter, and one model of every ware for the view of the shop (module Shop of the HUD).
 local wares=Instance.new("Folder")
 wares.Name="WMWares"
 local cargo=templates.Cargo
 local function add(model,kind,origin,at)
  for _,src in cargo:GetChildren() do
   if not src.Name:match("^"..kind.."_") then continue end
   local p=src:Clone()
   p.Anchored=true p.CanCollide=false p.CanTouch=false p.CanQuery=false
   p.CFrame=at*CFrame.new(src.Position-origin)*src.CFrame.Rotation
   p.Parent=model
  end
 end
 local up=Vector3.new(0,.084/.28,0)
 for name,kind in {Wood1="Small",Wood2="Large",Screws="Screws",Lacquer="Lacquer",Wrap="Wrap",Pallet="Pallet",WoodPallet="Pallet",WoodPallets="Pallet"} do
  local model=Instance.new("Model")
  model.Name=name
  if name:sub(1,4)=="Wood" and kind~="Pallet" then add(model,kind,cargo[kind.."_Oak"].Position,CFrame.identity)
  else add(model,kind,cargo:GetAttribute(kind)+(if kind=="Pallet" then Vector3.zero else up),CFrame.identity) end
  if name=="WoodPallet" or name=="WoodPallets" then
   for layer=0,if name=="WoodPallet" then 1 else 3 do
    for _,y in {-.2,.2} do add(model,"Large",cargo.Large_Oak.Position,CFrame.new(0,(.25+layer*.19)/.28,y/.28)) end
   end
  end
  model.Parent=wares
 end
 wares.Parent=game.ReplicatedStorage
 task.spawn(function()
  local look=Instance.new("HumanoidDescription")
  local skin,shirt=Color3.fromHex("D7A47C"),Color3.fromHex("F6F3EE")
  look.HeadColor=skin look.LeftArmColor=skin look.RightArmColor=skin look.TorsoColor=shirt
  look.LeftLegColor=Color3.fromHex("3B4A5A") look.RightLegColor=look.LeftLegColor
  local ok,model=pcall(function() return players:CreateHumanoidModelFromDescription(look,Enum.HumanoidRigType.R15) end)
  if not ok or not model then warn("WM seller",model) return end
  local root,hum=Crew.clean(model,true)
  model.Name="Seller"
  model.ModelStreamingMode=Enum.ModelStreamingMode.Atomic
  model.PrimaryPart=root
  -- Orange cap and apron.
  local head=model:FindFirstChild("Head")
  local wide=if head then head.Size else Vector3.one
  for _,row in if head then {{Vector3.new(wide.X*1.04,wide.Y*.3,wide.Z*1.04),Vector3.new(0,wide.Y*.4,0)},{Vector3.new(wide.X*.9,.07,wide.Z*.55),Vector3.new(0,wide.Y*.28,-wide.Z*.75)}} else {} do
   local p=Instance.new("Part")
   p.Name="Cap" p.Color=Color3.fromHex("E36124") p.Material=Enum.Material.SmoothPlastic p.Size=row[1]
   p.CanCollide=false p.CanQuery=false p.CanTouch=false p.Massless=true
   local weld=Instance.new("Weld",p)
   weld.Part0=head weld.Part1=p weld.C0=CFrame.new(row[2])
   p.Parent=model
  end
  local chest=model:FindFirstChild("UpperTorso")
  if chest then
   local apron=Instance.new("Part")
   apron.Name="Apron" apron.Color=Color3.fromHex("E36124") apron.Material=Enum.Material.SmoothPlastic
   apron.Size=Vector3.new(chest.Size.X*.82,chest.Size.Y*1.25,.12)
   apron.CanCollide=false apron.CanQuery=false apron.CanTouch=false apron.Massless=true
   local weld=Instance.new("Weld",apron)
   weld.Part0=chest weld.Part1=apron weld.C0=CFrame.new(0,-chest.Size.Y*.18,-chest.Size.Z*.5-.03)
   apron.Parent=model
  end
  root.CFrame=checkout.Parent.CFrame*CFrame.new(0,-1.3/.28+hum.HipHeight+root.Size.Y*.5,-1.75/.28)*CFrame.Angles(0,math.pi,0)
  model.Parent=world.Market
  local idle=Instance.new("Animation")
  idle.AnimationId="rbxassetid://507766388"
  local played,track=pcall(function() return hum.Animator:LoadAnimation(idle) end)
  if played then track.Looped=true track:Play() end
 end)
end
checkout.Parent:SetAttribute("WMTrade","Checkout")
local shopRemote=game.ReplicatedStorage:WaitForChild("WMShop")
local function parked(s)
 for _,bay in bays do
  if bay.owner==s.player and bay.pr.Parent.Parent==world.Market and inside(s,bay)
   and not s.rig.Seat.Occupant and s.rig.Chassis.Anchored then return true end
 end
 return false
end
-- Shop rules: begin. Pure functions, wm02-test-shop checks them against M.act.
local function shopRules(M)
 local R={}
 -- Free places for packages of one size. A large package needs both places of a pair.
 function R.room(d,place,units)
  local taken,slots,n={},M.slots(d,place),0
  for _,b in d.profile.batches do taken[b.locationId]=M.units(b) end
  for i=1,#slots,2 do
   local a,b=taken[slots[i]],taken[slots[i+1]]
   if units==2 then n+=if a or b then 0 else 1
   else n+=if a and b then 0 else math.max(0,2-(a or 0)-(b or 0)) end
  end
  return n
 end
 -- How often an order still goes through, without looking at the money, and the text key of what stops the next one.
 -- keep is the money that has to stay, as in M.act.
 function R.most(d,id,there)
  local order=M.orders[id]
  local keep=if (order.supply or order.count) and not M.hasGoods(d) then M.RESERVE else 0
  if order.count then
   if d.vehicle~=order.vehicle then return 0,"need"..order.vehicle,keep end
   if not there then return 0,"park",keep end
   return if M.used(d,"Rack")>0 then 0 else 1,"noRoom",keep
  end
  if order.place=="Rack" and not there then return 0,"park",keep end
  local n,why=R.room(d,order.place,order.units),"noRoom"
  if order.supply then
   local open=M.open(d,order.supply)
   if not open then return 0,"stocked",keep end
   local left=math.max(0,(open-M.supplied(d,order.supply))//M.supplies[order.supply].uses[order.units])
   if left<n then n,why=left,"stocked" end
  end
  return n,why,keep
 end
 -- Number of an order as the client sent it. Older calls send none and mean one. Nil refuses the order.
 function R.count(d,id,count)
  if count==nil then return 1 end
  local order=M.orders[id]
  if type(count)~="number" or count%1~=0 or count<1 then return nil end
  if count>(if order.count then 1 else M.capacity(d,order.place)//order.units) then return nil end
  return count
 end
 return R
end
-- Shop rules: end
local rules=shopRules(M)
-- Opens the shop, or refreshes the open one after an order (again). Prices and ranges come from the economy, the client only draws them.
local function offer(s,again)
 s.order=(s.order or 0)+1
 s.ticket=s.order
 local there=parked(s)
 local built=s.data.built
 local goods={{id="",icon="Wood",price={30,60},uses={2,4},open=true}}
 for _,kind in {"Screws","Paint","Wrap"} do
  local supply=M.supplies[kind]
  table.insert(goods,{id=kind,icon=if kind=="Paint" then "Lacquer" else kind,price=supply.price,uses=supply.uses,open=M.open(s.data,kind)~=nil,station=({Screws="Assemble",Paint="Paint",Wrap="Pack"})[kind]})
 end
 if built.Truck then
  local order=M.orders.WoodPallet
  table.insert(goods,2,{id="WoodPallet",icon="WoodPallet",price={0,order.price},uses={0,order.count*2},packs=order.count,open=true,single=order.vehicle})
 end
 if built.TruckBig then
  local order=M.orders.WoodPallets
  table.insert(goods,3,{id="WoodPallets",icon="WoodPallets",price={0,order.price},uses={0,order.count*2},packs=order.count,open=true,single=order.vehicle})
 end
 if built.TableSaw then
  local supply=M.supplies.Pallet
  table.insert(goods,{id="Pallet",icon="Pallet",price=supply.price,uses=supply.uses,open=built.TablePack==true,station="TablePack"})
 end
 -- Per place and size: order, how often it still fits, what stops it and the money that has to stay.
 for _,item in goods do
  item.orders={}
  for place,names in {Hand={"NormalHand","LargeHand"},Rack={"NormalRack","Market"}} do
   item.orders[place]={}
   for size=1,2 do
    if item.single and (place=="Hand" or size==1) then continue end
    local id=if item.single then item.id else item.id..names[size]
    local most,why,keep=rules.most(s.data,id,there)
    item.orders[place][tostring(size)]={id=id,most=most,why=why,keep=keep}
   end
  end
 end
 shopRemote:FireClient(s.player,s.ticket,there,goods,again)
end
bind(checkout,function(p)
 local s=sessions[p]
 if not s or not near(p,checkout) then return end
 if not s.rig then say(p,"first") return end
 offer(s)
end)
shopRemote.OnServerEvent:Connect(function(p,id,ticket,count)
 local s=sessions[p]
 if not s or not s.rig or type(id)~="string" then return end
 if id:match("^Shelf%u%a+$") then
  if type(ticket)=="number" and ticket==p:GetAttribute("WMTransferRevision") and near(p,s.shelf) then transact(s,id) end
  return
 end
 if id=="Stow" or id=="Take" then
  if type(ticket)~="number" or ticket~=p:GetAttribute("WMTransferRevision") then return end
  local root=p.Character and p.Character:FindFirstChild("HumanoidRootPart")
  if not root or not p.Character:FindFirstChildOfClass("Humanoid") or p.Character:FindFirstChildOfClass("Humanoid").Health<=0 or s.rig.Seat.Occupant or (root.Position-s.rig.Chassis.Position).Magnitude>16 then return end
  transact(s,id) return
 end
 if not s.ticket or s.ticket~=ticket or not near(p,checkout) then return end
 local order=M.orders[id]
 if not order then return end
 local many=rules.count(s.data,id,count)
 if not many then return end
 s.ticket=nil
 if order.place=="Rack" and not parked(s) then say(p,"park")
 else
  -- The first one runs like any other action, the rest follow the same rule until room, stock or money end.
  local before=s.transfer
  transact(s,id)
  if many>1 and s.transfer~=before then
   for _=2,many do if not M.act(s.data,s.owner,id,time()) then break end end
   sync(s)
  end
 end
 -- Only the new view sends a number. It stays open and needs the next ticket.
 if count~=nil then offer(s,true) end
end)
local function release(bay)
 if bay.owner and bay.owner.Parent then bay.owner:SetAttribute("WMBay",nil) end
 bay.owner=nil
end
players.PlayerRemoving:Connect(function(p)
 local s=sessions[p]
 if not s then return end
 sessions[p]=nil
 shopWith.leave(s)
 for _,bay in bays do if bay.owner==p then release(bay) end end
 task.spawn(function() Ranks.write(p,M.scores(s.data)) Ranks.forget(p) end)
 s.plot:SetAttribute("Owner",nil)
 s.folder:Destroy()
 if s.site then s.site.Parent=s.plot end
 if s.earth then s.earth.Parent=s.plot end
 s.save.close()
 saves[s.save]=nil
end)
game:BindToClose(function()
 for save in saves do task.spawn(save.close) end
 local limit=os.clock()+25
 while (next(saves) or next(joining)) and os.clock()<limit do
  for save in saves do if save.done then saves[save]=nil end end
  task.wait(.1)
 end
end)
local recover=game.ReplicatedStorage:WaitForChild("WMRecover")
recover.OnServerEvent:Connect(function(p)
 local s=sessions[p]
 if not s or not s.rig then return end
 if time()<(s.nextRecovery or 0) then
  if s.recovered then s.recovered=nil say(p,"recoverWait") end
  return
 end
 s.nextRecovery=time()+2
 if s.rig.Seat.Occupant then say(p,"off") return end
 local here=s.rig.Chassis.Position
 local params=OverlapParams.new()
 params.FilterType=Enum.RaycastFilterType.Exclude
 params.FilterDescendantsInstances={world.WMGround,s.rig}
 params.RespectCanCollide=true
 local distance,best=math.huge,nil
 for _,cf in world.RoadCandidates:GetAttributes() do
  local dist=(cf.Position-here).Magnitude
  if dist<distance and #workspace:GetPartBoundsInBox(cf*CFrame.new(0,4,if s.data.vehicle=="TruckBig" then 9.7 elseif s.data.vehicle=="Truck" then 2.4 else 0),(if s.data.vehicle=="Quad" then Vector3.new(6,7,10) elseif s.data.vehicle=="Truck" then Vector3.new(9,10,31) elseif s.data.vehicle=="TruckBig" then Vector3.new(10,12,42) else Vector3.new(8,8,22)),params)==0 then
   distance,best=dist,cf
  end
 end
 if not best then say(p,"noRoad") return end
 s.nextRecovery=time()+15 s.recovered=true
 V.put(s.rig,best*CFrame.new(0,V.ASPHALT/.28+(s.rig:GetAttribute("Height") or 1.785714),0))
 V.display(s,true)
 say(p,"rescued")
end)
local function updateBays()
 -- Clear stale owners before assigning any new space, including reverse moves.
 for _,bay in bays do
  if bay.owner and not inside(sessions[bay.owner],bay) then release(bay) end
 end
 for _,bay in bays do
  if not bay.owner then
   for p,s in sessions do
    if inside(s,bay) then
     bay.owner=p
     p:SetAttribute("WMBay",bay.pr.Parent.Parent.Name..bay.pr.Parent.Name:sub(-1))
     break
    end
   end
  end
 end
 -- A bay also stays taken by a parked vehicle that is not in use right now.
 for _,bay in bays do
  local by=bay.owner
  if not by then
   for p,s in sessions do
    for _,rig in s.rigs do if standing(rig,bay) then by=p end end
   end
  end
  local id=if by then by.UserId else nil
  if bay.pr.Parent:GetAttribute("WMReserved")~=id then bay.pr.Parent:SetAttribute("WMReserved",id) end
 end
end
-- Developer panel, only the creator of the game gets it.
if script:FindFirstChild("Dev") then
 task.spawn(function() require(script.Dev).open({sessions=sessions,M=M,V=V,Ranks=Ranks,sync=sync,construct=construct,clearPlot=clearPlot,pos=pos,world=world}) end)
end
world.WMEntry.Enabled=true
workspace.SpawnLocation.Enabled=false
players.PlayerAdded:Connect(join)
-- Friends on the server, looked up again every fifteen seconds. Roblox caches the answers.
task.spawn(function()
 while task.wait(15) do
  for p,s in table.clone(sessions) do
   if sessions[p]~=s then continue end
   local n=run:IsStudio() and workspace:GetAttribute("WMTestMates") or 0
   for _,other in players:GetPlayers() do
    if other==p or other.UserId<=0 or p.UserId<=0 then continue end
    -- The last answer counts while Roblox does not give a new one.
    local ok,yes=pcall(p.IsFriendsWithAsync,p,other.UserId)
    if ok then s.friendly[other.UserId]=yes end
    if s.friendly[other.UserId] then n+=1 end
   end
   if sessions[p]~=s or n==(s.data.mates or 0) then continue end
   local before=M.mateGain(s.data)
   s.data.mates=n
   sync(s)
   if M.mateGain(s.data)>before then say(p,"mates",M.mateGain(s.data)) end
  end
 end
end)
for _,p in players:GetPlayers() do task.spawn(join,p) end
task.spawn(function()
 -- Goods show every move at once. The figures of the HUD follow twice a second, own actions at once.
 local function work(s)
  local moved=next(s.crew) and Crew.step(s,time())
  moved=M.line(s.data,time()) or moved
  moved=Lift.step(s,time()) or moved
  moved=Visitors.step(s,time(),not s.dockTaken,brand) or moved
  if s.masterPaid then say(s.player,"masterSold",s.masterPaid) s.masterPaid=nil end
  if moved then s.dirty=true end
  if s.dirty and os.clock()>=(s.nextSync or 0) then sync(s) return end
  if moved and s.rig then V.display(s) end
  if os.clock()>=(s.nextLine or 0) then s.nextLine=os.clock()+.3 syncLine(s) end
 end
 -- Every factory has its own turn, at most two in one frame, the longest waiting one first.
 while run.Heartbeat:Wait() do
  for _=1,2 do
   local now,due=os.clock(),nil
   for _,s in sessions do
    if s.folder.Parent and (s.nextWork or 0)<=now and (not due or (s.nextWork or 0)<(due.nextWork or 0)) then due=s end
   end
   if not due then break end
   due.nextWork=now+.15
   guard(due,work,due)
  end
 end
end)
-- The office looks at the stock every five seconds and never faster than the economy allows. New days start here, too.
task.spawn(function()
 while task.wait(5) do
  for _,s in table.clone(sessions) do
   if not s.folder.Parent then continue end
   guard(s,function()
    local fresh=M.targetStep(s.data,os.time())
    if M.autoStep(s.data,time()) or fresh then sync(s) else syncFinal(s) end
   end)
  end
 end
end)
Ranks.start(function()
 local list={}
 for p,s in sessions do list[p]=M.scores(s.data) end
 return list
end)
do -- Board beside the loading bays of the dealer. Everybody comes past it.
 local board=kit:FindFirstChild("Board5")
 if board then
  local group=Instance.new("Model")
  group.Name="RankBoard"
  local at=CFrame.new(V.board[1],V.board[2],V.board[3])*CFrame.Angles(0,math.rad(V.board[4]),0)
  for _,o in board:GetChildren() do
   local mesh=o:Clone()
   mesh.CFrame=at*o.CFrame
   mesh.Parent=group
  end
  part(group,"Hull",at*CFrame.new(0,V.BOARD[3]*.5/.28,0),Vector3.new(V.BOARD[1],V.BOARD[3],V.BOARD[2]),true)
  local screens={}
  for i,row in V.panels do
   screens[i]=part(group,"Screen"..i,at*CFrame.new(row[1]/.28,row[3]/.28,-row[2]/.28)*CFrame.Angles(0,math.pi,0),Vector3.new(row[4],row[5],.01),false)
  end
  group.Parent=world
  Ranks.board(screens)
 end
end
-- Signal of a dock: red while any vehicle stands in it.
local function signals()
 for _,s in sessions do
  for i,at in V.docks do
   local group=s.folder:FindFirstChild("Dock"..i)
   if not group then continue end
   local spot=real(s.plot,at[1],at[2],0)
   local taken,own=false,false
   for _,other in sessions do
    for _,rig in other.rigs do
     local chassis=V.bed(rig)
     if not chassis then continue end
     local rel=spot:PointToObjectSpace(chassis.Position)*.28
     if math.abs(rel.X)<5.5 and math.abs(rel.Z)<2.2 then taken=true own=own or other==s end
    end
   end
   -- Only the owner's vehicles hold up his deliveries. The vehicle of a visitor just turns the light red.
   if i==1 then s.dockTaken=own taken=taken or s.data.visitor~=nil end
   local state=if taken then "Taken" else "Free"
   if group:GetAttribute("State")~=state then group:SetAttribute("State",state) end
  end
 end
end
while task.wait(.3) do
 for p,s in table.clone(sessions) do if s.folder.Parent then guard(s,restore,s) guard(s,pickVehicle,p,s) end end
 signals()
 updateBays()
end

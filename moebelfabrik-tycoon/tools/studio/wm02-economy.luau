-- WM-02 economy: two hand lines, crew, shelves, vehicles (R0-03), automatic lines (R1-01), second hall (R2-01), third hall and central storage (R3-01), fourth hall (R4-01), final programme (R5-01). One Factory.State profile per owner.
local State=require(game.ServerScriptService.Factory.State)
local M={}
local prices={
 Base=15,Left=10,Right=10,Back=12,Front=18,Roof=25,Fence=12,Yard=15,
 LeftGlass=6,RightGlass=6,FrontGlass=6,BackGlass=6,Trim=8,Safety=5,
 Lights=10,Skylights=12,Fans=9,Gate=15,Posts=10,Plants=8,Lines=5,Shelf=12,
 Sand=25,Assemble=35,Paint=45,Pack=60,
 Shelf2=40,Shelf3=80,Shelf4=140,Pickup=180,Van=420,
 ChairSaw=60,ChairSand=70,ChairAssemble=90,ChairPaint=120,ChairPack=150,
 TableSaw=400,TableSand=350,TableAssemble=500,TablePaint=550,TablePack=600,
 TableSaw2=250,TableSand2=250,TableAssemble2=400,TablePaint2=350,TablePack2=300,
 PalletIn=250,Truck=1500,TableLink=400,Office=300,
 H2Base=800,H2Left=400,H2Right=400,H2Front=400,H2Back=400,H2Roof=900,H2Gate=400,H2Lights=300,
 ClosetSaw=1200,ClosetSand=1000,ClosetAssemble=1500,ClosetPaint=1600,ClosetPack=1800,
 ClosetSaw2=700,ClosetSand2=700,ClosetAssemble2=1000,ClosetPaint2=900,ClosetPack2=800,
 ClosetIn=600,HallShelf=300,HirePorter=900,PorterJack=1200,WoodRack=700,Lift=2500,TruckBig=6000,Office2=1200,
 H3Base=2000,H3Left=1000,H3Right=1000,H3Front=1000,H3Back=1000,H3Roof=2200,H3Gate=1000,H3Lights=800,
 SofaSaw=3000,SofaSand=2600,SofaAssemble=3800,SofaPaint=4000,SofaPack=4400,SofaIn=1500,
 VitrineSaw=2400,VitrineSand=2200,VitrineAssemble=3200,VitrinePaint=3400,VitrinePack=3800,VitrineIn=1500,
 HallMore=600,HallMoreB=1600,HallMoreC=4000,
 HallShelfB=800,HirePorterB=2200,PorterJackB=2800,
 ZBase=2500,ZWalls=3000,ZRoof=2500,ZLights=800,ZRack=2000,Dock1=2500,Dock2=3500,Lift2=5000,Palletizer=6000,
 H4Base=5000,H4Left=2500,H4Right=2500,H4Front=2500,H4Back=2500,H4Roof=5500,H4Gate=2500,H4Lights=2000,
 BedSaw=7500,BedSand=6500,BedAssemble=9500,BedPaint=10000,BedPack=11000,BedIn=3500,
 DresserSaw=6000,DresserSand=5500,DresserAssemble=8000,DresserPaint=8500,DresserPack=9500,DresserIn=3500,
 HallShelfC=2000,HirePorterC=5500,PorterJackC=7000,
 KBase=6000,KWalls=7500,KRoof=6000,KLights=2000,KShelf=3000,KTill=2500,KDesk=2500,
 HireCashier=6000,HireHandout=6000,HireStocker=8000,OrderDesk=4000,DriverTruck=25000
}
-- More room for large orders. Nobody has to buy these: they do not count for the restart.
M.optional=table.freeze({Shelf3=true,Shelf4=true,HallMore=true,HallMoreB=true,HallMoreC=true})
-- Purchases that open after a restart, with the run they need.
local since={PalletIn=1,Truck=1,TableLink=1,Office=1,HallMore=2,HallMoreB=3,HallMoreC=4}
for _,id in {"H2Base","H2Left","H2Right","H2Front","H2Back","H2Roof","H2Gate","H2Lights","ClosetIn","HallShelf","HirePorter","PorterJack","WoodRack","Lift","TruckBig","Office2"} do since[id]=2 end
for _,id in {"H3Base","H3Left","H3Right","H3Front","H3Back","H3Roof","H3Gate","H3Lights","SofaIn","VitrineIn","HallShelfB","HirePorterB","PorterJackB",
 "ZBase","ZWalls","ZRoof","ZLights","ZRack","Dock1","Dock2","Lift2","Palletizer"} do since[id]=3 end
for _,id in {"H4Base","H4Left","H4Right","H4Front","H4Back","H4Roof","H4Gate","H4Lights","BedIn","DresserIn","HallShelfC","HirePorterC","PorterJackC",
 "KBase","KWalls","KRoof","KLights","KShelf","KTill","KDesk","HireCashier","HireHandout","HireStocker","OrderDesk","DriverTruck"} do since[id]=4 end
local needs={
 Base={},Fence={},Yard={},Left={"Base"},Right={"Base"},Front={"Base"},Back={"Base"},
 Roof={"Left","Right","Front","Back"},LeftGlass={"Left"},RightGlass={"Right"},
 FrontGlass={"Front"},BackGlass={"Back"},Trim={"Front"},Safety={"Front"},
 Gate={"Roof"},Lights={"Roof"},Skylights={"Roof"},Fans={"Roof"},
 Posts={"Yard"},Plants={"Yard"},Lines={"Yard"},Shelf={"Base"},
 Sand={},Assemble={"Sand"},Paint={"Assemble"},Pack={"Paint"},
 Shelf2={"Shelf"},Shelf3={"Shelf2"},Shelf4={"Shelf3"},HallMore={"HallShelf"},HallMoreB={"HallShelfB"},HallMoreC={"HallShelfC"},Pickup={"Yard"},Van={"Pickup"},
 ChairSaw={"Pack","Base"},ChairSand={"ChairSaw"},ChairAssemble={"ChairSand"},ChairPaint={"ChairAssemble"},ChairPack={"ChairPaint"},
 TableSaw={"Roof"},TableSand={"TableSaw"},TableAssemble={"TableSand"},TablePaint={"TableAssemble"},TablePack={"TablePaint"},
 PalletIn={"TableSaw"},Truck={"Van"},TableLink={"TablePack","ChairPack"},Office={"Roof"},
 H2Base={"Roof"},H2Left={"H2Base"},H2Right={"H2Base"},H2Front={"H2Base"},H2Back={"H2Base"},
 H2Roof={"H2Left","H2Right","H2Front","H2Back"},H2Gate={"H2Roof"},H2Lights={"H2Roof"},
 ClosetSaw={"H2Roof"},ClosetSand={"ClosetSaw"},ClosetAssemble={"ClosetSand"},ClosetPaint={"ClosetAssemble"},ClosetPack={"ClosetPaint"},
 ClosetIn={"ClosetSaw"},HallShelf={"H2Base"},HirePorter={"HallShelf","ClosetAssemble"},PorterJack={"HirePorter"},
 WoodRack={"ClosetIn"},Lift={"WoodRack"},TruckBig={"Truck","Lift"},Office2={"Office"},
 H3Base={"H2Roof"},H3Left={"H3Base"},H3Right={"H3Base"},H3Front={"H3Base"},H3Back={"H3Base"},
 H3Roof={"H3Left","H3Right","H3Front","H3Back"},H3Gate={"H3Roof"},H3Lights={"H3Roof"},
 SofaIn={"SofaSaw"},VitrineIn={"VitrineSaw"},HallShelfB={"H3Base"},HirePorterB={"HallShelfB","SofaAssemble"},PorterJackB={"HirePorterB"},
 ZBase={"TruckBig"},ZWalls={"ZBase"},ZRoof={"ZWalls"},ZLights={"ZRoof"},ZRack={"ZRoof"},Dock1={"ZRack"},Dock2={"Dock1"},
 Lift2={"Dock1","SofaIn"},Palletizer={"SofaPack","VitrinePack"},
 H4Base={"H3Roof"},H4Left={"H4Base"},H4Right={"H4Base"},H4Front={"H4Base"},H4Back={"H4Base"},
 H4Roof={"H4Left","H4Right","H4Front","H4Back"},H4Gate={"H4Roof"},H4Lights={"H4Roof"},
 BedIn={"BedSaw"},DresserIn={"DresserSaw"},HallShelfC={"H4Base"},HirePorterC={"HallShelfC","BedAssemble"},PorterJackC={"HirePorterC"},
 KBase={"H3Roof"},KWalls={"KBase"},KRoof={"KWalls"},KLights={"KRoof"},KShelf={"KRoof"},KTill={"KRoof"},KDesk={"KRoof"},
 HireCashier={"KShow1"},HireHandout={"KShow1"},HireStocker={"KShow1","Lift2"},OrderDesk={"Office2","Dock1"},DriverTruck={"OrderDesk"}
}
-- Display places of the furniture market, one after the other.
for i=1,8 do
 prices["KShow"..i]=1000+500*i since["KShow"..i]=4
 needs["KShow"..i]=if i==1 then {"KShelf","KTill","KDesk"} else {"KShow"..i-1}
end
for name,row in {Sofa={"H3Roof",1800},Vitrine={"H3Roof",1500},Bed={"H4Roof",4500},Dresser={"H4Roof",3800}} do
 local last=row[1]
 for _,part in {"Saw","Sand","Assemble","Paint","Pack"} do
  local id=name..part
  needs[id]={last} last=id
  prices[id.."2"]=row[2]
 end
end
-- Last run (R5-01): top level and luxury finish per automatic line, reorders, villa and monument.
M.programme=table.freeze({"Table","Closet","Vitrine","Dresser","Sofa","Bed"})
for i,name in M.programme do
 prices[name.."Max"]=90000+30000*i prices[name.."Lux"]=150000+50000*i
 needs[name.."Max"]={name.."Saw2",name.."Sand2",name.."Assemble2",name.."Paint2",name.."Pack2"}
 needs[name.."Lux"]={name.."Max"}
 since[name.."Max"]=5 since[name.."Lux"]=5
end
M.villa=table.freeze({"VBase","VHouse","VGarden","VPool","VCar"})
for i,id in M.villa do
 prices[id]=({500000,1500000,750000,1000000,1250000})[i]
 needs[id]={if i==1 then "H4Roof" else M.villa[i-1]} since[id]=5
end
prices.Statue=2500000 needs.Statue={"VHouse"} since.Statue=5
prices.AutoOrder=100000 needs.AutoOrder={"DriverTruck"} since.AutoOrder=5
M.RESERVE=60
-- Supplies: price and uses per normal and large package. limit is per station and covers stock plus unopened packages.
M.supplies=table.freeze({
 Screws={stage="Schrauben",price={10,36},uses={10,40},limit=80},
 Paint={stage="Lack",price={20,72},uses={8,32},limit=64},
 Wrap={stage="Verpackung",price={10,36},uses={5,20},limit=40},
 Pallet={stage="Leerpalette",price={15,28},uses={1,2},limit=10}
})
-- order is the stool line, chairs the second one. all lists every station.
M.order=table.freeze({"Saw","Sand","Assemble","Paint","Pack"})
M.chairs=table.freeze({"ChairSaw","ChairSand","ChairAssemble","ChairPaint","ChairPack"})
M.auto=table.freeze({"TableSaw","TableSand","TableAssemble","TablePaint","TablePack"})
M.closet=table.freeze({"ClosetSaw","ClosetSand","ClosetAssemble","ClosetPaint","ClosetPack"})
M.sofa=table.freeze({"SofaSaw","SofaSand","SofaAssemble","SofaPaint","SofaPack"})
M.vitrine=table.freeze({"VitrineSaw","VitrineSand","VitrineAssemble","VitrinePaint","VitrinePack"})
M.bed=table.freeze({"BedSaw","BedSand","BedAssemble","BedPaint","BedPack"})
M.dresser=table.freeze({"DresserSaw","DresserSand","DresserAssemble","DresserPaint","DresserPack"})
for list,run in {[M.auto]=1,[M.closet]=2,[M.sofa]=3,[M.vitrine]=3,[M.bed]=4,[M.dresser]=4} do for _,id in list do needs[id.."2"]={list[5]} since[id]=run since[id.."2"]=run end end
M.all={}
for _,list in {M.order,M.chairs} do for _,id in list do table.insert(M.all,id) end end
table.freeze(M.all)
-- Every station has one work place and one output. from and to are the stages of M.stage, uses is the
-- supply per unit of the package. A normal package is one unit and makes two pieces.
M.stations=table.freeze({
 Saw={work="Bench",out="Output",from="Holzpaket",to="Bausatz",seconds=State.SAW.durationSeconds},
 Sand={work="SandWork",out="SandOut",from="Bausatz",to="Geschliffen",seconds=6},
 Assemble={work="AssembleWork",out="AssembleOut",from="Geschliffen",to="Rohhocker",seconds=8,supply="Screws",uses=2},
 Paint={work="PaintWork",out="PaintOut",from="Rohhocker",to="Fertig",seconds=6,supply="Paint",uses=2},
 Pack={work="PackWork",out="PackOut",from="Fertig",to="Karton",seconds=4,supply="Wrap",uses=2},
 ChairSaw={work="ChairSawWork",out="ChairSawOut",from="Holzpaket",to="StuhlBausatz",seconds=8},
 ChairSand={work="ChairSandWork",out="ChairSandOut",from="StuhlBausatz",to="StuhlGeschliffen",seconds=8},
 ChairAssemble={work="ChairAssembleWork",out="ChairAssembleOut",from="StuhlGeschliffen",to="Rohstuhl",seconds=10,supply="Screws",uses=4},
 ChairPaint={work="ChairPaintWork",out="ChairPaintOut",from="Rohstuhl",to="StuhlFertig",seconds=8,supply="Paint",uses=4},
 ChairPack={work="ChairPackWork",out="ChairPackOut",from="StuhlFertig",to="StuhlKarton",seconds=6,supply="Wrap",uses=4},
 -- fast is the time after the upgrade.
 TableSaw={auto=true,work="TableSawWork",out="TableSawOut",from="Holzpaket",to="TischBausatz",seconds=8,fast=5},
 TableSand={auto=true,work="TableSandWork",out="TableSandOut",from="TischBausatz",to="TischGeschliffen",seconds=8,fast=5},
 TableAssemble={auto=true,work="TableAssembleWork",out="TableAssembleOut",from="TischGeschliffen",to="Rohtisch",seconds=14,fast=8,supply="Screws",uses=4},
 TablePaint={auto=true,work="TablePaintWork",out="TablePaintOut",from="Rohtisch",to="TischFertig",seconds=10,fast=6,supply="Paint",uses=4},
 TablePack={auto=true,work="TablePackWork",out="TablePackOut",from="TischFertig",to="TischKarton",seconds=8,fast=5,supply="Wrap",uses=4},
 ClosetSaw={auto=true,work="ClosetSawWork",out="ClosetSawOut",from="Holzpaket",to="SchrankBausatz",seconds=10,fast=6},
 ClosetSand={auto=true,work="ClosetSandWork",out="ClosetSandOut",from="SchrankBausatz",to="SchrankGeschliffen",seconds=10,fast=6},
 ClosetAssemble={auto=true,work="ClosetAssembleWork",out="ClosetAssembleOut",from="SchrankGeschliffen",to="Rohschrank",seconds=18,fast=10,supply="Screws",uses=6},
 ClosetPaint={auto=true,work="ClosetPaintWork",out="ClosetPaintOut",from="Rohschrank",to="SchrankFertig",seconds=12,fast=7,supply="Paint",uses=6},
 ClosetPack={auto=true,work="ClosetPackWork",out="ClosetPackOut",from="SchrankFertig",to="SchrankKarton",seconds=10,fast=6,supply="Wrap",uses=6},
 SofaSaw={auto=true,work="SofaSawWork",out="SofaSawOut",from="Holzpaket",to="SofaBausatz",seconds=12,fast=7},
 SofaSand={auto=true,work="SofaSandWork",out="SofaSandOut",from="SofaBausatz",to="SofaGeschliffen",seconds=12,fast=7},
 SofaAssemble={auto=true,work="SofaAssembleWork",out="SofaAssembleOut",from="SofaGeschliffen",to="Rohsofa",seconds=22,fast=12,supply="Screws",uses=8},
 SofaPaint={auto=true,work="SofaPaintWork",out="SofaPaintOut",from="Rohsofa",to="SofaFertig",seconds=14,fast=8,supply="Paint",uses=8},
 SofaPack={auto=true,work="SofaPackWork",out="SofaPackOut",from="SofaFertig",to="SofaKarton",seconds=12,fast=7,supply="Wrap",uses=8},
 VitrineSaw={auto=true,work="VitrineSawWork",out="VitrineSawOut",from="Holzpaket",to="VitrineBausatz",seconds=10,fast=6},
 VitrineSand={auto=true,work="VitrineSandWork",out="VitrineSandOut",from="VitrineBausatz",to="VitrineGeschliffen",seconds=10,fast=6},
 VitrineAssemble={auto=true,work="VitrineAssembleWork",out="VitrineAssembleOut",from="VitrineGeschliffen",to="Rohvitrine",seconds=18,fast=10,supply="Screws",uses=6},
 VitrinePaint={auto=true,work="VitrinePaintWork",out="VitrinePaintOut",from="Rohvitrine",to="VitrineFertig",seconds=12,fast=7,supply="Paint",uses=6},
 VitrinePack={auto=true,work="VitrinePackWork",out="VitrinePackOut",from="VitrineFertig",to="VitrineKarton",seconds=10,fast=6,supply="Wrap",uses=6},
 BedSaw={auto=true,work="BedSawWork",out="BedSawOut",from="Holzpaket",to="BettBausatz",seconds=13,fast=8},
 BedSand={auto=true,work="BedSandWork",out="BedSandOut",from="BettBausatz",to="BettGeschliffen",seconds=13,fast=8},
 BedAssemble={auto=true,work="BedAssembleWork",out="BedAssembleOut",from="BettGeschliffen",to="Rohbett",seconds=24,fast=13,supply="Screws",uses=8},
 BedPaint={auto=true,work="BedPaintWork",out="BedPaintOut",from="Rohbett",to="BettFertig",seconds=15,fast=9,supply="Paint",uses=8},
 BedPack={auto=true,work="BedPackWork",out="BedPackOut",from="BettFertig",to="BettKarton",seconds=13,fast=8,supply="Wrap",uses=8},
 DresserSaw={auto=true,work="DresserSawWork",out="DresserSawOut",from="Holzpaket",to="KommodeBausatz",seconds=11,fast=7},
 DresserSand={auto=true,work="DresserSandWork",out="DresserSandOut",from="KommodeBausatz",to="KommodeGeschliffen",seconds=11,fast=7},
 DresserAssemble={auto=true,work="DresserAssembleWork",out="DresserAssembleOut",from="KommodeGeschliffen",to="Rohkommode",seconds=19,fast=11,supply="Screws",uses=6},
 DresserPaint={auto=true,work="DresserPaintWork",out="DresserPaintOut",from="Rohkommode",to="KommodeFertig",seconds=13,fast=8,supply="Paint",uses=6},
 DresserPack={auto=true,work="DresserPackWork",out="DresserPackOut",from="KommodeFertig",to="KommodeKarton",seconds=11,fast=7,supply="Wrap",uses=6}
})
-- Everything that takes supplies: limit is its stock, part the purchase it belongs to.
M.fills={TablePallet={supply="Pallet",limit=10,part="TablePack"},ClosetPallet={supply="Pallet",limit=10,part="ClosetPack"},
 SofaPallet={supply="Pallet",limit=10,part="SofaPack"},VitrinePallet={supply="Pallet",limit=10,part="VitrinePack"},
 BedPallet={supply="Pallet",limit=10,part="BedPack"},DresserPallet={supply="Pallet",limit=10,part="DresserPack"}}
M.fillers={}
local every={M.order,M.chairs,M.auto,M.closet,M.sofa,M.vitrine,M.bed,M.dresser}
for _,list in every do
 for _,id in list do
  local kind=M.stations[id].supply
  if kind then
   M.fills[id]={supply=kind,limit=M.supplies[kind].limit*(if M.stations[id].auto then 3 else 1),part=id}
   table.insert(M.fillers,id)
  end
 end
end
for _,id in {"TablePallet","ClosetPallet","SofaPallet","VitrinePallet","BedPallet","DresserPallet"} do table.insert(M.fillers,id) end
for i,id in M.all do
 local hire="Hire"..id
 prices[hire]=({50,60,80,100,120,90,100,120,140,160})[i]
 -- Crew fetches from the shelf and stores there, so it needs one.
 needs[hire]=if id=="Saw" then {"Shelf"} else {id,"Shelf"}
end
M.prices=table.freeze(prices)
-- total counts the first run, totalOf the run of the owner.
M.total=0
for id in M.prices do assert(needs[id]) if not since[id] and not M.optional[id] then M.total+=1 end end
local function open(s,id) return M.legacy(s).run>=(since[id] or 0) end
M.unlocked=open
function M.totalOf(s)
 local n=0
 for id in M.prices do if open(s,id) and not M.optional[id] then n+=1 end end
 return n
end
-- Restart (RB-01): cash, first sales and every purchase of the run. A run without an entry is the last one so far.
-- Bonus of the dealer for goods that arrive without a hard hit, in percent.
M.CAREFUL=5
M.runs=table.freeze({[0]=table.freeze({money=2500,gems=10,goals=table.freeze({"Karton","StuhlKarton"})}),
 [1]=table.freeze({money=20000,gems=15,goals=table.freeze({"TischKarton"})}),
 [2]=table.freeze({money=100000,gems=20,goals=table.freeze({"SchrankKarton"})}),
 [3]=table.freeze({money=400000,gems=25,goals=table.freeze({"SofaKarton","VitrineKarton"})}),
 [4]=table.freeze({money=1500000,gems=50,goals=table.freeze({"BettKarton","KommodeKarton","MarketSale"})})})
-- Permanent perks. step is dollars for Start and percent for the others.
M.perks=table.freeze({Start={cost={2,4,6,10,15},step=100},Sale={cost={3,5,8,12,18},step=5},Hands={cost={2,4,6,10,15},step=10},Crew={cost={3,5,8,12,18},step=10}})
M.perkOrder=table.freeze({"Start","Sale","Hands","Crew"})
local fresh=table.freeze({run=0,gems=0,perks=table.freeze({}),goals=table.freeze({})})
function M.legacy(s) return s.progress.rebirth or fresh end
local function gain(s,id) return (M.legacy(s).perks[id] or 0)*M.perks[id].step end
-- Dealer value per stage for a normal and a large package.
local values={
 Bausatz={42,85},Geschliffen={50,100},Rohhocker={62,125},Fertig={80,160},Karton={97,195},
 StuhlBausatz={46,93},StuhlGeschliffen={58,117},Rohstuhl={78,157},StuhlFertig={104,209},StuhlKarton={130,261},
 TischBausatz={60,120},TischGeschliffen={75,150},Rohtisch={100,200},TischFertig={135,270},TischKarton={168,336},
 SchrankBausatz={75,150},SchrankGeschliffen={95,190},Rohschrank={130,260},SchrankFertig={180,360},SchrankKarton={230,460},
 SofaBausatz={110,220},SofaGeschliffen={140,280},Rohsofa={190,380},SofaFertig={265,530},SofaKarton={340,680},
 VitrineBausatz={90,180},VitrineGeschliffen={115,230},Rohvitrine={155,310},VitrineFertig={215,430},VitrineKarton={275,550},
 BettBausatz={150,300},BettGeschliffen={190,380},Rohbett={255,510},BettFertig={350,700},BettKarton={450,900},
 KommodeBausatz={120,240},KommodeGeschliffen={155,310},Rohkommode={210,420},KommodeFertig={285,570},KommodeKarton={365,730}
}
-- Luxury cartons: the packing machine turns the painted furniture into them once the line has the finish.
local luxuryOf,basicOf={},{}
for kind,stage in {Table="TischKarton",Closet="SchrankKarton",Sofa="SofaKarton",Vitrine="VitrineKarton",Bed="BettKarton",Dresser="KommodeKarton"} do
 local fine=stage:gsub("Karton$","LuxusKarton")
 values[fine]={values[stage][1]*1.6//1,values[stage][2]*1.6//1}
 luxuryOf[kind]=fine basicOf[fine]=stage
end
M.luxuryOf,M.basicOf=table.freeze(luxuryOf),table.freeze(basicOf)
-- One-time help for the first sale of each stage in the tutorial. It pays for the next station as long as nothing else is bought.
M.bonus=table.freeze({10,15,40,35,50})
-- Faster start (F1), only in the tutorial and so only in the first run: the sales up to GIFTS bring the next wood package
-- along, a new station comes with supplies for two large packages, and every lesson opens a few parts of the hall.
M.GIFTS=4
M.extras=table.freeze({{"Base"},{"Left","Right"},{"Back","Front"},{"Roof","Shelf"},{"Yard","Fence"}})
-- Parts only open while this much stays: a large wood package and the dearest small supply.
M.KEEP=80
-- Position of a stage in its line, the stations before it, and the stage State knows for it.
local ranks,made,raw={Holzpaket=1},{Holzpaket={}},{Holzpaket="Holzpaket"}
local plain={"Bausatz","Bausatz","Rohhocker","Fertig","Karton"}
local previous={}
for _,list in every do
 for i,id in list do
  local to=M.stations[id].to
  ranks[to]=i+1
  raw[to]=plain[i]
  made[to]=table.move(list,1,i,1,{})
  previous[id]=list[i-1]
 end
end
for fine,stage in basicOf do ranks[fine]=ranks[stage] raw[fine]=raw[stage] made[fine]=made[stage] end
local sales={}
for stage in values do table.insert(sales,stage) end
table.sort(sales,function(a,b) return values[a][1]>values[b][1] end)
local worth={Holzpaket=#sales+1}
for i,stage in sales do worth[stage]=i end
-- State only knows the stages of the stool. The package id carries the rest: LargeSanded12, NormalScrews7,
-- NormalChair4, NormalChairsanded4 and the same for tables.
local others={
 Chair={Bausatz="StuhlBausatz",Rohhocker="Rohstuhl",Fertig="StuhlFertig",Karton="StuhlKarton"},
 Table={Bausatz="TischBausatz",Rohhocker="Rohtisch",Fertig="TischFertig",Karton="TischKarton"},
 Closet={Bausatz="SchrankBausatz",Rohhocker="Rohschrank",Fertig="SchrankFertig",Karton="SchrankKarton"},
 Sofa={Bausatz="SofaBausatz",Rohhocker="Rohsofa",Fertig="SofaFertig",Karton="SofaKarton"},
 Vitrine={Bausatz="VitrineBausatz",Rohhocker="Rohvitrine",Fertig="VitrineFertig",Karton="VitrineKarton"},
 Bed={Bausatz="BettBausatz",Rohhocker="Rohbett",Fertig="BettFertig",Karton="BettKarton"},
 Dresser={Bausatz="KommodeBausatz",Rohhocker="Rohkommode",Fertig="KommodeFertig",Karton="KommodeKarton"}
}
others.Chairsanded=table.clone(others.Chair) others.Chairsanded.Bausatz="StuhlGeschliffen"
others.Tablesanded=table.clone(others.Table) others.Tablesanded.Bausatz="TischGeschliffen"
others.Closetsanded=table.clone(others.Closet) others.Closetsanded.Bausatz="SchrankGeschliffen"
others.Sofasanded=table.clone(others.Sofa) others.Sofasanded.Bausatz="SofaGeschliffen"
others.Vitrinesanded=table.clone(others.Vitrine) others.Vitrinesanded.Bausatz="VitrineGeschliffen"
others.Bedsanded=table.clone(others.Bed) others.Bedsanded.Bausatz="BettGeschliffen"
others.Dressersanded=table.clone(others.Dresser) others.Dressersanded.Bausatz="KommodeGeschliffen"
for kind,fine in luxuryOf do others[kind.."luxe"]={Karton=fine} end
-- Kind of furniture per stage, for the statistics.
local kinds={}
for _,kind in {"Chair","Table","Closet","Sofa","Vitrine","Bed","Dresser"} do for _,name in {kind,kind.."sanded",kind.."luxe"} do for _,stage in others[name] or {} do kinds[stage]=kind end end end
local function kindOf(b) return b.id:match("^%u%l+(%u%l+)%d+$") end
function M.stage(b)
 local kind=kindOf(b)
 if M.supplies[kind] then return M.supplies[kind].stage end
 if kind=="Sanded" and b.stage=="Bausatz" then return "Geschliffen" end
 return others[kind] and others[kind][b.stage] or b.stage
end
local function known(b)
 local size,kind=b.id:match("^(%u%l+)(%u?%l*)%d+$")
 if size~="Normal" and size~="Large" or b.recipeId~="Hocker01" then return false end
 if kind=="" then return b.stage=="Holzpaket" or b.stage=="Bausatz" end
 if kind:find("luxe$") then return others[kind]~=nil and b.stage=="Karton" end
 if others[kind] and not kind:find("sanded$") then return b.stage=="Bausatz" end
 if kind=="Sanded" or others[kind] then return b.stage~="Holzpaket" end
 return M.supplies[kind]~=nil and b.stage=="Holzpaket"
end
local before={"Holzpaket","Bausatz"}
local all={"Holzpaket","Bausatz","Rohhocker","Fertig","Karton"}
local places={}
-- A pair holds two units: one large package or two normal ones, each in its own slot.
-- rankOf counts the slots of a place, so one pass over the packages finds the first one.
local slots,placeOf,rankOf={},{},{}
local function store(name,kind,pairs)
 slots[name]=pairs
 local n=0
 for _,pair in pairs do for _,id in pair do n+=1 places[id]={kind,all} placeOf[id]=name rankOf[id]=n end end
end
local function rows(name,n)
 local list={}
 for i=1,n do list[i]={name..i.."_1",name..i.."_2"} end
 return list
end
store("Hand","Carrier",{{"Hand","Hand2"}})
store("Quad","VehicleSlot",{{"Rack","Rack2"}})
store("Pickup","VehicleSlot",rows("Pickup",3))
store("Van","VehicleSlot",rows("Van",6))
store("Truck","VehicleSlot",rows("Truck",12))
store("Shelf","RawStore",rows("Shelf",32))
-- Automatic line: infeed, wood pallet, belts and the finished pallet. part is the purchase each belongs to.
store("Feed","RawStore",{{"Feed1"},{"Feed2"},{"Feed3"},{"Feed4"}})
store("PalletIn","RawStore",rows("PalletIn",12))
store("PalletOut","FinishedStore",rows("PalletOut",12))
store("TableBelt","Band",{{"TableBelt1"},{"TableBelt2"}})
store("TableLink","Band",{{"TableLink"}})
-- Second hall. Twelve pairs are one pallet on the big truck and in the pallet rack.
store("TruckBig","VehicleSlot",rows("TruckBig",36))
store("WoodRack","RawStore",rows("WoodRack",36))
store("HallShelf","RawStore",rows("HallShelf",32))
store("ClosetFeed","RawStore",{{"ClosetFeed1"},{"ClosetFeed2"},{"ClosetFeed3"},{"ClosetFeed4"}})
store("ClosetIn","RawStore",rows("ClosetIn",12))
store("ClosetOut","FinishedStore",rows("ClosetOut",12))
store("ClosetBelt","Band",{{"ClosetBelt1"},{"ClosetBelt2"}})
places.CrewPorter={"Carrier",all}
-- Third hall and central storage. The gate holds the next carton of the palletizer.
store("Store","RawStore",rows("Store",144))
store("HallShelfB","RawStore",rows("HallShelfB",32))
store("HallShelfC","RawStore",rows("HallShelfC",32))
for _,name in {"Sofa","Vitrine","Bed","Dresser"} do
 local list={}
 for i=1,4 do list[i]={name.."Feed"..i} end
 store(name.."Feed","RawStore",list)
 store(name.."In","RawStore",rows(name.."In",12))
 store(name.."Out","FinishedStore",rows(name.."Out",12))
 store(name.."Belt","Band",{{name.."Belt1"},{name.."Belt2"}})
end
store("MixOut","FinishedStore",rows("MixOut",12))
store("MixGate","Band",{{"MixGate"}})
places.CrewPorterB={"Carrier",all}
places.CrewPorterC={"Carrier",all}
-- Furniture market and the two supply trucks. The shelf only takes packed furniture, the trucks only what was ordered.
store("KShelf","FinishedStore",rows("KShelf",16))
store("Deliver","VehicleSlot",rows("Deliver",36))
store("Fetch","VehicleSlot",rows("Fetch",36))
places.CrewStocker={"Carrier",all}
local parts={Pickup="Pickup",Van="Van",Truck="Truck",Feed="TableSaw",PalletIn="PalletIn",PalletOut="TablePack",TableBelt="TablePack",TableLink="TableLink",
 TruckBig="TruckBig",WoodRack="WoodRack",HallShelf="HallShelf",ClosetFeed="ClosetSaw",ClosetIn="ClosetIn",ClosetOut="ClosetPack",ClosetBelt="ClosetPack",
 Store="Lift2",HallShelfB="HallShelfB",SofaFeed="SofaSaw",SofaIn="SofaIn",SofaOut="SofaPack",SofaBelt="SofaPack",
 VitrineFeed="VitrineSaw",VitrineIn="VitrineIn",VitrineOut="VitrinePack",VitrineBelt="VitrinePack",MixOut="Palletizer",MixGate="Palletizer",
 HallShelfC="HallShelfC",KShelf="KShelf",Deliver="OrderDesk",Fetch="DriverTruck"}
for _,name in {"Bed","Dresser"} do parts[name.."Feed"]=name.."Saw" parts[name.."In"]=name.."In" parts[name.."Out"]=name.."Pack" parts[name.."Belt"]=name.."Pack" end
local woodOnly={Feed=true,PalletIn=true,ClosetFeed=true,ClosetIn=true,WoodRack=true,SofaFeed=true,SofaIn=true,VitrineFeed=true,VitrineIn=true,BedFeed=true,BedIn=true,DresserFeed=true,DresserIn=true}
-- Goods here cannot be sold right now.
local inside={}
for _,name in {"Feed","PalletIn","TableBelt","TableLink","ClosetFeed","ClosetIn","ClosetBelt","WoodRack",
 "SofaFeed","SofaIn","SofaBelt","VitrineFeed","VitrineIn","VitrineBelt","MixGate",
 "BedFeed","BedIn","BedBelt","DresserFeed","DresserIn","DresserBelt","KShelf","Deliver","Fetch"} do for _,pair in slots[name] do for _,id in pair do inside[id]=true end end end
for _,st in M.stations do if st.auto then inside[st.work]=true inside[st.out]=true end end
M.vehicles=table.freeze({"Quad","Pickup","Van","Truck","TruckBig"})
local spots={}
-- Pairs of a place. Rack is the vehicle in use. A shelf has units of eight pairs, each opens with its purchase.
local units={Shelf={"Shelf","Shelf2","Shelf3","Shelf4"},HallShelf={"HallShelf","HallShelf","HallMore","HallMore"},
 HallShelfB={"HallShelfB","HallShelfB","HallMoreB","HallMoreB"},HallShelfC={"HallShelfC","HallShelfC","HallMoreC","HallMoreC"}}
local part={}
for place in units do
 part[place]={}
 for n=1,4 do part[place][n]=table.move(slots[place],1,n*8,1,{}) end
end
local function room(s,place)
 if place=="Rack" then return slots[s.vehicle or "Quad"] end
 local list=units[place]
 if not list then return slots[place] end
 local n=1
 while n<4 and s.built[list[n+1]] do n+=1 end
 return part[place][n]
end
-- Station a work place belongs to.
function M.stationOf(slot) return spots[slot] and spots[slot][1] end
function M.capacity(s,place) return #room(s,place)*2 end
function M.slots(s,place)
 local list={}
 for _,pair in room(s,place) do for _,id in pair do table.insert(list,id) end end
 return list
end
-- Station places: which station owns them and which stage may lie there. Each crew member carries one package.
for id,st in M.stations do
 local saw=id=="Saw"
 places[st.work]={"StationProcess",if saw then before else {raw[st.from]}}
 places[st.out]={"StationOutput",if saw then before else {raw[st.to]}}
 if not st.auto then places["Crew"..id]={"Carrier",all} end
 spots[st.work]={id,st.from}
 spots[st.out]={id,st.to}
end
local function location(id)
 return State.newLocation(id,places[id][1],1,places[id][2])
end
local function same(a,b)
 if #a~=#b then return false end
 for i,v in a do if b[i]~=v then return false end end
 return true
end
local function blank(owner,money)
 local p=State.newProfile(owner)
 p.money=money
 for id in places do p.locations[id]=location(id) end
 return p
end
function M.new(owner)
 local p=blank(owner,100)
 assert(State.validate(p))
 return {profile=p,started=false,built={},stock={},due={},half={},count=0,vehicle="Quad",prices={},auto={},reserved={},waiting={},trips={},
  progress={version=1,selectedRecipeId="Hocker01",selectedRecipeVersion=1}}
end
-- Places every save has had from the start.
local old={Hand=true,Hand2=true,Rack=true,Rack2=true,Bench=true,Output=true}
-- Saved form for Factory.Profiles. progress.yard exists once the starter kit is collected.
-- Profiles only allows names in yard.built, so opened supplies are saved there as Stock.Paint.12.
function M.pack(s)
 local progress=table.clone(s.progress)
 progress.yard=nil
 if s.started then
  local built=table.clone(s.built)
  for id,n in s.stock do if n>0 then built["Stock."..id.."."..n]=true end end
  for _,L in M.lines do if s[L.off] then built[L.saved]=true end end
  for kind,level in s.prices do built["Price."..kind.."."..level]=true end
  for goods,level in s.auto do built["Auto."..goods.."."..level]=true end
  progress.yard={built=built}
 end
 -- Empty places come back by themselves when the profile is loaded. So a save holds the used ones and those M.unpack asks for.
 local state=table.clone(s.profile)
 state.locations={}
 for id in old do state.locations[id]=s.profile.locations[id] end
 for _,b in s.profile.batches do state.locations[b.locationId]=s.profile.locations[b.locationId] end
 return {profileVersion=1,state=state,progress=progress}
end
local function at(p,slot)
 for _,b in p.batches do if b.locationId==slot then return b end end
end
function M.at(s,slot) return at(s.profile,slot) end
function M.hired(s,id) return s.built["Hire"..id]==true end
function M.seconds(s,id)
 if M.stations[id].auto then
  if s.built[id:match("^%u%l+").."Max"] then return M.stations[id].fast*.65 end
  return if s.built[id.."2"] then M.stations[id].fast else M.stations[id].seconds
 end
 return M.stations[id].seconds*(100-gain(s,if M.hired(s,id) then "Crew" else "Hands"))/100
end
-- Supplies per unit. The top level saves half of them, the luxury finish needs twice the packaging.
function M.uses(s,id)
 local n=M.stations[id].uses or 0
 if not M.stations[id].auto then return n end
 local kind=id:match("^%u%l+")
 if s.built[kind.."Max"] then n/=2 end
 return if id:find("Pack$") and s.built[kind.."Lux"] then n*2 else n
end
-- The station the owner works at. Hired stations run on their own.
function M.running(s)
 for _,id in M.all do
  if not M.hired(s,id) and at(s.profile,M.stations[id].work) then return id end
 end
end
-- Returns nil for anything unknown or without its foundation. The caller must not save then.
function M.unpack(data,now)
 local p=data.state
 for id in p.locations do if not places[id] then return nil end end
 for id,place in places do
  local l=p.locations[id]
  if not l then
   -- Older saves only lack places that came later. They start empty.
   if old[id] then return nil end
   p.locations[id]=location(id)
  elseif l.kind~=place[1] then return nil
  elseif not same(l.acceptedStages,place[2]) then
   if not same(l.acceptedStages,before) then return nil end
   l.acceptedStages=table.clone(place[2])
  end
 end
 local yard=data.progress.yard
 local s={profile=p,started=yard~=nil,built={},stock={},due={},half={},count=0,vehicle="Quad",prices={},auto={},reserved={},waiting={},trips={},progress=data.progress}
 for id in if yard then yard.built else {} do
  local station,n=id:match("^Stock%.(%a+)%.([1-9]%d*)$")
  local kind,level=id:match("^Price%.(%a+)%.([1-5])$")
  local goods,least=id:match("^Auto%.(%a+)%.([1-9])$")
  if station then
   local fill=M.fills[station]
   n=tonumber(n)
   if not fill or s.stock[station] or n>fill.limit then return nil end
   s.stock[station]=n
  elseif kind then
   if not M.cartons[kind] or s.prices[kind] then return nil end
   s.prices[kind]=tonumber(level)
  elseif goods then
   least=tonumber(least)
   if not M.autoMost[goods] or s.auto[goods] or least>M.autoMost[goods] then return nil end
   s.auto[goods]=least
  elseif M.switches[id] then s[M.switches[id]]=true
  elseif M.prices[id] and open(s,id) then
   s.built[id]=true
   if not M.optional[id] then s.count+=1 end
  else return nil end
 end
 local past=data.progress.rebirth
 if past then
  for id,level in past.perks do if not M.perks[id] or level>#M.perks[id].cost then return nil end end
  for stage in past.goals do if not ranks[stage] and stage~="MarketSale" then return nil end end
 end
 for id in s.built do
  for _,part in needs[id] do if not s.built[part] then return nil end end
 end
 for id in s.stock do
  if not s.built[M.fills[id].part] then
   -- Until F6 the storage could give an empty pallet to a line that was not there yet. Such a save must load.
   if M.fills[id].supply~="Pallet" then return nil end
   s.stock[id]=nil
  end
 end
 if not s.started and next(p.batches) then return nil end
 local busy=0
 for _,b in p.batches do
  if not known(b) then return nil end
  local place=b.locationId
  local spot=spots[place]
  if spot then
   if (basicOf[M.stage(b)] or M.stage(b))~=spot[2] or (spot[1]~="Saw" and not s.built[spot[1]]) then return nil end
   if place==M.stations[spot[1]].work and not M.hired(s,spot[1]) and not M.stations[spot[1]].auto then busy+=1 end
  end
  local crew=place:match("^Crew(%a+)$")
  if crew and not M.hired(s,crew) then return nil end
  local shelf,pair=place:match("^(%a+)(%d+)_")
  if units[shelf] and not s.built[units[shelf][(tonumber(pair)-1)//8+1]] then return nil end
  local name=place:match("^%a+")
  if not spot and parts[name] and not s.built[parts[name]] then return nil end
  if woodOnly[name] and M.stage(b)~="Holzpaket" then return nil end
  if (name and name:match("^HallShelf") or crew and crew:match("^Porter")) and not M.supplies[kindOf(b)] then return nil end
  if M.supplies[kindOf(b)] and not M.open(s,kindOf(b)) then return nil end
  if (name=="KShelf" or crew=="Stocker") and not M.cartonKind[M.stage(b)] then return nil end
  if (name=="Deliver" or name=="Fetch") and M.stage(b)~="Holzpaket" and not M.supplies[kindOf(b)] then return nil end
 end
 if busy>1 then return nil end
 -- Interrupted work starts again. The package is still on the station, its supplies are paid.
 for id,st in M.stations do if at(p,st.work) then s.due[if st.auto then st.work else id]=now+M.seconds(s,id) end end
 if next(s.prices) and not s.built.KShelf then return nil end
 if next(s.auto) and not s.built.AutoOrder then return nil end
 M.resumeTrips(s,now)
 -- Until 27.12.2026 the number of a package drew the masterpieces. Cartons from then keep their result.
 local life=s.progress.life
 if life and life.produced and not life.packed then
  local drawn={}
  for _,b in p.batches do
   if M.cartonKind[M.stage(b)] and Random.new(tonumber(b.id:match("%d+$"))):NextInteger(1,20)==1 then table.insert(drawn,b) end
  end
  for _,b in drawn do M.mark(p,b) end
  life.packed=1
 end
 -- Loading may bring an older save up to date. Storage refuses changed data under the same revision.
 p.revision+=1
 return s
end
function M.units(b)
 return if b.id:sub(1,6)=="Normal" then 1 else 2
end
-- Every twentieth packed carton is a masterpiece and sells for half as much again. No chance is involved.
-- Its number gets a leading zero, no other package has one. life.packed counts the cartons over all runs.
M.MASTER,M.EVERY=1.5,20
function M.master(b) return M.cartonKind[M.stage(b)]~=nil and b.id:find("%D0%d+$")~=nil end
function M.toMaster(s) return ((s.progress.life or {}).packed or 0)%M.EVERY end
function M.mark(p,b)
 p.batches[b.id]=nil
 b.id=b.id:gsub("%d+$","0%0")
 p.batches[b.id]=b
end
-- For the carton that was just packed, before the commit. n is its place in the count.
local function crown(s,p,b,n)
 if (M.toMaster(s)+n)%M.EVERY==0 then M.mark(p,b) end
end
-- Friends in the same server raise the sale price. mates lives in the session only.
M.MATE,M.MATES=5,3
function M.mateGain(s) return math.min(s.mates or 0,M.MATES)*M.MATE end
-- What the package costs, what the finished steps add and what the dealer pays. Wood shows the
-- value it will have after the cut. Supplies have no quote, the dealer does not take them.
-- With a session the price perk is included.
function M.quote(b,s)
 local units,stage=M.units(b),M.stage(b)
 if not ranks[stage] then return nil end
 local material=30*units
 for _,id in made[stage] do
  local st=M.stations[id]
  local supply=M.supplies[st.supply]
  if supply then material+=supply.price[1]*st.uses*units/supply.uses[1]*(if basicOf[stage] and st.supply=="Wrap" then 2 else 1)*(if s and st.auto and s.built[id:match("^%u%l+").."Max"] then .5 else 1) end
 end
 local value=(values[stage] or values.Bausatz)[units]
 if s then value=math.floor(value*(100+gain(s,"Sale")+M.mateGain(s))/100+.5) end
 if M.master(b) then value=math.floor(value*M.MASTER+.5) end
 -- The top level halves the supplies, the panel only shows whole dollars.
 material=math.floor(material+.5)
 return {material=material,work=value-material,value=value,master=M.master(b)}
end
function M.used(s,place)
 if place=="Rack" then place=s.vehicle or "Quad" end
 local used=0
 for _,b in s.profile.batches do if placeOf[b.locationId]==place then used+=M.units(b) end end
 return used
end
local function free(s,place,units)
 local own=if place=="Rack" then s.vehicle or "Quad" else place
 local taken={}
 for _,b in s.profile.batches do if placeOf[b.locationId]==own then taken[b.locationId]=M.units(b) end end
 for _,pair in room(s,place) do
  local a,b=pair[1],pair[2]
  if (taken[a] or 0)+(b and taken[b] or 0)+units>2 then continue end
  if not taken[a] then return a elseif b and not taken[b] then return b end
 end
end
function M.free(s,place,units) return free(s,place,units)~=nil end
function M.find(s,place,stage,limit)
 if place=="Rack" then place=s.vehicle or "Quad" end
 local found,n
 for _,b in s.profile.batches do
  local slot=b.locationId
  if placeOf[slot]==place and (not n or rankOf[slot]<n) and M.units(b)<=(limit or 2) and (not stage or M.stage(b)==stage) then found,n=b,rankOf[slot] end
 end
 return found
end
-- Most valuable goods first. Supplies are no goods.
local function best(s,place)
 if place=="Rack" then place=s.vehicle or "Quad" end
 local found,top,n
 for _,b in s.profile.batches do
  local slot=b.locationId
  local rank=placeOf[slot]==place and worth[M.stage(b)]
  if rank and (not top or rank<top or rank==top and rankOf[slot]<n) then found,top,n=b,rank,rankOf[slot] end
 end
 return found
end
-- Wood in the central storage is on its way into a line, where nobody can sell it. It does not free the last money.
local function goods(p)
 for _,b in p.batches do
  local stage=M.stage(b)
  if ranks[stage] and not inside[b.locationId] and not (stage=="Holzpaket" and placeOf[b.locationId]=="Store") then return true end
 end
 return false
end
-- Same rule as in M.act: without goods the reserve stays untouched.
function M.affordable(s,price)
 local p=s.profile
 return p.money>=price and (goods(p) or p.money-price>=M.RESERVE)
end
function M.hasGoods(s) return goods(s.profile) end
local function teaching(s)
 local step=s.progress.guide
 return s.started and step~=nil and step>=1 and step<=5
end
-- The only open pad of the tutorial and whether the tutorial runs: the station of the lesson first, then the parts of the hall.
function M.lesson(s)
 if not teaching(s) then return nil,false end
 local step=s.progress.guide
 for i=2,step do
  local id=M.order[i]
  if not s.built[id] then return if M.available(s,id) then id else nil,true end
 end
 for i=1,step do
  for _,id in M.extras[i] do
   if M.available(s,id) and s.profile.money-M.prices[id]>=M.KEEP then return id,true end
  end
 end
 return nil,true
end
-- The package the owner is dealing with: at an own station, in the hand, or wood for the next cut.
function M.info(s)
 local b
 for _,key in {"work","out"} do
  for _,id in M.all do
   if not M.hired(s,id) then b=b or at(s.profile,M.stations[id][key]) end
  end
 end
 b=b or best(s,"Hand") or M.find(s,"Rack","Holzpaket")
 if b then return M.stage(b),M.quote(b,s) end
end
-- State of the first bench. Cut stands for any goods the dealer takes.
function M.load(s)
 local p=s.profile
 if at(p,"Bench") then return "Busy" end
 if at(p,"Output") then return "Ready" end
 if M.find(s,"Hand","Holzpaket") or M.find(s,"Rack","Holzpaket") then return "Wood" end
 return if best(s,"Hand") or best(s,"Rack") then "Cut" else "Empty"
end
local takes={ShelfWood="Holzpaket",ShelfCut="Bausatz",ShelfSanded="Geschliffen",ShelfRaw="Rohhocker",
 ShelfPainted="Fertig",ShelfPacked="Karton",ShelfChairCut="StuhlBausatz",ShelfChairSanded="StuhlGeschliffen",
 ShelfChairRaw="Rohstuhl",ShelfChairPainted="StuhlFertig",ShelfChairPacked="StuhlKarton",
 ShelfTablePacked="TischKarton",ShelfClosetPacked="SchrankKarton",ShelfSofaPacked="SofaKarton",ShelfVitrinePacked="VitrineKarton",ShelfBedPacked="BettKarton",ShelfDresserPacked="KommodeKarton",ShelfPallet="Leerpalette",
 ShelfTableLux="TischLuxusKarton",ShelfClosetLux="SchrankLuxusKarton",ShelfSofaLux="SofaLuxusKarton",ShelfVitrineLux="VitrineLuxusKarton",ShelfBedLux="BettLuxusKarton",ShelfDresserLux="KommodeLuxusKarton",
 ShelfScrews="Schrauben",ShelfPaint="Lack",ShelfWrap="Verpackung"}
M.takes=table.freeze(takes)
local shelfOrder={"ShelfWood","ShelfCut","ShelfSanded","ShelfRaw","ShelfPainted","ShelfPacked",
 "ShelfChairCut","ShelfChairSanded","ShelfChairRaw","ShelfChairPainted","ShelfChairPacked","ShelfTablePacked","ShelfClosetPacked","ShelfSofaPacked","ShelfVitrinePacked","ShelfBedPacked","ShelfDresserPacked","ShelfTableLux","ShelfClosetLux","ShelfSofaLux","ShelfVitrineLux","ShelfBedLux","ShelfDresserLux","ShelfScrews","ShelfPaint","ShelfWrap","ShelfPallet"}
-- First and second action at the shelf, then every possible removal.
-- Full hands store, a free hand can still take what fits.
function M.shelf(s)
 if not s.built.Shelf then return nil,nil,{} end
 local p=s.profile
 local space=2-M.used(s,"Hand")
 local list={}
 for _,id in shelfOrder do
  if space>0 and M.find(s,"Shelf",takes[id],space) then table.insert(list,id) end
 end
 -- The crew saws the wood itself, the owner rather wants the finished goods.
 if list[1]=="ShelfWood" and #list>1 and (at(p,"Bench") or at(p,"Output") or M.hired(s,"Saw")) then
  if M.hired(s,"Saw") then table.remove(list,1) table.insert(list,"ShelfWood")
  elseif list[2]=="ShelfCut" then list[1],list[2]=list[2],list[1] end
 end
 if space<2 then return "ShelfPut",list[1],list end
 return list[1],list[2],list
end
function M.available(s,id)
 if s.built[id] then return false end
 if not s.started then return id=="Starter" end
 if not needs[id] or not open(s,id) then return false end
 for _,part in needs[id] do if not s.built[part] then return false end end
 return true
end
-- What the dealer takes next from the parked vehicle and what he pays. While the owner cannot saw he
-- refunds uncut wood, otherwise full hands and a full vehicle could block the owner for good. Whoever can buy whole pallets
-- gets back no more than a package costs there, unless the money would not reach for the next wood.
local function refund(s,b)
 local paid=M.quote(b).material
 if not (s.built.Truck or s.built.OrderDesk or s.built.DriverTruck) then return paid end
 return math.min(paid,math.max(({22,45})[M.units(b)],M.RESERVE-s.profile.money))
end
function M.sale(s)
 local p=s.profile
 local b=best(s,"Rack")
 if not b then return nil end
 if M.stage(b)~="Holzpaket" then return b,M.quote(b,s).value end
 if at(p,"Bench") or at(p,"Output") or M.hired(s,"Saw") then return b,refund(s,b) end
end
-- What one press at the dealer brings: the whole load, uncut wood one by one.
function M.saleTotal(s)
 local b,value=M.sale(s)
 if not b or M.stage(b)=="Holzpaket" then return value or 0 end
 local place,sum=s.vehicle or "Quad",0
 for _,o in s.profile.batches do
  local stage=M.stage(o)
  if placeOf[o.locationId]==place and ranks[stage] and stage~="Holzpaket" then sum+=M.quote(o,s).value end
 end
 return sum
end
M.orders={}
for id,row in {Market={"Rack",2},NormalRack={"Rack",1},LargeHand={"Hand",2},NormalHand={"Hand",1}} do
 M.orders[id]=table.freeze({place=row[1],units=row[2],price=30*row[2]})
 for kind,supply in M.supplies do
  M.orders[kind..id]=table.freeze({place=row[1],units=row[2],price=supply.price[row[2]],supply=kind})
 end
end
-- Twelve large packages on a pallet, straight into the empty truck.
M.orders.WoodPallet=table.freeze({place="Rack",units=2,count=12,price=576,vehicle="Truck"})
M.orders.WoodPallets=table.freeze({place="Rack",units=2,count=36,price=1640,vehicle="TruckBig"})
table.freeze(M.orders)
-- Station actions: Saw and Collect as before, then SandWork, SandCollect, PaintFill and so on.
local jobs={Saw={"Saw","Work"},Collect={"Saw","Collect"}}
for id,st in M.stations do
 if id=="Saw" or st.auto then continue end
 jobs[id.."Work"]={id,"Work"}
 jobs[id.."Collect"]={id,"Collect"}
end
for _,id in M.fillers do jobs[id.."Fill"]={id,"Fill"} end
local function held(s,stage,limit)
 local b=M.find(s,"Hand",stage,limit)
 if b then return b,"Hand" end
 b=M.find(s,"Rack",stage,limit)
 if b then return b,"Rack" end
end
-- How much of a supply all built stations can hold. Nil keeps it locked in the store.
function M.open(s,kind)
 local n=0
 for _,fill in M.fills do if fill.supply==kind and s.built[fill.part] then n+=fill.limit end end
 return n>0 and n or nil
end
-- Stock of all stations plus everything still packed.
function M.supplied(s,kind)
 local supply=M.supplies[kind]
 local n=0
 for id,fill in M.fills do if fill.supply==kind then n+=s.stock[id] or 0 end end
 for _,b in s.profile.batches do
  if M.stage(b)==supply.stage then n+=supply.uses[M.units(b)] end
 end
 return n
end
-- Room for a supply at a station that is not full. Stations with the same supply share it: what does not
-- fit goes to the others. So every package that M.act sells can be opened.
local function space(s,id)
 local kind=M.fills[id].supply
 if (s.stock[id] or 0)>=M.fills[id].limit then return 0 end
 local left=0
 for other,fill in M.fills do
  if fill.supply==kind and s.built[fill.part] then left+=fill.limit-(s.stock[other] or 0) end
 end
 return left
end
local function pour(c,id,n)
 local kind=M.fills[id].supply
 local function add(other)
  local have=c.stock[other] or 0
  local part=math.min(n,M.fills[other].limit-have)
  c.stock[other]=have+part
  n-=part
 end
 add(id)
 for _,other in M.fillers do
  if n>0 and M.fills[other].supply==kind and c.built[M.fills[other].part] then add(other) end
 end
 assert(n==0)
end
-- Largest supply package that still fits.
local function refill(s,id,search)
 local supply=M.supplies[M.fills[id].supply]
 local left=space(s,id)
 local limit=if left>=supply.uses[2] then 2 elseif left>=supply.uses[1] then 1 else 0
 if limit>0 then return search(s,supply.stage,limit) end
end
-- What the owner can do at a station. action is the id for M.act, source tells whether the vehicle must be near.
-- A crew member does the work itself, the owner only fills supplies and collects.
function M.station(s,id,now)
 local st=M.stations[id]
 if st and st.auto or M.lineIds[id] then return M.lineStation(s,id,now or 0) end
 if M.marketIds[id] then return M.marketStation(s,id) end
 if not s.started or not st or (id~="Saw" and not s.built[id]) then return nil end
 local p,supply=s.profile,M.supplies[st.supply]
 local stock=s.stock[id] or 0
 local hired=M.hired(s,id)
 local r={state=if hired then "Crew" else "Empty",stock=stock,limit=supply and supply.limit,hired=hired}
 local prefix=if id=="Saw" then "" else id
 local b,source,fit,from
 if not hired then
  b,source=held(s,st.from)
  fit,from=b,source
  if supply and b then
   r.need=st.uses*M.units(b)
   fit,from=held(s,st.from,stock//st.uses)
  end
 end
 local pack,place
 if supply then pack,place=refill(s,id,held) end
 if at(p,st.work) and not (hired and pack) then r.state="Busy"
 elseif place=="Hand" then r.state,r.action,r.source="Fill",id.."Fill",place
 elseif at(p,st.out) then r.state,r.action="Ready",prefix.."Collect"
 elseif fit then r.state,r.action,r.source="Work",if id=="Saw" then "Saw" else id.."Work",from
 elseif pack then r.state,r.action,r.source="Fill",id.."Fill",place
 elseif b then r.state="NeedSupply" end
 return r
end
local function copy(s)
 local p=table.clone(s.profile)
 p.batches={}
 for key,b in s.profile.batches do p.batches[key]=table.clone(b) end
 -- Same shape as the session, so every helper works on the copy.
 return {profile=p,built=s.built,vehicle=s.vehicle,stock=table.clone(s.stock)},p
end
local function commit(s,c)
 c.profile.revision+=1
 local ok,reason=State.validate(c.profile)
 assert(ok,reason)
 s.profile=c.profile
 s.stock=c.stock
end
-- Sawing for chairs and sanding change the id, size and number stay.
-- fine is the kind of furniture that gets the luxury finish.
local function convert(p,b,st,fine)
 local size,number=b.id:match("^(%u%l+)%u?%l*(%d+)$")
 local kind=({Geschliffen="Sanded",StuhlBausatz="Chair",StuhlGeschliffen="Chairsanded",TischBausatz="Table",TischGeschliffen="Tablesanded",SchrankBausatz="Closet",SchrankGeschliffen="Closetsanded",
  SofaBausatz="Sofa",SofaGeschliffen="Sofasanded",VitrineBausatz="Vitrine",VitrineGeschliffen="Vitrinesanded",
  BettBausatz="Bed",BettGeschliffen="Bedsanded",KommodeBausatz="Dresser",KommodeGeschliffen="Dressersanded"})[st.to] or fine and fine.."luxe"
 if kind then
  p.batches[b.id]=nil
  b.id=size..kind..number
  p.batches[b.id]=b
 end
 b.stage=raw[st.to]
 b.locationId=st.out
end
-- Totals over all runs, for the rankings and the targets.
local function life(s,key,n)
 local l=table.clone(s.progress.life or {})
 l[key]=(l[key] or 0)+n
 s.progress.life=l
end
local helpers={life=life,crown=crown,at=at,free=free,copy=copy,commit=commit,convert=convert,refill=refill,held=held,goods=goods,placeOf=placeOf,
 batch=function(uid,owner,slot) return State.newBatch(uid,owner,"Holzpaket",slot) end}
require(script.Line)(M,helpers)
require(script.Market)(M,helpers)
require(script.Final)(M,helpers)
require(script.Premium)(M)
-- Ends the work at a station, by the owner or the crew.
function M.finish(s,id,now)
 local st=M.stations[id]
 if not at(s.profile,st.work) or now<s.due[id] then return false end
 local c,p=copy(s)
 convert(p,at(p,st.work),st)
 local packs=id=="Pack" or id=="ChairPack"
 if packs then crown(s,p,at(p,st.out),1) end
 commit(s,c)
 s.due[id]=nil
 if packs then life(s,"produced",M.units(at(s.profile,st.out))) life(s,"packed",1) end
 return true
end
-- What the owner just packed at a hand station.
function M.packed(s,id) return (id=="Pack" or id=="ChairPack") and at(s.profile,M.stations[id].out) or nil end
-- Next step of a crew member: Take (from), Place, Fill, Store, Return, Work or Wait with a reason.
-- spot is the place to walk to. Only this crew member starts work here, so carried goods always fit.
function M.crewPlan(s,id)
 if not M.hired(s,id) then return nil end
 local st,p=M.stations[id],s.profile
 local supply=M.supplies[st.supply]
 local stock=s.stock[id] or 0
 local out=at(p,st.out)
 if at(p,st.work) then return {action="Work",spot=st.work} end
 local c=at(p,"Crew"..id)
 if c then
  local stage,units=M.stage(c),M.units(c)
  if stage==st.from and not out and stock>=(st.uses or 0)*units then return {action="Place",batch=c.id,spot=st.work} end
  if supply and stage==supply.stage and space(s,id)>=supply.uses[units] then return {action="Fill",batch=c.id,spot=st.work} end
  local slot=free(s,"Shelf",units)
  if slot then return {action="Store",batch=c.id,spot=slot} end
  if stage==st.to and not out then return {action="Return",batch=c.id,spot=st.out} end
  return {action="Wait",reason="shelfFull",spot=st.work}
 end
 if out then
  -- The belt takes the cartons.
  if s.built.TableLink and (id=="Pack" or id=="ChairPack") then return {action="Wait",reason="waitNext",spot=st.work} end
  for next,prev in previous do
   if prev==id and M.hired(s,next) then return {action="Wait",reason="waitNext",spot=st.work} end
  end
  if free(s,"Shelf",M.units(out)) then return {action="Take",batch=out.id,spot=st.out} end
  return {action="Wait",reason="shelfFull",spot=st.work}
 end
 local limit=if supply then stock//st.uses else 2
 local prev=previous[id] and at(p,M.stations[previous[id]].out)
 if prev and M.units(prev)<=limit then return {action="Take",batch=prev.id,spot=prev.locationId} end
 local b=limit>0 and M.find(s,"Shelf",st.from,limit)
 if b then return {action="Take",batch=b.id,spot=b.locationId} end
 if supply and limit<2 then
  local pack=refill(s,id,function(_,stage,most) return M.find(s,"Shelf",stage,most) end)
  if pack then return {action="Take",batch=pack.id,spot=pack.locationId} end
  if prev or M.find(s,"Shelf",st.from) then return {action="Wait",reason="needSupply",spot=st.work} end
 end
 return {action="Wait",reason=if st.from=="Holzpaket" then "needWood" else "needInput",spot=st.work}
end
-- Carries out a planned step. False when somebody else was faster, the crew then plans again.
function M.crewAct(s,id,plan,now)
 local fresh=M.crewPlan(s,id)
 if not fresh or fresh.action~=plan.action or fresh.batch~=plan.batch or not plan.batch then return false end
 local st=M.stations[id]
 local c,p=copy(s)
 local b=p.batches[plan.batch]
 local units=M.units(b)
 local due
 if plan.action=="Take" then b.locationId="Crew"..id
 elseif plan.action=="Place" then
  if st.supply then c.stock[id]-=st.uses*units end
  b.locationId=st.work
  due=now+M.seconds(s,id)
 elseif plan.action=="Fill" then
  p.batches[b.id]=nil
  pour(c,id,M.supplies[st.supply].uses[units])
 elseif plan.action=="Store" then b.locationId=free(s,"Shelf",units)
 elseif plan.action=="Return" then b.locationId=st.out
 else return false end
 commit(s,c)
 if due then s.due[id]=due end
 return true
end
function M.act(s,owner,id,now)
 if owner~=s.profile.ownerUserId then return false,"Owner" end
 if id=="Finish" then
  local station=M.running(s)
  if not station or not M.finish(s,station,now) then return false,"Wait" end
  return true,id
 end
 local c,p=copy(s)
 local order,job=M.orders[id],jobs[id]
 local payout,due,bonus,master
 local guide=s.progress.guide
 local goal,switch,after
 -- Without goods the money for a large wood package stays untouched.
 local function pay(price)
  if p.money<price then return "Cash" end
  if not goods(p) and p.money-price<M.RESERVE then return "Reserve" end
  p.money-=price
 end
 if id=="Starter" then
  if s.started then return false,"Owned" end
  -- The tutorial and its bonuses belong to the first run.
  if M.legacy(s).run==0 then
   guide=1
   -- A first large wood package is included, so a new player saws and sells before the first trip for wood.
   local uid="Large"..p.revision+1
   p.batches[uid]=State.newBatch(uid,owner,"Holzpaket",free(c,"Hand",2))
  end
 elseif id=="SkipGuide" then
  if not guide or guide<1 or guide>5 then return false,"Invalid" end
  guide=0
 elseif not s.started then return false,"Start"
 elseif M.prices[id] then
  if not M.available(s,id) then return false,"Locked" end
  local station=id:match("^Hire(%a+)$")
  if station and M.stations[station] and at(p,M.stations[station].work) then return false,"Busy" end
  local reason=pay(M.prices[id])
  if reason then return false,reason end
  -- One revision more, Profiles wants one per saved entry.
  if teaching(s) and table.find(M.order,id) and M.stations[id].supply then c.stock[id]=M.stations[id].uses*4 p.revision+=1 end
 elseif order and order.count then
  if not s.built[order.vehicle] then return false,"Locked" end
  if s.vehicle~=order.vehicle then return false,"Need"..order.vehicle end
  if M.used(s,"Rack")>0 then return false,"Full" end
  local reason=pay(order.price)
  if reason then return false,reason end
  -- One number per package. The revision skips them, so no later package gets the same.
  for i=1,order.count do
   local uid="Large"..p.revision+i
   p.batches[uid]=State.newBatch(uid,owner,"Holzpaket",free(c,"Rack",2))
  end
  p.revision+=order.count-1
 elseif order then
  local supply=M.supplies[order.supply]
  local open=supply and M.open(s,order.supply)
  if supply and not open then return false,"Locked" end
  local slot=free(c,order.place,order.units)
  if not slot then return false,"Full" end
  if supply then
   if M.supplied(s,order.supply)+supply.uses[order.units]>open then return false,"Stocked" end
   local reason=pay(order.price)
   if reason then return false,reason end
  else
   if p.money<order.price then return false,"Cash" end
   p.money-=order.price
  end
  local uid=(if order.units==1 then "Normal" else "Large")..(order.supply or "")..tostring(p.revision+1)
  p.batches[uid]=State.newBatch(uid,owner,"Holzpaket",slot)
 elseif id=="Stow" or id=="Take" then
  local source=if id=="Stow" then "Hand" else "Rack"
  local target=if source=="Hand" then "Rack" else "Hand"
  local b=M.find(c,source,nil,M.capacity(c,target)-M.used(c,target)) or M.find(c,source)
  if not b then return false,"Empty" end
  local slot=free(c,target,M.units(b))
  if not slot then return false,"Full" end
  b.locationId=slot
 elseif id=="ShelfPut" or takes[id] then
  if not s.built.Shelf then return false,"Locked" end
  local put=id=="ShelfPut"
  local b=if put then M.find(c,"Hand") else M.find(c,"Shelf",takes[id],2-M.used(c,"Hand")) or M.find(c,"Shelf",takes[id])
  if not b then return false,"Empty" end
  local slot=free(c,if put then "Shelf" else "Hand",M.units(b))
  if not slot then return false,if put then "ShelfFull" else "Full" end
  b.locationId=slot
 elseif job then
  local station=job[1]
  local st=M.stations[station]
  local fill=M.fills[station]
  local supply=fill and M.supplies[fill.supply]
  if station~="Saw" and not s.built[if fill then fill.part else station] then return false,"Locked" end
  if job[2]=="Work" then
   if M.hired(s,station) then return false,"Crew" end
   if M.running(s) then return false,"Busy" end
   if at(p,st.out) then return false,"OutputFull" end
   if not held(c,st.from) then return false,if st.from=="Holzpaket" then "NeedWood" else "NeedInput" end
   local have=c.stock[station] or 0
   local b=held(c,st.from,if supply then have//st.uses else 2)
   if not b then return false,"NeedSupply" end
   -- Supplies are used in the same step that puts the package on the station. Nothing aborts work.
   if supply then c.stock[station]=have-st.uses*M.units(b) end
   b.locationId=st.work
   due=now+M.seconds(s,station)
  elseif job[2]=="Collect" then
   local b=at(p,st.out)
   if not b then return false,"Wait" end
   local slot=free(c,"Hand",M.units(b)) or free(c,"Rack",M.units(b))
   if not slot then return false,"Full" end
   b.locationId=slot
  else
   if not held(c,supply.stage) then return false,"NeedSupply" end
   local b=refill(c,station,held)
   if not b then return false,"Stocked" end
   p.batches[b.id]=nil
   pour(c,station,supply.uses[M.units(b)])
  end
  if due then due={station,due} end
 elseif id=="Dealer" then
  local sold,value=M.sale(s)
  if not sold then return false,"NeedCut" end
  p.batches[sold.id]=nil
  payout=value
  goal=M.stage(sold)
  -- s.smooth is set by the game script for a trip without a hard hit. Uncut wood only gets its price back.
  if s.smooth and goal~="Holzpaket" then payout+=value*M.CAREFUL//100 end
  master=M.master(sold)
  -- A sale further down the line completes the sales before it. Their bonuses are not paid.
  local n=ranks[M.stage(sold)]-1
  if guide and guide>=1 and n>=guide then
   bonus=M.bonus[n]
   guide=n+1
   local slot=n<=M.GIFTS and free(c,"Rack",2)
   if slot then
    local uid="Large"..p.revision+1
    p.batches[uid]=State.newBatch(uid,owner,"Holzpaket",slot)
    s.gift=true
   end
  end
  p.money+=payout+(bonus or 0)
 else
  local mine,reason,key=M.lineAct(s,c,id)
  switch=key
  if not mine then mine,reason,payout,goal,after,master=M.marketAct(s,c,id,pay,now) end
  if not mine then mine,reason,after=M.finalAct(s,id) end
  if not mine then return false,"Invalid" end
  if reason then return false,reason end
 end
 -- Pass and big order pay on top. Wood that goes back only brings its price, or it would be a source of money.
 local extra=if goal and goal~="Holzpaket" and payout then payout*M.surplus(s) else 0
 p.money+=extra
 -- The first empty pallet comes with the last machine. Profiles wants one revision per saved entry.
 for name,fill in M.fills do if fill.supply=="Pallet" and fill.part==id then c.stock[name]=1 p.revision+=1 end end
 local change=p.money-s.profile.money
 commit(s,c)
 if switch then s[switch]=not s[switch] or nil end
 if after then after() end
 M.surplusPaid(s,extra)
 if change~=0 then
  local stats=table.clone(s.progress.stats or {})
  local key=if change>0 then "income" else "spent"
  stats[key]=(stats[key] or 0)+math.abs(change)
  -- Wood that goes back is no sale. It must not fill targets and rankings.
  if goal and goal~="Holzpaket" then
   stats.sold=(stats.sold or 0)+1
   life(s,"sold",1) life(s,"revenue",payout)
   if master then
    -- The first one of a kind brings a gem. found tells the game script what to announce.
    local kind=M.cartonKind[goal]
    life(s,"Master"..kind,1)
    s.found=kind
    if s.progress.life["Master"..kind]==1 then
     local with=table.clone(M.legacy(s))
     with.gems+=1
     s.progress.rebirth=with
    end
   end
   -- Income and packages per kind of furniture for the second office.
   if id=="MarketPay" then stats.Market=(stats.Market or 0)+payout stats.MarketSold=(stats.MarketSold or 0)+1 end
   local kind=kinds[goal] or "Stool"
   stats[kind]=(stats[kind] or 0)+payout
   stats[kind.."Sold"]=(stats[kind.."Sold"] or 0)+1
  end
  s.progress.stats=stats
 end
 s.progress.guide=guide
 local past=M.legacy(s)
 local wanted=M.runs[past.run]
 for _,done in {goal or "",if id=="MarketPay" then "MarketSale" else ""} do
  if wanted and table.find(wanted.goals,done) and not past.goals[done] then
   past=table.clone(past)
   past.goals=table.clone(past.goals)
   past.goals[done]=true
   s.progress.rebirth=past
  end
 end
 if due then s.due[due[1]]=due[2] end
 if id=="Starter" then s.started=true end
 if M.prices[id] then s.built[id]=true if not M.optional[id] then s.count+=1 end end
 return true,id,if payout then payout+extra else nil,bonus
end
-- Everything the next run asks for. nil after the last run.
function M.restart(s)
 local past=M.legacy(s)
 local need=M.runs[past.run]
 if not need then return nil end
 local r={run=past.run,money=need.money,gems=need.gems,goals={},ready=s.started and s.profile.money>=need.money and s.count==M.totalOf(s)}
 for i,stage in need.goals do
  local done=past.goals[stage]==true
  r.goals[i]={stage=stage,done=done}
  r.ready=r.ready and done
 end
 return r
end
-- How far it is to the next new start, 0 to 100, nil when there is none left. Money counts once everything is built: before that
-- every purchase would push the number back.
function M.progress(s)
 local r=M.restart(s)
 if not r then return nil end
 if r.ready then return 100 end
 local all=math.min(1,s.count/math.max(1,M.totalOf(s)))
 local done=0
 for _,g in r.goals do if g.done then done+=1 end end
 local goals=if #r.goals>0 then done/#r.goals else all
 local money=if all==1 then math.min(1,s.profile.money/math.max(1,r.money)) else 0
 return math.min(99,math.floor(80*all+10*goals+10*money+.001))
end
-- What the owner has switched off, "music" or "arrows". Saved, and a new start keeps it.
M.options=table.freeze({music=true,arrows=true})
function M.setOff(s,what,off)
 if type(what)~="string" or not M.options[what] or type(off)~="boolean" then return false end
 local now=s.progress.off or {}
 if (now[what]==true)==off then return false end
 now=table.clone(now)
 now[what]=off or nil
 s.progress.off=if next(now) then now else nil
 s.profile.revision+=1
 return true
end
-- run is the run the owner saw when asking. A repeated or late request finds another one and changes nothing.
-- Reset and gems are one change of the session and are saved in one write.
function M.rebirth(s,owner,run)
 if owner~=s.profile.ownerUserId then return false,"Owner" end
 local past=M.legacy(s)
 if run~=past.run then return false,"Repeated" end
 local r=M.restart(s)
 if not r or not r.ready then return false,"Missing" end
 if M.running(s) then return false,"Busy" end
 local p=blank(owner,100+gain(s,"Start"))
 p.revision=s.profile.revision+1
 local ok,reason=State.validate(p)
 assert(ok,reason)
 -- Finished targets pay out, because the next run asks for more.
 local gems=past.gems+r.gems
 for _,span in {"Day","Week"} do
  for i in M.targetKeys do
   local t=M.target(s,span,i)
   if t and not t.done and t.have>=t.want then gems+=t.gems M.targetPaid(s,span,i) end
  end
 end
 s.progress.rebirth={run=run+1,gems=gems,perks=table.clone(past.perks),goals={}}
 s.profile=p
 s.progress.stats=nil
 -- Bought dollars are gone with the others. Receipts and the time of a big order stay.
 if s.progress.shop then
  local shop=table.clone(s.progress.shop)
  shop.extra=nil
  s.progress.shop=shop
 end
 s.started=false s.built={} s.stock={} s.due={} s.half={} s.count=0 s.vehicle="Quad"
 for _,L in M.lines do s[L.off]=nil end
 s.prices={} s.auto={} s.reserved={} s.waiting={} s.trips={} s.visitor=nil s.offer=nil
 return true
end
-- level is the level the owner wants to reach, so a double click pays once.
function M.perk(s,owner,id,level)
 if owner~=s.profile.ownerUserId then return false,"Owner" end
 local perk=type(id)=="string" and M.perks[id]
 local past=M.legacy(s)
 if not perk or level~=(past.perks[id] or 0)+1 or not perk.cost[level] then return false,"Invalid" end
 -- Starting money needs another start.
 if id=="Start" and not M.runs[past.run] then return false,"Invalid" end
 if past.gems<perk.cost[level] then return false,"Gems" end
 past=table.clone(past)
 past.perks=table.clone(past.perks)
 past.gems-=perk.cost[level]
 past.perks[id]=level
 s.progress.rebirth=past
 s.profile.revision+=1
 -- Starting money also pays out at once.
 if id=="Start" then s.profile.money+=perk.step end
 return true
end
return table.freeze(M)

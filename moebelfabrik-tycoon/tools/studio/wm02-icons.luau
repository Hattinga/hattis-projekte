-- UI icons rendered from the game models. Source and cells: assets/opus/icons.
local I={}
local sheets={A="rbxassetid://115250188858310",B="rbxassetid://140489330010610",C="rbxassetid://86632154400005",D="rbxassetid://73813207721310"}
I.sheets=sheets
local cells={
 Wood={"A",0,0,256},
 Boards={"A",256,0,256},
 Sanded={"A",512,0,256},
 Stool={"A",768,0,256},
 StoolPaint={"A",0,256,256},
 Carton={"A",256,256,256},
 Screws={"A",512,256,256},
 Lacquer={"A",768,256,256},
 Wrap={"A",0,512,256},
 Quad={"A",256,512,256},
 Starter={"A",512,512,256},
 Sand={"A",768,512,256},
 Assemble={"A",0,768,256},
 Paint={"A",256,768,256},
 Pack={"A",512,768,256},
 Coin={"A",768,768,256},
 Chair={"C",0,0,256},
 ChairPaint={"C",256,0,256},
 ChairCarton={"C",512,0,256},
 ChairKit={"C",768,0,256},
 ChairSanded={"C",0,256,256},
 Worker={"C",256,256,256},
 Pickup={"C",512,256,256},
 Van={"C",768,256,256},
 Arrow={"B",0,0,128},
 Back={"B",128,0,128},
 BackGlass={"B",256,0,128},
 Base={"B",384,0,128},
 Check={"B",512,0,128},
 Close={"B",640,0,128},
 Dealer={"B",768,0,128},
 Fans={"B",896,0,128},
 Fence={"B",0,128,128},
 Front={"B",128,128,128},
 FrontGlass={"B",256,128,128},
 Gate={"B",384,128,128},
 Globe={"B",512,128,128},
 Hand={"B",640,128,128},
 Left={"B",768,128,128},
 LeftGlass={"B",896,128,128},
 Lights={"B",0,256,128},
 Lines={"B",128,256,128},
 Lock={"B",256,256,128},
 Market={"B",384,256,128},
 Plants={"B",512,256,128},
 Posts={"B",640,256,128},
 Recover={"B",768,256,128},
 Right={"B",896,256,128},
 RightGlass={"B",0,384,128},
 Roof={"B",128,384,128},
 Safety={"B",256,384,128},
 Shelf={"B",384,384,128},
 Skylights={"B",512,384,128},
 Tap={"B",640,384,128},
 Trim={"B",768,384,128},
 Yard={"B",896,384,128},
 Gem={"B",0,512,128},
 AutoSaw={"D",0,0,256},
 AutoSand={"D",256,0,256},
 AutoAssemble={"D",512,0,256},
 AutoPaint={"D",768,0,256},
 AutoPack={"D",0,256,256},
 Upgrade={"D",256,256,256},
 WoodPallet={"D",512,256,256},
 Link={"D",768,256,256},
 Office={"D",0,512,256},
 Truck={"D",256,512,256},
 TableKit={"D",512,512,256},
 TableSanded={"D",768,512,256},
 Table={"D",0,768,256},
 TablePaint={"D",256,768,256},
 TableCarton={"D",512,768,256},
 Pallet={"D",768,768,256},
}
-- Icon and text key per goods stage.
I.stage=table.freeze({
 Holzpaket="Wood",Bausatz="Boards",Geschliffen="Sanded",Rohhocker="Stool",Fertig="StoolPaint",Karton="Carton",
 StuhlBausatz="ChairKit",StuhlGeschliffen="ChairSanded",Rohstuhl="Chair",StuhlFertig="ChairPaint",StuhlKarton="ChairCarton",
 TischBausatz="TableKit",TischGeschliffen="TableSanded",Rohtisch="Table",TischFertig="TablePaint",TischKarton="TableCarton",Leerpalette="Pallet",
 Schrauben="Screws",Lack="Lacquer",Verpackung="Wrap"
})
function I.apply(label,id)
 local c=cells[id]
 label.Visible=c~=nil
 if not c or label:GetAttribute("Icon")==id then return end
 label:SetAttribute("Icon",id)
 label.Image=sheets[c[1]]
 label.ImageRectOffset=Vector2.new(c[2],c[3])
 label.ImageRectSize=Vector2.new(c[4],c[4])
end
return table.freeze(I)

-- Company identity. Names are picked from lists, so no typed text ever reaches other players.
-- Saves hold the indices. Only append to these lists.
local C={}
C.first={"Oak","Pine","Maple","Nordic","Golden","Happy","Turbo","Royal","Little","Big","Wild","Clever",
 "Cosmic","Sunny","Lucky","Rocket","Panda","Fox","Bear","Otter","Dragon","Pixel","Retro","Master"}
C.second={"Wood","Works","Furniture","Factory","Stools","Studio","Timber","Workshop","& Co","Craft","Living","Industries"}
C.colors={"3855FA","D8342B","F2761C","F5B81F","19A463","0E9AA7","7C4DEB","E0468A"}
function C.valid(first,second,color)
 return C.first[first]~=nil and C.second[second]~=nil and C.colors[color]~=nil
end
function C.name(first,second) return C.first[first].." "..C.second[second] end
-- Dark letters on light company colours.
function C.ink(color)
 local c=Color3.fromHex(C.colors[color])
 return if c.R*.3+c.G*.59+c.B*.11>.62 then Color3.fromHex("142B47") else Color3.fromHex("FFFCF1")
end
return table.freeze(C)

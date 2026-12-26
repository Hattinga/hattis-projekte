-- F8: where the groups of buildings stand on the yard, shared by server and clients (ReplicatedFirst.WMYard).
-- The tables of goods, machines, pads and ways count in the first plan of the yard. Y.at takes such a point to its real place,
-- so a whole hall moves with one number. Hall 1 stays where it always was. Metres, x to the east, y to the north.
local M=.28
local Y={}
-- North: halls 2 and 3. East: hall 4. Store: central storage with its docks. Market: furniture market.
Y.shift={North={0,0},East={0,0},Store={0,0},Market={0,0}}
function Y.area(x,y)
 if y>16 then return "North" end
 if x>2 then return if y>-11.5 then "East" else "Store" end
 return if y<-16 then "Market" else nil
end
-- Way of the group a point of the first plan belongs to.
function Y.by(x,y)
 local by=Y.shift[Y.area(x,y) or ""]
 if by then return by[1],by[2] end
 return 0,0
end
function Y.at(x,y)
 local dx,dy=Y.by(x,y)
 return x+dx,y+dy
end
-- The same for a vector of metres in the axes of Roblox.
function Y.point(v)
 local x,y=Y.at(v.X,-v.Z)
 return Vector3.new(x,v.Y,-y)
end
-- Place in the axes of the plot, studs.
function Y.frame(x,y,z)
 x,y=Y.at(x,y)
 return CFrame.new(x/M,z/M,-y/M)
end
return Y

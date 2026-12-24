-- R5-01: rankings over all servers. One ordered store per figure, the key is the user id. A broken store never
-- stops the game: every call is caught and the last known list stays.
local Data=game:GetService("DataStoreService")
local players=game:GetService("Players")
local R={}
R.kinds=table.freeze({"Wealth","Revenue","Produced"})
local GAP=120
local TOP=10
local stores,names,written,busy={},{},{},{}
local folder=Instance.new("Folder")
folder.Name="WMRanks"
folder.Parent=game.ReplicatedStorage
local function store(kind)
 if not stores[kind] then
  -- Same separation as the saves: Studio, testers and QA never share a list.
  local scope=workspace:GetAttribute("WMSaveScope") or (if game:GetService("RunService"):IsStudio() then "Studio" else "Friends1")
  stores[kind]=Data:GetOrderedDataStore("Werkstueck_Rank_"..kind,scope)
 end
 return stores[kind]
end
-- Writes the figures of one player that have changed. Test players of a local server have no real id.
function R.write(player,scores)
 local id=player.UserId
 if id<=0 then return end
 -- The last figures of a leaving player wait for a write that still runs.
 while busy[id] do task.wait(.2) end
 busy[id]=true
 local last=written[id] or {}
 written[id]=last
 for _,kind in R.kinds do
  local n=math.floor(scores[kind] or 0)
  if n>0 and last[kind]~=n then
   local ok,why=pcall(function() store(kind):SetAsync(tostring(id),n) end)
   if ok then last[kind]=n else warn("WM rank not written:",kind,why) end
  end
 end
 busy[id]=nil
end
function R.forget(player) written[player.UserId]=nil end
local function nameOf(id)
 if names[id] then return names[id] end
 local here=players:GetPlayerByUserId(id)
 if here then names[id]=here.Name return here.Name end
 local ok,name=pcall(players.GetNameFromUserIdAsync,players,id)
 if ok then names[id]=name return name end
 return "Player"
end
-- One text per list: id:name:value, best first. Names only hold letters, digits and underscores.
function R.read()
 for _,kind in R.kinds do
  local ok,page=pcall(function() return store(kind):GetSortedAsync(false,TOP):GetCurrentPage() end)
  if ok then
   local list={}
   for _,row in page do
    local id=tonumber(row.key)
    if id then table.insert(list,id..":"..nameOf(id)..":"..math.floor(row.value)) end
   end
   folder:SetAttribute(kind,table.concat(list,","))
  else warn("WM ranks not read:",kind,page) end
 end
 if R.changed then R.changed() end
end
-- "12,345,678" is too wide for a board: 12.3 M.
function R.short(n)
 for _,row in {{1e9," B"},{1e6," M"},{1e4," K",1e3}} do
  if n>=row[1] then
   local v=n/(row[3] or row[1])
   return (if v>=100 then ("%d"):format(v) else ("%.1f"):format(v//.1/10))..row[2]
  end
 end
 return tostring(n)
end
-- current() returns the players of this server with their figures.
function R.start(current)
 task.spawn(function()
  task.wait(6)
  while true do
   -- Every write takes a moment, so each one uses fresh figures and skips players who have left.
   for player in current() do
    local scores=player.Parent==players and current()[player]
    if scores then R.write(player,scores) end
   end
   R.read()
   task.wait(GAP)
  end
 end)
end
-- Lists on the three fields of the board: place, name and value, so it needs no translation.
function R.board(screens)
 local lines={}
 for i,screen in screens do
  local gui=Instance.new("SurfaceGui")
  gui.Face=Enum.NormalId.Front gui.SizingMode=Enum.SurfaceGuiSizingMode.PixelsPerStud
  gui.PixelsPerStud=60 gui.LightInfluence=0 gui.MaxDistance=140 gui.AutoLocalize=false
  lines[i]={}
  for n=1,TOP do
   local row={}
   for k,def in {{.03,.1,Enum.TextXAlignment.Left},{.14,.5,Enum.TextXAlignment.Left},{.65,.32,Enum.TextXAlignment.Right}} do
    local l=Instance.new("TextLabel",gui)
    l.BackgroundTransparency=1 l.Font=Enum.Font.GothamBold l.TextScaled=true
    l.TextXAlignment=def[3]
    l.Position=UDim2.fromScale(def[1],.03+(n-1)*.095) l.Size=UDim2.fromScale(def[2],.07)
    l.TextColor3=Color3.fromHex(if n==1 then "FFBF50" elseif k==3 then "7CE0B4" else "FFFCF1")
    l.Text=""
    row[k]=l
   end
   lines[i][n]=row
  end
  gui.Parent=screen
 end
 local function draw()
  for i,kind in R.kinds do
   local list=string.split(folder:GetAttribute(kind) or "",",")
   for n,row in lines[i] or {} do
    local name,value=(list[n] or ""):match("^%d+:([%w_]+):(%d+)$")
    row[1].Text=if name then tostring(n) else ""
    row[2].Text=name or ""
    row[3].Text=if name then (if kind=="Produced" then "" else "$ ")..R.short(tonumber(value)) else ""
   end
  end
 end
 R.changed=draw
 draw()
end
return R

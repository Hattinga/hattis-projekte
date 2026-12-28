-- Studio Edit. Creates or updates the developer panel. Inject server and client: the text of wm02-dev.luau and wm02-dev.client.luau.
-- The hook in WM02Game is a change of that script and does not happen here.
assert(game.PlaceId==79033653140107 and not game:GetService("RunService"):IsRunning())
assert(type(server)=="string" and #server>0 and type(client)=="string" and #client>0,"sources missing")
local made={}
for _,row in {{game.ServerScriptService.WM02Game,"Dev","ModuleScript",server},{game.StarterPlayer.StarterPlayerScripts,"WM02Dev","LocalScript",client}} do
 local parent,name,class,source=table.unpack(row)
 local o=parent:FindFirstChild(name)
 assert(not o or o.ClassName==class,name)
 if not o then
  o=Instance.new(class)
  o.Name=name
 end
 o.Source=source
 o.Parent=parent
 table.insert(made,name..":"..#o.Source)
end
game:GetService("ChangeHistoryService"):SetWaypoint("WM-02 developer panel")
return table.concat(made," ")

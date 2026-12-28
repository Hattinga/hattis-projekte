local w=workspace.WerkstueckWM02 assert(w.WMGround:FindFirstChild("F8"),"ground first") local o={}
for _,n in {"West","Heide","Hang","Au","Muehle","Sued"} do local b,s=w[n].OPBase,w[n].OPSite local m,g=0,0
 for _,p in b:GetDescendants() do if not p:IsA("BasePart") then continue end
  if p.Name:find("^LifeGround_") or p.Name:find("^LifeTrack_") or p.Name:find("^Survey_") then p.Parent=s m+=1 elseif p.Name=="Grass_5F8A3C" or p.Name=="Ground_C6C9C3" or p.Name=="LifeRim" or p.Name=="WestEdge" then p:Destroy() g+=1 end end
 table.insert(o,n.." moved "..m.." gone "..g) end return table.concat(o,"\n")

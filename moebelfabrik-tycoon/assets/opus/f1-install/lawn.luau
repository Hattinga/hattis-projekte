local M=.28 local n=0
for _,k in {'West','Heide','Hang','Au','Muehle','Sued'} do local plot=workspace.WerkstueckWM02[k] local b=plot.OPBase
 local x=b.LifeGround_8BAC56 x.Size=Vector3.new(99.8/M,x.Size.Y,89.8/M)
 for _,o in b:GetChildren() do if o.Name=='LifeRim' then o:Destroy() end end
 -- centre x, centre y, length x, length y in plot metres, the driveway (19.5 to 28.5 at y -45) stays free
 for _,r in {{-49.95,0,.64,90.5},{49.95,0,.64,90.5},{0,44.95,100.5,.64},{-15.25,-44.95,69.5,.64},{39.25,-44.95,21.5,.64}} do
  local p=Instance.new('Part') p.Name='LifeRim' p.Anchored=true p.CanCollide=false p.CanQuery=false p.CanTouch=false p.CastShadow=false p.Material=x.Material p.Color=x.Color
  p.Size=Vector3.new(r[3]/M,.07,r[4]/M) p.CFrame=plot:GetPivot()*CFrame.new(r[1]/M,.09,-r[2]/M) p.Parent=b n+=1 end end
return n

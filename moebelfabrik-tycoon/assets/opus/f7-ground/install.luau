-- F7, Edit only, DRAFT: soft normals for meadow, hills and ridges. Safe to run again. Upload F7_Ground.glb, put the id below.
-- The old parts stay and only get the new mesh (ApplyMesh), so parent, children, tags, attributes, colour, material, transparency,
-- collision and shadow stay by themselves. Everything is checked, also on copies, before the first real part changes.
local ASSET=105622586884082 -- F7_Ground, 0 takes a model of that name in ServerStorage
-- name -> {centre x,y,z, size x,y,z} in Blender metres, written by build.py
local DATA=[==[{"Ground_02_02_Meadow_8BAC56":[-324.0,-196.0,-6.09491,136.0,136.0,5.19217],"Ground_02_03_Meadow_8BAC56":[-324.0,-68.0,-2.00543,136.0,136.0,5.56514],"Ground_02_04_Meadow_8BAC56":[-324.0,61.5,1.022,136.0,133.0,5.124],"Ground_02_05_Meadow_8BAC56":[-328.0,192.0,5.26425,128.0,128.0,3.8075],"Ground_03_02_Meadow_8BAC56":[-192.0,-196.0,-6.03957,128.0,136.0,5.30406],"Ground_03_03_Meadow_8BAC56":[-196.0,-68.0,-2.41391,136.0,136.0,4.74818],"Ground_03_04_Meadow_8BAC56":[-196.0,60.0,1.69077,136.0,136.0,3.78647],"Ground_03_05_Meadow_8BAC56":[-200.0,192.0,5.18,128.0,128.0,3.976],"Ground_04_02_Meadow_8BAC56":[-64.64932,-190.93112,-6.02484,129.29865,125.86224,5.27459],"Ground_04_03_Meadow_8BAC56":[-68.0,-68.0,-1.87985,136.0,136.0,4.1923],"Ground_04_04_Meadow_8BAC56":[-68.0,60.0,1.64736,136.0,136.0,3.87763],"Ground_04_05_Meadow_8BAC56":[-68.0,192.0,5.18,136.0,128.0,3.976],"Ground_05_02_Meadow_8BAC56":[63.89856,-196.0,-5.98638,128.20287,136.0,5.40301],"Ground_05_03_Meadow_8BAC56":[60.0,-68.0,-1.81553,136.0,136.0,4.32093],"Ground_05_04_Meadow_8BAC56":[60.0,60.0,1.7672,136.0,136.0,4.9216],"Ground_05_05_Meadow_8BAC56":[60.0,188.0,5.08959,136.0,136.0,4.15681],"Ground_06_02_Meadow_8BAC56":[188.0,-196.0,-5.22762,136.0,136.0,6.93066],"Ground_06_03_Meadow_8BAC56":[188.0,-68.0,-1.90416,136.0,136.0,4.54788],"Ground_06_04_Meadow_8BAC56":[188.0,60.0,1.97036,136.0,136.0,4.51528],"Ground_06_05_Meadow_8BAC56":[184.0,188.0,5.264,128.0,136.0,3.808],"Ground_07_02_Meadow_8BAC56":[316.0,-200.0,-5.22485,136.0,128.0,6.92512],"Ground_07_03_Meadow_8BAC56":[318.18427,-68.0,-1.72597,131.63148,136.0,4.16406],"Ground_07_04_Meadow_8BAC56":[316.0,60.0,2.04629,136.0,136.0,4.64341],"Ground_07_05_Meadow_8BAC56":[312.0,192.0,5.474,128.0,128.0,3.388],"F1H_Edge_Ea_8BAC56":[388.0,-144.0,-4.59196,8.0,288.0,9.18391],"F1H_Edge_Eb_8BAC56":[388.0,136.0,3.808,8.0,272.0,7.616],"F1H_Edge_Na_8BAC56":[-192.0,280.0,7.912,384.0,64.0,4.34401],"F1H_Edge_Nb_8BAC56":[192.0,188.0,5.91747,384.0,248.0,8.25094],"F1H_Edge_Sa_8BAC56":[-192.0,-272.0,-8.35996,384.0,32.0,1.576],"F1H_Edge_Sb_8BAC56":[192.0,-272.0,-8.28206,384.0,32.0,1.78594],"F1H_Edge_Wa_8BAC56":[-388.0,-264.0,-8.72734,8.0,48.0,0.14361],"F1H_Edge_Wb_8BAC56":[-388.0,264.0,7.392,8.0,16.0,0.448],"F1H_Land_00_8BAC56":[-582.024,-484.771,50.7686,325.952,310.45801,99.92677],"F1H_Land_01_8BAC56":[-588.7845,-207.73699,33.91797,312.431,323.82399,88.45594],"F1H_Land_02_8BAC56":[-588.48151,85.9235,38.31068,313.03699,329.39899,80.02544],"F1H_Land_03_8BAC56":[-588.6035,350.58301,39.67541,312.793,328.90601,67.23952],"F1H_Land_04_8BAC56":[-577.289,644.32899,49.77267,335.422,311.34201,79.54533],"F1H_Land_10_8BAC56":[-302.7345,-488.71001,32.13307,350.71301,302.57999,74.4015],"F1H_Land_11_8BAC56":[-303.882,-214.49451,-1.93397,309.32602,300.98901,13.73035],"F1H_Land_12_8BAC56":[-425.3165,79.128,2.37318,66.633,297.09801,8.33037],"F1H_Land_13_8BAC56":[-292.0825,388.09649,11.1637,337.713,343.64699,10.21611],"F1H_Land_14_8BAC56":[-297.21851,639.509,13.22418,351.211,320.98199,6.44837],"F1H_Land_20_8BAC56":[-4.68349,-489.7605,29.69341,348.04102,300.479,70.2727],"F1H_Land_21_8BAC56":[4.2105,-327.373,-4.28111,312.42102,78.746,8.48937],"F1H_Land_23_8BAC56":[-3.49,404.4985,8.43078,322.66602,264.99701,3.61431],"F1H_Land_24_8BAC56":[1.5485,639.93851,10.0,355.763,320.12299,0.0],"F1H_Land_30_8BAC56":[299.90599,-490.64349,33.9499,326.09,298.71301,75.13464],"F1H_Land_31_8BAC56":[302.03351,-214.1035,-0.56048,330.72101,300.207,17.24687],"F1H_Land_32_8BAC56":[425.877,80.3115,2.80711,67.754,301.16101,9.19821],"F1H_Land_33_8BAC56":[300.7025,384.69752,10.474,331.13699,330.86302,8.6691],"F1H_Land_34_8BAC56":[302.87151,632.5,10.0,364.57901,335.0,0.0],"F1H_Land_40_8BAC56":[588.158,-486.679,41.64272,313.68399,306.642,81.15429],"F1H_Land_41_8BAC56":[589.498,-214.3395,23.95277,311.004,320.795,68.52554],"F1H_Land_42_8BAC56":[590.1185,81.25751,42.57339,309.763,326.487,82.84483],"F1H_Land_43_8BAC56":[586.92,373.062,43.52357,316.16,321.65799,73.64648],"F1H_Land_44_8BAC56":[578.21049,645.2565,33.85146,333.57901,309.487,48.44028],"F1H_Ridge1_00_86A98A":[709.44864,267.5,33.7259,241.10272,415.0,117.4518],"F1H_Ridge1_01_86A98A":[529.40054,589.40054,30.84813,378.80109,378.80109,111.69625],"F1H_Ridge1_02_86A98A":[207.5,769.44864,8.87564,415.0,241.10272,67.75127],"F1H_Ridge1_03_86A98A":[-207.5,769.44864,9.99672,415.0,241.10272,69.99345],"F1H_Ridge1_04_86A98A":[-529.40054,589.40054,38.15115,378.80109,378.80109,126.3023],"F1H_Ridge1_05_86A98A":[-709.44864,267.5,48.75588,241.10272,415.0,147.51176],"F1H_Ridge1_06_86A98A":[-709.44864,-147.5,36.63567,241.10272,415.0,123.27133],"F1H_Ridge1_07_86A98A":[-529.40054,-469.40054,36.60154,378.80109,378.80109,123.20309],"F1H_Ridge1_08_86A98A":[-207.5,-649.44864,38.68204,415.0,241.10272,127.36408],"F1H_Ridge1_09_86A98A":[207.5,-649.44864,34.30222,415.0,241.10272,118.60444],"F1H_Ridge1_10_86A98A":[529.40054,-469.40054,36.04485,378.80109,378.80109,122.08971],"F1H_Ridge1_11_86A98A":[709.44864,-147.5,35.8492,241.10272,415.0,121.69839],"F1H_Ridge2_00_93B2B0":[980.36517,274.30272,78.93935,279.26965,428.60544,207.87871],"F1H_Ridge2_01_93B2B0":[839.10614,630.10075,79.41483,391.27795,443.71768,208.82967],"F1H_Ridge2_02_93B2B0":[570.10075,899.10614,81.51302,443.71768,391.27795,213.02603],"F1H_Ridge2_03_93B2B0":[214.30272,1040.36517,78.21049,428.60544,279.26965,206.42097],"F1H_Ridge2_04_93B2B0":[-214.30272,1040.36517,87.32249,428.60544,279.26965,224.64499],"F1H_Ridge2_05_93B2B0":[-570.10075,899.10614,77.98321,443.71768,391.27795,205.96642],"F1H_Ridge2_06_93B2B0":[-839.10614,630.10075,68.11064,391.27795,443.71768,186.22128],"F1H_Ridge2_07_93B2B0":[-980.36517,274.30272,69.21043,279.26965,428.60544,188.42085],"F1H_Ridge2_08_93B2B0":[-980.36517,-154.30272,76.75327,279.26965,428.60544,203.50655],"F1H_Ridge2_09_93B2B0":[-839.10614,-510.10075,84.77981,391.27795,443.71768,219.55962],"F1H_Ridge2_10_93B2B0":[-570.10075,-779.10611,83.53531,443.71768,391.27789,217.07062],"F1H_Ridge2_11_93B2B0":[-214.30272,-920.36517,80.40215,428.60544,279.26965,210.80431],"F1H_Ridge2_12_93B2B0":[214.30272,-920.36517,84.56973,428.60544,279.26965,219.13945],"F1H_Ridge2_13_93B2B0":[570.10075,-779.10611,79.60974,443.71768,391.27789,209.21948],"F1H_Ridge2_14_93B2B0":[839.10614,-510.10075,79.60974,391.27795,443.71768,209.21948],"F1H_Ridge2_15_93B2B0":[980.36517,-154.30272,88.61821,279.26965,428.60544,227.23642]}]==]
assert(game.PlaceId==79033653140107 and not game:GetService("RunService"):IsRunning())
local Http,Insert,Tags,History=game:GetService("HttpService"),game:GetService("InsertService"),game:GetService("CollectionService"),game:GetService("ChangeHistoryService")
local world=workspace.WerkstueckWM02
local S,origin=.28,Vector3.new(4600,0,0)
local info,total={},0
for name,r in Http:JSONDecode(DATA) do info[name]={at=Vector3.new(r[1],r[3],-r[2]),size=Vector3.new(r[4],r[6],r[5])} total+=1 end
assert(total==84,"data "..total)
-- 1. New meshes by name
local model=if ASSET>0 then Insert:LoadAsset(ASSET) else assert(game.ServerStorage:FindFirstChild("F7_Ground"),"F7_Ground not inserted"):Clone()
local new,n,first={},0,nil
for _,o in model:GetDescendants() do
 assert(not o:IsA("LuaSourceContainer"),"script in asset")
 if o:IsA("MeshPart") then assert(info[o.Name] and not new[o.Name],"unexpected "..o.Name) new[o.Name]=o n+=1 first=first or o end
end
assert(n==total,"new "..n)
-- The importer may turn everything by 180 degrees. Only one of both turns puts all meshes at their place.
local turn
local seen={}
for _,yaw in {CFrame.Angles(0,math.pi,0),CFrame.identity} do
 local try,worst={},0
 for name,o in new do
  local rel=first.CFrame:ToObjectSpace(o.CFrame)
  local at=info[first.Name].at+yaw:VectorToWorldSpace(rel.Position)
  worst=math.max(worst,(at-info[name].at).Magnitude/5,(o.Size-info[name].size).Magnitude)
  try[name]=(yaw*rel.Rotation).Rotation
 end
 table.insert(seen,("%.5f"):format(worst))
 if worst<=.0025 then assert(not turn,"both turns fit") turn=try end
end
assert(turn,"layout of the import does not fit: "..table.concat(seen," "))
-- 2. Old parts: exactly one of each name, at the place and with the size the new mesh was made for
local old={}
for _,o in world:GetDescendants() do
 if o:IsA("MeshPart") and info[o.Name] then assert(not old[o.Name],"twice "..o.Name) old[o.Name]=o end
end
for name,i in info do
 local o=assert(old[name],"missing "..name)
 assert((o.Position-origin-i.at/S).Magnitude<.05,"moved "..name)
 assert((o.Size-i.size/S).Magnitude<.05,"other size "..name)
 assert(math.abs(o.CFrame.UpVector.Y)>.9999 and math.abs(o.CFrame.RightVector.X)>.9999,"turned "..name)
end
local KEEP={"Size","Position","Parent","Color","Material","MaterialVariant","Transparency","Reflectance","CollisionFidelity","RenderFidelity","CollisionGroup","CanCollide","CanQuery","CanTouch","CastShadow","DoubleSided","Anchored","Locked","TextureID"}
local function look(o)
 local r={} for _,k in KEEP do r[k]=o[k] end
 local t=Tags:GetTags(o) table.sort(t)
 r.children=#o:GetChildren() r.tags=table.concat(t,",") r.attributes=Http:JSONEncode(o:GetAttributes())
 return r
end
local function swap(o,name)
 local size,at=o.Size,o.Position
 o:ApplyMesh(new[name]) o.Size=size o.CFrame=CFrame.new(at)*turn[name]
end
local function same(a,b,name)
 for k,v in a do
  local w=b[k]
  assert(if typeof(v)=="Vector3" then (v-w).Magnitude<.001 else v==w,("%s: %s %s -> %s"):format(name,k,tostring(v),tostring(w)))
 end
end
-- 3. Rehearsal on copies
local before,was={},{}
for name,o in old do
 new[name].CollisionFidelity=o.CollisionFidelity new[name].RenderFidelity=o.RenderFidelity
 before[name]=look(o) table.insert(was,name.." "..o.MeshId)
 local c=o:Clone() swap(c,name)
 local r=look(c) r.Parent=o.Parent -- a copy has no parent
 same(before[name],r,name) assert(c.MeshId==new[name].MeshId,"mesh "..name) c:Destroy()
end
-- 4. The swap
History:SetWaypoint("Before F7 ground")
local changed,turned=0,0
for name,o in old do
 if o.MeshId~=new[name].MeshId then changed+=1 end
 if o.CFrame.RightVector:Dot(turn[name].RightVector)<0 then turned+=1 end
 swap(o,name) same(before[name],look(o),name)
end
model:Destroy()
History:SetWaypoint("F7 ground")
return ("OK %d meshes, %d changed, %d had the other turn, layout %s"):format(total,changed,turned,table.concat(seen," ")).."\nmesh ids before:\n"..table.concat(was,"\n")

// node install.mjs <Kind> <asset id> [trailer asset id] > file.luau   Studio Edit: builds WM02Templates.Rig<Kind> from the manifest.
// Kind Lift builds WM02Templates.Lift, it has no physics.
import fs from 'node:fs';import path from 'node:path';import {fileURLToPath} from 'node:url';
const here=path.dirname(fileURLToPath(import.meta.url));
const [,,kind,...ids]=process.argv;
const read=f=>JSON.parse(fs.readFileSync(path.join(here,f),'utf8'));
const lua=v=>Array.isArray(v)?`{${v.map(lua).join(',')}}`:v&&typeof v==='object'?`{${Object.entries(v).filter(([,x])=>x!==undefined).map(([k,x])=>`["${k}"]=${lua(x)}`).join(',')}}`:JSON.stringify(v);
const point=p=>Array.isArray(p)?p:p?.point;
function data(m,k,prefix){
 const names=Object.keys(m.objects);
 const starts=id=>names.filter(n=>n.startsWith(id));
 const doors=[...Object.values(m.doors||{}).map(d=>({parts:d.parts,point:d.hinge.point,axis:d.hinge.axis,open:d.open})),
  ...Object.values(Array.isArray(m.moving)?{}:m.moving||{}).map(d=>({parts:d.meshes,point:d.pivot,axis:d.axis,open:d.range[1]})),
  ...(Array.isArray(m.moving)?m.moving:[]).filter(d=>d.slide).map(d=>({parts:starts(d.mesh),point:d.point,axis:d.axis,open:Math.sign(d.angle[1])*(m.wing||165)}))];
 const back=m.wheels[prefix+'LBack'];
 const hulls=m.hulls.map(h=>h.box||h);
 return {kind:k,prefix,radius:m.radius,width:m.width,track:m.track,axle:m.axle,trackBack:m.trackBack||m.track,widthBack:back.width,
  seat:point(m.seat),mate:point(m.mate),door:m.door,bar:m.steering&&{pivot:m.steering.pivot,axis:m.steering.axis,radius:m.steering.radius},
  hulls,sides:m.hulls.map((h,i)=>/^Side/.test(h.name||'')?i+1:0).filter(Boolean),doors,
  gate:doors.length&&m.rear?[0,m.rear[1]-.25,1.2]:undefined,objects:Object.fromEntries(names.map(n=>[n,{center:m.objects[n].center,size:m.objects[n].size,material:m.objects[n].material,transparency:m.objects[n].transparency}]))};
}
if(kind==='Lift'){
 const m=read('lift/manifest.json');
 const parts=Object.fromEntries(Object.entries(m.objects).map(([n,o])=>[n,{center:o.center,size:o.size,material:o.material,transparency:o.transparency}]));
 process.stdout.write(`-- Root is the origin on the ground, Fork moves up and down, Mast half as far, Holder is the middle of the pallet underside.
local M=.28
local T=game.ServerStorage.WM02Templates
local source=game:GetService("InsertService"):LoadAsset(${ids[0]})
for _,o in source:GetDescendants() do assert(not o:IsA("LuaSourceContainer"),"script in asset") end
local lift=Instance.new("Model") lift.Name="Lift"
local function frame(name,parent,offset)
 local p=Instance.new("Part")
 p.Name=name p.Size=Vector3.one*.5 p.Transparency=1 p.CanCollide=false p.CanTouch=false p.CanQuery=false p.CastShadow=false
 p.Anchored=parent==nil p.Massless=parent~=nil
 p.CFrame=if parent then parent.CFrame*offset else CFrame.identity
 p.Parent=lift
 if parent then local w=Instance.new("Weld") w.Name="Joint" w.Part0=parent w.Part1=p w.C0=offset w.Parent=p end
 return p
end
local root=frame("Root")
local fork,mast=frame("Fork",root,CFrame.identity),frame("Mast",root,CFrame.identity)
frame("Holder",fork,CFrame.new(0,-.03/M,${-2.09}/M))
lift.PrimaryPart=root
lift:SetAttribute("Seat",Vector3.new(${-m.anchors.seat.point[0]},${m.anchors.seat.point[2]},${m.anchors.seat.point[1]})/M)
for name,o in ${lua(parts)} do
 local src
 for _,q in source:GetDescendants() do if q:IsA("MeshPart") and q.Name==name then src=q end end
 assert(src,"missing "..name)
 local want=Vector3.new(o.size[1],o.size[3],o.size[2])/M
 local ratio=src.Size/want
 assert(math.max(ratio.X,ratio.Y,ratio.Z)/math.min(ratio.X,ratio.Y,ratio.Z)<1.05,name.." has other proportions")
 local p=src:Clone() p:ClearAllChildren()
 p.Size=want p.CFrame=CFrame.new(Vector3.new(-o.center[1],o.center[3],o.center[2])/M)
 p.Color=Color3.fromHex(name:match("_(%x+)$")) p.TextureID=""
 p.Material=Enum.Material[o.material] p.Transparency=o.transparency or 0
 p.Anchored=false p.Massless=true p.CanCollide=false p.CanTouch=false p.CanQuery=false
 local base=if name:find("^LiftFork_") then fork elseif name:find("^LiftMast_") then mast else root
 local w=Instance.new("Weld") w.Part0=base w.Part1=p w.C0=base.CFrame:ToObjectSpace(p.CFrame) w.Parent=p
 p.Parent=lift
end
source:Destroy()
local old=T:FindFirstChild("Lift") if old then old:Destroy() end
lift.Parent=T
return "Lift "..#lift:GetChildren()
`);
 process.exit();
}
const semi=kind==='TruckBig';
const folder={Quad:'quad',Pickup:'pickup',Van:'van',Truck:'truck',Supply:'truck'}[kind];
const a=data(read(semi?'semi/manifest-tractor.json':folder+'/manifest.json'),kind,semi?'Semi':kind==='Supply'?'Truck':kind);
let out=fs.readFileSync(path.join(here,'rig.luau'),'utf8').replace(/\r/g,'')+`
local T=game.ServerStorage.WM02Templates
local function load(id)
 local model=game:GetService("InsertService"):LoadAsset(id)
 for _,o in model:GetDescendants() do assert(not o:IsA("LuaSourceContainer"),"script in asset") end
 return model
end
local source=load(${ids[0]})
local rig,height=vehicle(T.Rig,${lua(a)},source)
source:Destroy()
`;
if(semi){
 const m=read('semi/manifest-trailer.json'),t=read('semi/manifest-tractor.json');
 const d=data(m,'Trailer','Trailer');
 Object.assign(d,{length:8,axle:(m.axles[0]+m.axles[1])/2,kingpin:{tractor:t.kingpin.point[1],trailer:m.kingpin.point[1],height:t.kingpin.point[2]}});
 out+=`local source2=load(${ids[1]})
trailer(rig,${lua(d)},height,source2)
source2:Destroy()
`;
}
if(kind==='Supply')out+=`-- The supply truck is the flatbed with three pallets across.
for _,o in rig:GetChildren() do
 if o.Name:find("Podium") then o:Destroy() continue end
 local rest=o.Name:match("^TruckPallet(_.+)")
 if rest then
  for i,y in {.81,2.16,3.51} do
   local p=o:Clone() p.Name="TruckPallet"..i..rest
   for _,w in p:GetChildren() do if w:IsA("WeldConstraint") then w:Destroy() end end
   p.CFrame+=Vector3.new(0,0,(y-2.16)/.28) weld(p,rig.Chassis) p.Parent=rig
  end
  o:Destroy()
 end
end
`;
out+=`local old=T:FindFirstChild(rig.Name)
if old then old:Destroy() end
rig.Parent=T
return rig.Name.." "..#rig:GetDescendants().." height "..height
`;
process.stdout.write(out);

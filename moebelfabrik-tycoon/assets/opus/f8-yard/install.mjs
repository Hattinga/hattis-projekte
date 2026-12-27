// node install.mjs solids            writes the collision boxes of the manifest into tools/studio/wm02-yard-solids.luau
// node install.mjs <yard asset id>   prints the Luau for Studio Edit: replaces the yard groups in ServerStorage.OP_Plot
import fs from 'node:fs';import path from 'node:path';import {fileURLToPath} from 'node:url';
const here=path.dirname(fileURLToPath(import.meta.url));
const m=JSON.parse(fs.readFileSync(path.join(here,'manifest.json'),'utf8'));
const lua=v=>Array.isArray(v)?`{${v.map(lua).join(',')}}`:v&&typeof v==='object'?`{${Object.entries(v).map(([k,x])=>`["${k}"]=${lua(x)}`).join(',')}}`:JSON.stringify(v);
if(process.argv[2]==='solids'){
 const rows={};
 for(const [id,g] of Object.entries(m.groups)) if(id!=='Extras') rows[id]=g.solids;
 let n=0;for(const [part,p] of Object.entries(m.groups.Extras.parts)){rows['Extras_'+part]=m.groups.Extras.solids.slice(n,n+=p.places.length);}
 if(n!==m.groups.Extras.solids.length) throw Error('solids of the extras do not match their places');
 fs.writeFileSync(path.join(here,'../../../tools/studio/wm02-yard-solids.luau'),
  '-- F8: collision boxes of the yard, written by assets/opus/f8-yard/install.mjs. x, y, width, depth, height, bottom, turn in degrees.\nreturn {\n'
  +Object.entries(rows).map(([k,v])=>` ${k}=${lua(v)}`).join(',\n')+'\n}\n');
}else{
 const all={};for(const g of Object.values(m.groups)) for(const [n,o] of Object.entries(g.objects)) all[n]={center:o.center,size:o.size,material:o.material,transparency:o.transparency};
 process.stdout.write(`local M=.28
local kit=game.ServerStorage.OP_Plot
local source=game:GetService("InsertService"):LoadAsset(${process.argv[2]})
for _,o in source:GetDescendants() do assert(not o:IsA("LuaSourceContainer"),"script in asset") end
local all=${lua(all)}
-- The materials tint the colour, same gains as in f2-install/ground.luau.
local GAIN={Asphalt={.658,.754,.829},Concrete={1.172,1.16,1.169}}
local new={}
for name,o in all do
 local src
 for _,q in source:GetDescendants() do if q:IsA("MeshPart") and q.Name==name then src=q end end
 assert(src,"missing "..name)
 local want=Vector3.new(math.max(o.size[1],.014),math.max(o.size[3],.014),math.max(o.size[2],.014))/M
 for _,a in {"X","Y","Z"} do if want[a]>1 then assert(math.abs(src.Size[a]/want[a]-src.Size.X/want.X)<.05*src.Size.X/want.X,name.." has other proportions") end end
 local p=src:Clone() p:ClearAllChildren()
 p.Size=want p.CFrame=CFrame.new(Vector3.new(o.center[1],o.center[3],-o.center[2])/M)*CFrame.Angles(0,math.pi,0) -- the import turns meshes by half
 local c,g=Color3.fromHex(name:match("_(%x+)$")),GAIN[o.material] or {1,1,1}
 p.Color=Color3.new(math.min(1,c.R*g[1]),math.min(1,c.G*g[2]),math.min(1,c.B*g[3])) p.TextureID=""
 p.Material=Enum.Material[o.material] p.Transparency=o.transparency or 0
 p.Anchored=true p.CanCollide=false p.CanTouch=false p.CanQuery=false
 p.CastShadow=not (name:find("^Yard_") or name:find("^Lines_") or name:find("^KPath_"))
 table.insert(new,p)
end
local gone=0
for _,o in kit:GetDescendants() do
 if not o:IsA("MeshPart") then continue end
 local id=o.Name:match("^(.-)_")
 -- Only the mesh itself and its own empty holder: some models hold whole buildings.
 if table.find({"Yard","Lines","Fence","Posts","Plants","KPath","Site","Extras"},id) then
  local holder=o.Parent
  o:Destroy() gone+=1
  if holder~=kit and #holder:GetChildren()==0 then holder:Destroy() end
 end
end
for _,p in new do p.Parent=kit end
source:Destroy()
return "removed "..gone.." added "..#new
`);
}

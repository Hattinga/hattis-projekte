// node install-drives.mjs <asset id of F8_Drives>   prints the Luau for Studio Edit: white lines of the six driveways into OPBase
import fs from 'node:fs';import path from 'node:path';import {fileURLToPath} from 'node:url';
const here=path.dirname(fileURLToPath(import.meta.url));
const d=JSON.parse(fs.readFileSync(path.join(here,'manifest.json'),'utf8')).drives.yards;
const rows=Object.entries(d).flatMap(([plot,p])=>Object.entries(p.objects).map(([n,o])=>`{"${plot}","${n}",${[...o.center,...o.size].join(',')}}`));
process.stdout.write(`local M=.28
local source=game:GetService("InsertService"):LoadAsset(${process.argv[2]})
local world=workspace.WerkstueckWM02
local n=0
for _,r in {${rows.join(',')}} do
 local src
 for _,q in source:GetDescendants() do assert(not q:IsA("LuaSourceContainer"),"script in asset") if q:IsA("MeshPart") and q.Name==r[2] then src=q end end
 assert(src,"missing "..r[2])
 local base=world[r[1]].OPBase
 for _,o in base:GetChildren() do if o.Name==r[2] then o:Destroy() end end
 local p=src:Clone() p:ClearAllChildren()
 p.Size=Vector3.new(math.max(r[6],.004),math.max(r[8],.004),math.max(r[7],.004))/M
 p.CFrame=world[r[1]]:GetPivot()*CFrame.new(r[3]/M,r[5]/M,-r[4]/M)*CFrame.Angles(0,math.pi,0) -- the import turns meshes by half
 p.Color=Color3.fromHex(r[2]:match("_(%x+)$")) p.TextureID="" p.Material=Enum.Material.SmoothPlastic
 p.Anchored=true p.CanCollide=false p.CanTouch=false p.CanQuery=false p.CastShadow=false
 p.Parent=base n+=1
end
source:Destroy()
return "lines "..n
`);

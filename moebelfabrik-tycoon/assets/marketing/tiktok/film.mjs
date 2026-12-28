// node film.mjs <5|6|8|10|11|12|13|14> [standbild=0.5] [halten=6] : die Kamerafahrten des Trailers mit hochkanten Bahnen (fov = Bildbreite), nach stdout.
import fs from 'node:fs';import {execFileSync} from 'node:child_process';import {fileURLToPath} from 'node:url';
const [n,...rest]=process.argv.slice(2);
let s=execFileSync(process.execPath,[fileURLToPath(new URL('../trailer/snippet.mjs',import.meta.url)),n,...rest],{encoding:'utf8'});
const tausch=(a,b)=>{if(s.split(a).length!==2)throw Error('Stelle nicht eindeutig: '+a);s=s.replace(a,()=>b)};
tausch('local function punkt(list,a)',`-- Hochkant
do local function neu(id,w) for k,v in w do BAHN[id][k]=v end end
neu(5,{auge={{-30,-34,2.4},{-28,-32,3.2},{-25,-30,4.6}},ziel={{-18,0,3.6},{-16.5,0,3.4}},fov={56,50}})
neu(6,{auge={{-9.0,6.0,1.9},{-11.2,6.0,1.75}},ziel={{-17,9.2,1.2},{-21,9.6,1.1}},fov={62,56}})
neu(8,{fov={60,54}})
neu(10,{auge={{2.6,-6.6,2.9},{2.0,-5.2,2.5}},ziel={{0,-1.2,1.2},{0,-1.4,1.25}},fov={52,40},links=true})
neu(11,{fov={52,60}})
neu(12,{auge={{34,-84,30},{30,-90,37},{22,-95,44}},ziel={{-2,2,0},{-2,2,0}},fov={50,48}})
neu(13,{fov={62,56}})
neu(14,{auge={{-34,-62,14},{-44,-78,30},{-50,-92,50}},ziel={{-6,2,2},{-2,4,2}},fov={56,50}})
end
local function punkt(list,a)`);
tausch('cam.CameraType=Enum.CameraType.Scriptable cam.CFrame=cf cam.FieldOfView=fov',`cam.CameraType=Enum.CameraType.Scriptable cam.CFrame=cf*CFrame.Angles(0,0,math.pi/2) cam.FieldOfView=fov
    if id==10 and rig then -- ein einzelner Hocker auf der Ladeflaeche
     if not hocker then hocker=game.ReplicatedStorage.TTFundus.Stool:Clone() hocker:ScaleTo(1.5) hocker.Parent=workspace merke(function() hocker:Destroy() end) end
     local c=rig.Chassis hocker:PivotTo(c.CFrame*CFrame.new(0,LADE/M-(rig:GetAttribute("Height") or 1.8),1.5/M))
    end`);
tausch('local mal=AUFTRAG.zeitlupe or 1','local hocker local LADE=1.05\nlocal mal=AUFTRAG.zeitlupe or 1');
console.log(s);

// node install.mjs <asset id of F5_Signs> <asset id of F5_Street> <output.luau> : joins manifests and install.luau for Studio
import fs from 'node:fs';const r=f=>fs.readFileSync(new URL(f,import.meta.url),'utf8');
fs.writeFileSync(process.argv[4],`local SIGNS=[==[${JSON.stringify(JSON.parse(r('manifest.json')))}]==]\nlocal STREET=[==[${JSON.stringify(JSON.parse(r('street.json')))}]==]\nlocal SIGNSID,STREETID=${+process.argv[2]},${+process.argv[3]}\n`+r('install.luau'));

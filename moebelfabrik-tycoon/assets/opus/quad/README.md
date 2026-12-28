# OP-01 Quad und Anhänger

> **Stand 28.12.2026:** Abgelöst. Das Quad im Spiel ist seit F7 die [zweite Fassung](../v2-vehicles/quad/README.md). Der Anhänger `OP_Trailer` hatte im Spiel nie einen Platz, siehe [OP-01](../../../docs/evidence/OP01.md).

| | Bestand | Vergleichsmodell | OP_Quad | OP_Trailer |
|---|---:|---:|---:|---:|
| Dreiecke | 27.720 | 37.442 | 23.934 | 6.188 |
| Meshes | 34 | 26 | 21 | 18 |

Bauen: `build.py`, `trailer.py`; prüfen: `verify.py` (jeweils `blender -b --factory-startup -t 2 -P …`). Bilder: `render.py`, `sheet.py`. GLB: `~/RobloxUploads/OP_Quad.glb`, `OP_Trailer.glb`.

**Lage.** Quad in Hofkoordinaten (frame plot), Fahrgestell bei (-19, -15), Front nach -y. L liegt bei größerem x. Radmitten nach dem Rig: Spur 0,88 m, Radstand 1,24 m, Höhe 0,35 m, Reifenradius 0,29 m. Der Bestand hatte Spur 0,832 m und alle vier Räder durch einen Exportfehler in der Fahrzeugmitte.

**Einbau**
- `wm02-quad.luau` sucht `_ATV`. Beim Einbau den Hofnamen voranstellen, z. B. `West_ATVLFront_22252A`. Für die anderen fünf Höfe dieselben Meshes am jeweiligen Hof platzieren.
- Das Skript setzt jedes Radmesh mit seiner Boxmitte auf die Radachse. Alle drei Meshes je Rad haben deshalb exakt dieselbe Boxmitte.
- `ATV_3855FA` ist der Zierstreifen und umfärbbar, der Lack ist `ATV_CDB78E`.
- Trägeroberkante 0,836 m, Ladung sitzt laut Skript mit der Mitte auf 0,92 m. Sitzoberkante etwa 0,82 m, Rig-Sitz 0,83 m.
- Anhänger: Ursprung unter der Kupplungskugel, auf West (-19, -13,962, 0). Räder `TrailerL_*`/`TrailerR_*`, Rückwand `TrailerGate_*` mit Scharnier im Manifest unter `tailgate`.

**Offen**
- Nur in Blender geprüft. Der Hofboden der Szene liegt bei z = 0, das Rig rechnet mit 0,07. Steht das Quad geparkt sichtbar über dem Boden, muss die Starthöhe im Spiel um 0,07 m sinken.
- Der Anhänger lässt sich bis 75 Grad einknicken. Er ist breiter als der alte P02-Anhänger (1,53 statt 1,20 m), ein Rig dafür fehlt.

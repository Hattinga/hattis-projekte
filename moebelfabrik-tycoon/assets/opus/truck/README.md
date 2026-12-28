# OP_Truck und OP_Goods4

> **Stand 28.12.2026:** Der Lkw ist abgelöst, seit [F7](../../../docs/evidence/F7.md) gilt die [zweite Fassung](../v2-vehicles/truck/README.md). Die Tischware kam mit [R1-01](../../../docs/evidence/R101.md) ins Spiel.

`bash run.sh truck_build.py`, `goods_build.py`, `verify.py`, `icons.py`, `render.py <leer beladen hinten pritsche kabine waren>`. GLB: `~/RobloxUploads/OP_Truck.glb`, `OP_Goods4.glb`. Icons in `icons/`.

| | Meshes | Dreiecke | Länge/Breite × Breite/Tiefe × Höhe in m |
|---|---:|---:|---|
| Truck (mit Palette 240) | 22 | 10.812 | 6,11 × 2,19 (mit Spiegeln) × 2,45 |
| TableKit / TableSanded | 5 / 4 | 1.288 / 1.148 | 0,514 × 0,411 × 0,138 / 0,570 × 0,410 × 0,094 |
| Table / TablePaint | 3 / 1 | je 1.092 | 0,422 × 0,420 × 0,542 |
| TableCarton / Pallet | 5 / 4 | 368 / 1.240 | 0,433 × 0,435 × 0,594 / 1,2 × 0,8 × 0,146 |

**Einbau**
- Rahmen, Räder, Lenkrad, Umfärben und Glas wie beim Van (`../vehicles/README.md`). Umgefärbt wird nur `Truck_3855FA`.
- 24 Plätze, 12 Paare, `yaw` 0. Paare 1 bis 6 unten, 7 bis 12 oben, je Lage von vorn nach hinten, zuerst rechts (-x), dann links.
- Die obere Lage liegt fest 0,61 m höher und passt zu Tisch- und Stuhlkarton. Flachere Ware schwebt oben: dort Höhe = z der unteren Lage + Warenhöhe.
- `TruckPallet_` liegt mittig unter der Ladung, Länge in Fahrtrichtung. Bei jeder Ladung einblenden, sonst schweben die Plätze 6 und 7, und 2, 3, 10, 11 liegen nur teilweise auf. Außen, vorn und hinten trägt ein festes Podest (0,145 m).
- E5673B kennzeichnet den Tisch. `cells.<Ware>.origin` ist Unterkante Mitte. `OP_Goods` hat schon andere Gruppen `Table` und `Pallet`, beim Import nicht vermischen.

**Offen**
- Nur in Blender geprüft, kein Rig. Räder frei bei 32 Grad und 3 cm Einfedern, mehr ist nicht geprüft.
- Ladebordwand und Hubwagen gehören fest zum Aufbau und bewegen sich nicht. Das hintere Podest versperrt der Palette den Weg.
- Die Tischware ist nicht gegen die Stationen geprüft.

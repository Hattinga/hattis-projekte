# OP_TruckBig, OP_Lift und OP_Goods5

> **Stand 28.12.2026:** Großer Lkw und Stapler sind abgelöst, seit [F7](../../../docs/evidence/F7.md) gelten [Sattelzug](../v2-vehicles/semi/README.md) und [neuer Stapler](../v2-vehicles/lift/README.md). Die Schrankware (`OP_Goods5`) kam mit [R2-01](../../../docs/evidence/R201.md) ins Spiel.

`bash run.sh truckbig_build.py`, `lift_build.py`, `goods_build.py`, `verify.py`, `icons.py`, `render.py <front seite heck kabine stapler gabel laden waren>`. GLB: `~/RobloxUploads/OP_TruckBig.glb`, `OP_Lift.glb`, `OP_Goods5.glb`. Icons in `icons/`.

| | Meshes | Dreiecke | Breite × Länge/Tiefe × Höhe in m |
|---|---:|---:|---|
| TruckBig (kleiner Lkw: 22 / 10.812) | 27 | 12.684 | 2,52 (mit Spiegeln) × 8,73 × 3,14 |
| Lift | 19 | 4.102 | 1,09 × 3,18 (mit Gabel) × 2,62 |
| ClosetKit / ClosetSanded | 23 zusammen | 1.068 / 1.584 | 0,569 × 0,403 × 0,099 / 0,570 × 0,410 × 0,076 |
| Closet / ClosetPaint / ClosetCarton | | 1.032 / 1.032 / 464 | 0,424 × 0,308 × 0,590 (zweimal) / 0,433 × 0,435 × 0,596 |

**Einbau**
- Lkw: Radnamen und Felder wie `OP_Truck`, Radstand 5,10, Spur 1,87, Rad 0,48 × 0,26 m. Umgefärbt wird nur `Truck_3855FA` (auch die Plane).
- Plätze: `yaw` 90, je Palette drei Lagen zu vier Paaren, Lagenabstand 0,43 m. Einzelware auf 0,29 m Breite verkleinern (`goodsWidth`, wie auf der Fertigpalette). Flache Ware und Holz je Paar in voller Größe. Unverpackte Stühle brauchen 0,475 m je Lage.
- Paletten liegen mit der langen Seite in Fahrtrichtung. `TruckPallet1_` bis `3_` einzeln schalten, `pallets` nennt Mitte und Paare.
- Stapler: Origin Mitte Rumpf, `LiftFork_*` nur in z verschieben (0 bis 2,1 m). `fork.load` ist die Palettenmitte, 2,07 m vor dem Ursprung. Einfahren bei Hub = Palettenunterkante, ab 0,052 m mehr hebt sie ab.
- Am Lkw steht der Stapler quer, Ursprung 2,07 m neben der Lkw-Mitte. Beide Seiten gehen.
- Kennfarbe Schrank A83DB2 (Türfüllung D391DC). Vorderseite -Y.

**Offen**
- Nur in Blender geprüft, kein Rig. Die Gabel trägt auf dem Lkw 0,63 m der 0,8 m tiefen Palette.
- Bei Parkplatz x = 43 bleiben rechts bis 47,5 nur 3,35 m. Zum geraden Herausziehen mit Palette braucht der Stapler 3,39 m. Lkw besser auf x = 42,5 oder weniger stellen.
- Mast ohne Innenrahmen, Ketten und Zylinder bewegen sich nicht mit. Bordwände, Gardinen und Heckwand sind fest.

# OP_Pickup und OP_Van

> **Stand 28.12.2026:** Abgelöst. Pickup und Van waren ab [R0-03](../../../docs/evidence/R003.md) im Spiel, seit [F7](../../../docs/evidence/F7.md) gelten die zweiten Fassungen von [Pickup](../v2-vehicles/pickup/README.md) und [Van](../v2-vehicles/van/README.md).

| | Pickup | Van | Quad |
|---|---:|---:|---:|
| Dreiecke | 8.518 | 8.996 | 23.934 |
| Meshes (Fahrgestell, Räder, Lenkrad) | 17 (8+8+1) | 17 (8+8+1) | 21 |
| Länge × Breite × Höhe in m, mit Spiegeln | 4,23 × 1,74 × 1,74 | 4,56 × 1,78 × 2,14 | |
| Ladung klein / groß | 6 / 3 | 12 / 6 | |

`run.sh build.py`, `verify.py`, `render.py <pickup van alle hinten kabine>`, `icons.py`. GLB: `~/RobloxUploads/OP_Pickup.glb`, `OP_Van.glb`. Icons: `out/`.

**Einbau**
- Rahmen local, Ursprung am Boden zwischen den Achsen, Front nach -y wie beim Quad, L = +x = Fahrerseite.
- Räder: alle Meshes eines Rads haben ihre Boxmitte genau in der Nabe. Zuordnung über `PickupLFront_` usw. klappt wie in `wm02-quad.luau`, das Muster dort sucht aber `_ATV`.
- `slots` und `pairs` sind Unterkante Mitte. Beim Van steht `yaw` 90: Plätze und große Pakete liegen längs, Reihenfolge von vorn nach hinten. Die Slotabstände sind 0,44 m, die festen ±0,16 m aus `V.display` gelten hier nicht.
- Stühle, Hocker und Kartons passen in voller Größe, das Verkleinern auf 0,29 m ist nicht nötig.
- Umfärben: nur `Pickup_3855FA` bzw. `Van_3855FA`. Glas ist `*_83B4CB`, Transparenz 0,75.
- Lenkrad um `steering.axis` durch `steering.pivot` drehen.
- Räder sind frei bei 32 Grad Einschlag und 3 cm Einfedern. Mehr Federweg ist nicht geprüft.

**Offen**
- Nur in Blender geprüft, kein Rig (Radstand 2,50 / 2,60 m, Spur 1,47 / 1,51 m).
- Heckklappe des Pickups ist fest, der Van hat hinten ein halb offenes Rolltor ohne Animation. Kollisionsquader haben hinten keine Wand und beim Van kein Dach über dem Laderaum.

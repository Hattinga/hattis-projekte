# OP_Goods6: Sofa und Vitrine

> **Stand 28.12.2026:** Eingebaut, Beleg [R3-01](../../../docs/evidence/R301.md) (Version 262). „Offen“ unten ist der Stand vor dem Einbau und danach nicht einzeln nachgeprüft.

`bash run.sh goods_build.py`, `verify.py`, `icons.py`, `render.py <waren rueck flach nah palette hand>`. GLB: `~/RobloxUploads/OP_Goods6.glb`. Icons (256 px, transparent) in `icons/`, dazu `MixedPallet`.

| Gruppe | Meshes | Dreiecke | Breite × Tiefe × Höhe in m |
|---|---:|---:|---|
| SofaKit | 5 | 700 | 0,569 × 0,395 × 0,118 |
| SofaSanded | 4 | 572 | 0,570 × 0,396 × 0,077 |
| Sofa / SofaPaint | 3 / 3 | 556 / 624 | 0,424 × 0,298 × 0,340 / 0,424 × 0,300 × 0,340 |
| SofaCarton | 5 | 584 | 0,433 × 0,434 × 0,596 |
| VitrineKit | 4 | 600 | 0,569 × 0,395 × 0,093 |
| VitrineSanded | 4 | 544 | 0,570 × 0,396 × 0,075 |
| Vitrine / VitrinePaint | 3 / 4 | 608 / 656 | 0,424 × 0,286 × 0,590 (zweimal) |
| VitrineCarton | 5 | 540 | 0,433 × 0,434 × 0,596 |

Zusammen 40 Meshes, 5.984 Dreiecke.

**Einbau**
- Wie `OP_Goods5`: `cells` nennt `origin` (Unterkante Mitte) und `size`, Vorderseite -Y. `Width` ist `size[0]`. `Kit` und `Sanded` gehören in die Liste `flat` von `wm02-quad.luau`.
- Kennfarbe A83DB2, Polster und Füllungen D391DC wie beim Schrank. Glas nur `VitrinePaint_83B4CB`, Transparenz 0,72, vier Scheiben in einem Mesh.
- Kartons: Sofa mit einem breiten Streifen, Vitrine mit zwei schmalen. Beide so groß wie der Schrankkarton, damit Mischpaletten ohne Lücken stapeln.
- Flache Ware ist 0,396 m tief und passt damit in das Palettenraster von 0,40 m (Schrank: 0,41 m).

**Offen**
- Nur in Blender geprüft, nicht in Studio oder auf dem Handy.
- Bei 0,41 m Lagenabstand bleiben zwischen den Kartonlagen 10 mm Luft, wie beim Schrank. Das Icon und `views/palette.png` stapeln dicht.
- Das Sofa ist 0,34 m hoch, der Schrank 0,59 m. Ob Spannbacken und Lackdüsen der vorhandenen Maschinen dazu passen, ist beim Einbau zu prüfen.

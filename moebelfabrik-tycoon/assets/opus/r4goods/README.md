# OP_Goods7: Bett und Kommode

> **Stand 28.12.2026:** Eingebaut, Beleg [R4-01](../../../docs/evidence/R401.md) (Version 273). „Offen“ unten ist der Stand vor dem Einbau und danach nicht einzeln nachgeprüft.

`bash run.sh goods_build.py`, `verify.py`, `icons.py`, `render.py <waren rueck flach nah palette hand>` (höchstens zwei Ansichten je Lauf). GLB: `~/RobloxUploads/OP_Goods7.glb`. Icons (256 px, transparent) in `icons/`, dazu `MixedPallet`.

| Gruppe | Meshes | Dreiecke | Breite × Tiefe × Höhe in m |
|---|---:|---:|---|
| BedKit / BedSanded | 5 / 3 | 588 / 516 | 0,569 × 0,395 × 0,101 / 0,570 × 0,396 × 0,077 |
| Bed / BedPaint | 4 / 3 | 664 / 648 | 0,424 × 0,270 × 0,311 / 0,424 × 0,272 × 0,311 |
| BedCarton | 5 | 540 | 0,434 × 0,434 × 0,596 |
| DresserKit / DresserSanded | 5 / 4 | 600 / 556 | 0,569 × 0,395 × 0,109 / 0,570 × 0,396 × 0,079 |
| Dresser / DresserPaint | 3 / 3 | 624 / 624 | 0,424 × 0,267 × 0,392 (zweimal) |
| DresserCarton | 5 | 584 | 0,434 × 0,437 × 0,596 |

Zusammen 40 Meshes, 5.944 Dreiecke.

**Einbau**
- Wie `OP_Goods6`: `cells` nennt `origin` (Unterkante Mitte) und `size`, Vorderseite -Y, Kopfteil bei +X. `Kit` und `Sanded` gehören in die Liste `flat` von `wm02-quad.luau`.
- Kennfarben neu: Bett 4CAF3C mit BFE59A, Kommode F7C21C mit FFEAA0. Kein Glas.
- Kartons: Bett mit grünem Band oben und unten, Kommode mit gelbem Band unten und gelbem Feld hinter dem Piktogramm.
- Rohe Bausätze aus dunklem Holz (BE8452, 9A6238) mit Gurten, geschliffene Teile hell auf einer Ablage in Kennfarbe.

**Offen**
- Nur in Blender geprüft, nicht in Studio oder auf dem Handy.
- Bett (0,31 m) und Kommode (0,39 m) sind niedriger als der Schrank (0,59 m). Spannbacken und Lackdüsen beim Einbau prüfen.
- Kartons sind bis zu 4 mm tiefer als in r3goods. Bei 0,41 m Lagenabstand bleiben wie dort rund 10 mm Luft.

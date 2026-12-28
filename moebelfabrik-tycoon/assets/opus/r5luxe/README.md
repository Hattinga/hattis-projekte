# OP_Luxe8: Luxusmöbel, Luxuskartons, Veredelungsaufsatz, Schild

> **Stand 28.12.2026:** Eingebaut, Beleg [R5-01](../../../docs/evidence/R501.md) (Version 281). „Offen“ unten ist der Stand vor dem Einbau und danach nicht einzeln nachgeprüft.

`bash run.sh build.py`, `verify.py <ware|einbau>`, `icons.py`, `render.py <moebel abstand nah kartons modul spieler schild>` (höchstens zwei Ansichten je Lauf). GLB: `~/RobloxUploads/OP_Luxe8.glb`. Icons (256 px, transparent) in `icons/`.

| Möbel | Meshes / Dreiecke | Karton, Aufsatz | Meshes / Dreiecke |
|---|---:|---|---:|
| TableLux | 3 / 976 | TableLuxCarton | 3 / 428 |
| ClosetLux | 3 / 652 | ClosetLuxCarton | 3 / 524 |
| SofaLux | 3 / 1.020 | SofaLuxCarton | 3 / 644 |
| VitrineLux | 5 / 1.044 | VitrineLuxCarton | 3 / 600 |
| BedLux | 5 / 976 | BedLuxCarton | 3 / 600 |
| DresserLux | 3 / 952 | DresserLuxCarton | 3 / 620 |
| MaxBadge | 4 / 284 | LuxModule | 5 / 1.266 |

Zusammen 49 Meshes, 10.586 Dreiecke, 12 Farben. Ersetzt nichts.

**Einbau**
- Möbel und Kartons haben dieselben Außenmaße wie `…Paint` und `…Carton` der Serie. Setzen wie `OP_Goods4` bis `OP_Goods7`, Vorderseite -Y.
- `cells.LuxModule.origin` ist die Gehäusemitte von `TPack0` auf dem Boden, nicht die Portalmitte (x -2,48). Auf (-30,5 / 8,8 / 0) plus Versatz der Linie legen, ohne Drehung. `collision` nennt zwei Quader im Rahmen dieser Datei.
- `cells.MaxBadge.mounts` nennt die Stelle für alle fünf Maschinen, überall (-0,80 / -0,986 / 1,955) ab Gehäusemitte.

**Offen**
- Nur in Blender geprüft, nicht in Studio oder auf dem Handy. Die Presse ist ein festes Teil ohne Bewegung.
- Vom Portal zum Ausbauring `TPack1` und zur Bandecke bleiben je 0,18 m. Unter der Presse sind 0,72 m über dem Band frei.

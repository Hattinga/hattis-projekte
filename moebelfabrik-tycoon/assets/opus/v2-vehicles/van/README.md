# Van, zweite Fassung

> **Stand 28.12.2026:** Im Spiel seit [F7](../../../../docs/evidence/F7.md), dort angesehen. Auf einem echten Handy nicht geprüft.

Hoher Kastenwagen für Pakete: geschlossene Seiten, Schiebetür mit Laufschiene rechts (-X), zwei Hecktüren zum Öffnen.

| | alt | neu |
|---|---:|---:|
| Dreiecke / Meshes | 8.996 / 17 | 10.934 / 26 |
| Länge × Breite × Höhe in m, mit Spiegeln | 4,56 × 1,78 × 2,14 | 5,80 × 2,19 × 2,70 |

`bash run.sh build.py`, `verify.py`, `render.py <vorn hinten seite rechts augenhoehe offen leer kabine alt icon>`. Kartons für die Prüfung kommen aus `../../stations/Goods.blend`.

- **Lack:** `Van_3855FA`, `VanDoorL_3855FA`, `VanDoorR_3855FA` zusammen umfärben.
- **Türen:** alle Meshes `VanDoorL_*` / `VanDoorR_*` um `doors.*.hinge` drehen, links 0 bis -110, rechts 0 bis +110 Grad um +Z. Platzbedarf offen bis y = 3,86. Die Schiebetür ist fest.
- **Laden:** Boden 0,81 m, 12 `slots` und 6 `pairs`, Unterkante Mitte, Reihenfolge wie alt. `hulls` haben hinten keine Wand, geschlossene Türen brauchen bei Bedarf eine eigene.
- **Räder:** frei bei 37 Grad um die Achse 5 cm innerhalb der Radmitte, Federweg nach oben vorn 10,5 cm, hinten 11,5 cm. Dafür stehen hinten zwei Radkästen 7 cm hoch im Laderaum (|x| über 0,66, y 1,45 bis 2,05), alle `slots` bleiben frei.
- **Offen:** nur in Blender geprüft. Der linke Unterarm des Beifahrers liegt bis 9 cm im Fahrer, bis das Spiel die Hände auf die Oberschenkel legt.

Bauweise: Dachsicken, geteilte Hecktüren und Radkästen wie bei einem üblichen Lieferwagen, eigener Entwurf.

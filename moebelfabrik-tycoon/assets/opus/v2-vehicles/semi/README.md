# Sattelzug: `tractor.glb` (Semi) und `trailer.glb` (Trailer)

> **Stand 28.12.2026:** Im Spiel seit [F7](../../../../docs/evidence/F7.md), dort angesehen. Auf einem echten Handy nicht geprüft.

`bash run.sh build.py`, `verify.py`, `render.py <closed bend load open player side rear front cab coupling icon>`. Maße (Länge, Breite, Radstand, Kupplung, Achsen) stehen oben in `build.py`. Danach immer `verify.py` laufen lassen; unter etwa 2,3 m Breite passen zwei Figuren nicht mehr nebeneinander.

| | Meshes | Dreiecke | Breite × Länge × Höhe in m |
|---|---:|---:|---|
| Zugmaschine | 18 | 11.308 | 2,35 (mit Spiegeln 2,64) × 4,90 × 3,28 |
| Auflieger | 25 | 8.330 | 2,40 × 8,01 × 3,18 |

- **Kuppeln:** `kingpin` beider Manifeste aufeinanderlegen und um z drehen. Bis 90 Grad je Seite frei, bis 72 Grad Knick auch bei 8 Grad Nicken vor und zurück. Gestreckt 11,20 m lang.
- **Räder:** 37 Grad Einschlag um eine Hochachse 5 cm innerhalb der Radmitte, Federweg frei 10,2 cm vorn und 11,6 cm hinten. Die hinteren Kotflügel sind dafür oben offen, der Aufliegerboden ist über der Zugmaschine nur 14 mm dick.
- **Seitenwände:** `moving` nennt Scharnier (95 Grad nach außen hoch, frei bis 165 Grad bei Knick bis 45 Grad) und Hub. Beim Hub fährt die Wand durch den Dachholm, sauber sind Klappen oder Ausblenden. Umfärben: alle drei Namen in `recolor`.
- **Paletten:** Unterseite 1,1405 m, genau wie im alten Modell. Die im Auftrag genannten 1,0675 m stehen im Spiel als `V.BIG_PALLET` für den Stapler; weil die Höhe gleich blieb, ändert sich dort nichts. Plätze: alt minus 1,35 m in y.
- **Offen:** nur in Blender geprüft. Hecktüren sind fest.

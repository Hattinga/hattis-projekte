# Pickup, zweite Fassung (Offroad-Truck nach Vorlage, ohne Schrift und Logos)

> **Stand 28.12.2026:** Im Spiel seit [F7](../../../../docs/evidence/F7.md), dort angesehen. Auf einem echten Handy nicht geprüft.

22 Meshes, 16144 Dreiecke.
Länge 5,70, Breite mit Spiegeln 2,34, Höhe 2,22 m. Rad 0,50 × 0,36, Radstand 3,60, Spur 1,93, Bodenfreiheit 0,38 m.

`bash run.sh build.py`, `verify.py`, `clip.py` (Clipping nach ../CLIPPING.md), `render.py <rot vorn front seite hinten heck spieler kabine icon>`. `rot` ist der Blickwinkel der Vorlage.

**Einbau**
- Umfärben: `Pickup_3855FA` und `PickupGate_3855FA`. Glas `Pickup_83B4CB`. Farbnamen der übrigen Meshes sind neu.
- Klappe: beide `PickupGate_*` um `moving.PickupGate.pivot`, Achse (-1,0,0), 0 bis 90 Grad. Offen liegt sie unter dem Ladeboden.
- Ladeboden 1,10 m hoch, zwischen den Radkästen 1,43 m breit. Geprüft mit Quadern 0,42 × 0,42 × 0,45 m je Platz.
- Sitze bei x = ±0,405. Die Mittelkonsole ist so niedrig wie eine Armlehne. Zu zweit überschneiden sich deshalb die inneren Arme, die hohe Konsole davor sah wie ein schwarzer Kasten aus.

**Geprüft in `verify.py`**: Radfreiheit bis 38 Grad und 11 cm, Klappe, Ladung und sechs Stellen auf Lücken (`gap 1` bis `gap 6`: Haubeneinlass, B-Säule, Fußraum, Heckecke, Höhe der Konsole, Säulen durch die Scheiben). Rückseiten zählen dabei als unsichtbar, wie im Spiel.

**Offen**: Nur in Blender geprüft. Türen, Haube und Federbeine sind fest.

**Quellen**: frei zugängliche Fotos großer Offroad-Pickups, nur angesehen, nichts übernommen.

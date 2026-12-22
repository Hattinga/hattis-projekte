# OP-01 line-c: Stuhl als zweites Produkt

`bash run.sh` baut, exportiert, importiert zurück und prüft (`check.json`). `bash run.sh view.py -- <Ansicht>` rendert, `bash run.sh icons/render.py` rendert die Icons. Helfer aus `../stations/lib.py` (unverändert). GLB: `~/RobloxUploads/OP_Goods3.glb`, Rahmen `local`.

| Ware | Meshes | Dreiecke | Breite × Tiefe × Höhe in m |
|---|---:|---:|---|
| ChairKit | 5 | 1.100 | 0,570 × 0,361 × 0,147 |
| ChairSanded | 4 | 1.284 | 0,570 × 0,410 × 0,107 |
| Chair | 3 | 1.424 | 0,366 × 0,366 × 0,592 |
| ChairPaint | 1 | 1.424 | 0,366 × 0,366 × 0,592 |
| ChairCarton | 5 | 424 | 0,423 × 0,424 × 0,607 |

Geprüft: Reimport, Flackern, Lage und Auflage auf Station und Ablage aller fünf Stationen, Nachbarn auf der Ablage, Werkzeugwege, Drehteller in 48 Stellungen gegen Kabine und Pistole. 0 Fehler. Nur in Blender, nicht in Studio.

Einbau
- `cells.<Ware>.origin` (Unterkante Mitte) auf den Stationspunkt setzen. Vorderseite des Stuhls ist -Y. `cells.<Ware>.size` enthält die Maße.
- Blaugrün (00AEB2) kennzeichnet den Stuhl: Lack, Bänder, Tablett, Kartonstreifen.
- Den Stuhlkarton nicht auf die Arbeitsauflage des Montageplatzes stellen, dort stehen die Spannteller im Weg.
- An der Säge ist nur der mittlere Ablageplatz geprüft, außen liegt festes Holz (`Cut0Slot0`, `Cut0Slot2`).
- `clear` in den Stationsmanifesten nennt 0,44 und 0,50 m Höhe. Der Stuhl ist höher und passt trotzdem.
- Höher darf der Stuhl nicht werden: Am Packplatz hängt die Folie bei 1,545 m, der Karton endet bei 1,536 m.

Offen: Wirkung in Studio. Icons liegen einzeln in `icons/`, noch nicht im Atlas `OP_Icons`.

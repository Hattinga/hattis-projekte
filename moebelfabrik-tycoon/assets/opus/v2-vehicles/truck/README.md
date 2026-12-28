# Truck, zweite Fassung: Haubenlaster mit Pritsche

> **Stand 28.12.2026:** Im Spiel seit [F7](../../../../docs/evidence/F7.md), dort angesehen. Auf einem echten Handy nicht geprüft.

`bash run.sh build.py`, `verify.py`, `render.py <vorn hinten seite spieler beladen vergleich heck icon>`.

27 Meshes, 15.040 Dreiecke (alt 22 / 10.812). 7,48 m lang, Pritsche 2,30 m und mit Spiegeln 2,59 m breit, 2,89 m hoch. Reifenradius 0,48 m, Achsen y = -2,30 / 2,30 / 3,35, halbe Spur 0,88 m. `width` ist die vordere Reifenbreite, hinten gilt `dual`.

- Umfärben: nur `Truck_3855FA` (Kabine, Haube, Stirnwand, Pritschenrand). Lenkrad `TruckBar_1D2126`.
- Zwillingsreifen: ein Mesh-Paar je Seite und Achse. `TruckLBack2_` / `TruckRBack2_` braucht das Rig zusätzlich.
- 24 Plätze in alter Reihenfolge, gegenüber alt um y +0,51 und z +0,21 verschoben. Obere Lage fest 0,61 m höher, flachere Ware schwebt dort wie bisher.
- `TruckPallet_*` bei jeder Ladung einblenden, sonst fehlt die Auflage in der Mitte. `pallets.center` ist die Unterkante.
- Podest: `TruckPodium_343A41` und `TruckPodium_B1BFC5`. Der Lieferlaster lässt beide weg, die Pritsche darunter ist flach und geschlossen.
- Geprüft: Lenken 37 Grad um die Spielachse (5 cm innerhalb der Radmitte) mit 9 cm Einfedern. Freier Federweg vorn 12,4 cm (voll eingeschlagen 11,2), beide Hinterachsen 12,4 cm. Drei Paletten ohne Podest, Kartons, Rückseiten.

**Offen:** nur in Blender geprüft. Die Arme bleiben 2,9 cm hinter der Außenseite der Seitenscheibe, innen überlappen sich Fahrer und Mitfahrer als Blockfiguren um 9 cm. Trittstufen und Türen sind fest. Podest ohne Kollisionsquader, es fehlt nur beim Lieferlaster.

**Quellen**
- [Stilisierter Haubenlaster](https://www.cgtrader.com/3d-models/vehicle/truck/cartoon-stylized-american-heavy-semi-truck-80s): hoher Kühler, schmale Haube zwischen eigenen Kotflügeln, Rohre hinter der Kabine.
- [Checkliste Pritschen](https://www.worktruckonline.com/articles/20-point-checklist-specing-flatbed-trucks): Stirnwand als Schutz der Kabine, Staukästen unter der Pritsche.

# R2-01 hall2: zweite Halle, Regale, Hubwagen, Büro II

> **Stand 28.12.2026:** Eingebaut, Beleg [R2-01](../../../docs/evidence/R201.md) (Version 253). „Offen“ unten ist der Stand vor dem Einbau und danach nicht einzeln nachgeprüft.

`bash run.sh` baut, exportiert und importiert zurück. `run.sh check.py` prüft, `run.sh view.py -- <Ansicht>` (`einzeln` = jede Hallengruppe für sich) und `run.sh icons.py -- <Name>` rendern. GLB: `~/RobloxUploads/OP_Hall2.glb`. Maße nach `docs/design/R201.md`. Neu, ersetzt nichts.

- Zahlen: `manifest.json` (77 Meshes, rund 19.000 Dreiecke, Halle unter 12.000). Prüfungen: `check.json`.
- Quellen: `hall.py` (Halle), `gear.py` (Regale, Hubwagen, Büro), `common.py` (Hilfen aus `../stations` und `../plot`).

Einbau
- `frames` und `objects.<Name>.frame`: alles `plot`, nur `H2Jack0` und `H2Jack1` sind `local` (Boden Mitte, Gabel nach -y).
- Glas gehört zur jeweiligen Wand (`…_749DAC`). Neon: `…_FCF6DA`, `TOffice1_10B673`, `…_FFBF50`. Firmenfarbe: `…_3855FA`.
- `H2Gate` enthält das geöffnete Torblatt fest unter dem Dach, Poller und Eckschutz. Keine eigene Lamelle, keine Animation.
- `anchors.H2Shelf.slots`: Auflagepunkte in der Reihenfolge der Plätze 1 bis 16 aus `wm02-quad.luau`. Rahmen für `rack`: (4,75 / 24,1), zweites Modul +1,8 m.
- `anchors.H2Rack.pallets`: Mitte Palettenunterseite, z 0,60, lange Seite entlang x, Einfahrt nach -x.
- `anchors.H2Jack*`: `grips` (zwei Hände), `driver` (Fußpunkt), `load` (Oberkante Gabel).
- `anchors.TOffice1.board`: Mitte und Größe der Tafel, falls echte Werte darüber angezeigt werden.
- Die Halle setzt `Yard` voraus: Ohne Hofbelag ragen Steine aus `Site_*` durch den Boden.

Offen
- Der Hallenboden liegt nur 3 mm über dem Hofbelag (0,025 zu 0,022). Beim Einbau auf Flackern aus der Ferne prüfen, sonst Belag unter der Halle aussparen.
- Nicht in Studio getestet. Bilder der Tafel sind fest eingebaut.

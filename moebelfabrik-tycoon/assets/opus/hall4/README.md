# R4-01 hall4: Halle 4 mit Bett- und Kommodenlinie

> **Stand 28.12.2026:** Eingebaut, Beleg [R4-01](../../../docs/evidence/R401.md) (Version 273). „Offen“ unten ist der Stand vor dem Einbau und danach nicht einzeln nachgeprüft.

`bash run.sh` baut, exportiert und importiert zurück. `bash pruefen.sh` startet drei Prüfungen gleichzeitig und schreibt `check.json`. `run.sh view.py -- <Ansicht>` und `run.sh icons.py` rendern. GLB: `~/RobloxUploads/OP_Hall4.glb`, Rahmen `plot`. Maße nach `docs/design/R401.md`.

- 14 Meshes, 4.274 Dreiecke: `H4Front` 2.432, `H4Right` 1.842. Code und Hilfen kommen aus `../hall3` und `../hall2`.

Einbau
- `H4Front` und `H4Right` liegen an ihrer Endlage. Die sieben Gruppen in `hall2Reuse` um `shift` (0 / -27) verschieben, unverändert. `H2Front` und `H2Right` dort weglassen.
- Maschinen aus `OP_Auto` nach `lineShift`. `TLink0` und `TOffice0` nicht mitnehmen.
- `anchors.route`: Ecken für Stapler 2, `stops.<Ziel>.way` hat das Format von `wm02-lift.luau`. In der Ecke auf der Stelle drehen, am Ziel erst drehen, dann heben. Die rote Linie in den Bildern zeigt den Weg, sie gehört nicht zum Modell.
- `route.hold` (39,9 / -12,3): hier oder am Ziel warten, solange ein Lkw vorbeifährt.
- Voraussetzung sind die Beete aus `OP_Plants`, nicht die alten aus `OP_Plot`.

Abweichungen von R401
- Gasse y = -12,3 statt -11, Ecke x = 14,2 statt 14,05. Bei -11 trifft die Palette beim Drehen den rechten Torpoller von Halle 4.
- Ladestraße x = 42,1 statt 42. Bei 42 bleiben beim Drehen am Einlauf nur 5 cm Luft, bei 41,9 stößt die Palette an.
- Lkw-Spur x = 42,72 bis 45,4 statt ab 43,8. Ab 43,8 bleiben bis zum Bordstein nur 1,6 m, der Lkw ist 2,52 m breit.
- Magazine bei y 10,6 und 1,8 statt 10,5 und 1,7, so steht der Stapel im Modell.

Offen
- Geradeaus passen Stapler und Lkw mit je rund 0,1 m Luft aneinander vorbei. Beim Drehen reicht die Last in der Ecke bis x 44,8, am Ziel das Heck bis 43,14. Ohne Wartepunkt fahren beide ineinander.
- Der Weg zu Halle 3 dreht im Spiel bei (14,2 / -12), mit Halle 4 knapp am Poller. Besser auch -12,3.
- Hoflinien enden keine in Halle 4. Im Lager liegen sechs Striche des alten Fahrwegs (`Lines_F4F1E4`) unter dem Boden, verdeckt. Nicht in Studio getestet.

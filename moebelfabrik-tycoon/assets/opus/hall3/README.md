# R3-01 hall3: Halle 3, Palettierer, Zentrallager, Docks

> **Stand 28.12.2026:** Eingebaut, Beleg [R3-01](../../../docs/evidence/R301.md) (Version 262). „Offen“ unten ist der Stand vor dem Einbau und danach nicht einzeln nachgeprüft.

`bash run.sh` baut, exportiert und importiert zurück. `bash pruefen.sh` startet alle fünf Prüfungen gleichzeitig und schreibt `check.json`. `run.sh view.py -- <Ansicht>` (`einzeln` = jede Gruppe für sich) und `run.sh icons.py -- <Name>` rendern. GLB: `~/RobloxUploads/OP_Hall3.glb`, Rahmen `plot`. Maße nach `docs/design/R301.md`.

- Zahlen: `manifest.json` (88 Meshes, 16.396 Dreiecke, größte Gruppe `H3Front` 2.458, `ZWalls` und `ZRoof` zusammen 3.294).
- Quellen: `hall.py` (`H3*`, nutzt den Code aus `../hall2`), `store.py` (`Z*`), `pal.py` (`R3*`).

Einbau
- `H3Front` und `H3Right` liegen schon an ihrer Endlage. Die Gruppen in `hall2Reuse` um -43 in x verschieben. `H2Front` und `H2Right` dort weglassen.
- `H3Right` hat vier Rahmen um die Luken, die Wand bleibt wie in Halle 2 geschlossen. Blenden und Streifen bringen `TSaw0` und `TPack0` mit.
- `move`: `R3PalBeam` nur in x, `R3PalGrip` gemeinsam damit in x, dazu y und z. Seitlich (y) nur über der Palette bewegen, sonst stößt er an das Hubgerüst.
- `anchors.R3Pal.display`: Mitte, Größe und Richtung der leeren Anzeige.
- `anchors.ZRack.pallets`: 12 Plätze, erst hintere, dann vordere Reihe, jeweils unten, dann oben. Lange Seite entlang y, `insert` ist die Fahrtrichtung der Gabel.
- `anchors.ZDock*`: Lkw-Platz, Tor, Ampeln. Die Lampen `ZDock1LampR`, `ZDock1LampG` usw. sind eigene Meshes (Neon). Beide sind an, das Spiel schaltet eine ab.

Abweichungen von R301
- Palettierer bei y = 33,5 statt 33,0. Der Holzeinlauf der Sofalinie steht außen bei y 31,55 bis 32,45. Bei 33,0 hätte der Stapler dort keine Luft. Das Hochband quert den Einlauf und endet am Hubgerüst bei y = 32,86. Das letzte Stück ist ein Rollengang.
- Hinteres Lagertor Mitte x = 14,05 statt 13,5, sonst schneidet die 5 m breite Öffnung die Hausecke.
- Stapler 2 im Lager bei x = 14,2 wenden und durch das Tor fahren. Bei 13,5 trifft die Palette beim Drehen die linke Wand.
- Lagerboden z = 0,040 statt 0,025. Die weißen Striche aus `Lines_F4F1E4` (z 0,034) laufen durch das Lager und lägen sonst obenauf.
- Der Einlauf beider Linien reicht bis x = -3,40, also 0,5 m in die Ladestraße aus R301. Frei ist sie ab x = -3,35. Das Modell ist Bestand.

Offen
- Vor dem Lager enden die Striche des alten Fahrwegs an der Wand. Besser den Teil ab x = 9 aus `OP_Plot` nehmen, sobald das Lager steht.
- Karton auf Hochband und Rollengang höchstens 0,50 m breit und 0,60 m hoch. Palettenware unten im Regal höchstens 1,48 m ab Palettenunterkante.
- Plattformen der beiden Hubgerüste sind fest, wie bei `TLink0`.
- Nicht in Studio getestet.

# R5-01 villa5: Villa, Denkmal und Rangtafel

> **Stand 28.12.2026:** Eingebaut, Beleg [R5-01](../../../docs/evidence/R501.md) (Version 281). „Offen“ unten ist der Stand vor dem Einbau und danach nicht einzeln nachgeprüft.

`bash run.sh` baut, exportiert und importiert zurück. `bash pruefen.sh` prüft (zwei Prozesse) und schreibt `check.json`. `run.sh view.py -- <Ansicht>` und `run.sh icons.py -- <Name>` rendern. GLB: `~/RobloxUploads/OP_Villa5.glb`, Rahmen `local`. Quellen: `villa.py` (VBase, VHouse), `extras.py` (übrige Gruppen, Anker).

- 83 Meshes, 13.945 Dreiecke, 28 Farben, 88 Kollisionsquader. Budget 14.000 ist fast ausgeschöpft.
- VBase 1.665, VHouse 5.066, VGarden 2.842, VPool 1.042, VCar 1.798, Statue 726, Board 806.
- `cull()` in `common.py` entfernt verdeckte Flächen, auch Unterseiten. Gruppen deshalb nicht anheben oder kippen.

Einbau
- Mitte des Grundstücks = (0, 0), Vorderseite -Y, Terrasse z = 0. `Statue` liegt im Modell bei x = 40, `Board` bei x = 50, Ursprung in `anchors.*.origin` und `cells.*.origin`.
- Kaufreihenfolge in `buildOrder`. VGarden, VPool und VCar brauchen nur VBase.
- `anchors.*.buy`: Standplatz des Kaufschilds. Bei VBase ist z = null, Höhe vom Gelände nehmen (vor der Treppe, y = -20).
- `anchors.Board.panels`: Mitte, Größe 1,7 x 2,1 m, Richtung. Reihenfolge in `order`: Vermögen, Umsatz, Produktion.
- Board steht mit dem Fuß bis z = -0,15 im Boden, Statue auf z = 0. Beide auf ebene Flächen stellen.
- Treppe: 14 Stufen zu 0,20 m, als Quader in `collision`. Der Wagen und seine Kabine haben `yaw` -14.
- Firmenfarbe: alle `_3855FA`. Glas `_749DAC` (0,72), Wasser `_4CC3E0` (0,2), Neon `_FCF6DA` und `_10B673`.

Offen
- Das Obergeschoss ist nur Kulisse, es gibt keine Treppe hinauf.
- Der Eingang ist ein offener Durchgang von 2,0 x 2,5 m ohne Türblatt.
- Zum Stellplatz führt keine Zufahrt, der Wagen ist Ausstellungsstück auf einem Drehteller.
- Umgebung und Gelände der sechs Höfe sind nicht geprüft, nur Gefälle auf einer gedachten Ebene. Nicht in Studio getestet.

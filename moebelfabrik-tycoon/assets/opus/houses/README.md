# OP_Houses und OP_Landmarks

Ersetzt alle 87 Wohn- und Ladengebäude der Nachbarschaft, dazu Kirche und fünf Fabriken. Weltkoordinaten wie WM01, Lage und Drehung aus `network.json`.

- 8 Haustypen: giebel, traufe, walm, modern, lform (Garage), stadt, doppel, reihe. 3 Ladentypen: cafe, bakery, garage. Zuordnung je Bauplatz in `types.json`.
- 17 gemeinsame Farben, 18 Zellen zu 128 m, zugeteilt nach Hausmitte.

| | Meshes alt | Meshes neu | Dreiecke alt | Dreiecke neu |
|---|---:|---:|---:|---:|
| Häuser und Läden | 895 | 284 | 86.976 | 124.403 |
| Kirche und Fabriken | 55 | 79 | 11.440 | 28.735 |

## Einbau

- `manifest.json` gilt für OP_HousesW.glb und OP_HousesE.glb (Feld `file`, `sha256` je Datei), `landmarks_manifest.json` für OP_Landmarks.glb.
- Zuerst die Meshes aus `replaces` entfernen. Bodenplatten und Einfahrten liegen in den Ground-Meshes und bleiben. Rasen und Wege liegen 5 bis 12 cm darüber.
- `collision`: Quader mit `site` (Index in `sites`), `yaw` in Grad um +Z gegen den Uhrzeigersinn. Hecken, Zäune, Tische und das Werkstattauto haben keine Kollision.
- Nur Außenflächen: `DoubleSided` aus lassen. Glas ist deckend.

## Bauen und prüfen

`bash run.sh -P build.py`, dann `landmarks.py`, `verify.py`, `sheet.py`, `views.py -- Fahrt1 Fahrt2 Ort Kirche Fabrik`. Ergebnis in `check.json`.

Offen: kein Test in Studio. Wasserturm unverändert. `views/_*.png` sind veraltete Zwischenbilder und können weg.

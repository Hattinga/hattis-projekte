# OP_Houses und OP_Landmarks

> **Stand 28.12.2026:** Eingebaut, Beleg [OP-01](../../../docs/evidence/OP01.md) (Version 208). Die Reparaturen unten sind im Place und dort in Stichproben angesehen, siehe [F13](../../../docs/evidence/F13.md) und [F14](../../../docs/evidence/F14.md).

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

`bash run.sh -P build.py`, dann `landmarks.py`, `verify.py`, `sheet.py`, `views.py -- Fahrt1 Fahrt2 Ort Kirche Fabrik`. Ergebnis in `check.json`. `TAIL=9000 bash run.sh -P audit.py -- <Ordner>` meldet Fenster, Schilder und Gauben, die Dach oder Wand schneiden.

27.12.: Behoben: Kirche, Fensterbänder der Fabriken, Oberkante der Gaubenfenster (traufe), Werkstattschild. Ebenfalls behoben (F10_Town.glb, F10_Dealer.glb, `clipping_fix2.json`): Gaubenfenster, Balkone, Terrassentüren der Doppelhäuser, Händlerfenster. Kleine Änderungen: beide Stände bauen, `patch.py` exportiert die Unterschiede, `node install.mjs clipping_fix2.json <Town-ID> <Dealer-ID> [go]` tauscht sie. Geänderte Meshes mit Lage in Studio: `clipping_fix.json` (F9_Church.glb, F9_Town.glb). Fabriken kommen aus `f1-fixes`, die Zellen E_06_03 und E_07_03 ohne die Häuser 30 und 82.

Offen: kein Test in Studio. Wasserturm unverändert.

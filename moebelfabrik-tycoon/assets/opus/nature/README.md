# OP-01 · Natur

> **Stand 28.12.2026:** Eingebaut, Beleg [OP-01](../../../docs/evidence/OP01.md) (Version 208). Rund um die Höfe hat [f8-ground](../f8-ground/README.md) Pflanzen versetzt. „Offen“ unten ist der Stand vor dem Einbau und danach nicht einzeln nachgeprüft.

Ersetzt alle `Flora_*` und `Understory_*` aus WM-01. Vier GLBs in `~/RobloxUploads`: `OP_NatureNW`, `NE`, `SW`, `SE`, alle in Weltmetern.

| | alt | neu |
|---|---:|---:|
| Meshes | 1.032 | 300 |
| Dreiecke | 343.384 | 328.234 |

Zellen 128 m, höchstens sechs Farben je Zelle, neun insgesamt. Alle 1.816 Bäume stehen auf den Positionen aus `network.json`, die in WM-02 verschobene Tanne auf ihrer neuen. Bäume unter 60 m Abstand zu Straße, Hof oder Hausplatte haben 140 bis 166 Dreiecke, ferne 36 bis 48.

## Einbau

- Alte Meshes laut `replaces` entfernen. Darin stecken nur Bäume, Steine und Kleinteile. Laternen, Hecken und die Pflanzkübel der Händlerhöfe gehören zu anderen Gruppen und bleiben.
- Stammkörper aus WM-02 unverändert lassen, kein Baum entfällt. Die Bäume neigen sich bis 3,5 Grad, die Stammkörper stehen senkrecht.
- Neu in `collision`: der Steg und elf liegende Stämme. Stümpfe und Steine haben keine Kollision.
- Die Normalen sind bewusst gesetzt (weiche Facetten) und sollen beim Import nicht neu berechnet werden.

## Dateien

`build.py` baut, `flora.py` enthält die Formen, `check.py` prüft, `render.py` und `sheet.py` erzeugen `views/`. `layout.json` ist die Platzierungsliste für die Prüfung.

Offen: Wirkung, Normalen und Leistung in Studio. Große Laubbäume wirken aus direkter Nähe grob. Zwischen den Pflanzengruppen bleiben offene Wiesenflächen.

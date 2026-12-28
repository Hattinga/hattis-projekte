# OP-01 stations: Werkbank, Waren, Industriesäge

> **Stand 28.12.2026:** Eingebaut, Beleg [OP-01](../../../docs/evidence/OP01.md) (Version 208). Werkbank und Waren sind im Spiel, die Industriesäge (`OP_Saw`) hat dort keinen Platz. „Offen“ unten ist der Stand vor dem Einbau und danach nicht einzeln nachgeprüft.

`bash run.sh` baut und prüft alles (`build.py`), `bash run.sh view.py -- <Ansicht>` rendert. Quellen: `op_bench.py`, `op_goods.py`, `op_saw.py`, Helfer `lib.py`. GLBs in `~/RobloxUploads/`.

| Asset | Meshes | Dreiecke | vorher | Rahmen |
|---|---:|---:|---:|---|
| OP_Bench | 26 | 7.076 | 6.660 (Bestand), 11.712 (Vergleich) | plot |
| OP_Goods | 36 | 7.056, je Ware höchstens 1.248 | 1.200 je Paket (nur Large, Small) | local |
| OP_Saw | 27 | 10.826 | 27.372 (Bestand), 20.118 (Vergleich) | local |

Geprüft: Reimport gegen Manifest, keine deckungsgleichen Flächen, keine Schnitte zwischen Ware, Bank, Ablage und Handsäge (ganzer Hub), Sägeblatt und Tür frei beweglich. Nur in Blender geprüft, nicht in Studio.

Einbau
- `wm02-game.server.luau` sucht `_Cut0_` und `_Cut0Tool_`. Die neuen Namen haben kein `West_` davor, also beim Import ergänzen.
- Das Spiel zeigt nur `Cut0_` und `Cut0Tool_`. `Cut0Supply_` und `Cut0Slot0_` bis `Cut0Slot2_` erscheinen erst, wenn der Filter erweitert wird.
- In `Werkstueck.blend` liegen Handsäge, Vorrat und Fächer am Boden unter der Bank. Hier stehen sie richtig. Die anderen fünf Höfe brauchen dieselbe Bank über den Hof-Pivot.
- Ware liegt auf Gummileisten, Oberkante 0,929 m (Bank) und 0,769 m (Ablage), passend zu y 1,01 und 0,85. `Cut0Slot1_` ist der freie Rahmen dafür.
- Handsäge: Hub und Richtung im Manifest (`motion`). WM-02 bewegt sie bisher nicht.
- `Large_` und `Small_` behalten Namen, Baumaß und Mittelpunkt, HEX steht im Manifest. Die Bänder heißen weiter `_Steel`, neu ist `_OakLight`. Rasterplätze unter `cells`.
- Säge: Die Tür fährt 0,60 m nach oben. Der Kopf darf nur angehoben (0,09 m) seitlich fahren.

Offen: Wirkung in Studio, Glas dort mit Transparenz 0,72. Die Säge ersetzt noch kein Objekt im Spiel, der Aufstellort fehlt.

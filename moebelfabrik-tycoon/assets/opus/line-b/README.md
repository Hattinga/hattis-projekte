# OP-01 line-b: Lackierplatz, Packplatz, Waren 2

> **Stand 28.12.2026:** Eingebaut, Beleg [R0-02](../../../docs/evidence/R002.md) (Version 225). „Offen“ unten ist der Stand vor dem Einbau und danach nicht einzeln nachgeprüft.

`bash run.sh` baut, exportiert, importiert zurück und prüft. `bash run.sh view.py -- <Ansicht>` rendert. Helfer kommen aus `../stations/lib.py` (unverändert). GLBs in `~/RobloxUploads/`.

| Asset | Meshes | Dreiecke | Rahmen |
|---|---:|---:|---|
| OP_Paint | 20 | 7.796 | plot, Mitte x -23,85, y -6 |
| OP_Pack | 20 | 7.312 | plot, Mitte x -19,80, y -6 |
| OP_Goods2 | 18 | 6.012, je Ware höchstens 1.408 | local |

Geprüft: Reimport gegen Manifest, 0 deckungsgleiche Flächen, 0 Schnitte. Getestet mit Hocker, lackiertem Hocker, Karton, Bausatz und geschliffenen Teilen auf Station und allen drei Ablageplätzen, Werkzeugweg samt Hub, Drehteller in acht Stellungen. Nur in Blender, nicht in Studio.

Einbau
- Manifeste: `manifest-paint.json`, `manifest-pack.json`, `manifest-goods2.json`. Ablagepunkte unter `goods` meinen Unterkante Mitte der Ware, passend zu `cells.origin`.
- Werkzeug liegt im Modell in der Halterung. Erst `lift`, dann `workOffset` (enthält `lift`), dann um `amplitude` in beide Richtungen von `direction`. Für Roblox-Achsen gibt es `workOffsetRoblox` und `directionRoblox`.
- Pistole: Hub quer. Der Schlauch gehört zum Werkzeug, sein Ende bleibt im Tischschlitz verdeckt. Abroller: Hub senkrecht vor dem Karton.
- Der Drehteller gehört zu `Paint0`. Er ist rund, es genügt, die Ware zu drehen.
- `collision` enthält drei Quader. Beim Lackierstand ist die Kabine dort ein voller Block mit den Außenflächen von Blechen und Rückwand. `collisionExact` hat Bleche und Rückwand einzeln (fünf Quader) und einen freien Innenraum. Nur eine Liste verwenden.
- Der Hallenboden aus OP_Plot liegt auf 0,025 m, die Stationen stehen wie OP_Bench auf 0. Mit OP_Plot alle Stationen gemeinsam um 0,025 m anheben, samt Punkten.

Offen: Wirkung und Figurenposen in Studio. Der Hocker ist einfarbig rot, andere Lackfarben per Part-Farbe.

# OP-01 line-a: Schleifplatz und Montageplatz

> **Stand 28.12.2026:** Eingebaut, Beleg [R0-02](../../../docs/evidence/R002.md) (Version 225). „Offen“ unten ist der Stand vor dem Einbau und danach nicht einzeln nachgeprüft.

`bash run.sh` baut, exportiert und prüft alles, `bash run.sh view.py -- <Ansicht>` rendert. Quellen: `op_sand.py`, `op_asm.py`, gemeinsame Teile `common.py` (nutzt `../stations/lib.py` unverändert). GLBs in `~/RobloxUploads/`, Rahmen `plot`.

| Asset | Meshes | Dreiecke | Station (x, y) |
|---|---:|---:|---|
| OP_Sand | 16 | 7.690 | -31,95 / -6 |
| OP_Asm | 20 | 7.368 | -27,90 / -6 |

Beide Stationen sind neu, sie ersetzen kein vorhandenes Mesh (`replaces` ist leer).

Geprüft (`check.json`, 80 Prüfungen, 0 Fehler): Reimport gegen Manifest, kein Flackern, Baufeld, Boards, Kit, Stool, Large und Small auf den freigegebenen Plätzen, Werkzeughub in 9 Stellungen gegen Station und Ware. Nur in Blender geprüft, nicht in Studio.

Einbau
- `manifest-sand.json` und `manifest-asm.json`: `goods` = Unterkante Mitte der Ware, `motion` = Ruhelage, Richtung, Hub (`range` in Metern ab Modelllage), Hände und Standplatz.
- Schleifer: ±0,07 m entlang Y um die Modelllage. Der Werkzeugschlauch gleitet in der festen blauen Hülse, größerer Hub oder Seitwärtsbewegung zieht ihn heraus oder durch die Hülse.
- Schrauber: 0 bis +0,036 m entlang Y, steht in Ruhe auf dem Akku. Der Bit endet kurz vor der Schraube.
- Hocker auf der Montage: Spannteller liegen seitlich mit etwa 3 mm Luft an der Sitzfläche. Höhere Ware als 0,44 m passt dort nicht.
- `Sand0Supply` = Bretter im Regal, `Asm0Supply` = Regalteile und Füllung der Kästen. Ausgeblendet bleiben leere Kästen stehen.
- Seitliche Ablageplätze nehmen nur Kit, Stool und Small auf. Die Ablage ist 6 cm kürzer als an der Säge (1,80 m), damit sie im Baufeld bleibt.

Offen: Wirkung und Handhaltung in Studio. Der Bit dreht sich nicht einzeln, er gehört zu `Asm0Tool`.

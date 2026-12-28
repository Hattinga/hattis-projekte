# OP trade · Baumarkt und Möbelhandel

> **Stand 28.12.2026:** Eingebaut, Beleg [OP-01](../../../docs/evidence/OP01.md) (Version 208). Spätere Änderungen: [F1](../f1-fixes/README.md), [F4](../../../docs/evidence/F4.md), [F14](../../../docs/evidence/F14.md). „Offen“ unten ist der Stand vor dem Einbau und danach nicht einzeln nachgeprüft. `build.py` stürzt in Blender 5.2.3 beim Schreiben der Bibliothek ab, siehe [Übergabe](../../../docs/workflow/UEBERGABE.md).

`OP_Market.glb` und `OP_Dealer.glb` (in `~/RobloxUploads`), je `manifest-*.json` und `OP_*.blend`. Koordinaten lokal um die Grundstücksmitte, in Studio jeweils am Pivot von `Market` bzw. `Dealer` einsetzen. Der Händler ist im Grundriss der gespiegelte Markt.

| | alt | neu |
|---|---|---|
| Markt | 62 Meshes, 15.552 Dreiecke (wm01 + wm02/shop) | 67 Meshes, 44.879 Dreiecke, 111 Quader |
| Händler | 24 Meshes, 4.832 Dreiecke | 62 Meshes, 37.800 Dreiecke, 160 Quader |

Gruppen: `Yard` (Beläge, Pflanzen, Hofausstattung), `House` (Außenbau), `Inside` (Einrichtung), `Glass`.

## Einbau
- `replaces` nennt alle alten Meshes. `Shop*` aus wm02/finish liegt in Studio ohne Präfix unter `Market.TimberStore`.
- Alte Kollision ebenfalls entfernen: alle `StoreHull` sowie in `WMSolids` die Teile `Market`, `Dealer`, `Shop` und `Bollard`. Bleibt `Shop` beim Händler stehen, ist der neue Ausstellungsraum versperrt.
- `lights` im Manifest: vier Punktlichter je Innenraum (Position lokal in Metern), ersetzt die bisherigen vier im Markt.
- Glas mit Transparenz 0,75 und ohne Schattenwurf. Neon hat nur die gedämpfte Farbe C1B89E.
- Kasse (25, 10), Türöffnung 6 m, Regalreihen und Buchtmitten sind unverändert. Der Händler hat dieselbe Türöffnung bei x = −25.

## Bauen
`blender -b --factory-startup -t 2 --python-exit-code 1 -P build.py`, danach `check.py` und `view.py -- 960 20 [Ansicht]`. `check.py` prüft Rückimport, Maße, gleiche Ebenen, freie Fahrfläche (16 m vor den Buchten) und Gänge mit 1,8 m.

## Offen
- Nicht in Studio getestet: Lichtwirkung, Flackern der 1,2 cm hohen Beläge aus großer Entfernung, Fahrgefühl an den 20 cm hohen Pflanzinseln.
- Der Markt liegt knapp unter dem Dreiecksbudget. Waren und Büsche sind deshalb schlicht. Rückseiten und Hallen sind Kulisse.

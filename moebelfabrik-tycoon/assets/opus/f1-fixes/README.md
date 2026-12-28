# F1 fixes · B1 bis B5

> **Stand 28.12.2026:** Eingebaut mit [F1](../../../docs/evidence/F1.md) (Version 366). Nicht noch einmal einbauen: `F1_FixesDealer.glb` hat die alten Händlerfenster und würde [F14](../../../docs/evidence/F14.md) rückgängig machen, siehe [Übergabe](../../../docs/workflow/UEBERGABE.md).

`build.py` bearbeitet Kopien der ausgelieferten Meshes, die alten Generatoren bleiben unverändert. Danach `check.py -- <Ordner>` und `view.py -- <Ansicht> before|after`. Beide Skripte brauchen denselben Ordner für `orig.json`. Wer einen alten Generator neu laufen lässt, muss `build.py` danach wiederholen.

| Punkt | Änderung |
|---|---|
| B1 | Übergänge vor Möbelhandel und Baumarkt gedreht: 7 Streifen, 3,4 x 0,5 m, längs zur Fahrt. Die 14 Übergänge auf Straßen waren richtig |
| B2 | 6 Wagen je Unterstand und 3 im Baumarkt neu, Räder an Gabeln. Mittelschiene mit Füßen, Scheiben und Endschiene bis an die Pfosten |
| B3 | Zahnrad an allen fünf Fabriken vom Dachrand an die Wand, mittleres Fenster im Obergeschoss geschlossen |
| B4 | Eine weiche Spur je Rad mit hellerem Rand, läuft spitz aus. Ein Mesh für alle sechs Höfe |
| B5 | 20 lose Kübel entfernt, 9 davon neben Bänke gesetzt, 11 entfallen. Die 4 am Dorfplatz bleiben. Liste in `manifest.json` unter `planters` |

## Einbau
- `instances.tsv` nennt jede Instanz mit Pfad, neuer Position und Größe in Studs. Drehung und Eigenschaften der alten Instanz behalten, Größe und Position beide setzen.
- `~/RobloxUploads/F1_Fixes{Dealer,Market,World,Plot}.glb`, zusammen 72 Meshes für 82 Instanzen. `Plot` gehört auf alle sechs Höfe.
- Kollision: 9 der 20 gelisteten `Kuebel` auf die neuen Werte setzen (Position, Größe, Drehung), die übrigen 11 löschen. Alle heißen gleich, daher nach Position suchen, Toleranz 0,1 Stud. Sonst nichts.
- Vorlagen in `ServerStorage` (`OP_Street`, `OP_PlotBase` und weitere) enthalten noch die alten Meshes.

Offen: nicht hochgeladen, nicht im Spiel gesehen, Flackern aus der Ferne nicht geprüft.

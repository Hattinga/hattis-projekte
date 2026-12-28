# OP_Street · Straßenausstattung

> **Stand 28.12.2026:** Eingebaut, Beleg [OP-01](../../../docs/evidence/OP01.md) (Version 208). Danach geändert durch [f1-fixes](../f1-fixes/README.md) und [f5-signs](../f5-signs/README.md). „Offen“ unten ist der Stand vor dem Einbau und danach nicht einzeln nachgeprüft.

Gebaut mit `extract.py` (einmalig, liest Werkstueck.blend) und `build.py`. Prüfung `verify.py`, Bilder `views.py` und `sheet.py`. In `work/` sind `ground.npz` und `placed.json` Eingaben für die Skripte, `placed.json` auch für `f1-fixes` und `f5-signs`. Bilder dort sind Zwischenstände und nicht im Repo.

| | Bestand | neu |
|---|---|---|
| OP_Street | nur Laternen, 51 Meshes, 7.728 Dreiecke | 227 Meshes, 72.465 Dreiecke, größtes Mesh 2.948, 17 Zellen |
| Laterne | 92 Dreiecke | 126 Dreiecke, Ausleger-Unterkante mindestens 6,75 m |
| OP_Cars | – | Hatch 1.096, Wagon 1.186, Van 1.094 Dreiecke, zusammen 40 Meshes |

**Inhalt:** 84 Laternen, 28 Autos (10 Kleinwagen, 9 Kombis, 5 Lieferwagen, 4 Pick-ups, sechs Farben), 8 Parktaschen und Stellplätze vor den Werken, 3 Haltestellen, Dorfplatz mit Brunnen bei (−41, −1), 14 Zebrastreifen, 10 Halte- und 10 Wartelinien, 97 Verkehrsschilder, 20 Straßennamenmasten, 69 Kanaldeckel, 98 Gullys, 30 Flicken, dazu Bänke, Hydranten, Briefkästen, Stromkästen, Räder, Kübel, Poller und 2 Plakatsäulen.

**Prüfung** (zurückimportiertes GLB gegen echte Bodenflächen): Namen, Anzahl und Maße stimmen mit dem Manifest überein (Abweichung 0,05 mm). Kleinste Abstände: Möbel, Schilder und Autos zur Fahrbahnkante 1,06 m, zu Gebäuden 0,89 m, Kollision zu Rettungspunkten 4,39 m, zu Baumachsen 3,30 m, zur Mittellinie der Hofeinfahrten 5,17 m. Nichts steht auf Wohn-, Laden-, Kirchen- oder Hofplatten. Markierungen liegen 12 mm über dem Asphalt und mindestens 0,38 m neben den Mittelstrichen. 16 Treffer bei deckungsgleichen Flächen; die ausgegebenen liegen an Fahrradrahmen in gleicher Farbe und gleichem Mesh und flackern deshalb nicht sichtbar.

**Einbau**
- Die 51 Meshes in `replaces` (`Street_*_Light_*`) samt alter Laternenkollision entfernen, `Street_*_Stripe_*` behalten.
- Die 367 Kollisionsquader nutzen, die Meshes selbst ohne Kollision. Quader drehen nur um die Hochachse, geneigte Autos weichen leicht ab.
- OP_Cars: Die drei Vorlagen liegen übereinander im Ursprung, nach Namensanfang trennen. Räder um `center` von `Wheel*` und `Rim*` drehen, Front nach −Y.

**Offen**
- Laternenmasten stehen auf den vorgegebenen Positionen teils näher als 1 m an der Fahrbahn (kleinster Wert 0,48 m).
- Parktaschen haben keine abgesenkte Zufahrt. Bäume und Sträucher sind gegen network.json geprüft, nach neuer Bepflanzung erneut prüfen.
- Nicht in Studio getestet. Dort auf Flackern der 12-mm-Markierungen aus der Ferne achten.

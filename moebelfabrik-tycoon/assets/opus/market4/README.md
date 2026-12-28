# R4-01 market4: Möbelmarkt und Bestellterminal

> **Stand 28.12.2026:** Eingebaut, Beleg [R4-01](../../../docs/evidence/R401.md) (Version 273). „Offen“ unten ist der Stand vor dem Einbau und danach nicht einzeln nachgeprüft.

`bash run.sh` baut, exportiert und importiert zurück. `bash pruefen.sh` prüft (zwei Prozesse) und schreibt `check.json`. `run.sh view.py -- <Ansicht>` und `run.sh icons.py -- <Name>` rendern. GLB: `~/RobloxUploads/OP_Market4.glb`, Rahmen `plot`. Quellen: `market.py` (Gebäude, Weg), `shop.py` (Einrichtung, Wegpunkte).

- 106 Meshes, 11.645 Dreiecke. `KWalls` und `KRoof` 3.618, je Podest 216, `KOrder` 312. 32 Kollisionsquader.
- Lage wie in R401, nichts verschoben. Lichte Höhe 4,31 m unter den Lampen, 4,60 m unter den Bindern.

Einbau
- `KPath` zusammen mit `KBase` zeigen. **Der Zaun bleibt ganz, `replaces` ist leer.** Der Weg führt durch die Einfahrt und innen am Zaun entlang (1,1 m breit), vor der Tür 3,4 m breit. Grund: Vor dem Zaun bei x = -6 fällt oder steigt das Gelände auf mehreren Höfen um über 1 m, und dort liegt kein Gehweg. Neben der Einfahrt gibt es auf allen sechs Höfen einen.
- `anchors.Customer`: Teile in Laufrichtung, Reihenfolge in `order`. z = null heißt Straße außerhalb des Hofs, Höhe dort vom Gelände nehmen.
- `anchors.KShow*`: `top` (Mitte), `look`, `price` (Schild), `view` (zwei Betrachter). Muster höchstens 0,90 x 0,90 m. Reihenfolge abwechselnd innere und Wandreihe, von der Tür nach hinten.
- `anchors.KShelf.slots`: 16 Plätze mit je zwei Paketen (`packs`) und Standplatz davor.
- `anchors.Staff`: Plätze und Wege. `fromStorage` führt vom Lagertor (14,05 / -13) zum Liefertor, dann `toShelf`. Er kreuzt keine Dock-Zufahrt, nur den Hofweg.
- `anchors.KRoof.sign` und `anchors.KOrder.screen`: leere Flächen mit Mitte, Größe, Richtung.
- `KOrder` steht bei (-7,64 / 0,10) in Halle 1 und bleibt unter 1,40 m, weil die Tafel aus Büro II ab 1,46 m darüber hängt.
- Firmenfarbe: alle `_3855FA`. Glas `_749DAC`, Neon `_FCF6DA` und `_10B673`.

Offen
- Zwischen den Podesten eines Paars sind 0,65 m Platz, alle Laufgänge haben mindestens 1,6 m.
- Kunden queren in der Einfahrt die Fahrspur der Fahrzeuge am linken Rand. Ohne Kollision für Kunden unkritisch.
- Bett und Kommode aus `OP_Goods7` passen nach ihren Manifestmaßen in doppelter Größe (0,85 x 0,55 x 0,78 m), sind aber nicht im Bild geprüft. Nicht in Studio getestet.

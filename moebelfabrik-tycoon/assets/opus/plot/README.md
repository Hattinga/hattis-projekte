# OP_Plot · Hof und Halle

> **Stand 28.12.2026:** Eingebaut, Beleg [OP-01](../../../docs/evidence/OP01.md) (Version 208). Hof, Linien, Zaun, Pfosten und Pflanzen kommen seit F8 aus [f8-yard](../f8-yard/README.md). Halle, Einrichtung und Bodenknopf stammen weiter von hier. „Offen“ unten ist der Stand vor dem Einbau und danach nicht einzeln nachgeprüft.

- `OP_Plot.glb`: 79 Meshes, 31.557 Dreiecke. 21 Baugruppen, `Slat_*` (Torlamelle), `Button_*` (Bodenknopf), `Interior_*` (Einrichtung). Fertiger Hof im Spiel (acht Lamellen, ohne Knopf): 80 Meshes, 31.169 Dreiecke.
- `OP_PlotBase.glb`: 19 Meshes, 5.944 Dreiecke. `Ground_*`, `Grass_*`, `Survey_*`, `Site_*`.
- Bauen und prüfen: `build.py` (führt `base.py` aus, Hilfen in `lib.py`), `check.py`, Bilder mit `Plot.blend` und `render.py`. Kollision und Knopfpunkte kommen aus `wm02-game.server.luau`.
- Gültige Ansichten: `EmptyPlot`, `FirstWall`, `FinishedEye`, `Interior`. Die übrigen Bilder in `views` sind Zwischenstände.

## Einbau in wm02-game.server.luau

- Quelle für alle Gruppen in `construct` ist OP_Plot. Es ersetzt aus Buttons Base, Back, BackGlass, LeftGlass, RightGlass, Fence, Lines, Posts, Plants, Safety, Trim, Lights, Fans; aus Finish Left, Right, Yard; aus Portal Front, FrontGlass, Roof, Skylights, Gate, Slat.
- `portal` auf OP_Plot setzen. `setupGate` bleibt unverändert, Ursprung und Teilung der Lamelle sind gleich.
- Knopf: `^Pad` wird `^Button_`. Umzufärben sind `Button_10B673` und `Button_52FFAF` (leuchtet).
- Die Kürzung von `Trim` um 0,24 m entfernen, die Holzfassade endet schon unter der blauen Blende.
- Neon für alle `*_FCF6DA`. Glas endet weiter auf `_749DAC`.
- OP_PlotBase von Anfang an auf jeden Hof. Beim Kauf von `Yard` die Meshes `Site_*` und ihre Kollision ausblenden, sonst ragen Steine und Unkraut durch den Belag. `Survey_*` kann bleiben, die Wände verdecken Pflöcke und Schnur.
- `Interior_*` erst zeigen, wenn Wände, Dach und Licht stehen. Eigene Kollision steht im Manifest unter `Interior`.

## Hinweise

- Bestehender Fehler: Auf Hof Au fällt das Gelände westlich von x = −44 bis auf −2,4 m ab. OP_PlotBase schließt das sichtbar mit Stützmauer und Fläche, begehbar wird es erst mit dem Kollisionskörper `WestEdge`.
- Lichte Torhöhe 4,48 m (Dichtleiste), bisher 4,65 m. Breite 5 m unverändert.
- Offen: Prüfung in Studio (Flackern der 1-cm-Flächen aus großer Entfernung, Licht im Innenraum). Verdeckte Flächen sind entfernt, die Körper sind deshalb nicht geschlossen.

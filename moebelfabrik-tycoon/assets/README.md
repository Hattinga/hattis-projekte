# Assets

Modelle, Bilder und Töne für das Spiel, mit ihren Blender-Quellen und Bauskripten. Stand 28.12.2026. Die aktuellen Modelle liegen in [opus](opus/README.md).

**Im Spiel** heißt: laut Beleg im privaten Place eingebaut. **Abgelöst** heißt: war im Place oder im Prototyp, heute gilt etwas Neueres. **Studie** heißt: nie als Spielmodell gedacht.

| Ordner | Inhalt | Status |
|---|---|---|
| [opus](opus/README.md) | Karte, Häuser, Höfe, Hallen, Fahrzeuge, Waren, Icons und Geräusche | Im Spiel, einzelne Pakete abgelöst, siehe Übersicht dort |
| [wm01](wm01/README.md) | Stadtrand: Gelände, Straßen, Grundstücke, Straßennetz | Im Spiel als Grundlage der Karte, vieles darauf ist ersetzt ([WM-02](../docs/evidence/WM02.md)) |
| [wm02](wm02/README.md) | Erste Bauteile für Hof, Tor und Baumarkt, Bodenmodell, Geometrieprüfung | Modelle abgelöst durch opus, das Bodenmodell wird weiter gebraucht |
| [audio](audio/music/README.md) | Vier eigene Musikstücke | Im Spiel und im Trailer ([F13](../docs/evidence/F13.md)) |
| [marketing](marketing/README.md) | Icon, Thumbnails, Ladebilder, Shop-Icons, Trailer, TikToks, Gruppe | Für Roblox und Werbung. Ladebilder im Spiel ([F12](../docs/evidence/F12.md)) |
| [art-study](art-study/README.md) | Acht Stilproben AS-01 bis AS-08 | Studie, legt den Stil fest. Einige Dateien laden Skripte noch |
| [opus-vergleich](opus-vergleich/README.md) | Werkbank, Säge und Quad von zwei KI-Modellen im Vergleich | Studie. `kit.py` wird von opus geladen |
| [in01](in01/README.md) | Erste Probe im Place: Griff, Regal, Quad | Abgelöst ([IN-01](../docs/evidence/IN01.md)) |
| [workshop](workshop/README.md) | Werkstatt-Vergleich und die Hallen West01 und West02 | Abgelöst, Prototyp ([MA-04T](../docs/evidence/MA04T.md)) |
| [hq](hq/README.md) | Stationen, Waren und Förderband der ersten Serie | Abgelöst, Prototyp ([MA](../docs/evidence/MA.md)) |
| [streets](streets/README.md) | Straßen der Prototyp-Stadt | Abgelöst, Prototyp ([MA](../docs/evidence/MA.md)) |
| [architecture](architecture/README.md) | Fenster, Dächer und Türen für die Prototyp-Stadt | Abgelöst, ein Upload ist nicht belegt ([MA](../docs/evidence/MA.md)) |
| [p03-models](p03-models/README.md) | Hocker, Säge und Gebäudeecke als technische Muster | Abgelöst, Prototyp ([P03-05](../docs/evidence/P03-05.md)) |
| [p03-reference](p03-reference/reference.md) | Maßblatt zu diesen Mustern | Studie, Prototyp ([P03-01](../docs/evidence/P03-01.md)) |

Ob Modelle des Prototyps noch unbenutzt in `ServerStorage` liegen, ist nicht geprüft.

## Vor dem Aufräumen

Auch abgelöste Ordner können Eingaben für Bauskripte sein. Vorher mit `git grep` nach Ordner- und Dateinamen suchen. Bekannt sind:

- `wm01/network.json` und `wm01/Werkstueck.blend`: Karte und fast alle Weltpakete
- `wm02/ground.json` und die Manifeste in `wm02`: `f8-ground`, `plot`, `trade`
- `opus-vergleich/kit.py`: `stations`, `quad`, `vehicles`, `v2-vehicles`
- `art-study`: `wm01`, `in01`, `opus-vergleich`, `opus/icons`, `opus/quad`
- `hq/textures`: Generator in `workshop/ma04`. Die Modelle aus `hq` erwartet `src/server/WareArt.luau` im Place als `HQ1Import`
- `opus/street/work/placed.json`: `opus/f1-fixes` und `opus/f5-signs`

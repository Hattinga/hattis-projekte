# Spielcode, Einbau und Tests

`tools/studio` enthält den heutigen Spielcode, Einbauskripte und Studio-Tests. `tools/tests` enthält Tests des Prototyps für die Kommandozeile. Die Servermodule für Speichern und Fabriklogik liegen in [src](../src/README.md).

Aus dem Repo allein startet das Spiel nicht, es braucht den privaten Place. Nach jeder Änderung Prüfsummen vergleichen, siehe [AGENTS.md](../AGENTS.md). Die Prüfsummen vergleicht `pushall.mjs`, das nur lokal liegt, siehe [Übergabe](../docs/workflow/UEBERGABE.md#werkzeuge). Es kennt 91 Skripte: 40 aus `src/server` und 51 aus `tools/studio`.

## Präfixe in `tools/studio`

| Präfix | Bedeutung | Heute |
|---|---|---|
| `wm02-*` | Spiel, dazu eigene Einbauskripte und Tests | aktuell, Aufteilung unten |
| `op01-*` | Bewegung, Figuren, Maschinen und Stadtverkehr | `motion`, `pose`, `machine` und `traffic` laufen im Spiel. `install`, `source` und `lanes` sind Werkzeuge |
| `op02-*` | Töne | läuft im Spiel |
| `build-r003`, `build-r201` bis `build-r501` | Einmaliger Einbau der Modelle je Durchlauf | nicht im Place. Laut [F7](../docs/evidence/F7.md) beschreiben solche Skripte noch die alten Fahrzeuge und bleiben nur als Geschichte |
| `r001-*`, `r002-*` | Tests zu [R0-01](../docs/evidence/R001.md) und [R0-03](../docs/evidence/R003.md) | vom damaligen Stand |
| `west-*`, `ma-04-roof`, `*p09-09*` | Werkstatt West und Geräteprobe des Prototyps | alt. `west-*`, `ma-04-roof` und drei `p09-09`-Skripte liegen noch im Place. `wm02-install.luau` hat die eigenständigen davon abgeschaltet |
| `ma-*`, `build-ma-*` | Karte und Gebäude des Prototyps | alt, [MA](../docs/evidence/MA.md) |
| `*-p02-*` bis `*-p10-*` | Prototyp: `build` baut, `check` und `test` prüfen, `drive` fährt, `probe` misst, `start` startet Vorführungen | alt, Belege P02 bis P10 in [evidence](../docs/evidence/README.md). Ausnahme: `test-p04-01`, `-04`, `-05` und `-06` prüfen Module, die das Spiel noch benutzt. Hier nicht neu gelaufen |
| `prepare-workshop` | Hilfe für den Werkstattimport | alt |

Endungen: `.server.luau` ist ein Serverskript, `.client.luau` läuft beim Spieler, übrige `.luau` sind Module oder Skripte zum Ausführen in Studio. `.py` und `.mjs` laufen außerhalb von Studio.

## Das heutige Spiel

**Server**, in Studio `ServerScriptService.WM02Game`:

- `wm02-game.server`: Einstieg, lädt alles Weitere.
- `wm02-economy`: Geld, Käufe und Waren. Dazu gehören `wm02-line` (Linien), `wm02-market` (Möbelmarkt), `wm02-final` (Nachbestellung und Ziele) und `wm02-premium-rules` (Robux-Käufe).
- `wm02-save`: Speichern, benutzt `Factory.Persistence`.
- `wm02-quad` (Fahrzeuge), `wm02-crew` (Mitarbeiter), `wm02-lift` (Stapler), `wm02-visitors` (Kunden und Lieferwagen), `wm02-ranks` (Ranglisten), `wm02-receipts` (Robux-Belege), `wm02-yard-solids` (Kollision des Hofs), `wm02-dev` (Entwickler-Panel).

**Gemeinsam**, in Studio `ReplicatedFirst`:

- `wm02-loading.client` ist der Ladebildschirm.
- `wm02-text` enthält alle Texte in sieben Sprachen.
- `wm02-icons`, `wm02-audio`, `wm02-company` (Firmenidentität), `wm02-rigs` (Fahrwerke), `wm02-yard` (Lage der Gebäude), `wm02-premium` (Shop-Produkte).

**Beim Spieler**, in Studio `StarterPlayerScripts`:

- `wm02-hud.client` mit `wm02-shop` (Baumarkt), `wm02-premium-view` (Robux-Shop), `wm02-task` (Aufgabenkarte), `wm02-navigation` und `wm02-roads`.
- `wm02-guide.client` (Bodenfelder und Pfeile), `wm02-mentor.client` mit `wm02-mentor-lines` (Ida), `wm02-intro.client`.
- `wm02-drive.client`, `wm02-sprint.client`, `wm02-music.client`, `wm02-light.client`, `wm02-horizon.client`, `wm02-dev.client`.
- `op01-motion.client` mit `op01-pose` und `op01-machine`, `op01-traffic.client`, `op02-sound.client`.

## Einbau und Hilfen

Diese Skripte liegen nicht im Place. Vor der Nutzung den Kopf der Datei lesen, viele sind für einen einmaligen Schritt geschrieben.

- Einbau: `wm02-assemble`, `wm02-calibrate`, `wm02-ground`, `wm02-install`, `wm02-install-finish`, `-fir`, `-shop` und `-dev`, `wm02-sky`, `wm02-roof-clearance` (kürzt das Dach des Baumarkts).
- Daten erzeugen: `wm02-source.py`, `wm02-ground.py`, `wm02-roads.py` (schreibt `wm02-roads.luau`), `wm02-routes.py` (Testrouten).
- Rechnen: `wm02-balance` schätzt die Spielzeit.

## Tests

`wm02-test-*.luau` sind die Tests des heutigen Spiels. Der Kopf jeder Datei nennt den Modus:

- **Studio Edit:** Rechentests ohne Spielwelt, zum Beispiel `economy`, `line`, `market`, `hall2` bis `hall4`, `final`, `save`, `rebirth`, `premium`.
- **Server Play:** Fahrten und Kollision, zum Beispiel `routes`, `hits`, `yard`, `lift`, `reverse`, `feel`.
- **Client Play:** `tutorial`, `guide`, `hop`.
- **Mehrere Clients:** `multiplayer` und `final-mp`, Start im Edit-Modus.

`wm02-test-hall` stammt vom alten Hof und bricht ab, siehe [F15](../docs/evidence/F15.md#offen). Ergebnisse stehen in den [Belegen](../docs/evidence/README.md).

## `tools/tests`

- `p04-*` bis `p10-*.luau` sind Testreihen zu `src/server`, gestartet mit den passenden `run-*.mjs`. Sie brauchen Node und die Luau-Kommandozeile, voreingestellt in `.local/luau-0.747/bin` (nicht im Repo).
- `p04-05` und `p04-06` prüfen `Sessions` und `Persistence`, die das Spiel noch benutzt. Die übrigen Reihen betreffen den Prototyp. Beim Schreiben dieser Übersicht liefen sie nicht neu.
- `p10-01-sidetable-fit.mjs` rechnet Maße des Beistelltischs, `ma04-workshop.py` prüft den Export der alten Werkstatt.

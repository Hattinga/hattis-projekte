# Servermodule

`src/server` enthält 40 Module. In Studio liegen sie unter gleichem Namen in `ServerScriptService.Factory`, zum Beispiel `State.luau` als `Factory.State`. Repo und Place müssen gleich sein. Nach jeder Änderung Prüfsummen vergleichen, siehe [AGENTS.md](../AGENTS.md).

Die Module starten nichts selbst. Der Spielserver liegt in [tools/studio](../tools/README.md) und lädt sie von dort.

## Vom heutigen Spiel benutzt

| Modul | Aufgabe | Geladen von |
|---|---|---|
| `State` | Regeln für einen gültigen Spielstand | `wm02-economy`, `wm02-dev`, `Profiles`, `Equipment` |
| `Profiles` | Spielstand lesen und schreiben, alte Stände umwandeln | `wm02-dev`, `Persistence`, `Sessions` |
| `Persistence` | Speichern in den DataStore, unklare Antworten klären | `wm02-save` |
| `Sessions` | Nur ein Server darf einen Spielstand beschreiben | `Persistence` |
| `Recipes` | Rezepte des Prototyps | `State`, `Profiles`, `Equipment` |
| `Equipment` | Ausrüstung des Prototyps | `Profiles` |

`wm02-save` → `Persistence` → `Sessions` → `Profiles` → `State`. `Recipes` und `Equipment` werden dabei mitgeladen, deshalb nicht entfernen.

Alte Spielstände müssen immer laden. Regeln: [STATE](../docs/technical/STATE.md), Prüfung: [SYS-01](../docs/evidence/SYS01.md).

## Aus dem Prototyp

Die übrigen 34 Module lädt das heutige Spiel nicht. Sie liegen weiter im Place und zählen beim Vergleich der Prüfsummen mit. Benutzt werden sie von den alten Skripten und Tests in `tools`.

| Bereich | Module |
|---|---|
| Waren bewegen und kaufen | `Actions`, `Transfers`, `HandMoves`, `Purchases`, `Sales`, `Recovery` |
| Stationen und Rezeptwahl | `Stations`, `Sawmill`, `Line`, `Recipe`, `RecipeChoice`, `Compare` |
| Fahrzeuge | `Vehicles`, `Loading`, `Trips`, `VehicleRecovery` |
| Mitarbeiter | `Workers`, `WorkerRoute`, `WorkerShift`, `WorkerTransport` |
| Förderband | `Belts`, `BeltRoute`, `BeltShift`, `BeltTransport` |
| Darstellung | `Hud`, `Overview`, `Labels`, `LineView`, `WareView`, `WareArt`, `KitView`, `StoolView`, `TableView`, `CartonView` |

Grundlage der Aufteilung sind die `require`-Aufrufe in `src/server` und `tools/studio`.

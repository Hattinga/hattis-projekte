# Furniture Factory Tycoon

![Thumbnail des Spiels](assets/marketing/thumbnail-1920x1080.png)

Ein Roblox-Tycoon, Arbeitstitel „Werkstück“. Du startest mit einer Säge auf einem leeren Grundstück und baust daraus eine Möbelfabrik.

- Holz im Baumarkt kaufen, sägen, schleifen, lackieren, verpacken und selbst ausliefern
- Erst von Hand, später mit Mitarbeitern, Maschinen und Förderbändern
- Fahrzeuge vom Quad bis zum großen Lkw
- Vier Hallen, eigener Möbelmarkt, Neustart für Edelsteine und dauerhafte Vorteile
- Bis zu sechs Spieler, sieben Sprachen, der Fortschritt wird gespeichert

**Stand:** privat veröffentlicht, nur für eingeladene Tester. Version und offene Punkte stehen im [Status](docs/workflow/STATUS.md).

## Wo was liegt

| Ordner oder Datei | Inhalt |
|---|---|
| [tools](tools/README.md) | Der aktuelle Spielcode (`tools/studio/wm02-*`), Einbauskripte und Tests |
| [src](src/README.md) | Servermodule, in Studio unter `ServerScriptService.Factory`. Das Spiel nutzt davon heute das Speichern, der Rest stammt vom Prototyp |
| [assets](assets/README.md) | Modelle aus Blender, Musik, Icons und Werbematerial |
| [docs](docs/README.md) | Spielkonzept, Plan, Status und Prüfbelege |
| [UMSETZUNGSPLAN.md](UMSETZUNGSPLAN.md) | Alle Phasen mit Belegen |
| `Furniture-Factory-Tycoon.rbxl` | Alte Startdatei vom November, nicht das heutige Spiel |

## Am Spiel arbeiten

Das vollständige Spiel liegt im privaten Roblox-Place. Aus dem Repo allein lässt es sich nicht starten. Jedes Skript gibt es deshalb doppelt, im Repo und im Place, und beide müssen gleich sein.

- Regeln für Menschen und Agenten: [AGENTS.md](AGENTS.md), dazu [CLAUDE.md](CLAUDE.md) für Claude Code
- Hier geht es weiter: [Übergabe](docs/workflow/UEBERGABE.md)
- Was das Spiel können soll: [Kernkonzept](docs/design/CORE.md)
- Was geprüft wird: [Abnahmematrix](docs/qa/ABNAHME.md)

Gebraucht werden Roblox Studio und für die Modelle Blender 5. Lokale Sicherungen und Aufnahmen liegen in `.local/` und sind nicht im Repo.

## Lizenz

[MIT](../LICENSE)

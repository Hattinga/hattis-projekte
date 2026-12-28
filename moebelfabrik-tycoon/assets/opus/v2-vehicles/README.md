# Fahrzeuge, zweite Fassung

Alle Fahrzeuge im Spiel seit [F7](../../../docs/evidence/F7.md). Auftrag und Regeln: [BRIEF.md](BRIEF.md), Prüfregeln: [CLIPPING.md](CLIPPING.md).

| Ordner | Fahrzeug |
|---|---|
| [quad](quad/README.md) | Quad |
| [pickup](pickup/README.md) | Pickup |
| [van](van/README.md) | Van |
| [truck](truck/README.md) | Haubenlaster mit Pritsche |
| [semi](semi/README.md) | Sattelzug, Zugmaschine und Auflieger |
| [lift](lift/README.md) | Stapler |

## Gemeinsame Werkzeuge

- `clip-check.py` sucht Überschneidungen, Flackern und Löcher in einem Fahrzeugordner. Der Aufruf steht oben im Skript.
- `node install.mjs <Art> <Asset-Nummer> [Nummer Auflieger] > datei.luau` macht aus dem Manifest ein Studio-Skript. Es baut die Vorlage in `WM02Templates`.
- `rig.luau` ist der Teil mit Fahrwerk und Türen, `install.mjs` setzt die Zahlen davor.

Die ersten Fassungen liegen in [quad](../quad/README.md), [vehicles](../vehicles/README.md), [truck](../truck/README.md) und [r2vehicles](../r2vehicles/README.md).

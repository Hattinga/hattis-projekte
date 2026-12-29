# roblox-start

Ablauf, Startvorlage und Werkzeuge für neue Roblox-Spiele. Ein neues Spiel beginnt damit nicht bei null: Speichern, sieben Sprachen, Ladebildschirm, Handy-HUD, Musik und Robux-Käufe sind schon da. Geprüft sind sie in Studio mit nachgebautem Speicher, noch nicht mit echtem Speichern bei Roblox und echtem Kauf.

```bash
node neu.mjs ../mein-spiel "Mein Spiel"
```

| Datei | Inhalt |
|---|---|
| [WORKFLOW.md](WORKFLOW.md) | Phasen von der Idee bis nach dem Release, Regeln, wo Jonas entscheidet |
| [FALLEN.md](FALLEN.md) | bekannte Fehler und ihre Lösung |
| [RUECKBLICK.md](RUECKBLICK.md) | warum die Regeln so sind |
| [vorlage](vorlage/AGENTS.md) | wird in jedes neue Spiel kopiert, mit Code, Tests und Studio-Werkzeug |
| [skill](skill/roblox-spiel/SKILL.md) | Einstieg für Claude Code, nach `~/.claude/skills` kopieren |

**Voraussetzungen:** Windows, Roblox Studio mit eingeschaltetem MCP-Server, Node 20 oder neuer, [Luau](https://github.com/luau-lang/luau/releases) im PATH oder in `.local/luau` des Spiels. Für Modelle Blender.

Das Studio-Werkzeug schreibt nur in den Place, dessen Nummer in `spiel.json` steht, und veröffentlicht nie.

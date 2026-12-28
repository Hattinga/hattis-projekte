# F1 · Einbauskripte

Haben die Pakete [f1-horizon](../f1-horizon/README.md), [f1-life](../f1-life/README.md) und [f1-fixes](../f1-fixes/README.md) in den Place gesetzt. Alle sind ausgeführt, Beleg: [F1](../../../docs/evidence/F1.md). Nur im Bearbeitungsmodus von Studio.

| Datei | Zweck |
|---|---|
| `mkinst.js` | hat die Skripte aus den Manifesten erzeugt, außer `lawn.luau` und `guard.luau`. So nicht mehr lauffähig: Die Zwischendateien `i_life.json`, `i_near.json`, `i_far.json` und `i_plot.json` fehlen im Repo, der Pfad zum Repo ist fest |
| `remove.luau` | nimmt alte Hügel, Stadt und Bodenkeile weg |
| `near.luau`, `far.luau` | Horizont nah und fern |
| `life.luau`, `plot.luau` | Leben auf der Karte und auf den sechs Höfen |
| `fixes.luau` | tauscht die korrigierten Meshes. Nicht wiederholen, siehe Hinweis in f1-fixes |
| `lawn.luau` | Rasenleiste am Rand der Höfe |
| `guard.luau` | Schutz am Quad gegen Springen, [Beleg](../../../docs/evidence/F1-Quad.md) |

Die Höfe wurden mit [F8](../../../docs/evidence/F8.md) größer und verschoben. Ob die Skripte danach noch passen, ist nicht geprüft.

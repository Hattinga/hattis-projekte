# F5 · Wegweiser

20 Wegweiser mit Pfeil und Zeichen zu Baumarkt und Möbelhandel, Gehwege an den drei Wendekreisen, Wendepfeile vor den Baustellen und Pfeile am Möbelhandel. Im Spiel, Asset-Nummern und Prüfung in [F6](../../../docs/evidence/F6.md).

1. `node aim.mjs` rechnet aus dem Straßennetz, wohin jeder Pfeil zeigt, und schreibt `posts.json`. Es liest dafür `../street/work/placed.json`.
2. `build.py` baut die Schilder, danach nimmt `street.py` die leeren Namensschilder aus der Straßenausstattung.
3. Nach dem Hochladen verbindet `install.mjs` Manifeste und `install.luau` zu einem Studio-Skript. Der Aufruf steht in der ersten Zeile.

Offen: Die Pfeile an Wegweiser 4 und 20 stehen schräg zur Straße, zeigen aber zur richtigen.

# Eigene Geräusche

`python make.py` (numpy, scipy) rechnet alle eigenen Geräusche und schreibt sie in eine Datei: `OP_Sounds.wav`. `regions.json` nennt Anfang und Ende je Geräusch in Sekunden. Schleifen laufen an beiden Enden etwas weiter, damit man die Naht nicht hört.

Im Spiel spielt [wm02-audio.luau](../../../tools/studio/wm02-audio.luau) die Abschnitte ab. Dort stehen auch die Asset-Nummer und die Geräusche aus der Roblox-Bibliothek. Nach einer Änderung neu hochladen und Nummer und Zeiten dort eintragen.

Beleg: [QA-01](../../../docs/evidence/QA01.md). Musik liegt in [audio/music](../../audio/music/README.md).

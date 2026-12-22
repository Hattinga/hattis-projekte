# UI-Icons

57 Icons für HUD, Baumarkt, Bauschilder und Stationen. Waren, Stationen und Bauteile sind aus den Spielmodellen gerendert, damit Icon und Ware gleich aussehen. Symbole wie Hand oder Schloss zeichnet `glyphs.py`.

1. `blender -b --factory-startup -P render.py -- [Namen]` schreibt nach `out/` (256 px, transparent)
2. `python glyphs.py` zeichnet die Symbole. `Gem` wurde nachträglich in das freie Feld (0, 512) von `OP_IconsB.png` gesetzt, damit die anderen Felder gleich bleiben
3. `python atlas.py` packt `OP_IconsA.png` (256er Felder) und `OP_IconsB.png` (128er) und schreibt `icons.json`. `OP_IconsC.png` (256er Felder) enthält Stuhl, Mitarbeiter, Pickup und Van aus `../line-c` und `../vehicles`
4. Alle Bilder als `Image` hochladen, Asset-IDs und Felder in `tools/studio/wm02-icons.luau` eintragen

`sheet.py <Datei>` legt alle Icons zum Ansehen nebeneinander. Text gehört nie ins Bild, die Oberfläche hat sieben Sprachen.

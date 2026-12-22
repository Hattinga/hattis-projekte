# UI-Icons

48 Icons für HUD, Baumarkt, Bauschilder und Stationen. Waren, Stationen und Bauteile sind aus den Spielmodellen gerendert, damit Icon und Ware gleich aussehen. Symbole wie Hand oder Schloss zeichnet `glyphs.py`.

1. `blender -b --factory-startup -P render.py -- [Namen]` schreibt nach `out/` (256 px, transparent)
2. `python glyphs.py` zeichnet die Symbole
3. `python atlas.py` packt `OP_IconsA.png` (256er Felder) und `OP_IconsB.png` (128er) und schreibt `icons.json`
4. Beide Bilder als `Image` hochladen, Asset-IDs und Felder in `tools/studio/wm02-icons.luau` eintragen

`sheet.py <Datei>` legt alle Icons zum Ansehen nebeneinander. Text gehört nie ins Bild, die Oberfläche hat sieben Sprachen.

# Icon und Thumbnail

Name und Beschreibung in sieben Sprachen: [STORE.md](STORE.md)

[icon-512.png](icon-512.png) · [thumbnail-1920x1080.png](thumbnail-1920x1080.png)

Reine 3D-Renders aus den Spielmodellen (Quad, Möbel, Ort, Fabrik), kein Bildgenerator. Die Figur ist der Roblox-Avatar von Jonas in Arbeitskleidung.

```sh
python overalls.py && python grin.py
blender -b --factory-startup -P scene.py -- icon 100 56
blender -b --factory-startup -P scene.py -- thumb 100 48
python finish.py
```

- Der Avatar liegt nur lokal unter `.local/marketing/avatar` (Hut und Brille sind Katalogartikel). Neu holen: Avatar in Studio einfügen, Rechtsklick, Speichern / Exportieren, Als Objekt exportieren.
- `scene.py` legt die vorbereitete Stadt im Temp-Ordner ab (`mf-marketing-town.blend`). Nach Änderungen an der Stadt diese Datei löschen.
- Vorgehen nach dem Skill [roblox-thumbnail-gfx](https://github.com/ralstonraphael/oddblock-skills), Prüfliste aus [rbx-thumbnail](https://github.com/1nird/rbx-thumbnail).

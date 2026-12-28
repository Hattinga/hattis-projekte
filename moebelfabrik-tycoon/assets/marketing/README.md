# Werbung und Bilder für Roblox

| Was | Wo |
|---|---|
| Name und Beschreibung in sieben Sprachen | [STORE.md](STORE.md) |
| Shop-Produkte: Icons und Texte in sechs Sprachen. `render.sh` macht die Icons aus `icons.html` | [TEXTE.md](produkte/TEXTE.md) |
| Trailer: Szenen, Aufnahme, Schnitt | [DREHBUCH.md](trailer/DREHBUCH.md) |
| TikToks | [README](tiktok/README.md) |
| Roblox-Gruppe Axoyard Studios | [README](axoyard/README.md) |
| Ladebildschirm: vier Bilder aus dem Spiel ([Hof](laden/hof.jpg), [Fuhrpark](laden/fuhrpark.jpg), [Linie](laden/linie.jpg), [Markt](laden/markt.jpg)). Die Bildnummern stehen in `wm02-loading.client.luau` | [F12](../../docs/evidence/F12.md) |

## Fünf Thumbnails

| Nr. | Bild | Skript |
|---|---|---|
| 1 | [Quad](entwurf-1-quad.png) | `scene_quad.py` |
| 2 | [Hof](entwurf-2-hof.png) | `scene_yard.py` |
| 3 | [Lkw](entwurf-3-lkw.png) | `scene_truck.py` |
| 4 | [Fließband](entwurf-4-fliessband.png) | `scene_line.py` |
| 5 | [Markt](entwurf-5-markt.png) | `scene_store.py` |

Fünf Thumbnails sind seit dem 27.12.2026 bei Roblox eingetragen, siehe [F13](../../docs/evidence/F13.md). Ob es genau diese Dateien sind, ist nicht geprüft. Der Aufruf steht oben in jedem Skript. `hero.py` lädt die Figur, `grip.py` legt ihr Ware in die Hände.

## Icon und erstes Thumbnail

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

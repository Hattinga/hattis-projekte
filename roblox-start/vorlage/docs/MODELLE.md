# Modelle aus Blender

Erst ab Phase 4. Zuerst eine kleine Ecke fertig bauen und Jonas zeigen, dann den Rest.

- **Skript statt Handarbeit:** `assets/<paket>/build.py` baut das Modell jedes Mal gleich, Blender läuft im Hintergrund: `blender -b --factory-startup --python-exit-code 1 -P build.py`
- **Maße:** 1 Stud = 0,28 m, Blender in Metern, +Z oben. Eine Figur ist etwa 1,5 m hoch.
- **Ein Material pro Mesh,** höchstens 10.000 Dreiecke, gleiche Farben zusammenlegen, alle Transforms anwenden.
- **Bewegliche Teile** (Räder, Türen) einzeln, jedes mit eigenem Mittelpunkt.
- **Kollision** aus wenigen unsichtbaren Quadern, nicht aus dem Modell.
- **Keine Schrift und keine Marken** im Modell.
- **Nichts schwebt oder steckt:** Höhen aus dem echten Boden ablesen, nicht raten.

**Prüfen, bevor es zu Roblox geht:**

```bash
blender -b --factory-startup --python-exit-code 1 -P tools/modell-check.py -- modell.glb
```

Danach Bilder aus Spielerhöhe rendern und selbst ansehen. Die Prüfung findet Löcher, Flackern und leere Dateien, aber nicht, ob es gut aussieht.

**Hochladen** nur mit dem Ja von Jonas zum Paket, unter demselben Ersteller wie der Place. Danach in Studio aus der normalen Kamera ansehen.

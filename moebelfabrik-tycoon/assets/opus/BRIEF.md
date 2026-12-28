# OP-01 · Gemeinsamer Auftrag für die Asset-Überarbeitung

> **Stand 28.12.2026:** Alle Pakete aus diesem Auftrag sind gebaut, [Übersicht](README.md). Die Regeln zu Koordinaten, Namen und Lieferung gelten weiter. Neuere Pakete (F7, F8) laufen mit Blender 5.2, dafür den Pfad unten anpassen.

Projektwurzel `P` = der Ordner `moebelfabrik-tycoon` in der Repo-Wurzel. Roblox-Tycoon, sonniger Stadtrand im Low-Poly-Stil: klare Formen, kräftige einfarbige Flächen, kleine Fasen, keine Fototexturen. Ziel ist sichtbar bessere Qualität als der Bestand, aus normaler Spielkamera (Augenhöhe bis 15 m).

## Regeln

- Schreibe nur in deinen Ordner `P/assets/opus/<paket>/` und in `~/RobloxUploads/OP_<Paket>*.glb`. Alles andere ist lesbar, bleibt aber unverändert. Lösche nichts, was du nicht selbst angelegt hast.
- Kein Roblox Studio, kein Upload, kein Git, keine Live-Blender-Sitzung (MCP). Nur Blender im Hintergrund:
  `"/c/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --factory-startup -t 2 --python-exit-code 1 -P build.py`
- Der Rechner hat 16 Threads und keine GPU, sieben Agenten arbeiten gleichzeitig. Immer `-t 2`, nie mehr als ein Blender-Prozess je Agent, Cycles mit höchstens 24 Samples plus Denoiser, höchstens 960 × 600 Pixel. Skripte möglichst unter einer Minute.
- Keine Schrift in Modelle einbrennen (das Spiel ist mehrsprachig). Symbole und leere Schilder sind erlaubt. Keine echten Marken.
- Modellierhilfen in `P/assets/opus-vergleich/kit.py` dürfen importiert, aber nicht geändert werden. Eigene Hilfen gehören in deinen Ordner.

## Koordinaten

- Blender in Metern, +Z oben, +Y Norden. 1 Stud = 0,28 m. Eine Spielfigur ist etwa 1,5 m hoch.
- Kartendaten: `P/assets/wm01/network.json` (roads, lots, sites, gates, lights, trees, rocks, details, marks, sockets, expansion), Beschreibung in `P/assets/wm01/README.md`, Generatoren in `P/assets/wm01/*.py`, ganze Szene in `P/assets/wm01/Werkstueck.blend`, Objektliste in `P/assets/wm01/manifest.json`.
- Hofkoordinaten sind lokal um die Hofmitte. `lots` = [Name, x, y, Drehung in Grad]. Höhe des Hofs = 0,028 · y (Weltkoordinate y).
- Das Gelände ist geneigt. Höhen aus der echten Geländefläche der Szene ablesen (Raycast oder BVH auf Ground-Objekte), nicht raten. Nichts darf schweben oder im Boden stecken.

## Lieferung

1. `build.py` (wiederholbar), `<Paket>.blend`, GLB nach `~/RobloxUploads/OP_<Paket>.glb`. Ein Mesh pro Objekt und genau ein Material pro Mesh, Transforms angewendet, Modifier angewendet. Eindeutiger Name `Gruppe_RRGGBB` (sRGB-Farbe als Hex), nur A–Z, a–z, 0–9 und `_`.
2. Höchstens 10.000 Dreiecke je Mesh. Weltpakete räumlich in Zellen von etwa 128 m teilen, Zellenname im Objektnamen, damit Streaming funktioniert. Gleiche Farben zusammenlegen, wenige Meshes.
3. `manifest.json`: `{"asset":"OP_<Paket>","sha256":"…","frame":"world|plot|local","objects":{"Name":{"center":[x,y,z],"size":[x,y,z],"color":[r,g,b],"transparency":0,"material":"SmoothPlastic|Metal|Glass|Neon|Wood|Concrete|Fabric","triangles":n}},"collision":[{"name":"…","center":[x,y,z],"size":[x,y,z],"yaw":Grad}],"replaces":["Namen vorhandener Meshes, die entfallen"]}`. `center` und `size` aus den echten Vertexgrenzen in Blender-Metern. Neon nur für kleine Leuchtflächen. Kollision als wenige einfache Quader.
4. `views/*.png`: zwei bis vier Ansichten, davon eine aus Spielerhöhe. Sieh dir die Bilder selbst an und bessere nach, bevor du fertig meldest. Vergleiche mit dem Bestand.
5. Prüfe automatisch: GLB in leere Szene zurückimportieren, Anzahl, Maße und Namen gegen das Manifest vergleichen, keine deckungsgleichen Flächen (Flackern), keine Durchdringung mit Fahrbahn, Gehweg, Gebäuden oder Einfahrten, soweit dein Paket dort liegt.
6. `README.md`, höchstens 25 Zeilen: Inhalt, Zahlen alt gegen neu, was beim Einbau zu beachten ist, was offen ist.

Letzte Meldung: kurz, sachlich, mit Dateipfaden, Zahlen (Meshes, Dreiecke), Prüfergebnissen und ehrlichen Schwächen. Fertig heißt gebaut, geprüft und angesehen.

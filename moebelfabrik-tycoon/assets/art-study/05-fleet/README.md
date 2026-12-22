# AS-05 · Transportstudie

17.12.2026 · [Blender](Fleet.blend) · [GLB](Fleet.glb) · [Messwerte](Fleet.json) · [Quad](Quad.png) · [Dock](Unload.png) · [Übersicht](Fleet.png)

![Hubwagen und Quad](Handling.png)

Erzeugung mit Blender 5.1.1 im Paketordner über `blender -b --factory-startup --python-exit-code 1 -P build.py`, danach `python verify.py`. Material- und Geometriehilfen aus AS-03, Paletten aus AS-04. Meter, Ursprung der Fahrzeuge am Boden, Vorderseite −Y. Radachsen entlang X mit eigenem Drehpunkt. Palettenmitte auf der unteren Auflage.

- Zwei Quads mit 0,73 × 0,477 m Trägerplatte und Auflagerippen auf 0,836 m Höhe. Zwei kleine Pakete oder ein großes innerhalb der seitlichen Pfosten.
- Handhubwagen und elektrischer Hochhubwagen mit Plattform. Zinkenabstand Mitte zu Mitte 530 mm, Zinkenbreite 145 mm. Unterkante 42 mm, Oberkante 92 mm. Durchlass 22 bis 100 mm. Unter dem Querbrett bleiben 8 mm. Gegenproben mit 50 mm seitlichem Achsabstand zur Mitte und 95 mm Zinkenzentrumshöhe abgewiesen.
- Maßkörper für Pickup, Van, kleinen und großen Lkw, Stapler und Dock. Lkw-Boden und Dock auf 0,96 m. Die Ladung zeigt je eine Lage als Stellprobe. Eine beziehungsweise drei Paletten. In 10-mm-Schritten je 5 m gerade aus dem Heck geprüft, hecknahe Palette zuerst. Mindestens 100 mm seitlicher Zuschlag je Seite. Zwischen großem Lkw und Dock bleiben 50 mm für die spätere Überladebrücke.
- Überarbeitete Fahrzeugprobe. 235 Meshes, 147.192 Dreiecke, 0 mm maximale Eckpunktdistanz nach GLB-Rückimport. Keine Fahrphysik, Lastsimulation, Rollenkinematik beim Überfahren der Bodenbretter oder Freigabe zur bemannten Fahrt. Maße für AS-06 gelten als Modellannahmen.


## Quad nach Bildreferenz

[Front](ATV.png) · [Seite](Side.png) · [Quelle](ATV.blend) · [Fahrzeug ohne Boden](ATV.glb)

Sandfarbene Radläufe mit dunklem Spritzschutz, Einzelstollen, angedeutete Federung, Frontschutz, Doppelscheinwerfer, Spiegel und zwei Gepäckträger. Das Fahrzeug hat 34 Meshes und 27.720 Dreiecke bei 1,100 × 1,987 × 1,200 m. Räder sind separat um X drehbar. Keine Fahrphysik. Das GLB enthält nur das Fahrzeug. Blender 5.1.1 mit `blender -b --factory-startup --python-exit-code 1 -P hero.py`. Anschließend Fleet mit build.py und dessen Beladung mit verify.py prüfen.

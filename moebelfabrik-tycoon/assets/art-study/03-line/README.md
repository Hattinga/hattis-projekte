# AS-03 · Hockerlinie

17.12.2026 · [Blender](Line.blend) · [GLB](Line.glb) · [Messwerte und 15 Griffpunkte](Line.json)

![Linie](Line.png)

[Handsäge](Manual.png) · [geführte Säge](Power.png) · [Industriesäge](Industry.png)

Von links nach rechts Zuschnitt, Schleifen, Montage, Lack und Verpackung. Y 0 zeigt den Einstieg, Y 4 die gekapselten Stufen und Y 8 die geführte Zwischenstufe des Zuschnitts. Die blauen Kanten markieren die drei Ausgabeplätze je Station. Abstand der Stationen 4,05 m. Werkfläche 0,90 m, Ausgabe 0,74 m. Ursprung unter der Werkbank, Waren jeweils mittig an der Unterseite. Material liegt unter den Bänken, Schleifen braucht keinen Nachschub.

Blender 5.1.1 im Paketordner mit `blender -b --factory-startup --python-exit-code 1 -P build.py`. Das gemeinsame Modul factory.py übernimmt die AS-02-Materialien und prüft Kanten, Volumen und Eckpunkte beidseitig. Alle Maße in Metern, Z oben, Front −Y. Die Werkzeuge der fünf Einstiegsstufen bewegen sich zwischen Frames 1, 13 und 25. Griffmarker als Empties. Reichweitenprobe ab einer angenommenen Schulterhöhe von 1,34 m und 0,61 m Reichweite. Werkstückgrenzen für den seitlichen Hub geprüft. Der Schrauber hebt 80 mm ab.

Der erste Rückimport lag um 80 mm daneben, weil der Export die Startpose verwendete. Statischer Export mit Frame 13 erneut geprüft. 307 Meshes, 187.452 Dreiecke, 0 mm maximale Eckpunktdistanz. Die Posen sind Werkzeugstudien. Avatar-IK, Verbrauch, tatsächliche Schnittsimulation und Maschinenlogik sind offen.


## Animierte Industriestationen

[Video](Maschinen.mp4) · [Animationsdatei](Motion.glb) · [Rückimport](Motion.json) · [Verfahrwege](Travel.json)

Die Schlitten bewegen Säge, Schleifer, Lackrolle und Bandrolle um 448, 336, 296 und 272 mm. Der Schrauber hebt 83 mm ab. Je zwei flexible Leitungen folgen jedem Werkzeug. Die festen Leitungen führen zu den Dachaggregaten. Der Blender-Zyklus dauert 48 Frames bei 24 Bildern pro Sekunde, Frame 49 schließt den Kreis. Line.glb ist weiterhin der statische Stand auf Frame 13. Motion.glb enthält die fünf Industriestationen als gemeinsamen Clip Production. Ein früher Rückimport klemmte den Rückweg der Schleiferschläuche ab. Getrennte positive Morph-Gewichte für Hin- und Rückweg beheben das. Vergleich aller Meshes bei sechs Zeitpunkten mit maximal 0,002 mm Abweichung.

Nach build.py mit Blender im Paketordner ausführen. Für das Video wird FFmpeg mit drawtext und Segoe UI unter Windows verwendet.

~~~sh
blender -b Line.blend --python-exit-code 1 -P export_motion.py
blender -b Line.blend --python-exit-code 1 -P film.py
python encode.py
~~~

Die Aufnahmen zeigen die Werkzeugbewegungen. Holzabtrag, Lackauftrag, Paketverbrauch und die Ansteuerung in Roblox sind nicht simuliert.

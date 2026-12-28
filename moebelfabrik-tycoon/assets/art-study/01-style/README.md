# AS-01 · Werkstück im Vergleich

> **Stand 28.12.2026:** Jonas hat B gewählt, siehe [AS-Plan](../../../docs/plan/AS-blender.md).

17.12.2026 · Blender 5.1.1 · Lokale Stilprobe. A steht in der linken Spalte, B in der rechten.

| A · Holz und Petrol | B · Stahl und Blau |
|---|---|
| [![Spiel A](A-Spiel.png)](A-Spiel.png) | [![Spiel B](B-Spiel.png)](B-Spiel.png) |
| [![Detail A](A-Detail.png)](A-Detail.png) | [![Detail B](B-Detail.png)](B-Detail.png) |
| [![Übersicht A](A-Hof.png)](A-Hof.png) | [![Übersicht B](B-Hof.png)](B-Hof.png) |
| [Quelle](A.blend) · [Export](A.glb) · [Messwerte](A.json) | [Quelle](B.blend) · [Export](B.glb) · [Messwerte](B.json) |

A betont die Handarbeit mit einem Holzgestell, Holzböden und Fassadenlamellen. B hebt Holzpakete durch hellgraue Regalböden und ein dunkles Gestell hervor. Die blauen Schubladen ziehen in der Nahaufnahme Aufmerksamkeit vom Paket ab. Vorschlag für die Stilwahl ist A mit hellen Regalböden aus B. Die Freigabe steht aus.

## Aufbau und Bezugspunkte

Koordinaten in Metern, X quer, Y nach hinten, Z nach oben. 0,28 m je Stud als späterer Vergleich. Alle Teile einer Gruppe teilen den Ursprung aus dem JSON. Waren drehen um die Mitte ihrer unteren Auflage. Die Größenfigur ist eine Maßhilfe. Das Paket stellt den gebündelten Zustand dar, seine Bretter sind keine Stückliste.

| Gruppe | Breite × Tiefe × Höhe in m | Bezug |
|---|---|---|
| Bench | 1,86 × 0,80 × 0,90 | Mitte am Boden, ohne Schraubstock und Werkzeug |
| Stock | 0,60 × 0,45 × 0,15 | auf der Werkplatte in 0,90 m Höhe |
| Stool | 0,40 × 0,40 × 0,45 | vier Beine mit 35 mm Querschnitt, vier Zargen und 25 mm Sitz |
| Shelf | 1,245 × 0,648 × 2,12 | Mitte am Boden, Auflagen auf 0,16 / 0,74 / 1,32 / 1,90 m |
| Hall | 6,00 × 4,80 × 3,16 | Wandachse am Boden, inklusive Bodenplatte und Dachkante |
| Scale | 0,75 × 0,416 × 1,72 | zwischen den Schuhen, Höhe inklusive Kappe |

## Reproduktion

Mit Blender im Suchpfad im Paketordner ausführen. Die beiden Läufe ersetzen ihre eigenen Quellen, Exporte, Messungen und Bilder. Die Materialien lassen sich über Append aus den Blend-Dateien übernehmen. Oak und OakDark nutzen eingebettete Holzmaserung mit UV-Wiederholung je Meter. Brand ist die austauschbare Firmenfarbe. Die Figur und Werkzeuge sind statische Studienmodelle.

~~~sh
blender -b --factory-startup --python-exit-code 1 -P study.py -- A
blender -b --factory-startup --python-exit-code 1 -P study.py -- B
python verify.py
~~~

Beide Szenen verwenden dieselben Flächenleuchten und Kameras mit 54 mm für Details, 43 mm für den Spielabstand und 46 mm für die Übersicht. Cycles, 1440 × 960 px. Die zweite Fassung ergänzt die Halterungen der Werkzeugtafel und Lamellen und lässt unter den Hockerfüßen mehr Bildrand.


## Prüfprotokoll

Beide Varianten haben je 42.112 Dreiecke nach Rückimport, A hat 48 Meshes und B 47. Die Kantenprüfung auf geschlossene, konsistent orientierte Körper und die Volumenprüfung liefen fehlerfrei. Der beidseitige Vergleich der Eckpunkte je Mesh im Weltkoordinatensystem ergab maximal 0,000 mm Abweichung. GLB-Dateilänge, eingebettete Texturen, UV- und Normalenattribute, Dreieckszahlen, gleiche Abmessungen sowie Warenursprünge wurden separat geprüft. Die Gegenproben mit abgeschnittener GLB, 1,01 mm Abweichung und 1 cm angehobenem Paket wurden abgewiesen.

Offen bleiben Stilwahl und spätere Spielprüfung. Wiederholende UVs dienen der Maserung, es gibt keine individuelle Lightmap. Keine Bewegungsprüfung, keine Kollisionshüllen oder Leistungsabnahme. Das Regal zeigt ein freies und zwei belegte Fächer. Die untere Paketlage verdeckt aus Spielentfernung einen Teil des unteren Regalbodens.


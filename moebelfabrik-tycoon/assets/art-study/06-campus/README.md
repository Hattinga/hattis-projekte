# AS-06 · Ausbau und Platzbedarf

17.12.2026 · [Blender](Campus.blend) · [GLB](Campus.glb) · [Wege und Maße](Campus.json) · [Start](Start.png) · [Handbetrieb](Manual.png) · [Industrie](Industrial.png)

![Maschinenstraße](Upgrades.png)

Blender 5.1.1 im Paketordner mit `blender -b --factory-startup --python-exit-code 1 -P build.py`. Maßstab in Metern. Lokaler Nullpunkt in der Grundstücksmitte auf dem Hof. Drei Vergleichsmodelle mit X-Versatz −135, 0 und +135 m. Die offenen Dächer und niedrigen Vorderwände dienen der Draufsicht. Die Gebäude sind Platzhalter aus Blender für die Flächenprüfung, keine Serienarchitektur.

- 100 × 90 m als Flächenannahme. 32 × 26 m Starterhalle mit zwei Handlinien und zwei Maschinenstraßen. Drei Hallen zu 32 × 20 m mit je zwei automatischen Linien. Büro, Markt, Lager mit Dock und sechs Fahrzeugflächen. Die südliche Zufahrt ist 8 m breit und liegt 24 m östlich der Grundstücksmitte.
- Bandantrieb rechts einfach oder doppelt, Eingabestapel links zwei oder vier Lagen, mittlere Maschine mit erhöhtem Aufbau und zwei Motoren. Die Antriebe liegen nebeneinander, damit beide aus der Bedienrichtung sichtbar sind.
- Rechteckige Wegprüfung in lokalen Koordinaten gegen Wände, Maschinen und belegte Flächen. Fußweg mit 0,48 m, Hubwagen mit 1,37 m Zuschlag je Seite. Übergabepunkt westlich des Lagers zu allen Hallen. Der große Lkw fährt auf gerader Achse mit 3,06 m reservierter Breite bis 50 mm vor das Dock. Ein zusätzliches Vordringen um 100 mm wurde als Kollision erkannt. Statische Wege berücksichtigen keine anderen Fahrzeuge. Wendemanöver und Übergänge ins Lagerinnere bleiben offen.


Quellprüfung und GLB-Rückimport der drei Ausbaustände zusammen mit 283 Meshes und 79.596 Dreiecken. Maximal 0 mm Eckpunktabweichung. Die 100 × 90 m sind eine Annahme für den nächsten Geländeversuch und keine endgültige Kartengröße.


# WM-01 · Stadtrand

> **Stand 28.12.2026:** Grundlage der heutigen Karte, eingebaut mit [WM-02](../../docs/evidence/WM02.md). Häuser, Läden, Natur, Laternen und Höfe sind inzwischen durch Pakete aus [opus](../opus/README.md) ersetzt. `network.json` und `Werkstueck.blend` sind Eingaben für viele Skripte dort. Die Befehle unten gelten für Blender 5.1, mit 5.2 nicht geprüft.

[Blender-Szene](Werkstueck.blend) · [Karte](views/Valley.png) · [Gesamtplan](views/Plan.png) · [Skyline](views/Skyline.png) · [Prüfung](../../docs/evidence/WM01.md)

Blender 5.1.1, metrisch, +Z oben und +Y nach Norden. Weltursprung (0, 0, 0) im Ortskern. Alle GLBs verwenden dieselbe Welttransformation. Die vier Umgebungspakete WM01_NE, NW, SE und SW enthalten Gelände, Straßen, Hofbeläge und Nachbarschaft. WM01_West, Heide, Hang, Au, Muehle, Sued, Market und Dealer ergänzen die Gebäude samt Einrichtung. In Studio keine automatische Zentrierung pro Datei übernehmen. Die Objektgrenzen im [Manifest](manifest.json) sind in Blender-Weltmetern angegeben. Maßstab 0,28 m je Stud. Erst beim Import die Achsenumrechnung und gemeinsame Lage kontrollieren.

[Netz und Anschlüsse](network.json) enthält die Straßenmittellinien, Grundstücksmitten mit Drehung in Grad, Torpunkte, Auflageplätze und 49 Kandidaten für Rettungspunkte. Die Richtungswinkel der Rettungspunkte sind im Bogenmaß. Vor Benutzung in Studio Freiraum prüfen. Die Höfe haben lokale Koordinaten um ihre Mitte. Das Tor der Einfahrt liegt bei (24, −45), das Hallentor bei (−12, −11). Reserve-Gruppen vor dem Ausbau ausblenden. Roof, Paint und Sign trennen Dach, Markenflächen und Beschilderung. Glasfarbe, Naturtöne und Metall sind Materialwerte, die Wiesen nutzen zusätzlich Vertexfarben. Die Skyline ist Fernkulisse. Die Straßenflächen sind sichtbare Geometrie, die Kollisionsauslegung erfolgt in WM-02.

## Erneut bauen

Aus diesem Ordner mit Python 3.11 und Shapely 2.1.2, NumPy 2.4.6, SciPy 1.17.1 und OSQP 1.1.3. Beide Python-Schritte zur Geländeherstellung in derselben Umgebung starten. Der Zwischenspeicher wm01.json liegt im temporären Verzeichnis. Die Quelldateien für Säge und Quad bleiben im benachbarten art-study-Ordner.

```powershell
python layout.py
python grade.py
python check.py
$blender = 'C:/Program Files/Blender Foundation/Blender 5.1/blender.exe'
& $blender -b --factory-startup --python-exit-code 1 -P build.py
& $blender -b Werkstueck.blend --python-exit-code 1 -P render.py -- Skyline Valley Ride Street West Plan Workshop Center Commerce Showroom
& $blender -b Werkstueck.blend --python-exit-code 1 -P export.py
```

Der letzte Schritt schreibt die zwölf WM01-Dateien nach ~/RobloxUploads und importiert jede davon zur Prüfung in eine leere Hintergrundszene. Kein Upload. Vorhandene gleichnamige Ausgaben werden beim Neubau ersetzt.

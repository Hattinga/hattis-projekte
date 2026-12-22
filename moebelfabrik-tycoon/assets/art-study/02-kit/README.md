# AS-02 · Material- und Formbaukasten

17.12.2026 · Blender 5.1.1 · Variante B aus AS-01. Lokale Referenz für AS-03 bis AS-05.

![Blau, Violett und Cyan](Vergleich.jpg)

[Blender-Bibliothek](Kit.blend) · [Detail der Scheibe und Signale](Detail.png) · [Maße und Ursprünge](measurements.json)

| Firmenfarbe | Ansicht | Export |
|---|---|---|
| Blau #3855FA, Vorgabe B | [Bild](Blue.png) | [GLB](Blue.glb) |
| Violett #913CDE, Probe | [Bild](Violet.png) | [GLB](Violet.glb) |
| Cyan #009ACC, Probe | [Bild](Cyan.png) | [GLB](Cyan.glb) |

## Verwendung

In Blender über Datei → Anfügen aus Kit.blend die benötigten Collections mit Präfix Kit_ oder einzelne Materialien übernehmen. 11 Collections und 13 Materialien sind als Assets markiert. Alle vier Texturen sind eingebettet. Holz folgt der längsten Bauteilachse. UV-Wiederholung je Meter bei 512 Pixeln. Bei mehreren Firmen das Material Brand je Firma duplizieren und nur dem jeweiligen Livery-Mesh zuweisen.

Meter, Z nach oben, Bedienseite −Y. Weltursprung mittig unter der Betonplatte. Maße als Breite × Tiefe × Höhe. Gruppenursprünge und Außenmaße stehen in der JSON-Datei. Der Träger hat einen eigenen Bezugspunkt an der Führungsebene in X und auf der Werkplatte in Z. Die Lichtmodule haben ihren Ursprung mittig an der rückseitigen Kontaktfläche.

| Gruppe | Bauregel |
|---|---|
| Plinth | Beton 2,69 × 1,90 × 0,13 m mit 10 mm breiter Mittelfuge und 12 mm Rücksprung in der Höhe |
| Frame | Dunkle Stahlprofile 120 × 120 mm, helle Fronten, verstellbare Füße. Auflage bei Z 0,97 m |
| Bed | Sechs Eichenlamellen, dunkle Abschlusskante und Metallleiste. 2,06 × 1,10 × 0,092 m |
| Cabin und Carrier | Helle Seitenpaneele, dunkle Profile, getrennter Werkzeugträger auf zwei Schienen |
| Shield | Eigene Schutzscheibe mit Griff und diagonaler Warnmarkierung. Alpha von 0,32 auf 0,15 reduziert, damit der Werkzeugkopf sichtbar bleibt |
| Livery | Austauschbare Frontstreifen, Seitenblenden und obere Blende nutzen ausschließlich Brand |
| Beacon, Stop, Wait, Run | Neutraler Träger. Oben rotes Quadrat, mittig gelber Balken, unten grüner Kreis. Alle drei Formen sind für den Vergleich gleichzeitig sichtbar |

## Prüfung

Mit Blender im Suchpfad im Paketordner ausführen. Der Generator ersetzt die eigenen Quellen, Einzelbilder, Exporte und Messwerte.

~~~sh
blender -b --factory-startup --python-exit-code 1 -P kit.py
python verify.py
magick montage Blue.png Violet.png Cyan.png -tile 3x1 -geometry 720x600+2+0 -background white Vergleich.jpg
~~~

- Pro Variante 28 Meshes und 24.900 Dreiecke. Konsistente Kantenorientierung und positives Volumen vor dem Export. Größte beidseitige Eckpunktdistanz je Mesh im Weltkoordinatensystem nach Rückimport 0,000 mm bei 1 mm Toleranz.
- Identische GLB-Binärblöcke und identische JSON-Daten nach Ausklammern des Farbwerts von Brand. UVs, Normalen, eingebettete Texturen und Materialzuordnung geprüft. Gegenprobe mit Brand auf der grünen Leuchte wurde abgewiesen.
- Drei Ansichten mit identischer Kamera und Beleuchtung sowie Detailaufnahme gesichtet. Bibliothek separat geöffnet und Asset-Zahlen sowie eingebettete Bilder geprüft.

Die Maschine dient als Materialmuster. Werkzeugbewegung, Bedienposen, Kollisionshüllen, Leistung und Darstellung in Studio sind damit nicht geprüft. Die zusätzliche Farbwahl ist eine Vergleichsprobe. Blau bleibt Standard.


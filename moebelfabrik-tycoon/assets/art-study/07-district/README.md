# AS-07 · Gewerbegebiet

17.12.2026 · [Blender](District.blend) · [GLB](District.glb) · [Messwerte](District.json) · [Augenhöhe](Eye.png) · [Quad](QuadRoad.png)

| Vier Grundstücke | Sechs Grundstücke |
|---|---|
| ![Vier](FourLots.png) | ![Sechs](SixLots.png) |

Blender 5.1.1 im Paketordner mit `blender -b --factory-startup --python-exit-code 1 -P build.py`. Material- und Exportfunktionen aus AS-03. Landschaftsmitten bei X −360 und +360 m, Nordrichtung +Y. Hänge und Grünzüge als geschlossenes Geländemesh. Hauptstraße 10 m breit. Die 28 m lange Rampe steigt 1,4 m an und endet vor der ebenen Kreuzung. Gehweg 1,50 m, 120 mm über Fahrbahn. Kurvenradius 5 m mit 16 Segmenten je Viertelkreis. Die Baumgruppen, Hallen und Nachbarbetriebe dienen dem Größenvergleich.

Das 100 × 90 m große Grundstück entspricht AS-06. Drei Orientierungen im Sechservergleich. Grundstücke paarweise auf Überschneidungen und Abstand zu Straßen geprüft. Den südöstlichen Platz nach Süden verschoben, damit seine Nordkante Abstand zur Hauptstraße hält. Absenkungen an der Seitenstraße übernehmen die um 90° gedrehte Einfahrt bei lokal +24 m. Die vier Grundstücke am Hauptast bleiben im Sechservergleich erhalten. Die zwei zusätzlichen Grundstücke nutzen den Querast. Beide Layouts sind Flächenstudien. Fahrzeiten zu Handel und Baumarkt, Begegnungsverkehr, Straßennetz außerhalb des Ausschnitts und Geräteleistung sind offen.


Bei der Sichtprüfung zeigten zwei östliche Zufahrten vom Querast weg. Die Drehung ist jetzt 270° gegen den Uhrzeigersinn und der Straßenanschluss liegt westlich der Grundstücke. Die getrennte Prüfung mit `python verify.py` liest die GLB-Geometrie. Sechs Flächen zu je 9.000 m², alle 15 Grundstückspaare und sechs direkte Anschlüsse zwischen Grundstück und Fahrbahn bestanden. Beide Vergleichsszenen zusammen umfassen 84 Meshes und 168.544 Dreiecke, maximal 0 mm Eckpunktabweichung beim Rückimport. Kamerahöhen über Asphalt 1,66 m zu Fuß und 1,30 m auf dem Quad.


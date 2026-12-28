# AS-08 · Stilprüfung für Werkstück

> **Stand 28.12.2026:** Von Jonas am 17.12.2026 freigegeben, siehe [ART](../../../docs/design/ART.md).

[Galerie öffnen](Vergleich.html) · [Blender](Review.blend) · [GLB](Review.glb) · [Messwerte](Review.json) · [Material- und Geometrieprüfung](audit.json)

| Start | Handbetrieb | Industrie |
|---|---|---|
| [![Start](StartView.png)](StartView.png) | [![Handbetrieb](ManualView.png)](ManualView.png) | [![Industrie](IndustrialView.png)](IndustrialView.png) |

[Montage](Machine.png) · [Werkstücke](Product.png) · [Quad](Vehicle.png) · [Graustufen](Monochrome.png) · [Grundstück](../06-campus/README.md) · [Umgebung](../07-district/README.md)

17.12.2026 · Darstellung der gewählten Variante B in einem 26 × 15 m großen Ausschnitt. Drei identische Blickwinkel über den Hallenmitten bei X −52, 0 und +52 m. Ursprung auf Bodenniveau. Die Bilder zeigen jeweils einen Ausschnitt der Produktion. Der vollständige Ausbau mit allen Hallen steht in AS-06. Das Quad dient als Größenvergleich. Für den Ausschnitt sind die Bedienwege offen gehalten, es gibt keine modellierte Spielfigur.

Die Szenen verwenden die Quellen von AS-03, AS-05 und AS-06 sowie deren gemeinsame Materialfunktionen. Mit Blender 5.1.1 im Paketordner `blender -b --factory-startup --python-exit-code 1 -P build.py` ausführen. Für die Messung aller 13 GLBs folgt `python audit.py` mit NumPy. Die Prüfung umfasst UVs, Normalenattribute, Dreiecke und eingebettete Texturgrößen. Für die Dichte wird die Quadratwurzel aus gesamter UV-Fläche durch gesamte geometrische Fläche der texturierten Dreiecke mit 512 multipliziert.

Alle drei Ausschnitte und die Produktreihe zusammen haben 576 Meshes und 355.364 Dreiecke. Maximal 0 mm Eckpunktabweichung beim Rückimport. Die Ausbaustände sind im Graubild an Gehäusen, Motoren und Band erkennbar. Zuschnitt und Schliff unterscheiden sich vor allem durch die Schalen. Den Formunterschied für die Serie verstärken. Die abschließende Entscheidung von Jonas und die spätere Prüfung in Studio stehen aus.


[Rohrbrücke](Bridge.png) · [Maschinenfilm](../03-line/Maschinen.mp4) · [Quad](../05-fleet/ATV.png)

Review.blend enthält zusätzlich zu den fünf Werkzeugen die Lüfter, Bandantriebe und den Kartonvorschub auf der hinteren Maschinenstraße. Review.glb zeigt die statische Referenz. Die Animation der fünf vorderen Stationen steht als Motion.glb im Linienpaket zur Verfügung. Die Bandbewegung in der Vergleichsszene ist eine kurze Vorschau ohne Kreislauf der Kartons.

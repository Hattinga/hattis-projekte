# AS · Gestaltungsmeilenstein in Blender

17.12.2026 · Erster Meilenstein des [Masterplans](../../UMSETZUNGSPLAN.md). **AS-08 ist freigegeben. Weiter mit IN-01.** Der Lead koordiniert die Abnahme, der Blender-Modeler erstellt die Modelle. Die [Art Direction](../design/ART.md) liefert Maßstab und technische Vorgaben.

## Was am Ende auf dem Tisch liegt

Drei Ansichten derselben Firma aus identischer Perspektive zeigen den Wandel vom leeren Hof mit einer Werkbank über die erste manuelle Hockerlinie bis zum industriellen Betrieb. Ein Ausschnitt der Zufahrt reicht bis über die erste Kreuzung. Man erkennt am Bild, was produziert wird, wo die Ware liegt, wie sich die nächste Maschinenstufe unterscheidet und wie groß die Fabrik später werden kann.

Der gesamte Meilenstein bleibt in Blender. Zulässig sind Modellierung, Materialien, Modellgeneratoren, bewegliche Baugruppen, Posen, Beleuchtung der Prüfszenen, lokale Exporte, Rückimporte und Belegbilder. Gameplay, Spiel-UI, Wirtschaftscode, Studio-Änderungen, Uploads und Veröffentlichung warten. Bestehende Modelle sind Vergleichsmaterial. Die komplette Serienfertigung beginnt erst nach der Stilentscheidung.

## Gestaltungshypothese zum Prüfen

- **Ort.** Modernes Gewerbegebiet am Stadtrand. Staffelung aus Hof, Nachbarbetrieben, Grünzügen und Hügeln. Beladung und Tore bleiben aus der Fahrerperspektive erkennbar. Straßen folgen dem Gelände.
- **Form.** Die Handwerkstatt zeigt Holzverbindungen, zugängliche Werkzeuge und einzelne Ablagen. Industrielle Stufen erhalten kräftigere Rahmen, gekapselte Antriebe, Schutzhauben, breitere Zuführungen und klar ablesbare Wartungsseiten. Jede Stufe muss auch in Graustufen unterscheidbar sein.
- **Farbe.** Als erste Variante warme Holzflächen, heller Beton und dunkler petrolfarbener Stahl. Die zweite Variante kombiniert hellere Fassaden mit dunkleren Tragwerken und kräftigeren Firmenfarben. Firmenfarbe nur auf austauschbaren Flächen. Rot, Gelb und Grün an Maschinen bleiben Statussignale. Form und Position ergänzen Farbe.
- **Maß.** Meter als Quellmaß, 0,28 m pro Stud als bisheriger Projektmaßstab. Avatar, Griffhöhe, Sicht auf das Werkstück, Palettengabel und Wendeflächen gemeinsam prüfen. Die bestehende Halle mit 18 × 10 m ist Vergleichsgröße. Der künftige Grundriss muss mit vier Linien funktionieren.
- **Lesbarkeit.** Holz, Bausatz, Rohmöbel, lackierte und verpackte Ware müssen aus Spielentfernung unterscheidbar sein. Regalböden bleiben sichtbar, wenn Ware entnommen wird. Ein Frontetikett darf die Form unterstützen. Keine eingebrannten sprachabhängigen Texte oder festen Firmennamen.

## Aufgaben und Abnahme

Alle Ausgaben liegen unter `assets/art-study/`. Je Paket eine bearbeitbare Quelle, wiederverwendbare Materialien, ein lokaler GLB-Export und ein kurzes Prüfblatt mit Maßen, Ursprung, Varianten und offenen Punkten. Der Lead bearbeitet die Checkliste und [STATUS](../workflow/STATUS.md).

| ID | Zuständigkeit und Pfad | Ergebnis und konkrete Prüfung |
|---|---|---|
| AS-01 | Blender-Modeler · `01-style/` | Zwei Gestaltungsvorschläge für dieselbe Szene aus Werkbank, Holzpaket, Hocker, Regalfeld, Fassadenstück und Größenfigur. Gleiches Licht, gleiche Brennweite, gleiche Position. Je Variante Nahaufnahme, Spielabstand und Übersicht. Auswahl und Korrekturen in ART festhalten. |
| AS-02 | Blender-Modeler · `02-kit/` | Aus der bevorzugten Variante einen Baukasten für Stahlprofile, Holz, Beton, Glas, Kanten, Fugen, Warnmarkierungen und Markenflächen erstellen. Drei Firmenfarben auf identischen Modellen prüfen. Ein Bauteil trägt nie gleichzeitig Firmenfarbe und Ampelfunktion. |
| AS-03 | Blender-Modeler · `03-line/` | Hockerlinie mit Zuschnitt, Schleifen, Montage, Lack und Verpackung. Eine Werkbank als vollständige Aufwertungsreihe von Handsäge bis Industriemaschine. Bei allen fünf Stationen mindestens Einstieg und deutliche Ausbaustufe zeigen. Je drei sichtbare Ausgangsplätze am Anfang. Materialvorrat, Handgriffe, Werkzeugachsen und Werkstück aufeinander abstimmen. |
| AS-04 | Blender-Modeler · `04-stock/` | Kleine und große Pakete, Schrauben, Lack, universelles Verpackungsmaterial, alle fünf Hockerzustände, Stuhl, flacher Schrankkarton und foliertes Sofa. Regal leer, halb voll und voll. Palette mit zwölf großen Paketen, gemischte Fertigwarenpalette und leere Europalette. Echte Auflageflächen und freie Greifwege prüfen. |
| AS-05 | Blender-Modeler · `05-fleet/` | Detailmodelle von Quad, Handhubwagen und elektrischem Hochhubwagen mit Fahrerplattform. Größenmodelle für Pickup, Van, beide Lkw, Gabelstapler und ein Dock. Zwei kleine Pakete oder ein großes aufs Quad, eine Palette in den kleinen und drei in den großen Lkw. Gabelaufnahme und Entladeweg prüfen. |
| AS-06 | Blender-Modeler · `06-campus/` | Gleiches Grundstück in drei Ausbauständen. Starterhalle mit zwei manuellen und zwei automatischen Linien, drei Erweiterungshallen mit je zwei automatischen Linien, Lager, Büro, Möbelmarkt, Fahrzeugplätze und Dock als zusammenhängender Lageplan. Eine beispielhafte Maschinenstraße mit drei sichtbar getrennten Upgradearten. Wege für Figuren, Hubwagen und Lkw ohne Überschneidungen an festen Einbauten nachweisen. |
| AS-07 | Blender-Modeler · `07-district/` | Ausfahrt bis zur ersten Kreuzung mit vollständig modelliertem Gelände, Böschung, Grünstreifen, Bäumen, Nachbarbetrieb und Straße. Übergänge in Augenhöhe und aus dem Quad prüfen. Landschaftsmodell mit vier und sechs gleichen, unterschiedlich orientierten Grundstücken vergleichen. Kein symmetrischer Ring. |
| AS-08 | Lead mit Blender-Modeler · `08-review/` | Start, Handbetrieb und Industrieausbau nebeneinander, dazu Fahrzeugansicht, Werkstückdetails und ein Bild ohne Farbe. Den gewählten Stil, verworfene Varianten, Maßblatt, Teile- und Dreieckszahlen, Texturdichte und Nacharbeit je Assetfamilie in ART dokumentieren. Jonas bestätigt den Stil vor der Serienfertigung. |

### Reihenfolge und Freigabe

- [x] AS-01 · Variantenvergleich und Stilwahl – [B, rechts](../design/ART.md) am 17.12.2026 gewählt
- [x] AS-02 · [Material- und Formbaukasten](../../assets/art-study/02-kit/README.md) am 17.12.2026 geprüft
- [x] AS-03 · [Prüfblatt](../../assets/art-study/03-line/README.md) · Manuelle Fertigung
- [x] AS-04 · [Prüfblatt](../../assets/art-study/04-stock/README.md) · Waren und sichtbares Lager
- [x] AS-05 · [Prüfblatt](../../assets/art-study/05-fleet/README.md) · Transport und Größenvergleich
- [x] AS-06 · [Prüfblatt](../../assets/art-study/06-campus/README.md) · Ausbau und Platzbedarf
- [x] AS-07 · [Prüfblatt](../../assets/art-study/07-district/README.md) · Gewerbegebiet und Natur
- [x] AS-08 · [Überarbeitete Referenz](../../assets/art-study/08-review/README.md) am 17.12.2026 durch Jonas freigegeben

AS-03 bis AS-05 nutzen dieselbe freigegebene Materialbibliothek und getrennte Quellen. AS-06 übernimmt deren Maße. AS-07 prüft die Fläche des fertigen Grundstücks. Wenn die größte Fahrzeugkombination nicht rangieren kann oder ein Produkt nur am Text zu erkennen ist, geht das betroffene Modell zurück in die Bearbeitung.

### Technische Prüfliste

Geschlossene Körper, konsistente Normalen, sinnvolle Fasen, saubere UVs, keine sichtbaren Spalten, Durchdringungen oder flimmernden Doppelflächen. Statische Teile nach Material bündeln, bewegliche Teile, Waren, Ausbaustufen und Farbflächen getrennt halten. Für Spielanimationen Handpositionen und Werkzeugwege als Posen prüfen. Beim GLB-Rückimport maximal 1 mm Geometrieabweichung. Keine Performancefreigabe allein anhand von Blender-Zahlen. Studio-Import, echte Spielkamera und Geräteprofil folgen im nächsten Meilenstein.

### Bestehende Referenzen

[West02](../../assets/workshop/ma04/west02/README.md) für Silhouette und zerlegbaren Ausbau, [HQ-Serie](../../assets/hq/README.md) für Werkzeuge und Waren, [Straßen](../../assets/streets/README.md) für die Maßübergabe. Der bisherige Prototyp bleibt während AS unberührt.

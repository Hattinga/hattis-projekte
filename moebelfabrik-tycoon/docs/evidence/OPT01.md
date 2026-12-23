# OPT-01 · Schatten und Startzeit

23.12.2026, privater Place 79033653140107, Version 286. Gemessen in Studio auf einem PC. Auftrag: [OPT-01](../plan/OPT-01.md).

## Schatten

Größter Posten beim Zeichnen einer vollen Fabrik waren Schatten. Maschinen, Waren, Personal und Innenausbau werfen jetzt keine mehr. Hallen, Villa und Außenanlagen behalten sie.

| Ansicht | Dreiecke / Zeichenaufrufe vorher | nach Maschinen, Waren und Personal | nach Innenausbau |
|---|---|---|---|
| Halle 1 | 838.000 / 1.530 | 193.000 / 438 | 85.000 / 146 |
| Halle 4 | 938.000 / 1.624 | 347.000 / 783 | 253.000 / 446 |
| Stadt | 672.000 / 1.333 | 306.000 / 672 | 192.000 / 327 |

Die Bilder sehen gleich aus. Die letzte Spalte stammt aus einer anderen Sitzung und ist nur ein Anhalt: Einige Ansichten zeichneten dort gar keine Schatten, Studio hatte wohl die Qualität gesenkt.

## Startzeit

Vom ersten eigenen Skript bis zum Ende des Ladebildschirms, ohne Überspringen.

| Profil | spielbar | letztes Objekt |
|---|---|---|
| Volle Fabrik, 1. Start | 6,7 s | 11,5 s |
| Volle Fabrik, 2. Start | 5,4 s | 10,7 s |
| Neues Profil | 4,8 s | 4,8 s |

Nur ein bis zwei Starts je Profil und in Studio, wo der Cache schon gefüllt war. Der Plan verlangt fünf Kalt- und Warmstarts.

## Speicher

Rund 25.000 Objekte, Skripte 2,9 MB im Client und 3,5 MB im Server, keine verwaisten Objekte gefunden.

**Kein Wachstum in 13 Minuten** mit voller Fabrik, einem Client und laufender Produktion (Version 295). Server-Skriptspeicher zwischen 9,4 und 13,8 MB, am Ende 9,4 MB. Objekte in der Welt 32.587 am Anfang und 32.496 am Ende. 59 bis 60 Schritte je Sekunde. Der Gesamtspeicher enthält Studio selbst und ist deshalb nicht verwertbar.

## Offen

- Bildzeiten und Start auf einem echten schwächeren Handy.
- Sechs belegte Höfe gleichzeitig.
- Speicher bei wiederholtem Beitritt, Hofwechsel und Fahrzeugbergung über längere Zeit.

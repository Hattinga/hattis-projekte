# F8 · Neuer Hof als großes Firmengelände, Variante C

Auftrag von Jonas am 26.12.2026: Der Hof soll wie ein riesiges Firmengelände aussehen. „Da wo rot ist muss mehr Platz, ich will, dass man theoretisch überall mit Lkw hinkommt, und mach so Art Straße auf Plot.“

**Status: am 26.12.2026 eingebaut**, Ergebnis im [Beleg](../evidence/F8.md). Maße in Metern im Hof, x nach Osten, y nach Norden, 0/0 ist die alte Hofmitte.

![Variante C von schräg oben, einfache Blöcke](f8-hof/schraeg.png)

## Kurz gesagt

- Der Hof wächst von 100 × 90 auf **100 × 112 m**. Die Breite bleibt.
- **Nur zwei Gruppen rücken nach Norden**: Halle 2 und 3 um 9 m, Halle 4 um 5 m. Halle 1, Lager und Möbelmarkt bleiben stehen.
- Alle Gassen werden Straßen mit Asphalt, Linien, Bordstein, Zebrastreifen und Pfeilen.
- Gerechnet: **160 von 160 Fahrten durch die Gassen ohne Zurücksetzen**, für alle fünf Fahrzeuge, in beide Richtungen und mit Abbiegen nach beiden Seiten. Alle bleiben ganz auf dem Asphalt.
- Von den 25 üblichen Fahrten brauchen heute 10 Zurücksetzen, in Variante C keine.

Grüne Kreise sind Kaufknöpfe, Gelb sind Staplerwege, Pink die Kunden.
![Heute und Variante C im gleichen Maßstab](f8-hof/plan-vergleich.png)

## Die vier roten Stellen

| Stelle | Heute zwischen den Wänden | Variante C, Fahrbahn frei |
|---|---|---|
| Halle 3 und Halle 1 | 3,9 m | **10,1 m** |
| Halle 2 und Halle 4 | 6,8 m | **8,0 m** |
| Halle 4 und Lager | 5,8 m | **7,8 m** |
| Vor Halle 1 | 12,9 m mit Quad und Knöpfen darin | **9,9 m** ohne Hindernisse, vor dem Fuhrpark 19 m bis zu den Fahrzeugen |

Poller und Hallentore liegen auf einem 2,2 bis 2,5 m breiten Gehweg, nicht mehr in der Fahrbahn. Silo, Filter und Container stehen jetzt neben dem Möbelmarkt.

![Sattelzug und Lkw in allen Querstraßen](f8-hof/gassen.png)

## Gruppe → Versatz

| Gruppe | Versatz in y | Was mitgeht |
|---|---|---|
| Halle 1, Lager mit Docks, Möbelmarkt | **0** | – |
| Halle 2 und 3 | **+9** | Linien Closet, Sofa, Vitrine, Palettierer, Holzregal, Hallenregale A und B, Träger, Knöpfe, Ladeplatz des Sattelzugs |
| Halle 4 | **+5** | Linien Bed, Dresser, Hallenregal C, Träger, Knöpfe |

Im Code: `V.lines` Closet {43; 32,2}, Sofa {0; 32,2}, Vitrine {0; 23,4}, Bed {43; 1,2}, Dresser {43; −7,6}. `V.hall4` wird {43; −31}.

## Neue Plätze

| Was | Heute | Variante C |
|---|---|---|
| Quad | −19 / −15 | −19,3 / −12,3, Blick nach Osten |
| Pickup | −30,5 / −37,9 | −28,4 / −36 |
| Van | −24,5 / −37,4 | −23,9 / −36 |
| Lkw | −0,6 / 0,5 | −19,4 / −35,5 |
| Sattelzug (Mitte Anhänger) | 45,1 / 21 | 46,4 / 30 |
| Abhol-Lkw | 44 / −25,5 | 46,4 / −26 |
| Stapler an Halle 2 | 43,2 / 36 | 39 / 36,2, Gabel zur Halle |
| Statue | −38 / −22,6 | −36,6 / −28 |
| Werkstor, 8 m breit | x 20 bis 28, y −45 | x 20 bis 28, **y −55** |
| Nordzaun | y 45 | **y 57** |
| Pförtner / Schranke | – | 15,6 / −52,4 und 19,3 / −53,4 |
| Silo, Filter, Container | – | −15,6 / −28, −32,2 und −38,6 |
| 5 Autos Mitarbeiter / 4 Kunden | – | x −36,6, y −43,2 bis −32,4 / y −42,7, x −12,6 bis 0,6 |

**Knöpfe**, die nicht nur mit ihrer Gruppe wandern: Base −24/−12,3 · Front −26,5/−12,3 · FrontGlass −33/−12,3 · Safety −7,9/−12,3 · Lines −11/−28 · Plants −38,3/−26,4 · Statue −34,6/−28 · Pickup −28,4/−31,5 · Van −23,9/−31,5 · Truck −19,4/−30,8 · H2Base 20/26,8 · H3Base −23/26,8 · H4Base 20/−4,3 · ZBase 20/−15 · KBase −6/−28 · WoodRack 38,85/32,5 · TruckBig 37,9/29,3 · Lift 38,75/34,2 · DriverTruck 46,4/−31,6. In den vier Querstraßen liegt kein Knopf mehr. Einige flache Knöpfe an Mittelgasse, Ostspur, Docks und Fuhrpark bleiben auf Asphalt.

## Straßennetz als Daten

[strassennetz.json](f8-hof/strassennetz.json) enthält Achsen, Breiten, Gehweginseln mit Eckradien (0,5 bis 5 m), Zebrastreifen, Haltelinien, Pfeile, Mittelstriche und Parkplätze. Modellbau und Code nehmen dieselben Zahlen. Der Bordstein ist nur 3 cm hoch, damit nichts springt.

## Fahrten
Zahl = Zurücksetzen. Fast alle Fahrten gehen mit 70 % Einschlag, beim Wenden und an engen Ecken bis 85 %. Der Lkw wendet dabei um das Lager herum (139 m), im Lkw-Hof direkt ist es mit echter Physik zu knapp. Steht der Sattelzug an Dock 2 mit Blick nach Westen neben einem Lieferwagen, setzt er einmal zurück.

| Fahrt (Quad überall 0) | Heute | C |
|---|---|---|
| Pickup: Platz / Tor / wenden | 1 / 0 / 2 | **0** |
| Van: Platz / Tor / wenden / Paletten / zurück | 0 / 0 / 0 / 1 / 0 | **0** |
| Lkw: Platz / Tor / wenden / Paletten / zurück | 1 / 1 / 2 / 1 / 1 | **0** |
| Sattelzug: Platz / Tor / wenden | 0 / 1 / 0 | **0** |
| Sattelzug: beide Docks rein, Nachbar frei und belegt | 0 | **0** |
| Sattelzug: Dock 1 / Dock 2 raus, Nachbar belegt | 0 / 1 | **0** |
| Werksstraße ganz herum, 5 Fahrzeuge, beide Richtungen | – | **0** |
| Vier Querstraßen, 5 Fahrzeuge, je 8 Wege | – | **0 von 160** |

- Abstand zum Bordstein in den Querstraßen: meist 0,7 bis 0,9 m, beim Lkw an Halle 4 noch 0,5 m.
- Engste Stelle überhaupt: 0,35 m beim Sattelzug hinter den Hallen und beim Lkw auf dem Ring.
- Auch mit weniger Hallen (Lauf 0 bis 4) klappt jede Fahrt. Neue Parkplätze, Stapler- und Kundenwege haben keine Konflikte.
- **Kleinste Tiefe: 108 m.** Dann bleiben nur 0,3 m zum Bordstein und der Lkw braucht vollen Einschlag. Darum 112 m.
- **Nicht gerechnet:** Tempo, Federung, Rutschen und Touch. Das prüft der Fahrtest.

## Passt es auf alle sechs Höfe?

Ja, keine Ortsstraße muss weichen. Der Mittelpunkt des Hofs rückt nach Norden, in Sued nach Süden.

| Hof | Mittelpunkt | neu in der Welt (x / y) | Süden / Norden | Was weichen muss | Höhe im neuen Streifen | Zufahrt |
|---|---|---|---|---|---|---|
| West | +10 | −178,92 / 123,78 | 0 / 22 | Villa 1,6 m nach Osten | 0 bis 1,9 | 33 |
| Heide | +1 | −32,31 / 205,95 | 9 / 13 | Kartenrand im Norden | −1,4 bis 1,4 | 28 |
| Hang | +10 | 149,3 / 159,48 | 0 / 22 | nichts | 0 bis 2,0 | 47 |
| Au | +10 | −301 / −170,83 | 0 / 22 | Villa 11,1 m nach Norden | −1,9 bis 2,1 | 38 |
| Muehle | +10 | −47,59 / −151,66 | 0 / 22 | nichts | −2,3 bis 0 | 32 |
| Sued | −4 | 218,17 / −81,83 | 14 / 8 | Haus 82 und Haus 30 | −0,7 bis 2,0 | 10 |

`V.villa` gleicht die Verschiebung aus: West 63,6/54,3 · Heide 89,3/60,4 · Hang 82/43,6 · Au 28,7/75,6 · Muehle −128,7/−1 · Sued −48,4/141,9.

In Sued bleiben nur 10 m bis zur Straßenmitte. Gerechnet kommen dort alle fünf Fahrzeuge ohne Zurücksetzen raus und rein, wenn die Einmündung auf 12 m aufgeweitet wird.

### Welt-Objekte neben dem Hof

Meshes, die den neuen Streifen berühren. Geprüft über die Hüllkästen, also eher zu viele als zu wenige.

| Hof | Boden | Natur | Bäume | Straße und Laternen (`OPS_…`) | Sonst |
|---|---|---|---|---|---|
| West | 3 | 18 | 9 | – | `F1H_Fence_NW`, `F1H_RoadC` |
| Heide | 5 | 22 | 6 | 8 in 04_05 und 05_05 | `F1H_Edge_Na`, `F1H_Edge_Nb`, `F1H_Land_23`, Wald dahinter |
| Hang | 6 | 20 | 4 | 14 in 05_04 | `F1H_Edge_Nb`, `F1H_Land_33` |
| Au | 4 | 15 | 10 | 3 in 03_03 | `F1H_Land_11`, Flussufer |
| Muehle | 3 | 15 | 6 | 4 in 05_03 | 3 Meshes `Life_04_03` |
| Sued | 5 | 19 | 5 | 15 in 06_02 und 06_03 | Häuser in `HousesE_06_02` und `06_03`, `F1H_Land_31` |

Die Häuser sind je Kartenfeld zusammengefasst, für Sued müssen diese Felder neu exportiert werden. In `WMGround` brauchen alle sechs Höfe neue ebene Fahrflächen und Böschungen. Wegweiser aus `f5-signs` sind nicht betroffen. Die Torpunkte des Straßennetzes wandern in Heide 9 m und in Sued 14 m.

## Was sich im Code ändert

| Datei | Änderung |
|---|---|
| `wm02-quad.luau` | `V.lines`, `V.hall4`, `V.park`, `V.villa`, Statue. Verschiebung +9 für `H2*`, `H3*`, Palettierer, Holzregal, Hallenregale. `V.docks` bleibt |
| `wm02-game.server.luau` | Knöpfe und Körper der zwei Gruppen, Zaun, Tor, Hecken, Laternen, Firmenschild. Radstopper weg |
| `wm02-crew.luau` | feste Werte für die Hallen hinten: 24,1 · 25,9 · 27 · 28,4 je +9 |
| `wm02-lift.luau` | Stellplatz des Staplers, Bereich in `busy` (Halle 4) +5. Wege bei x 1,5, 40,9 und 42,1 bleiben |
| `wm02-visitors.luau` | Kunden starten am Auto (−7,9 / −44,6), `PARK` und Weg des Abhol-Lkw. Lieferwagen startet in Sued näher am Tor |
| `op01-motion.client.luau` | eigene Kopie der Linien-Versätze in Zeile 127. Dazu Torpunkte im Straßennetz und feste Koordinaten in Tests |

**Alte Spielstände:** In den Speicherdateien fand sich keine gespeicherte Position, Käufe behalten ihre Namen. Der Test mit altem Stand und 40 Sekunden Stillstand bleibt Pflicht.

**Start nicht leer:** Straßen und Gehwege liegen ab `Yard`. Auf leeren Hallenplätzen stehen Holzstapel und Container, am Möbelmarkt ein Baubüro, bis das jeweilige Gebäude gekauft ist. `OPSite` steht teils auf der neuen Straße und muss auf die Hallenplätze.

**Kosten für schwache Handys (geschätzt):** rund 25 zusätzliche Meshes und 8.000 Dreiecke je Hof, grob 6 % mehr. Nötig sind einfache Autos mit etwa 300 Dreiecken.

## Schritte

1. **Fahrtest** mit echter Physik auf einer Probefläche. Erst wenn er besteht, geht es weiter.
2. Boden, Bäume, Villen und Häuser je Hof.
3. Mittelpunkte, Zaun, Tor und Zufahrten. Prüfen: Einfahrt an allen sechs Höfen, Navigation, alter Stand.
4. Halle 2 und 3 um 9 m, danach Halle 4 um 5 m. Prüfen: Linien, Träger, Stapler, Käufe.
5. Parkplätze, Knöpfe, Kunden und Abhol-Lkw.
6. Straßen und Gehwege aus den Daten, dann Pförtner, Silo, Autos und Stapel je Stufe.
7. Gesamtprüfung: Endausbau auf sechs Höfen, alter Stand, Galaxy A06, Bildrate.

## Offene Risiken

- Der größte Aufwand ist der Boden: Au am Fluss, Muehle mit 2,3 m Gefälle, Heide am Kartenrand.
- Stapler und Fahrzeuge teilen sich Mittelgasse, Ostspur und den Rand der Querstraße am Lager.
- Der Abhol-Lkw kommt gerechnet ohne Zurücksetzen rein und raus, raus über 108 m um die Hallen. An der Hecke bleibt es eng. Die Bildrate ist nicht gemessen.

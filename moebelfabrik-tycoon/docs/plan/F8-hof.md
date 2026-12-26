# F8 · Neuer Hof als großes Firmengelände

Auftrag von Jonas am 26.12.2026: Auf dem Hof kann man schlecht rangieren. Er soll wie ein riesiges Firmengelände aussehen.

**Status: Plan, nichts eingebaut.** Alle Maße in Metern im Hof, x nach Osten, y nach Norden, Mitte des heutigen Hofs ist 0/0.

![Plan B von schräg oben, einfache Blöcke](f8-hof/schraeg.png)

## Kurz gesagt

- Der Hof wächst von 100 × 90 auf **100 × 106 m**. Vorn kommen 10 m dazu, hinten 6 m. Breiter geht es nicht, dort stehen Nachbarhäuser.
- **Keine Halle wird verschoben.** Maschinen, Staplerwege und Arbeiter behalten ihre Plätze im Hof.
- Eine Werksstraße, rund 8 m breit, führt außen um alle Hallen. Der Lkw parkt nicht mehr in der Mittelgasse. Im Osten stehen Sattelzug und Abhol-Lkw am Rand der Straße, daneben bleiben 5,4 m frei (heute 4,3 m).
- Gerechnet: Heute gehen 10 von 25 Fahrten nur mit Zurücksetzen, in Plan B keine.
- Preis: Boden an sechs Höfen anpassen, zwei Villen versetzen, ein Nachbarhaus entfernen.

## Was heute stört

![Heute und Plan B im gleichen Maßstab](f8-hof/plan-vergleich.png)

Rot und Orange sind heutige Fahrten, weiße Punkte zeigen das Zurücksetzen. Gelb sind Staplerwege, Pink die Kunden, grüne Kreise die Kaufknöpfe.

| Engste Stelle | Freie Breite | Folge |
|---|---|---|
| 1. Mittelgasse am Lkw-Platz (−0,6 / 0,5) | 2,2 m links, 3,3 m rechts, der Lkw ist 2,54 m breit | Zu den Paletten von Halle 1 bleiben 0,35 m Luft, 1 × zurück |
| 2. Lkw vom Platz zum Tor | keine Wendefläche davor | 1 × zurück. Ohne Zurücksetzen nur mit vollem Einschlag und 124 m Umweg um die Hallen |
| 3. Platz des Sattelzugs (45,1 / 21) | 0,13 m zur Laterne | Wegfahren 1 × zurück |

Dazu kommen nur 5,5 m hinter den Hallen, und der Kundenweg kreuzt die Einfahrt. Hinein in die Docks geht es heute ohne Zurücksetzen, in Dock 2 nur mit Blick nach Osten. Steht der Lieferwagen an Dock 1, kommt der Sattelzug aus Dock 2 nur mit 1 × zurück. Aus Dock 1 muss er um den Möbelmarkt herum.

## So wurde gerechnet

Ein Programm sucht für jedes Fahrzeug den Weg mit möglichst wenig Zurücksetzen. Es kennt Radstand, Einschlag, Spiegelbreite und Anhänger sowie alle festen Hindernisse. „Bequem“ heißt: nur 70 % Einschlag und mindestens 0,5 m Luft je Seite. Nur direkt am Start und Ziel ist weniger Luft erlaubt. Die heutigen Beete zählen dabei als Hindernis, obwohl man im Spiel über ihren Rand fahren kann.

- **Belegt:** Maße und Positionen aus dem Code, Breiten, Zahl der Rangierzüge in diesem Modell.
- **Geschätzt:** Rückwärts fährt der Sattelzug im Modell fast starr. Tempo, Federung, Rutschen und Touch-Steuerung sind nicht enthalten. Das Fahrgefühl muss im Spiel geprüft werden.

## Varianten im Vergleich

Endausbau, ein Lieferwagen steht an Dock 1. Beim Sattelzug ist beim Ausfahren immer das andere Dock belegt. Zahl = Zurücksetzen bei bequemer Fahrt.

| Fahrt | Heute | A klein | **B groß** |
|---|---|---|---|
| Quad, alle drei Fahrten | 0 | 0 | **0** |
| Pickup: zum Platz / zum Tor / wenden | 1 / 0 / 2 | 0 / 0 / 0 | **0 / 0 / 0** |
| Van: zum Platz / zum Tor / wenden | 0 / 0 / 0 | 0 / 0 / 0 | **0 / 0 / 0** |
| Van: zu den Paletten / zurück | 1 / 0 | 0 / 0 | **0 / 0** |
| Lkw: zum Platz / zum Tor / wenden | 1 / 1 / 2 | 2 / 0 / 2 | **0 / 0 / 0** |
| Lkw: zu den Paletten / zurück | 1 / 1 | 1 / 1 | **0 / 0** |
| Sattelzug: zum Platz / zum Tor / wenden | 0 / 1 / 0 | 0 / 0 / 0 | **0 / 0 / 0** |
| Sattelzug: Dock 1 und 2 rein, auch mit belegtem Nachbardock | 0 | 0 | **0** |
| Sattelzug: Dock 1 / Dock 2 raus, Nachbardock belegt | 0 / 1 | 0 / 1 | **0 / 0** |
| **Fahrten mit Zurücksetzen** | **10 von 25** | **5 von 25** | **0 von 25** |

**A** behält die Größe, macht die Beete schmaler und legt die Parkplätze um. Der Lkw bleibt ein Problem, und es sieht nicht nach großem Gelände aus.

**Empfehlung: B.** Unterwegs bleiben mindestens 0,7 m Luft. Direkt am Platz ist es enger, am knappsten beim Ausparken des Sattelzugs mit 0,45 m. Auch mit nur einer, zwei oder drei Hallen klappt jede Fahrt.

**Bedingung an Dock 2:** Der Sattelzug steht mit Blick nach Osten. Steht er wie heute vorgegeben nach Westen und Dock 1 ist belegt, muss er beim Ausfahren 1 × zurück. Ein Bodenpfeil zeigt die Richtung.

## Das Gelände in Plan B

| Baustein | Lage (x / y) |
|---|---|
| Werkstor 8 m, offene Schranke, Pförtnerhaus, Fahnen, Firmenschild | Tor 20 bis 28 / −55, Pförtner 15,6 / −49,3 |
| Werksstraße außen herum | Süd y −52 bis −44, West x −47,8 bis −39,6, Nord y 40,8 bis 48,6, Ost x 39,2 bis 47,8 |
| Lkw-Hof vor den Docks | x 11 bis 39, y −44 bis −28 |
| Fuhrpark, vorwärts rein und vorwärts raus | x −31 bis −17, y −44 bis −24 |
| Mitarbeiterparkplatz, 5 Autos | −36,6 / −39 bis −28 |
| Kundenparkplatz am Möbelmarkt, 4 Autos | −12,6 bis 0,6 / −40,7 |
| Holzplatz in 7 Stapeln | y 49,6 am Nordzaun |
| Spänesilo, Filter, Container | Gasse zwischen Halle 4 und 2, y 13,8 |
| Hecke und 12 Laternen | direkt am Zaun, \|x\| 48 bis 49,4 |

**Wachstum:** Damit der Anfang nicht leer wirkt, liegen auf den späteren Bauplätzen Holzstapel und Container, am Platz des Möbelmarkts steht ein Baubüro. Beim Kauf von `H2Base`, `H3Base`, `ZBase`, `H4Base` und `KBase` verschwindet jeweils der passende Stapel. Die heutige Baustelle `OPSite` verschwindet beim ersten dieser Käufe oder bei `Yard` komplett, das muss also getrennt werden. Pförtner, Schranke und Parkplätze gehören zum Kauf `Yard`, Hecke zu `Plants`, Laternen zu `Posts`. Es gibt keine neuen Käufe.

## Passt es auf alle sechs Höfe?

Ja, mit 16 m mehr Tiefe. Der Mittelpunkt des Hofs rückt je nach Platz verschieden weit nach Norden. 20 m mehr würden in Sued schon zwei Häuser kosten.

| Hof | mehr im Süden / Norden | Mittelpunkt nach Norden | Was weichen muss | Höhe im neuen Streifen |
|---|---|---|---|---|
| West | 0 / 16 | 10 | Villa 1,6 m nach Osten | 0 bis 1,2 |
| Heide | 9 / 7 | 1 | nichts, Zufahrt 37 → 28 m | −1,4 bis 0,6 |
| Hang | 0 / 16 | 10 | nichts | 0 bis 1,4 |
| Au | 0 / 16 | 10 | Villa 5,1 m nach Norden | −1,6 bis 1,7 |
| Muehle | 0 / 16 | 10 | nichts | −1,3 bis 0 |
| Sued | 8 / 8 | 2 | Haus 82, Zufahrt 24 → 16 m | −0,7 bis 2,0 |

Der Boden muss dort eben werden, mit Böschung oder Stützmauer am Rand. Betroffen sind 23 Bodenmeshes und die unsichtbaren Fahrkörper in `WMGround`. 28 Bäume stehen im Weg.

## Was sich ändert

| Datei oder Teil | Änderung |
|---|---|
| Place, Mittelpunkte der sechs Höfe | nach der Tabelle oben. Die Zufahrten müssen danach wieder am Tor enden |
| `wm02-quad.luau` | `V.park`, `V.villa` (gleicht die Verschiebung aus). `V.docks` bleibt: beide Richtungen sind schon erlaubt, und der Stapler rechnet damit |
| `wm02-game.server.luau` | Körper von `Fence`, `Yard`, `Plants`, `Posts`, Firmenschild, Knöpfe `Pickup`, `Van`, `Truck`. Zielpfeil für Dock 2 nach Osten, Stapel je Kauf ausblenden |
| `wm02-lift.luau` | keine Änderung nötig. Der Halt am Sattelzug folgt `V.park` (x 43,0 → 44,1), Wege bei x 40,9 und 42,1 bleiben |
| `OPSite` | Bauwagen, Toilette und Schild (x −43,5) sowie Bagger und Erdhaufen (x 42) stehen in der neuen Werksstraße und müssen daneben |
| `wm02-visitors.luau` | Kunden starten am Kundenparkplatz. Lieferwagen behält seinen Weg und setzt beim Ausfahren zurück, vorwärts wären es 114 m um die Hallen. Neuer Platz und Weg für den Abhol-Lkw |
| Modelle | Zaun, Hofplatte, Hecken und Laternen neu. Pförtner, Schranke, Silo, Filter und Baubüro kommen dazu |
| Straßennetz, `wm02-test-routes.luau` | Torpunkte neu, danach Navigation prüfen |

- **Knöpfe, Stapler, Kunden:** In allen sechs Stufen gegen die neuen Teile und Parkplätze geprüft, 0 Konflikte. In der Mittelgasse und der Ostspur teilen sich Stapler und Fahrzeuge weiter den Weg, wie heute.
- **Pfeile im Tutorial** folgen den Zielen von selbst. Die Reichweite für das weitere Gelände muss geprüft werden.
- **Alte Spielstände:** In den Speicherdateien fand sich keine gespeicherte Position, die Plätze kommen aus dem Code. Käufe behalten ihre Namen. Alte Stände sollten also laden, der Test mit altem Stand und 40 Sekunden Stillstand bleibt Pflicht.

## Kosten für schwache Handys (geschätzt)

Etwa **20 zusätzliche Meshes und 7.000 Dreiecke je Hof**, im Endausbau grob 5 % mehr. Voraussetzung: Autos vereinfacht auf rund 300 Dreiecke und nach Farbe zusammengefasst. Die Straßenautos mit rund 1.100 Dreiecken wären dafür zu schwer.

Wiederverwendbar sind die Bauvorlagen für Container, Holzstapel, Zaun und Paletten in `assets/opus/f1-life/things.py`, dazu Laternen und Poller. Fahrbahnlinien kommen in die Hofplatte.

## Umsetzung in kleinen Schritten

Jeder Schritt wird einzeln geprüft und lässt das Spiel spielbar.

| Nr. | Schritt | Vorher → nachher | Prüfung |
|---|---|---|---|
| 1 | Probe auf Hof West mit einfachen Blöcken, nicht speichern | – | Jonas fährt alle fünf Fahrzeuge, auch per Touch. **Erst danach weiter** |
| 2 | Boden, Bäume, Villen und Haus 82 | Tabelle „sechs Höfe“ | Keine Stufen, keine schwebenden Teile |
| 3 | Mittelpunkte, Zaun und Tor | Süd −45 → −55, Nord 45 → 51 | Einfahrt an allen sechs Höfen, Navigation, alter Stand |
| 4 | Hecke und Laternen | Laternen \|x\| 46,55 → 48,2, Beete ab 45,6 → ab 48 | Runde um die Hallen mit jedem Fahrzeug |
| 5 | Fuhrpark, Radstopper weg | Pickup −30,5 / −37,9 → −28,4 / −33,5<br>Van −24,5 / −37,4 → −23,9 / −33,5<br>Lkw −0,6 / 0,5 → −19,4 / −33 | Vorwärts rein und raus, Laden, Bergen |
| 6 | Knöpfe dazu | Pickup −28,4 / −28,4, Van −23,9 / −28,4, Lkw −19,4 / −26,5 | Kaufen, ohne im Fahrzeug zu stehen |
| 7 | Sattelzug und Abhol-Lkw | 45,1 / 21 → 46,2 / 21<br>44 / −25,5 → 46,2 / −26<br>Dock 2: Pfeil nach Osten | Stapler lädt weiter, beide Docks |
| 8 | Kunden und Lieferwagen | Start 20,35 / −45,3 → −7,9 / −42,6 | Kein Kunde kreuzt das Tor |
| 9 | Neue Modelle und Wachstum je Stufe | siehe „Das Gelände“ | Bild je Stufe, Galaxy A06 im Simulator |
| 10 | Gesamtprüfung | – | Endausbau, sechs Höfe, alter Stand, Bildrate |

## Offene Risiken

- Fahrgefühl und Touch sind nicht belegt, deshalb steht die Probe an erster Stelle.
- Der größte Aufwand ist der Boden, vor allem an Au (Fluss) und Sued (Hang).
- In Sued ist die Zufahrt nur noch 16 m lang, der Sattelzug misst 11,2 m. Der Lieferwagen startet dort heute 72 m vor der Hofmitte, das läge auf der Straße.
- Der Abhol-Lkw kommt vorwärts rein und raus, hat beim Ausparken aber nur 0,3 m Luft und fährt 103 m um die Hallen.
- Ganz am Anfang, vor dem Kauf `Yard`, steht noch die Baustelle. Diese Stufe ist nicht gerechnet, dort fährt nur das Quad.
- Die Bildrate ist nicht gemessen. Die Mesh-Zahlen sind Schätzungen.

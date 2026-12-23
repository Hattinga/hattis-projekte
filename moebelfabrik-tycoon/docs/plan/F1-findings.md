# F1 · Rückmeldungen vom 23.12.2026

Quelle: [Notizen von Jonas](../findings/findings.md). Entscheidungen von Jonas am 23.12.2026:

- Fahrgefühl: spaßiges Arcade, schneller, weiche Federung, Neigung in Kurven, leichtes Driften. Schwere Fahrzeuge ruhiger.
- Anfang: kürzere Fahrzeit und günstigere erste Käufe, alle 1 bis 2 Minuten etwas Neues.
- Karte: eine Seite öffnet sich zur Großstadt, 2 bis 3 Straßen enden dort an Baustellen. Die übrigen Seiten bekommen weichere Hügel mit richtig stehenden Bäumen, leichter Dunst.
- Jeder geprüfte Block wird im privaten Place veröffentlicht. Kein Merge nach `main`.

Erledigt heißt im Spiel geprüft. Beleg: `docs/evidence/F1.md`.

## Block A · Fahren und Steuerung

| Nr. | Punkt | Abnahme |
|---|---|---|
| A1 | Arcade-Fahrwerk für alle fünf Fahrzeuge, Eingabeverzögerung prüfen (Steuerung läuft auf dem Server) | Fahrtest mit allen fünf, kein Umkippen, Bonus für vorsichtiges Liefern ohne Fehlalarm |
| A2 | Fahrer sitzt auf dem Quad, Hände am Lenker und Lenkrad | Bild von vorn und von der Seite, Hände folgen beim Lenken |
| A3 | Tacho | Nur im Fahrzeug sichtbar, Galaxy A06 |
| A4 | Sprinten, Taste und Touch-Knopf | Zu Fuß, nicht an Stationen, Galaxy A06 |
| A5 | Auf- und Abladen per Taste | Gleiche Serverprüfung wie der Knopf |
| A6 | Haltepose mit Ware, auch beim Fahren | Kleine und große Pakete, zweiter Spieler sieht es |

## Block B · Schnelle Korrekturen an der Karte

| Nr. | Punkt | Abnahme |
|---|---|---|
| B1 | Zebrastreifen richtig herum, alle Übergänge prüfen | Streifen längs zur Fahrtrichtung |
| B2 | Schwebende Räder der Einkaufswagen | Räder am Wagen, keine losen Teile |
| B3 | Logo am Fabrikgebäude schneidet die Schornsteine | Keine Durchdringung |
| B4 | Reifenspuren mit Knick | Durchgehende weiche Spur |
| B5 | Blumenkübel ohne Zusammenhang | Entfernt oder sinnvoll an Sitzplätze gestellt |

## Block C · Anfang und Geschichte

| Nr. | Punkt | Abnahme |
|---|---|---|
| C1 | Schnellerer Anfang | Rechentest und gemessene erste zehn Minuten |
| C2 | Bauanimation wie bei Klemmbausteinen nach Käufen | Kollision erst am Ende, auch bei schnellen Käufen |
| C3 | Geschichte: große Firma schickt dich in den Bezirk | Sieben Sprachen |
| C4 | Kamerafahrt beim ersten Start | Überspringbar, alte Spielstände sehen sie nicht |
| C5 | Ladebildschirm überarbeiten | PC und Galaxy A06 |
| C6 | Figur statt Texttutorial (Jonas: „interactive npc guides“): Die Kontaktperson der Firma läuft oder fährt mit, zeigt, macht vor, reagiert auf Handlungen und Fehler | Alle Tutorial-Schritte ohne Lesen verständlich, Reaktion auf richtig, falsch, Stillstand, überspringbar, sieben Sprachen |

## Block D · Welt

| Nr. | Punkt | Abnahme |
|---|---|---|
| D1 | Hügel weicher, keine schwebenden Bäume | Alle Bäume per Strahl auf dem Boden, Höhen unter Straßen und Höfen unverändert |
| D2 | Stadtseite mit gesperrten Straßen | Baustellen halten Fahrzeuge auf, Navigation und Verkehr meiden sie |
| D3 | Himmel, Dunst und Lichtstrahlen (Jonas: „volumetric lighting“): Sonnenstrahlen, Lichtkegel durch Hallenfenster und zwischen Bäumen | Bilder aus drei Richtungen, auf dem Galaxy A06 im Simulator sparsam |
| D4 | Leben an Firmengebäuden: Container, Lkw beim Entladen | Keine Durchdringung, Einfahrten frei |
| D5 | Leere Flächen am Turm füllen | wie D4 |
| D6 | Mehr Details auf dem Startgrundstück | Knöpfe, Stellplätze und Wege frei, verschwindet beim Bauen |
| D7 | Easter Eggs | Mindestens fünf, keine fremden Marken |

Ablauf je Block: bauen, in Studio testen, Prüfsummen vergleichen, Testattribute entfernen, speichern, committen, pushen, veröffentlichen, Version notieren.

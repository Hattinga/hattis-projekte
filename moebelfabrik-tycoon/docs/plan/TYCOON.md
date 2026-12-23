# Fabrikausbau und Warenfluss

Teil des [Masterplans](../../UMSETZUNGSPLAN.md) ab WM-02B. Die sieben Bildreferenzen von Jonas bestimmen, welche Abläufe in der Möbelfabrik sichtbar sein sollen. Eigene Blender-Modelle mit blauen Stahlprofilen, hellen Paneelen und Holzakzenten. Unsichtbare Roblox-Körper übernehmen Interaktion und Kollision.

## WM-02B · Vom leeren Hof zur ersten Halle (Bild 3)

Studio und Gameplay betreuen die Käufe, Blender liefert die einzeln schaltbaren Meshes. Start mit 100 $ auf leerem Grundstück. Der grüne Gratisbutton gibt Werkbank und Quad aus. Die Arbeit im Freien bleibt möglich. Die folgenden Beträge sind Testpreise in Dollar.

| Bedingung | Einzeln kaufbar |
| --- | --- |
| Startpaket | Fundament 15, Zaun 12, Hofzufahrt 15 |
| Fundament | Lagerregal 12 |
| Fundament | Wand links 10, rechts 10, hinten 12, Torfront 18 |
| Jeweilige Wand | Fenster pro Seite 6 |
| Torfront | Holzfassade 8, Schutzpoller 5 |
| Vier Wände | Dach 25 |
| Dach | Bedienbares Sektionaltor 15, Hallenlicht 10, Oberlichter 12, Lüfter 9 |
| Hofzufahrt | Außenlampen 10, Hecken 8, Bodenmarkierungen 5 |

Blau kennzeichnet den Rohbau, Orange die Hallenausstattung und Violett den Hof. Beschriftung und Preis bleiben auch ohne Farberkennung verständlich. Nur verfügbare Schritte erhalten einen Button. E oder Tippen bestätigt am Ort. Der Server prüft Besitzer, Entfernung, Voraussetzungen, Guthaben und Doppelkäufe. Ohne Holzcharge bleiben 60 $ für Nachschub frei. Bei Erfolg verschwinden Button und Preis, das Bauteil erscheint mit passender Kollision. Prüfung mit 21 Käufen, das Lagerregal kam mit SYS-01 dazu, freier Einfahrt und abgewiesenen Fehlkäufen. [Testprotokoll](../evidence/WM02B.md)

## Weitere Arbeitspakete im Masterplan

Jede Zeile gehört zur genannten Gameplay-Phase. Blender liefert die sichtbaren Teile vor der Studio-Integration. QA prüft die beschriebenen Ergebnisse. Alle Anzeigen lesen den gemeinsamen Serverbestand. Produktion läuft auf Lager. Anlieferung und Verkauf außerhalb der Fabrik behalten Laden, Fahren und Entladen bei.

| Phase und Bezug | Geplanter Ausbau | Prüfergebnis für die Abnahme |
| --- | --- | --- |
| SYS-01 | Besitz pro Bauteil speichern, Sprachschlüssel für Name, Preis und kurze Funktionsbeschreibung | Nach Wiedereinstieg stimmen Geometrie, Kollisionen und verbleibende Buttons auch bei alten Profilen. Fremde Höfe können keine Käufe auslösen. |
| R0-01/02 · Bild 4 | An der Werkbank liegen Holz und Werkstück. Beim Aufheben zeigt ein kleines Infopanel Grundpreis, Material, Veredelung und Endwert. Weitere Stationen und markierte Fußwege einzeln kaufen. | Nach Entnahme verschwindet genau ein Werkstück. Die Preisbestandteile ergeben den serverseitigen Verkaufswert. |
| R0-03 · Bilder 4 und 5 | Kaufbare Regale mit sichtbaren Brettern, Kisten und Möbelteilen. Mitarbeiter holen Material, arbeiten an der Bank und tragen fertige Teile zum Regal. | Leere, teilgefüllte und volle Fächer entsprechen dem Bestand. Bei vollem Ziel wartet der Mitarbeiter ohne Verlust oder Verdopplung. |
| R1-01 · Bilder 1 und 6 | Leere Holzpaletten im Magazin mit Übergabe an die Packstation. Erste kaufbare automatische Linie mit Förderband, Ein/Aus-Schalter und lokalen Anzeigen für Holz, Leim und Ausgabekapazität. | Bestand etwa „Holz 42/100“ ändert sich beim Verbrauch. Aus, Materialmangel und voller Ausgang stoppen die Linie sichtbar. Palettenwechsel erhält die Charge. |
| R2-01 · Bilder 3 und 6 | Zweite modulare Halle mit eigenen Wänden, Dach und Maschinen. Parallel laufende Bänder, sichere Übergänge, getrennte Bodenbeläge und gelbe Schutzbereiche an den Maschinen. | Beide Linien produzieren unabhängig. Laufwege, Wartungszugang und Staplergassen bleiben frei. |
| R3-01 · Bilder 2 und 7 | Nummerierte Rolltore für Wareneingang und Großaufträge mit Schildern, Rot-/Grünsignal und Pollern. Automatischer Verpacker und Palettierer zeigen Kartonanzahl und Gesamtgewicht jeweils mit Limit. | Belegtes Dock sperrt zweite Zuweisung. Bei Erreichen eines Limits wechselt die Palette vor der nächsten unzulässigen Kiste. Ohne Leerpalette staut sich die Linie kontrolliert. |
| R4-01/R5-01 · Gesamtansicht | Vier Hallen mit zwei manuellen und acht automatischen Linien, Zentrallager, Werksverkehr, Kundenbereich und Nachbestellung. | Vollausbau aus Spielerkamera lesbar. Ein- und Ausgang arbeiten parallel. QA prüft mobile Lesbarkeit, Leistung und Mehrspielerbetrieb. |

Das [Sektionaltor und die Fenster](../evidence/WM02C-F.md) sind einzeln kaufbar. Der Besitzer kann das Tor am rechten Pfosten öffnen und schließen. Bei blockierter Einfahrt öffnet es wieder. Jonas hat die Fahrtests für WM-02 und T02 am 21.12.2026 freigegeben.

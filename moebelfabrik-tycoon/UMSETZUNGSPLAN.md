# Werkstück · Masterplan ab 17.12.2026

[Status und nächster Auftrag](docs/workflow/STATUS.md) · [Spielkonzept](docs/design/CORE.md) · [Entscheidungen und offene Fragen](docs/design/ENTSCHEIDUNGEN.md) · [Arbeitsweise](docs/workflow/WISSEN.md)

**AS bis QA sind Entwicklungsphasen. R0 bis R5 sind Durchläufe der Spieler.** Die Phasen folgen der Tabellenreihenfolge. Jede beginnt nach Abnahme des Vorgängers. Der Status führt genau einen nächsten Auftrag. Innerhalb von AS gilt die [detaillierte Checkliste](docs/plan/AS-blender.md).

| ID | Verantwortlich | Lieferumfang | Abnahme |
|---|---|---|---|
| AS-01 bis AS-08 | Blender, Lead | [Stil und Referenzmodelle](docs/plan/AS-blender.md) | Vergleichsszenen, Rückimporte und dokumentierte Stilfreigabe |
| [IN-01 ✓](docs/evidence/IN01.md) | Studio | Referenzpaket in wiederherstellbaren privaten Teststand übernehmen | Avatar greift korrekt, Paket passt auf Quad und Regal, Maß, Kollision, Kamera und Geräteprofil dokumentiert |
| [WM-01 ✓](docs/evidence/WM01.md) | Blender | [Gesamte Karte](docs/design/WELT.md) und Serienmodule für den Start bauen | Durchgehendes Gelände, Fahrbahnen, Höfe und Platz für Endausbau auf jedem Grundstück |
| WM-02 | Studio | Fahrbare Karte mit Grundstücken, Baumarkt und Abnehmer integrieren | Streckenvergleich, Stellplätze und Rettungsfunktion gemäß T02 |
| WM-02B | Studio und Gameplay | [Bodenbuttons, 21 Baukäufe und Ausbauplan für SYS-01 bis R5](docs/plan/TYCOON.md) | [Einzelkäufe und Kollisionen](docs/evidence/WM02B.md), [Kaufrechte mit zwei Clients](docs/evidence/WM02G.md) |
| WM-02C | Studio | [Fahrten, Bergung und überspringbarer Ladebildschirm](docs/evidence/WM02C-F.md) | Zeiten je Hof, belegte Buchten, Kaltstart |
| WM-02D | Gameplay | [Begehbarer Baumarkt und Kasse](docs/design/HANDEL.md) | Zwei normale Pakete oder ein großes in der Hand, Übergabe ans geparkte Fahrzeug |
| WM-02E | Studio | Bedienbares Sektionaltor und durchsichtige Fenster | Freie Sicht, Kollision geschlossen, Hindernis stoppt Schließen |
| WM-02F | Blender und QA | [Geometrieprüfung](assets/wm02/audit/) | Sichtbare Überschneidungen prüfen und betroffene Modelle ersetzen |
| WM-02G | Studio und QA | [Mehrspieler und Wegführung](docs/evidence/WM02G.md) | Zwei Clients, Hofrechte, Buchtwechsel, Fahrtrichtung und Restweg |
| WM-02H | Studio und QA | [Quad und Einparken](docs/evidence/WM02H.md) | Fahrzeitvergleich je Hof, Kurvenstabilität, Bremshinweis und belegte Buchten |
| SYS-01 | Gameplay | [Datenmodell](docs/technical/ZIEL.md), Besitz, Speicherstände und Sprachschlüssel | T01, T03 und Tests mit alten Profilkopien bestanden. [Sprachwahl, Speicherstand, Paketübergaben und Regalfach geprüft](docs/evidence/SYS01.md), Regal mit zwei Clients später in [QA-01](docs/evidence/QA01.md#weitere-prüfungen) bestanden, 22 echte Altprofile laden |
| R0-01 | Gameplay | Einkauf, Transport, animierter Zuschnitt, Zwischenverkauf | Eine vollständige erste Runde ohne Hilfsbefehle, T04 |
| R0-02 | Gameplay | Fünf Stationen, Baufortschritt, Tutorial, Firmenidentität | Vom Erstbeitritt bis zum verkauften Hocker einschließlich Überspringen, T05 |
| R0-03 | Gameplay | Zweite Linie, Stuhl, Mitarbeiter, sichtbare Regale, Pickup und Van | T06, Lagerbestand nach Wiedereinstieg unverändert |
| RB-01 | Gameplay | Fortschrittsprüfung, Reset, Gems und permanente Freischaltungen | T07 vor und nach gespeichertem Übergang R0 → R1 |
| [R1-01](docs/evidence/R101.md) | Gameplay | Automatik, Tisch, Sammelband, erstes Büro und Palettenbetrieb | T08, erste Palette ohne spätere Freischaltung entladbar |
| [R2-01](docs/evidence/R201.md) | Gameplay | Zweite Halle, Schrank, Maschinen und Büro II, Stapler und Lkw | T09, zwei Hallen gleichzeitig unter Last |
| [R3-01](docs/evidence/R301.md) | Gameplay | Dritte Halle, Sofa, Vitrine, Zentrallager, Docks und Palettierung | T10, Rückstau und Palettenwechsel ohne Warenverlust |
| [R4-01](docs/evidence/R401.md) | Gameplay | Vierte Halle, Möbelmarkt, Lieferungen, Fuhrpark und Fahrer | T11, Wareneingang und Kundenbetrieb parallel |
| [R5-01](docs/evidence/R501.md) | Gameplay | Nachbestellung, Luxusprogramm, Prestige und Ranglisten | T12, Endausbau ohne weiteren Pflichtreset spielbar |
| [QA-01](docs/evidence/QA01.md) | QA | Vollständigen Durchlauf, Geräte, Sprachen und Mehrspielerbetrieb prüfen | [Testmatrix](docs/qa/ABNAHME.md) mit Belegen, Restfehlern und Freigabeentscheidung |
| [OPT-01](docs/evidence/OPT01.md) | Studio, Gameplay und QA | [Optimierung des vollständigen Spiels](docs/plan/OPT-01.md) | Vergleichsmessungen auf PC und Mobilgerät, Regressionstest und dokumentierte Restkosten |
| [X-01](docs/evidence/X01.md) | Gameplay | Seltene Meisterstücke mit Sammelseite | Rechentests und Verkauf im Spiel bestanden |
| [X-02](docs/evidence/X02.md) | Gameplay | Tages- und Wochenziele ab Stufe 1 | Rechentests und Abholen im Spiel bestanden |
| [X-03](docs/evidence/X03.md) | Gameplay | Verkaufsbonus für Freunde auf dem Server | Rechentest bestanden, echter Freund offen |
| [X-04](docs/evidence/X04.md) | Gameplay | Auswertung der ersten Schritte | Rechentest bestanden, echte Zahlen offen |
| [X-05](docs/evidence/X05.md) | Gameplay | Schneller erster Verkauf | Rechentest und zwei Spieler bestanden, echte Neulinge offen |
| [X-06](docs/evidence/X06.md) | Mehrspieler | Mitfahren | Fahrt zu zweit mit allen fünf Fahrzeugen bestanden, Handy offen |
| [X-07](docs/evidence/X07.md) | Gameplay | Vorsichtig liefern | Rechentests und 60 Testfahrten bestanden, echte Spieler offen |
| [F2](docs/evidence/F2.md) | Studio und Blender | [Böden ohne Plastiklook](docs/plan/F2-boden.md) | Alle Böden so rau wie am Baumarkt, Farben und Bildrate erhalten. Im Simulator bestanden, echtes Handy offen |
| [F3](docs/evidence/F3.md) | Gameplay | Tutorial mit großer Aufgabenkarte | Was, wo und warum bei jedem Schritt sichtbar. Im Simulator bestanden, echte Neulinge offen |
| [F4](docs/evidence/F4.md) | Karte | Prüfung mit 20 Agenten und Reparaturen | Schwere Fehler behoben und im Spiel geprüft |
| [F6](docs/evidence/F6.md) | Alle | Prüfung des ganzen Spiels, Wegweiser, Pfeile und Gehwege | Tests mit einem Spieler bestanden, mehrere Spieler und echtes Handy offen |
| [F7](docs/evidence/F7.md) | Alle | Neue Fahrzeuge, Baumarkt, Lenkung, Sprache | Im Spiel geprüft, echtes Handy offen |
| [F8](docs/evidence/F8.md) | Karte und Code | [Neuer Hof](docs/plan/F8-hof.md) als Firmengelände mit Straßen | Alle Hauptwege gefahren, echtes Handy offen |
| [F9](docs/plan/F9-robux-shop.md) | Alle | Robux-Shop | Schritt 1 [eingebaut](docs/evidence/F9.md), [Produkte](docs/plan/F9-produkte.md) angelegt und seit [F15](docs/evidence/F15.md) sichtbar |
| [F10](docs/plan/F10-veroeffentlichung.md) | Alle | Veröffentlichung für alle | Ab 16 öffentlich seit 29.12.2026. Für alle fehlen noch 100 sehr aktive Spieler |
| [F12](docs/plan/F12-ui-konzepte.md) | Alle | Neue Oberfläche | Möbelkatalog und Kino gebaut, [Beleg](docs/evidence/F12.md) |
| [F13](docs/plan/F13-thumbnails-video.md) | Alle | Fünf Thumbnails und Video | Entwürfe und Trailer fertig, Musik und Dev-Panel eingebaut, [hochgeladen](docs/evidence/F13.md#hochgeladen). Prüfung des Trailers durch Roblox offen |
| [F14](docs/plan/F14-spiele-workflow.md) | Alle | Workflow für neue Spiele aus allem Gelernten | Gebaut und geprüft in [roblox-start](../roblox-start/README.md), [Beleg](docs/evidence/F14-workflow.md). Offen: echtes Speichern bei Roblox und die erste Nutzung durch Jonas |

## So wird eine Phase ausführbar

Vor jeder späteren Phase zerlegt der Lead den Eintrag bei Bedarf in getrennte Modell-, Integrations-, Code- und Prüfaufträge mit eigenen IDs, konkreten Pfaden und Abhängigkeiten. Fehlende Serienmodelle nach dem freigegebenen Baukasten vor der jeweiligen Integration erstellen. Jede Spielphase liefert lokalisierte Texte, Speicherverhalten und Fehlerfälle mit. Die [Testmatrix](docs/qa/ABNAHME.md) beschreibt erwartete Ergebnisse. Eine Veröffentlichung braucht einen eigenen Auftrag.

[Prototypplan bis 16.12.](docs/archive/history/PLAN-PROTOTYP.md) für frühere IDs, Tests und wiederverwendbare Technik. Offene Altaufgaben bei Bedarf neu zuordnen.

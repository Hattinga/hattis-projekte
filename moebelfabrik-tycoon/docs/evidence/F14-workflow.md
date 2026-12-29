# F14 · Workflow für neue Spiele

29.12.2026. Auftrag: [Plan F14](../plan/F14-spiele-workflow.md). Ergebnis: [roblox-start](../../../roblox-start/README.md) mit Ablauf, Fallenliste, Rückblick, Startvorlage, Studio-Werkzeug, Modellprüfung und Skill.

| Prüfung | Ergebnis |
|---|---|
| Neues leeres Spiel mit `neu.mjs`, `open`, `push`, `play` | startet auf dem simulierten Galaxy A06, 10 von 10 Skripten gleich |
| Speichern mit nachgebautem Speicher | 24 Prüfungen bestanden: zweiter Server, Absturz, Ausfall, verspätetes Schreiben, alte, neuere und kaputte Stände |
| Alter Stand im laufenden Spiel | lädt mit Geld, Sprache und Musik, nach 58 Sekunden noch da |
| Kauf-Belege | doppelter Beleg zahlt einmal, bei Speicherausfall keine Bestätigung. Mit nachgebautem Speicher, ohne echten Kauf |
| Schutz im Studio-Werkzeug | falscher Place, anderes Spiel, in Studio geänderte Skripte und Speichern im Spieltest werden abgelehnt. Ein abgebrochener `push` lässt sich wiederholen |
| Klick- und Textprüfung | finden absichtlich eingebaute Fehler |
| Modellprüfung | findet leere Datei, Löcher, gleiche Radmitte und Flackern in Testdateien, ein echtes Quad besteht |
| Verständlich ohne Vorwissen | Ein frischer Agent baute nur mit der Anleitung ein kleines Karottenspiel: erster Verkauf nach 9 Sekunden. Von seinen Funden sind die meisten behoben |

## Offen

- Jonas benutzt den Workflow für eine echte Spielidee.
- Speichern bei Roblox und Neustart: braucht einen eigenen Place mit eingeschalteten API-Diensten.
- Studio-Werkzeug mit einem Place, der bei Roblox liegt (`placeId` nicht 0).
- Zweiter Spieler, echtes Handy und echter Robux-Kauf mit der Vorlage.
- Bewusst nicht enthalten: Grundstück je Spieler, Dev-Panel und Trailer-Werkzeug.

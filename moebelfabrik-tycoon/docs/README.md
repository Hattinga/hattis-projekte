# Dokumentation

Zuerst den [Status](workflow/STATUS.md) lesen, danach nur, was die Aufgabe braucht. Die Reihenfolge der Arbeit steht im [Masterplan](../UMSETZUNGSPLAN.md).

| Ordner | Inhalt |
|---|---|
| [workflow](workflow/) | Stand, Übergabe und Arbeitsweise |
| [design](design/) | Spielregeln, Preise und Entwürfe je Durchlauf |
| [technical](technical/) | Datenmodell, Speichern und Sprache |
| [plan](plan/) | Pläne je Phase und Paket |
| [qa](qa/) | Testfälle |
| [evidence](evidence/README.md) | Datierte Prüfbelege |
| [roles](roles/) | Rollenkarten für Agenten, Übersicht in [ROLES](workflow/ROLES.md) |
| [findings](findings/findings.md) | Funde von Jonas aus dem Spieltest, bearbeitet in [F1](plan/F1-findings.md) |
| [research](research/2026-12-roblox-youtube-trends.md) | Trendbericht zu Roblox auf YouTube, Dezember 2026 |
| [archive](archive/README.md) | Frühere Konzepte, Pläne und Stände |

## Welche Datei wofür

| Frage | Datei |
|---|---|
| Was läuft, was ist offen? | [STATUS](workflow/STATUS.md) |
| Wie geht es genau weiter? | [UEBERGABE](workflow/UEBERGABE.md) |
| Wie wird gearbeitet und geprüft? | [WORKFLOW](workflow/WORKFLOW.md), [WISSEN](workflow/WISSEN.md) |
| Wie sieht ein Aufgabenbrief aus? | [HANDOFF](workflow/HANDOFF.md) (Vorlage) |
| Was soll das Spiel können? | [CORE](design/CORE.md) |
| Was wurde entschieden, was ist offen? | [ENTSCHEIDUNGEN](design/ENTSCHEIDUNGEN.md) |
| Was wird wann freigeschaltet? | [FORTSCHRITT](design/FORTSCHRITT.md) |
| Wie laufen Stationen und Maschinen? | [FERTIGUNG](design/FERTIGUNG.md) |
| Wie laufen Einkauf, Transport und Verkauf? | [HANDEL](design/HANDEL.md) |
| Wie sind Karte, Verkehr und Einstieg gedacht? | [WELT](design/WELT.md) |
| Wie sollen Modelle aussehen? | [ART](design/ART.md) |
| Regeln und Preise eines Durchlaufs? | `design/R002` bis `R501` und [RB01](design/RB01.md) |
| Welche Fälle werden geprüft? | [ABNAHME](qa/ABNAHME.md), T01 bis T12 |
| Was fehlt bis zur Veröffentlichung? | [F10](plan/F10-veroeffentlichung.md) |

## Älteres, das noch hier liegt

Diese Dateien stammen aus dem Prototyp. Sie bleiben, weil Belege und Code darauf verweisen.

- `design`: ECONOMY, LOGISTICS, DIMENSIONS, GREYBOX, MAP, PRODUCTION und TABLE. Jede nennt oben die heute gültige Datei.
- `plan/00` bis `plan/05`: Phasen P00 bis P15, dazu der Block MA.
- [TESTS](qa/TESTS.md): Prüfmatrix des Prototyps. Heute gilt [ABNAHME](qa/ABNAHME.md).
- [STATE](technical/STATE.md): Datenmodell des Prototyps. Darauf baut das heutige Speichern auf, siehe [src](../src/README.md). [ZIEL](technical/ZIEL.md) ist der Entwurf für das neue Spiel.
- [LOCALIZATION](technical/LOCALIZATION.md): beginnt mit der Entscheidung für Englisch und Deutsch. Heute sind es sieben Sprachen, siehe [AGENTS.md](../AGENTS.md).

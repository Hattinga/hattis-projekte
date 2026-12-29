# Prüfbelege

Jeder Beleg gilt nur für die genannte Version, Umgebung und die genannten Fälle. Belege sind Geschichte: Inhalt nicht nachträglich ändern, neue Prüfungen neu eintragen. Sätze wie „nicht veröffentlicht“ meinen den Tag des Belegs. Der heutige Stand steht im [Status](../workflow/STATUS.md).

## Kürzel

Die Ziffern im Dateinamen folgen der Aufgaben-ID, zum Beispiel `R001.md` für R0-01 und `X05.md` für X-05. Lange Namen der Kürzel sind nicht festgelegt, die Tabelle beschreibt den Inhalt.

| Kürzel | Inhalt | Plan |
|---|---|---|
| P00 bis P10 | Prototyp im November und Dezember 2026: Umgebung, Maße, Speichern, Handkette, Fahrten, Verkauf, Mitarbeiter, Förderband, zweites Rezept | [Phasen 00](../plan/00-start.md) bis [03](../plan/03-prototyp-abnahme.md) |
| COMP-R2 | Importprobe einer Werkstatt im November 2026 | – |
| MA, MA04T | Map- und Asset-Ausbau des Prototyps, Werkstatt West | [Block MA](../plan/03-prototyp-abnahme.md) |
| PLAN-01 | Prüfung der Planunterlagen am 17.12.2026 | [Masterplan](../../UMSETZUNGSPLAN.md) |
| IN | Referenzpaket in Studio | Masterplan |
| WM | Karte der heutigen Spielwelt: WM01 in Blender, WM02 mit B bis H in Studio | [TYCOON](../plan/TYCOON.md) |
| SYS | Speichern, Sprachwahl und Lagerregal | Masterplan |
| OP | Neue Modelle, Natur und Bewegung | – |
| R0 bis R5 | Durchläufe der Spieler, vom Handbetrieb bis zum Endausbau | [Entwürfe](../design/) |
| RB | Neustart mit Edelsteinen (Rebirth) | [RB01](../design/RB01.md) |
| QA, OPT | Prüfung des ganzen Spiels und Optimierung | [OPT-01](../plan/OPT-01.md) |
| X | Ergänzungen nach dem Vollausbau | Masterplan |
| F | Funde und Aufträge seit dem Spieltest am 23.12.2026 | `docs/plan/F*` |
| T | Testfälle T01 bis T12. Die Bilder `T05-*.jpg` gehören zu [R002](R002.md) | [Abnahmematrix](../qa/ABNAHME.md) |

- **F14 ist doppelt vergeben:** Der [Beleg F14](F14.md) behandelt Meisterstücke und Häuser. Der [Plan F14](../plan/F14-spiele-workflow.md) behandelt einen Workflow für neue Spiele, sein Beleg ist [F14-workflow](F14-workflow.md).
- Für F5 und F10 gibt es hier keinen Beleg. F10 ist die [Liste zur Veröffentlichung](../plan/F10-veroeffentlichung.md).

## Dateien

- `.md` ist der Beleg, `.json` enthält Messwerte dazu, `.jpg` und `.svg` sind Bilder.
- Ordner wie `f8/` oder `f15/` enthalten Bilder und Protokolle zum gleichnamigen Beleg.
- **Links auf `../../.local/` funktionieren nur lokal bei Jonas.** Dort liegen Rohaufnahmen und Messungen, `.local` ist nicht im Repo. Auch `docs/evidence/local/` ist ausgeschlossen.

Vorlage für neue Belege: [WISSEN](../workflow/WISSEN.md#vorlage-für-einen-beleg).

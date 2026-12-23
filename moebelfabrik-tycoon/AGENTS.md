# Agentenregeln für Möbelfabrik Tycoon

Diese Regeln gelten im Projektordner `moebelfabrik-tycoon` und seinen Unterordnern.

## Einstieg pro Aufgabe

1. Lies [STATUS.md](docs/workflow/STATUS.md). Dort stehen die nächste Aufgabe, der Arbeitsstand und der zuständige Planabschnitt.
2. Lies im verlinkten Plan nur die aktuelle Phase. Bei einer ausdrücklichen Aufgaben-ID nutze den [Planindex](UMSETZUNGSPLAN.md), um den richtigen Abschnitt zu finden.
3. Lies die passende [Rollenkarte](docs/workflow/ROLES.md). Öffne weitere Fachdateien nur, wenn deine Phase oder Rollenkarte sie für den konkreten Schritt nennt.
4. Lies [WORKFLOW.md](docs/workflow/WORKFLOW.md) vor Schreibarbeit, Delegation oder Studio-Änderungen. Archivmaterial dient der gezielten Klärung einer Entscheidung.

## Verbindlich

- Bearbeite jeweils eine zugewiesene Aufgabe mit ID, eindeutiger Zuständigkeit und prüfbarem Ergebnis. Der Lead koordiniert gemeinsame Dateien und den Status.
- Ändere ausschließlich die zugewiesenen Pfade. Erhalte fremde Änderungen. Bei Überschneidungen klärt der Lead die Zuständigkeit vor dem nächsten Schreibschritt.
- Verwende einen gemeinsamen serverseitigen Warenbestand. Produktion läuft auf Lager. Warenwege außerhalb der Fabrik bestehen aus Laden, Fahren und Entladen. Interne Automation entwickelt sich von Handarbeit zu Mitarbeitern und Förderbändern.
- Prüfe den normalen Ablauf und die für die Aufgabe relevanten Fehlerfälle. Ein Häkchen setzt ein verifiziertes Ergebnis voraus. Protokolliere Ausführung, Ergebnis und offene Prüfungen.
- Identifiziere vor einem Studio-Schreibzugriff den Test-Place und einen wiederherstellbaren Stand. Blender- und Studio-Schreibaufgaben haben getrennte Zuständigkeiten.
- Prüfe vorhandene Git-Änderungen vor der Arbeit. Commit, Push, Merge und Veröffentlichung brauchen einen ausdrücklichen Auftrag. Zugangsdaten bleiben in der lokalen Umgebung.
- Aktualisiere nach der Abnahme nur den betroffenen Checklistenpunkt und den kurzen Status. Halte Entwurfsentscheidungen in der zuständigen Fachdatei fest.

- Für Produktregeln dem [Kernkonzept](docs/design/CORE.md) folgen. [Entscheidungen und offene Punkte](docs/design/ENTSCHEIDUNGEN.md) von [geprüften Ergebnissen](docs/workflow/WISSEN.md) trennen. Keine Details aus unvollständigen Gesprächsfragmenten oder historischen Startaufträgen ableiten.

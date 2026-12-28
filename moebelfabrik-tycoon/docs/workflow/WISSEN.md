# Verlässlicher Wiedereinstieg

## Welche Aussage braucht welchen Beleg?

| Frage | Zuerst lesen | Was bei Widerspruch zählt |
|---|---|---|
| Was ist beauftragt? | Aktueller Nutzerauftrag, [AGENTS](../../AGENTS.md), [Status](STATUS.md) | Aktuelle ausdrückliche Korrektur aufnehmen und betroffene Regel nachziehen |
| Was soll das Spiel können? | [Kernkonzept](../design/CORE.md) → eine Fachdatei und [Entscheidungsregister](../design/ENTSCHEIDUNGEN.md) | Gültige Entscheidung vor Arbeitshypothese. Fehlende Details offen markieren |
| Was ist tatsächlich vorhanden? | Arbeitsordner, Git-Stand, relevante Dateien, bei Bedarf verbundener Place oder Blender-Szene | Direkt geprüfter Stand. Ein lokales Skript belegt keinen Studio-Import |
| Was wurde getestet? | [Abnahmematrix](../qa/ABNAHME.md) und datierter Beleg in `docs/evidence/` | Nur die geprüfte Version, Umgebung und Fälle. Ein Plan ist kein Testergebnis |
| Wie gehe ich vor? | [Workflow](WORKFLOW.md), [Rolle](ROLES.md) und [Aufgabenbrief](HANDOFF.md) | Konkreter Auftrag mit ID, Pfaden, Grenzen und Prüfkriterium |

## Vor und nach einem Arbeitsschritt

1. `git rev-parse --show-toplevel`, `git branch --show-current`, `git rev-parse --short HEAD` und `git status --short` prüfen. Den Projektunterordner und unversionierte Änderungen einbeziehen.
2. Status → verlinkter Planabschnitt → Rollenkarte → relevante Fachregel. Die alten Phasen 00–05 und der [Prototypplan](../archive/history/PLAN-PROTOTYP.md) dürfen frühere Entscheidungen erklären. Sie setzen keine neue Aufgabe in Gang.
3. Vor dem Schreiben Auftrag, erlaubte Pfade, erwartetes Ergebnis und Gegenprobe benennen. Bei Konflikten zwischen Ist und Soll beides datiert festhalten. Beispiel D02 erklärt, warum ein erfolgreicher Test der Fundamentpflicht keinen Beleg für den neuen Start liefert.
4. Eine Festlegung nur an ihrer fachlichen Quelle ändern. Verweise, betroffene Testfälle und mögliche Altanweisungen im selben Schritt kontrollieren. Bei einer offenen Annahme mit weitreichenden Folgen erst den Entscheidungspunkt klären. Unabhängige Arbeiten dürfen weiterlaufen.
5. Nachweise ablegen, Links und `git diff --check` prüfen. Nur bestätigte Aufgaben abhaken. Status auf genau einen nächsten Schritt setzen. Die ausführliche Historie bleibt im Beleg.

## Vorlage für einen Beleg

```text
Datum · Aufgaben-ID · Rolle · getesteter Branch und Stand inklusive lokaler Änderungen
Zielumgebung · Datei oder Place samt Version · Gerät
Soll mit Verweis auf Entscheidung oder Testfall
Normalfall · Schritte · Beobachtung · Datei oder Messwert
Gegenprobe · Schritte · Beobachtung
Ergebnis · bestanden / teilweise / offen / blockiert
Offene Punkte und genau ein nächster Schritt
```

## Recherche und Anwendung · 17.12.2026

- [OpenAI zu AGENTS.md](https://developers.openai.com/codex/guides/agents-md/) erläutert, wie Anweisungen abhängig vom Arbeitsverzeichnis geladen werden. Darum im Projektordner starten und den Einstieg kurz halten.
- [OpenAI zu Harness Engineering](https://openai.com/index/harness-engineering/) beschreibt ein Repository als Wissensbasis mit kleinen Wegweisern und überprüfbaren Dokumenten. Hier führen Status und Index gezielt zur Aufgabe. Bei Änderungen prüfen wir auch ältere Einstiegspunkte.
- [AWS zum Lebenszyklus von Entscheidungsprotokollen](https://docs.aws.amazon.com/prescriptive-guidance/latest/architectural-decision-records/adr-process.html) begründet nachvollziehbare Nachfolgeentscheidungen. Darum erhält jeder ablösende Beschluss eine eigene ID.
- [Diátaxis](https://diataxis.fr/) unterscheidet Dokumentation nach Nutzerbedarf. Hier sind Vorgehen, Referenz, Begründungen und Prüfabläufe getrennt auffindbar.

Diese Quellen begründen die Struktur. Die Spielregeln stammen aus Jonas’ Vorgaben. Technische Plattformdetails vor der jeweiligen Umsetzung anhand der aktuellen Originaldokumentation prüfen.
